#!/usr/bin/env python3
"""Link-availability report for 《AI 时代个人提升指南》 external references.

`verify_ai_personal_growth_refs.py` proves reference *format* (Markdown links,
access dates, no raw URLs). This script narrows the remaining manual
fact-check pass ("人工事实核验") with its scripted half: it fetches every
external URL found in reference blocks and reports which are alive,
redirected, soft-failed (bot-blocked) or dead, so the human pass only has to
re-verify the flagged ones plus the factual claims themselves.

Classification:
  ok    (2xx)                 reachable as-is
  redir (3xx -> final URL)    reachable; final target printed for review
  soft  (403/429/503/origin 5xx after one retry, connection-layer noise)  manual
  dead  (stable 4xx like 404/410, DNS failure, refused connection after one retry)
        needs replacement or archival

Output goes to stdout only (review records stay out of the book tree).

What this script does NOT prove: that the page still says what the chapter
claims, or that the redirect target is an acceptable substitute. Those stay
with the human pre-release pass.

Usage:
  python3 scripts/check_ai_personal_growth_urls.py [--timeout 10] [--workers 8]
"""

from __future__ import annotations

import argparse
import concurrent.futures
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "ai-personal-growth"
CHAPTER_DIR = BOOK_DIR / "chapters"

# Seconds to wait before the single dead-classification retry. Tests patch to 0.
RETRY_DELAY_S = 1.0

URL_RE = re.compile(r"https?://[^\s)>）]+")
MARKDOWN_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
REFERENCE_HEADING_RE = re.compile(r"^#{2,3}\s*(?:\d+(?:\.\d+)*\.?\s*)?(?:本章)?参考(?:资料)?与延伸阅读\s*$")
APPENDIX_SOURCE_HEADING_RE = re.compile(r"^##\s*A\.19\s+推荐跟踪的公开资料源\s*$")
HEADING_RE = re.compile(r"^#{1,3}\s+")

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Safari/605.1.15"
)


def trailing_punct(url: str) -> str:
    return url.rstrip(".,;:!?\"'")


def in_reference_block(line: str, in_block: bool) -> bool:
    if REFERENCE_HEADING_RE.match(line) or APPENDIX_SOURCE_HEADING_RE.match(line):
        return True
    if in_block and HEADING_RE.match(line):
        return False
    return in_block


def collect_urls() -> dict[str, list[str]]:
    """Return url -> list of 'file:line' locations (reference blocks only)."""
    found: dict[str, list[str]] = {}
    for path in sorted(CHAPTER_DIR.glob("*.md")):
        rel = path.relative_to(BOOK_DIR).as_posix()
        in_refs = False
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            in_refs = in_reference_block(line, in_refs)
            if not in_refs:
                continue
            for _, url in MARKDOWN_LINK_RE.findall(line):
                url = trailing_punct(url)
                found.setdefault(url, []).append(f"{rel}:{lineno}")
    return found


def fetch(u: str, method: str, timeout: float) -> tuple[int | None, str | None]:
    req = urllib.request.Request(u, method=method, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.url
    except urllib.error.HTTPError as exc:
        # urllib follows 301/302/303/307 but not always 308; keep Location.
        if 300 <= exc.code < 400 and exc.headers.get("Location"):
            return exc.code, exc.headers["Location"]
        return exc.code, None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return None, str(exc)


def check_url(url: str, timeout: float) -> dict[str, object]:
    status, final = fetch(url, "HEAD", timeout)
    if status is None or status >= 400:
        # Some servers reject HEAD; retry with GET before declaring failure.
        status, final = fetch(url, "GET", timeout)

    if status is None:
        detail = final or "connection error"
        # TLS resets, dropped connections and timeouts usually say more about
        # the local network path / bot filtering than about the page (e.g. a
        # whole domain refusing our connection while the page is provably
        # alive); keep them inconclusive, not dead.
        inconclusive = any(
            marker in detail
            for marker in (
                "EOF occurred",
                "timed out",
                "ssl",
                "SSL",
                "handshake",
                "Connection reset",
                "Remote end closed",
            )
        )
        if not inconclusive:
            # Connection-layer errors without an inconclusive marker (DNS
            # failures, refused connections) can also be transient; retry once
            # so a single dropped probe does not declare the page dead.
            time.sleep(RETRY_DELAY_S)
            status, final = fetch(url, "GET", timeout)
            if status is not None and status < 400:
                return {"url": url, "kind": "ok", "detail": f"retried -> ok ({detail})"}
            detail = final or detail
        kind = "soft" if inconclusive else "dead"
        return {"url": url, "kind": kind, "detail": f"{detail} (inconclusive)"} if inconclusive else {"url": url, "kind": kind, "detail": detail}
    if 200 <= status < 300:
        same = not final or final.rstrip("/") == url.rstrip("/")
        return {"url": url, "kind": "ok", "detail": "" if same else f"-> {final}"}
    if 300 <= status < 400:
        return {"url": url, "kind": "redir", "detail": f"{status} -> {final or '?'}"}
    if status in (401, 403, 429, 503):
        return {"url": url, "kind": "soft", "detail": f"HTTP {status} (likely bot-block)"}
    if 500 <= status < 600:
        # 5xx is the origin/CDN failing (this run: a transient Cloudflare 525
        # on sloanreview.mit.edu flipped the whole report to "1 dead" and was
        # gone minutes later). One retry, then downgrade to soft: the page's
        # fate needs a human, not a link swap.
        time.sleep(RETRY_DELAY_S)
        status2, final2 = fetch(url, "GET", timeout)
        if status2 is not None and status2 < 400:
            return {"url": url, "kind": "ok", "detail": f"retried -> ok (HTTP {status})"}
        detail = f"HTTP {status}" + (f", retry HTTP {status2}" if status2 is not None else ", retry failed")
        return {"url": url, "kind": "soft", "detail": f"{detail} (origin error, manual)"}
    return {"url": url, "kind": "dead", "detail": f"HTTP {status}"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    if not CHAPTER_DIR.exists():
        print(f"missing chapter directory: {CHAPTER_DIR.relative_to(ROOT)}", file=sys.stderr)
        return 2

    urls = collect_urls()
    if not urls:
        print("no external reference URLs found", file=sys.stderr)
        return 2

    print(f"checking {len(urls)} unique external reference URL(s) ...\n")
    results: list[dict[str, object]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(check_url, u, args.timeout): u for u in urls}
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    order = {"dead": 0, "redir": 1, "soft": 2, "ok": 3}
    results.sort(key=lambda r: (order[str(r["kind"])], str(r["url"])))
    counts = Counter(str(r["kind"]) for r in results)

    for kind, label in (("dead", "DEAD"), ("redir", "REDIR"), ("soft", "SOFT")):
        flagged = [r for r in results if r["kind"] == kind]
        if not flagged:
            continue
        print(f"== {label} ({len(flagged)}) ==")
        for r in flagged:
            locs = ", ".join(urls[str(r["url"])])
            print(f"  [{r['detail']}] {r['url']}")
            print(f"      at {locs}")
        print()

    print(
        f"link availability: {counts['ok']} ok / {counts['redir']} redirected / "
        f"{counts['soft']} soft (bot-block, manual) / {counts['dead']} dead — "
        "factual claims not checked (human pass)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
