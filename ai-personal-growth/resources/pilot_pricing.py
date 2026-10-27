#!/usr/bin/env python3
"""Pilot value-pricing worksheet and offer-card checker for 《AI 时代个人提升指南》 7.7.

Chapter 7.7 argues value pricing with a piece of arithmetic (a flow that saves
5 hours a week at 200 yuan an hour saves roughly 4000 yuan a month) and then
asks for a pilot offer card whose price line must say it is an early pilot
price. The chapter carries no fillable artefact for either, so this attachment
supplies one: `new` writes a value-estimate sheet and the eight-line pilot
offer card from the chapter; `check` recomputes the monthly saving from the
inputs and refuses to let a card with missing fields, placeholder values,
inconsistent arithmetic or an unlabelled price pass as finished.

Run from books/:

  python3 ai-personal-growth/resources/pilot_pricing.py new weekly-report-flow \
      --output ./pricing-out
  python3 ai-personal-growth/resources/pilot_pricing.py check ./pricing-out/weekly-report-flow

The card fields map one-to-one onto the eight lines printed in 7.7. What this
tool does NOT do: verify the client actually pays, judge whether the price is
fair, estimate willingness to pay, or replace a real contract. The saving and
cost numbers are the author's own assertions; the value-evidence field exists
precisely so those assertions carry their provenance. It is a teaching aid,
not a quoting engine.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

# The eight lines of the pilot offer card, in the order chapter 7.7 prints
# them. 试点价格 is validated separately because it must self-label as a
# pilot price.
CARD_FIELDS = (
    "试点对象",
    "试点周期",
    "交付结果",
    "客户需要提供",
    "我不做什么",
    "验收方式",
    "试点价格",
    "试点结束决策",
)
# Numeric inputs of the 7.7 value-pricing arithmetic, plus the evidence line.
ESTIMATE_FIELDS = (
    "每周为客户节省（小时）",
    "客户人力成本（元/小时）",
    "每月按多少周估算",
    "每月为客户节省（元）",
    "价值依据",
)
PLACEHOLDERS = {"待定", "tbd", "n/a", "na", "none", "填一下", "随便", "大概", "不知道"}
WEEKS_MIN, WEEKS_MAX = Decimal("1"), Decimal("5.5")
# 7.7: "试点价格：可以低价，但必须写明是早期试点价。"
PRICE_MUST_CONTAIN = ("试点",)
# Recomputed vs declared monthly saving may differ by rounding only.
TOLERANCE = Decimal("0.5")

ESTIMATE_FILE = "value-estimate.md"
CARD_FILE = "pilot-offer.md"
STATE_FILE = "state.json"
REQUIRED_FILES = (ESTIMATE_FILE, CARD_FILE, STATE_FILE)

FIELD_RE = re.compile(r"^-\s*(?P<name>[^：:]+)[：:]\s*(?P<value>.*)$")


def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_fields(text: str) -> dict[str, str]:
    """Read `- 字段：值` lines (the card and estimate sheets use this shape)."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            values[match.group("name").strip()] = match.group("value").strip()
    return values


def parse_positive_decimal(raw: str) -> Decimal | None:
    """Parse a strictly positive decimal; reject blanks, junk and <= 0."""
    try:
        value = Decimal(raw)
    except InvalidOperation:
        return None
    if not value.is_finite() or value <= 0:
        return None
    return value


def render_estimate(name: str) -> str:
    return f"""# 价值核算：{name}

按 7.7 的价值定价算式填写：每月为客户节省 ≈ 每周节省小时数 × 每小时人力成本 × 每月周数。

- 每周为客户节省（小时）：
- 客户人力成本（元/小时）：
- 每月按多少周估算：
- 每月为客户节省（元）：
- 价值依据：

## 填写口径

- 小时数与成本要写来源：客户口径、访谈记录还是你自己的估算，写在“价值依据”里。
- 月周数常用 4（书中示例 5 × 200 × 4 = 4000）；按实际月份长度可用 4.33。
- “每月为客户节省”先自己算一遍；`check` 会重算并比对，不一致就是数字或算式错了。
- 这是你和客户沟通用的估算，不是合同承诺，也不是效果保证。
"""


