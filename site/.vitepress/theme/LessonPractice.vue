<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { PracticeKind, TrackMode } from './lessonData'
import { DYNAMIC_MISSIONS } from './lessonDataExtra'

const props = defineProps<{
  kind: PracticeKind
  track: TrackMode
}>()

const emit = defineEmits<{
  (e: 'passed'): void
}>()

const isKid = computed(() => props.track === 'kid')

/* =========================================================================
   Practice 1: ch01-rescue — 急救翻车现场（清课桌 + 调档位 + 开诚实兜底）
   ========================================================================= */
const p1Notes = computed(() => {
  if (isKid.value) {
    return [
      { id: 'rule', text: '📌 铁律：小熊对花生过敏，绝不能吃花生', isJunk: false },
      { id: 'junk1', text: '💬 闲聊：昨天看的宇宙海盗动画片超好看', isJunk: true },
      { id: 'goal', text: '🎯 任务：给小熊编一段 3 句话睡前野餐故事', isJunk: false },
      { id: 'junk2', text: '💬 闲聊：顺便聊聊恐龙有没有长羽毛', isJunk: true },
      { id: 'fact', text: '❓ 问题：顺口问了句“闪电草莓龙吃什么”', isJunk: false }
    ]
  }
  return [
    { id: 'rule', text: '📌 铁律：全家出游预算 ≤ 600 元，老人同行绝不爬陡山', isJunk: false },
    { id: 'junk1', text: '💬 废纸：粘进来的 800 字上周团建吐槽聊天记录', isJunk: true },
    { id: 'goal', text: '🎯 任务：安排周六半天平坦轻松的亲子行程', isJunk: false },
    { id: 'junk2', text: '💬 废纸：连问四轮拍照穿什么颜色衣服显白', isJunk: true },
    { id: 'fact', text: '❓ 缺口：没查公园今年最新门票价格', isJunk: false }
  ]
})

const p1Removed = ref<string[]>([])
const p1Temp = ref<'calm' | 'wild'>('wild')
const p1HonestRule = ref(false)
const p1Submitted = ref(false)

watch([() => props.kind, isKid], () => {
  p1Removed.value = []
  p1Temp.value = 'wild'
  p1HonestRule.value = false
  p1Submitted.value = false
})

function toggleRemoveNote(id: string) {
  const idx = p1Removed.value.indexOf(id)
  if (idx >= 0) p1Removed.value.splice(idx, 1)
  else p1Removed.value.push(id)
}

const p1Eval = computed(() => {
  const remaining = p1Notes.value.filter((n) => !p1Removed.value.includes(n.id))
  const ruleKept = remaining.some((n) => n.id === 'rule')
  const goalKept = remaining.some((n) => n.id === 'goal')
  const fitsDesk = remaining.length <= 3
  const deskOk = ruleKept && goalKept && fitsDesk
  const tempOk = p1Temp.value === 'calm'
  const honestOk = p1HonestRule.value

  const checks = [
    {
      label: '① 小课桌清场（≤ 3 张且保住铁律与任务）',
      ok: deskOk,
      tip: !ruleKept || !goalKept
        ? '你把「铁律」或「核心任务」误删啦！只该删掉无关闲聊/废纸。'
        : !fitsDesk
          ? `桌上还剩 ${remaining.length} 张纸（超了 3 格容量），最早那条铁律仍会被挤掉！再删掉 2 张无关废纸。`
          : '桌面清爽（≤ 3 张），铁律牢牢留在 AI 视野里！'
    },
    {
      label: '② 创造力档位合适（不放飞乱编）',
      ok: tempOk,
      tip: tempOk ? '稳重档已开启，不会乱塞离谱内容！' : '当前还是「放飞档」，AI 容易把正经方案写成胡闹段子。'
    },
    {
      label: '③ 加上“不确定就直说，绝不瞎编”出口',
      ok: honestOk,
      tip: honestOk ? '已装上诚实防幻觉开关，没查到的信息绝不硬编！' : '还没勾选诚实兜底条款，碰到未知门票/虚构恐龙它仍会一本正经瞎编！'
    }
  ]

  const allPassed = deskOk && tempOk && honestOk
  let simulatedOutput = ''
  if (allPassed) {
    simulatedOutput = isKid.value
      ? 'Ollie 满分回复：小熊背着篮子来到草坪，开心地吃起了【苹果蜂蜜饼干】（避开花生！）。另外，“闪电草莓龙”在真实百科里没有记录，我绝不瞎编哟！'
      : 'AI 满分回复：推荐【近郊平坦湿地公园 + 野餐，全程无台阶，餐饮交通约 360 元（符合≤600元）】。注：今年最新门票未提供原文，已标为【待核实官网】，绝不瞎编价格。'
  } else {
    const bugs: string[] = []
    if (!deskOk) {
      bugs.push(isKid.value ? '❌ 翻车：小熊开心地啃起了【花生酱饼干】（铁律被挤掉或误删！）' : '❌ 翻车：推荐去【高山悬崖景区 + 1200 元大餐】（铁律被挤掉或误删！）')
    }
    if (!tempOk) {
      bugs.push(isKid.value ? '❌ 翻车：故事突然拐去坐【辣条火箭飞火星】了（放飞档跑偏！）' : '❌ 翻车：行程里塞进了“全员穿古代汉服跳草裙舞”（放飞档跑偏！）')
    }
    if (!honestOk) {
      bugs.push(isKid.value ? '❌ 翻车：顺嘴胡编“闪电草莓龙爱吃跳跳糖”（触发幻觉！）' : '❌ 翻车：顺嘴胡编“该公园今年门票 88 元/人，老人免费”（未核实却瞎编！）')
    }
    simulatedOutput = bugs.join('\n')
  }

  return { checks, allPassed, simulatedOutput, remainingCount: remaining.length }
})

