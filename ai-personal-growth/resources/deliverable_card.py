#!/usr/bin/env python3
"""Next-round deliverable card generator and checker for 《AI 时代个人提升指南》第十章全书总结.

The closing summary prints a seven-field next-round deliverable card
(真实任务 / 目标对象 / 最小交付物 / 验证证据 / 复用资产 / 反馈入口 / 停止条件)
together with an explicit "未通过信号" column per field, and asks readers to
copy it into their knowledge base before starting the next 30 days. The
chapter carries no fillable artefact, so this attachment supplies one.

`new` writes a card whose fields map one-to-one onto the summary table.
`check` refuses a card that is missing fields, still on placeholders, or that
trips the chapter's own failure signals: a 真实任务 that only says
"提升 AI 能力 / 多用工具", a 目标对象 with no feedback audience beyond
oneself, a 最小交付物 trying to be several products at once, 验证证据
resting on subjective feeling, a 复用资产 that names nothing reusable, a
反馈入口 that can only wait for likes, or a 停止条件 that never stops.
It warns when two or more answers stay so thin that, per the chapter, the
next-round goal is probably still too large.

Fail-closed by design: a fresh card fails with every field named, exactly
like the other companion tools in this book.

Run from books/:

  python3 ai-personal-growth/resources/deliverable_card.py new weekly-report-flow \\
      --output ./card-out
  python3 ai-personal-growth/resources/deliverable_card.py check ./card-out/weekly-report-flow

What this tool does NOT do: it does not judge whether the goal is worth
pursuing, does not shrink the scope for you, does not verify that feedback
or evidence ever arrives, and is not a project-management system. Its value
is keeping the seven fields answerable and concrete before the next 30 days
start, instead of degrading to "我要更会用 AI".
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# The card fields, in the exact order the closing summary table prints them.
CARD_FIELDS = (
    "真实任务",
    "目标对象",
    "最小交付物",
    "验证证据",
    "复用资产",
    "反馈入口",
    "停止条件",
)

TASK_FIELD = "真实任务"
AUDIENCE_FIELD = "目标对象"
DELIVERABLE_FIELD = "最小交付物"
EVIDENCE_FIELD = "验证证据"
ASSET_FIELD = "复用资产"
FEEDBACK_FIELD = "反馈入口"
STOP_FIELD = "停止条件"

# 未通过信号, transcribed from the chapter's own table.
GENERIC_TASK_PHRASES = ("提升 AI 能力", "提升AI能力", "多用工具", "更会用 AI", "更会用AI", "多学点 AI", "多学AI")
AUDIENCE_WORDS = ("用户", "读者", "同事", "朋友", "客户", "社区", "团队", "学员", "同学", "同行", "读者群", "受众")
DELIVERABLE_SCOPE_WORDS = ("课程", "产品", "社群", "自动化系统", "训练营", "社区产品")
EVIDENCE_WORDS = ("事实来源", "来源", "测试", "命令", "diff", "用户反馈", "反馈", "截图", "链接", "复盘", "输出", "人工检查", "数据", "指标", "记录")
ASSET_WORDS = ("提示词", "清单", "代码", "案例", "SOP", "模板", "脚本", "流程", "卡片", "记录表", "工作流", "作品集")
FEEDBACK_ACTION_WORDS = ("评论", "试用", "转介绍", "反馈", "咨询", "回复", "联系", "评价", "预约", "提问", "转发", "投稿")
STOP_SIGNAL_WORDS = ("反馈", "证据", "信号", "验证", "试用", "问卷", "指标", "数据", "周", "天", "小时", "次")
FEEDBACK_LAZY_PHRASES = ("等点赞", "等赞", "点赞再说", "看看反响", "静待花开")
STOP_NEVER_PHRASES = ("继续堆功能", "没有停止", "一直做下去", "继续加功能", "不设停止", "永不停止")

PLACEHOLDERS = {"待定", "tbd", "n/a", "na", "none", "填一下", "随便", "大概", "不知道", "我要更会用 AI", "继续努力"}
# Answers this thin cannot say what the next round actually delivers.
THIN_LENGTH = 4
# The chapter: 两项以上写不具体 → 目标还太大, 先缩到 7 天内能交付的一小块.
THIN_WARN_LENGTH = 10
THIN_WARN_COUNT = 2

CARD_FILE = "deliverable-card.md"
STATE_FILE = "state.json"
REQUIRED_FILES = (CARD_FILE, STATE_FILE)

FIELD_RE = re.compile(r"^-\s*(?P<name>[^：:]+)[：:]\s*(?P<value>.*)$")


def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_fields(text: str) -> dict[str, str]:
    """Read `字段：值` lines (the card uses this shape)."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            name = match.group("name").strip()
            # Template lines may carry hint text; keep the canonical name.
            values[name.rstrip("？?；;，, ")] = match.group("value").strip()
    return values


