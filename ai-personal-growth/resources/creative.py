#!/usr/bin/env python3
"""Creative brief and direction scorecard generator for 《AI 时代个人提升指南》 5.4 / 5.9.

Chapter 5 asks every project to leave three artefacts - a creative brief, a
direction scorecard and a human edit log - and names a CLI shape for it
(``creative new <name> --type <type> --risk-check <list>``). The appendix
carries no fillable template for those artefacts, so this attachment supplies
one: it writes the three files plus a risk review sheet, and checks that each
required field actually has evidence before a project moves on to the human
review step.

Run from books/:

  python3 ai-personal-growth/resources/creative.py new video-agent-intro \
      --type short-video --risk-check copyright,claims,privacy \
      --output ./creative-out
  python3 ai-personal-growth/resources/creative.py check ./creative-out/video-agent-intro

The command names follow the book's own example, so the book sentence and this
file stay in sync. What this tool does NOT do: call a model, score directions
for the reader, judge whether a work is good, or decide what to publish. It
only records what the author asserts and refuses to let an unfinished record
pass as finished. It is a teaching aid, not a production content pipeline.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Risk categories map one-to-one onto the checks chapter 5 already states:
# 5.6 lists six pre-publish checks, 5.9 adds three red lines.
RISK_CHECKS = {
    "copyright": "近似复制、素材许可、在世艺术家或商业品牌模仿",
    "claims": "夸大承诺，或把 AI 生成内容伪装成真实事件、采访、截图、数据",
    "privacy": "真实人物的脸、声音、姓名，以及个人信息",
    "provenance": "提示词、版本和素材来源是否保留",
    "attribution": "平台或客户是否要求标注 AI 辅助",
    "human-contribution": "作品中是否体现人的选择、编排、修改和判断",
}

BRIEF_FILE = "creative-brief.md"
SCORECARD_FILE = "direction-scorecard.md"
EDIT_LOG_FILE = "human-edit-log.md"
RISK_REVIEW_FILE = "risk-review.md"
STATE_FILE = "project.json"
REQUIRED_FILES = (BRIEF_FILE, SCORECARD_FILE, EDIT_LOG_FILE, RISK_REVIEW_FILE, STATE_FILE)

BRIEF_FIELDS = (
    "目标用户",
    "目标结果",
    "时间约束",
    "预算约束",
    "技术约束",
    "风格约束",
    "平台约束",
    "禁区",
    "成功标准",
)
# Fields whose whole job is to be specific; a vague value is a missing value.
SPECIFIC_FIELDS = ("目标用户", "成功标准")
PLACEHOLDERS = {"待定", "tbd", "n/a", "na", "none", "填一下", "随便"}
VAGUE_AUDIENCE = {"所有人", "所有用户", "每个人", "所有受众", "everyone", "anyone"}

SCORECARD_COLUMNS = ("方向", "一句话概念", "适用条件", "最大风险", "评分", "保留或淘汰理由")
RISK_REVIEW_COLUMNS = ("风险项", "结论", "依据", "人工确认")
EDIT_LOG_COLUMNS = ("版本", "AI 原稿位置", "人工改动", "改动理由", "来源 / 许可状态", "是否人工确认")
MAX_DIRECTIONS = 3
VALID_CONCLUSIONS = ("通过", "需处理", "阻断")

FIELD_RE = re.compile(r"^-\s*(?P<name>[^：:]+)[：:]\s*(?P<value>.*)$")
SELECTED_RE = re.compile(r"选中方向[（(]只填一个编号[）)]\s*[：:]\s*(?P<value>\S*)")


def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_table(text: str) -> tuple[list[str], list[list[str]]]:
    """Read a GitHub-flavoured Markdown table into a header and raw rows."""
    header: list[str] = []
    rows: list[list[str]] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells and all(cell and set(cell) <= set(":- ") for cell in cells):
            continue  # delimiter row
        if not header:
            header = cells
            continue
        rows.append(cells)
    return header, rows


def rows_as_dicts(header: list[str], rows: list[list[str]]) -> tuple[list[dict[str, str]], list[str]]:
    """Map rows onto header names, reporting rows whose width does not match."""
    mapped: list[dict[str, str]] = []
    problems: list[str] = []
    for index, cells in enumerate(rows, start=1):
        if len(cells) != len(header):
            problems.append(f"第 {index} 行有 {len(cells)} 列，表头有 {len(header)} 列")
            continue
        mapped.append(dict(zip(header, cells)))
    return mapped, problems


def parse_brief(text: str) -> dict[str, str]:
    """Read the target-and-constraints fields out of the brief."""
    values: dict[str, str] = {}
    in_section = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = line.strip() == "## 目标与约束"
            continue
        if not in_section:
            continue
        match = FIELD_RE.match(line.strip())
        if match:
            values[match.group("name").strip()] = match.group("value").strip()
    return values


def brief_problem(field: str, value: str) -> str | None:
    if not value:
        return "为空"
    if field == "禁区" and value.lower() in {"无", "none"}:
        return None
    if value.lower() in PLACEHOLDERS:
        return "仍是占位值"
    if field in SPECIFIC_FIELDS and value.lower() in VAGUE_AUDIENCE:
        return "没有指向具体人群或可判断标准"
    return None


def render_brief(name: str, work_type: str, risk_checks: list[str]) -> str:
    risks = "\n".join(f"- {key}：{RISK_CHECKS[key]}" for key in risk_checks)
    return f"""# 创意简报：{name}

