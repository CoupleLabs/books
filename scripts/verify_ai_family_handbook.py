#!/usr/bin/env python3
"""Offline manuscript, asset, interactive-contract, and built-site verifier
for 《AI 游乐园》 (ai-family-handbook).

Checks:
  1. Markdown structure across README.md, chapters/*.md, resources/samples/*.md:
     - exactly one h1 per file, unique across chapters/*.md
     - heading levels never jump (e.g. h1 -> h3 or h2 -> h4)
     - balanced fenced code blocks
     - consistent column counts in pipe tables
     - no machine-local path leaks (/Users/, /home/, file:///)
     - all relative links and images resolve to existing files inside the book
  2. Visual & interactive chapter contract across chapters/*.md:
     - at least 2 illustrations per chapter (valid XML for .svg, non-empty for .jpg/.png)
     - a .family-widget-mount[data-widget="<id>"] block with non-empty offline fallback
       whose widget id exists in resources/widgets/family-widgets.js
     - both data-track="kid" and data-track="designer" dual-track blocks present
  3. Built VitePress output check (when --check-dist is passed or dist exists):
     - expected HTML pages exist in site/.vitepress/dist
     - .drafts/ is excluded from dist
"""

from __future__ import annotations

import argparse
from functools import partial
from html import unescape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "ai-family-handbook"
DIST_DIR = ROOT / "site" / ".vitepress" / "dist"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
LOCAL_LEAK_RE = re.compile(r"(/Users/|/home/|file:///|[A-Za-z]:\\\\)")
WIDGET_MOUNT_RE = re.compile(
    r'<div\s+class="family-widget-mount"\s+data-widget="([a-z0-9-]+)"\s*>(.*?)</div>',
    re.DOTALL,
)
TRACK_RE = re.compile(r'<div\s+class="track-section"\s+data-track="(kid|designer|adult)"\s*>')


def strip_fenced_blocks(lines: list[str]) -> list[tuple[int, str]]:
    """Yield (1-based line_no, text) outside fenced code blocks, raising on unclosed fence."""
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_marker = ""
    fence_start = 0
    for idx, raw in enumerate(lines, start=1):
        stripped = raw.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[:3]
            if not in_fence:
                in_fence = True
                fence_marker = marker
                fence_start = idx
            elif marker == fence_marker:
                in_fence = False
            continue
        if not in_fence:
            out.append((idx, raw))
    if in_fence:
        raise ValueError(f"unclosed code fence opened at line {fence_start}")
    return out


def split_pipe_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", s)]


def check_markdown_file(path: Path, errors: list[str]) -> str | None:
    rel = path.relative_to(ROOT).as_posix()
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    for idx, raw in enumerate(lines, start=1):
        if LOCAL_LEAK_RE.search(raw):
            errors.append(f"{rel}:{idx}: local path leak detected: {raw.strip()}")

    try:
        non_code = strip_fenced_blocks(lines)
    except ValueError as exc:
        errors.append(f"{rel}: {exc}")
        return None

    h1_titles: list[str] = []
    prev_level = 0
    table_cols: int | None = None
    table_start = 0

    for line_no, raw in non_code:
        m = HEADING_RE.match(raw)
        if m:
            level = len(m.group(1))
            title = m.group(2).strip()
            if level == 1:
                h1_titles.append(title)
            if prev_level and level > prev_level + 1:
                errors.append(
                    f"{rel}:{line_no}: heading level jumped from h{prev_level} to h{level}"
                )
            prev_level = level

        stripped = raw.strip()
        if stripped.startswith("|") and stripped.endswith("|") and "|" in stripped[1:-1]:
            cols = len(split_pipe_row(stripped))
            if table_cols is None:
                table_cols = cols
                table_start = line_no
            elif cols != table_cols:
                errors.append(
                    f"{rel}:{line_no}: pipe table has {cols} columns, expected {table_cols} (table started at line {table_start})"
                )
        else:
            table_cols = None

        for target_raw in LINK_RE.findall(raw):
            target = target_raw.strip().split()[0]
            parsed = urlsplit(target)
            if parsed.scheme in ("http", "https", "mailto"):
                continue
            if not parsed.path:
                continue
            target_path = (path.parent / unquote(parsed.path)).resolve()
            if not target_path.exists():
                errors.append(f"{rel}:{line_no}: broken relative link/image -> {target}")

    if len(h1_titles) != 1:
        errors.append(f"{rel}: expected exactly 1 h1 heading, found {len(h1_titles)}")
        return None
    return h1_titles[0]


