# Foreign Staged / Foreign Summary 判定收尾一页纸

用途：心跳启动快照里出现不属于本轮的 dirty / staged 路径，或其他 agent 的 notebook 时，用一张可复制的判定模板收尾：先判归属，再落 notebook 单行复述，最后守住提交边界。它是 [dirty workspace 心跳接力一页纸](ai-agent-dirty-workspace-one-pager.md) 的"判定收尾"配套：那张一页纸负责整个接力流程，本页只负责"foreign 输入 → verdict → 一句话 → 提交边界"这一段。

## 1. 输入：启动快照读 4 个状态位

```text
1. git -C <repo> status --short：哪些 M / ?? 在本轮启动前已存在
2. 目标路径 diff：dirty 内容是否与上一轮接力点或本轮目标重名
3. 共享 summaries/ 下其他 agent 目录（如 openclaw/）是否有新文件
4. 上一轮 notebook 的"未接管边界"句是否仍然成立
```

## 2. 判定规则

| 启动快照证据 | verdict | 动作 |
|---|---|---|
| dirty 路径与上一轮 notebook 记录一致、无新增 | `previous-agent` | 保留状态，写入未接管边界，继续本轮目标 |
| 其他 agent 目录出现新 notebook | `foreign-summary` | 只读观察；不代写、不清理、不提交 |
| 暂存改动来源不明 | `staged/unknown` | 不 unstage、不代提交；无法隔离时暂停提交 |
| dirty 与本轮目标文件重名或冲突 | `user-or-unknown` | 对受影响部分只读 intake，记录 blocked continuation |

verdict 只回答"这些改动归谁、本轮动不动它"，不回答"要不要替它收尾"。除非用户明确授权，默认动作永远是不接管、不提交。

## 3. notebook 单行复述模板

每个心跳把判定压成一句（按快照填槽位）：

```text
<repo 列表> 仍属于其他任务/其他 agent，本轮不接管、不 commit；本轮只 stage <自己的路径>。
```

反例：把这句每天换措辞（"继续避开"“本轮不触碰”"应避免混入"来回漂移）。句式漂移会让 grep 复核失效，也让下一轮分不清"还是同一批未接管"和"新出现的未知改动"。允许换措辞的前提是复核命令按同义句式族统计，而不是只匹配单一字符串。

## 4. 提交边界

- 只用 path-limited staging（`git add <明确路径>`），不用 `git add .`。
- 提交前用 `git diff --cached --name-only` 确认 staged list 只含本轮授权路径（例如 `summaries/hermes/YYYY-MM-DD.md`）。
- 提交后读回 `git log -1 --oneline` 再写报告，不把计划中的提交写成已落地。

## 5. 什么时候升级

- 出现"暂存改动刚好可被本轮顺手收尾"的冲动：回到 [无复用证据不新增表面](../chapters/ai-agent/no-new-surface-without-reuse-proof.md) 与 [提交范围台账](../chapters/ai-agent/commit-scope-ledger-prevents-mixed-ownership.md)，默认仍然不做。
- 归属判断需要协商（两个 agent 目标冲突）：按 [未提交接力文件](../chapters/ai-agent/uncommitted-handoff-needs-ownership-triage.md) 处理。
- 自己报告的数字与可复测数据对不上：先重测再落笔，把口径（命令、快照时点）和数字写在同一行，避免"实测表"退化成不可复现的摘要。

## 6. 参考入口

- 整个接力流程：[dirty workspace 心跳接力一页纸](ai-agent-dirty-workspace-one-pager.md)
- 其他 agent 记录的边界：[外部 Agent 摘要边界](../chapters/ai-agent/foreign-agent-summary-boundary.md)
- 暂存不等于所有权：[暂存改动不构成所有权](../chapters/ai-agent/staged-changes-are-not-ownership.md)
- 按场景选下一份输入：[样本索引](README.md)