def render_card(name: str) -> str:
    return f"""# 试点报价卡：{name}

对应 7.7 的八行卡。每项一行；确实不适用的写“无”并说明原因。

- 试点对象：
- 试点周期：
- 交付结果：
- 客户需要提供：
- 我不做什么：
- 验收方式：
- 试点价格：
- 试点结束决策：

## 填写口径

- 试点价格必须写明是早期试点价，例如“1500 元/月（早期试点价，两周期满恢复标准价）”。
- “我不做什么”至少写一条边界（长期维护、高风险自动执行、替代专业判断等）。
- 这张卡验证交易意愿，不是正式合同；没有客户付出代价前，它只是草稿。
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
    (target / ESTIMATE_FILE).write_text(render_estimate(name), encoding="utf-8")
    (target / CARD_FILE).write_text(render_card(name), encoding="utf-8")
    (target / STATE_FILE).write_text(
        json.dumps({"version": 1, "name": name}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"project created: {target}")
    print(f"files: {', '.join(REQUIRED_FILES)}")
    print("next: fill both sheets, then run `check` on this directory")
    return target


def check_estimate(text: str) -> tuple[list[str], Decimal | None]:
    errors: list[str] = []
    values = parse_fields(text)
    for field in ESTIMATE_FIELDS:
        if field not in values:
            errors.append(f"{ESTIMATE_FILE} 缺少字段：{field}")
            return errors, None

    hours = parse_positive_decimal(values["每周为客户节省（小时）"])
    cost = parse_positive_decimal(values["客户人力成本（元/小时）"])
    weeks_raw = values["每月按多少周估算"]
    monthly = parse_positive_decimal(values["每月为客户节省（元）"])
    if hours is None:
        errors.append(
            f"{ESTIMATE_FILE} 字段“每周为客户节省（小时）”必须是正数："
            f"{values['每周为客户节省（小时）']!r}"
        )
    if cost is None:
        errors.append(
            f"{ESTIMATE_FILE} 字段“客户人力成本（元/小时）”必须是正数："
            f"{values['客户人力成本（元/小时）']!r}"
        )
    weeks = None
    if weeks_raw:
        try:
            weeks = Decimal(weeks_raw)
        except InvalidOperation:
            weeks = None
    if weeks is None or not weeks.is_finite() or not WEEKS_MIN <= weeks <= WEEKS_MAX:
        errors.append(
            f"{ESTIMATE_FILE} 字段“每月按多少周估算”必须是 {WEEKS_MIN} 到 {WEEKS_MAX} "
            f"之间的数字：{weeks_raw!r}"
        )
    if monthly is None:
        errors.append(
            f"{ESTIMATE_FILE} 字段“每月为客户节省（元）”必须是正数："
            f"{values['每月为客户节省（元）']!r}"
        )
    evidence = values["价值依据"]
    if not evidence:
        errors.append(f"{ESTIMATE_FILE} 价值依据为空")
    elif evidence.lower() in PLACEHOLDERS:
        errors.append(f"{ESTIMATE_FILE} 价值依据仍是占位值")

    if hours is not None and cost is not None and weeks is not None and monthly is not None:
        recomputed = hours * cost * weeks
        if abs(recomputed - monthly) > TOLERANCE:
            errors.append(
                f"{ESTIMATE_FILE} 算式不一致：{hours} 小时/周 × {cost} 元/小时 × "
                f"{weeks} 周 ≈ {recomputed:.2f} 元/月，与填写的 {monthly} 不符"
            )
    return errors, monthly


def check_card(text: str, monthly: Decimal | None) -> tuple[list[str], list[str]]:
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
        elif value.lower() in PLACEHOLDERS:
            errors.append(f"{CARD_FILE} 字段“{field}”仍是占位值")

    price = values.get("试点价格", "")
    if price and price not in PLACEHOLDERS:
        if not any(word in price for word in PRICE_MUST_CONTAIN):
            errors.append(
                f"{CARD_FILE} 试点价格未标明是试点价：{price!r}（例如“1500 元/月（早期试点价）”）"
            )
        price_number = first_decimal(price)
        if price_number is not None and monthly is not None:
            if price_number > monthly:
                warnings.append(
                    f"试点价格 {price_number} 元高于每月为客户节省 {monthly} 元；"
                    "7.7 的口径是价值定价，高于客户价值需要额外依据"
                )
    if not values.get("我不做什么"):
        pass  # already reported as empty above
    elif values["我不做什么"].lower() in {"无", "none"}:
        errors.append(f"{CARD_FILE} “我不做什么”不能写无：至少一条交付边界")
    return errors, warnings


def first_decimal(text: str) -> Decimal | None:
    """Pull the first decimal number out of a price line like `1500 元/月（…）`."""
    match = re.search(r"\d+(?:\.\d+)?", text)
    if match is None:
        return None
    try:
        return Decimal(match.group(0))
    except InvalidOperation:
        return None


def check_project(directory: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    missing = [name for name in REQUIRED_FILES if not (directory / name).is_file()]
    if missing:
        return [f"缺少文件：{', '.join(missing)}"], warnings

    estimate_errors, monthly = check_estimate(
        (directory / ESTIMATE_FILE).read_text(encoding="utf-8")
    )
    errors.extend(estimate_errors)
    card_errors, card_warnings = check_card(
        (directory / CARD_FILE).read_text(encoding="utf-8"), monthly
    )
    errors.extend(card_errors)
    warnings.extend(card_warnings)

    filled_card = sum(
        1
        for field in CARD_FIELDS
        if parse_fields((directory / CARD_FILE).read_text(encoding="utf-8")).get(field)
    )
    print(f"card fields filled: {filled_card}/{len(CARD_FIELDS)}")
    if monthly is not None:
        print(f"declared monthly saving: {monthly}")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    new_parser = subparsers.add_parser("new", help="create a pilot pricing directory")
    new_parser.add_argument("name", help="project directory name")
    new_parser.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="parent directory for the new project (default: current directory)",
    )

    check_parser = subparsers.add_parser("check", help="check a pilot pricing directory")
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
        print("\npilot pricing check FAILED:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("pilot pricing check ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
