#!/usr/bin/env python3
"""Full-text search and evidence-pack generator for 《AI 时代个人提升指南》 6.8.

Chapter 6.8 asks the Markdown stage of a programmer's knowledge base to
deliver one thing: within five minutes, find material you can actually
quote (``rg "AI Agent" knowledge-base/``), then let AI summarize it. The
sentence names the habit but the book shipped no runnable artefact for
it, so this attachment supplies one: ``search`` prints every hit as
``path:line`` so quotes stay checkable, and ``brief`` turns a search into
an evidence pack - hit list, reproducible command, slots for extracted
views, a gap judgement and the five self-check scores from 6.9.

Run from books/:

  python3 ai-personal-growth/resources/kb_search.py search ai-personal-growth "AI Agent" --limit 5
  python3 ai-personal-growth/resources/kb_search.py brief ai-personal-growth "AI Agent" \
      --task "写一篇 Agent 入门文章的素材核对" --output ./kb-brief.md

The tool only reads the directory you point it at. What it does NOT do:
call a model, summarize your notes, rank hits by importance, decide what
is missing, or judge whether the search was good. Finding is mechanical;
quoting stays checkable; every judgement slot in the brief is left for
the human-and-AI pass that follows. It is a teaching aid, not a search
engine replacement - ``rg`` remains the production answer.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_EXTS = (".md",)
DEFAULT_LIMIT = 20
MAX_EXCERPT = 160
PLACEHOLDER_VALUES = {"", "待定", " TBD", "TBD", "TODO", "todo", "待补充", "无"}
SCORE_NAMES = ("召回率", "准确性", "时效性", "可用性", "隐私安全")


def iter_text_files(root: Path, exts: tuple[str, ...]):
    """Yield files under root (depth-first, sorted) matching the extensions.

    Unreadable files are yielded with an error marker instead of aborting
    the whole sweep: one locked file must not hide the other hits.
    """
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() not in exts:
            continue
        yield path


def display_path(path: Path, root: Path) -> str:
    """Show hits relative to the searched root: short, portable, quotable.

    The brief already records the root once, so per-hit paths stay minimal.
    """
    try:
        return str(path.resolve().relative_to(root.resolve()))
    except ValueError:
        return str(path)


def excerpt(line: str) -> str:
    text = line.strip()
    if len(text) > MAX_EXCERPT:
        text = text[: MAX_EXCERPT - 1] + "…"
    return text


def search_directory(root: Path, pattern: str, exts: tuple[str, ...], limit: int):
    """Return (hits, skipped) where hits are (display, line_no, text) tuples."""
    regex = re.compile(pattern)
    hits: list[tuple[str, int, str]] = []
    skipped: list[str] = []
    for path in iter_text_files(root, exts):
        try:
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError) as exc:
            skipped.append(f"{display_path(path, root)}: {exc.__class__.__name__}")
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if regex.search(line):
                hits.append((display_path(path, root), line_no, excerpt(line)))
                if len(hits) >= limit:
                    return hits, skipped
    return hits, skipped


def render_brief(pattern: str, task: str, exts: tuple[str, ...], hits, command: str) -> str:
    """Render the evidence pack: recorded facts filled, judgements left open."""
    lines: list[str] = []
    lines.append("# 知识检索证据包")
    lines.append("")
    lines.append("真实任务：" + task)
    lines.append("检索词：`" + pattern + "`")
    lines.append("检索范围：`" + " ".join(exts) + "` 文件")
    lines.append("检索命令：`" + command + "`")
    lines.append("命中条数：" + str(len(hits)))
    lines.append("")
    lines.append("## 命中清单（已由工具记录，可直接引用）")
    lines.append("")
    for display, line_no, text in hits:
        lines.append(f"- `{display}:{line_no}` {text}")
    if not hits:
        lines.append("- （无命中：本次检索没有找到可引用素材）")
    lines.append("")
    lines.append("## 关键观点提取（人工或人机协作完成，工具不代填）")
    lines.append("")
    lines.append("1. 观点：")
    lines.append("   - 来源（命中清单中的 `path:line`）：")
    lines.append("   - 我的理解（同意/不同意/适用条件）：")
    lines.append("2. 观点：")
    lines.append("   - 来源：")
    lines.append("   - 我的理解：")
    lines.append("3. 观点：")
    lines.append("   - 来源：")
    lines.append("   - 我的理解：")
    lines.append("")
    lines.append("## 缺失判断")
    lines.append("")
    lines.append("- 这个主题我的知识库缺什么（哪类资料、哪年的证据、哪种反例）：")
    lines.append("- 哪些结论只能标“待验证”，需要重新搜索：")
    lines.append("")
    lines.append("## 五项自评（对应 6.9 的评测指标，1-5 分，本次先自填）")
    lines.append("")
    lines.append("| 指标 | 分数 | 依据 |")
    lines.append("|---|---|---|")
    for name in SCORE_NAMES:
        lines.append(f"| {name} |  |  |")
    lines.append("")
    lines.append("## 验收与回写")
    lines.append("")
    lines.append("- [ ] 从开始检索到拿到本证据包，不超过 5 分钟（6.8 的验收标准）")
    lines.append("- [ ] 上面每条引用的观点都带着 `path:line`，且我核对过原文")
    lines.append("- [ ] 缺失判断里至少写了一条，而不是留空")
    lines.append("- [ ] 把本次值得保留的 1 条观点回写到主题页或知识卡片")
    lines.append("- 下一步 20 分钟维护动作：")
    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kb_search",
        description="知识库全文检索与证据包生成（教学附件，只读不联网）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p):
        p.add_argument("root", type=Path, help="要检索的知识库目录")
        p.add_argument("pattern", help="正则检索词，例如 \"AI Agent\"")
        p.add_argument(
            "--ext",
            default=",".join(DEFAULT_EXTS),
            help="逗号分隔的文件后缀（默认 md；md,txt 会同时搜两种）",
        )
        p.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="最多列出多少条命中")

    p_search = sub.add_parser("search", help="列出命中，格式 path:line")
    add_common(p_search)

    p_brief = sub.add_parser("brief", help="生成证据包 Markdown")
    add_common(p_brief)
    p_brief.add_argument("--task", required=True, help="本次检索服务的真实任务，一句话")
    p_brief.add_argument(
        "--output",
        type=Path,
        default=None,
        help="证据包写入位置（默认打印到 stdout，不写文件）",
    )
    return parser


def parse_exts(raw: str) -> tuple[str, ...]:
    exts = tuple(
        ext.strip() if ext.strip().startswith(".") else "." + ext.strip()
        for ext in raw.split(",")
        if ext.strip()
    )
    return exts or DEFAULT_EXTS


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.limit < 1:
        print("kb_search: --limit 必须 >= 1", file=sys.stderr)
        return 2
    exts = parse_exts(args.ext)
    root: Path = args.root
    if not root.is_dir():
        print(f"kb_search: 不是目录：{root}", file=sys.stderr)
        return 2
    if not args.pattern.strip():
        print("kb_search: 检索词不能为空", file=sys.stderr)
        return 2

    command = (
        f"python3 ai-personal-growth/resources/kb_search.py {args.command} "
        f"{args.root} {args.pattern!r} --ext {args.ext} --limit {args.limit}"
    )
    if args.command == "brief":
        task = args.task.strip()
        if task in PLACEHOLDER_VALUES:
            print(
                "kb_search: --task 不能为空或占位值：证据包必须写清本次真实任务",
                file=sys.stderr,
            )
            return 2

    hits, skipped = search_directory(root, args.pattern, exts, args.limit)

    if args.command == "search":
        for display, line_no, text in hits:
            print(f"{display}:{line_no}: {text}")
        for entry in skipped:
            print(f"skipped {entry}", file=sys.stderr)
        total = len(hits)
        more = "（已达 --limit 上限，可能还有更多）" if total >= args.limit else ""
        print(f"命中 {total} 条{more}", file=sys.stderr)
        return 0 if total else 1

    # brief
    text = render_brief(args.pattern, args.task.strip(), exts, hits, command)
    for entry in skipped:
        print(f"skipped {entry}", file=sys.stderr)
    if args.output is None:
        print(text)
    else:
        args.output.write_text(text + "\n", encoding="utf-8")
        print(f"证据包已写入：{args.output}（命中 {len(hits)} 条）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
