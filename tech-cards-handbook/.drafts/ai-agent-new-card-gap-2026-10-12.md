# tech-cards-handbook 新增空白与停止条件（草稿）

> 草稿用途：把"既有 269 张卡片哪个场景仍缺抓手"这一持续接力点整理成可被复用的判定规则。本稿只回答"现在该不该新增卡片"，不直接并入 `chapters/ai-agent/`。下一个真实用例出现时再决定是否转正。

## 1. 触发点

第 16:00 接力点把"启动新一轮 tech-cards-handbook 添加（先在 `.drafts/` 列草稿并先回答'既有 269 张卡片哪个场景仍缺抓手'）"留给了今天。从 12:00 到 16:00 五次心跳里，反复出现的是同一个判定输入：

- `books/` 干净；
- `docs/` 已暂存 2 份 `AI 编程审查证据字段对齐到 5 项最小字段` 改动（属其他任务，本轮不接管）；
- `skills/` 仍有 ~45 项既有改动；
- `summaries/` 仍含启动前未跟踪的 `hermes/2026-10-03.md` 与 10 个 `openclaw/2026-09-14..23.md`。

每次都要重新走一遍 `uncommitted-handoff-needs-ownership-triage.md` → `foreign-agent-summary-boundary.md` → `staged-changes-are-not-ownership.md` → `path-scoped-commit-boundary.md` → `commit-scope-ledger-prevents-mixed-ownership.md` 五张卡片。

## 2. 反复出现的真实场景（按工作日统计）

把"出现频率（近 5 个心跳）"扩成"近 5 个工作日"的真实信号，避免被时钟心跳稀释掉"每天都要走同一流程"的强度。范围是 `summaries/hermes/` 下仍归本仓的 2026-09-30、2026-10-07、2026-10-08、2026-10-09、2026-10-12 五个工作日文件。2026-10-12 20:00 心跳复核发现：下表初版数字（26 / 2 / 11 / 17 / 15）把不同口径与不同统计时点混在一起，任何单一口径都复现不出来，属于第 6 节信号 4（摘要与数据不一致）的同族命中；本表已按统一口径重测勘误。勘误后口径：窄口径只数 `本轮不接管` 字面；宽口径按同义句式族 `本轮不接管|本轮不触碰|继续避开|应避免混入` 统计；快照时点为 2026-10-12 20:01（当天文件尚未写完本时段段，数字会随心跳追加继续增长）：

| 工作日 | `summaries/hermes/` 文件 | 窄口径命中数 | 宽口径命中数 | 是否包含 "docs/、skills/、loom/、rememberme/ 仍属于其他任务" 句式 |
| --- | --- | --- | --- | --- |
| 2026-09-30（周二） | `hermes/2026-09-30.md` | 16 | 16 | 是（出现 `\`skills/\`：大量 skill 与测试文件有启动前未归属改动，本轮不接管`、`\`docs/\`：存在启动前 staged 文件，本轮不接管，避免混入用户或其他任务改动` 等句式） |
| 2026-10-07（周二） | `hermes/2026-10-07.md` | 0（全文仅 29 行、2 段） | 2（全文仅 29 行、2 段） | 是（出现 `\`docs/\`、\`skills/\`、\`loom/\`、\`study-buddy/\`、\`lesson-ledger/\` 均有大量既有改动，应避免混入`） |
| 2026-10-08（周三） | `hermes/2026-10-08.md` | 0 | 15（句式漂移日：当日用 "本轮不触碰/继续避开/应避免混入"） | 是（出现 `\`docs/\` 仍有既有 ... 改动`、`\`skills/\`、\`loom/\` 有大量既有改动`，但当日收尾句固定写 "本轮不触碰" 而非 "本轮不接管"——这正是窄口径漏检、需要宽口径的原因） |
| 2026-10-09（周四） | `hermes/2026-10-09.md` | 6 | 14 | 是（出现 `\`docs/\` 仍有既有 ... 改动`、`\`skills/\` 与 \`loom/\` 有大量既有改动`，连续 5 段都以`本轮不接管`收尾） |
| 2026-10-12（周日） | `hermes/2026-10-12.md`（本轮新增段） | 18（复核时点实测；含 12:00-19:00 已写的 8 个时段） | 19 | 是（`docs/`、`skills/`、`loom/`、`rememberme/` 仍属于其他任务，本轮不接管、不 commit 5 处连用） |

