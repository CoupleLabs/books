# 011 · Hugging Face Agents Course

[返回总榜](README.md) · Agent 工程 · **36,292 Stars** · [huggingface/agents-course](https://github.com/huggingface/agents-course)

**当两个 Agent 使用不同框架时，怎样把它们放到相同问题上比较？**

## 纵向分析

1. **起点**　具备 Python 和大模型基础的学习者先读 Agent 入门，再看 smolagents、LlamaIndex、LangGraph 的实现方式，随后进入 Agentic RAG 应用。
2. **操作**　结课单元提供起始模板，按课程说明从 GAIA 验证集的一级问题中筛出 20 题。学生可以修改实现，读取题目和附件后提交答案。
3. **结果与边界**　课程按答案精确匹配计分并更新排行榜。格式差异可能影响分数，这组题的结果也无法单独说明工具调用权限、审计和回滚是否完备。

## 横向对照

**与 [Hello-Agents](004-hello-agents.md) 的异同**　两者都要求交出 Agent。统一题集易于做版本对照，Hello-Agents 自选毕业设计能更充分呈现工程组织与复现说明。

**本仓库**　[本地 Runner 测试](../../scripts/verify_agent_runner_gate.py)核对决策与失败用例编号，[附录 B](../../ai-agent-best-practices/chapters/appendix-production-readiness-filled-example.md)解释覆盖缺口如何改变上线范围。两套评估可以并列使用。

## 建议试验

为同一组工单给出“答对题数”和“阻断用例”两列。安排一个答案正确但审批未通过的案例，验收时要求读者保留得分，同时明确停止相应操作。这样可直观看出单项高分的边界。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/huggingface/agents-course/blob/cab39fb8dc2e9ea60fa356040c7e8f6e5bbd196a/README.md)和[第 4 单元评分流程](https://github.com/huggingface/agents-course/blob/cab39fb8dc2e9ea60fa356040c7e8f6e5bbd196a/units/en/unit4/hands-on.mdx)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
