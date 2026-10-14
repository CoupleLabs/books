# AI Agent 最佳实践指南

## 第四章：单 Agent 架构模式 —— 从 ReAct 到更复杂的设计

> "一个好的架构不是一开始就完美的，而是随着需求演变得越来越好的。"

---

## 4.1 最简单的 Agent：ReAct 模式

### 4.1.1 ReAct 是什么？

ReAct（Reasoning + Acting）是最简单也最经典的 Agent 架构模式。

**核心思想**：
- 思考（Reasoning）→ 行动（Acting）→ 观察（Observing）→ 循环

```text
用户输入
    ↓
[ 思考 ] → 我需要做什么？
    ↓
[ 行动 ] → 调用工具
    ↓
[ 观察 ] → 获取工具结果
    ↓
[ 思考 ] → 根据结果，下一步做什么？
    ↓
(循环直到完成)
    ↓
最终答案
```

### 4.1.2 ReAct 的执行轨迹

早期 ReAct 示例常把 `Thought / Action / Observation` 写进 Prompt 模板。生产系统中更推荐把它改写成可审计的执行摘要轨迹：记录任务、下一步计划、工具调用、工具输入输出、停止条件和最终答复，不记录或展示模型完整内部推理链。

```text
Question: 用户输入的问题
Step Summary: 当前已确认的信息和本步目标
Plan: 当前准备执行的下一步摘要
Action: 要调用的工具名
Action Input: 工具参数
Observation: 工具返回结果
Stop Check: 是否已经满足停止条件；若未满足，下一步需要补什么证据
Final Answer: 给用户的简洁答案和必要依据
```

如果团队仍沿用 `Thought` 字段，建议把它限定为“对外可复核的步骤摘要”，并在日志 schema 中改名为 `step_summary` 或 `decision_summary`。这样既保留 ReAct 的可调试性，又避免把内部推理链误当成产品日志、审计记录或用户界面输出。

设计 ReAct 循环时，要明确三类边界：

1. **停止条件**：模型给出最终答案、达到最大步数、超过预算或需要用户确认。
2. **可见性**：用户看到答案和必要依据；开发者通过 trace 查看步骤和工具调用。
3. **安全性**：高风险工具调用必须经过权限检查，必要时暂停等待人工确认。

### 4.1.3 ReAct 的优缺点

| 优点 | 缺点 |
|------|------|
| ✅ 简单易懂 | ❌ 可能陷入循环 |
| ✅ 易于实现 | ❌ 没有长期记忆 |
| ✅ 可解释性强 | ❌ 复杂任务可能需要很多步 |
| ✅ 适合大多数场景 | ❌ 没有反思和调整能力 |

---

## 4.2 ReAct 的改进：添加反思

### 4.2.1 ReAct + Reflection 模式

在 ReAct 的基础上，添加一个反思步骤：

```text
用户输入
    ↓
[ 思考 ] → 我需要做什么？
    ↓
[ 行动 ] → 调用工具
    ↓
[ 观察 ] → 获取工具结果
    ↓
[ 反思 ] → 这个结果好吗？需要调整吗？
    ↓
[ 思考 ] → 根据反思，下一步做什么？
    ↓
(循环直到完成)
```

### 4.2.2 反思的 Prompt 示例

反思步骤的输出也应该是可复核的执行摘要，而不是完整内部推理链。它要服务于下一步行动选择、错误定位和审计，而不是把模型所有中间想法写进日志。

```text
Reflection Summary:
1. actual_result: 刚才的工具结果或行动结果是什么？
2. expectation_match: 是否符合预期？如果不符合，偏差是什么？
3. failure_signal: 是否出现错误、缺失信息、权限边界或安全风险？
4. adjustment: 下一步只调整哪一个变量、参数或工具？
5. stop_check: 是否已经满足停止条件，可以给出最终答复？

基于以上摘要，输出 next_action 或 final_answer；不要记录完整内部推理链。
```

