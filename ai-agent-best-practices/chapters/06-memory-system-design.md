# 第六章：记忆系统设计 —— 让 Agent 记住重要的事

> "没有记忆的 Agent 就像金鱼，每次对话都是新的开始。"

---

## 6.1 记忆系统的重要性

### 6.1.1 为什么需要记忆？

```text
没有记忆的对话：
用户: 我叫小明
Agent: 你好小明！
用户: 我今天生日
Agent: 生日快乐！
用户: 我叫什么？
Agent: 我不知道... 😅

有记忆的对话：
用户: 我叫小明
Agent: [记住了: 名字=小明]
用户: 我今天生日
Agent: [记住了: 生日=今天]
用户: 我叫什么？
Agent: 你叫小明，而且今天是你生日！🎂
```

### 6.1.2 好的记忆系统的特征

| 特征 | 说明 |
|------|------|
| 持久性 | 记忆不会轻易丢失 |
| 可检索 | 需要时能快速找到 |
| 相关性 | 只检索相关的记忆 |
| 可更新 | 能添加、修改、删除记忆 |
| 可遗忘 | 不重要的记忆能被移除 |

---

## 6.2 记忆的分层架构

### 6.2.1 经典分层模型

```text
┌─────────────────────────────────────────────────┐
│  瞬时记忆 (Sensory Memory)                    │
│  - 持续时间：几秒                              │
│  - 容量：非常有限                              │
│  - 用途：当前输入的原始感知                    │
└───────────────┬─────────────────────────────┘
                │
┌───────────────▼─────────────────────────────┐
│  短期记忆 (Short-term Memory)               │
│  - 持续时间：几分钟到几小时                  │
│  - 容量：有限（约 4-7 个项目）               │
│  - 用途：当前任务的上下文                    │
└───────────────┬─────────────────────────────┘
                │
┌───────────────▼─────────────────────────────┐
│  长期记忆 (Long-term Memory)                │
│  - 持续时间：永久                            │
│  - 容量：几乎无限                            │
│  - 用途：用户偏好、历史经验、知识库          │
└─────────────────────────────────────────────────┘
```

### 6.2.2 每种记忆的用途

**瞬时记忆**：
- 当前用户输入
- 工具的原始输出
- 上一个思考步骤

**短期记忆**：
- 当前会话的对话历史
- 当前任务的中间结果
- 正在处理的文档内容

**长期记忆**：
- 用户的个人偏好
- 历史对话总结
- 领域知识库
- 成功/失败的经验
- 关键事件的详细记录（情景记忆，Episodic Memory；第 1、2 章提到的"情景记忆"就是这里的长期记忆子类，不是独立的第四层）

---

## 6.3 记忆的存储方式

### 6.3.1 向量数据库（Vector Database）

**原理**：
- 将文本转换为向量（Embeddings）
- 相似度搜索找到相关记忆
- 支持语义检索

**适用场景**：
- 大量文本记忆
- 语义相似度检索
- 模糊匹配

**常用数据库**：
- Pinecone（托管）
- Weaviate（自托管/托管）
- Milvus（自托管/托管）
- Chroma（本地/自托管）

**示例代码**：

运行前先安装依赖并配置 OpenAI 凭证（embedding 调用是付费接口，构造 `OpenAIEmbeddings` 时就需要 `OPENAI_API_KEY`）：

```bash
pip install chromadb langchain-chroma langchain-openai
```

```python
from uuid import uuid4

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings

# 创建向量存储
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
client = chromadb.PersistentClient(path="./agent_memory_db")
vectorstore = Chroma(
    client=client,
    collection_name="user_memory",
    embedding_function=embeddings,
)

# 添加记忆
documents = [
    Document(
        page_content="用户喜欢深色模式",
        metadata={"type": "preference", "importance": 0.7},
    ),
    Document(
        page_content="用户的生日是 3 月 15 日",
        metadata={"type": "profile", "importance": 0.9},
    ),
    Document(
        page_content="用户喜欢简洁的设计",
        metadata={"type": "preference", "importance": 0.6},
    ),
]
vectorstore.add_documents(documents, ids=[str(uuid4()) for _ in documents])

# 检索相关记忆
results = vectorstore.similarity_search(
    "用户的偏好是什么？",
    k=2
)
```

上面的示例是语义记忆。会话级短期记忆更适合用 LangGraph checkpointer 或应用自己的会话表保存，因为它需要支持暂停、恢复、重放和人类审批；第 3 章 3.4.1 的技术选型表把“会话状态”一行正是落在 LangGraph checkpointer、Redis 与数据库上，选型顺序见那一章。

### 6.3.2 图数据库（Graph Database）

**原理**：
- 用节点和边存储知识
- 适合存储关系和结构
- 支持复杂查询

**适用场景**：
- 知识图谱
- 实体关系
- 复杂推理

**常用数据库**：
- Neo4j
- ArangoDB
- NebulaGraph

### 6.3.3 传统数据库

**原理**：
- 结构化存储
- SQL 查询
- 事务支持

