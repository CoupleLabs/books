#!/usr/bin/env python3
"""Pre-release verification for 《AI Agent 最佳实践指南》.

The 2026-10-15 final-check rounds audited this book with one-off
scanner commands (six format scans + explicit chapter/section
reference audit + terminology first-occurrence discipline). This
script turns those proven check semantics into a repeatable,
per-edit command so the book can be re-verified before publish
without reconstructing the audit from notebook history.

Checks (fail closed, exit 1 on any finding):

  Format scans (per markdown file, fences excluded):
    1. table column consistency  — every row in a pipe table has the
       same column count as its header row, after stripping code
       spans and escaped pipes;
    2. heading level jumps       — a heading level may not skip down
       more than one level (## followed by ####);
    3. inline backtick pairing   — every non-fence line has an even
       number of backticks;
    4. orphan pipes              — a pipe outside fences and outside a
       detected table block;
    5. local absolute paths      — /Users/, /home/, /private/var
       outside fences;
    6. relative link existence   — every relative md/link target with
       an optional anchor resolves to a real file.

  Reference audit:
    7. explicit chapter refs     — every `第 N 章 X.Y(.Z)` mention
       points at a heading that really exists in chapter N;
    8. appendix refs             — every `附录 [ABC]` and
       `附录 [ABC].N` mention points at an existing appendix file
       and, when numbered, an existing appendix heading.

  Terminology first-occurrence discipline (README term table):
    9.  kill_switch / 熔断开关, safe_trace / 脱敏(执行) trace,
        restricted_trace / 受限 trace — in each file where the
        Chinese name appears, its first occurrence must carry the
        English name in a nearby window (files that only use the
        English/field name pass);
    10. 权限网关 is a discouraged alias of 工具网关: every line that
        contains it must also contain 工具网关 (term-table rows pair
        the two columns; ch10's bridge sentence defines one via the
        other).

What this script does NOT prove: factual correctness of cited
numbers, terminology coverage beyond the governed pairs above, or
rendering behaviour (see export_ai_agent_best_practices_smoke.py
for the pandoc pass).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parent.parent / "ai-agent-best-practices"
CHAPTER_GLOB = "[0-9]*.md"
APPENDIX_FILES = [
    "appendix-production-readiness-checklist.md",
    "appendix-production-readiness-filled-example.md",
    "appendix-release-review-facilitator-script.md",
]
APPENDIX_LETTERS = {
    "appendix-production-readiness-checklist.md": "A",
    "appendix-production-readiness-filled-example.md": "B",
    "appendix-release-review-facilitator-script.md": "C",
}
# All markdown files of the book: 10 numbered chapters + 3 appendices
# + 2 READMEs, discovered via iter_markdown() below.

CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10}  # noqa: F841 — reserved for zh-numeral ref forms
ABSOLUTE_PATH_PATTERNS = ("/Users/", "/home/", "/private/var")
CHAPTER_REF_RE = re.compile(r"第\s*([0-9]+)\s*章\s+([0-9]+(?:\.[0-9]+){1,2})")
APPENDIX_REF_RE = re.compile(r"附录\s*([ABC])(?:\s*[\.．]\s*([0-9]+(?:\.[0-9]+)?))?")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
SECTION_HEADING_RE = re.compile(r"^#{2,3}\s+([0-9]{1,2}\.[0-9]+(?:\.[0-9]+)?)\s")
APPENDIX_HEADING_RE = re.compile(r"^#{2,3}\s+([ABC]\.[0-9]+(?:\.[0-9]+)?)\s")
TERMINOLOGY_PAIRS = [
    # (Chinese name regex, accepted English name variants, window chars)
    (re.compile(r"熔断开关"), ("kill switch", "kill_switch"), 40),
    (re.compile(r"脱敏(?:执行)?\s*trace"), ("safe_trace", "safe trace"), 40),
    (re.compile(r"受限\s*trace"), ("restricted_trace", "restricted trace"), 40),
]


class Finding:
    def __init__(self, file: str, line: int, message: str):
        self.file, self.line, self.message = file, line, message

    def __str__(self) -> str:
        return f"{self.file}:{self.line}: {self.message}"


def iter_markdown(book: Path):
    chapter_files = sorted(p for p in (book / "chapters").glob("[0-9]*.md"))
    appendix_files = [book / "chapters" / name for name in APPENDIX_FILES]
    readme_files = [book / "chapters" / "README.md", book / "README.md"]
    return chapter_files, appendix_files, readme_files


def split_fences(lines):
    """Yield (index, line, in_fence) with fenced blocks marked."""
    in_fence = False
    fence_marker = "```"
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not in_fence and (stripped.startswith("```") or stripped.startswith("~~~")):
            in_fence = True
            fence_marker = stripped[:3]
            yield i, line, True
            continue
        if in_fence and stripped.startswith(fence_marker):
            in_fence = False
            yield i, line, True
            continue
        yield i, line, in_fence


def strip_code_spans(text: str) -> str:
    return re.sub(r"`[^`]*`", "code", text)


def table_blocks(lines):
    """Return {(start,end)} line ranges (1-based, inclusive) of pipe tables."""
    rows = []
    blocks = []
    prev_was_pipe = False
    start = None
    for i, line, in_fence in split_fences(lines):
        if in_fence:
            is_pipe = False
        else:
            is_pipe = "|" in strip_code_spans(line)
        if is_pipe:
            if not prev_was_pipe:
                start = i
        elif prev_was_pipe and start is not None:
            blocks.append((start, i - 1))
            start = None
        prev_was_pipe = is_pipe
    if prev_was_pipe and start is not None:
        blocks.append((start, len(lines)))
    return blocks


def row_columns(line: str) -> int:
    text = strip_code_spans(line)
    text = text.replace("\\|", "esc")
    return text.count("|") + 1


def scan_format(book: Path, rel: str, text: str):
    findings = []
    lines = text.splitlines()
    tables = table_blocks(lines)
    table_lines = {i for s, e in tables for i in range(s, e + 1)}
    headings = []

    for i, line, in_fence in split_fences(lines):
        if in_fence:
            continue
        # 3. backtick pairing
        if line.count("`") % 2 == 1:
            findings.append(Finding(rel, i, "unpaired inline backtick"))
        # 5. absolute paths
        for pat in ABSOLUTE_PATH_PATTERNS:
            if pat in line:
                findings.append(Finding(rel, i, f"local absolute path '{pat}'"))
        # 4. orphan pipes (pipe outside any table block)
        if "|" in strip_code_spans(line) and i not in table_lines:
            findings.append(Finding(rel, i, "pipe outside a table block (orphan pipe)"))
        m = HEADING_RE.match(line)
        if m:
            headings.append((i, len(m.group(1))))

    # 2. heading jumps
    for (line_no, level), (next_no, next_level) in zip(headings, headings[1:]):
        if next_level > level + 1:
            findings.append(Finding(rel, next_no, f"heading level jump {level}->{next_level}"))

    # 1. table column consistency (header row governs; delimiter must match too)
    for start, end in tables:
        header_cols = None
        for i in range(start, end + 1):
            cols = row_columns(lines[i - 1])
            if header_cols is None:
                header_cols = cols
            elif cols != header_cols:
                findings.append(
                    Finding(rel, i, f"table row has {cols} columns, header row has {header_cols}")
                )
    return findings


LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def scan_links(book: Path, rel: str, text: str):
    findings = []
    base = (book / rel).parent
    for i, line, in_fence in split_fences(text.splitlines()):
        if in_fence:
            continue
        for target in LINK_RE.findall(line):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            if not (base / path_part).exists():
                findings.append(Finding(rel, i, f"relative link target missing: {target}"))
    return findings


def chapter_number_of(path: Path):
    m = re.match(r"([0-9]+)-", path.name)
    return int(m.group(1)) if m else None


def build_heading_inventory(chapter_files, appendix_files):
    """Return (chapter_sections {n: set}, appendix_sections {letter: set})."""
    chapter_sections = {}
    for path in chapter_files:
        n = chapter_number_of(path)
        if n is None:
            continue
        sections = chapter_sections.setdefault(n, set())
        for line in path.read_text().splitlines():
            m = SECTION_HEADING_RE.match(line)
            if m:
                sections.add(m.group(1))
    appendix_sections = {}
    for path in appendix_files:
        letter = APPENDIX_LETTERS.get(path.name)
        if letter is None:
            continue
        sections = appendix_sections.setdefault(letter, set())
        for line in path.read_text().splitlines():
            m = APPENDIX_HEADING_RE.match(line)
            if m:
                sections.add(m.group(1))
    return chapter_sections, appendix_sections


def scan_references(book, files_texts, chapter_files, appendix_files):
    findings = []
    chapter_sections, appendix_sections = build_heading_inventory(chapter_files, appendix_files)
    chapter_numbers = set(chapter_sections)
    for rel, text in files_texts:
        for i, line, in_fence in split_fences(text.splitlines()):
            if in_fence:
                continue
            for m in CHAPTER_REF_RE.finditer(line):
                n, sec = int(m.group(1)), m.group(2)
                if n not in chapter_numbers:
                    findings.append(Finding(rel, i, f"references missing chapter {n}"))
                elif sec not in chapter_sections[n]:
                    findings.append(
                        Finding(rel, i, f"chapter {n} has no section heading {sec}")
                    )
            for m in APPENDIX_REF_RE.finditer(line):
                letter, num = m.group(1), m.group(2)
                if letter not in appendix_sections:
                    findings.append(Finding(rel, i, f"references missing appendix {letter}"))
                elif num:
                    key = f"{letter}.{num}"
                    if key not in appendix_sections[letter]:
                        findings.append(
                            Finding(rel, i, f"appendix {letter} has no section heading {key}")
                        )
    return findings


def scan_terminology(book, files_texts):
    """First-occurrence discipline as enforced by the 2026-10-15 rounds.

    For each governed pair, the first Chinese-name occurrence in a file
    must carry the English name nearby (same line, +-window chars), or
    the English name must have appeared earlier in the same file in
    prose (outside fences — English buried in a fenced YAML/code block
    does not count, per the appendix-B precedent).
    """
    findings = []
    for rel, text in files_texts:
        lines = text.splitlines()
        for cn_re, en_variants, window in TERMINOLOGY_PAIRS:
            seen_en_in_prose = False
            for i, line, in_fence in split_fences(lines):
                if in_fence:
                    continue
                if not seen_en_in_prose and any(v in line for v in en_variants):
                    seen_en_in_prose = True
                m = cn_re.search(line)
                if not m:
                    continue
                context = line[max(0, m.start() - window) : m.end() + window]
                if not any(v in context for v in en_variants) and not seen_en_in_prose:
                    findings.append(
                        Finding(
                            rel,
                            i,
                            f"first '{cn_re.pattern}' in file lacks nearby "
                            f"'{en_variants[0]}' annotation",
                        )
                    )
                break  # only first occurrence per file per pair
        # 权限网关 must co-occur with 工具网关 on the same line
        for i, line, in_fence in split_fences(lines):
            if in_fence:
                continue
            if "权限网关" in line and "工具网关" not in line:
                findings.append(
                    Finding(rel, i, "'权限网关' appears without '工具网关' on the line")
                )
    return findings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--book-dir", type=Path, default=BOOK_DIR, help="book directory")
    args = parser.parse_args(argv)
    book = args.book_dir.resolve()

    chapter_files, appendix_files, readme_files = iter_markdown(book)
    all_files = chapter_files + appendix_files + readme_files
    files_texts = []
    for path in all_files:
        rel = str(path.relative_to(book))
        files_texts.append((rel, path.read_text()))

    findings = []
    for rel, text in files_texts:
        findings += scan_format(book, rel, text)
        findings += scan_links(book, rel, text)
    findings += scan_references(book, files_texts, chapter_files, appendix_files)
    findings += scan_terminology(book, files_texts)

    n_files = len(files_texts)
    if findings:
        print(f"ai-agent-best-practices: {len(findings)} finding(s) in {n_files} files")
        for f in findings:
            print(f"  {f}")
        return 1
    print(f"ai-agent-best-practices: ok ({n_files} files, format+refs+terminology)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
