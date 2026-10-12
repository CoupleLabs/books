# tech-cards-handbook 新增空白与停止条件（草稿）

> 草稿用途：把"既有 269 张卡片哪个场景仍缺抓手"这一持续接力点整理成可被复用的判定规则。本稿只回答"现在该不该新增卡片"，不直接并入 `chapters/ai-agent/`。下一个真实用例出现时再决定是否转正。

## 1. 触发点

第 16:00 接力点把"启动新一轮 tech-cards-handbook 添加（先在 `.drafts/` 列草稿并先回答'既有 269 张卡片哪个场景仍缺抓手'）"留给了今天。从 12:00 到 16:00 五次心跳里，反复出现的是同一个判定输入：

- `books/` 干净；
- `docs/` 已暂存 2 份 `AI 编程审查证据字段对齐到 5 项最小字段` 改动（属其他任务，本轮不接管）；
- `skills/` 仍有 ~45 项既有改动；
- `summaries/` 仍含启动前未跟踪的 `hermes/2026-10-03.md` 与 10 个 `openclaw/2026-09-14..23.md`。

每次都要重新走一遍 `uncommitted-handoff-needs-ownership-triage.md` → `foreign-agent-summary-boundary.md` → `staged-changes-are-not-ownership.md` → `path-scoped-commit-boundary.md` → `commit-scope-ledger-prevents-mixed-ownership.md` 五张卡片。

## 2. 反复出现的真实场景

| 场景 | 出现频率（近 5 个心跳） | 已有覆盖 |
| --- | --- | --- |
| 其他 agent 在自己拥有的路径上暂存改动 | 5/5 | `uncommitted-handoff-needs-ownership-triage.md`、`staged-changes-are-not-ownership.md`、`path-scoped-commit-boundary.md` |
| 别人摘要里描述了"我做过的改动"，但本轮无所有权 | 5/5 | `foreign-agent-summary-boundary.md` |
| commit 信息要让未来自己 / 用户分得清改动来自谁 | 5/5 | `commit-scope-ledger-prevents-mixed-ownership.md` |
| 既有改动可被本轮顺手 commit 帮忙收尾 | 0/5（明确为其他任务，从不接管） | 已有 `no-new-surface-without-reuse-proof.md` 规则禁止 |
| 想新增一张"决策模板"卡片把上述判定一次写完 | 0/5（每次都靠 notebook 一行复述） | 现成卡片已完整覆盖决策输入；缺的只是"输出模板" |

最后一行是本轮唯一可以问"要不要新写"的潜在缺口。

## 3. "决策模板"卡片的 reuse proof 检查

按 `no-new-surface-without-reuse-proof.md` 的三句检查过一遍：

1. **已有表面分别服务谁？**
   - 5 张既有卡片分别给出"输入维度"（uncommitted / foreign / staged / path / scope）。
   - 现有 1 张 `samples/ai-agent-dirty-workspace-one-pager.md` 已经把"dirty workspace 心跳接力"压成 3 步速查本，覆盖本场景的输出。
   - 本人每个心跳在 `summaries/hermes/YYYY-MM-DD.md` 已经写有同一句式的"docs/、skills/、loom/、rememberme/ 仍属于其他任务，本轮不接管、不 commit"。

2. **新表面比已有表面多提供哪一个可执行入口？**
   - 候选新表面：再写一张 `verdict-from-foreign-staged-inputs.md`，固定"读 4 个 git 状态位 → 输出 4 种 verdict"。
   - 缺点：判定结果已经每条心跳写在 notebook 里，新卡片不会比 notebook 那一行多出任何"下一轮会用的入口"，只会增加 269 张卡片里的冗余。

3. **下一轮第一条动作是否会因为它而改变？**
   - 否。下一轮的动作仍然是"先跑四份 `git status --short`，再在规划里写明'本轮不接管 X / Y'，再选一个干净路径上的低风险小块"。卡片不会让这个动作更快或更准。

判定：**Stop**。不新增卡片，继续复用现有 5 张 + dirty workspace 一页纸 + notebook 单行复述。

## 4. 哪些真实信号会让我推翻本结论

| 信号 | 触发新卡片的条件 |
| --- | --- |
| 连续 3 个心跳里都因为同一句"本轮不接管 X"反复重写 | 把这一句做成 `samples/ai-agent-foreign-staged-verdict.md` 一页纸，作为 `samples/ai-agent-dirty-workspace-one-pager.md` 的"判定收尾"配套 |
| 出现"暂存改动来自其他 agent，但刚好可被本轮顺手 commit 收尾"的新场景 | 在 `commit-scope-ledger-prevents-mixed-ownership.md` 末尾加一节"协助收尾边界"，而不是新卡 |
| 出现"其他 agent 在自己拥有的路径上出现冲突，必须决定是改自己路径还是协商" | 这是 `uncommitted-handoff-needs-ownership-triage.md` 的升级场景，需要扩那张卡，而不是新卡 |
| 出现"自己拥有的路径上出现暂存改动，但摘要与 diff 不一致" | 需要新卡"摘要与 diff 双向校验"，因为现有 5 张都没要求做 diff 校验 |

## 5. 最小行动

下次心跳继续按现有 5 张 + 一页纸 + notebook 单行复述工作，不主动扩 tech-cards-handbook。如果在 11/2026 之前出现"4. 哪些真实信号"中任何一条，再把对应路径作为新卡 / 既有卡扩展 / 新样本来处理。

## 6. 与既有卡片的引用清单

- [no-new-surface-without-reuse-proof.md](../chapters/ai-agent/no-new-surface-without-reuse-proof.md)
- [uncommitted-handoff-needs-ownership-triage.md](../chapters/ai-agent/uncommitted-handoff-needs-ownership-triage.md)
- [foreign-agent-summary-boundary.md](../chapters/ai-agent/foreign-agent-summary-boundary.md)
- [staged-changes-are-not-ownership.md](../chapters/ai-agent/staged-changes-are-not-ownership.md)
- [path-scoped-commit-boundary.md](../chapters/ai-agent/path-scoped-commit-boundary.md)
- [commit-scope-ledger-prevents-mixed-ownership.md](../chapters/ai-agent/commit-scope-ledger-prevents-mixed-ownership.md)
- [samples/ai-agent-dirty-workspace-one-pager.md](../samples/ai-agent-dirty-workspace-one-pager.md)
