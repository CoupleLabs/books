# 第七章：工具集成架构 —— 让 Agent 安全地连接外部系统

> "没有工具的 Agent 就像没有手的人——想法很多，但什么都做不了。"

---

## 7.1 工具的重要性

### 7.1.1 LLM 的局限性

| 局限性 | 说明 |
|--------|------|
| 知识截止 | 训练数据有截止日期 |
| 实时信息 | 不知道当前发生的事 |
| 计算能力 | 数学计算可能出错 |
| 外部交互 | 无法直接操作外部系统 |
| 长期记忆 | 上下文窗口有限 |

### 7.1.2 工具让 Agent 变得强大

```text
没有工具：
用户: 今天天气怎么样？
Agent: 抱歉，我无法访问实时数据...

有了工具：
用户: 今天天气怎么样？
Agent: [调用天气工具]
       → 获取天气数据
       → 分析结果
       → "今天晴天，温度 25°C"
```

---

## 7.2 工具的类型

### 7.2.1 信息获取类

| 工具 | 用途 | 示例 |
|------|------|------|
| 搜索 | 获取实时信息 | Google Search, Tavily |
| 浏览 | 访问网页 | Playwright, Puppeteer |
| 数据库 | 查询数据 | SQL, NoSQL |
| API | 调用服务 | REST, GraphQL |

### 7.2.2 计算处理类

| 工具 | 用途 | 示例 |
|------|------|------|
| 计算器 | 数学计算 | Python REPL |
| 代码执行 | 运行代码 | Jupyter, CodeRunner |
| 数据处理 | 转换数据 | Pandas, NumPy |

### 7.2.3 文件操作类

| 工具 | 用途 | 示例 |
|------|------|------|
| 读文件 | 读取内容 | FileReader |
| 写文件 | 保存内容 | FileWriter |
| 目录操作 | 管理文件 | FileSystem |

### 7.2.4 通信交互类

| 工具 | 用途 | 示例 |
|------|------|------|
| 邮件 | 发送邮件 | SMTP, Gmail API |
| 消息 | 发送通知 | Slack, Discord, Telegram |
| 会议 | 日程管理 | Google Calendar |

---

## 7.3 工具定义的最佳实践

### 7.3.1 好的工具描述

```text
❌ 不好的描述：
"搜索工具"

✅ 好的描述：
"搜索工具 - 当你需要回答关于 2023 年之后的时事问题、
查询最新的产品价格、或获取你不知道的事实信息时使用。
输入应该是具体的搜索关键词，不要是完整的问题。"
```

### 7.3.2 工具接口设计

```python
from typing import Any, Dict
from dataclasses import dataclass

@dataclass
class ToolResult:
    success: bool
    output: str
    error: str = None
    metadata: Dict[str, Any] = None

class BaseTool:
    name: str
    description: str
    
    def run(self, input: str) -> ToolResult:
        raise NotImplementedError
    
    def validate_input(self, input: str) -> bool:
        """验证输入是否有效"""
        return True
    
    def format_output(self, result: Any) -> str:
        """格式化输出"""
        return str(result)
```

---

## 7.4 工具执行的安全考虑

### 7.4.1 安全沙箱

模型生成的代码与网页中的代码都应视为不可信输入。下面只展示需要避免的调用方式，不要执行不可信代码：

```python
# 反例：代码继承当前 Python 进程的权限。
def run_code(code: str):
    exec(code)
```

本节没有提供沙箱实现。给函数起名 `run_code_safe`、过滤导入语句或换成子进程，都不足以证明代码已被隔离。7.4.5 的工具网关附件也只校验固定工具调用，不执行任意代码，不能承担沙箱职责。

需要开放代码执行时，先接入明确支持不可信代码隔离的执行后端，再以该后端的实际配置完成以下验收。不要直接在开发机或持有生产凭据的应用进程中试跑隔离探针。