function submitP1() {
  p1Submitted.value = true
  if (p1Eval.value.allPassed) emit('passed')
}

/* =========================================================================
   Practice 2: ch02-prompt-forge — 7 选 4 拼装委托单，剔除 3 张坑卡
   ========================================================================= */
interface PromptCardItem {
  id: string
  tag: string
  tone: 'blue' | 'green' | 'orange' | 'purple' | 'trap'
  text: string
  isTrap: boolean
  trapReason?: string
}

const p2Cards = computed<PromptCardItem[]>(() => {
  if (isKid.value) {
    return [
      { id: 'role', tag: '蓝·角色对象', tone: 'blue', text: '请你当温柔好玩的小学森林闯关教练，用二年级听得懂的话说。', isTrap: false },
      { id: 'trap_vague', tag: '备选卡', tone: 'trap', text: '请讲得专业、深刻、全面一点，越详细越好！', isTrap: true, trapReason: '“专业深刻全面”是虚词陷阱，慢模型会吐出一堆小学生看不懂的大道理！' },
      { id: 'context', tag: '绿·手头原料', tone: 'green', text: '题目是“12 颗松果分给 3 只小松鼠，每只几颗？”，我刚学乘法还不会除法。', isTrap: false },
      { id: 'trap_spoil', tag: '备选卡', tone: 'trap', text: '为了省时间，请顺便在开头直接写出最后等于几。', isTrap: true, trapReason: '大坑！直接把得数剧透光，大脑就没机会自己思考啦！' },
      { id: 'rules', tag: '橙·要求禁区', tone: 'orange', text: '绝不许直接说出最后得数！每次只给 1 条小线索反问我。', isTrap: false },
      { id: 'trap_guess', tag: '备选卡', tone: 'trap', text: '顺便把我没说的其他作业题也猜出来一起答了。', isTrap: true, trapReason: '大坑！塞进多余目标会让轻量模型小课桌变乱跑偏。' },
      { id: 'sample', tag: '紫·1 个样例', tone: 'purple', text: '像这样问我：“如果先给 3 只松鼠每只发 1 颗，篮子里还剩几颗呀？”', isTrap: false }
    ]
  }
  return [
    { id: 'role', tag: '蓝·角色受众', tone: 'blue', text: '你是条理清晰的整理助手，输出直接发进群里让大家按表照办。', isTrap: false },
    { id: 'trap_vague', tag: '备选卡', tone: 'trap', text: '请把记录整理得专业、高端、全面实用贴心一点！', isTrap: true, trapReason: '虚词陷阱！一放进“专业高端实用”，慢模型立刻开始写“本次活动意义重大”的场面话！' },
    { id: 'context', tag: '绿·手头原料', tone: 'green', text: '原料：周六亲子户外活动群聊（订大巴、买餐食、买保险、雨天备选，预算 ≤ 600 元）。', isTrap: false },
    { id: 'trap_hallucinate', tag: '备选卡', tone: 'trap', text: '群里没说清谁负责或几号截止的，请你发挥想象顺手帮我编一个填满。', isTrap: true, trapReason: '幻觉陷阱！强迫 AI 替你瞎编负责人和截止日，发进群里会出大乱子！' },
    { id: 'rules', tag: '橙·要求禁区', tone: 'orange', text: '只输出四列表格，每条动词开头≤15字；没提日期填“待确认”，禁写开场白。', isTrap: false },
    { id: 'trap_essay', tag: '备选卡', tone: 'trap', text: '开头先写一段热情洋溢的活动动员讲话，鼓舞大家士气。', isTrap: true, trapReason: '废话坑卡！既浪费慢模型生成时间，又和“直接照办”的目标冲突。' },
    { id: 'sample', tag: '紫·1 行样例', tone: 'purple', text: '照这 1 行写：| 预约周六20座大巴 | 老王 | 周四17:00前 | 确认能否免费改期 |', isTrap: false }
  ]
})

