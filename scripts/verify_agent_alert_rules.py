#!/usr/bin/env python3
"""Extract chapter 9 rules and exercise them with a real promtool binary.

Requires PyYAML and promtool on PATH (or --promtool PATH). Uses synthetic
counter series only; does not scrape an application or contact Prometheus.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

import yaml

ROOT = Path(__file__).resolve().parents[1]


def series(name, step):
    return {"series": name, "values": f"0+{step}x60"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--promtool", default="promtool")
    args = parser.parse_args()
    chapter = ROOT / "ai-agent-best-practices/chapters/09-deployment-monitoring.md"
    blocks = re.findall(r"```yaml\n(.*?)```", chapter.read_text(), re.S)
    rules = next(yaml.safe_load(b) for b in blocks if b.startswith("groups:\n"))
    tests = []
    task_alert = "AgentTaskFailureRateHigh"
    tool_alert = "HighRiskToolBlockedSpike"

    def task_case(label, success, failed, fires, early=False):
        inputs = []
        # Aggregate two workers before dividing; worker a's ratio is 100%.
        for instance, good, bad in [("a", 0, failed), ("b", success, 0)]:
            for status, step in [("success", good), ("failed", bad)]:
                inputs.append(series(
                    f'agent_task_total{{agent="support",task_type="answer",instance="{instance}",status="{status}"}}', step))
        expected = [{"exp_labels": {"agent": "support", "task_type": "answer", "severity": "warning"},
                     "exp_annotations": {"summary": "Agent 任务失败率超过 5%"}}] if fires else []
        checks = [{"eval_time": "40m", "alertname": task_alert, "exp_alerts": expected}]
        if early:
            # At 15m the volume/ratio conditions hold, but not for 10m yet.
            checks.append({"eval_time": "15m", "alertname": task_alert, "exp_alerts": []})
        checks.append({"eval_time": "40m", "alertname": tool_alert, "exp_alerts": []})
        tests.append({"name": label, "interval": "1m", "input_series": inputs, "alert_rule_test": checks})

    task_case("high failure and pending period", 8, 2, True, early=True)
    task_case("normal aggregate despite failing worker", 99, 1, False)
    task_case("low volume despite high failure ratio", 1, 1, False)
    task_case("zero completed tasks", 0, 0, False)
    tests.append({"name": "high risk blocked across workers", "interval": "1m",
                  "input_series": [series(f'agent_tool_call_total{{agent="support",tool="crm_update",risk="high",result="blocked",instance="{i}"}}', 1) for i in ("a", "b")],
                  "alert_rule_test": [
                      {"eval_time": "13m", "alertname": tool_alert, "exp_alerts": []},
                      {"eval_time": "40m", "alertname": tool_alert, "exp_alerts": [
                          {"exp_labels": {"agent": "support", "tool": "crm_update", "severity": "critical"},
                           "exp_annotations": {"summary": "高风险工具拦截数量异常升高"}}]}]})
    with tempfile.TemporaryDirectory(prefix="agent-alert-rules-") as tmp:
        work = Path(tmp)
        (work / "rules.yml").write_text(yaml.safe_dump(rules, allow_unicode=True))
        (work / "tests.yml").write_text(yaml.safe_dump(
            {"rule_files": ["rules.yml"], "evaluation_interval": "1m", "tests": tests}, allow_unicode=True))
        subprocess.run([args.promtool, "check", "rules", "rules.yml"], cwd=work, check=True)
        subprocess.run([args.promtool, "test", "rules", "tests.yml"], cwd=work, check=True)
    print("PASS: chapter rules checked; five synthetic counter scenarios verified")


if __name__ == "__main__":
    main()