反思 Prompt 的关键不是“让模型想更多”，而是把观察结果压缩成下一步可执行的决策摘要。这样可以避免循环中不断积累不可审计的长篇推理，同时保留排查失败所需的 `actual_result`、`failure_signal` 和 `adjustment`。

---

## 4.3 更复杂的架构：Plan-and-Execute

### 4.3.1 什么是 Plan-and-Execute？

将任务分为两个阶段：

```text
用户输入
    ↓
[ 规划阶段 ] → 制定详细的执行计划
    ↓
[ 执行阶段 ] → 一步步执行计划
    ↓
    ↓ (如果需要，重新规划)
    ↓
最终答案
```

### 4.3.2 规划阶段的 Prompt

```text
你是一个规划专家。给定一个任务，请制定一个详细的执行计划。

任务：{task}

请按以下格式输出计划：
1. 第一步：...
2. 第二步：...
3. 第三步：...
...

每个步骤应该具体、可执行。
```

### 4.3.3 Plan-and-Execute 的优缺点

| 优点 | 缺点 |
|------|------|
| ✅ 更适合复杂任务 | ❌ 规划可能不准确 |
| ✅ 更好的可预测性 | ❌ 需要更多调用 |
| ✅ 可以中途调整计划 | ❌ 实现更复杂 |

---

## 4.4 记忆增强的 Agent

### 4.4.1 记忆的分层设计

```text
┌─────────────────────────────────────┐
│   瞬时记忆 (Sensory Memory)         │
│   - 当前用户输入                    │
│   - 工具的原始输出                  │
│   - 上一个思考步骤                  │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   短期记忆 (Short-term Memory)      │
│   - 当前会话的对话历史              │
│   - 当前任务的中间结果              │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│   长期记忆 (Long-term Memory)       │
│   - 用户偏好                        │
│   - 历史经验                        │
│   - 知识库                          │
└─────────────────────────────────────┘
```

### 4.4.2 记忆检索策略

不是所有记忆都有用！好的检索策略：

1. **相似度检索**：向量相似度
2. **时间衰减**：近期的记忆更重要
3. **重要性权重**：用户标记的优先
4. **上下文相关性**：与当前任务相关的

这张分层图和检索清单是第 6 章的预览：6.2 逐层展开每种记忆的用途与容量，6.4 说明为什么不仅仅是相似度搜索，并把相似度、重要性和时间衰减合成一个加权评分公式，6.5 讲记忆的更新、遗忘与保留策略（本章小结提到的"保留策略"就在那里展开）。

---

## 4.5 完整的单 Agent 架构参考

### 4.5.1 架构图

```text
┌─────────────────────────────────────────────────────────┐
│                   用户接口层                          │
│  (Web / Slack / Discord / API)                      │
└────────────────────┬────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────┐
│              编排层 (Orchestrator)                  │
│  - 任务解析                                       │
│  - 流程控制                                       │
│  - 错误恢复                                       │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼────────┐ ┌─▼───────────┐
│   推理层     │ │  记忆层   │ │  工具层      │
│  - LLM      │ │ - 向量存储 │ │ - Search    │
│  - 规划     │ │ - 图数据库 │ │ - Browser   │
│  - 反思     │ │ - 缓存     │ │ - Calculator │
└──────────────┘ └───────────┘ └─────────────┘
```

记忆层的存储选型（向量 / 图 / 传统数据库）在第 6 章 6.3 展开；工具层不只是工具清单，第 7 章会把它升级为带类型划分、接口设计和安全元数据的完整设计（7.2-7.4）。

### 4.5.2 单 Agent 架构决策卡

第 3 章已经要求关键模型、框架和基础设施留下轻量 ADR。进入单 Agent 架构设计时，还需要把“为什么采用 ReAct、Reflection、Plan-and-Execute 或记忆增强”写成一张架构决策卡，避免团队只画架构图，却没有说明它如何被评估、发布和安全门禁复用。