| 控制点 | 可复核的验收动作 |
|---|---|
| 身份与凭据 | 检查执行身份、环境变量和挂载配置；只放入虚构标记值，确认执行环境读不到宿主测试凭据与工作目录外的标记文件 |
| 文件系统 | 检查只读镜像与可写临时目录配置；用专用测试文件验证越界读写被拒绝，并确认任务结束后临时数据被清理 |
| 网络 | 默认关闭出口；用受控测试端点核验禁止访问的目标无法连接，确需联网时单独验证白名单 |
| 资源与终止 | 在测试环境设置较小的时长、内存、进程数和输出上限；分别触发限制，确认任务及其子进程被终止，输出被截断且失败原因可见 |
| 后端不可用 | 停用测试后端后发起执行请求，确认返回明确失败，不回退到宿主 `exec` 或无隔离的本地执行 |

探针应使用测试数据，保留后端版本、配置和实际拒绝结果。只看到“执行成功”不能证明隔离有效，单项拒绝也不能证明整个后端安全；未完成验收时，保持任意代码执行工具关闭，优先提供范围明确的固定工具。本节给出接入与验收要求，没有在本书中验证某个隔离后端。

### 7.4.2 权限最小化原则

```text
工具权限设计：
- 只读 vs 读写：优先只读
- 临时 vs 持久：优先临时
- 受限 vs 完全：优先受限
- 人工确认 vs 自动执行：按风险分级处理，而不是一刀切的布尔开关——
  可逆写操作轻量确认，高影响与不可逆操作强审批
  （L0-L4 分级与默认策略见第 10 章 10.2.1，审批分层见 10.5）
```

### 7.4.3 为发布门禁预留工具安全元数据

第 10 章会把工具风险分级、工具网关中的权限策略、脱敏执行 trace（safe_trace，见第 10 章 10.4）、审计日志和发布安全门禁串成闭环。为了让后续测试和部署真正能拦住风险，第 7 章在定义工具时就要把安全元数据写清楚，而不是等上线前再补文档。

建议每个工具至少声明：

| 字段 | 作用 | 示例 |
|------|------|------|
| `risk_level` | 决定是否需要审批、灰度和安全回归 | `L0`（只读低风险）、`L3`（高影响写操作）、`L4`（不可逆/高危），L0-L4 完整分级与默认策略见第 10 章 10.2.1 |
| `required_permission` | 交给工具网关中的权限策略做确定性鉴权 | `crm:write`、`billing:refund` |
| `data_classes` | 判断参数和返回值是否需要脱敏 | `public`、`internal`、`personal`、`high_sensitive` |
| `side_effect` | 决定是否允许自动重试、重放和回滚 | `none`、`reversible_write`、`irreversible_write` |
| `audit_fields` | 指定执行 trace 中必须保留、必须脱敏和必须哈希的字段 | `tenant_id`、`args_hash`、`approval_id` |
| `rollback_strategy` | 供第 9 章发布回滚和第 10 章事故熔断 runbook 使用 | `disable_tool`、`readonly_fallback`、`manual_compensation` |

```yaml
name: refund_payment
description: "为已确认订单发起退款请求"
risk_level: L4        # 不可逆/高危，L0-L4 分级定义见第 10 章 10.2.1
required_permission: billing:refund
data_classes: [personal, payment]
side_effect: irreversible_write
audit_fields:
  keep: [tenant_id, order_id, approval_id, idempotency_key]
  hash: [payment_account]
  redact: [card_number, user_email]
rollback_strategy: manual_compensation
requires_approval: true
```

这些字段不是给模型“看起来更谨慎”的提示词，而是给运行时、测试集和发布流水线使用的硬约束：第 8 章可以据此生成安全回归集，第 9 章可以在灰度和回滚时关闭高风险工具，第 10 章可以把失败样本接入发布门禁与事故熔断 runbook。

如果团队已经准备进入上线评审，可以直接把本节表格复制到[附录 A：生产就绪检查清单](appendix-production-readiness-checklist.md)的“工具与权限”部分：每个高风险工具至少要能回答 owner、默认策略、审批要求、审计字段和回滚方式。填不出这些字段时，不要在第 9 章的发布报告里写“已评估风险”，而应先把该工具排除出本次 allowlist，或在[附录 B：填写样例](appendix-production-readiness-filled-example.md)中按 `block` 反例处理。