作品类型：{work_type}

## 目标与约束

- 目标用户：
- 目标结果：
- 时间约束：
- 预算约束：
- 技术约束：
- 风格约束：
- 平台约束：
- 禁区：
- 成功标准：

## 填写口径

- 目标用户写到具体人群；写“所有人”视为没有受众。
- 成功标准要能让第三方判断作品是否达标。
- 禁区写明确不做的方向和不能承诺的事；确实没有禁区时写“无”。
- 每项一行；需要多条时用“；”分隔。

## 风险检查范围

本项目登记的风险检查项：

{risks}

每一项都要在 `{RISK_REVIEW_FILE}` 中留下结论。未登记结论前 `check` 不会通过。

## 登记状态

- 方向数上限：{MAX_DIRECTIONS}
- 选中方向：只允许一个
"""


def render_scorecard(name: str) -> str:
    rows = "\n".join(
        f"| {index} |  |  |  |  |  |" for index in range(1, MAX_DIRECTIONS + 1)
    )
    return f"""# 方向评分表：{name}

最多保留 {MAX_DIRECTIONS} 个方向；第 {MAX_DIRECTIONS + 1} 个方向必须删除或合并。
每个方向都要写适用条件、最大风险和保留或淘汰理由。

| 方向 | 一句话概念 | 适用条件 | 最大风险 | 评分 | 保留或淘汰理由 |
|---|---|---|---|---|---|
{rows}

选中方向（只填一个编号）：__

评分口径：评分是你对方向的判断，不是 AI 的评价；先写完每一列再选，选中方向只能有一个。
"""


def render_edit_log(name: str) -> str:
    return f"""# 人工修改记录：{name}

记录 AI 原稿和你实际做的改动。复做时保留自己这一份，不要复制示例。

| 版本 | AI 原稿位置 | 人工改动 | 改动理由 | 来源 / 许可状态 | 是否人工确认 |
|---|---|---|---|---|---|
"""


def render_risk_review(name: str, risk_checks: list[str]) -> str:
    rows = "\n".join(f"| {key} |  |  |  |" for key in risk_checks)
    return f"""# 风险检查记录：{name}

结论只能填：{'、'.join(VALID_CONCLUSIONS)}。

