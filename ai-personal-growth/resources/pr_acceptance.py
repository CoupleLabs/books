#!/usr/bin/env python3
"""PR acceptance worksheet generator and checker for 《AI 时代个人提升指南》 8.4.4.

Chapter 8.4.4 asks the reader to accept an AI-assisted PR by answering four
questions row by row (is the fix aimed at the original problem, can you explain
the key trade-offs without peeking, does verification cover failure boundaries,
can you handle an unpractised variation), and prints the example of a CSV
script that must reject a header-only file missing a required column while
preserving the existing report. The chapter carries no fillable artefact for
that table, so this attachment supplies one: `new` writes the acceptance card
whose fields map one-to-one onto the four rows; `check` refuses to let a card
with missing fields, placeholder answers, an unlabelled task type, undeclared
write-before-look order, or a blanket 无 in a substantive field pass as
finished, and warns when the before/after repro commands differ (the chapter
requires the same acceptance conditions) or when the before/after records are
byte-identical.

Run from books/:

  python3 ai-personal-growth/resources/pr_acceptance.py new csv-column-guard \
      --output ./pr-out
  python3 ai-personal-growth/resources/pr_acceptance.py check ./pr-out/csv-column-guard

What this tool does NOT do: it never runs the recorded commands, never
verifies the evidence is real, never judges whether you have mastered the
task, and is not a merge gate. It only keeps the four questions answerable and
comparable. The declarations (先写后看声明, 先写预期声明) are self-reports;
their value comes from writing them honestly, which no tool can enforce.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# The card fields, grouped exactly as 8.4.4 prints its four acceptance rows.
TASK_FIELDS = (
    "任务名称",
    "任务类型",
    "需求与可改范围",
)
Q1_FIELDS = (
    "修复前复现命令或人工步骤",
    "修复前的失败记录",
    "验收时复现命令或人工步骤",
    "修复后的结果记录",
)
Q2_FIELDS = (
    "关键改动",
    "一个被放弃的方案",
    "可能破坏的行为",
    "回退方式",
    "对照 diff 后的修订",
    "先写后看声明",
)
Q3_FIELDS = (
    "正常输入与预期",
    "拒绝或失败输入与预期",
    "受影响旧行为的复查",
    "命令输出与代码版本保留位置",
)
Q4_FIELDS = (
    "未练过的输入",
    "运行前写下的预期",
    "实际结果与差异解释",
    "失败或修订记录",
    "先写预期声明",
)
CARD_FIELDS = TASK_FIELDS + Q1_FIELDS + Q2_FIELDS + Q3_FIELDS + Q4_FIELDS

PLACEHOLDERS = {"待定", "tbd", "n/a", "na", "none", "填一下", "随便", "大概", "不知道"}
# Fields where a bare 无 is an honest answer ("no revision needed", "no
# failure"); every other field must carry substance.
NO_OK_FIELDS = {"对照 diff 后的修订", "失败或修订记录"}
NO_ANSWERS = {"无", "无修订", "无失败", "没有"}
# Self-declarations that must be ticked 是 for the card to count as finished.
DECLARATION_FIELDS = {"先写后看声明", "先写预期声明"}
# 8.4.4: 若只能使用公开练习题，就如实标为练习项目。
TYPE_FIELD = "任务类型"
TYPE_MUST_CONTAIN = ("真实任务", "练习项目")
# Same acceptance conditions before and after the fix.
BEFORE_REPRO = "修复前复现命令或人工步骤"
AFTER_REPRO = "验收时复现命令或人工步骤"
BEFORE_RECORD = "修复前的失败记录"
AFTER_RECORD = "修复后的结果记录"

CARD_FILE = "acceptance-card.md"
STATE_FILE = "state.json"
REQUIRED_FILES = (CARD_FILE, STATE_FILE)

FIELD_RE = re.compile(r"^-\s*(?P<name>[^：:]+)[：:]\s*(?P<value>.*)$")


def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_fields(text: str) -> dict[str, str]:
    """Read `- 字段：值` lines (the acceptance card uses this shape)."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            values[match.group("name").strip()] = match.group("value").strip()
    return values


def render_card(name: str) -> str:
    return f"""# AI 辅助 PR 验收卡：{name}

对应 8.4.4 的四个验收问题。逐项填写；哪些字段允许写“无”见文末口径，其余每项都要写实据。

## 任务背景

- 任务名称：
- 任务类型：
- 需求与可改范围：

## 验收问题一：修复是否针对原问题

- 修复前复现命令或人工步骤：
- 修复前的失败记录：
- 验收时复现命令或人工步骤：
- 修复后的结果记录：

## 验收问题二：我能否解释关键取舍

- 关键改动：
- 一个被放弃的方案：
- 可能破坏的行为：
- 回退方式：
- 对照 diff 后的修订：
- 先写后看声明：

## 验收问题三：验证是否覆盖失败边界

- 正常输入与预期：
- 拒绝或失败输入与预期：
- 受影响旧行为的复查：
- 命令输出与代码版本保留位置：

## 验收问题四：能否处理未练过的变化

- 未练过的输入：
- 运行前写下的预期：
- 实际结果与差异解释：
- 失败或修订记录：
- 先写预期声明：

## 填写口径

- 任务类型必须写“真实任务”或“练习项目”；用了公开练习题就如实标练习项目，不冒充真实交付。
- 问题二先不看 AI 的解释和 diff，自己写完前四项，再对照 diff 补修订；“先写后看声明”此时才能写“是”。
- 问题三必须同时有一个正常输入和一个会触发拒绝或失败的输入，并复查受影响的旧行为。
- 问题四先写下预期再运行；“先写预期声明”写“是”表示顺序如此，写“否”请重做这一问。
- “对照 diff 后的修订”“失败或修订记录”确实没有就写“无”；其余字段不能用“无”带过。
- 修复前与验收时的复现命令或步骤应保持同一验收条件；确需不同要能解释。
- 这张卡帮助你逐项留证，不运行命令、不核实证据真伪，也不是合并门禁。
"""