### 7.4.4 工具网关决策卡

工具安全元数据回答“单个工具有什么风险”，工具网关决策卡回答“运行时如何强制执行这些风险约束”。它应该和第 3 章 ADR、第 6 章记忆治理决策卡一起进入 `decision_record_refs`，并能回填第 8 章评估报告、第 9 章发布报告、第 10 章安全门禁和附录评审材料。

| 字段 | 填写内容 | 回填到哪里 |
|---|---|---|
| `decision_record_ref` | 对应工具网关 ADR，例如 `adr/2026-08-22-tool-gateway.md` | 第 8-10 章的 `decision_record_refs` |
| `tool_allowlist` | 本次灰度允许调用的工具、默认禁止的工具和环境差异 | 第 9 章发布报告的灰度范围与回滚策略 |
| `permission_policy` | 权限来源、租户 / 角色 / 任务边界、是否允许模型自行提权 | 第 10 章工具网关与人工审批检查 |
| `approval_gate` | 哪些 `risk_level`、`side_effect` 或金额阈值必须人工确认 | 附录 A/B/C 的会前材料和最终结论 |
| `idempotency_policy` | 幂等键生成、重试窗口、重复调用检测和冲突处理 | 第 8 章工具回放测试和第 9 章失败恢复 |
| `audit_and_redaction` | trace 中保留、哈希、脱敏字段，以及与记忆写入的隔离规则 | 第 8 章安全回归集与 `safe_trace_links` |
| `kill_switch` | 如何按工具、租户、风险等级或环境快速停用 | 第 9 章回滚计划和第 10 章事故熔断 runbook |

示例：客服工单 Agent 的退款工具网关。

```yaml
tool_gateway_decision_card:
  decision_record_ref: adr/2026-08-22-support-tool-gateway.md
  tool_allowlist:
    canary:
      - search_kb_article
      - draft_support_reply
      - refund_payment
    blocked_until_review:
      - update_billing_plan
      - delete_customer_account
  permission_policy:
    source: server_side_policy_engine
    boundaries:
      - tenant_id_must_match_session
      - role_must_include_support_refund_reviewer
      - model_cannot_request_new_permission
  approval_gate:
    requires_human_approval_when:
      - risk_level >= L3
      - side_effect != none
      - refund_amount_cny > 200
    approval_record: audit.support_refund_approval_id
  idempotency_policy:
    key_fields: [tenant_id, order_id, refund_amount_cny, approval_id]
    retry_window_minutes: 30
    duplicate_action: return_previous_result
  audit_and_redaction:
    keep: [tenant_id, tool_name, risk_level, approval_id, args_hash]
    hash: [order_id, payment_account]
    redact: [user_email, card_number, raw_message]
    memory_write_allowed: false
  kill_switch:
    feature_flag: support_agent.tools.refund_payment
    disable_scope: [tool, tenant, environment]
    fallback: readonly_refund_status_lookup
```

评审这张卡时重点看四个问题：第一，工具 allowlist 是否比 Agent 能看到的工具集合更窄；第二，模型是否永远不能绕过服务端权限策略；第三，写操作是否具备幂等、审批和审计证据；第四，kill switch 是否能在不重新部署模型提示词的情况下生效。答不出其中任一项时，高风险工具不应进入本次灰度 allowlist。

---

### 7.4.5 最小工具网关：拒绝发生在工具执行前

元数据需要由执行入口落实。下面用“创建退款草稿”演示最小边界；草稿仅追加到进程内列表，不会退款或写文件。附件只依赖 Python 3.10 及以上版本的标准库。从 `books/` 仓库根目录运行：

```bash
python3 ai-agent-best-practices/resources/tool_gateway_demo.py
```

完整代码见[工具网关附件](../resources/tool_gateway_demo.py)。调用入口按顺序检查工具名白名单、服务端权限、参数字段及取值，全部通过后才分发到工具：

