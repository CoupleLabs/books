#!/usr/bin/env python3
"""Red-line blocking record generator and checker for 《AI 时代个人提升指南》 9.10 / A.18.

Section 9.10 and appendix A.18 print the same eight-field blocking record
(触发场景 / 触发红线 / 已停止动作 / 已暴露材料 / 人工拒绝或降级理由 /
补救动作 / 证据保留 / 下一条安全命令) and define a minimum passing
standard: the record must answer where the risk was, what was stopped, why
automation was refused or downgraded, what was remediated, and which single
low-risk action is allowed next. Neither section carries a fillable
artefact, so this attachment supplies one.

`new` writes a blocking record whose fields map one-to-one onto the
9.10/A.18 template. `check` refuses a record that is missing fields, still
on placeholders, or whose 触发红线 line does not carry one of the seven
declared categories verbatim (事实 / 隐私 / 权限 / 版权 / 高影响决策 /
生产安全 / 能力外包) in every slash-separated entry: mixing a made-up
category into an otherwise valid line (e.g. 隐私 / 玄学风险) is rejected
just like a fully undeclared line, matching the template's "不要自造类别".
It warns when 已暴露材料 was left at the bare
"无敏感信息" default instead of naming what was actually checked.

Fail-closed by design: a fresh record fails with every field named, exactly
like the other companion tools in this book.

Run from books/:

  python3 ai-personal-growth/resources/redline_record.py new api-key-paste \\
      --output ./redline-out
  python3 ai-personal-growth/resources/redline_record.py check ./redline-out/api-key-paste

What this tool does NOT do: it does not verify the evidence exists, does not
judge whether the block was correct, does not detect lies, and is not an
incident-management system. Its value is keeping the eight fields answerable
so the record meets the minimum standard instead of degrading to
"AI 说有风险，已停止".
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# The record fields, in the exact order 9.10 and A.18 print them.
RECORD_FIELDS = (
    "触发场景",
    "触发红线",
    "已停止动作",
    "已暴露材料",
    "人工拒绝或降级理由",
    "补救动作",
    "证据保留",
    "下一条安全命令",
)
# The seven categories the template declares after 触发红线.
REDLINE_FIELD = "触发红线"
REDLINE_CATEGORIES = ("事实", "隐私", "权限", "版权", "高影响决策", "生产安全", "能力外包")
# 已暴露材料 legitimately has "nothing sensitive" answers; anything else must
# name what was exposed.
EXPOSURE_FIELD = "已暴露材料"
EXPOSURE_OK = {"无", "无敏感信息", "未暴露", "未发现敏感信息"}

PLACEHOLDERS = {"待定", "tbd", "n/a", "na", "none", "填一下", "随便", "大概", "不知道", "有风险，已停止"}
# A record that never names a concrete stop cannot meet the minimum standard.
STOP_FIELD = "已停止动作"
NEXT_FIELD = "下一条安全命令"

RECORD_FILE = "blocking-record.md"
STATE_FILE = "state.json"
REQUIRED_FILES = (RECORD_FILE, STATE_FILE)

FIELD_RE = re.compile(r"^-\s*(?P<name>[^：:]+)[：:]\s*(?P<value>.*)$")


def die(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_fields(text: str) -> dict[str, str]:
    """Read `字段：值` lines (the blocking record uses this shape)."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            name = match.group("name").strip()
            # Template lines end with ？ or ？；keep the canonical name.
            values[name.rstrip("？?；;，, ")] = match.group("value").strip()
    return values