def verify_chapters_contract(errors: list[str]) -> None:
    widget_js = BOOK_DIR / "resources" / "widgets" / "family-widgets.js"
    if not widget_js.exists():
        errors.append("missing resources/widgets/family-widgets.js")
        return
    js_source = widget_js.read_text(encoding="utf-8")

    chapters = sorted((BOOK_DIR / "chapters").glob("*.md"))
    if not chapters:
        errors.append("no chapters found in ai-family-handbook/chapters/")
        return

    seen_h1: dict[str, str] = {}
    for ch in chapters:
        rel = ch.relative_to(ROOT).as_posix()
        h1 = check_markdown_file(ch, errors)
        if h1:
            if h1 in seen_h1:
                errors.append(f"{rel}: duplicate chapter h1 '{h1}' (also in {seen_h1[h1]})")
            seen_h1[h1] = rel

        content = ch.read_text(encoding="utf-8")

        # Illustrations check (>= 2 per chapter)
        imgs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", content)
        if len(imgs) < 2:
            errors.append(f"{rel}: expected at least 2 illustrations, found {len(imgs)}")
        for img_rel in imgs:
            img_path = (ch.parent / unquote(urlsplit(img_rel).path)).resolve()
            if img_path.exists():
                if img_path.stat().st_size == 0:
                    errors.append(f"{rel}: empty image asset {img_rel}")
                if img_path.suffix.lower() == ".svg":
                    try:
                        ET.parse(img_path)
                    except ET.ParseError as exc:
                        errors.append(f"{rel}: malformed SVG {img_rel}: {exc}")

        # Interactive widget mount check
        mounts = WIDGET_MOUNT_RE.findall(content)
        if len(mounts) != 1:
            errors.append(f"{rel}: expected 1 interactive widget mount, found {len(mounts)}")
        else:
            widget_id, inner_fallback = mounts[0]
            if f"'{widget_id}'" not in js_source and f'"{widget_id}"' not in js_source:
                errors.append(
                    f"{rel}: widget id '{widget_id}' is not handled in family-widgets.js"
                )
            if len(inner_fallback.strip()) < 40:
                errors.append(
                    f"{rel}: widget '{widget_id}' must include meaningful offline Markdown fallback"
                )

        # Dual-track sections check (kid + adult/designer)
        tracks = set(TRACK_RE.findall(content))
        if "kid" not in tracks:
            errors.append(f'{rel}: missing dual-track section data-track="kid"')
        if "adult" not in tracks and "designer" not in tracks:
            errors.append(f'{rel}: missing dual-track section data-track="adult" (or legacy "designer")')


def verify_dist(errors: list[str]) -> None:
    if not DIST_DIR.exists():
        errors.append(f"built dist directory not found: {DIST_DIR.relative_to(ROOT)}")
        return

    leaked_drafts = list(DIST_DIR.rglob("*.drafts*")) + list(DIST_DIR.rglob("*outline.html"))
    if leaked_drafts:
        errors.append(f"dist leaked draft files: {[p.name for p in leaked_drafts]}")

    expected_pages = [DIST_DIR / "index.html"]
    for ch in sorted((BOOK_DIR / "chapters").glob("*.md")):
        expected_pages.append(DIST_DIR / "chapters" / f"{ch.stem}.html")
    for sample in sorted((BOOK_DIR / "resources" / "samples").glob("*.md")):
        expected_pages.append(DIST_DIR / "resources" / "samples" / f"{sample.stem}.html")
    for html_sample in sorted((BOOK_DIR / "resources" / "samples").glob("*.html")):
        expected_pages.append(DIST_DIR / "resources" / "samples" / html_sample.name)
    for page in expected_pages:
        if not page.exists():
            errors.append(f"dist missing expected rendered page: {page.relative_to(ROOT)}")

    index_html = DIST_DIR / "index.html"
    if index_html.exists():
        index_text = index_html.read_text(encoding="utf-8")
        if 'class="cartoon-home"' not in index_text:
            errors.append("dist/index.html missing CartoonHome container (.cartoon-home)")

    assets_dir = DIST_DIR / "assets"
    css_files = sorted(assets_dir.glob("*.css")) if assets_dir.exists() else []
    hide_re = re.compile(r"\.cartoon-home\s*~\s*\.main\s+\.vp-doc\s*\{\s*display:\s*none")
    if not any(hide_re.search(css.read_text(encoding="utf-8")) for css in css_files):
        errors.append("dist CSS missing base-agnostic .cartoon-home ~ .main .vp-doc { display: none } rule")


HEADLESS_PROBE_JS = """
(function runAuditWhenReady() {
  const start = Date.now();
  function check() {
    const docEl = document.documentElement;
    const mounts = document.querySelectorAll('.family-widget-mount[data-mounted="true"]').length;
    const imgs = [...document.querySelectorAll('.vp-doc img')];
    const allImgsLoaded = imgs.length > 0 && imgs.every((img) => img.complete && img.naturalWidth > 0);
    if ((mounts >= 1 && allImgsLoaded) || Date.now() - start > 5500) {
      const widgetButtons = document.querySelectorAll('.fw-card button').length;
      const toolbar = document.querySelectorAll('.reader-toolbar').length;
      const report = {
        sw: docEl.scrollWidth,
        cw: docEl.clientWidth,
        mounts,
        widgetButtons,
        toolbar,
        brokenImgs: imgs.filter((i) => !(i.complete && i.naturalWidth > 0)).map((i) => i.getAttribute('src') || ''),
      };
      let pre = document.getElementById('__family_audit__');
      if (!pre) {
        pre = document.createElement('pre');
        pre.id = '__family_audit__';
        document.body.appendChild(pre);
      }
      pre.textContent = 'FAMILYAUDIT' + JSON.stringify(report);
      return;
    }
    setTimeout(check, 60);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => setTimeout(check, 60));
  } else {
    setTimeout(check, 60);
  }
})();
"""