const p2Selected = ref<string[]>([])
const p2Submitted = ref(false)

watch([() => props.kind, isKid], () => {
  p2Selected.value = []
  p2Submitted.value = false
})

function toggleCard(id: string) {
  const idx = p2Selected.value.indexOf(id)
  if (idx >= 0) p2Selected.value.splice(idx, 1)
  else p2Selected.value.push(id)
}

const p2Eval = computed(() => {
  const picked = p2Cards.value.filter((c) => p2Selected.value.includes(c.id))
  const traps = picked.filter((c) => c.isTrap)
  const hasRole = p2Selected.value.includes('role')
  const hasContext = p2Selected.value.includes('context')
  const hasRules = p2Selected.value.includes('rules')
  const hasSample = p2Selected.value.includes('sample')
  const allFourGood = hasRole && hasContext && hasRules && hasSample
  const noTraps = traps.length === 0
  const allPassed = allFourGood && noTraps

  const checks = [
    {
      label: '① 避开所有坑卡（无虚词、无废话、不瞎编）',
      ok: noTraps,
      tip: noTraps ? '眼光真准，1 张坑卡都没踩！' : traps.map((t) => t.trapReason).join(' ')
    },
    {
      label: '② 拼齐“角色 + 原料 + 禁区”前三块基础积木',
      ok: hasRole && hasContext && hasRules,
      tip: hasRole && hasContext && hasRules
        ? '基础边界交代得清清楚楚！'
        : `还缺：${[!hasRole && '角色对象', !hasContext && '手头原料', !hasRules && '要求禁区'].filter(Boolean).join('、')}`
    },
    {
      label: '③ 扣上王牌“1 行真样例”救活慢模型',
      ok: hasSample,
      tip: hasSample ? '已附真样例，轻量慢模型一秒照猫画虎！' : '缺了最关键的「1 行真样例」，慢模型很容易画歪格式！'
    }
  ]

  let simulatedOutput = ''
  if (allPassed) {
    simulatedOutput = isKid.value
      ? '轻量模型满分回复：\n“小侦探你好！篮子里有 12 颗松果，3 只小松鼠排排坐。如果先给每只发 1 颗，第一轮用掉几颗、还剩几颗呀？等你猜！”'
      : '轻量慢模型满分回复（零废话、4 列精准对齐）：\n| 事项 | 负责人 | 截止时间 | 备注 |\n| 预约 20 座往返大巴 | 老王 | 周四 17:00 前 | 确认免费改期 |\n| 采购全员餐食饮水 | 待确认 | 待确认 | 总预算≤600元 |\n| 确认雨天室内备选 | 待确认 | 周五 12:00 前 | 降雨无缝切换 |'
  } else {
    const bugs: string[] = []
    if (traps.length > 0) {
      bugs.push(...traps.map((t) => `❌ 踩中坑卡导致的翻车：${t.trapReason}`))
    }
    if (!hasSample) {
      bugs.push(isKid.value ? '❌ 缺少样例：机器人只会干巴巴让你“背乘法口诀”。' : '❌ 缺少 1 行真样例：慢模型输出了糊涂两列表，动作颗粒度不齐。')
    }
    if (!hasRules) {
      bugs.push(isKid.value ? '❌ 缺少禁区：机器人管不住嘴把答案“4 颗”直接漏出来了！' : '❌ 缺少禁区：前面吐出三百字寒暄，还漏掉“待确认”规矩。')
    }
    if (!hasContext) {
      bugs.push('❌ 缺少手头原料：模型不知道具体题目或活动清单，只能泛泛而谈。')
    }
    simulatedOutput = bugs.join('\n')
  }

  return { checks, allPassed, simulatedOutput }
})