```python
context = RequestContext(frozenset({"refund:draft"}))
gateway = Gateway()
draft_id = gateway.call(
    context,
    "draft_refund",
    {"order_id": "demo-order", "amount_cents": 500},
)
```

这段调用需使用附件中定义的 `RequestContext` 与 `Gateway`。`context` 代表服务端从可信身份构造的权限，不能从模型生成的参数直接读取；附件直接构造它以便对照，并未实现身份认证。即使模型在参数中添加 `permissions`，也不能获得权限；已授权请求添加未声明字段同样被拒绝。金额使用整数分，并显式拒绝布尔值，因为 Python 的 `bool` 是 `int` 的子类。

| 对照 | 附件验证的行为 |
|---|---|
| 未知工具、无权限、伪造权限参数 | 抛出 `PermissionError`，已有草稿保持不变 |
| 非对象参数、缺字段、多字段、空订单号 | 抛出 `ValueError`，已有草稿保持不变 |
| 布尔金额、小数金额、零金额、超限金额 | 抛出 `ValueError`，已有草稿保持不变 |
| 合法金额及上下界 1 / 10000 分 | 实际进入工具，最终列表包含三份草稿 |

附件先成功创建一份草稿，再运行 11 组拒绝对照，逐组检查草稿列表内容保持不变，最后验证两个合法边界。它验证的是这一个入口对模拟工具的分发控制，不证明生产系统没有其他调用入口。实际退款还需订单归属、币种、剩余可退金额、审批绑定、幂等与审计等约束；本例未实现这些能力，也未验证并发、持久化或真实模型能否正确选择工具。下一步应按 7.4.4 的决策卡选择所需约束并验证，不能将这个本地演示直接当作支付工具网关。

---

## 7.5 工具选择与路由

### 7.5.1 智能工具选择

**问题**：工具太多，Agent 不知道选哪个

**解决方案**：

1. **动态工具过滤**：
   - 根据任务类型过滤工具
   - 根据上下文过滤工具

2. **工具描述优化**：
   - 清晰说明何时使用
   - 说明输入输出格式
   - 写法按本章 7.3.1 的标准自查：说清"什么时候用"和"输入是什么格式"，不要只写工具名

3. **使用历史**：
   - 记录工具使用频率
   - 优先推荐常用工具

工具选择解决"给模型看哪个子集"；当任务需要在不同能力档位的模型之间分配执行（如高风险决策路由到前沿模型、低风险批量任务路由到小模型），则要回到第 3 章 3.2.3 的多模型路由，两者不要混为一谈。

---

## 7.6 本章小结

✅ **学习要点**：
1. 工具让 Agent 突破 LLM 的局限性
2. 4 类工具：信息获取、计算处理、文件操作、通信交互
3. 工具描述要清晰、具体
4. 安全第一：沙箱、权限最小化、人工确认
5. 工具安全元数据要提前声明，方便安全回归集、发布门禁和事故熔断 runbook 使用
6. 工具网关决策卡要说明 allowlist、权限策略、审批、幂等、审计脱敏和 kill switch，并能回填第 8-10 章的门禁字段
7. 智能工具选择：过滤、优化、历史记录

进入生产前，建议把 7.4.3 的工具安全元数据和 7.4.4 的工具网关决策卡回填到附录 A，再交给第 8 章生成安全回归样本、第 9 章生成发布报告、第 10 章生成安全门禁结论；不要等上线会才临时追问“这个工具谁负责、出事怎么关、怎么关才不会误伤”。

🚀 **下一步**：
下一章我们将探讨 Agent 的测试与调试——如何确保 Agent 可靠地工作。

---

**思考问题**：
1. 你的 Agent 需要哪些工具？
2. 如何确保工具的安全性？
3. 工具太多时，如何帮助 Agent 选择？
4. 如果某个写操作工具进入灰度，你的工具网关决策卡能否说明 allowlist、服务端权限策略、审批记录、幂等键、审计脱敏和 kill switch？

---

*本章结束* 📖
