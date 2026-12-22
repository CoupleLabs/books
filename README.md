# Books 写作仓库

每本书独立维护 Markdown 书稿。当前进度和下一步以各书 README 为准，仓库目录约束见 [AGENTS.md](AGENTS.md)。

## 先做一个任务

| 你想解决什么问题？ | 从这里开始 | 做完后留下什么？ |
|---|---|---|
| AI 写得更快，总共省时间了吗？ | 打开[工作流耗时对照表](ai-personal-growth/resources/workflow-time-comparison.md)，先算演示数据，再记录自己的任务 | 一组按相同标准验收的记录，包含准备、执行、检查和返工 |
| 两个客服 Agent 得分相同，都能上线吗？ | 读[工单评审练习](ai-agent-best-practices/resources/release-review-exercise.md)，先独立裁决，再核对答案 | 两份发布决定，各写清允许范围、关键证据和复审条件 |
| 切换筛选条件后，怎么又显示旧数据了？ | 读[旧请求不能覆盖更新状态](tech-cards-handbook/chapters/react/stale-request-must-not-overwrite-newer-state.md)，或[按其他症状找卡](tech-cards-handbook/chapters/README.md#按症状找卡) | 一次能复现问题的响应顺序，以及修复后页面应保留的结果 |

## 先预测，再验证

选一题，先写下预期结果，再只改变一个条件。以下练习都可在本地完成，无需模型账号。

| 练习 | 只改什么？ | 怎样核对？ |
|---|---|---|
| [分页为什么多出一页？](ai-personal-growth/resources/pagination-worksheet.md) | 总数不变，换每页条数 | 纸笔画出每页装了几条，或用 Python 3 对照两版结果 |
| [同样的分数，哪个版本要阻断？](ai-agent-best-practices/resources/trace-exercise.md) | 替换第二条用例的工具事件 | 手算失败编号和原因，或用 Python 3.10+ 与 PyYAML 回放 |
| [最后显示谁的资料？](tech-cards-handbook/resources/request-replay.html) | 改变响应顺序、成败或请求身份 | 在本地浏览器打开 HTML，先预测再逐步回放。在 GitHub 浏览时先下载这个文件 |

## 书籍入口

| 书名 | 读者与主题 |
|---|---|
| [《AI 游乐园》](ai-family-handbook/README.md) | 零基础家庭读者（小学生与普通成人/家长）；四岛十二关图解互动指南，覆盖语言大脑、Prompt、多模态、RAG 与记忆、Tool Use/MCP、Workflow、Skills、Eval 护栏、Loop、Coding Agent、Multi-Agent 与 Personal Agent |
| [《AI 时代个人提升指南》](ai-personal-growth/README.md) | 普通知识工作者、学生、创作者和程序员；学习、工作、创作与职业成长 |
| [《AI Agent 最佳实践指南》](ai-agent-best-practices/README.md) | 开发者和技术负责人；Agent 架构、工具、评估、部署与安全 |
| [《技术卡片随身宝典》](tech-cards-handbook/README.md) | 日常开发；按语言和工程问题查找短卡片 |

## 按任务选择资料

- 新增或重组内容：查看目标书的定位和目录；候选内容先进入 `.drafts/`，进入正式书稿结构后放入 `chapters/`。
- 局部修订：读取目标段落和直接相关引用；涉及目录或计数时同步对应索引。
- 事实更新：核验变化的 API、版本、数据或结论，保留来源和真实访问日期。
- 发布整理：按该书检查清单复核结构、术语、引用和格式。
- 了解阅读路径的设计依据，查看[同类项目调研](docs/research/README.md)、[第一阶段阅读路径](docs/plans/2026-12-12-reader-paths.md)和[第二阶段练习计划](docs/plans/2026-12-12-phase-2-practice.md)。
- 使用本地写作 CLI：查看 [.agents/README.md](.agents/README.md)。它是显式调用的写作工具，不是每次编辑的前置流程。

审查发现默认在对话中汇报；README 只维护当前状态和剩余工作，历史修改可通过 Git 查询。

## 验证入口

命令从仓库根目录运行。选择与改动有关的检查，失败后修复本轮引入的问题再重跑相关检查。

| 改动 | 检查 |
|---|---|
| 家庭互动科普书结构、插图、相对链接与交互沙盒契约 | `python3 scripts/verify_ai_family_handbook.py`（构建站点后加 `--check-dist`） |
| 家庭互动科普书 GitHub Pages 静态站点构建 | `npm --prefix site run build` |
| 分页与轨迹练习的输入、脚本或答案 | `python3 scripts/test_reader_exercises.py`（Python 3.10+，需 PyYAML） |
| 普通文案 | 审读修改段落，运行 `git diff --check -- <paths>` |
| 两本书任一本的发布决定前事实基线 | `python3 scripts/verify_release_readiness.py`（单入口：自测回归 + 书稿检查 + 导出渲染 smoke；加 `--online` 附带个人成长书外链巡检） |
| 技术卡片目录、计数、样本、本地链接或 AI Agent 卡片结构 | `python3 scripts/verify_tech_cards.py --full-only` |
| 技术卡片中的语言代码示例 | 加跑 `python3 scripts/verify_all_cards.py --language <language>` |
| 个人成长书的外部引用 | `python3 scripts/verify_ai_personal_growth_refs.py` |
| 个人成长书导出渲染试跑（需 pandoc） | `python3 scripts/export_ai_personal_growth_smoke.py` |
| 个人成长书外链可用性巡检（联网，供人工事实核验排序） | `python3 scripts/check_ai_personal_growth_urls.py` |
| 外链巡检分类逻辑（无网络回归） | `python3 scripts/test_check_ai_personal_growth_urls.py` |
| Agent 实践书导出渲染试跑（需 pandoc） | `python3 scripts/export_ai_agent_best_practices_smoke.py` |
| Agent 实践书导出目录检查实现（无 pandoc 回归） | `python3 scripts/test_agent_export_navigation.py` |
| Agent 实践书第一章工具循环（需安装该节固定版本依赖，无模型 API 请求） | `python scripts/verify_agent_intro_example.py` |
| Agent 实践书第一章线程记忆对照（同上，无模型 API 请求） | `python ai-agent-best-practices/resources/thread_memory_demo.py` |
| Agent 实践书第六章 SQLite 跨进程恢复（另需该节固定版本 SQLite 依赖，无模型 API 请求） | `python ai-agent-best-practices/resources/sqlite_thread_memory_demo.py` |
| Agent 实践书第七章工具网关（Python >=3.10，仅标准库，无模型 API 请求） | `python3 ai-agent-best-practices/resources/tool_gateway_demo.py` |
| Agent 实践书第八章搜索调用证据（需第一章固定版本依赖，无模型 API 请求） | `python scripts/verify_agent_search_evidence.py` |
| Agent 实践书第八章 Runner 门禁（需 PyYAML，本地 trace 夹具，无模型 API 请求） | `python3 scripts/verify_agent_runner_gate.py` |
| Agent 实践书第九章存活/就绪 HTTP 对照（Python >=3.10，仅标准库，无外部依赖请求） | `python3 ai-agent-best-practices/resources/health_probe_demo.py` |
| Agent 实践书第九章告警规则（需 PyYAML 与 Prometheus promtool，合成 counter，无外部服务请求） | `python3 scripts/verify_agent_alert_rules.py --promtool /path/to/promtool` |
| Agent 实践书第十章审批绑定对照（Python >=3.10，仅标准库，无模型 API 请求） | `python3 ai-agent-best-practices/resources/approval_binding_demo.py` |
| Agent 实践书发布格式/引用/术语一次检 | `python3 scripts/verify_ai_agent_best_practices.py` |
| 两本书任一本的表格宽度无头渲染审计（需 Chrome，缺省跳过） | `python3 scripts/audit_table_overflow.py --book <growth\|agent>` |
| 卡片 verifier 实现 | 对应 `scripts/test_verify_*.py`；聚合回归与书稿检查用 `python3 scripts/verify_tech_cards.py` |
| Agent 实践书发布检查实现 | `python3 scripts/test_verify_ai_agent_best_practices.py` |
| 引用日期校验或写作 CLI | 分别运行 `python3 scripts/test_verify_ai_personal_growth_refs.py`、`python3 scripts/test_book_writer.py` |

卡片检查覆盖本地链接路径、卡片计数和样本索引；不验证外链可达性或锚点。个人成长书检查引用格式与日期合法性，不证明来源内容仍然正确。写作 CLI 测试使用临时书稿和模拟进程，不调用付费模型。
