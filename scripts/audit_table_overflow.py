#!/usr/bin/env python3
"""Headless-render table overflow audit for both numbered books.

Complements each book's export smoke test: the smoke asserts structural
counts and (for the growth book) that the pre-wrap override reaches
HTML/EPUB, but cannot tell whether tables actually overflow a reader
viewport. This script renders each chapter HTML with headless Chrome at
reader-class and phone-class widths and checks that no table is wider
than the viewport and no cell clips its content (scrollWidth >
clientWidth).

The audit intentionally does NOT require Chrome to exist for the repo's
other checks to pass: it fails closed only on real overflow findings.

Usage:
    python3 scripts/audit_table_overflow.py --book growth [html_dir]
    python3 scripts/audit_table_overflow.py --book agent [html_dir]

html_dir defaults to a fresh smoke-test render in a temp directory; pass
the --output directory of a previous export smoke run to reuse its
rendered HTML files.

Requires: Google Chrome (headless) or a chromium binary on PATH.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from html import unescape
from pathlib import Path

BOOKS_DIR = Path(__file__).resolve().parents[1]
SMOKES = {
    "growth": BOOKS_DIR / "scripts" / "export_ai_personal_growth_smoke.py",
    "agent": BOOKS_DIR / "scripts" / "export_ai_agent_best_practices_smoke.py",
}
TEMP_PREFIXES = {"growth": "apg-table-audit-", "agent": "aap-table-audit-"}

WIDTHS = [800, 420]

INJECT_JS = """
window.addEventListener('load', () => {
  setTimeout(() => {
    const tables=[...document.querySelectorAll('table')].map((t,i)=>{
      const r=t.getBoundingClientRect();
      // pandoc's table CSS is display:block + overflow-x:auto, so a cell's
      // own scrollWidth never exceeds its clientWidth; real overflow shows up
      // on the table element itself (scrollWidth > clientWidth).
      const cells=t.scrollWidth>t.clientWidth+1
        ? [...t.querySelectorAll('th,td')]
            .filter(c=>c.scrollWidth>0)
            .slice(-3)
            .map(c=>({txt:(c.textContent||'').trim().slice(0,40),
                      sw:t.scrollWidth, cw:t.clientWidth}))
        : [];
      return {i, w:Math.round(t.scrollWidth),
              vw:t.clientWidth,
              clipped:cells.length, cells};
    });
    const data={n:tables.length,
                over:tables.filter(t=>t.w>t.vw+1||t.clipped>0),
                scroll:{sw:document.documentElement.scrollWidth,
                        cw:document.documentElement.clientWidth}};
    const el=document.createElement('pre');
    el.id='__audit_out__';
    el.textContent='AUDITJSON'+JSON.stringify(data);
    document.body.appendChild(el);
  }, 300);
});
"""


def find_chrome() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for c in candidates:
        if Path(c).is_file():
            return c
    return shutil.which("chromium") or shutil.which("chromium-browser")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Headless-render table overflow audit for one numbered book."
    )
    parser.add_argument(
        "--book",
        choices=sorted(SMOKES),
        required=True,
        help="which book's rendered pages to audit",
    )
    parser.add_argument(
        "html_dir",
        nargs="?",
        help="reuse the --output dir of a previous export smoke run",
    )
    args = parser.parse_args()

    chrome = find_chrome()
    if chrome is None:
        print("SKIP: no Chrome/Chromium found for headless render audit")
        return 0

    if args.html_dir is not None:
        html_dir = Path(args.html_dir)
    else:
        html_dir = Path(tempfile.mkdtemp(prefix=TEMP_PREFIXES[args.book]))
        proc = subprocess.run(
            [sys.executable, str(SMOKES[args.book]), "--output", str(html_dir)],
            capture_output=True, text=True,
        )
        print(proc.stdout.strip())
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            return 1

    pages = sorted(html_dir.glob("*.html"))
    pages = [
        p for p in pages
        if p.name not in ("book.html", "READING.md")
        and not p.name.startswith("_")
    ]
    if not pages:
        print(f"FAIL: no chapter HTML files in {html_dir}", file=sys.stderr)
        return 1

    workdir = html_dir / "_table_audit"
    workdir.mkdir(exist_ok=True)
    (workdir / "inject.js").write_text(INJECT_JS, encoding="utf-8")

    failures: list[str] = []
    audited = 0
    for page in pages:
        audited_file = workdir / (page.stem + ".html")
        source = page.read_text(encoding="utf-8")
        audited_file.write_text(
            source.replace(
                "</head>", '<script src="inject.js"></script></head>', 1
            ),
            encoding="utf-8",
        )
        for width in WIDTHS:
            proc = subprocess.run(
                [
                    chrome, "--headless=new", "--disable-gpu", "--no-first-run",
                    f"--window-size={width},1000", "--virtual-time-budget=6000",
                    "--dump-dom", f"file://{audited_file}",
                ],
                capture_output=True, text=True,
            )
            m = re.search(r"AUDITJSON(.*?)</pre>", proc.stdout, re.S)
            if not m:
                failures.append(
                    f"{page.name} @{width}px: audit marker missing from rendered DOM"
                )
                continue
            data = json.loads(unescape(m.group(1)))
            audited += 1
            for t in data["over"]:
                detail = "; ".join(
                    f"{c['txt'][:30]!r} sw={c['sw']} cw={c['cw']}"
                    for c in t["cells"]
                )
                failures.append(
                    f"{page.name} @{width}px: table#{t['i']} w={t['w']} "
                    f"vw={t['vw']} clipped_cells={t['clipped']} :: {detail}"
                )
            print(
                f"{page.name} @{width}px: tables={data['n']} "
                f"overflow={len(data['over'])}"
            )

    print(f"pages audited: {len(pages)}; renders: {audited}")
    if failures:
        print("\ntable overflow audit FAILURES:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("table overflow audit ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
