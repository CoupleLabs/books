#!/usr/bin/env python3
"""Regression tests for the growth book's creative project tool.

No network, no model, no writes outside disposable temp directories.
"""
import importlib.util
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / "ai-personal-growth/resources/creative.py"

spec = importlib.util.spec_from_file_location("creative_tool", TOOL)
assert spec is not None and spec.loader is not None
creative = importlib.util.module_from_spec(spec)
spec.loader.exec_module(creative)


def fill_valid_project(directory):
    """Fill a freshly created project so `check` passes.

    Rewrites the generated files from scratch so the helper is idempotent:
    calling it again restores a project that a test mutated.
    """
    brief = directory / creative.BRIEF_FILE
    text = creative.render_brief(directory.name, "short-video", ["copyright", "claims", "privacy"])
    values = {
        "目标用户": "有 3 年以上开发经验、想第一次把 Agent 接进日常任务的程序员",
        "目标结果": "看完后能照着做一次最小 Agent 工作流",
        "时间约束": "单个晚上 2 小时",
        "预算约束": "只用免费工具",
        "技术约束": "本地可运行，不接生产系统",
        "风格约束": "讲人话，不讲框架术语",
        "平台约束": "60 秒竖屏视频",
        "禁区": "不承诺收益，不冒充真实用户案例",
        "成功标准": "至少 1 名目标观众能复述步骤并当天试一次",
    }
    for field, value in values.items():
        text = text.replace(f"- {field}：\n", f"- {field}：{value}\n")
    brief.write_text(text, encoding="utf-8")

    scorecard = directory / creative.SCORECARD_FILE
    text = creative.render_scorecard(directory.name)
    text = text.replace(
        "| 1 |  |  |  |  |  |",
        "| 1 | 痛点型：先讲没 Agent 时最痛的一步 | 新手、没搭过环境 | 变成功能介绍 | 4 | 保留：贴近当下处境 |",
    )
    text = text.replace(
        "| 2 |  |  |  |  |  |",
        "| 2 | 演示型：屏幕录制跑一遍任务 | 有终端、会装依赖 | 演示失败就没有说服力 | 5 | 保留：可验证 |",
    )
    text = text.replace(
        "| 3 |  |  |  |  |  |",
        "| 3 | 反常识型：讲 Agent 会做错什么 | 有踩坑经验 | 需要真实失败案例 | 2 | 淘汰：无可核验素材 |",
    )
    text = text.replace("选中方向（只填一个编号）：__", "选中方向（只填一个编号）：2")
    scorecard.write_text(text, encoding="utf-8")

    review = directory / creative.RISK_REVIEW_FILE
    text = creative.render_risk_review(
        directory.name, ["copyright", "claims", "privacy"]
    )
    text = text.replace(
        "| copyright |  |  |  |", "| copyright | 通过 | 自绘画面与自制字幕 | 已确认 |"
    )
    text = text.replace(
        "| claims |  |  |  |", "| claims | 通过 | 不做收益承诺 | 已确认 |"
    )
    text = text.replace(
        "| privacy |  |  |  |", "| privacy | 通过 | 画面不出现真实人脸与姓名 | 已确认 |"
    )
    review.write_text(text, encoding="utf-8")


class CreativeToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="creative-test-")
        self.root = pathlib.Path(self.tmp)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def make_project(self, name="demo", risks=("copyright", "claims", "privacy")):
        target = creative.new_project(
            name, "short-video", list(risks), self.root
        )
        return target

    def test_new_creates_the_four_artefacts_plus_state(self):
        target = self.make_project()
        for filename in creative.REQUIRED_FILES:
            self.assertTrue((target / filename).is_file(), filename)
        errors, warnings = creative.check_project(target)
        self.assertTrue(errors, "an unfilled project must not pass")

    def test_filled_project_passes(self):
        target = self.make_project()
        fill_valid_project(target)
        errors, warnings = creative.check_project(target)
        self.assertEqual([], errors)
        self.assertEqual([], warnings)

    def test_vague_audience_and_placeholder_rejected(self):
        target = self.make_project()
        fill_valid_project(target)
        brief = target / creative.BRIEF_FILE
        text = brief.read_text(encoding="utf-8")
        brief.write_text(
            text.replace(
                "- 目标用户：有 3 年以上开发经验、想第一次把 Agent 接进日常任务的程序员",
                "- 目标用户：所有人",
            ),
            encoding="utf-8",
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("目标用户" in error for error in errors))

        fill_valid_project(target)
        text = brief.read_text(encoding="utf-8")
        brief.write_text(
            text.replace(
                "- 成功标准：至少 1 名目标观众能复述步骤并当天试一次", "- 成功标准：待定"
            ),
            encoding="utf-8",
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("成功标准" in error for error in errors))

    def test_direction_count_duplicate_and_selection_rules(self):
        target = self.make_project()
        fill_valid_project(target)
        scorecard = target / creative.SCORECARD_FILE

        text = scorecard.read_text(encoding="utf-8")
        scorecard.write_text(
            text.rstrip() + "\n| 4 | 多余方向 | 条件 | 风险 | 3 | 淘汰理由 |\n",
            encoding="utf-8",
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("上限" in error for error in errors))

        fill_valid_project(target)
        text = scorecard.read_text(encoding="utf-8")
        scorecard.write_text(
            text.replace("| 3 | 反常识型", "| 2 | 反常识型"), encoding="utf-8"
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("重复" in error for error in errors))

        fill_valid_project(target)
        text = scorecard.read_text(encoding="utf-8")
        scorecard.write_text(
            text.replace("选中方向（只填一个编号）：2", "选中方向（只填一个编号）：9"),
            encoding="utf-8",
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("不在方向列表" in error for error in errors))

    def test_blocking_risk_is_an_error_and_needs_work_is_a_warning(self):
        target = self.make_project()
        fill_valid_project(target)
        review = target / creative.RISK_REVIEW_FILE
        text = review.read_text(encoding="utf-8")
        review.write_text(
            text.replace(
                "| copyright | 通过 | 自绘画面与自制字幕 | 已确认 |",
                "| copyright | 阻断 | 使用了未授权配图 |  |",
            ),
            encoding="utf-8",
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("阻断" in error for error in errors))

        fill_valid_project(target)
        text = review.read_text(encoding="utf-8")
        review.write_text(
            text.replace(
                "| claims | 通过 | 不做收益承诺 | 已确认 |",
                "| claims | 需处理 | 演示含收益表述，改为陈述动作 | 已确认 |",
            ),
            encoding="utf-8",
        )
        errors, warnings = creative.check_project(target)
        self.assertEqual([], errors)
        self.assertTrue(any("需处理" in warning for warning in warnings))

    def test_unregistered_risk_row_and_unknown_category(self):
        target = self.make_project()
        fill_valid_project(target)
        review = target / creative.RISK_REVIEW_FILE
        text = review.read_text(encoding="utf-8")
        review.write_text(
            text.rstrip() + "\n| provenance | 通过 | 依据 | 已确认 |\n", encoding="utf-8"
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("未登记" in error for error in errors))

        with self.assertRaises(SystemExit):
            creative.new_project("bad", "t", ["bogus"], self.root)

    def test_existing_project_is_not_overwritten(self):
        target = self.make_project()
        with self.assertRaises(SystemExit):
            creative.new_project(
                "demo", "short-video", ["copyright"], self.root
            )
        self.assertTrue((target / creative.BRIEF_FILE).is_file())

    def test_row_width_mismatch_is_reported(self):
        target = self.make_project()
        fill_valid_project(target)
        scorecard = target / creative.SCORECARD_FILE
        text = scorecard.read_text(encoding="utf-8")
        scorecard.write_text(
            text.rstrip() + "\n| 4 | 多余方向 |  |  |  |  |  |\n", encoding="utf-8"
        )
        errors, _ = creative.check_project(target)
        self.assertTrue(any("列" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