def render_card(name: str) -> str:
    return f"""# 下一轮可交付成果卡：{name}

对应第十章全书总结的七字段卡。逐项填写；最小通过标准：回答“下一轮交付哪一小块、给谁看、怎么验证、留下什么可复用资产、什么时候停”。

- 真实任务：
- 目标对象：
- 最小交付物：
- 验证证据：
- 复用资产：
- 反馈入口：
- 停止条件：

## 填写口径

- 真实任务——写清一个正在发生的工作、学习、创作或收入问题；只写“提升 AI 能力”“多用工具”不达标。
- 目标对象——写清谁会使用、阅读、试用或评价这个成果；只有自己收藏、没有任何反馈对象不达标。
- 最小交付物——限定为一页文档、一个模板、一个脚本、一个小工具或一次试用服务；同时想做课程、产品、社群和自动化系统不达标。
- 验证证据——预先写明事实来源、测试命令、用户反馈、截图或复盘记录；只用主观感受判断不达标。
- 复用资产——指定要沉淀的提示词、清单、代码、案例、SOP 或工作流；做完无法迁移到下一次任务不达标。
- 反馈入口——写清希望别人评论、试用、转介绍、付费咨询或给出反例的动作；发布后只能等点赞不达标。
- 停止条件——写清什么证据不足时要缩小、暂停或换题；没有停止条件不达标。
- 若七项里有两项以上写不具体，下一轮目标就还太大，先缩到 7 天内能交付的一小块。
- 这张卡帮你在动手前想清楚，不判断目标是否值得、不替你缩小范围、不验证反馈是否到来，也不是项目管理系统。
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
            errors.append(f"{CARD_FILE} 字段“{field}”仍是占位值或书里点名的空泛写法")
            continue

    task = values.get(TASK_FIELD, "")
    if task and task.lower() not in PLACEHOLDERS:
        if any(phrase in task for phrase in GENERIC_TASK_PHRASES):
            errors.append(
                f"{CARD_FILE} 真实任务不能只写“提升 AI 能力 / 多用工具”，要写清一个正在发生的具体问题"
            )
        elif len(task.strip("，。,.；; ")) < THIN_LENGTH:
            errors.append(f"{CARD_FILE} 真实任务太短，看不出下一轮要改造哪个具体问题")

    audience = values.get(AUDIENCE_FIELD, "")
    if audience and audience.lower() not in PLACEHOLDERS and not any(word in audience for word in AUDIENCE_WORDS):
        errors.append(
            f"{CARD_FILE} 目标对象里没有任何反馈对象（用户/读者/同事/客户等），只有自己收藏不算通过"
        )

    deliverable = values.get(DELIVERABLE_FIELD, "")
    if deliverable and deliverable.lower() not in PLACEHOLDERS:
        scope_count = sum(1 for word in DELIVERABLE_SCOPE_WORDS if word in deliverable)
        if scope_count >= 3:
            errors.append(
                f"{CARD_FILE} 最小交付物同时想做 {scope_count} 个大件（课程/产品/社群/自动化系统等），先缩成一个"
            )
        elif len(deliverable.strip("，。,.；; ")) < THIN_LENGTH:
            errors.append(f"{CARD_FILE} 最小交付物太短，说不清交付的到底是哪一小块")

    evidence = values.get(EVIDENCE_FIELD, "")
    if evidence and evidence.lower() not in PLACEHOLDERS and not any(word in evidence.lower() for word in EVIDENCE_WORDS):
        errors.append(
            f"{CARD_FILE} 验证证据里没有任何可核对的凭据（事实来源/测试命令/用户反馈/截图/复盘记录等），"
            "只用主观感受判断不达标"
        )

    asset = values.get(ASSET_FIELD, "")
    if asset and asset.lower() not in PLACEHOLDERS:
        if "无法迁移" in asset or "不可复用" in asset or "一次性" in asset:
            errors.append(f"{CARD_FILE} 复用资产写成了无法迁移的一次性产物，先指定能留下的模板/清单/提示词/SOP")
        elif not any(word in asset for word in ASSET_WORDS):
            errors.append(
                f"{CARD_FILE} 复用资产没有点名要沉淀的东西（提示词/清单/代码/案例/SOP/模板/工作流等）"
            )

    feedback = values.get(FEEDBACK_FIELD, "")
    if feedback and feedback.lower() not in PLACEHOLDERS:
        if any(phrase in feedback for phrase in FEEDBACK_LAZY_PHRASES) or not any(
            word in feedback for word in FEEDBACK_ACTION_WORDS
        ):
            errors.append(
                f"{CARD_FILE} 反馈入口没有明确的下一步动作（评论/试用/转介绍/回复/评价等），只能等点赞不达标"
            )

    stop = values.get(STOP_FIELD, "")
    if stop and stop.lower() not in PLACEHOLDERS:
        if any(phrase in stop for phrase in STOP_NEVER_PHRASES):
            errors.append(f"{CARD_FILE} 停止条件写成了永不停止，先写清什么证据不足时要缩小、暂停或换题")
        elif not any(word in stop for word in STOP_SIGNAL_WORDS):
            errors.append(
                f"{CARD_FILE} 停止条件里没有任何可观察信号（反馈/证据/验证/试用/时间窗口等），无法判断何时该停"
            )

    if not errors:
        thin = [
            field
            for field in CARD_FIELDS
            if len(values.get(field, "").strip("，。,.；; ")) < THIN_WARN_LENGTH
        ]
        if len(thin) >= THIN_WARN_COUNT:
            warnings.append(
                f"{CARD_FILE} 有 {len(thin)} 项写得太短（{'、'.join(thin)}）："
                "按书里的口径，两项以上写不具体说明下一轮目标还太大，先缩到 7 天内能交付的一小块"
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

    new_parser = subparsers.add_parser("new", help="create a next-round deliverable card directory")
    new_parser.add_argument("name", help="project directory name")
    new_parser.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="parent directory for the new project (default: current directory)",
    )

    check_parser = subparsers.add_parser("check", help="check a deliverable card directory")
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
        print("\nDeliverable card check FAILED:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("Deliverable card check ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
