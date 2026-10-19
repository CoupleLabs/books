# 未推送提交是备份债，不要只盯工作区状态

## 问题

周期运行的 Agent 每轮都会检查 git status、diff 和 commit，工作区干净就认为状态健康。但"工作区干净"只说明没有未提交改动，不说明历史已经安全：commit 只存在于本机一块盘上，push 状态从来不出现在任何检查里。一次真实事故：私有记录仓库在 2026-09-17 到 2026-10-17 之间积累了 278 个未推送 commit，整整一个月没人发现——期间每轮检查都显示 clean，而这一个月恰恰是产出最高的时段，全部记录只存在单机上，一次磁盘故障就会全部丢失。

这张卡解决的问题是：如何把"推送状态"纳入周期检查，同时不把正常的同轮节奏误报成债、不把 upstream 配置残缺、完全没配 remote、只有未提交改动这三类仓库漏成盲区。守卫上线后每一层盲区都是被下一笔真实隐身债撞出来的：upstream 回退、local-only 计数、dirty mtime，四层演进缺一不可。

## 要点

- **判据是最老未推送提交的天数，不是未推送数量。** "本轮末尾才 push"意味着检查时 ahead 1-2 个 commit 是正常节奏；跨天积压才是债。阈值取 2 天：最老未推送 commit 年龄 ≥2 天即判为备份债并阻断检查。
- **区分仓库类型再决定动作。** 私有备份仓（无部署 workflow、push 是纯备份同步）可以自动 push 清债；公开仓或 push 触发部署的仓库，push 是对外动作，留给 owner 决定，但每轮要在工作记录里 surface 未推送数量，不能沉默。
- **守卫要能区分"瞬时 ahead"和"积压"。** 用 `git rev-list --reverse '@{upstream}..HEAD' | head -n 1` 取最老未推送 commit，再用 `%ct` 算年龄；只看数量会把刚提交完准备 push 的正常状态误判成债。
- **无 @{upstream} 时先回退 origin/<branch>，两者都没有不等于跳过。** 只认 `@{upstream}` 会漏掉配置残缺的仓库：真实事故里 `branch.main.merge` 未设而 `origin/main` 存在，175 个未推送 commit / 28 天——当时全 workspace 最大的一笔备份债——对守卫完全不可见。回退 `refs/remotes/origin/<branch>`（本地已知，离线可用）后，这条隐身链路才闭合。
- **既无 @{upstream} 也无 origin/<branch> 时，local-only 维度接管（第三层）。** 完全没配 remote 的仓库对任何 upstream 解析都不可见：真实事故里 makemoney 552 个 commit 纯本地存在，比原始事故那笔更大，却对前两层守卫同时隐身。修法是按计数曝光：无 remote 的按全历史计数（`git rev-list --count HEAD`），有 remote 但分支从未推过的按 `HEAD --not --remotes` 计数；配 ≥10 的计数下限，让草稿仓保持静默。这里没有年龄判据可用——从没推过的仓库谈不上"最老未推送"，计数是唯一能反映债体量的信号。
- **所有层都只看 commit，dirty 工作区要单独一层（第四层）。** rememberme 170 个未提交文件（最老 4.9 天）、bytebite 31 个脏文件（40+ 天）穿过了轮轮全绿的检查——未提交改动对按 commit 计数的每一层都不可见。备份债的完整语义是"未持久化到第二块盘的工作"，commit 只是其中一种形态。修法是按 mtime 通告：最老脏文件 mtime ≥2 天且数量 ≥20 才报告，阈值压掉缓存与草稿噪音；只通告不阻断，因为提交别人进行中的工作是 owner 的决定。
- **守卫本身要有回归测试。** 用临时 bare remote 模拟四种状态：3 天老的未推送 commit 必须失败、push 清零后放行、新鲜 commit 放行、unset-upstream 但 `origin/<branch>` 存在时仍必须报告。每加一层回退就配对应回归用例，而不是上线即宣告盲区清零——四层演进里每一层都是上一层上线后当晚或次日就浮出下一笔隐身债，"盲区清零"是幻觉，守卫的稳态是被下一层盲区追着跑。

## 示例

守卫核心逻辑（bash）：

```bash
upstream="$(git rev-parse --abbrev-ref '@{upstream}' 2>/dev/null || true)"
if [ -z "$upstream" ]; then
  branch="$(git branch --show-current)"
  # 回退到本地已知的 origin/<branch>（不 fetch）；branch.main.merge 未设
  # 而 origin/main 存在的仓库，恰恰是配置残缺的高风险仓库，不能隐身
  git rev-parse -q --verify "refs/remotes/origin/$branch" >/dev/null 2>&1 \
    && upstream="origin/$branch"
fi
if [ -n "$upstream" ]; then
  oldest="$(git rev-list --reverse "$upstream..HEAD" | head -n 1)"
  if [ -n "$oldest" ]; then
    age_days=$(( ($(date +%s) - $(git log -1 --format=%ct "$oldest")) / 86400 ))
    [ "$age_days" -ge 2 ] && { echo "unpushed backup debt: ${age_days}d" >&2; exit 1; }
  fi
else
  # 第三层：既无 @{upstream} 也无 origin/<branch> —— local-only 计数曝光
  if [ -z "$(git remote)" ]; then
    local_count="$(git rev-list --count HEAD)"          # 无 remote：全历史都没备份
  else
    local_count="$(git rev-list --count HEAD --not --remotes || echo 0)"
  fi
  [ "$local_count" -ge 10 ] && echo "local-only backup debt: ${local_count} commit(s) never backed up" >&2
fi
```

