#!/usr/bin/env python3
"""Export-render smoke test for 《AI Agent 最佳实践指南》.

The 2026-10-15 final check audited the Markdown source of this book
(six format scans + reference audit + terminology first-occurrence
discipline). This script covers the one pre-release item that check
left open: 导出渲染试跑 — what a real renderer (pandoc) does with the
source.

  1. render every chapter file to standalone HTML (per-file failures
     point at a single file instead of the whole book);
  2. render the combined book to HTML and EPUB;
  3. assert render-level invariants that Markdown-level checks cannot see:
     - table count in HTML equals pipe-table count in source;
     - code-block count in HTML equals fenced-block count in source;
     - every file renders exactly one content <h1> (13 content files,
       no stray document titles), with unique titles in the combined book;
     - no local file-system paths (for example /Users/...) leak into output;
     - no unresolved relative .md links survive into the HTML;
     - HTML/EPUB TOC chapter labels and order match, and all TOC targets exist.

Book-specific notes (differences from the ai-personal-growth variant):
  - content files use chapter or appendix titles as their h1; the book
    title is supplied as export metadata. Combined content h1s must be
    unique so the top-level table of contents identifies each chapter.
  - the only URL in the book is a fictional attack sample
    (`https://evil.example` in ch10); there is no external-link inventory
    to check, so no availability scan applies.

Output goes to a temporary directory by default (artifacts are build
products, not review records, and stay out of the book tree). Use
--output DIR to keep the rendered files for manual inspection.

What this script does NOT prove: final publishing format choice, EPUB
reader compatibility, or visual layout. Those stay with the human
pre-release pass.

Requires: pandoc on PATH.
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import posixpath
import re
from urllib.parse import unquote, urlsplit
import zipfile
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parent.parent / "ai-agent-best-practices"
CHAPTER_GLOB = "[0-9]*.md"
APPENDICES = [
    "appendix-production-readiness-checklist.md",
    "appendix-production-readiness-filled-example.md",
    "appendix-release-review-facilitator-script.md",
]
EPUB_TITLE = "AI Agent 最佳实践指南"
EPUB_AUTHOR = "naijoug"
# The one and only URL in the book: a fictional attack-sample domain.
FICTIONAL_URL = "https://evil.example"

# Reader-layout override injected into HTML and EPUB via --include-in-header:
# pandoc's default stylesheet clips long code lines (pre { overflow: auto },
# overflow-wrap: normal), which e-readers render as clipped text because they
# have poor horizontal-scroll support. pre-wrap keeps the default stylesheet
# and soft-wraps long lines instead. Table cells additionally get
# overflow-wrap: break-word so long unbreakable inline-code tokens
# (e.g. readiness.git_remote_origin) cannot force a table wider than the
# reader viewport (2026-10-30 headless audit: 4 tables overflowed in
# ch09/ch10/appendix-C before this rule; the growth book keeps the same rule
# defensively).
READER_WRAP_CSS = (
    "<style>\n"
    "pre { white-space: pre-wrap; overflow-wrap: break-word; }\n"
    "pre code { white-space: inherit; overflow-wrap: inherit; }\n"
    "th, td { overflow-wrap: break-word; }\n"
    "th code, td code { overflow-wrap: break-word; word-break: break-all; }\n"
    "</style>\n"
)

FENCE_RE = re.compile(r"^\s*(```|~~~)", re.MULTILINE)
MD_LINK_RE = re.compile(r"\]\(([^)]+)\)")


def die(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    raise SystemExit(1)


def run_pandoc(args: list[str]) -> None:
    proc = subprocess.run(
        ["pandoc", *args], capture_output=True, text=True
    )
    if proc.returncode != 0:
        die(f"pandoc failed ({' '.join(args[:3])}...): {proc.stderr.strip()[:400]}")


def count_tables(html: str) -> int:
    return html.count("<table>")


def count_pre(html: str) -> int:
    return html.count("<pre")


def count_h1(html: str) -> int:
    # pandoc's --metadata=title emits an extra <h1 class="title"> without an id;
    # content headings always carry a generated id, so count only those.
    return len(re.findall(r'<h1(?![^>]*class="title")[^>]*>', html))


def check(condition: bool, msg: str, failures: list[str]) -> None:
    if not condition:
        failures.append(msg)


class NavigationParser(HTMLParser):
    """Read pandoc HTML and XHTML without depending on generated anchor spelling."""

    def __init__(self, source: str) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.headings: dict[str, str] = {}
        self.links: list[tuple[str, str, int]] = []
        self.nav_depth = 0
        self.sections: list[str] = []
        self.list_depth = 0
        self.capture: tuple[str, str, int] | None = None
        self.text: list[str] = []
        self.feed(source)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = {key: value or "" for key, value in attrs}
        if attr.get("id"):
            self.ids.append(attr["id"])
        if tag == "nav":
            if self.nav_depth or attr.get("role") == "doc-toc":
                self.nav_depth += 1
        if self.nav_depth and tag in ("ul", "ol"):
            self.list_depth += 1
        if tag == "section":
            self.sections.append(attr.get("id", ""))
        heading_id = attr.get("id") or (self.sections[-1] if self.sections else "")
        if tag == "h1" and heading_id and "title" not in attr.get("class", "").split():
            self.capture = ("heading", heading_id, 0)
            self.text = []
        elif self.nav_depth and tag == "a":
            self.capture = ("link", attr.get("href", ""), self.list_depth)
            self.text = []

    def handle_data(self, data: str) -> None:
        if self.capture:
            self.text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.capture and tag == ("h1" if self.capture[0] == "heading" else "a"):
            kind, target, depth = self.capture
            text = " ".join("".join(self.text).split())
            if kind == "heading":
                self.headings[target] = text
            else:
                self.links.append((target, text, depth))
            self.capture = None
        if tag == "section" and self.sections:
            self.sections.pop()
        if self.nav_depth and tag in ("ul", "ol"):
            self.list_depth -= 1
        if self.nav_depth and tag == "nav":
            self.nav_depth -= 1


def check_navigation(book_html: str, epub_path: Path, failures: list[str]) -> tuple[int, int]:
    html = NavigationParser(book_html)
    check(len(html.ids) == len(set(html.ids)), "HTML: duplicate ids", failures)
    html_top = [(unquote(urlsplit(href).fragment), text)
                for href, text, depth in html.links if depth == 1]
    check(html_top == list(html.headings.items()),
          "HTML: top-level TOC must match chapter headings in order and text", failures)
    for href, _, _ in html.links:
        target = urlsplit(href)
        check(not target.scheme and not target.netloc and not target.path
              and bool(target.fragment) and unquote(target.fragment) in html.ids,
              f"HTML: unresolved TOC link {href}", failures)

    with zipfile.ZipFile(epub_path) as archive:
        nav_files = [name for name in archive.namelist() if name.endswith("/nav.xhtml")]
        check(len(nav_files) == 1, "EPUB: expected one nav.xhtml", failures)
        if len(nav_files) != 1:
            return len(html.links), 0
        nav_file = nav_files[0]
        nav = NavigationParser(archive.read(nav_file).decode("utf-8"))
        documents: dict[str, NavigationParser] = {}
        top_titles: list[str] = []
        top_targets: list[tuple[str, str]] = []
        for href, text, depth in nav.links:
            target = urlsplit(href)
            member = posixpath.normpath(posixpath.join(posixpath.dirname(nav_file), unquote(target.path)))
            fragment = unquote(target.fragment)
            if target.scheme or target.netloc or member not in archive.namelist():
                failures.append(f"EPUB: unresolved TOC document {href}")
                continue
            if member not in documents:
                documents[member] = NavigationParser(archive.read(member).decode("utf-8"))
                ids = documents[member].ids
                check(len(ids) == len(set(ids)), f"EPUB: duplicate ids in {member}", failures)
            document = documents[member]
            check(bool(fragment) and fragment in document.ids,
                  f"EPUB: unresolved TOC anchor {href}", failures)
            if depth == 1:
                top_titles.append(text)
                top_targets.append((member, fragment))
                check(document.headings.get(fragment) == text,
                      f"EPUB: TOC text does not match chapter heading {href}", failures)
        check(top_titles == list(html.headings.values()),
              "EPUB: top-level TOC must match HTML chapters in order and text", failures)
        check(len(top_targets) == len(set(top_targets)), "EPUB: repeated chapter TOC target", failures)
    return len(html.links), len(nav.links)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(__doc__ or "Export-render smoke test.").splitlines()[0]
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="keep rendered files in this directory instead of a temp dir",
    )
    args = parser.parse_args()

    if shutil.which("pandoc") is None:
        die("pandoc not found on PATH (brew install pandoc)")

    chapters_dir = BOOK_DIR / "chapters"
    chapter_files = sorted(chapters_dir.glob(CHAPTER_GLOB)) + [
        chapters_dir / a for a in APPENDICES
    ]
    missing = [p for p in chapter_files if not p.is_file()]
    if missing:
        die(f"missing chapter files: {missing}")
    if len(chapter_files) != 13:
        die(f"expected 13 content files (10 chapters + 3 appendices), got {len(chapter_files)}")

    out_dir = args.output or Path(tempfile.mkdtemp(prefix="aabp-export-smoke-"))
    out_dir.mkdir(parents=True, exist_ok=True)

    # Reader-wrap header shared by every pandoc render below (HTML + EPUB).
    header_path = out_dir / "_reader_wrap.html"
    header_path.write_text(READER_WRAP_CSS, encoding="utf-8")
    pandoc_header = [f"--include-in-header={header_path}"]

    failures: list[str] = []

    # 1) per-chapter render + source-vs-render assertions
    for md in chapter_files:
        source = md.read_text(encoding="utf-8")
        html_path = out_dir / (md.stem + ".html")
        run_pandoc(
            [
                str(md),
                "--from=gfm",
                "--to=html5",
                "--standalone",
                *pandoc_header,
                f"--output={html_path}",
            ]
        )
        rendered = html_path.read_text(encoding="utf-8")

        fences = len(FENCE_RE.findall(source)) // 2
        # gfm pipe tables need the delimiter row; count delimiter rows instead of all pipe lines
        delimiter_rows = len(
            re.findall(r"^\s*\|[\s:|-]+\|\s*$", source, re.MULTILINE)
        )
        check(
            count_pre(rendered) == fences,
            f"{md.name}: <pre> blocks {count_pre(rendered)} != fenced blocks {fences}",
            failures,
        )
        check(
            count_tables(rendered) == delimiter_rows,
            f"{md.name}: <table> {count_tables(rendered)} != table delimiter rows {delimiter_rows}",
            failures,
        )
        check(
            count_h1(rendered) == 1,
            f"{md.name}: expected exactly 1 content <h1>, found {count_h1(rendered)}",
            failures,
        )
        check(
            "/Users/" not in rendered,
            f"{md.name}: local path prefix leaked into rendered output",
            failures,
        )

    # 2) combined book -> single HTML + EPUB
    combined_md = out_dir / "_combined.md"
    combined_md.write_text(
        "\n\n".join(p.read_text(encoding="utf-8") for p in chapter_files),
        encoding="utf-8",
    )
    book_html_path = out_dir / "book.html"
    run_pandoc(
        [
            str(combined_md),
            "--from=gfm",
            "--to=html5",
            "--standalone",
            "--toc",
            *pandoc_header,
            f"--metadata=title:{EPUB_TITLE}",
            f"--output={book_html_path}",
        ]
    )
    epub_path = out_dir / "book.epub"
    run_pandoc(
        [
            str(combined_md),
            "--from=gfm",
            "--to=epub",
            *pandoc_header,
            f"--metadata=title:{EPUB_TITLE}",
            f"--metadata=author:{EPUB_AUTHOR}",
            f"--output={epub_path}",
        ]
    )

    book_html = book_html_path.read_text(encoding="utf-8")
    total_pre = sum(len(FENCE_RE.findall(p.read_text(encoding="utf-8"))) // 2 for p in chapter_files)
    total_tables = sum(
        len(re.findall(r"^\s*\|[\s:|-]+\|\s*$", p.read_text(encoding="utf-8"), re.MULTILINE))
        for p in chapter_files
    )
    check(
        count_pre(book_html) == total_pre,
        f"combined HTML <pre> {count_pre(book_html)} != source fenced blocks {total_pre}",
        failures,
    )
    check(
        count_tables(book_html) == total_tables,
        f"combined HTML <table> {count_tables(book_html)} != source delimiter rows {total_tables}",
        failures,
    )
    # Each chapter and appendix contributes one distinct top-level title.
    check(
        count_h1(book_html) == len(chapter_files),
        f"combined HTML <h1> {count_h1(book_html)} != file count {len(chapter_files)}",
        failures,
    )
    content_titles = re.findall(r'<h1\b[^>]*\bid="[^"]+"[^>]*>(.*?)</h1>', book_html, re.DOTALL)
    check(
        len(set(content_titles)) == len(chapter_files),
        "combined HTML: chapter/appendix h1 titles must be unique",
        failures,
    )

    # 3) leak checks on both outputs
    check(
        "/Users/" not in book_html,
        "book.html: local path prefix leaked into output",
        failures,
    )
    epub_bytes = epub_path.read_bytes()
    check(
        b"/Users/" not in epub_bytes,
        "book.epub: local path prefix leaked into output",
        failures,
    )

    # unresolved relative .md links in combined HTML
    for link in MD_LINK_RE.findall(book_html):
        if link.endswith(".md") and not link.startswith(("http://", "https://", "#")):
            failures.append(f"combined HTML: unresolved relative link {link}")
            break

    if not epub_path.exists() or epub_path.stat().st_size < 10_000:
        failures.append(f"book.epub missing or suspiciously small: {epub_path.stat().st_size if epub_path.exists() else 0} bytes")

    html_nav_count, epub_nav_count = check_navigation(book_html, epub_path, failures)
    print(f"TOC links resolved: HTML {html_nav_count} / EPUB {epub_nav_count}")
    print(f"content files rendered: {len(chapter_files)}")
    print(f"combined <h1> {count_h1(book_html)} / <table> {count_tables(book_html)} / <pre> {count_pre(book_html)}")
    print(f"epub: {epub_path.stat().st_size} bytes")
    print(f"output dir: {out_dir}")

    # 4) reader-wrap invariant: the pre-wrap + table-cell override must
    # actually reach both artifacts (EPUB members are deflate-compressed;
    # decompress before searching, mirroring the growth-book smoke).
    check(
        "pre-wrap" in book_html,
        "book.html: reader pre-wrap override missing from rendered output",
        failures,
    )
    with zipfile.ZipFile(epub_path) as archive:
        wrapped = any(
            "pre-wrap" in archive.read(name).decode("utf-8", errors="ignore")
            for name in archive.namelist()
        )
    check(
        wrapped,
        "book.epub: reader pre-wrap override missing from rendered output",
        failures,
    )

    if failures:
        print("\nrender smoke FAILURES:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        raise SystemExit(1)
    print("export render smoke ok")


if __name__ == "__main__":
    main()
