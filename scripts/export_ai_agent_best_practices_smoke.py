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
     - no unresolved relative .md links survive into the HTML.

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
import re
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

    print(f"content files rendered: {len(chapter_files)}")
    print(f"combined <h1> {count_h1(book_html)} / <table> {count_tables(book_html)} / <pre> {count_pre(book_html)}")
    print(f"epub: {epub_path.stat().st_size} bytes")
    print(f"output dir: {out_dir}")

    if failures:
        print("\nrender smoke FAILURES:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        raise SystemExit(1)
    print("export render smoke ok")


if __name__ == "__main__":
    main()
