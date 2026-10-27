#!/usr/bin/env python3
"""Regression tests for the growth book's pilot pricing tool.

No network, no model, no writes outside disposable temp directories.
"""
import importlib.util
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / "ai-personal-growth/resources/pilot_pricing.py"

spec = importlib.util.spec_from_file_location("pilot_pricing_tool", TOOL)
assert spec is not None and spec.loader is not None
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


def fill_valid_project(directory):
    """Fill a freshly created project so `check` passes.

    Rewrites the generated files from scratch so the helper is idempotent.
    Numbers follow the 7.7 example: 5 h/week * 200 yuan/h * 4 weeks = 4000.
    """
    estimate = directory / pilot.ESTIMATE_FILE
    text = pilot.render_estimate(directory.name)
    values = {
        "每周为客户节省（小时）": "5",
        "客户人力成本（元/小时）": "200",
        "每月按多少周估算": "4",
        "每月为客户节省（元）": "4000",
        "价值依据": "客户运营口头估计每周手工整理约 5 小时，人力成本按其招聘口径 200 元/小时",
    }
    for field, value in values.items():
        text = text.replace(f"- {field}：\n", f"- {field}：{value}\n")
    estimate.write_text(text, encoding="utf-8")

    card = directory / pilot.CARD_FILE
    text = pilot.render_card(directory.name)
    values = {
        "试点对象": "每周手工整理客服记录超过 5 小时的小电商团队",
        "试点周期": "2 周",
        "交付结果": "一条把客服记录整理成周报的半自动流程和第一份周报",
        "客户需要提供": "3 份脱敏客服记录、30 分钟流程访谈、一次验收反馈",
        "我不做什么": "不做全自动客服机器人，不接入生产系统，不承诺长期维护",
        "验收方式": "周报可直接用于周会；整理时间从 5 小时降到 1 小时以内",
        "试点价格": "1500 元/月（早期试点价，两周期满恢复标准价）",
        "试点结束决策": "客户愿继续付费则转标准服务包，否则复盘后停止或改方向",
    }
    for field, value in values.items():
        text = text.replace(f"- {field}：\n", f"- {field}：{value}\n")
    card.write_text(text, encoding="utf-8")


class PilotPricingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pilot-pricing-test-")
        self.root = pathlib.Path(self.tmp)

    def tearDown(self):
        for path in sorted(self.root.rglob("*"), reverse=True):
            if path.is_file():
                path.chmod(0o644)
        import shutil

        shutil.rmtree(self.tmp, ignore_errors=True)

    def created(self, name="weekly-report-flow"):
        return pilot.new_project(name, self.root / "out")

    def test_new_creates_required_files(self):
        directory = self.created()
        for filename in pilot.REQUIRED_FILES:
            self.assertTrue((directory / filename).is_file(), filename)
        self.assertIn("价值核算", (directory / pilot.ESTIMATE_FILE).read_text(encoding="utf-8"))
        self.assertIn("试点报价卡", (directory / pilot.CARD_FILE).read_text(encoding="utf-8"))

    def test_new_rejects_path_like_name(self):
        with self.assertRaises(SystemExit):
            pilot.new_project("../escape", self.root / "out")
        with self.assertRaises(SystemExit):
            pilot.new_project("", self.root / "out")

    def test_new_refuses_non_empty_directory(self):
        directory = self.created()
        with self.assertRaises(SystemExit):
            pilot.new_project("weekly-report-flow", self.root / "out")

    def test_check_passes_on_filled_project(self):
        directory = self.created()
        fill_valid_project(directory)
        errors, warnings = pilot.check_project(directory)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_check_reports_every_field_before_filling(self):
        directory = self.created()
        errors, _ = pilot.check_project(directory)
        joined = "\n".join(errors)
        for field in pilot.ESTIMATE_FIELDS:
            self.assertIn(field, joined)
        for field in pilot.CARD_FIELDS:
            self.assertIn(field, joined)

    def test_check_rejects_placeholder_evidence(self):
        directory = self.created()
        fill_valid_project(directory)
        estimate = directory / pilot.ESTIMATE_FILE
        text = estimate.read_text(encoding="utf-8").replace(
            "客户运营口头估计每周手工整理约 5 小时，人力成本按其招聘口径 200 元/小时",
            "待定",
        )
        estimate.write_text(text, encoding="utf-8")
        errors, _ = pilot.check_project(directory)
        self.assertTrue(any("价值依据" in error for error in errors))

    def test_check_rejects_inconsistent_arithmetic(self):
        directory = self.created()
        fill_valid_project(directory)
        estimate = directory / pilot.ESTIMATE_FILE
        text = estimate.read_text(encoding="utf-8").replace(
            "- 每月为客户节省（元）：4000", "- 每月为客户节省（元）：5000"
        )
        estimate.write_text(text, encoding="utf-8")
        errors, _ = pilot.check_project(directory)
        self.assertTrue(any("算式不一致" in error for error in errors))
        self.assertTrue(any("4000.00" in error for error in errors))

    def test_check_accepts_rounding_within_tolerance(self):
        # 4000.4 vs recomputed 4000 is a rounding-level difference (< 0.5).
        directory = self.created()
        fill_valid_project(directory)
        estimate = directory / pilot.ESTIMATE_FILE
        text = estimate.read_text(encoding="utf-8").replace(
            "- 每月为客户节省（元）：4000", "- 每月为客户节省（元）：4000.4"
        )
        estimate.write_text(text, encoding="utf-8")
        errors, _ = pilot.check_project(directory)
        self.assertEqual(errors, [])

    def test_check_rejects_bad_numbers(self):
        directory = self.created()
        fill_valid_project(directory)
        estimate = directory / pilot.ESTIMATE_FILE
        text = estimate.read_text(encoding="utf-8")
        text = text.replace("- 客户人力成本（元/小时）：200", "- 客户人力成本（元/小时）：零")
        text = text.replace("- 每月按多少周估算：4", "- 每月按多少周估算：8")
        estimate.write_text(text, encoding="utf-8")
        errors, _ = pilot.check_project(directory)
        self.assertTrue(any("客户人力成本（元/小时）”必须是正数" in error for error in errors))
        self.assertTrue(any("每月按多少周估算”必须是 1 到 5.5" in error for error in errors))

    def test_check_rejects_price_without_pilot_label(self):
        directory = self.created()
        fill_valid_project(directory)
        card = directory / pilot.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "1500 元/月（早期试点价，两周期满恢复标准价）", "1500 元/月"
        )
        card.write_text(text, encoding="utf-8")
        errors, _ = pilot.check_project(directory)
        self.assertTrue(any("未标明是试点价" in error for error in errors))

    def test_check_warns_when_price_exceeds_monthly_saving(self):
        directory = self.created()
        fill_valid_project(directory)
        card = directory / pilot.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "1500 元/月（早期试点价，两周期满恢复标准价）",
            "4500 元/月（早期试点价）",
        )
        card.write_text(text, encoding="utf-8")
        errors, warnings = pilot.check_project(directory)
        self.assertEqual(errors, [])
        self.assertTrue(any("高于每月为客户节省" in warning for warning in warnings))

    def test_check_rejects_boundary_none(self):
        directory = self.created()
        fill_valid_project(directory)
        card = directory / pilot.CARD_FILE
        text = card.read_text(encoding="utf-8").replace(
            "不做全自动客服机器人，不接入生产系统，不承诺长期维护", "无"
        )
        card.write_text(text, encoding="utf-8")
        errors, _ = pilot.check_project(directory)
        self.assertTrue(any("我不做什么" in error for error in errors))

    def test_cli_new_and_check_pass(self):
        import subprocess

        out = self.root / "cli-out"
        result = subprocess.run(
            [sys.executable, str(TOOL), "new", "cli-flow", "--output", str(out)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        fill_valid_project(out / "cli-flow")
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(out / "cli-flow")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pilot pricing check ok", result.stdout)

    def test_cli_check_fails_on_bad_project(self):
        import subprocess

        out = self.root / "cli-out"
        subprocess.run(
            [sys.executable, str(TOOL), "new", "cli-flow", "--output", str(out)],
            capture_output=True,
            text=True,
        )
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(out / "cli-flow")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAILED", result.stderr)


if __name__ == "__main__":
    unittest.main()