**适用场景**：
- 用户配置
- 对话日志
- 结构化数据

**常用数据库**：
- PostgreSQL
- SQLite
- MySQL

### 6.3.4 对照实验：进程退出后恢复线程状态

第一章的 `InMemorySaver` 实验只保留进程内的状态。要验证磁盘持久化，需要让写入进程实际退出，再由独立进程读取同一数据库和线程。附件 [sqlite_thread_memory_demo.py](../resources/sqlite_thread_memory_demo.py) 使用同步 `SqliteSaver`，复用第一章附件中的确定性 `HistoryProbe`，无需模型密钥。

在第一章的虚拟环境中安装 SQLite 检查点包，然后从仓库 `books/` 根目录运行；下载附件时须同时保留同目录下的 `thread_memory_demo.py`：

```bash
python -m pip install "langgraph==1.2.17" "langgraph-checkpoint==4.3.0" "langgraph-checkpoint-sqlite==3.1.2"
python ai-agent-best-practices/resources/sqlite_thread_memory_demo.py
```

核心接入方式如下，数据库连接的生命周期必须覆盖 Agent 的调用：

```python
from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver
from thread_memory_demo import HistoryProbe

with SqliteSaver.from_conn_string("checkpoints.sqlite") as saver:
    agent = create_agent(model=HistoryProbe(), tools=[], checkpointer=saver)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "我的项目叫纸舟。"}]},
        config={"configurable": {"thread_id": "reader-a"}},
    )
```

2026-10-26 在 Python 3.11、LangChain 1.4.7 和上述固定版本下，附件实际运行的五组断言均通过：

| 独立进程中的操作 | 验证结果 |
|---|---|
| 写入第一条消息后关闭连接并退出 | SQLite 文件存在且非空 |
| 新进程以只读连接加载同一数据库，再尝试提交第二条消息 | 可读取第一轮状态；写入抛出 `SQLITE_READONLY`，原历史不变 |
| 新进程连接同一数据库、同一线程，只提交第二条消息 | 调用前可加载第一轮状态，调用时模型收到两条用户消息 |
| 新进程连接同一数据库，改用另一线程 | 加载状态为空，模型只收到第二条消息 |
| 新进程连接全新数据库，沿用原线程名 | 加载状态为空，模型只收到第二条消息 |

附件由父进程依次启动并等待各子进程退出，每个子进程都新建 saver 和 Agent；数据库放在临时目录，结束后自动删除。断言检查恢复前状态、完整消息角色顺序和本地模型实际收到的历史，避免把“回答里碰巧出现项目名”当作恢复证据。

只读失败通过 `sqlite3.connect(..., uri=True)` 配合文件 URI 的 `mode=ro` 注入，再把连接传给 `SqliteSaver`；这不依赖操作系统用户是否能绕过文件权限。附件先断言历史可读，再要求调用抛出 `sqlite3.OperationalError` 且错误码为 `SQLITE_READONLY`，捕获后再次读取，确认第一轮历史未变；随后的可写新进程继续完成正常恢复。只捕获预期错误，其他异常仍使实验失败。应用处理此类错误时，应把本次调用标记为失败并检查连接模式与存储权限；不能因为历史可读就宣称新消息已保存，也不应静默切换到内存后端。此结果不证明所有持久化失败都会回滚，也不保证失败前未执行工具副作用。

这验证的是正常关闭后在新进程恢复线程状态，以及只读连接下的明确写入失败，不涵盖强制终止、断电、并发写入、备份恢复或跨版本迁移。检查点保存的是会话状态，不自动提供跨线程用户偏好、语义检索、鉴权或模型训练。SQLite 在这里用于本地单机实验；生产后端仍需结合并发、部署方式和运维要求选择，不能仅凭本实验认定已满足生产持久化要求。

---

## 6.4 记忆检索策略

### 6.4.1 不仅仅是相似度搜索

**问题**：
- 最近的记忆不一定最相关
- 重要的记忆可能被淹没
- 时间久了会遗忘重要的事

**更好的策略**：

```python
def retrieve_memories(query, k=5):
    docs_with_scores = vectorstore.similarity_search_with_score(query, k=k * 3)

    ranked = []
    for doc, distance in docs_with_scores:
        similarity_score = 1 / (1 + distance)
        importance_score = doc.metadata.get("importance", 0.5)
        recency_score = calculate_recency_score(doc.metadata.get("updated_at"))

        total_score = (
            similarity_score * 0.55
            + importance_score * 0.30
            + recency_score * 0.15
        )

        ranked.append((doc, total_score))

    ranked.sort(key=lambda item: item[1], reverse=True)
    return [doc for doc, _score in ranked[:k]]
```

### 6.4.2 记忆的重要性评分

**如何判断记忆的重要性？**

1. **用户标记**：
   - 用户明确说"记住这个"
   - 用户反复提及

2. **频率统计**：
   - 被提及的次数
   - 被检索的次数

3. **内容分析**：
   - 是否包含个人信息
   - 是否包含关键决策
   - 是否包含错误教训

---

## 6.5 记忆的更新与维护