def find_chrome() -> str | None:
    for candidate in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ):
        if Path(candidate).is_file():
            return candidate
    return shutil.which("chromium") or shutil.which("chromium-browser")


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


def verify_headless_render(errors: list[str]) -> str:
    chrome = find_chrome()
    if chrome is None:
        return " (headless render skipped: no Chrome found)"
    if not DIST_DIR.exists():
        errors.append("cannot run --headless without built site/.vitepress/dist")
        return ""

    with tempfile.TemporaryDirectory(prefix="family_book_audit_") as tmp:
        stage_root = Path(tmp)
        books_root = stage_root / "books"
        shutil.copytree(DIST_DIR, books_root)
        (books_root / "__probe__.js").write_text(HEADLESS_PROBE_JS, encoding="utf-8")

        chapter_pages = [
            f"chapters/{ch.stem}.html"
            for ch in sorted((BOOK_DIR / "chapters").glob("*.md"))
        ]
        for rel_page in chapter_pages:
            html_path = books_root / rel_page
            src = html_path.read_text(encoding="utf-8")
            html_path.write_text(
                src.replace("</head>", '<script src="/books/__probe__.js"></script></head>', 1),
                encoding="utf-8",
            )

        handler = partial(QuietHandler, directory=str(stage_root))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            audited = 0
            for rel_page in chapter_pages:
                url = f"http://127.0.0.1:{port}/books/{rel_page}"
                for width in (800, 420):
                    data = None
                    for _attempt in range(2):
                        proc = subprocess.run(
                            [
                                chrome,
                                "--headless=new",
                                "--disable-gpu",
                                "--no-first-run",
                                f"--window-size={width},1000",
                                "--virtual-time-budget=8000",
                                "--dump-dom",
                                url,
                            ],
                            capture_output=True,
                            text=True,
                        )
                        m = re.search(r"FAMILYAUDIT(\{.*?\})</pre>", proc.stdout, re.S)
                        if m:
                            data = json.loads(unescape(m.group(1)))
                            if data["mounts"] == 1 and not data["brokenImgs"]:
                                break
                    if data is None:
                        errors.append(f"headless {rel_page} @{width}px: missing audit probe output")
                        continue
                    audited += 1
                    if data["sw"] > data["cw"] + 1:
                        errors.append(
                            f"headless {rel_page} @{width}px: horizontal overflow sw={data['sw']} > cw={data['cw']}"
                        )
                    if data["mounts"] != 1 or data["widgetButtons"] < 2:
                        errors.append(
                            f"headless {rel_page} @{width}px: interactive widget failed to hydrate (mounts={data['mounts']}, buttons={data['widgetButtons']})"
                        )
                    if data["toolbar"] < 1:
                        errors.append(f"headless {rel_page} @{width}px: reader toolbar missing")
                    if data["brokenImgs"]:
                        errors.append(
                            f"headless {rel_page} @{width}px: broken images {data['brokenImgs']}"
                        )
            return f" + headless Chrome verified ({audited} viewport renders @ 800px/420px)"
        finally:
            server.shutdown()
            server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify ai-family-handbook manuscript and assets.")
    parser.add_argument(
        "--check-dist",
        action="store_true",
        help="also assert that site/.vitepress/dist contains rendered pages and excludes .drafts/",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="run headless Chrome @ 800px & 420px to verify zero overflow, image load, and widget hydration",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []

    readme = BOOK_DIR / "README.md"
    if not readme.exists():
        errors.append("missing ai-family-handbook/README.md")
    else:
        check_markdown_file(readme, errors)

    for sample in sorted((BOOK_DIR / "resources" / "samples").glob("*.md")):
        check_markdown_file(sample, errors)

    verify_chapters_contract(errors)

    if args.check_dist or args.headless:
        verify_dist(errors)

    headless_note = ""
    if args.headless and not errors:
        headless_note = verify_headless_render(errors)

    if errors:
        print("ai-family-handbook verification FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    checked_chapters = len(list((BOOK_DIR / "chapters").glob("*.md")))
    checked_samples = len(list((BOOK_DIR / "resources" / "samples").glob("*.md")))
    dist_note = " + built dist verified" if (args.check_dist or args.headless) else ""
    print(
        f"OK: ai-family-handbook verified ({checked_chapters} chapters, "
        f"{checked_samples} sample cards, all links/SVGs/widgets valid{dist_note}{headless_note})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
