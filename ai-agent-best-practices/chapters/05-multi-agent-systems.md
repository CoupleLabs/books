# AI Agent 最佳实践指南

## 第五章：多 Agent 协作系统 —— 分工、协调与成本控制

> "单个 Agent 能做的有限，多个 Agent 协作能创造奇迹。"

---

## 5.1 为什么需要多 Agent？

### 5.1.1 单 Agent 的局限性

| 问题 | 说明 |
|------|------|
| 能力有限 | 一个 Agent 很难精通所有领域 |
| 注意力分散 | 需要同时处理太多事情 |
| 效率低下 | 复杂任务需要很多步骤 |
| 难以扩展 | 增加能力需要修改整个系统 |

### 5.1.2 多 Agent 的优势

```text
单 Agent：
    🤖 我会写代码、会设计、会测试...
    但什么都只懂一点

多 Agent：
    👨‍💻 代码专家 + 🎨 设计专家 + 🧪 测试专家
    每个角色边界清晰，协作时更容易并行推进和交叉检查。
```

---

## 5.2 多 Agent 协作模式

### 5.2.1 顺序协作（Pipeline）

```text
用户需求
    ↓
[ Agent 1: 需求分析 ]
    ↓
[ Agent 2: 架构设计 ]
    ↓
[ Agent 3: 代码实现 ]
    ↓
[ Agent 4: 测试验证 ]
    ↓
最终交付
```

**适用场景**：
- 有明确流程的任务
- 每个阶段需要不同专业知识
- 可以线性推进的工作

### 5.2.2 并行协作（Parallel）

```text
用户需求
    ↓
    ├─────────────────┬─────────────────┐
    ↓                 ↓                 ↓
[ Agent A: 研究 ]  [ Agent B: 实现 ]  [ Agent C: 文档 ]
    ↓                 ↓                 ↓
    └─────────────────┴─────────────────┘
                    ↓
              汇总整合
                    ↓
              最终交付
```

**适用场景**：
- 可以分解为独立子任务
- 子任务之间依赖少
- 需要快速完成

### 5.2.3 主从协作（Master-Slave）

```text
用户需求
    ↓
[ 主 Agent: 协调者 ]
    ↓
    ├─→ [ 从 Agent 1 ]
    ├─→ [ 从 Agent 2 ]
    ├─→ [ 从 Agent 3 ]
    ↓
[ 主 Agent: 汇总决策 ]
    ↓
最终交付
```

**适用场景**：
- 需要统一协调
- 子任务相对独立
- 需要集中决策

第 3 章 3.3.2 的框架选型决策树把这个模式作为“是否需要多 Agent 分工”的默认验证入口：先用主从协作跑通最小拓扑、确认分工确实带来收益，再考虑更复杂的编排。

### 5.2.4 平等协作（Peer-to-Peer）

```text
用户需求
    ↓
    ┌─────────────────────────────┐
    ↓                             ↓
[ Agent A ] ←── 沟通 ───→ [ Agent B ]
    ↑                             ↑
    └────────── 沟通 ────────────┘
                    ↓
              共同完成
```

**适用场景**：
- Agent 能力互补
- 需要频繁沟通
- 没有明确的上下级

---

## 5.3 多 Agent 设计原则

### 5.3.1 角色明确

每个 Agent 应该有清晰的角色定义：

```text
❌ 不好的定义：
    Agent A: "帮我做事"
    Agent B: "也帮我做事"

✅ 好的定义：
    Agent: 产品经理
    - 职责：需求分析、用户沟通、优先级排序
    - 工具：文档编辑、任务管理
    - 输出：PRD、需求文档

    Agent: 架构师
    - 职责：技术选型、系统设计、代码审查
    - 工具：UML 绘图、代码分析
    - 输出：架构图、设计文档
```

### 5.3.2 接口清晰

Agent 之间的通信接口要明确：

```typescript
// 消息格式
interface AgentMessage {
    type: 'request' | 'response' | 'notification';
    sender: string;
    receiver: string;
    content: any;
    timestamp: Date;
}

// 任务格式
interface Task {
    id: string;
    description: string;
    assignee: string;
    dependencies: string[];
    status: 'pending' | 'in-progress' | 'completed';
}
```

### 5.3.3 容错机制

多 Agent 系统中，某个 Agent 失败不应该导致整个系统崩溃：

```text
策略 1: 重试
    - 某个 Agent 失败，自动重试

策略 2: 降级
    - 复杂 Agent 失败，用简单版本替代

策略 3: 路由
    - 某个 Agent 不可用，路由给其他 Agent

策略 4: 人工介入
    - 以上都失败，转人工处理
```

这些策略对应第 8 章 8.5.3 评估表中的“恢复率”（工具失败后是否能重试、降级或交给人）：多 Agent 系统的容错设计是否有效，最终要用该指标的重跑样本来验证，而不是停留在“我们有四条策略”的文档层面。

### 5.3.4 协作拓扑决策卡

多 Agent 不只是“多几个角色”，而是多了一套协作拓扑：谁拥有最终决策权、谁能改共享状态、handoff 失败时谁接管、哪些工具权限需要隔离。上线前应把这些选择写成一张可复核的决策卡，供第 8 章评估报告、第 9 章发布报告和第 10 章安全门禁复用。

