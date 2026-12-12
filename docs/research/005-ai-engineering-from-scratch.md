# 005 · AI Engineering from Scratch

[返回总榜](README.md) · Agent 工程 · **83,067 Stars** · [rohitg00/ai-engineering-from-scratch](https://github.com/rohitg00/ai-engineering-from-scratch)

**总耗时没有变，为什么一次 Agent 调用仍可能发生回归？**

## 纵向分析

1. **起点**　课程覆盖多个 AI 工程方向。选取 Agent Trace Debugger 项目后，读者会拿到离线样本、接口约定和有意让初次测试失败的起始代码。
2. **操作**　按阶段实现轨迹解析、父子关系检查和时间区间计算。对照前后两份轨迹，分清子任务重叠、父任务独占时长和失败调用的消耗。
3. **结果与边界**　本地评分脚本可逐阶段或累计检查，参考实现可以单独运行。项目要求保留 HTML 时间线与 JSON 报告，让人能从汇总结论回查具体调用。

## 横向对照

**与 [AI Agents for Beginners](007-ai-agents-for-beginners.md) 的异同**　微软第 10 课解释应该监控什么。本项目要求读者实现计算逻辑，更容易暴露重复计时或重复统计用量的错误，但要准备 TypeScript 和 Python 环境。

**本仓库**　[第 8 章 Runner 验证脚本](../../scripts/verify_agent_runner_gate.py)直接提取书中的 Python 代码，用本地轨迹检查决策。两者都可脱离真实模型验证，本仓库主要核对放行判断，练习者无需从头实现分析器。

## 建议试验

把一条触发阻断的合成轨迹作为题面，先让读者预测失败用例编号和结论，再与 Runner 结果对照。验收时要求指出导致变化的字段，防止只记住最终状态。

## 一手资料

2026-12-12 查阅，功能依据为该日默认分支的[项目说明](https://github.com/rohitg00/ai-engineering-from-scratch/blob/01eb60d5c8146f802016a4190e9a1952139eb2d8/README.md)和[Agent Trace Debugger](https://github.com/rohitg00/ai-engineering-from-scratch/blob/01eb60d5c8146f802016a4190e9a1952139eb2d8/projects/agent-trace-debugger/README.md)。Stars 取自[同一次 GitHub 查询](README.md#采集与边界)。