def render_record(name: str) -> str:
    categories = " / ".join(REDLINE_CATEGORIES)
    return f"""# AI 使用红线阻断记录：{name}

对应 9.10 / 附录 A.18 的红线阻断记录模板，两处同一组字段。逐项填写；最小通过标准：能回答“风险在哪里、我停下了什么、为什么拒绝或降级、补救了什么、下一步只允许做什么”。

- 触发场景：
- 触发红线：
- 已停止动作：
- 已暴露材料：
- 人工拒绝或降级理由：
- 补救动作：
- 证据保留：
- 下一条安全命令：

## 填写口径

- 触发红线七类——{categories}；按实际勾写，可多写，不要自造类别。
- 触发场景——写清什么任务、什么材料、哪个环节出现红线苗头。
- 已停止动作——写到具体的发布、提交、上传、命令、调用或自动化流程；只写“已停止”不达标。
- 已暴露材料——暴露了哪些内容、影响范围多大；确实未暴露也要写明逐项查过什么。
- 人工拒绝或降级理由——为什么不能继续自动化？改为人工处理、草稿、只读分析还是最小样本？
- 补救动作——删除、脱敏、撤回、隔离、补核验、改权限、补测试还是换素材？
- 证据保留——原始来源、失败命令、日志、diff、审批记录、截图或沟通记录是什么？
- 下一条安全命令——只写一个低风险动作，不写“继续观察”这类无边界说法。
- 这张记录帮助留证和复盘，不核实证据真伪、不判断阻断是否正确，也不是事件管理系统。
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
    (target / RECORD_FILE).write_text(render_record(name), encoding="utf-8")
    (target / STATE_FILE).write_text(
        json.dumps({"version": 1, "name": name}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"project created: {target}")
    print(f"files: {', '.join(REQUIRED_FILES)}")
    print("next: fill the record, then run `check` on this directory")
    return target


def check_record(text: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    values = parse_fields(text)
    seen: set[str] = set()
    for field in RECORD_FIELDS:
        if field not in values:
            errors.append(f"{RECORD_FILE} 缺少字段：{field}")
            continue
        seen.add(field)
        value = values[field]
        if not value:
            errors.append(f"{RECORD_FILE} 字段“{field}”为空")
            continue
        if value.lower() in PLACEHOLDERS:
            errors.append(f"{RECORD_FILE} 字段“{field}”仍是占位值或不达标简答")
            continue

    redline = values.get(REDLINE_FIELD, "")
    if redline and redline.lower() not in PLACEHOLDERS:
        # 模板口径是"按实际勾写，可多写，不要自造类别"：按"/"拆成单项后，
        # 每一项都必须落到七类之一（允许"隐私（客户数据）"这类带括注的写法），
        # 混入任何自造类别（如"隐私 / 玄学风险"）都整条拒绝。
        entries = [e.strip() for e in redline.split("/")]
        bad = [e for e in entries if e and not any(c in e for c in REDLINE_CATEGORIES)]
        if bad or not entries:
            errors.append(
                f"{RECORD_FILE} 触发红线必须从七类中勾写（{' / '.join(REDLINE_CATEGORIES)}）：{redline!r}"
            )

    exposure = values.get(EXPOSURE_FIELD, "")
    if exposure in EXPOSURE_OK:
        warnings.append(
            f"{RECORD_FILE} 已暴露材料写的是“{exposure}”：请确认已逐项检查过材料，"
            "并把查过什么写进去（如“检查了 prompt 与两份附件，无客户数据”）"
        )

    stop = values.get(STOP_FIELD, "")
    if stop and stop.lower() not in PLACEHOLDERS and len(stop) < 8:
        errors.append(
            f"{RECORD_FILE} 已停止动作过于笼统：必须写到具体的发布、提交、命令、调用或流程"
        )
    nxt = values.get(NEXT_FIELD, "")
    if nxt and nxt.lower() not in PLACEHOLDERS and ("继续观察" in nxt or "后续再说" in nxt):
        errors.append(
            f"{RECORD_FILE} 下一条安全命令必须是一个明确的低风险动作，不能是“继续观察”"
        )
    return errors, warnings


def check_project(directory: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    missing = [name for name in REQUIRED_FILES if not (directory / name).is_file()]
    if missing:
        return [f"缺少文件：{', '.join(missing)}"], warnings

    record_text = (directory / RECORD_FILE).read_text(encoding="utf-8")
    record_errors, record_warnings = check_record(record_text)
    errors.extend(record_errors)
    warnings.extend(record_warnings)

    filled = sum(1 for field in RECORD_FIELDS if parse_fields(record_text).get(field))
    print(f"record fields filled: {filled}/{len(RECORD_FIELDS)}")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    new_parser = subparsers.add_parser("new", help="create a red-line blocking record directory")
    new_parser.add_argument("name", help="project directory name")
    new_parser.add_argument(
        "--output",
        type=Path,
        default=Path("."),
        help="parent directory for the new project (default: current directory)",
    )

    check_parser = subparsers.add_parser("check", help="check a blocking record directory")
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
        print("\nRed-line record check FAILED:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print("Red-line record check ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