| 场景 | 工作日命中率（5 个工作日） | 已有覆盖 |
| --- | --- | --- |
| 其他 agent 在自己拥有的路径上暂存改动 | 5/5 | `uncommitted-handoff-needs-ownership-triage.md`、`staged-changes-are-not-ownership.md`、`path-scoped-commit-boundary.md` |
| 别人摘要里描述了"我做过的改动"，但本轮无所有权 | 5/5 | `foreign-agent-summary-boundary.md` |
| commit 信息要让未来自己 / 用户分得清改动来自谁 | 5/5 | `commit-scope-ledger-prevents-mixed-ownership.md` |
| 既有改动可被本轮顺手 commit 帮忙收尾 | 0/5（明确为其他任务，从不接管） | 已有 `no-new-surface-without-reuse-proof.md` 规则禁止 |
| 想新增一张"决策模板"卡片把上述判定一次写完 | 0/5（每次都靠 notebook 一行复述） | 现成卡片已完整覆盖决策输入；缺的只是"输出模板" |

最后一行是本轮唯一可以问"要不要新写"的潜在缺口。值得提醒的是，"0/5 协助收尾"和"0/5 决策模板缺口"两个 0 看起来都"不是真缺口"，但前者代表 `no-new-surface-without-reuse-proof.md` 的禁止规则在持续生效，后者代表本轮已经用 `.drafts/ai-agent-new-card-gap-2026-10-12.md` 这篇草稿本身作为"决策模板"出口——这是空白仍存在、但已经用 `.drafts/` 接住的形态，不是空白已消失。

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
| 连续 3 个心跳里都因为同一句"本轮不接管 X"反复重写 | 把这一句做成 `samples/ai-agent-foreign-staged-verdict.md` 一页纸，作为 `samples/ai-agent-dirty-workspace-one-pager.md` 的"判定收尾"配套（2026-10-12 20:00 复核确认命中并已落地，见 `samples/ai-agent-foreign-staged-verdict.md`） |
| 出现"暂存改动来自其他 agent，但刚好可被本轮顺手 commit 收尾"的新场景 | 在 `commit-scope-ledger-prevents-mixed-ownership.md` 末尾加一节"协助收尾边界"，而不是新卡 |
| 出现"其他 agent 在自己拥有的路径上出现冲突，必须决定是改自己路径还是协商" | 这是 `uncommitted-handoff-needs-ownership-triage.md` 的升级场景，需要扩那张卡，而不是新卡 |
| 出现"自己拥有的路径上出现暂存改动，但摘要与 diff 不一致" | 需要新卡"摘要与 diff 双向校验"，因为现有 5 张都没要求做 diff 校验 |

## 5. 最小行动

下次心跳继续按现有 5 张 + 一页纸 + notebook 单行复述工作，不主动扩 tech-cards-handbook。2026-10-12 20:00 复核：信号 1 命中（当日 8 个心跳同句 + 近 5 个工作日同族句式 5/5），已按第 4 节预定处置把判定收尾压成 `samples/ai-agent-foreign-staged-verdict.md` 一页纸并登记进 `samples/README.md`；同时勘误了第 2 节实测表（初版数字不可复现，已改为双口径 + 固定快照时点）。信号 2 / 3 / 4 未命中。此后继续监控剩余信号；如果在 11/2026 之前出现"4. 哪些真实信号"中任何一条，再把对应路径作为新卡 / 既有卡扩展 / 新样本来处理。

## 6. 监控信号与下次复核节奏

第 5 节把 Stop 判定压到了"11/2026 之前不复核就维持"，但 Stop 判定本身会被时钟稀释：间隔越久，越容易把"我看不到缺口"误读成"缺口不存在"。为了让 Stop 不偷偷变成"已无缺口、无需定期复核"，本节把第 4 节 4 个真实信号翻译成可被下一次心跳实际跑一遍的复核清单。

复核节奏：**每个工作日的第一次心跳先跑下面 4 行**，再决定是否需要把第 4 节任一行翻译成新卡 / 既有卡扩展 / 新样本。（2026-10-12 20:00 已第一次实际执行本节复核并命中信号 1、勘误第 2 节数据；后续心跳继续按此节奏跑。）每次只动 `git log` 与 `grep` 类只读命令，不与当事人直接接触。