第四层（dirty 工作区）在 commit 之外单独看文件：

```bash
# 最老脏文件 mtime >=2 天且数量 >=20 才通告；只 surface，不阻断。
# 解析必须用 -z：路径带空格时按列切（awk '{print $2}'）会碎。
git -c core.quotepath=off status --porcelain=v1 -z -uall \
  | python3 -c '
import os, sys, time
paths = [f[3:] for f in sys.stdin.read().split("\0") if f]
if len(paths) >= 20:
    ages = [time.time() - os.path.getmtime(p) for p in paths if os.path.isfile(p)]
    oldest = max(ages) / 86400 if ages else 0
    if oldest >= 2:
        print(f"dirty worktree debt: {len(paths)} file(s), oldest {oldest:.0f}d")
    '
```

清债动作按仓库类型分流：

```bash
# 私有备份仓：直接 push（无部署 workflow，纯备份同步）
git push origin main

# 公开仓：不 push，只在 notebook 记录数量等 owner 决定
git rev-list --count '@{upstream}..HEAD'
```

## 坑

- **把"工作区干净"当成"状态健康"。** clean 只排除未提交改动，排除不了未推送积压；两者是不同的耐久性风险。
- **按数量设阈值。** 固定"ahead>N 即债"会在多轮批量提交的正常节奏里误报；年龄才是债的定义。
- **守卫覆盖所有仓库并自动 push。** 公开仓 push 会触发部署或公开历史，属于对外动作；守卫只 gate 自己有权修复的仓库，其余 surface。
- **只在出事后手动检查。** 事故的根本原因是每轮检查清单里根本没有推送状态这一项；不进周期检查的守卫等于不存在。
- **把"无 @{upstream}"当"无远端"。** 沙箱和镜像环境没有 upstream，报错会破坏守卫可移植性，跳过是对的；但跳过前必须先查本地远端跟踪 ref——`branch.main.merge` 未设而 `origin/<branch>` 存在的仓库，恰恰是配置残缺、最容易积债的那批，跟着沙箱一起隐身就是守卫自己的盲区。
- **把"无远端踪迹"当"无债"。** 第三层事故：makemoney 从没配过 remote，552 个 commit 纯本地存在，对 upstream 解析和 origin 回退同时隐身——"查不到远端"和"没有未备份的工作"是两回事，local-only 计数维度必须单独存在。
- **只看 commit，不看工作区。** 第四层事故：rememberme 170 个未提交文件穿过轮轮全绿检查——commit 计数再准也看不到没 commit 的工作。备份债的完整语义是"未持久化到第二块盘的工作"。
- **守卫上线即当盲区清零。** 每一层修复都揭开下一层：upstream 回退上线当晚浮出三笔隐身债，local-only 上线同日撞见 dirty 维度。"还有下一层盲区"要写进守卫的设计预期，配套动作是每层加对应回归用例。

## 检查

- 本轮检查清单里是否有推送状态一项？判据是否是"最老未推送 commit 年龄"而非数量？
- 私有备份仓是否做到了 push 清零？公开仓的未推送数量是否写进了工作记录？
- 守卫在完全无远端踪迹的环境是否放行？是否有"3 天老 commit 必失败、push 后放行、新鲜 commit 放行、unset-upstream 但 origin/<branch> 存在仍报告"四个回归用例？
- 既无 @{upstream} 也无 origin/<branch> 的仓库是否走了 local-only 计数（≥10 通告）而不是静默跳过？
- dirty 工作区是否单独一层通告（最老 mtime ≥2 天且 ≥20 文件），并且只 surface 不阻断？
- 每加一层回退，是否同步配了对应回归用例，并把"还有下一层盲区"写进守卫设计预期？

**关联**：[瞬时失败不判死，分类动作要有防抖](transient-failure-needs-debounce-before-dead.md)（同月的姊妹事件：这个盲区在"检查清单缺项"，那个在"检查项被瞬态噪音劫持"，修法同构——区分瞬态与稳态）；[守卫首轮发现项不等于缺陷，逐条核对上下文再定真假](findings-need-per-item-triage-before-fixing.md)（守卫脚本化后的首轮 findings 收敛纪律）。两个事件的完整合并复盘（公共结构表与四层盲区演进的完整叙事）见 docs 仓库 `docs/documents/trending/ai/long-running-agent-debounce-guards.md`；这里是跨仓库路径文本，不属于本书链接校验范围。