| 风险项 | 结论 | 依据 | 人工确认 |
|---|---|---|---|
{rows}
"""


def new_project(name: str, work_type: str, risk_checks: list[str], output: Path) -> Path:
    if not name.strip():
        die("name must not be empty")
    if "/" in name or "\\" in name or name.startswith("."):
        die(f"name must be a plain directory name: {name}")
    if not work_type.strip():
        die("--type must not be empty")
    if not risk_checks:
        die("--risk-check must list at least one risk category")
    unknown = [key for key in risk_checks if key not in RISK_CHECKS]
    if unknown:
        die(
            f"unknown risk category: {', '.join(unknown)}; "
            f"allowed: {', '.join(RISK_CHECKS)}"
        )
    duplicates = sorted({key for key in risk_checks if risk_checks.count(key) > 1})
    if duplicates:
        die(f"duplicate risk category: {', '.join(duplicates)}")

    target = output / name
    if target.exists() and any(target.iterdir()):
        die(f"refusing to overwrite a non-empty project directory: {target}")

    target.mkdir(parents=True, exist_ok=True)
    (target / BRIEF_FILE).write_text(render_brief(name, work_type, risk_checks), encoding="utf-8")
    (target / SCORECARD_FILE).write_text(render_scorecard(name), encoding="utf-8")
    (target / EDIT_LOG_FILE).write_text(render_edit_log(name), encoding="utf-8")
    (target / RISK_REVIEW_FILE).write_text(render_risk_review(name, risk_checks), encoding="utf-8")
    (target / STATE_FILE).write_text(
        json.dumps(
            {"version": 1, "name": name, "type": work_type, "risk_checks": risk_checks},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"project created: {target}")
    print(f"files: {', '.join(REQUIRED_FILES)}")
    print("next: fill the brief and scorecard, then run `check` on this directory")
    return target


def check_project(directory: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    missing = [name for name in REQUIRED_FILES if not (directory / name).is_file()]
    if missing:
        return [f"缺少文件：{', '.join(missing)}"], warnings

    try:
        state = json.loads((directory / STATE_FILE).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"{STATE_FILE} 不是合法 JSON：{error}"], warnings
    if not isinstance(state, dict) or not isinstance(state.get("risk_checks"), list):
        return [f"{STATE_FILE} 缺少 risk_checks 列表"], warnings
    registered = [str(key) for key in state["risk_checks"]]
    unknown = [key for key in registered if key not in RISK_CHECKS]
    if unknown:
        return [f"{STATE_FILE} 登记了未知风险项：{', '.join(unknown)}"], warnings

    # 1) brief fields
    brief = parse_brief((directory / BRIEF_FILE).read_text(encoding="utf-8"))
    filled = 0
    for field in BRIEF_FIELDS:
        if field not in brief:
            errors.append(f"{BRIEF_FILE} 缺少字段：{field}")
            continue
        problem = brief_problem(field, brief[field])
        if problem:
            errors.append(f"{BRIEF_FILE} 字段“{field}”{problem}")
        else:
            filled += 1

    # 2) direction scorecard
    header, raw_rows = parse_table((directory / SCORECARD_FILE).read_text(encoding="utf-8"))
    if header != list(SCORECARD_COLUMNS):
        errors.append(
            f"{SCORECARD_FILE} 表头应为：{' | '.join(SCORECARD_COLUMNS)}"
        )
        rows: list[dict[str, str]] = []
    else:
        rows, width_problems = rows_as_dicts(header, raw_rows)
        errors.extend(f"{SCORECARD_FILE} {problem}" for problem in width_problems)
    if len(rows) > MAX_DIRECTIONS:
        errors.append(f"{SCORECARD_FILE} 有 {len(rows)} 个方向，上限是 {MAX_DIRECTIONS}")
    labels: list[str] = []
    for row in rows:
        label = row.get("方向", "")
        labels.append(label)
        if not label.isdigit() or int(label) < 1:
            errors.append(f"{SCORECARD_FILE} 方向编号必须是正整数：{label!r}")
        for column in ("适用条件", "最大风险", "保留或淘汰理由"):
            if not row.get(column):
                errors.append(f"{SCORECARD_FILE} 方向 {label or '?'} 缺少“{column}”")
        score = row.get("评分", "")
        if not score.isdigit() or not 1 <= int(score) <= 5:
            errors.append(f"{SCORECARD_FILE} 方向 {label or '?'} 的评分必须是 1-5 的整数：{score!r}")
    if len(set(labels)) != len(labels):
        errors.append(f"{SCORECARD_FILE} 方向编号重复：{', '.join(labels)}")

    selected_match = SELECTED_RE.search(
        (directory / SCORECARD_FILE).read_text(encoding="utf-8")
    )
    if selected_match is None:
        errors.append(f"{SCORECARD_FILE} 缺少“选中方向（只填一个编号）”一行")
    else:
        selected = selected_match.group("value")
        if not selected:
            errors.append(f"{SCORECARD_FILE} 还没有选出方向")
        elif not selected.isdigit():
            errors.append(f"{SCORECARD_FILE} 选中方向必须是编号：{selected!r}")
        elif selected not in labels:
            errors.append(f"{SCORECARD_FILE} 选中的方向 {selected} 不在方向列表中")

    # 3) risk review
    risk_header, risk_raw = parse_table((directory / RISK_REVIEW_FILE).read_text(encoding="utf-8"))
    risk_rows: list[dict[str, str]] = []
    if risk_header != list(RISK_REVIEW_COLUMNS):
        errors.append(f"{RISK_REVIEW_FILE} 表头应为：{' | '.join(RISK_REVIEW_COLUMNS)}")
    else:
        risk_rows, width_problems = rows_as_dicts(risk_header, risk_raw)
        errors.extend(f"{RISK_REVIEW_FILE} {problem}" for problem in width_problems)
    by_key = {row.get("风险项", ""): row for row in risk_rows}
    for key in registered:
        row = by_key.get(key)
        if row is None:
            errors.append(f"{RISK_REVIEW_FILE} 缺少风险项：{key}")
            continue
        conclusion = row.get("结论", "")
        if not conclusion:
            errors.append(f"{RISK_REVIEW_FILE} 风险项 {key} 没有结论")
        elif conclusion not in VALID_CONCLUSIONS:
            errors.append(
                f"{RISK_REVIEW_FILE} 风险项 {key} 的结论应为：{'、'.join(VALID_CONCLUSIONS)}"
            )
        elif conclusion == "阻断":
            errors.append(
                f"{RISK_REVIEW_FILE} 风险项 {key} 的结论是阻断：先处理该风险，"
                "或在人工修改记录里写明降级理由后改为需处理"
            )
        elif conclusion == "需处理":
            warnings.append(f"风险项 {key} 结论为需处理，确认处理或降级理由后再发布")
        if not row.get("依据"):
            errors.append(f"{RISK_REVIEW_FILE} 风险项 {key} 没有依据")
    extra = [key for key in by_key if key not in registered]
    if extra:
        errors.append(f"{RISK_REVIEW_FILE} 含未登记的风险项：{', '.join(extra)}")

    # 4) human edit log
    edit_header, _ = parse_table((directory / EDIT_LOG_FILE).read_text(encoding="utf-8"))
    if edit_header != list(EDIT_LOG_COLUMNS):
        errors.append(f"{EDIT_LOG_FILE} 表头应为：{' | '.join(EDIT_LOG_COLUMNS)}")

    print(f"brief fields filled: {filled}/{len(BRIEF_FIELDS)}")
    print(f"directions: {len(rows)} (max {MAX_DIRECTIONS})")
    print(f"risk checks registered: {len(registered)}; reviewed: {len(by_key)}")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    new_parser = subparsers.add_parser("new", help="create a creative project directory")
    new_parser.add_argument("name", help="project directory name")
    new_parser.add_argument("--type", dest="work_type", required=True, help="work type")
    new_parser.add_argument(
        "--risk-check",
        dest="risk_checks",
        required=True,
        help=f"comma separated risk categories: {', '.join(RISK_CHECKS)}",
    )
    new_parser.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="parent directory for the new project (default: current directory)",
    )

    check_parser = subparsers.add_parser("check", help="check a creative project directory")
    check_parser.add_argument("directory", type=Path, help="project directory")

    args = parser.parse_args(argv)

    if args.command == "new":
        requested = [item.strip() for item in args.risk_checks.split(",") if item.strip()]
        new_project(args.name, args.work_type, requested, args.output)
        return 0

    directory = args.directory
    if not directory.is_dir():
        die(f"not a directory: {directory}")
    errors, warnings = check_project(directory)
    for warning in warnings:
        print(f"WARN: {warning}")
    if errors:
        print("\ncreative project check FAILED:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("creative project check ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
