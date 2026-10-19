#!/usr/bin/env python3
"""Fixture-based regressions for verify_ai_agent_best_practices.

Every case below is a real false positive or semantics gap this
scanner hit during its first run against the book (2026-10-19):

  - appendix files double-scanned when chapters glob was ``*.md``;
  - appendix letter derived from filename prefix ("P"/"F"/"R")
    instead of the A/B/C mapping, so every 附录 A/B/C ref looked
    "missing";
  - numbered appendix refs stored bare ("4") but inventories keyed
    "C.4", so the one real `附录 C.4` ref flagged missing;
  - terminology window sliced the RAW line with offsets taken from
    the code-span-stripped line, missing annotations that sit
    inside backticks (`kill_switch`);
  - English name appearing earlier in the same file (prose, outside
    fences) satisfies first-occurrence discipline — but English
    buried in a fenced YAML block does NOT count (appendix-B
    precedent from the 2026-10-15 audit);
  - 脱敏 trace inside a code span (`` `脱敏 trace` ``) still counts
    as a first occurrence — governance text quotes the term.

Fixtures are tiny synthetic books; no repository files are touched.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

import verify_ai_agent_best_practices as checker


def make_book(root: Path) -> Path:
    book = root / "ai-agent-best-practices"
    (book / "chapters").mkdir(parents=True)
    (book / "chapters" / "README.md").write_text("# 章节目录\n")
    (book / "README.md").write_text("# AI Agent 最佳实践指南\n")
    return book


class ScannerRegressionTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="aabp-verify-test-")
        self.root = Path(self._tmp)
        self.book = make_book(self.root)
        self.addCleanup(shutil.rmtree, self._tmp, ignore_errors=True)

    def chapter(self, name: str, text: str) -> None:
        (self.book / "chapters" / name).write_text(text)

    def appendix(self, filename: str, text: str) -> None:
        (self.book / "chapters" / filename).write_text(text)

    def run_scanner(self):
        """Run main() against the fixture book; return (exit, findings text)."""
        import contextlib, io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checker.main(["--book-dir", str(self.book)])
        return code, buf.getvalue()

    def test_healthy_book_passes(self):
        self.chapter(
            "01-introduction.md",
            "# AI Agent 最佳实践指南\n\n## 1.1 开始\n\n正文一行。\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md",
            "# 附录\n\n## A.1 使用方式\n\n见附录 B 与附录 C.4。\n",
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md",
            "# 附录\n\n## B.1 场景\n\n正文。\n",
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md",
            "# 附录\n\n## C.1 适用场景\n\n## C.4 60 分钟深度评审脚本\n\n结论模板。\n",
        )
        code, out = self.run_scanner()
        self.assertEqual(0, code, out)
        self.assertIn("ok", out)

    def test_appendix_not_double_scanned(self):
        # Pre-fix bug: chapters glob *.md picked appendices up twice.
        self.chapter("01-introduction.md", "# t\n\n## 1.1 a\n\n正文。\n")
        self.appendix(
            "appendix-production-readiness-checklist.md",
            "# 附录\n\n## A.1 使用\n\n正文。\n",
        )
        self.appendix("appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场\n\nx\n")
        self.appendix("appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n")
        chapter_files, appendix_files, readme_files = checker.iter_markdown(self.book)
        names = [p.name for p in chapter_files]
        self.assertNotIn("appendix-production-readiness-checklist.md", names)
        self.assertEqual(3, len(appendix_files))

    def test_appendix_letter_mapping(self):
        # Pre-fix bug: filename prefix "P"/"F"/"R" != A/B/C, refs looked missing.
        self.chapter("01-introduction.md", "# t\n\n## 1.1 a\n\n见附录 A、附录 B.1、附录 C。\n")
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(0, code, out)

    def test_numbered_appendix_ref_keyed_with_letter(self):
        # Pre-fix bug: inventory keys are "C.4", bare "4" never matches.
        self.chapter("01-introduction.md", "# t\n\n## 1.1 a\n\n见附录 C.4。\n")
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md",
            "# 附录\n\n## C.1 场\n\n## C.4 60 分钟深度评审脚本\n\nx\n",
        )
        code, out = self.run_scanner()
        self.assertEqual(0, code, out)

    def test_numbered_appendix_ref_missing_section_fails(self):
        self.chapter("01-introduction.md", "# t\n\n## 1.1 a\n\n见附录 C.9。\n")
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("no section heading C.9", out)

    def test_english_annotation_inside_backticks_counts(self):
        # Pre-fix bug: window offsets came from stripped line but sliced
        # raw line, so `kill_switch` inside code spans was invisible.
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n| 字段 | 场景 |\n|---|---|\n"
            "| `fallback_path` | `kill_switch` 触发、熔断开关（即 kill switch）开启 |\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(0, code, out)

    def test_english_earlier_in_prose_satisfies_first_occurrence(self):
        # ch10 precedent: `kill_switch` field explained earlier in prose.
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n先说 `kill_switch` 字段的含义。\n\n"
            "本节的“熔断开关”是同一个机制。\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(0, code, out)

    def test_english_only_inside_fence_does_not_count(self):
        # Appendix-B precedent: English inside a fenced YAML block is not
        # a prose first-occurrence bridge.
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n```yaml\nsafe_trace_links: []\n```\n\n"
            "失败样本附上脱敏 trace 链接。\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("safe_trace", out)

    def test_real_gap_fails_closed(self):
        # The one true gap the first full run found (ch7 style).
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n把工具风险分级、脱敏执行 trace、审计日志串成闭环。\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("脱敏", out)

    def test_permission_gateway_alias_requires_pairing(self):
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n不要把权限网关单独当概念使用。\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("权限网关", out)

    def test_table_column_mismatch_fails(self):
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n| a | b |\n|---|---|\n| only-one |\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("columns", out)

    def test_pipe_inside_code_span_is_not_orphan(self):
        self.chapter(
            "01-introduction.md",
            "# t\n\n## 1.1 a\n\n使用 `a|b` 这样的枚举写法。\n",
        )
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(0, code, out)

    def test_heading_level_jump_fails(self):
        self.chapter("01-introduction.md", "# t\n\n## 1.1 a\n\n#### skipped\n")
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("heading level jump", out)

    def test_chapter_ref_to_missing_section_fails(self):
        self.chapter(
            "01-introduction.md", "# t\n\n## 1.1 a\n\n见第 2 章 2.9 的说明。\n"
        )
        self.chapter("02-design-principles.md", "# t\n\n## 2.1 b\n\nx\n")
        self.appendix(
            "appendix-production-readiness-checklist.md", "# 附录\n\n## A.1 使用\n\nx\n"
        )
        self.appendix(
            "appendix-production-readiness-filled-example.md", "# 附录\n\n## B.1 场景\n\nx\n"
        )
        self.appendix(
            "appendix-release-review-facilitator-script.md", "# 附录\n\n## C.1 场\n\nx\n"
        )
        code, out = self.run_scanner()
        self.assertEqual(1, code)
        self.assertIn("no section heading 2.9", out)


if __name__ == "__main__":
    unittest.main()
