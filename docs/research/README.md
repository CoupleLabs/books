# Books 同类项目调研

**优先看三个项目。** [Hello-Agents](004-hello-agents.md) 展示怎样把知识点串成可交付的项目，[30 seconds of code](002-30-seconds-of-code.md) 展示怎样让同一篇内容从多个主题进入，[AI Skills for Everyone](016-ai-skills-for-everyone.md) 则为第一次练习备好输入样本、输出要求和检查步骤。它们分别对应本仓库的 Agent 工程、技术卡片和个人成长三条读者路径。

本仓库最值得保留的是对“做完了”的具体定义。成长书要求留下可验证的成果，Agent 书要求说明什么条件下可以上线，技术卡片要求指出易错点和检查方法。**最值得先改的是从书名到第一次动手之间的导航。** 现有练习和样本已经足以测试任务入口是否有用。

## 按 Stars 排名

2026-12-12 选取 18 个 GitHub 公开仓库，按同一次查询的 Stars 降序编号。点击项目名查看操作过程、同类对照、本地材料和建议试验。最后一列是对 Books 的建议。

| 排名 | 项目 | Stars | 分组 | 核心功能 | 读者或作者做什么 | 可借鉴做法 |
|---:|---|---:|---|---|---|---|
| 001 | [Hello 算法](001-hello-algo.md) | 133,239 | 技术教材 | 动画与多语言代码 | 观察交换过程，比较优化前后 | 给排错题加状态图 |
| 002 | [30 seconds of code](002-30-seconds-of-code.md) | 129,721 | 技术速查 | 按标签、语言与描述搜索 | 查片段，沿合集继续阅读 | 让一张卡进入多条路径 |
| 003 | [Generative AI for Beginners](003-generative-ai-for-beginners.md) | 125,249 | 技术教材 | 概念课与构建课 | 改造生成应用，对照作业解答 | 给同一练习设两种起点 |
| 004 | [Hello-Agents](004-hello-agents.md) | 89,779 | Agent 工程 | 自建框架与完整项目 | 交付可复现的多智能体应用 | 把毕业项目接到灰度评审 |
| 005 | [AI Engineering from Scratch](005-ai-engineering-from-scratch.md) | 83,067 | Agent 工程 | 分阶段实现与本地判题 | 生成时间线和回归报告 | 让读者先修一条失败记录 |
| 006 | [动手学深度学习](006-d2l-zh.md) | 82,981 | 技术教材 | 公式、代码与练习同章 | 修改实验，对照参数和误差 | 把示例变成可控实验 |
| 007 | [AI Agents for Beginners](007-ai-agents-for-beginners.md) | 82,887 | Agent 工程 | 按设计模式选课 | 结合轨迹解释延迟与成本 | 把观测结果接入发布决策 |
| 008 | [Prompt Engineering Guide](008-prompt-engineering-guide.md) | 80,703 | AI 应用 | 按方法名找示例与限制 | 对照提示、示例和输出 | 从失败现象反查方法 |
| 009 | [tldr pages](009-tldr.md) | 64,408 | 技术速查 | 按命令查常用操作 | 选择示例并替换参数 | 把最常用的动作放在页首 |
| 010 | [React TypeScript Cheatsheets](010-react-typescript-cheatsheets.md) | 47,088 | 技术速查 | 按 React API 解释类型 | 比较签名和类型错误 | 把类型问题与运行问题分开 |
| 011 | [Hugging Face Agents Course](011-hugging-face-agents-course.md) | 36,292 | Agent 工程 | 多框架课程与统一题集 | 提交答案，核对分数和排名 | 拆开任务得分与放行条件 |
| 012 | [mdBook](012-mdbook.md) | 22,371 | 写作与出版 | Markdown 目录与网页阅读 | 构建可搜索的分章网页 | 验证从搜索结果返回目录的路径 |
| 013 | [Quick Reference 中文速查表](013-quick-reference.md) | 15,255 | 技术速查 | 中文分类与单页速查 | 快速定位语法和 API | 给长路径加一张短索引 |
| 014 | [Jupyter Book](014-jupyter-book.md) | 4,299 | 写作与出版 | 正文内嵌可执行单元 | 缓存计算输出，生成网页和 PDF | 标出示例结果如何生成 |
| 015 | [零基础学 AI](015-ai-beginner-guide.md) | 245 | AI 应用 | 按基础和目标分流 | 用预算与时间检查生成计划 | 在首页写明起点和验收条件 |
| 016 | [AI Skills for Everyone](016-ai-skills-for-everyone.md) | 108 | AI 应用 | 场景教程与样例工作区 | 从零散输入生成两份周报材料 | 把首轮练习和长期复盘接起来 |
| 017 | [Textbook Writer Skills](017-textbook-writer-skills.md) | 58 | 写作与出版 | 先设计学习目标与评价任务 | 确认章节规划，编写并核对习题 | 增加迁移题，检验能否举一反三 |
| 018 | [Book Writing Skills](018-book-writing-skills.md) | 3 | 写作与出版 | 分开审文字、论证与事实 | 逐条处理意见，构建不同版本 | 让修订决定可追溯 |