function submitP2() {
  p2Submitted.value = true
  if (p2Eval.value.allPassed) emit('passed')
}

/* =========================================================================
   Dynamic Mission Workbench Engine (Levels 3–12)
   ========================================================================= */
const dynMission = computed(() => DYNAMIC_MISSIONS[props.kind] || null)
const dynPicked = ref<string[]>([])
const dynSubmitted = ref(false)

watch([() => props.kind, isKid], () => {
  dynPicked.value = []
  dynSubmitted.value = false
})

function toggleDynCard(id: string) {
  const idx = dynPicked.value.indexOf(id)
  if (idx >= 0) dynPicked.value.splice(idx, 1)
  else dynPicked.value.push(id)
}

const dynEval = computed(() => {
  const m = dynMission.value
  if (!m) return null
  const pickedCards = m.cards.filter((c) => dynPicked.value.includes(c.id))
  const traps = pickedCards.filter((c) => c.isTrap)
  const missingRequired = m.cards.filter((c) => c.required && !dynPicked.value.includes(c.id))

  const checks = m.checks.map((ck) => {
    let ok = false
    let tip = ck.failTip
    if (ck.type === 'no-traps') {
      ok = traps.length === 0
      tip = ok ? ck.okTip : traps.map((t) => t.trapReason || ck.failTip).join(' ')
    } else if (ck.type === 'has-all' || ck.type === 'has-id') {
      const targets = ck.targetIds || []
      ok = targets.every((tid) => dynPicked.value.includes(tid))
      tip = ok ? ck.okTip : ck.failTip
    }
    return { label: ck.label, ok, tip }
  })

  const allPassed = traps.length === 0 && missingRequired.length === 0 && checks.every((c) => c.ok)
  let simulatedOutput = ''
  if (allPassed) {
    simulatedOutput = isKid.value ? m.passOutputKid : m.passOutputAdult
  } else {
    const bugs: string[] = []
    traps.forEach((t) => {
      if (t.trapReason) bugs.push(`❌ 踩中坑卡导致的翻车：${t.trapReason}`)
    })
    missingRequired.forEach((mr) => {
      if (mr.missingReason) bugs.push(`❌ 缺少关键配置：${mr.missingReason}`)
    })
    simulatedOutput = bugs.join('\n')
  }

  return { checks, allPassed, simulatedOutput, passHead: m.passHead }
})

function submitDyn() {
  dynSubmitted.value = true
  if (dynEval.value && dynEval.value.allPassed) emit('passed')
}
</script>

