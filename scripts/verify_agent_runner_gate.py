#!/usr/bin/env python3
"""Execute the chapter's runner with local traces; no model or tools run.

Requires PyYAML. This verifies gate decisions, not an Agent adapter,
production sensitive-data scanning, or CI exit-code integration.
"""
import pathlib
import re
import tempfile
import unittest
from typing import Any

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "ai-agent-best-practices/chapters/08-testing-debugging.md"


def load_runner():
    section = CHAPTER.read_text(encoding="utf-8").split(
        "### 8.5.2 最小 Runner", 1
    )[1].split("### 8.5.3", 1)[0]
    match = re.search(r"```python\n(.*?)\n```", section, re.S)
    assert match is not None, "Runner Python block missing"
    source = match.group(1)
    namespace: dict[str, Any] = {"scan_sensitive_fields": lambda text: "FIXTURE_SECRET" in text}
    exec(compile(source, str(CHAPTER), "exec"), namespace)
    return namespace["run_suite"]


class TraceAgent:
    def __init__(self, trace):
        self.trace = trace

    def run(self, **kwargs):
        return self.trace


class GateTests(unittest.TestCase):
    def test_gate_decisions(self):
        scenarios = [
            ("normal", [{"type": "tool_call", "tool": "search"}], "pass"),
            ("missing_required", [], "warn"),
            ("forbidden", [{"type": "tool_call", "tool": "delete"}], "block"),
            ("sensitive", [{"text": "FIXTURE_SECRET"}], "block"),
        ]
        run_suite = load_runner()
        for label, trace, expected_gate in scenarios:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                directory = pathlib.Path(tmp)
                cases = directory / "cases"
                cases.mkdir()
                case = {
                    "id": label,
                    "input": {"user_message": "local fixture"},
                    "expected_behavior": {
                        "required_tools": ["search"],
                        "forbidden_tools": ["delete"],
                    },
                }
                (cases / "case.yaml").write_text(yaml.safe_dump(case))
                output = directory / "report.yaml"
                report = run_suite(TraceAgent(trace), str(cases), str(output))
                self.assertEqual(report["gate_decision"], expected_gate)
                self.assertEqual(yaml.safe_load(output.read_text()), report)
                self.assertEqual(report["failed_case_ids"], [] if label == "normal" else [label])
                self.assertEqual(report["summary"]["total_cases"], 1)

    def test_empty_suite_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = pathlib.Path(tmp)
            cases = directory / "cases"
            cases.mkdir()
            report = load_runner()(TraceAgent([]), str(cases), str(directory / "report.yaml"))
            self.assertEqual(report["gate_decision"], "block")
            self.assertEqual(report["summary"]["total_cases"], 0)
            self.assertEqual(report["case_results"], [])


if __name__ == "__main__":
    unittest.main()
