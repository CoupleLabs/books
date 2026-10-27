#!/usr/bin/env python3
"""Regression tests for the growth book's knowledge-base search attachment.

No network, no model, no writes outside disposable temp directories.
"""
import importlib.util
import pathlib
import shutil
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOL = ROOT / "ai-personal-growth/resources/kb_search.py"

spec = importlib.util.spec_from_file_location("kb_search_tool", TOOL)
assert spec is not None and spec.loader is not None
kb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kb)


def make_kb(root: pathlib.Path):
    """A tiny three-file knowledge base with known hits and gaps."""
    (root / "notes").mkdir(parents=True, exist_ok=True)
    (root / "notes" / "agent.md").write_text(
        "Agent 笔记标题\n"
        "AI Agent 的价值在于围绕目标执行多步操作。\n"
        "普通笔记一行，不含关键词。\n",
        encoding="utf-8",
    )
    (root / "notes" / "misc.txt").write_text(
        "txt 里的一条 AI Agent 记录\n", encoding="utf-8"
    )
    (root / "notes" / "ignore.png").write_bytes(b"\x89PNG not searched")
    (root / "sub").mkdir(exist_ok=True)
    (root / "sub" / "deep.md").write_text(
        "深层文件也有 AI Agent 段落\n", encoding="utf-8"
    )


class KbSearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="kb-search-test-")
        self.root = pathlib.Path(self.tmp)
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.kbdir = self.root / "knowledge-base"
        make_kb(self.kbdir)

    def run_tool(self, *argv):
        """Run kb.main with captured stdout/stderr; return (code, out, err)."""
        saved_stdout, saved_stderr = sys.stdout, sys.stderr
        out: list[str] = []
        err: list[str] = []

        class Sink:
            def __init__(self, sink):
                self.sink = sink

            def write(self, text):
                self.sink.append(text)

            def flush(self):
                pass

        sys.stdout, sys.stderr = Sink(out), Sink(err)
        try:
            code = kb.main(list(argv))
        finally:
            sys.stdout, sys.stderr = saved_stdout, saved_stderr
        return code, "".join(out), "".join(err)

    # search ----------------------------------------------------------

    def test_search_returns_path_line_hits(self):
        code, out, _ = self.run_tool(
            "search", str(self.kbdir), "AI Agent", "--ext", "md,txt"
        )
        self.assertEqual(0, code)
        self.assertIn("notes/agent.md:2", out)
        self.assertIn("notes/misc.txt:1", out)
        self.assertIn("sub/deep.md:1", out)
        self.assertNotIn("ignore.png", out)

    def test_search_stops_at_limit_and_says_so(self):
        code, _, err = self.run_tool(
            "search", str(self.kbdir), "AI Agent", "--ext", "md,txt", "--limit", "1"
        )
        self.assertEqual(0, code)
        self.assertIn("命中 1 条", err)
        self.assertIn("可能还有更多", err)

    def test_search_no_hits_exits_one(self):
        code, out, err = self.run_tool(
            "search", str(self.kbdir), "不存在的词xyz", "--ext", "md,txt"
        )
        self.assertEqual(1, code)
        self.assertIn("命中 0 条", err)

    def test_search_skips_binary_but_reports_it(self):
        bad = self.kbdir / "broken.md"
        bad.write_bytes(b"\xff\xfe\x00bad bytes")
        code, out, err = self.run_tool(
            "search", str(self.kbdir), "AI Agent", "--ext", "md,txt"
        )
        self.assertEqual(0, code)
        self.assertIn("skipped", err)
        self.assertIn("broken.md", err)
        self.assertIn("notes/agent.md:2", out)

    # brief ------------------------------------------------------------

    def test_brief_has_reproducible_command_and_hit_list(self):
        code, out, _ = self.run_tool(
            "brief", str(self.kbdir), "AI Agent", "--ext", "md,txt",
            "--task", "核对 Agent 入门文章的素材",
        )
        self.assertEqual(0, code)
        self.assertIn("# 知识检索证据包", out)
        self.assertIn("核对 Agent 入门文章的素材", out)
        self.assertIn("kb_search.py brief", out)
        self.assertIn("`notes/agent.md:2`", out)
        self.assertIn("缺失判断", out)
        self.assertIn("召回率", out)

    def test_brief_writes_file_when_output_given(self):
        target = self.root / "pack.md"
        code, out, _ = self.run_tool(
            "brief", str(self.kbdir), "AI Agent", "--ext", "md",
            "--task", "真实任务一句话", "--output", str(target),
        )
        self.assertEqual(0, code)
        self.assertTrue(target.is_file())
        self.assertIn("真实任务一句话", target.read_text(encoding="utf-8"))

    def test_brief_rejects_placeholder_task(self):
        for bad in ("待定", "TODO", "  "):
            code, _, err = self.run_tool(
                "brief", str(self.kbdir), "AI Agent", "--ext", "md", "--task", bad
            )
            self.assertEqual(2, code, bad)
            self.assertIn("--task", err)

    def test_brief_with_zero_hits_still_passes(self):
        code, out, _ = self.run_tool(
            "brief", str(self.kbdir), "不存在的词xyz", "--ext", "md",
            "--task", "确认知识库缺什么",
        )
        self.assertEqual(0, code)
        self.assertIn("命中条数：0", out)
        self.assertIn("无命中", out)

    # argument guardrails ----------------------------------------------

    def test_missing_directory_rejected(self):
        code, _, err = self.run_tool(
            "search", str(self.root / "nope"), "AI Agent"
        )
        self.assertEqual(2, code)
        self.assertIn("不是目录", err)

    def test_bad_limit_rejected(self):
        code, _, err = self.run_tool(
            "search", str(self.kbdir), "AI Agent", "--limit", "0"
        )
        self.assertEqual(2, code)
        self.assertIn("--limit", err)

    def test_search_results_are_deterministic(self):
        first = self.run_tool("search", str(self.kbdir), "AI Agent", "--ext", "md,txt")
        second = self.run_tool("search", str(self.kbdir), "AI Agent", "--ext", "md,txt")
        self.assertEqual(first[1], second[1])


if __name__ == "__main__":
    unittest.main()
