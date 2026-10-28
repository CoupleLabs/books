#!/usr/bin/env python3
"""Regression tests for the growth book's next-round deliverable card tool.

No network, no model, no writes outside disposable temp directories.
"""
import importlib.util
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / "ai-personal-growth/resources/deliverable_card.py"

spec = importlib.util.spec_from_file_location("deliverable_card_tool", TOOL)
assert spec is not None and spec.loader is not None
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def fill_valid_card(directory):
    """Fill a freshly created card so `check` passes.

    The scenario follows the closing summary's own sentence pattern:
    改造一个真实任务, 交付一页模板, 用反馈与记录验证, 沉淀可复用资产。
    """
    card = directory / tool.CARD_FILE
    text = tool.render_card(directory.name)
    values = {
        "真实任务": "团队周报每周手工汇总各项目进度，重复劳动且常漏更新，我想用 AI 改造这条周报工作流",
        "目标对象": "同组 5 位同事和组长，他们每周阅读并补充周报内容",
        "最小交付物": "一页周报模板加一个填表脚本，30 天内交付这一个模板包",
        "验证证据": "改前改后周报耗时对比记录、同事试用后的原话反馈、脚本测试命令与输出",
        "复用资产": "周报提示词模板、填表脚本、一张周报检查清单，下月可直接给其他组复用",
        "反馈入口": "请同事试用后回复一条改进建议，或把某周周报草稿发我对照",
        "停止条件": "连续两周没有同事试用或反馈、脚本验证跑不通时，缩小范围或换题",
    }
    for field, value in values.items():
        marker = f"- {field}："
        start = text.find(marker)
        assert start != -1, f"generated card missing field {field}"
        end = text.index("\n", start)
        text = text[:start] + f"- {field}：{value}" + text[end:]
    card.write_text(text, encoding="utf-8")
    return values


def set_field(directory, field, value):
    card = directory / tool.CARD_FILE
    text = card.read_text(encoding="utf-8")
    marker = f"- {field}："
    start = text.find(marker)
    assert start != -1, field
    end = text.index("\n", start)
    text = text[:start] + f"- {field}：{value}" + text[end:]
    card.write_text(text, encoding="utf-8")


class DeliverableCardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="deliverable-card-test-")
        self.root = pathlib.Path(self.tmp)

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmp, ignore_errors=True)

    def created(self, name="weekly-report-flow"):
        return tool.new_project(name, self.root / "out")

    def test_new_creates_required_files(self):
        directory = self.created()
        for filename in tool.REQUIRED_FILES:
            self.assertTrue((directory / filename).is_file(), filename)
        card = (directory / tool.CARD_FILE).read_text(encoding="utf-8")
        self.assertIn("下一轮可交付成果卡", card)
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
            tool.new_project("weekly-report-flow", self.root / "out")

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
        set_field(directory, "真实任务", "待定")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("真实任务" in e and "占位值" in e for e in errors))

    def test_check_rejects_generic_task_phrase(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "真实任务", "提升 AI 能力，多用工具")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("真实任务" in e and "具体问题" in e for e in errors))

    def test_check_rejects_audience_without_feedback_object(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "目标对象", "只有我自己收藏做参考")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("目标对象" in e and "反馈对象" in e for e in errors))

    def test_check_rejects_kitchen_sink_deliverable(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(
            directory,
            "最小交付物",
            "同时做一个课程、一个产品、一个社群和一套自动化系统",
        )
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("最小交付物" in e for e in errors))

    def test_check_rejects_feeling_only_evidence(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "验证证据", "到时候看感觉，效果好不好自己心里有数")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("验证证据" in e and "主观感受" in e for e in errors))

    def test_check_rejects_non_reusable_asset(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "复用资产", "做完就算了，属于一次性产物")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("复用资产" in e for e in errors))

    def test_check_rejects_lazy_feedback_entry(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "反馈入口", "发出去等点赞就行")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("反馈入口" in e for e in errors))

    def test_check_rejects_never_stop_condition(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "停止条件", "没有停止条件，继续堆功能")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("停止条件" in e for e in errors))

    def test_check_rejects_signal_free_stop_condition(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "停止条件", "看情况再说，说不好")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("停止条件" in e and "可观察信号" in e for e in errors))

    def test_check_warns_when_too_many_thin_answers(self):
        directory = self.created()
        fill_valid_card(directory)
        set_field(directory, "目标对象", "同事")
        set_field(directory, "复用资产", "模板")
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertTrue(any("两项" in w or "还太大" in w for w in warnings))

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
        self.assertIn("真实任务", result.stderr)
        fill_valid_card(directory)
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(directory)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Deliverable card check ok", result.stdout)


if __name__ == "__main__":
    unittest.main()
