#!/usr/bin/env python3
"""Verify the AI Agent card chapter structure in tech-cards-handbook.

The AI Agent chapter holds workflow and runtime-boundary cards rather than
language code samples, so none of the code-extraction verifiers apply to it.
Its documented contract is structural: the chapter README requires every card
to keep the five review sections `问题 / 要点 / 示例 / 坑 / 检查`, one card
title, and a chapter-index entry that names that title.

Until now that contract was only checked by hand, which is why two cards had
drifted out of it. This script turns the manual review into a repeatable
command and fails closed when a card loses a section, reorders the sections,
ships an empty section, or falls out of the chapter index.

Usage:
  python3 scripts/verify_tech_cards_ai_agent.py
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path


BOOK_DIR = Path(__file__).resolve().parents[1] / "tech-cards-handbook"
CHAPTER_DIR = BOOK_DIR / "chapters" / "ai-agent"
CHAPTER_README = CHAPTER_DIR / "README.md"

REQUIRED_SECTIONS = ("问题", "要点", "示例", "坑", "检查")

# Fenced code blocks may contain `#` comments and Markdown-looking text, so
# their content is masked before any heading or label is parsed. Masking keeps
# the line structure (so section order stays comparable) while making a code
# block count as real, non-empty section content.
FENCED_RE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
CODE_PLACEHOLDER = "[code block]"
# `**label**：` at the start of a line. Bullet-prefixed labels are body text,
# not section markers, so the anchor must not allow a list marker first.
BOLD_MARKER_RE = re.compile(r"^\*\*([^*]+)\*\*\s*[:：]", re.MULTILINE)
HEADING_RE = re.compile(r"^(#{1,4})\s+([^\n]+?)\s*$", re.MULTILINE)
KEBAB_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\.md")
INTRO_COUNT_RE = re.compile(r"共\s*(\d+)\s*张")
INDEX_ROW_RE = re.compile(r"^\|\s*(.+?)\s*\|\s*\[([^\]]+)\]\(([^)]+)\)\s*\|$", re.MULTILINE)


@dataclass(frozen=True)
class Section:
    label: str
    body: str
    position: int


@dataclass(frozen=True)
class Card:
    path: Path
    title: str
    sections: dict[str, Section]

    @property
    def missing_sections(self) -> list[str]:
        return [label for label in REQUIRED_SECTIONS if label not in self.sections]

    @property
    def empty_sections(self) -> list[str]:
        return [
            label
            for label in REQUIRED_SECTIONS
            if label in self.sections and not self.sections[label].body.strip()
        ]

    @property
    def section_order(self) -> list[str]:
        return [
            label
            for label, _ in sorted(self.sections.items(), key=lambda item: item[1].position)
        ]


def mask_fenced_code(text: str) -> str:
    """Replace fenced code blocks with a placeholder, keeping line structure.

    A card's `示例` section is usually a fenced block, so the block must count
    as content. Masking instead of deleting keeps every line offset stable,
    which the section-order check compares.
    """
    masked = FENCED_RE.sub(CODE_PLACEHOLDER, text)
    # An unterminated fence still hides the rest of the file from the parser.
    if masked.count("```") % 2 == 1:
        head, _, tail = text.partition("```")
        masked = head + CODE_PLACEHOLDER + tail.replace("```", "")
    return masked


def _heading_section_body(text: str, label: str) -> tuple[str, int] | None:
    """Return the body and offset of a `## label` style section."""
    pattern = re.compile(
        r"^#{2}\s+" + re.escape(label) + r"\s*$(?P<body>.*?)(?=^#{1,2}\s|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if match is None:
        return None
    return match.group("body"), match.start()


def _bold_section_body(text: str, label: str) -> tuple[str, int] | None:
    """Return the body and offset of a `**label**：` style section."""
    pattern = re.compile(
        r"^\*\*" + re.escape(label) + r"\*\*\s*[:：][ \t]*(?P<body>.*?)(?=^\*\*[^*]+\*\*\s*[:：]|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(text)
    if match is None:
        return None
    return match.group("body"), match.start()


def parse_card(path: Path) -> Card:
    """Parse one card into its title and the sections it declares."""
    raw = path.read_text(encoding="utf-8")
    text = mask_fenced_code(raw)

    titles = [match.group(2) for match in HEADING_RE.finditer(text) if len(match.group(1)) == 1]
    title = titles[0] if len(titles) == 1 else ""

    sections: dict[str, Section] = {}
    for label in REQUIRED_SECTIONS:
        found = _heading_section_body(text, label) or _bold_section_body(text, label)
        if found is None:
            continue
        body, position = found
        sections[label] = Section(label=label, body=body, position=position)

    return Card(path=path, title=title, sections=sections)


def read_cards(chapter_dir: Path) -> list[Path]:
    return sorted(path for path in chapter_dir.glob("*.md") if path.name != "README.md")


def read_index_rows(chapter_readme: Path) -> dict[str, str]:
    """Return card filename -> index title from the chapter README table.

    Only links that point at a sibling card in the same directory are index
    entries. The README also links into `../../samples/`, which are shared
    inputs rather than cards of this chapter.
    """
    rows: dict[str, str] = {}
    for title, _label, target in INDEX_ROW_RE.findall(
        chapter_readme.read_text(encoding="utf-8")
    ):
        if "/" in target:
            continue
        filename = Path(target).name
        if filename.endswith(".md") and filename != "README.md":
            rows[filename] = title
    return rows


def verify(chapter_dir: Path = CHAPTER_DIR, chapter_readme: Path = CHAPTER_README) -> list[str]:
    """Return a list of failure descriptions; empty means the chapter is valid."""
    failures: list[str] = []
    cards = read_cards(chapter_dir)

    if not cards:
        return [f"no AI Agent cards found in {chapter_dir.name}/"]

    index_rows = read_index_rows(chapter_readme)
    if not index_rows:
        return ["chapter README has no card index rows"]

    intro_match = INTRO_COUNT_RE.search(chapter_readme.read_text(encoding="utf-8"))
    if intro_match is None:
        failures.append("chapter README does not state a card count")
    elif int(intro_match.group(1)) != len(cards):
        failures.append(
            f"chapter README says {intro_match.group(1)} cards, found {len(cards)}"
        )

    on_disk = {path.name for path in cards}
    for filename in sorted(set(index_rows) - on_disk):
        failures.append(f"chapter README indexes a missing card: {filename}")
    for filename in sorted(on_disk - set(index_rows)):
        failures.append(f"card is not listed in the chapter README index: {filename}")

    for path in cards:
        card = parse_card(path)

        if not KEBAB_RE.fullmatch(path.name):
            failures.append(f"{path.name}: filename is not kebab-case")

        if not card.title:
            failures.append(f"{path.name}: expected exactly one level-1 title")

        for label in card.missing_sections:
            failures.append(f"{path.name}: missing required section '{label}'")

        for label in card.empty_sections:
            failures.append(f"{path.name}: section '{label}' is empty")

        if not card.missing_sections:
            order = card.section_order
            expected = list(REQUIRED_SECTIONS)
            if order != expected:
                failures.append(
                    f"{path.name}: section order is {' -> '.join(order)}, "
                    f"expected {' -> '.join(expected)}"
                )

        indexed_title = index_rows.get(path.name)
        if indexed_title is not None and card.title and indexed_title != card.title:
            failures.append(
                f"{path.name}: chapter README index title '{indexed_title}' "
                f"does not match card title '{card.title}'"
            )

    return failures


def main() -> int:
    failures = verify()
    if failures:
        print("AI Agent card verification failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    card_count = len(read_cards(CHAPTER_DIR))
    print(
        f"verified AI Agent cards: {card_count} card(s) with the "
        f"{'/'.join(REQUIRED_SECTIONS)} sections and a matching chapter index"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