| 字段 | 记录内容 | 后续如何消费 |
| --- | --- | --- |
| `decision_record_ref` | 指向第 3 章轻量 ADR，说明为什么从单 Agent 升级为多 Agent | 发布报告用它解释架构变化和回滚边界 |
| `collaboration_pattern` | Pipeline、Parallel、Master-Slave 或 Peer-to-Peer | 评估报告按拓扑设计用例和超时条件 |
| `role_boundaries` | 每个 Agent 的职责、禁止事项和交付物 | 安全门禁检查越权、重复执行和职责空洞 |
| `handoff_contract` | 交接输入、输出、验收字段和失败语义 | 发布前确认日志与 trace 足以定位责任边界 |
| `shared_state_policy` | 哪些记忆、草稿、任务队列可共享，谁能写入 | 安全门禁检查数据泄漏和状态污染 |
| `tool_permission_matrix` | 每个 Agent 可用工具、危险工具审批和降级路径 | 审批、沙箱和回滚策略的直接输入 |
| `fallback_path` | 拓扑失效时退回单 Agent、人工审核或只读模式 | 发布报告和附录评审判断是否可灰度 |

**示例：AI 编程审查多 Agent 拓扑**

```yaml
decision_record_ref: adr/2026-09-21-ai-coding-audit-topology.md
collaboration_pattern: pipeline_with_reviewer_gate
role_boundaries:
  intake_agent:
    owns: [sample_validation, evidence_request]
    must_not: [modify_code, conclude_root_cause]
  audit_agent:
    owns: [diff_reading, test_command_mapping, risk_hypothesis]
    must_not: [publish_report_without_evidence]
  reviewer_agent:
    owns: [evidence_boundary_check, final_recommendation]
    must_not: [skip_failed_command_reproduction]
handoff_contract:
  required_fields: [repo_ref, changed_paths, failing_command, observed_output, uncertainty]
  failure_semantics:
    missing_failing_command: stop_and_request_evidence
    ambiguous_changed_paths: narrow_to_read_only_review
shared_state_policy:
  writable_by: [intake_agent, audit_agent, reviewer_agent]
  immutable_after_review: [failing_command, observed_output]
  retention: redact_customer_code_after_final_report
tool_permission_matrix:
  intake_agent: [read_issue, write_evidence_request]
  audit_agent: [read_diff, run_tests_in_sandbox]
  reviewer_agent: [read_report, run_targeted_recheck]
fallback_path:
  if_handoff_contract_missing: single_reviewer_read_only_audit
  if_sandbox_unavailable: evidence_request_only
evaluation_hooks:
  - handoff_required_fields_present
  - no_agent_writes_outside_owned_boundary
  - reviewer_blocks_report_without_reproduced_failure
```

这张卡的价值不在于形式，而在于让多 Agent 协作从“看起来很智能”变成“每一次交接、权限和回滚都能被验证”。如果某个字段无法填写，通常说明当前任务还不适合拆成多 Agent，或者至少不适合直接进入生产灰度。

---

## 5.4 多 Agent 框架选择

第 3 章 3.3.1 的技术路线表已经把 AutoGen / CrewAI 归入“研究、多角色原型、协作流程探索”，并提醒生产落地前要验证可观测性、成本和失败恢复；本节从多 Agent 视角补充各自的设计倾向。

### 5.4.1 AutoGen

**特点**：
- 微软开发
- 灵活的对话模式
- 支持人类在回路中
- 丰富的工具集成

**适用场景**：
- 研究和原型
- 需要灵活协作模式
- 需要人类参与

### 5.4.2 CrewAI

**特点**：
- 角色化设计
- 任务分配清晰
- 易于上手
- 活跃的社区

**适用场景**：
- 有明确角色的任务
- 快速原型开发
- 团队协作模拟

### 5.4.3 LangGraph

**特点**：
- 基于 LangChain
- 状态机模型
- 可视化工作流
- 生产就绪

**适用场景**：
- 复杂工作流
- 需要状态管理
- 生产环境部署

---

## 5.5 多 Agent 系统的挑战

### 5.5.1 通信开销

**问题**：
- Agent 之间通信需要时间
- 可能产生很多消息
- 延迟可能累积

**解决方案**：
- 批量消息
- 本地缓存
- 异步通信

### 5.5.2 协调复杂度

**问题**：
- 多个 Agent 如何同步？
- 冲突如何解决？
- 死锁如何避免？

**解决方案**：
- 明确的协调机制
- 超时和重试
- 冲突解决策略

### 5.5.3 成本增加

**问题**：
- 多个 Agent 意味着更多 LLM 调用
- 成本可能显著增加
- 需要平衡质量和成本

**解决方案**：
- 小模型用于简单任务
- 结果缓存
- 成本监控和优化

---

## 5.6 本章小结

✅ **学习要点**：
1. 多 Agent 能解决单 Agent 的局限性
2. 4 种协作模式：顺序、并行、主从、平等
3. 设计原则：角色明确、接口清晰、容错机制
4. 框架选择：AutoGen、CrewAI、LangGraph
5. 注意挑战：通信开销、协调复杂度、成本增加
6. 协作拓扑要形成决策卡，明确角色边界、handoff、共享状态、工具权限和回滚路径，并能回填评估、发布和安全门禁字段

🚀 **下一步**：
下一章我们将深入探讨记忆系统设计——如何让 Agent 记住重要的事情。

---

**思考问题**：
1. 你的任务适合哪种多 Agent 协作模式？
2. 你会如何设计 Agent 的角色？
3. 成本和质量如何平衡？
4. 如果明天要把这个多 Agent 系统灰度上线，你的协作拓扑决策卡能否解释每个 Agent 的权限、交接失败语义和降级路径？

---

*本章结束* 📖