| 字段 | 写什么 | 后续如何复用 |
|------|--------|--------------|
| `decision_record_ref` | 对应第 3 章 ADR，例如 `adr/2026-08-20-support-agent-architecture.md` | 回填第 8 章评估报告和第 9 章发布报告的 `decision_record_refs` |
| `task_boundary` | 这个单 Agent 负责的任务、输入、输出和不做什么 | 作为测试集、验收样例和用户说明的范围边界 |
| `loop_pattern` | 采用 ReAct、ReAct + Reflection、Plan-and-Execute 或混合模式 | 决定 trace 中必须出现哪些步骤摘要和停止条件 |
| `tool_gateway` | 工具调用入口、权限分级、人工确认点和禁用范围 | 进入第 10 章安全门禁的工具风险检查 |
| `memory_policy` | 哪些信息只留在瞬时记忆，哪些可以进入长期记忆，保留多久 | 进入隐私、数据驻留和遗忘请求检查 |
| `fallback_path` | 达到最大步数、证据不足、工具失败或权限不足时如何降级 | 进入发布回滚、客服兜底和人工接管流程 |
| `evaluation_hooks` | 需要采集的成功率、平均步骤数、工具错误率、人工接管率 | 进入第 8 章的评估指标和第 9 章的上线观测 |

一个轻量示例：

```yaml
decision_record_ref: adr/2026-08-20-support-agent-architecture.md
task_boundary:
  owns:
    - classify_support_ticket
    - draft_refund_reply
    - request_human_approval_for_high_value_refund
  does_not_own:
    - directly_issue_refund_without_approval
    - change_billing_policy
loop_pattern: react_with_reflection_every_tool_failure
tool_gateway:
  allowed_tools:
    - ticket_search: read_only
    - refund_policy_lookup: read_only
    - draft_reply: write_draft_only
  requires_human_approval:
    - refund_amount_gt_100_usd
memory_policy:
  working_memory: current_ticket_summary_only
  long_term_memory: anonymized_resolution_pattern_after_review
fallback_path:
  max_steps: handoff_to_support_queue
  missing_evidence: ask_for_order_id_or_payment_receipt
  policy_conflict: escalate_to_human_reviewer
evaluation_hooks:
  - ticket_resolution_success_rate
  - tool_error_rate
  - high_value_refund_handoff_rate
  - average_steps_before_final_answer
```

这张卡不需要替代完整设计文档。它的作用是把单 Agent 架构选择压缩成后续可验证的字段：第 8 章可以按 `evaluation_hooks` 做离线评估，第 9 章可以按 `fallback_path` 和观测指标做灰度，第 10 章可以按 `tool_gateway` 与 `memory_policy` 做安全门禁。

---

## 4.6 本章小结

✅ **学习要点**：
1. ReAct 是最简单也最经典的模式（思考 → 行动 → 观察 → 循环）
2. 添加反思可以改进 ReAct，但反思输出应是可复核摘要，而不是完整内部推理链
3. Plan-and-Execute 适合复杂任务（先规划，再执行）
4. 记忆系统要分层设计，检索策略和保留策略都要明确
5. 完整架构：接口层 + 编排层 + 推理层 + 记忆层 + 工具层
6. 单 Agent 架构选择要留下架构决策卡，能回填评估、发布和安全门禁字段

🚀 **下一步**：
下一章我们将深入多 Agent 系统——多个 Agent 如何协作完成任务。

---

**思考问题**：
1. 你的任务更适合 ReAct 还是 Plan-and-Execute？判断依据是任务边界、工具风险还是评估成本？
2. 记忆系统中，哪些内容应该长期保存？哪些内容必须只留在本轮短期记忆中？
3. 你需要 Agent 具备反思能力吗？反思结果会进入哪一种可审计摘要，而不是完整内部推理链？
4. 你的单 Agent 架构是否已有 `decision_record_ref`、`tool_gateway`、`memory_policy` 和 `fallback_path`，能回填第 8-10 章的评估、发布和安全门禁？

---

*本章结束* 📖
