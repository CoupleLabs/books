#!/usr/bin/env python3
"""Regression tests for verify_tech_cards_ai_agent.py.

The verifier protects the AI Agent card contract (five review sections, one
title, chapter-index agreement). These tests use disposable local fixtures so
a broken rule is caught without touching the real manuscript.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
from pathlib import Path

SCRIPT_PATH = Path(__file__).with_name("verify_tech_cards_ai_agent.py")


def load_verifier():
    spec = importlib.util.spec_from_file_location("verify_tech_cards_ai_agent", SCRIPT_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SCRIPT_PATH}")
    module = importlib.util.module_from_spec(spec)
    # Register before executing: the dataclasses in the verifier resolve their
    # own annotations through sys.modules on the running Python version.
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def valid_card(title: str = "A valid card") -> str:
    return (
        f"# {title}\n\n"
        "**问题**：why this matters\n\n"
        "**要点**：the key point\n\n"
        "**示例**：\n\n"
        "```text\n"
        "observation -> decision\n"
        "```\n\n"
        "**坑**：the trap\n\n"
        "**检查**：the check\n"
    )


def seed_chapter(book: Path, cards: dict[str, str], index_titles: dict[str, str] | None = None) -> Path:
    """Create a chapter fixture and return the chapter README path."""
    chapter = book / "chapters" / "ai-agent"
    write(chapter / "README.md", "# AI Agent\n\n本目录按“一张卡片一个 Markdown 文件”维护，共 "
          f"{len(cards)} 张。\n\n## 阅读顺序\n\n| 卡片 | 文件 |\n|---|---|\n")
    titles = index_titles if index_titles is not None else {name: "A valid card" for name in cards}
    readme = (chapter / "README.md").read_text(encoding="utf-8")
    for name in cards:
        write(chapter / name, cards[name])
        readme += f"| {titles.get(name, 'A valid card')} | [{name}]({name}) |\n"
    write(chapter / "README.md", readme)
    return chapter / "README.md"


def run_verifier(module, chapter: Path, readme: Path) -> tuple[int, str]:
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = module.verify(chapter, readme)
    return (1 if code else 0), "\n".join(code)


def test_valid_chapter_passes(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        readme = seed_chapter(book, {"a-valid-card.md": valid_card()})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 0, output


def test_missing_section_fails(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        body = valid_card().replace("**坑**：the trap\n\n", "")
        readme = seed_chapter(book, {"a-valid-card.md": body})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "missing required section '坑'" in output


def test_empty_section_fails(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        body = valid_card().replace("**检查**：the check", "**检查**：")
        readme = seed_chapter(book, {"a-valid-card.md": body})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "section '检查' is empty" in output


def test_reordered_sections_fail(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        body = valid_card().replace(
            "**要点**：the key point\n\n**示例**：",
            "**示例**：",
        ).replace(
            "```text\nobservation -> decision\n```\n\n**坑**：the trap",
            "```text\nobservation -> decision\n```\n\n**要点**：the key point\n\n**坑**：the trap",
        )
        readme = seed_chapter(book, {"a-valid-card.md": body})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "section order is" in output


def test_heading_form_card_passes(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        body = (
            "# A heading card\n\n"
            "## 问题\n\nwhy\n\n"
            "## 要点\n\npoint\n\n"
            "## 示例\n\n```text\nexample\n```\n\n"
            "## 坑\n\ntrap\n\n"
            "## 检查\n\ncheck\n"
        )
        readme = seed_chapter(book, {"a-heading-card.md": body}, {"a-heading-card.md": "A heading card"})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 0, output


def test_code_fence_marker_is_not_a_section(module) -> None:
    """A `**检查**` line inside a code block must not satisfy the contract."""
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        body = (
            "# A card\n\n"
            "**问题**：why\n\n"
            "**要点**：point\n\n"
            "**示例**：\n\n"
            "```text\n"
            "**检查**：this is sample text, not a section\n"
            "```\n\n"
            "**坑**：trap\n"
        )
        readme = seed_chapter(book, {"a-card.md": body}, {"a-card.md": "A card"})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "missing required section '检查'" in output


def test_card_missing_from_index_fails(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        readme = seed_chapter(
            book,
            {
                "a-valid-card.md": valid_card("First card"),
                "b-valid-card.md": valid_card("Second card"),
            },
            {"a-valid-card.md": "First card", "b-valid-card.md": "Second card"},
        )
        readme.write_text(
            readme.read_text(encoding="utf-8").replace(
                "| Second card | [b-valid-card.md](b-valid-card.md) |\n", ""
            ),
            encoding="utf-8",
        )
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "card is not listed in the chapter README index: b-valid-card.md" in output


def test_index_title_mismatch_fails(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        readme = seed_chapter(
            book,
            {"a-valid-card.md": valid_card("Actual card title")},
            {"a-valid-card.md": "Different index title"},
        )
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "does not match card title" in output


def test_sample_links_are_not_index_entries(module) -> None:
    """Links into ../../samples/ are shared inputs, not chapter cards."""
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        readme = seed_chapter(book, {"a-valid-card.md": valid_card()})
        readme.write_text(
            readme.read_text(encoding="utf-8")
            + "\n| 样本 | [../../samples/shared.md](../../samples/shared.md) |\n",
            encoding="utf-8",
        )
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 0, output


def test_index_count_drift_fails(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        readme = seed_chapter(book, {"a-valid-card.md": valid_card()})
        readme.write_text(
            readme.read_text(encoding="utf-8").replace("共 1 张", "共 2 张"),
            encoding="utf-8",
        )
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "chapter README says 2 cards, found 1" in output


def test_non_kebab_filename_fails(module) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / "tech-cards-handbook"
        readme = seed_chapter(book, {"Bad_Name.md": valid_card()}, {"Bad_Name.md": "A valid card"})
        code, output = run_verifier(module, readme.parent, readme)

    assert code == 1
    assert "filename is not kebab-case" in output


def main() -> int:
    module = load_verifier()
    tests = [
        test_valid_chapter_passes,
        test_missing_section_fails,
        test_empty_section_fails,
        test_reordered_sections_fail,
        test_heading_form_card_passes,
        test_code_fence_marker_is_not_a_section,
        test_card_missing_from_index_fails,
        test_index_title_mismatch_fails,
        test_sample_links_are_not_index_entries,
        test_index_count_drift_fails,
        test_non_kebab_filename_fails,
    ]
    for test in tests:
        test(module)
        print(f"ok {test.__name__}")
    print(f"verify_tech_cards_ai_agent regression tests ok: {len(tests)} test(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