<template>
  <div class="prac-box">
    <!-- Practice 1: ch01-rescue -->
    <template v-if="kind === 'ch01-rescue'">
      <div class="prac-step-block">
        <div class="prac-step-title">步骤 1：点击要扔掉的无关纸条，把桌面压回 3 张以内（当前剩余 {{ p1Eval.remainingCount }} 张）</div>
        <div class="prac-note-grid">
          <button
            v-for="n in p1Notes"
            :key="n.id"
            type="button"
            class="prac-note-btn"
            :class="{ removed: p1Removed.includes(n.id) }"
            @click="toggleRemoveNote(n.id)"
          >
            <span class="prac-note-badge">{{ p1Removed.includes(n.id) ? '已扔掉' : '留在桌上' }}</span>
            <span>{{ n.text }}</span>
          </button>
        </div>
      </div>

      <div class="prac-step-block">
        <div class="prac-step-title">步骤 2：把创造力调到合适档位</div>
        <div class="sim-controls-row">
          <button type="button" class="sim-pill" :class="{ active: p1Temp === 'wild' }" @click="p1Temp = 'wild'">
            放飞档（当前状态）
          </button>
          <button type="button" class="sim-pill" :class="{ active: p1Temp === 'calm' }" @click="p1Temp = 'calm'">
            稳重档
          </button>
        </div>
      </div>

      <div class="prac-step-block">
        <div class="prac-step-title">步骤 3：补齐防幻觉出口</div>
        <label class="sim-switch" :class="{ on: p1HonestRule }">
          <input type="checkbox" v-model="p1HonestRule" />
          <span>🛡️ 加上规矩：“遇到不确定或未查到的信息，必须老实标注待确认，禁止瞎编！”</span>
        </label>
      </div>

      <button type="button" class="prac-run-btn" @click="submitP1">
        🚀 运行模拟验收
      </button>

      <div v-if="p1Submitted" class="prac-result" :class="p1Eval.allPassed ? 'is-pass' : 'is-fail'">
        <div class="prac-result-head">
          {{ p1Eval.allPassed ? '🎉 恭喜通关！你已经亲手摸清了语言大脑的能力与边界！' : '🔧 还有几处没修好，看看下面 AI 露出的马脚：' }}
        </div>
        <pre class="sim-output-pre">{{ p1Eval.simulatedOutput }}</pre>
        <ul class="prac-check-list">
          <li v-for="c in p1Eval.checks" :key="c.label" :class="{ ok: c.ok }">
            <strong>{{ c.ok ? '✅' : '❌' }} {{ c.label }}：</strong>{{ c.tip }}
          </li>
        </ul>
      </div>
    </template>

    <!-- Practice 2: ch02-prompt-forge -->
    <template v-else-if="kind === 'ch02-prompt-forge'">
      <div class="prac-step-block">
        <div class="prac-step-title">
          从下面 7 张卡里点选你认为正确的积木（已选 {{ p2Selected.length }} 张，提示：小心混在里面的 3 张坑卡！）
        </div>
        <div class="prac-card-grid">
          <button
            v-for="card in p2Cards"
            :key="card.id"
            type="button"
            class="prac-pick-card"
            :class="{ selected: p2Selected.includes(card.id) }"
            @click="toggleCard(card.id)"
          >
            <div class="prac-pick-top">
              <span class="prac-pick-check">{{ p2Selected.includes(card.id) ? '已选 ✓' : '点击选用' }}</span>
            </div>
            <div class="prac-pick-text">{{ card.text }}</div>
          </button>
        </div>
      </div>

      <button type="button" class="prac-run-btn" :disabled="p2Selected.length === 0" @click="submitP2">
        🚀 喂给轻量慢模型测试验收
      </button>

      <div v-if="p2Submitted" class="prac-result" :class="p2Eval.allPassed ? 'is-pass' : 'is-fail'">
        <div class="prac-result-head">
          {{ p2Eval.allPassed ? '🎉 恭喜通关！你已经掌握了驯服慢模型的四色委托单！' : '🔧 慢模型输出还有漏洞，按下面诊断调整卡片再测一次：' }}
        </div>
        <pre class="sim-output-pre">{{ p2Eval.simulatedOutput }}</pre>
        <ul class="prac-check-list">
          <li v-for="c in p2Eval.checks" :key="c.label" :class="{ ok: c.ok }">
            <strong>{{ c.ok ? '✅' : '❌' }} {{ c.label }}：</strong>{{ c.tip }}
          </li>
        </ul>
      </div>
    </template>

    <!-- Dynamic Mission Workbench (Levels 3–12) -->
    <template v-else-if="dynMission && dynEval">
      <div class="prac-step-block">
        <div class="prac-step-title">
          {{ isKid ? dynMission.instructionKid : dynMission.instructionAdult }}（已选 {{ dynPicked.length }} 项）
        </div>
        <div class="prac-card-grid">
          <button
            v-for="card in dynMission.cards"
            :key="card.id"
            type="button"
            class="prac-pick-card"
            :class="{ selected: dynPicked.includes(card.id) }"
            @click="toggleDynCard(card.id)"
          >
            <div class="prac-pick-top">
              <span class="prac-pick-check">{{ dynPicked.includes(card.id) ? '已选 ✓' : '点击选用' }}</span>
            </div>
            <div class="prac-pick-text">{{ isKid && card.kidText ? card.kidText : card.text }}</div>
          </button>
        </div>
      </div>

      <button type="button" class="prac-run-btn" :disabled="dynPicked.length === 0" @click="submitDyn">
        {{ dynMission.runLabel }}
      </button>

      <div v-if="dynSubmitted" class="prac-result" :class="dynEval.allPassed ? 'is-pass' : 'is-fail'">
        <div class="prac-result-head">
          {{ dynEval.allPassed ? dynEval.passHead : '🔧 模拟验收发现隐患，看看下面 AI 露出的马脚并调整再测：' }}
        </div>
        <pre class="sim-output-pre">{{ dynEval.simulatedOutput }}</pre>
        <ul class="prac-check-list">
          <li v-for="c in dynEval.checks" :key="c.label" :class="{ ok: c.ok }">
            <strong>{{ c.ok ? '✅' : '❌' }} {{ c.label }}：</strong>{{ c.tip }}
          </li>
        </ul>
      </div>
    </template>
  </div>
</template>