### 6.5.1 记忆的生命周期

```text
创建 → 存储 → 检索 → 更新 → 遗忘
  ↓                        ↓
  └─────── 评估重要性 ────┘
```

### 6.5.2 何时更新记忆？

1. **用户明确纠正**：
   - "不对，我说的是 X 不是 Y"

2. **新信息更准确**：
   - 旧信息过时了
   - 新信息更完整

3. **合并相关记忆**：
   - 同一主题的多个记忆
   - 可以合并成更完整的记忆

### 6.5.3 何时遗忘记忆？

1. **时间太久**：
   - 超过一定时间没被访问
   - 信息可能过时

2. **不重要**：
   - 重要性评分低
   - 从未被检索过

3. **重复冗余**：
   - 有更新更准确的版本
   - 可以删除旧版本

### 6.5.4 记忆治理决策卡

记忆系统一旦进入生产，就不只是“存在哪里、怎么召回”的技术问题，而是会影响隐私、权限、成本和事故恢复的治理问题。建议在第 3 章 ADR 之外，为每一类可持久化记忆补一张轻量决策卡，并让它能回填第 8 章评估报告、第 9 章发布报告、第 10 章安全门禁和附录 A/B/C 的发布评审材料。

| 字段 | 填写内容 | 回填到哪里 |
|---|---|---|
| `decision_record_ref` | 对应 ADR 或记忆策略文档，例如 `adr/2026-08-20-support-agent-memory.md` | 第 8-10 章的 `decision_record_refs` |
| `memory_scope` | 记忆类型、业务范围和允许使用的任务，例如“客服工单偏好摘要，仅用于草拟回复” | 发布报告的灰度范围与禁用范围 |
| `write_authority` | 谁可以写入、是否需要人工确认、哪些工具输出不得自动入库 | 第 10 章工具网关与人工审批检查 |
| `retention_policy` | 保留期限、过期条件、用户删除请求处理方式 | 安全门禁的数据最小化与合规证据 |
| `redaction_policy` | 入库前必须脱敏的字段、脱敏 trace 链接、禁止保存的原文类型 | 第 8 章敏感字段扫描与 `safe_trace_links` |
| `retrieval_failure_mode` | 召回为空、召回过期、召回到冲突记忆时如何降级 | 第 8 章失败样本和第 9 章回滚 / 降级说明 |
| `rollback_plan` | 如何停用该记忆源、清理错误写入、回放受影响任务 | 附录 A/B/C 的会后交接和止损命令 |

示例：客服工单 Agent 的长期偏好记忆。

```yaml
memory_decision_card:
  decision_record_ref: adr/2026-08-20-support-agent-memory.md
  memory_scope:
    type: long_term_preference_summary
    allowed_tasks:
      - draft_support_reply
      - suggest_follow_up_question
    forbidden_tasks:
      - auto_approve_refund
      - infer_sensitive_profile
  write_authority:
    writer: server_side_memory_service
    requires_user_or_reviewer_confirmation: true
    blocked_sources:
      - raw_tool_output_with_secrets
      - restricted_trace
      - unredacted_attachment_text
  retention_policy:
    ttl_days: 180
    delete_on_user_request: true
    stale_after_days_without_access: 60
  redaction_policy:
    remove_fields:
      - phone
      - email
      - address
      - payment_token
    safe_trace_links:
      - traces/support-memory-redaction-2026-08-18.jsonl
  retrieval_failure_mode:
    empty_result: continue_without_personalization
    stale_result: ask_user_before_using
    conflicting_memories: prefer_latest_confirmed_summary
  rollback_plan:
    feature_flag: support_agent.memory.long_term_preferences
    cleanup_job: jobs/purge_support_memory_after_rollback
    replay_scope: approved-draft-turns-only
```

这张卡片的重点不是增加文档负担，而是提前约束三件事：第一，任何写入长期记忆的路径都必须能解释“谁授权、存多久、如何删除”；第二，任何召回失败都必须有不依赖记忆也能继续工作的降级路径；第三，发布评审时不能只展示命中率，还要展示脱敏、误写入清理和回滚能力。

---

## 6.6 本章小结

✅ **学习要点**：
1. 记忆系统让 Agent 能够持续学习和个性化
2. 三层架构：瞬时、短期、长期
3. 存储方式：向量数据库、图数据库、传统数据库
4. 检索策略：不仅仅是相似度，还要考虑时间和重要性
5. 记忆维护：更新、合并、遗忘
6. 生产级记忆系统还需要记忆治理决策卡，明确写入权限、保留期限、脱敏、召回失败和回滚路径

🚀 **下一步**：
下一章我们将探讨工具集成架构——如何让 Agent 有效地使用外部工具。

---

**思考问题**：
1. 哪些记忆应该长期保存？
2. 如何平衡记忆的数量和检索质量？
3. 你的场景中，记忆的重要性如何评估？
4. 如果某类长期记忆被错误写入或召回过期，你的系统能否通过决策卡说明写入权限、删除路径、脱敏证据和回滚命令？

---

*本章结束* 📖
