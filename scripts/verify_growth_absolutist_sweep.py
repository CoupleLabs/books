#!/usr/bin/env python3
"""Sweep ai-personal-growth chapters for high-risk absolutist money claims.

Implements the mechanical half of the A.21 "10 分钟快速审校流程" step 3:
绝对路径 / 裸 URL / 访问日期 are already covered by
verify_ai_personal_growth_refs.py; this script covers the remaining
"绝对化表达" family that A.21 row 1 (核心主张) forbids — claims that the
book itself promises automatic money, followers or effortless income.

A hit is only reported when the containing line has no negation/avoidance
cue, so legitimate uses (the anti-overpromising table in ch07, the A.21
checklist's own forbidden-description cell, "不等于人人都能轻松赚钱")
pass without waivers.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "ai-personal-growth"
CHAPTER_DIR = BOOK_DIR / "chapters"

# Terms that must never appear as the book's own promise.
ABSOLUTIST_TERMS = (
    "稳赚",
    "躺赚",
    "躺赢",
    "自动赚钱",
    "轻松赚",
    "保证赚钱",
    "保证涨粉",
    "一夜暴富",
    "财富自由保证",
    "必定成功",
)

# Cues that mark a line as negating, forbidding or quoting the term
# rather than asserting it as a promise. "❌" is the book-wide marker for
# "这本书不适合谁 / 误区 / 坑" exclusion lines (preface, ch02, ch03).
NEGATION_CUES = (
    "❌",
    "不",
    "没有",
    "避免",
    "禁止",
    "而非",
    "而不是",
    "不要",
    "不用",
    "不写",
    "不能",
    "无法",
    "拒绝",
    "防止",
    "过度承诺",
    "描述成",
)


def check_file(path: Path) -> list[str]:
    errors: list[str] = []
    in_code = False
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for term in ABSOLUTIST_TERMS:
            idx = line.find(term)
            if idx < 0:
                continue
            # Context = the line head (so a cue in the first table cell
            # governs the whole row) plus a window around the term, so
            # "不等于人人都能轻松赚", "不要把它描述成自动赚钱工具" and the
            # ch07 "| 过度承诺 | 承诺…保证涨粉…" row all pass.
            window = line[:20] + " :: " + line[max(0, idx - 12): idx + len(term) + 12]
            if any(cue in window for cue in NEGATION_CUES):
                continue
            errors.append(
                f"{path.relative_to(ROOT)}:{lineno}: absolutist claim '{term}' "
                f"outside negation context: {stripped[:80]}"
            )
    return errors


def main() -> int:
    if not CHAPTER_DIR.is_dir():
        print(f"missing chapter dir: {CHAPTER_DIR}", file=sys.stderr)
        return 2
    errors: list[str] = []
    files = sorted(CHAPTER_DIR.glob("*.md"))
    for path in files:
        errors.extend(check_file(path))
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        print(f"absolutist sweep FAILED: {len(errors)} hit(s) in {len(files)} files", file=sys.stderr)
        return 1
    print(f"absolutist sweep ok: {len(files)} chapter file(s), 0 unguarded money claims")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