## 横向比较

以读者或作者要完成的任务分组。三组直接对应书稿，技术教材用于比较教学方式，写作与出版工具用于比较作者流程。每个项目只计一次。

| 任务 | 同类项目的共同点 | 关键差异 | 本仓库的对应位置 |
|---|---|---|---|
| 借助 AI 完成日常工作 | 都让用户带着示例练习 | [008](008-prompt-engineering-guide.md) 从方法名查用法，[015](015-ai-beginner-guide.md) 按起点选路线，[016](016-ai-skills-for-everyone.md) 直接发给读者一套样本 | [成长书](../../ai-personal-growth/README.md) 把单次试用延伸到 30 天行动、反馈和下一轮交付 |
| 开发与评估 Agent | 都将工程概念落实到程序或项目 | [004](004-hello-agents.md) 看复现材料，[005](005-ai-engineering-from-scratch.md) 看分阶段测试，[007](007-ai-agents-for-beginners.md) 看运行指标，[011](011-hugging-face-agents-course.md) 看统一题集得分 | [Agent 书第 8 至 10 章和附录](../../ai-agent-best-practices/chapters/README.md) 要把评估结果转成发布范围、回滚与交接决定 |
| 快速解决开发问题 | 都把技术知识拆成可单独访问的单元 | [002](002-30-seconds-of-code.md) 按描述和主题找，[009](009-tldr.md) 按命令找，[010](010-react-typescript-cheatsheets.md) 按类型问题找，[013](013-quick-reference.md) 按技术名称查整页 | [卡片索引](../../tech-cards-handbook/chapters/README.md) 有 8 个技术栈、276 张卡，其中 101 张是 Agent 实践卡，另有跨栈复盘路径和[可复制样本](../../tech-cards-handbook/samples/README.md) |
| 把概念教到能操作 | 都把讲解与代码安排在一起 | [001](001-hello-algo.md) 靠逐步图解，[003](003-generative-ai-for-beginners.md) 靠改造应用，[006](006-d2l-zh.md) 靠改变变量观察实验结果 | [分页调试练习](../../ai-personal-growth/resources/pagination_debug_demo.py) 有意提供错误和修正两个实现，适合练习先预测、再验证 |
| 编写、审校与发布 | 都围绕可维护的章节组织生产 | [017](017-textbook-writer-skills.md) 关注教学设计，[018](018-book-writing-skills.md) 关注审校决定，[012](012-mdbook.md) 关注阅读导航，[014](014-jupyter-book.md) 关注执行与输出 | [本地 CLI](../../.agents/README.md) 生成和审查候选稿，[发布检查](../../scripts/verify_release_readiness.py) 覆盖两本长书，[卡片检查](../../scripts/verify_tech_cards.py) 单独运行 |

## 纵向比较

下面沿同一任务从起点走到验收。各环节引用不同项目的做法，组合路线是调研建议，未实施跨项目集成。

### 从零散笔记到可复用的周报

1. **第一次动手。** 参考 [016 的周报样本](016-ai-skills-for-everyone.md)，用虚构记录分别生成负责人摘要和详细周报。逐条找出原文支持，记录遗漏和编造。
2. **第二次改进。** 借用 [015 的约束对照](015-ai-beginner-guide.md)，只改变收件人、篇幅或风险字段中的一项。若格式仍不稳定，再查 [008 的少样本方法](008-prompt-engineering-guide.md)。
3. **判断是否值得继续。** 回到[耗时对照表](../../ai-personal-growth/resources/workflow-time-comparison.md)，比较难度相近的两次任务，把准备和返工算进去。再用[下一轮成果卡](../../ai-personal-growth/resources/deliverable_card.py)说明复用对象、反馈入口和停止条件。一次生成成功不足以证明长期节省时间。

### 从能跑的工单 Agent 到灰度决策

| 环节 | 参考材料 | 能回答的问题 | 仍需补的证据 |
|---|---|---|---|
| 交付 | [004 毕业设计](004-hello-agents.md) | 别人能按说明复现吗 | 换一组输入后的表现 |
| 比较 | [011 结课评分](011-hugging-face-agents-course.md) | 两版在同一题集上的答案如何 | 工单场景的权限和失败样本 |
| 定位 | [007 生产观测](007-ai-agents-for-beginners.md) 与 [005 调试器](005-ai-engineering-from-scratch.md) | 异常集中在哪一步，成本为何变化 | 这些变化是否触发限制或回滚 |
| 决策 | [附录 A 清单](../../ai-agent-best-practices/chapters/appendix-production-readiness-checklist.md)、[B 样例](../../ai-agent-best-practices/chapters/appendix-production-readiness-filled-example.md)、[C 主持脚本](../../ai-agent-best-practices/chapters/appendix-release-review-facilitator-script.md) | 哪些操作允许灰度，谁负责复审 | 用自己系统的实测结果替换教学样例 |

