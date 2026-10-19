# 未推送提交是备份债，不要只盯工作区状态

## 问题

周期运行的 Agent 每轮都会检查 git status、diff 和 commit，工作区干净就认为状态健康。但"工作区干净"只说明没有未提交改动，不说明历史已经安全：commit 只存在于本机一块盘上，push 状态从来不出现在任何检查里。一次真实事故：私有记录仓库在 2026-09-17 到 2026-10-17 之间积累了 278 个未推送 commit，整整一个月没人发现——期间每轮检查都显示 clean，而这一个月恰恰是产出最高的时段，全部记录只存在单机上，一次磁盘故障就会全部丢失。

这张卡解决的问题是：如何把"推送状态"纳入周期检查，同时不把正常的同轮节奏误报成债、不把 upstream 配置残缺的仓库漏成盲区。

## 要点

- **判据是最老未推送提交的天数，不是未推送数量。** "本轮末尾才 push"意味着检查时 ahead 1-2 个 commit 是正常节奏；跨天积压才是债。阈值取 2 天：最老未推送 commit 年龄 ≥2 天即判为备份债并阻断检查。
- **区分仓库类型再决定动作。** 私有备份仓（无部署 workflow、push 是纯备份同步）可以自动 push 清债；公开仓或 push 触发部署的仓库，push 是对外动作，留给 owner 决定，但每轮要在工作记录里 surface 未推送数量，不能沉默。
- **守卫要能区分"瞬时 ahead"和"积压"。** 用 `git rev-list --reverse '@{upstream}..HEAD' | head -n 1` 取最老未推送 commit，再用 `%ct` 算年龄；只看数量会把刚提交完准备 push 的正常状态误判成债。
- **无 @{upstream} 时先回退 origin/<branch>，两者都没有才跳过。** 只认 `@{upstream}` 会漏掉配置残缺的仓库：真实事故里 `branch.main.merge` 未设而 `origin/main` 存在，175 个未推送 commit / 28 天——全 workspace 最大的一笔备份债——对守卫完全不可见。回退 `refs/remotes/origin/<branch>`（本地已知，离线可用）后，只剩从未 push 或无远端跟踪 ref 的仓库跳过；沙箱环境因此跳过而不是失败。
- **守卫本身要有回归测试。** 用临时 bare remote 模拟四种状态：3 天老的未推送 commit 必须失败、push 清零后放行、新鲜 commit 放行、unset-upstream 但 `origin/<branch>` 存在时仍必须报告。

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
fi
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
- **把"无 @{upstream}"当"无远端"。** 沙箱和镜像环境没有 upstream，报错会破坏守卫可移植性，跳过是对的；但跳过前必须先查本地远端跟踪 ref——`branch.main.merge` 未设而 `origin/main` 存在的仓库，恰恰是配置残缺、最容易积债的那批，跟着沙箱一起隐身就是守卫自己的盲区。

## 检查

- 本轮检查清单里是否有推送状态一项？判据是否是"最老未推送 commit 年龄"而非数量？
- 私有备份仓是否做到了 push 清零？公开仓的未推送数量是否写进了工作记录？
- 守卫在完全无远端踪迹的环境是否放行？是否有"3 天老 commit 必失败、push 后放行、新鲜 commit 放行、unset-upstream 但 origin/<branch> 存在仍报告"四个回归用例？
