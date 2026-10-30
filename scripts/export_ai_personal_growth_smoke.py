#!/usr/bin/env python3
"""Export-render smoke test for 《AI 时代个人提升指南》.

The A.21 audit checks the Markdown source; this script checks what a real
renderer (pandoc) does with it. It is the scripted half of the book's
"导出渲染试跑" pre-release item:

  1. render every chapter to standalone HTML (per-file failures point at a
     single chapter instead of the whole book);
  2. render the combined book to HTML and EPUB;
  3. assert render-level invariants that Markdown-level checks cannot see:
     - table count in HTML equals pipe-table count in source;
     - code-block count in HTML equals fenced-block count in source;
     - exactly one <h1> per chapter and 12 in the combined book;
     - no local file-system paths (for example /Users/...) leak into output;
     - companion-resource hrefs in HTML resolve into the portable source tree.

The reader bundle includes HTML, EPUB, reading instructions and companion
sources. Links to included chapter .md files are rewritten through the GFM
AST after checking their unique heading targets. EPUB readers may not open
external companion files. Use the extracted bundle.

Output goes to a temporary directory by default (artifacts are build
products, not review records, and stay out of the book tree). Use
--output DIR to keep the rendered files for manual inspection.

What this script does NOT prove: final publishing format choice, EPUB
reader compatibility, or visual layout beyond the injected code-line wrap
override (pre-wrap). Those stay with the human pre-release pass.

Requires: pandoc on PATH.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, ZIP_DEFLATED


class ResourceLinks(HTMLParser):
    """Collect rendered companion-resource links, not Markdown-looking text."""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        href = dict(attrs).get("href", "") or ""
        if tag == "a" and not urlsplit(href).scheme and "resources/" in href:
            self.links.append(href)


def companion_source(md: Path) -> str:
    """Point resource links into the portable source tree beside book.html."""
    source = md.read_text(encoding="utf-8")

    def replace(match: re.Match[str]) -> str:
        target = match.group(1)
        if urlsplit(target).scheme or "resources/" not in target:
            return match.group(0)
        resolved = (md.parent / unquote(urlsplit(target).path)).resolve()
        relative = resolved.relative_to(BOOK_DIR.parent.resolve())
        if not resolved.is_file():
            die(f"missing companion resource: {relative}")
        return "](source/books/" + relative.as_posix() + ")"

    return MD_LINK_RE.sub(replace, source)


def write_companion(out_dir: Path) -> None:
    source_root = out_dir / "source" / "books"
    growth = source_root / BOOK_DIR.name
    for directory in ("chapters", "resources"):
        shutil.copytree(BOOK_DIR / directory, growth / directory, dirs_exist_ok=True)
    shutil.copy2(BOOK_DIR / "README.md", growth / "README.md")
    gateway = Path("ai-agent-best-practices/resources/tool_gateway_demo.py")
    destination = source_root / gateway
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOOK_DIR.parent / gateway, destination)
    (out_dir / "READING.md").write_text(
        "# 阅读与附件\n\n"
        "解压整个压缩包后打开 book.html；保留旁边的 source/ 目录，"
        "第三至十章的附件链接指向其中的原始文件。\n\n"
        "book.epub 为阅读副本，阅读器不一定允许访问包外附件；"
        "请从解压目录的 source/books/ 中打开或复制附件。"
        "已纳入合并书的章节 Markdown 链接转换为书内锚点；"
        "此转换不覆盖未纳入书稿的文件或阅读器兼容性。\n\n"
        "耗时记录：source/books/ai-personal-growth/resources/workflow-time-comparison.md\n\n"
        "网关示例：在 source/books/ 下运行 "
        "`python3 ai-agent-best-practices/resources/tool_gateway_demo.py`，仅用 Python 标准库。\n\n"
        "source/ 中保留章节原稿与相对目录结构；这是本地阅读包，"
        "不代表完成事实核验、阅读器兼容检查或正式发布。\n",
        encoding="utf-8",
    )

BOOK_DIR = Path(__file__).resolve().parent.parent / "ai-personal-growth"
CHAPTER_GLOB = "[0-9]*.md"
APPENDIX = "appendix.md"
# Front-matter style metadata is not used by this book; title comes from metadata flags.
EPUB_TITLE = "AI 时代个人提升指南"
EPUB_AUTHOR = "naijoug"

# Reader-layout override injected into HTML and EPUB via --include-in-header:
# pandoc's default stylesheet clips long code lines (pre { overflow: auto },
# overflow-wrap: normal), which e-readers render as clipped text because they
# have poor horizontal-scroll support. pre-wrap keeps the default stylesheet
# and soft-wraps long lines instead. Table cells additionally get
# overflow-wrap: break-word so long unbreakable inline-code tokens cannot
# force a table wider than the reader viewport (rule added 2026-10-30,
# shared with the agent book after its headless audit found 4 such tables;
# this book's one known long-ASCII-in-code cell is covered by the same rule).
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


def run_pandoc(args: list[str]) -> str:
    proc = subprocess.run(
        ["pandoc", *args], capture_output=True, text=True
    )
    if proc.returncode != 0:
        die(f"pandoc failed ({' '.join(args[:3])}...): {proc.stderr.strip()[:400]}")
    return proc.stdout


def rewrite_chapter_links(document: dict, chapter_ids: dict[str, list[str]]) -> int:
    """Rewrite links to included chapters, rejecting missing/ambiguous anchors."""
    ids: list[str] = []

    def walk(node):
        if isinstance(node, dict):
            yield node
            for value in node.values():
                yield from walk(value)
        elif isinstance(node, list):
            for value in node:
                yield from walk(value)

    for node in walk(document):
        if node.get("t") == "Header":
            ids.append(node["c"][1][0])
    rewritten = 0
    for node in walk(document):
        if node.get("t") != "Link":
            continue
        target = node["c"][2][0]
        parts = urlsplit(target)
        if parts.scheme or parts.netloc or not parts.path.endswith(".md"):
            continue
        path = unquote(parts.path)
        if path.startswith("./"):
            path = path[2:]
        if path not in chapter_ids:
            continue  # companion/source links are delivered separately
        if parts.query:
            die(f"chapter link has unsupported query: {target}")
        fragment = unquote(parts.fragment) or chapter_ids[path][0]
        if fragment not in chapter_ids[path] or ids.count(fragment) != 1:
            die(f"missing or ambiguous chapter anchor: {target}")
        node["c"][2][0] = "#" + fragment
        rewritten += 1
    return rewritten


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
        chapters_dir / APPENDIX
    ]
    missing = [p for p in chapter_files if not p.is_file()]
    if missing:
        die(f"missing chapter files: {missing}")
    if len(chapter_files) != 12:
        die(f"expected 12 chapter files (11 chapters + appendix), got {len(chapter_files)}")

    out_dir = args.output or Path(tempfile.mkdtemp(prefix="apg-export-smoke-"))
    out_dir.mkdir(parents=True, exist_ok=True)

    # Reader-wrap header shared by every pandoc render below (HTML + EPUB).
    header_path = out_dir / "_reader_wrap.html"
    header_path.write_text(READER_WRAP_CSS, encoding="utf-8")
    pandoc_header = [f"--include-in-header={header_path}"]

    failures: list[str] = []

    chapter_ids: dict[str, list[str]] = {}
    # 1) per-chapter render + source-vs-render assertions
    for md in chapter_files:
        source = md.read_text(encoding="utf-8")
        chapter_ast = json.loads(run_pandoc([str(md), "--from=gfm", "--to=json"]))
        chapter_ids[md.name] = [
            block["c"][1][0] for block in chapter_ast["blocks"]
            if block.get("t") == "Header"
        ]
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
            f"{md.name}: expected exactly 1 <h1>, found {count_h1(rendered)}",
            failures,
        )

    # 2) combined book -> single HTML + EPUB
    combined_md = out_dir / "_combined.md"
    combined_md.write_text(
        "\n\n".join(companion_source(p) for p in chapter_files),
        encoding="utf-8",
    )
    document = json.loads(run_pandoc([str(combined_md), "--from=gfm", "--to=json"]))
    rewritten = rewrite_chapter_links(document, chapter_ids)
    combined_ast = out_dir / "_combined.json"
    combined_ast.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    print(f"chapter links rewritten: {rewritten}")
    book_html_path = out_dir / "book.html"
    run_pandoc(
        [
            str(combined_ast),
            "--from=json",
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
            str(combined_ast),
            "--from=json",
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
    check(
        count_h1(book_html) == len(chapter_files),
        f"combined HTML <h1> {count_h1(book_html)} != chapter count {len(chapter_files)}",
        failures,
    )

    # 3) leak checks on both outputs
    for name, text in (("book.html", book_html),):
        check("/Users/" not in text, f"{name}: local path prefix leaked into output", failures)
    epub_bytes = epub_path.read_bytes()
    check(
        b"/Users/" not in epub_bytes,
        "book.epub: local path prefix leaked into output",
        failures,
    )

    # Reader-wrap invariant: the pre-wrap override must actually reach both
    # outputs, otherwise long code lines stay clipped on e-readers. The EPUB
    # is a deflated zip, so member contents must be checked decompressed
    # (searching raw archive bytes would miss everything but stored entries).
    check(
        "pre-wrap" in book_html,
        "book.html: reader pre-wrap override missing from rendered output",
        failures,
    )
    with ZipFile(epub_path) as archive:
        epub_members = [
            name for name in archive.namelist()
            if "pre-wrap" in archive.read(name).decode("utf-8", errors="ignore")
        ]
    check(
        bool(epub_members),
        "book.epub: reader pre-wrap override missing from rendered output",
        failures,
    )

    # Companion links are checked as HTML hrefs; Markdown regexes cannot
    # validate rendered anchors. Other chapter links remain outside this check.
    write_companion(out_dir)
    resource_links = ResourceLinks()
    resource_links.feed(book_html)
    for link in resource_links.links:
        check(
            (out_dir / unquote(urlsplit(link).path)).is_file(),
            f"combined HTML: missing companion resource {link}",
            failures,
        )

    bundle = out_dir / "reader-bundle.zip"
    with ZipFile(bundle, "w", ZIP_DEFLATED) as archive:
        for path in [book_html_path, epub_path, out_dir / "READING.md", *sorted((out_dir / "source").rglob("*"))]:
            if path.is_file():
                archive.write(path, path.relative_to(out_dir).as_posix())
    print(f"companion links checked: {len(resource_links.links)}; bundle: {bundle.name}")

    if not epub_path.exists() or epub_path.stat().st_size < 10_000:
        failures.append(f"book.epub missing or suspiciously small: {epub_path.stat().st_size if epub_path.exists() else 0} bytes")

    print(f"chapters rendered: {len(chapter_files)}")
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
