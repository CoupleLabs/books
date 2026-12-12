# 018 · Book Writing Skills

[返回总榜](README.md) · 写作与出版 · **3 Stars** · [clutcher/book-writing-skills](https://github.com/clutcher/book-writing-skills)

**一本书反复修订时，作者如何分清事实错误、论证缺口和已经做过的取舍？**

## 纵向分析

1. **起点**　这个 Claude Code 插件面向非虚构书稿与论文。它把文本审查、论证审查、事实核对和来源收集分开，审查发现可以转成待处理意见。
2. **操作**　修订流程对照当前正文复查意见，作者选择处理方式后更新文本并记录决定。后续审查可查阅既有决定，减少同一问题反复提出的机会。
3. **结果与边界**　插件还覆盖印刷 PDF、屏幕 PDF 和 EPUB。项目对 Markdown 命名、BibTeX 引用和英文文体有具体假设，部分语言检查在非英文书稿上会跳过。

## 横向对照

**与 [Textbook Writer Skills](017-textbook-writer-skills.md) 的异同**　同样服务作者，Textbook Writer Skills 先问读者最终会做什么，这里更关心某条审校意见是否被妥善处理。作者可以据此分别处理新书规划和已有长稿。

**本仓库**　[本地写作工具](../../.agents/README.md)默认把审查结果交给终端，候选修订放入草稿目录。[实现](../../.agents/book_writer.py)在明确写回时还复查原文是否变化。仓库约定过程记录默认留在对话。

## 建议试验

借用“意见类型、证据、采纳决定”三项，在对话里区分可直接改的笔误、待查事实和作者偏好。用一条来源不足的意见试跑，确认它仍被标为待核验。沿用现有目录和记录规则，避免额外维护审校文件。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/clutcher/book-writing-skills/blob/2f32bec12de6c48ef7b997b6189e957082c1ac78/README.md)和[按审校意见修订的规则](https://github.com/clutcher/book-writing-skills/blob/2f32bec12de6c48ef7b997b6189e957082c1ac78/plugins/book/skills/revise-from-notes/SKILL.md)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
