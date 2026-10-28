#!/usr/bin/env python3
"""Regression tests for the growth book's red-line blocking record tool.

No network, no model, no writes outside disposable temp directories.
"""
import importlib.util
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / "ai-personal-growth/resources/redline_record.py"

spec = importlib.util.spec_from_file_location("redline_record_tool", TOOL)
assert spec is not None and spec.loader is not None
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def fill_valid_record(directory):
    """Fill a freshly created record so `check` passes.

    The scenario follows 9.10's first trigger signal: a paste containing a
    live API key was about to be sent to an unapproved AI tool.
    """
    record = directory / tool.RECORD_FILE
    text = tool.render_record(directory.name)
    values = {
        "触发场景": "把一段含真实 API 密钥的报错日志粘进未授权的公共 AI 工具排查问题",
        "触发红线": "隐私 / 权限",
        "已停止动作": "停止了该次粘贴与后续重试，关闭了工具会话，撤回待发送的排障草稿",
        "已暴露材料": "检查了粘贴内容与两份附件：密钥一个（已作废重置）、无客户数据、无生产日志",
        "人工拒绝或降级理由": "密钥属敏感凭据，公共工具未获授权；改为脱敏后本地最小样本排查",
        "补救动作": "重置该密钥、清理剪贴板与本地草稿、把报错脱敏为占位符后再继续",
        "证据保留": "原始报错截图（脱敏前后各一份）、密钥重置工单 #471、会话关闭时间记录",
        "下一条安全命令": "仅允许在脱敏文本上运行本地 grep 复现报错行号",
    }
    for field, value in values.items():
        marker = f"- {field}："
        start = text.find(marker)
        assert start != -1, f"generated record missing field {field}"
        end = text.index("\n", start)
        line = text[start:end]
        # Template lines may carry the hint text after the colon.
        text = text[:start] + f"- {field}：{value}" + text[end:]
    record.write_text(text, encoding="utf-8")
    return values


class RedlineRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="redline-record-test-")
        self.root = pathlib.Path(self.tmp)

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmp, ignore_errors=True)

    def created(self, name="api-key-paste"):
        return tool.new_project(name, self.root / "out")

    def test_new_creates_required_files(self):
        directory = self.created()
        for filename in tool.REQUIRED_FILES:
            self.assertTrue((directory / filename).is_file(), filename)
        record = (directory / tool.RECORD_FILE).read_text(encoding="utf-8")
        self.assertIn("红线阻断记录", record)
        for field in tool.RECORD_FIELDS:
            self.assertIn(f"- {field}：", record)

    def test_new_rejects_path_like_name(self):
        with self.assertRaises(SystemExit):
            tool.new_project("../escape", self.root / "out")
        with self.assertRaises(SystemExit):
            tool.new_project("", self.root / "out")

    def test_new_refuses_non_empty_directory(self):
        self.created()
        with self.assertRaises(SystemExit):
            tool.new_project("api-key-paste", self.root / "out")

    def test_check_passes_on_filled_record(self):
        directory = self.created()
        fill_valid_record(directory)
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_check_reports_every_field_before_filling(self):
        directory = self.created()
        errors, _ = tool.check_project(directory)
        joined = "\n".join(errors)
        for field in tool.RECORD_FIELDS:
            self.assertIn(field, joined)

    def test_check_rejects_placeholder_answers(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "停止了该次粘贴与后续重试，关闭了工具会话，撤回待发送的排障草稿", "待定"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("已停止动作" in e and "占位值" in e for e in errors))

    def test_check_rejects_vague_stop(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "停止了该次粘贴与后续重试，关闭了工具会话，撤回待发送的排障草稿", "已停止"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("已停止动作" in e and "笼统" in e for e in errors))

    def test_check_rejects_undeclared_redline_category(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace("- 触发红线：隐私 / 权限", "- 触发红线：感觉不对")
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("触发红线" in e and "七类" in e for e in errors))

    def test_check_accepts_multiple_declared_categories(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "- 触发红线：隐私 / 权限", "- 触发红线：事实 / 隐私 / 版权 / 高影响决策"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertEqual(errors, [])

    def test_check_rejects_madeup_category_mixed_with_declared(self):
        # 9.10/A.18/模板三处口径均为"不要自造类别"：混入自造类别必须整条拒绝，
        # 不能因为含一个合法类别就放行。
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "- 触发红线：隐私 / 权限", "- 触发红线：隐私 / 玄学风险"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("触发红线" in e and "七类" in e for e in errors))

    def test_check_accepts_annotated_category(self):
        # 允许"隐私（客户数据）"这类带括注的写法：单项只要包含七类之一即可。
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "- 触发红线：隐私 / 权限", "- 触发红线：隐私（客户数据） / 生产安全"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertEqual(errors, [])

    def test_check_rejects_watch_and_wait_next_command(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "仅允许在脱敏文本上运行本地 grep 复现报错行号", "继续观察情况"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("下一条安全命令" in e for e in errors))

    def test_check_warns_on_default_no_exposure(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8")
        start = text.index("- 已暴露材料：")
        end = text.index("\n", start)
        text = text[:start] + "- 已暴露材料：无敏感信息" + text[end:]
        record.write_text(text, encoding="utf-8")
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertTrue(any("已暴露材料" in w for w in warnings))

    def test_check_accepts_named_none_exposure(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8")
        start = text.index("- 已暴露材料：")
        end = text.index("\n", start)
        text = (
            text[:start]
            + "- 已暴露材料：逐项检查了粘贴文本与两份附件，确认无客户数据、无生产日志，仅密钥需重置"
            + text[end:]
        )
        record.write_text(text, encoding="utf-8")
        errors, warnings = tool.check_project(directory)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_check_rejects_ai_said_risky_shortcut(self):
        directory = self.created()
        fill_valid_record(directory)
        record = directory / tool.RECORD_FILE
        text = record.read_text(encoding="utf-8").replace(
            "把一段含真实 API 密钥的报错日志粘进未授权的公共 AI 工具排查问题", "有风险，已停止"
        )
        record.write_text(text, encoding="utf-8")
        errors, _ = tool.check_project(directory)
        self.assertTrue(any("触发场景" in e and "占位值" in e for e in errors))

    def test_check_fails_on_missing_files(self):
        errors, _ = tool.check_project(self.root / "nonexistent")
        self.assertTrue(any("缺少文件" in error for error in errors))

    def test_cli_check_real_run(self):
        import subprocess

        directory = self.created()
        # Fail-closed: a fresh, unfilled record must exit 1 and name the fields.
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(directory)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("触发场景", result.stderr)
        fill_valid_record(directory)
        result = subprocess.run(
            [sys.executable, str(TOOL), "check", str(directory)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Red-line record check ok", result.stdout)


if __name__ == "__main__":
    unittest.main()