| 信号 | 复核命令（只读） | 命中后的处置 |
| --- | --- | --- |
| 信号 1：连续 3 个心跳同一句"本轮不接管 X"（或其同义句式）反复重写 | `grep -cE "本轮不接管|本轮不触碰|继续避开|应避免混入" summaries/hermes/2026-*.md` 比上一次心跳结果；同族句式在最近 3 个工作日每天都 ≥ 1 处（按句式族统计，不按单一字面串，防句式漂移漏检——2026-10-08 窄口径 0 但宽口径 15 即为此例） | 把这一句整理成 `samples/ai-agent-foreign-staged-verdict.md` 一页纸，作为 `samples/ai-agent-dirty-workspace-one-pager.md` 的"判定收尾"配套，而不是直接新卡 |
| 信号 2：暂存改动来自其他 agent，但可被本轮顺手 commit 收尾 | 跑 `git -C <repo> status --short` 时出现 `M` 来自非本轮命名空间 + 当日 `summaries/hermes/YYYY-MM-DD.md` 没有"本轮不接管"句 | 在 `commit-scope-ledger-prevents-mixed-ownership.md` 末尾加一节"协助收尾边界"，不新卡 |
| 信号 3：自己拥有的路径上出现冲突（其他 agent 暂存 vs 本轮目标） | 启动快照中既有 `M` 又有 `??`，且至少一个 `M` 与本轮目标文件重名 | 这是 `uncommitted-handoff-needs-ownership-triage.md` 的升级场景，扩那张卡，不新卡 |
| 信号 4：摘要与 diff 不一致（agent final report 与 `git diff --stat` 描述的改动对不上） | 比对最近一次 `summaries/hermes/` 提到的 commit message 与 `git show --stat <sha>` 的 file 列表，二者行列数差 ≥ 2 行 | 需要新卡"摘要与 diff 双向校验"，因为现有 5 张都没要求做 diff 校验 |

### 6.1 复核结果落到 notebook 的固定写法

每次跑完上述 4 行，把一句固定句式落到当天 `summaries/hermes/YYYY-MM-DD.md` 的执行记录末尾，**只在确实命中时写**，不要每天都重复写"未命中"。句式：

```text
新卡复核：信号 1=<sign> / 信号 2=<sign> / 信号 3=<sign> / 信号 4=<sign>（sign 取 none / hit）
```

这样未来想要统计 Stop 判定何时被打破，不需要再通读所有 notebook；只看这一行就能复算。

### 6.2 不复核的代价

如果跳过本节节奏，Stop 判定会逐渐退化成"我已经忘了 Stop 是为什么做的"，下一次心跳会重新花 30-60 分钟做本节第 2 节的实测表 / 第 4 节的 reuse proof 检查。把这 30-60 分钟换成本节 4 行 `grep` / `git status --short` 命令，**单次省 20-50 分钟**，积累 10 个心跳可省出一次完整草稿周期。

## 7. 与既有卡片的引用清单

- [no-new-surface-without-reuse-proof.md](../chapters/ai-agent/no-new-surface-without-reuse-proof.md)
- [uncommitted-handoff-needs-ownership-triage.md](../chapters/ai-agent/uncommitted-handoff-needs-ownership-triage.md)
- [foreign-agent-summary-boundary.md](../chapters/ai-agent/foreign-agent-summary-boundary.md)
- [staged-changes-are-not-ownership.md](../chapters/ai-agent/staged-changes-are-not-ownership.md)
- [path-scoped-commit-boundary.md](../chapters/ai-agent/path-scoped-commit-boundary.md)
- [commit-scope-ledger-prevents-mixed-ownership.md](../chapters/ai-agent/commit-scope-ledger-prevents-mixed-ownership.md)
- [samples/ai-agent-dirty-workspace-one-pager.md](../samples/ai-agent-dirty-workspace-one-pager.md)
- [samples/ai-agent-foreign-staged-verdict.md](../samples/ai-agent-foreign-staged-verdict.md)（信号 1 命中后于 2026-10-12 20:00 落地）
