# 014 · Jupyter Book

[返回总榜](README.md) · 写作与出版 · **4,299 Stars** · [jupyter-book/jupyter-book](https://github.com/jupyter-book/jupyter-book)

**当教材出现一段计算结果，读者和作者如何知道它对应哪段代码？**

## 纵向分析

1. **起点**　作者可以选择 Markdown 或 Jupyter Notebook，在内容里放代码单元、交叉引用、引文和带编号的公式。
2. **操作**　构建过程可执行代码单元并缓存输出。项目文档分别列出执行、站点构建与导出主题，便于将计算环境问题和页面展示问题分开处理。
3. **结果与边界**　同一材料可生成网页书和 PDF。复核时应区分重跑与命中缓存，尤其是在依赖版本或输入数据变动后，仍需确认旧结果是否适用。

## 横向对照

**与 [mdBook](012-mdbook.md) 的异同**　mdBook 适合验证连续阅读和搜索体验。Jupyter Book 的额外价值在于把正文与计算输出放在一起，采用它也意味着要管理执行环境和缓存。

**本仓库**　[卡片示例检查](../../scripts/verify_all_cards.py)按语言分派，[两书发布检查](../../scripts/verify_release_readiness.py)负责书稿与导出。现有设计可独立运行专门的验证器，阅读页面本身未必展示运行证据。

## 建议试验

先选[分页练习](../../ai-personal-growth/resources/pagination_debug_demo.py)，在预览中并排放输入、失败断言和修复后结果，并标明生成环境。修改输入后核对预览是否同步变化。只用可离线复现的案例评估成本。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/jupyter-book/jupyter-book/blob/580c5fcc20293d72d11b1db04e1771f5a4664e18/README.md)和[文档构建与执行目录](https://github.com/jupyter-book/jupyter-book/blob/580c5fcc20293d72d11b1db04e1771f5a4664e18/docs/myst.yml)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
