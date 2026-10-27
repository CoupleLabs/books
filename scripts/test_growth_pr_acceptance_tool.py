#!/usr/bin/env python3
"""Regression tests for the growth book's PR acceptance tool.

No network, no model, no writes outside disposable temp directories.
"""
import importlib.util
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / "ai-personal-growth/resources/pr_acceptance.py"

spec = importlib.util.spec_from_file_location("pr_acceptance_tool", TOOL)
assert spec is not None and spec.loader is not None
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def fill_valid_card(directory):
    """Fill a freshly created card so `check` passes.

    Answers follow the 8.4.4 CSV example: a script that must reject a bad CSV
    while preserving the existing report, checked again with a header-only
    file missing the same column.
    """
    card = directory / tool.CARD_FILE
    text = tool.render_card(directory.name)
    values = {
        "任务名称": "CSV 表头校验修复：缺必需列时拒绝并保留已有报告",
        "任务类型": "练习项目（公开练习题改造）",
        "需求与可改范围": "只改表头校验分支；不动报告生成逻辑与既有测试",
        "修复前复现命令或人工步骤": "python3 fix_reports.py data/missing-col.csv --out reports/weekly.md",
        "修复前的失败记录": "缺必需列的文件未报错退出，生成了字段错位的报告（截图 r1.png）",
        "验收时复现命令或人工步骤": "python3 fix_reports.py data/missing-col.csv --out reports/weekly.md",
        "修复后的结果记录": "命令以非零码退出，reports/weekly.md 内容与修复前一致（截图 r2.png）",
        "关键改动": "在写报告前先校验必需列，缺列立即 raise SystemExit(2)",
        "一个被放弃的方案": "逐行容错跳过坏行——会让缺列错误被静默吞掉",
        "可能破坏的行为": "以前对多余列的宽容行为可能变严格；空表头文件以前能出空报告",
        "回退方式": "revert 该提交即可，无数据迁移",
        "对照 diff 后的修订": "无",
        "先写后看声明": "是",
        "正常输入与预期": "完整两列 CSV → 正常生成报告，字段对齐",
        "拒绝或失败输入与预期": "只有表头、缺必需列的 CSV → 命令失败，已有报告内容不变",
        "受影响旧行为的复查": "重跑旧用例 full.csv 与 extra-col.csv，输出与修复前一致",
        "命令输出与代码版本保留位置": "输出存 acceptance-logs/，版本为提交 8f21c0d",
        "未练过的输入": "只有表头且缺同一必需列的空数据文件 header-only.csv",
        "运行前写下的预期": "命令失败；已有报告内容不变",
        "实际结果与差异解释": "与预期一致：退出码 2，报告未变",
        "失败或修订记录": "无",
        "先写预期声明": "是",
    }
    for field, value in values.items():
        marker = f"- {field}：\n"
        assert marker in text, f"generated card missing field {field}"
        text = text.replace(marker, f"- {field}：{value}\n")
    card.write_text(text, encoding="utf-8")


class PrAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pr-acceptance-test-")
        self.root = pathlib.Path(self.tmp)

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmp, ignore_errors=True)

    def created(self, name="csv-column-guard"):
        return tool.new_project(name, self.root / "out")

    def test_new_creates_required_files(self):
        directory = self.created()
        for filename in tool.REQUIRED_FILES:
            self.assertTrue((directory / filename).is_file(), filename)
        card = (directory / tool.CARD_FILE).read_text(encoding="utf-8")
        self.assertIn("AI 辅助 PR 验收卡", card)
        for field in tool.CARD_FIELDS:
            self.assertIn(f"- {field}：", card)

    def test_new_rejects_path_like_name(self):
        with self.assertRaises(SystemExit):
            tool.new_project("../escape", self.root / "out")
        with self.assertRaises(SystemExit):
            tool.new_project("", self.root / "out")

    def test_new_refuses_non_empty_directory(self):
        self.created()
        with self.assertRaises(SystemExit):
            tool.new_project("csv-column-guard", self.root / "out")

    def test_check_passes_on_filled_card(self):
        directory = self.created()
        fill_valid_card(directory)
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_check_reports_every_field_before_filling(self):
        directory = self.created()
        errors, _ = tool.check_project(directory)
        joined = "\n".join(errors)
        for field in tool.CARD_FIELDS:
            self.assertIn(field, joined)

    def test_check_rejects_placeholder_answers(self):
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "在写报告前先校验必需列，缺列立即 raise SystemExit(2)", "待定"
        )
        card.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("关键改动" in error and "占位值" in error for error in errors))

    def test_check_rejects_bare_no_on_substantive_field(self):
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "在写报告前先校验必需列，缺列立即 raise SystemExit(2)", "无"
        )
        card.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("关键改动" in error and "不能只写" in error for error in errors))

    def test_check_accepts_no_on_allowed_fields(self):
        directory = self.created()
        fill_valid_card(directory)
        errors, _ = tool.check_project(directory)
        self.assertEqual(errors, [])

    def test_check_rejects_mislabeled_task_type(self):
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "练习项目（公开练习题改造）", "一个练习"
        )
        card.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("任务类型" in error for error in errors))

    def test_check_rejects_unto_declaration(self):
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "- 先写后看声明：是", "- 先写后看声明：否，我是先看了 diff 再写的"
        )
        card.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("先写后看声明" in error for error in errors))

    def test_check_warns_on_mismatched_repro_commands(self):
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8")
        text = text.replace(
            "- 验收时复现命令或人工步骤：python3 fix_reports.py data/missing-col.csv --out reports/weekly.md",
            "- 验收时复现命令或人工步骤：python3 fix_reports.py data/another.csv --out reports/weekly.md",
            1,
        )
        card.write_text(text, encoding="utf-8")
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertTrue(any("复现命令" in warning for warning in warnings))

    def test_check_warns_on_identical_before_after_records(self):
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8")
        marker = "- 修复后的结果记录："
        start = text.index(marker)
        end = text.index("\n", start)
        text = text[:start] + "- 修复后的结果记录：缺必需列的文件未报错退出，生成了字段错位的报告（截图 r1.png）" + text[end:]
        card.write_text(text, encoding="utf-8")
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertTrue(any("完全相同" in warning for warning in warnings))

    def test_check_passes_when_repro_differs_with_explanation(self):
        # A differing command that carries its own explanation must not be
        # an error — it stays a warning so the reader consciously justifies it.
        directory = self.created()
        fill_valid_card(directory)
        card = directory / tool.CARD_FILE
        text = card.read_text(encoding="utf-8")
        text = text.replace(
            "- 验收时复现命令或人工步骤：python3 fix_reports.py data/missing-col.csv --out reports/weekly.md",
            "- 验收时复现命令或人工步骤：python3 fix_reports.py data/missing-col.csv --out reports/weekly.md（换到干净检出重跑，理由：原目录混入后续改动）",
            1,
        )
        card.write_text(text, encoding="utf-8")
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertTrue(any("复现命令" in warning for warning in warnings))

    def test_check_fails_on_missing_files(self):
        errors, _ = tool.check_project(self.root / "nonexistent")
        self.assertTrue(any("缺少文件" in error for error in errors))

    def test_cli_check_real_run(self):
        import subprocess

        directory = self.created()
        # Fail-closed: a fresh, unfilled card must exit 1 and name the fields.
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(directory)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("任务名称", result.stderr)
        fill_valid_card(directory)
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(directory)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PR acceptance check ok", result.stdout)


if __name__ == "__main__":
    unittest.main()
