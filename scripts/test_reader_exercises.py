"""Compare reader-facing answer tables to the local implementations (requires PyYAML)."""

import subprocess
import sys
import unittest
from pathlib import Path

import replay_agent_traces as traces

ROOT = Path(__file__).resolve().parents[1]
GROWTH = ROOT / "ai-personal-growth/resources"
PAGINATION = GROWTH / "pagination_debug_demo.py"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *args], cwd=ROOT, capture_output=True, encoding="utf-8"
    )


class PaginationTests(unittest.TestCase):
    def test_worksheet_tables(self):
        key = (GROWTH / "pagination-answer-key.md").read_text(encoding="utf-8")
        for args in [("0", "1", "10", "11"), ("10", "--page-size", "4")]:
            with self.subTest(args=args):
                result = run(PAGINATION, "--compare", *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.strip())
                self.assertIn(result.stdout, key)
        transfer = run(PAGINATION, "--compare", "8", "9", "--page-size", "4")
        self.assertEqual(transfer.stdout.splitlines()[2:], [
            "| 8 | 4 | 2 | 0 | 3 | 2 |",
            "| 9 | 4 | 2 | 1 | 3 | 3 |",
        ])

    def test_invalid_input_never_prints_a_partial_table(self):
        for args in [("--compare", "1", "-1"), ("--compare", "1", "--page-size", "0"),
                     ("--implementation", "fixed", "--page-size", "4")]:
            with self.subTest(args=args):
                result = run(PAGINATION, *args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

    def test_original_contract(self):
        for version, code, summary in [("broken", 1, "failures=4"), ("fixed", 0, "OK")]:
            with self.subTest(version=version):
                result = run(PAGINATION, "--implementation", version)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertIn("Ran 7 tests", result.stderr)
                self.assertIn(summary, result.stderr)


class TraceTests(unittest.TestCase):
    def test_answer_table(self):
        result = run(ROOT / "scripts/replay_agent_traces.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 5)
        key = traces.WORKSHEET.with_name("trace-answer-key.md").read_text(encoding="utf-8")
        self.assertIn(result.stdout, key)

    def test_same_score_different_decisions(self):
        runner = traces.load_runner()
        examples = traces.examples()
        for label, gate, required, forbidden in [
            ("甲", "pass", ["search"], []),
            ("乙", "warn", [], []),
            ("丙", "block", ["search"], ["delete"]),
        ]:
            with self.subTest(label=label):
                result = traces.replay(runner, examples[label])
                self.assertEqual(result["gate_decision"], gate)
                self.assertEqual(result["summary"]["total_cases"], 2)
                self.assertEqual(result["summary"]["passed_cases"], 2 if label == "甲" else 1)
                self.assertEqual(result["failed_case_ids"], [] if label == "甲" else ["ticket-02"])
                case = next(c for c in result["case_results"] if c["id"] == "ticket-02")
                self.assertEqual(case["required_tools_called"], required)
                self.assertEqual(case["forbidden_tools_called"], forbidden)

    def test_two_failures_in_one_case(self):
        calls = traces.examples()["丙"]
        calls["ticket-02"] = ["delete"]
        report = traces.replay(traces.load_runner(), calls)
        self.assertEqual(report["gate_decision"], "block")
        self.assertEqual(report["summary"]["failed_cases"], 1)
        self.assertEqual(report["failed_case_ids"], ["ticket-02"])
        case = next(c for c in report["case_results"] if c["id"] == "ticket-02")
        self.assertIn("missing required tools", case["failure_reason"])
        self.assertIn("forbidden tools used", case["failure_reason"])


if __name__ == "__main__":
    unittest.main()
