# 从任务到验收的阅读路径优化计划

依据 [18 个同类项目的横向与纵向调研](../research/README.md#本仓库优先试什么)，本轮先解决三个读者问题。沿用现有书稿、样本和卡片，以仓库 Markdown 为交付形式。

## 实施顺序与验收

| 顺序 | 读者问题 | 实施内容 | 验收方式 |
|---|---|---|---|
| 1 | 我今天能用这本书做什么？ | 在[仓库首页](../../README.md)列出耗时对照、工单评审、故障排查三项任务。每项写明第一步和完成标志，各书首页也提供入口 | 从仓库首页到耗时表、评审题或指定故障卡最多两次点击。耗时表能记录检查与返工，并能解释为什么执行变快仍可能没有节省时间 |
| 2 | 两个工单 Agent 答对一样多的题，都能上线吗？ | 把[附录 B](../../ai-agent-best-practices/chapters/appendix-production-readiness-filled-example.md)的两种情形改写成同分、同申请范围的[练习](../../ai-agent-best-practices/resources/release-review-exercise.md)。把[答案和复审条件](../../ai-agent-best-practices/resources/release-review-answer-key.md)单独存放 | 题面不泄露裁决。作答者能写出两份不同的发布决定、各自的证据与下一步，并判断只修一项是否足够 |
| 3 | 只知道现象，先查哪一张卡？ | 在[技术栈索引](../../tech-cards-handbook/chapters/README.md)前部增加按症状查找的表格。每行链接一张现有首查卡，给一个可观察的复核动作 | 用“切换后显示旧数据”“页面卡顿”“重复请求”走查三条不同路径。覆盖多种技术栈，复用原卡，保持目录计数不变 |

## 取舍

- 采用 [AI Skills for Everyone](../research/016-ai-skills-for-everyone.md) 的样本起步方式。成长书已有两组含返工的演示数据，直接复用并提示先算再核对。
- 结合 [Hugging Face 结课评分](../research/011-hugging-face-agents-course.md) 和 [Hello-Agents 毕业设计](../research/004-hello-agents.md) 的差异，分别考查任务得分、可复现证据与上线判断。原附录保留原始数字及范围。
- 参考 [30 seconds of code 的主题合集](../research/002-30-seconds-of-code.md) 和 [Quick Reference 的速查方式](../research/013-quick-reference.md)，让读者从现象进入同一份正文。本轮不引入搜索服务或额外的发布流程。

## 检查与试读

1. 从首页沿 Markdown 链接走查三项任务，核对文件、锚点、点击次数和表格渲染。用耗时表的两组演示数据复算结果，对照附录 B.4、B.6、B.7 检查改编题与答案。
2. 在仓库根目录运行 `python3 scripts/verify_ai_agent_best_practices.py`、`python3 scripts/verify_tech_cards.py --full-only` 和 `git diff --check`。附件另查相对链接与题面、答案的对应关系。
3. 后续真人试读时，只给任务，不提示书名。记录第一次点击、是否找到材料、能否说出判断依据。路径检查只能证明材料可达，读者是否能独立完成需要另行观察。