def new_project(name: str, output: Path) -> Path:
    if not name.strip():
        die("name must not be empty")
    if "/" in name or "\\" in name or name.startswith("."):
        die(f"name must be a plain directory name: {name}")

    target = output / name
    if target.exists() and any(target.iterdir()):
        die(f"refusing to overwrite a non-empty project directory: {target}")

    target.mkdir(parents=True, exist_ok=True)
    (target / CARD_FILE).write_text(render_card(name), encoding="utf-8")
    (target / STATE_FILE).write_text(
        json.dumps({"version": 1, "name": name}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"project created: {target}")
    print(f"files: {', '.join(REQUIRED_FILES)}")
    print("next: fill the card, then run `check` on this directory")
    return target


def check_card(text: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    values = parse_fields(text)
    for field in CARD_FIELDS:
        if field not in values:
            errors.append(f"{CARD_FILE} 缺少字段：{field}")
            continue
        value = values[field]
        if not value:
            errors.append(f"{CARD_FILE} 字段“{field}”为空")
            continue
        if value.lower() in PLACEHOLDERS:
            errors.append(f"{CARD_FILE} 字段“{field}”仍是占位值")
            continue
        if field not in NO_OK_FIELDS and value in NO_ANSWERS:
            errors.append(
                f"{CARD_FILE} 字段“{field}”不能只写“无”："
                "这一项需要实据（只有“对照 diff 后的修订”“失败或修订记录”允许写无）"
            )

    task_type = values.get(TYPE_FIELD, "")
    if task_type and task_type.lower() not in PLACEHOLDERS and not any(
        label in task_type for label in TYPE_MUST_CONTAIN
    ):
        errors.append(
            f"{CARD_FILE} 任务类型必须如实标为“真实任务”或“练习项目”：{task_type!r}"
        )

    for field in sorted(DECLARATION_FIELDS):
        value = values.get(field, "")
        if value and value.lower() not in PLACEHOLDERS and value != "是":
            errors.append(
                f"{CARD_FILE} 字段“{field}”必须为“是”（顺序不对请重做该问，"
                f"而不是改声明）：{value!r}"
            )

    before_repro = values.get(BEFORE_REPRO, "")
    after_repro = values.get(AFTER_REPRO, "")
    if (
        before_repro
        and after_repro
        and before_repro.lower() not in PLACEHOLDERS
        and after_repro.lower() not in PLACEHOLDERS
        and before_repro != after_repro
    ):
        warnings.append(
            "修复前与验收时的复现命令或步骤不一致；8.4.4 要求同一验收条件，"
            "确有差异（如环境或入口变化）请在卡中说明理由"
        )

    before_record = values.get(BEFORE_RECORD, "")
    after_record = values.get(AFTER_RECORD, "")
    if (
        before_record
        and after_record
        and before_record.lower() not in PLACEHOLDERS
        and after_record.lower() not in PLACEHOLDERS
        and before_record == after_record
    ):
        warnings.append(
            "修复前的失败记录与修复后的结果记录完全相同：无法体现修复前后的差异，"
            "请分别如实记录"
        )
    return errors, warnings


def check_project(directory: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    missing = [name for name in REQUIRED_FILES if not (directory / name).is_file()]
    if missing:
        return [f"缺少文件：{', '.join(missing)}"], warnings

    card_text = (directory / CARD_FILE).read_text(encoding="utf-8")
    card_errors, card_warnings = check_card(card_text)
    errors.extend(card_errors)
    warnings.extend(card_warnings)

    filled = sum(1 for field in CARD_FIELDS if parse_fields(card_text).get(field))
    print(f"card fields filled: {filled}/{len(CARD_FIELDS)}")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    new_parser = subparsers.add_parser("new", help="create a PR acceptance directory")
    new_parser.add_argument("name", help="project directory name")
    new_parser.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="parent directory for the new project (default: current directory)",
    )

    check_parser = subparsers.add_parser("check", help="check a PR acceptance directory")
    check_parser.add_argument("directory", type=Path, help="project directory")

    args = parser.parse_args(argv)

    if args.command == "new":
        new_project(args.name, args.output)
        return 0

    directory = args.directory
    if not directory.is_dir():
        die(f"not a directory: {directory}")
    errors, warnings = check_project(directory)
    for warning in warnings:
        print(f"WARN: {warning}")
    if errors:
        print("\nPR acceptance check FAILED:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("PR acceptance check ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
