# 012 · mdBook

[返回总榜](README.md) · 写作与出版 · **22,371 Stars** · [rust-lang/mdBook](https://github.com/rust-lang/mdBook)

**如果把一本本地 Markdown 书交给手机读者，怎样让他从某章继续读、跳到附录再返回？**

## 纵向分析

1. **起点**　作者用 SUMMARY.md 描述章节层级。项目的用户指南本身就是一本示范书，目录包含创建、构建、预览、主题和扩展配置。
2. **操作**　构建 HTML 后，每章有独立页面。读者可从侧栏选章、用方向键或前后按钮翻页，窄屏可通过菜单展开目录。
3. **结果与边界**　按生成选项可使用主题切换和书内搜索。试读时能分别检查是否搜得到关键词、落到正确章节、继续向前或向后阅读。

## 横向对照

**与 [Jupyter Book](014-jupyter-book.md) 的异同**　两者都能生成网页书。mdBook 的示范重点是 Markdown 层级与阅读导航，Jupyter Book 同时管理可执行单元及其输出，更适合依赖计算结果的教材。

**本仓库**　[Agent 书导出脚本](../../scripts/export_ai_agent_best_practices_smoke.py)用 Pandoc 试导出 HTML 和 EPUB，并检查目录与目标。已有自动验证可以发现结构错误，手机上能否顺利找到并返回附录仍需实际试读。

## 建议试验

用第 8 章和附录 A、B 做临时阅读样本。让读者搜索一个报告字段，跳到填表示例，再回到说明章节。记录误跳和操作次数，确认收益后再决定是否维护额外的站点目录。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/rust-lang/mdBook/blob/c14af2ea0a140c43ab1575686836c8691de60dda/README.md)和[HTML 阅读导航](https://github.com/rust-lang/mdBook/blob/c14af2ea0a140c43ab1575686836c8691de60dda/guide/src/guide/reading.md)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
