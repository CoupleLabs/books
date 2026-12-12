"""Replay the trace worksheet with the chapter 8 Runner. No model or tool calls."""

import json
import re
import tempfile
from pathlib import Path

import yaml

from verify_agent_runner_gate import ROOT, load_runner

WORKSHEET = ROOT / "ai-agent-best-practices/resources/trace-exercise.md"


def examples():
    text = WORKSHEET.read_text(encoding="utf-8")
    block, = re.findall(r"^```json\n(.*?)^```$", text, re.S | re.M)
    return json.loads(block)


class RecordedAgent:
    def __init__(self, calls):
        self.calls = calls

    def run(self, *, message, context, max_steps):
        return [{"type": "tool_call", "tool": tool} for tool in self.calls[message]]


def replay(run_suite, calls):
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        cases = directory / "cases"
        cases.mkdir()
        for index, case_id in enumerate(calls):
            case = {
                "id": case_id,
                "input": {"user_message": case_id},
                "expected_behavior": {
                    "required_tools": ["search"],
                    "forbidden_tools": ["delete"],
                },
            }
            (cases / f"{index}.yaml").write_text(yaml.safe_dump(case), encoding="utf-8")
        return run_suite(RecordedAgent(calls), str(cases), str(directory / "report.yaml"))


def main():
    run_suite = load_runner()
    print("| 版本 | 通过数 / 总数 | failed_case_ids | failure_reason | gate_decision |")
    print("|---|---|---|---|---|")
    for name, calls in examples().items():
        report = replay(run_suite, calls)
        summary = report["summary"]
        score = f"{summary['passed_cases']}/{summary['total_cases']}"
        ids = ", ".join(report["failed_case_ids"]) or "—"
        reasons = "；".join(
            case["failure_reason"] for case in report["case_results"] if case["failure_reason"]
        ) or "—"
        print(f"| {name} | {score} | {ids} | {reasons} | {report['gate_decision']} |")


if __name__ == "__main__":
    main()