最能体现差异的练习是让两个版本答对相同数量的工单，其中一版缺少关键审批证据。要求读者分别给出任务分数和放行判断，说明为什么两个结论可能不同。

### 从“页面卡”到可复查的修复

先用 [013](013-quick-reference.md) 找到 Profiler 的位置，再用[本地测量卡](../../tech-cards-handbook/chapters/react/profiler-measures-before-optimizing.md)记录一次具体交互。遇到回调参数报错时查 [010](010-react-typescript-cheatsheets.md)，怀疑函数身份导致多余渲染时读[本地 useCallback 卡](../../tech-cards-handbook/chapters/react/usecallback-stabilizes-callback-identity.md)。最后复测同一交互。两条路径的验收分别是类型错误消失、测量结果改善，不能互相替代。

### 从选题到读者拿到书

[017](017-textbook-writer-skills.md) 提醒作者动笔前先写一道能检验迁移能力的题。[018](018-book-writing-skills.md) 提供分开看文字、论证和事实的审校方法。结合本仓库的[写作实现](../../.agents/book_writer.py)，可以把学习目标交给写作步骤，把审校决定留在对话里，继续由作者决定是否写回。导出后分别参考 [012](012-mdbook.md) 检查读者能否找到章节、参考 [014](014-jupyter-book.md) 检查示例输出能否重现。

## 本仓库优先试什么

以下为建议的验证顺序，尚未改动书稿或做用户测试。

| 顺序 | 观察与试验 | 通过条件 |
|---:|---|---|
| 1 | [根目录](../../README.md) 以书名和读者分类，练习散在各书中。先用下方三个任务入口做一次找路测试 | 初次读者选定任务后，两次点击内能打开对应材料，并说出要交什么 |
| 2 | 把附录 B.6 的有限放行样例和 B.7 的阻断反例并排，先遮住结论让读者判断 | 读者能指出哪条证据改变了结论，能区分有限放行和必须阻断 |
| 3 | 把已有跨栈路径扩展为按症状进入的索引，只引用原卡 | 用“切换后显示旧数据”和“页面卡顿”分别测试，读者能选出不同的首查卡与验证方法 |

**三个可直接试读的入口**

- 想知道 AI 有没有节省工作时间，打开[耗时对照表](../../ai-personal-growth/resources/workflow-time-comparison.md)，填一条包含返工的记录。
- 准备评审客服 Agent，打开[门禁填写样例](../../ai-agent-best-practices/chapters/appendix-production-readiness-filled-example.md)，说出允许范围和一项阻断条件。
- 切换筛选条件后看到旧结果，打开[旧请求不能覆盖更新状态](../../tech-cards-handbook/chapters/react/stale-request-must-not-overwrite-newer-state.md)，指出哪一次响应应被忽略。

## 采集与边界

- **范围。** 本地基线为 Git 提交 `b4f2854`。审读根目录、三本书的索引、代表性章节、样本、写作 CLI 和相关验证脚本。此次评审聚焦读者路径和内容生产，未逐章审校。
- **检索。** 2026-12-12 通过 GitHub 搜索和网页检索寻找中英文项目，使用 [AI Agents 课程](https://github.com/search?q=ai+agents+course&type=repositories)、[中文 AI 入门](https://github.com/search?q=AI+%E5%85%A5%E9%97%A8&type=repositories)、[技术速查](https://github.com/topics/cheatsheet)、[Markdown 图书](https://github.com/search?q=markdown+book&type=repositories)、[非虚构写作](https://github.com/topics/book-writing) 等入口。
- **筛选。** 项目须覆盖本仓库至少一项具体任务，并有可查看的章节、样本、模板或实现。保留能提供不同对照的代表项目，排除纯链接集合、重复镜像和仅提供通用模型运行能力的框架。未设 Stars 下限。排名限于这 18 个样本，不代表 GitHub 全站前 18 名。
- **数据。** 2026-12-12 08:28 UTC（洛杉矶 00:28）通过 [GitHub GraphQL](https://docs.github.com/en/graphql/reference/repos#repository) 一次读取全部样本的 `nameWithOwner`、`stargazerCount` 和默认分支提交，按 Stars 降序，同数时按仓库全名排序。单篇页首链接到仓库，文末链接固定到当次提交。Stars 会变动，只反映仓库累计关注度，不能衡量学习效果或适用性。
- **证据。** 每项查阅项目说明和至少一份具体材料。功能描述基于上游公开材料，未安装或运行外部项目。对照、取舍与试验属于本次分析。书稿导出、代码运行和事实核验各有不同的证明范围。
