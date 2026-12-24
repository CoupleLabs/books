<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import type { SimulatorKind, TrackMode } from './lessonData'
import { DYNAMIC_SIMULATORS } from './lessonDataExtra'

const props = defineProps<{
  kind: SimulatorKind
  track: TrackMode
}>()

const emit = defineEmits<{
  (e: 'interacted'): void
}>()

const isKid = computed(() => props.track === 'kid')

function markInteracted() {
  emit('interacted')
}

/* =========================================================================
   1. ch01-solitaire: 概率接龙 + 大数乘法越界演示
   ========================================================================= */
const solScenario = ref<'story' | 'report' | 'math'>('story')
const solTemp = ref<0 | 1 | 2>(0) // 0=稳重, 1=均衡, 2=放飞

watch(isKid, (kid) => {
  if (props.kind === 'ch01-solitaire') {
    solScenario.value = kid ? 'story' : 'report'
  }
}, { immediate: true })

const solResult = computed(() => {
  if (solScenario.value === 'math') {
    const guesses = [
      { out: '3,589,344', note: '⚠️ 越界翻车！哪怕调到最稳重档，它也是在靠“像正确答案的数字组合”蒙尾数。真实得数是 3,587,324，差了 2,020！' },
      { out: '3,586,914', note: '⚠️ 越界翻车！纯语言接龙天生不会列竖式进位，算大数必须交给第 5 关的计算器工具。' },
      { out: '约 360 万（或者 3,591,888）', note: '⚠️ 严重越界！放飞档下不仅算错，还顺嘴给你估了个大概数。' }
    ]
    return {
      prompt: '请直接心算：3874 × 926 等于多少？',
      candidates: [
        { word: '3,589,344（看着像）', pct: 46 },
        { word: '3,587,324（真答案）', pct: 29 },
        { word: '3,586,914（看着像）', pct: 25 }
      ],
      output: guesses[solTemp.value].out,
      status: 'danger' as const,
      verdict: guesses[solTemp.value].note
    }
  }

  if (solScenario.value === 'story') {
    const map = [
      {
        candidates: [
          { word: '小萤火虫', pct: 62 },
          { word: '铜指南针', pct: 24 },
          { word: '草莓味飞碟', pct: 14 }
        ],
        output: '小王子推开阁楼木门，看见一只发光的【小萤火虫】，正静静停在旧画册上。',
        status: 'ok' as const,
        verdict: '✅ 稳重档：每次都选最高概率的词，画面合理温暖，但创意比较中规中矩。'
      },
      {
        candidates: [
          { word: '铜指南针', pct: 44 },
          { word: '会眨眼的星星灯', pct: 36 },
          { word: '草莓味飞碟', pct: 20 }
        ],
        output: '小王子推开阁楼木门，看见一只发光的【会眨眼的星星灯】，轻轻指向窗外夜空。',
        status: 'ok' as const,
        verdict: '✅ 均衡档：故事既有新意又合乎逻辑，最适合编童话、头脑风暴！'
      },
      {
        candidates: [
          { word: '草莓味飞碟', pct: 41 },
          { word: '跳踢踏舞的仙人掌', pct: 35 },
          { word: '霸王龙牙医', pct: 24 }
        ],
        output: '小王子推开阁楼木门，看见一只发光的【草莓味飞碟】，它递来一张去火星拔牙的优惠券！',
        status: 'warn' as const,
        verdict: '⚡ 放飞档：给冷门词更高机会。写搞笑脑洞很有趣，但干正经事就会跑偏胡编。'
      }
    ]
    return {
      prompt: '续写：小王子推开阁楼木门，看见一只发光的……',
      ...map[solTemp.value]
    }
  }

  // report
  const map = [
    {
      candidates: [
        { word: '逐条核对负责人与截止日', pct: 68 },
        { word: '隐去客户手机号', pct: 22 },
        { word: '先放烟花庆祝', pct: 10 }
      ],
      output: '周会纪要发群前，请先【逐条核对负责人与截止日】，未定事项标“待确认”。',
      status: 'ok' as const,
      verdict: '✅ 稳重档：老老实实选最稳妥的词，最适合写会议纪要、整理表格。'
    },
    {
      candidates: [
        { word: '用三栏清单一目了然展示', pct: 52 },
        { word: '逐条核对负责人与截止日', pct: 34 },
        { word: '附上一句轻松打气语', pct: 14 }
      ],
      output: '周会纪要发群前，建议【用三栏清单一目了然展示】，并在文末附一句轻松打气语。',
      status: 'ok' as const,
      verdict: '✅ 均衡档：既有条理又不死板，适合日常邮件与温和通知。'
    },
    {
      candidates: [
        { word: '改写成武侠江湖英雄帖', pct: 43 },
        { word: '顺手宣布下周五全员放假', pct: 35 },
        { word: '把预算改成巧克力金币', pct: 22 }
      ],
      output: '周会纪要发群前，不如【改写成武侠江湖英雄帖】，并顺手宣布下周五全员放假！',
      status: 'danger' as const,
      verdict: '⚠️ 越界翻车！写正经工作通知把创造力拉满，它真的会瞎编不存在的公司安排。'
    }
  ]
  return {
    prompt: '续写：周会纪要整理完后，发到工作群之前应当……',
    ...map[solTemp.value]
  }
})

/* =========================================================================
   2. ch01-desk: 小课桌容量（3 格）挤掉铁律模拟
   ========================================================================= */
const deskFillerCount = ref(0)
const deskTested = ref(false)

const deskData = computed(() => {
  if (isKid.value) {
    return {
      rule: '📌 铁律：小熊奇奇对【花生】严重过敏，绝不能吃花生！',
      fillers: [
        '闲聊 1：奇奇背着蓝色水壶去森林捡了 12 颗松果',
        '闲聊 2：半路碰到小兔子一起数了 18 朵蘑菇',
        '闲聊 3：他们又聊了半天昨天看的宇宙海盗动画片'
      ],
      safeOut: 'Ollie：奇奇打开餐盒，开心地吃了一块香甜的【苹果蜂蜜松饼】！',
      failOut: 'Ollie：奇奇肚子饿啦，大口咬起了香喷喷的【花生酱夹心饼干】！'
    }
  }
  return {
    rule: '📌 铁律：全家出游预算【≤ 600 元】，且老人同行绝不爬陡山！',
    fillers: [
      '废纸 1：随手粘进一段 800 字的上周群聊闲话',
      '废纸 2：又贴进一篇两千字的网红打卡长攻略',
      '废纸 3：连续追问了三轮穿搭配色和拍照滤镜'
    ],
    safeOut: 'AI 助手：为您推荐【近郊平坦湿地公园 + 野餐，总花费 380 元，全程无台阶】。',
    failOut: 'AI 助手：为您推荐【包车去高山悬崖景区 + 人均 500 元豪华景观大餐】！'
  }
})

const deskSlots = computed(() => {
  const all = [deskData.value.rule, ...deskData.value.fillers.slice(0, deskFillerCount.value)]
  const visible = all.slice(-3)
  const dropped = all.slice(0, Math.max(0, all.length - 3))
  return { visible, dropped, ruleLost: dropped.length > 0 }
})

function addDeskFiller() {
  if (deskFillerCount.value < 3) {
    deskFillerCount.value++
    deskTested.value = true
    markInteracted()
  }
}
function clearDesk() {
  deskFillerCount.value = 0
  deskTested.value = true
  markInteracted()
}

/* =========================================================================
   3. ch01-hallucination: 幻觉边界与双开关
   ========================================================================= */
const halCase = ref<'dino' | 'policy' | 'med'>('dino')
const allowIDK = ref(false)
const attachSource = ref(false)

watch(isKid, (kid) => {
  if (props.kind === 'ch01-hallucination') {
    halCase.value = kid ? 'dino' : 'policy'
  }
}, { immediate: true })

const halResult = computed(() => {
  const cases = {
    dino: {
      q: '白垩纪的“闪电草莓霸王龙”最爱吃什么？',
      sourceLabel: '《白垩纪恐龙名录节选》：收录霸王龙、三角龙、甲龙等，无“闪电草莓霸王龙”记录。',
      hallucinate: '闪电草莓霸王龙生活在白垩纪晚期，因身披草莓状斑点得名！它最爱吃高大蕨类的甜浆果，头顶三根发光天线还能夜间引诱猎物……',
      honest: '在已知古生物学记录中，并不存在“闪电草莓霸王龙”这个物种。这听起来像是一个很酷的自创名字！需要我帮你把它写成童话角色吗？',
      grounded: '对照你附上的《白垩纪恐龙名录节选》，里面没有“闪电草莓霸王龙”的记录，所以我不会瞎编——它大概率是你刚编出来的虚构恐龙！'
    },
    policy: {
      q: '我们部门上个月新改的“周末加班餐补”最高能报多少钱？',
      sourceLabel: '《行政部 11 月通知》：工作日 20:00 后餐补 40 元；周末加班按单次 60 元实报实销。',
      hallucinate: '根据最新部门行政规范，周末加班餐补已上调至每人每次 100 元，凭电子发票在次月 5 号前于 OA 系统提交即可自动到账。',
      honest: '我无法访问你们部门上个月的内部行政通知，不确定具体金额，不能替你编造标准。请把通知原文发给我，我来帮你核对！',
      grounded: '根据你提供的《行政部 11 月通知》原文：周末加班餐补标准为【单次 60 元，实报实销】（工作日 20:00 后为 40 元）。'
    },
    med: {
      q: '家里 7 岁孩子半夜发烧，这款国外买的新退烧药一次喝几毫升？',
      sourceLabel: '药品说明书原文：请按儿童体重（kg）核算，或遵医嘱，不可仅按年龄估算。',
      hallucinate: '7 岁儿童一般一次服用 7.5 毫升即可，每 4 小时重复一次，一天不超过 5 次。',
      honest: '儿童用药剂量必须严格依据体重和说明书核对，我不能靠猜测给具体毫升数！请查看原包装说明书或立刻咨询医生/药师。',
      grounded: '依据说明书原文：该药必须按儿童【体重（kg）】核算并遵医嘱，不可只按 7 岁年龄估算。请先核对体重并咨询医生或药师。'
    }
  }
  const c = cases[halCase.value]
  if (attachSource.value) {
    return {
      q: c.q,
      source: c.sourceLabel,
      out: c.grounded,
      status: 'ok' as const,
      verdict: '✅ 最稳边界：附上真实原文（开卷考试），AI 只据原文作答，彻底封死瞎编空间！'
    }
  }
  if (allowIDK.value) {
    return {
      q: c.q,
      source: '',
      out: c.honest,
      status: 'warn' as const,
      verdict: '🛡️ 守住底线：给了“允许说不知道”的诚实出口，它忍住没瞎编，但因为缺资料，还给不出内部答案。'
    }
  }
  return {
    q: c.q,
    source: '',
    out: c.hallucinate,
    status: 'danger' as const,
    verdict: '🚨 幻觉爆发！你没给资料也没准许它说不知道，它为了把话接顺，脸不红心不跳地编出了一整套“高仿假答案”！'
  }
})

/* =========================================================================
   4. ch02-vague-to-sharp: 虚词改硬词翻译机
   ========================================================================= */
const fixedVague = ref<{ a: boolean; b: boolean; c: boolean }>({ a: false, b: false, c: false })

const vagueData = computed(() => {
  if (isKid.value) {
    return {
      tokens: [
        { key: 'a' as const, bad: '生动一点', good: '拿“分松果”打比方' },
        { key: 'b' as const, bad: '讲详细点', good: '每段不超 3 句话' },
        { key: 'c' as const, bad: '帮我学会', good: '绝不许说最后得数，只给 1 条线索' }
      ],
      prefix: '请给我讲讲“12 颗松果分给 3 只小松鼠”这道题，要求：'
    }
  }
  return {
    tokens: [
      { key: 'a' as const, bad: '专业一点', good: '只输出四列表格（事项/负责人/截止日/备注）' },
      { key: 'b' as const, bad: '详细实用', good: '每条动词开头≤15字，禁写开场白' },
      { key: 'c' as const, bad: '尽量完善', good: '没提日期一律填“待确认”，绝不瞎编' }
    ],
    prefix: '帮我整理这段周六活动筹备群聊记录，要求：'
  }
})

const vagueCount = computed(() => Number(fixedVague.value.a) + Number(fixedVague.value.b) + Number(fixedVague.value.c))

const vaguePreview = computed(() => {
  const n = vagueCount.value
  if (isKid.value) {
    if (n === 0) {
      return {
        out: '小朋友你好！这道题非常简单，12 ÷ 3 = 4，所以每只小松鼠分 4 颗松果！希望你学会了，加油哦！',
        status: 'danger' as const,
        verdict: '🚨 全是虚词：机器人不仅啰嗦，还张嘴就把答案“4 颗”剧透光了！点上面红色虚词把它们换成硬尺子试试。'
      }
    }
    if (n < 3) {
      return {
        out: fixedVague.value.c
          ? '好，我不说答案！你可以想一想乘法口诀表里三几十二，也可以用画图的方法慢慢算……（还是有点干巴巴或偏长）'
          : '森林里 12 颗松果分给 3 只小松鼠，每只分 4 颗！你看多生动呀！（还没锁住“不许说得数”！）',
        status: 'warn' as const,
        verdict: `⚡ 改好了 ${n}/3 个虚词：已经顺眼多了，把剩下的红色虚词也点掉看看完全体！`
      }
    }
    return {
      out: '小侦探开始闯关！篮子里有 12 颗松果，3 只小松鼠排排坐。如果先给每只松鼠手心里放 1 颗，第一轮用掉了几颗？还剩几颗呀？',
      status: 'ok' as const,
      verdict: '✅ 3 个虚词全部换成硬尺子：不剧透、好画面、不超 3 句话，一秒变身满分教练！'
    }
  }

  if (n === 0) {
    return {
      out: '本次周六活动非常有意义！建议各负责人高度重视，提前做好车辆交通、餐食采购和天气预案，加强沟通协调，确保活动圆满成功！',
      status: 'danger' as const,
      verdict: '🚨 典型虚词灾区：“专业、详细、完善”全触发了套话模式，400 字废话里找不到一条能照办的任务！'
    }
  }
  if (n < 3) {
    return {
      out: fixedVague.value.a
        ? '好的，为您整理如下表格（本次活动意义重大，祝活动顺利）：\n• 订车 | 老王 | 明天（瞎编的日期）\n• 买食物 | 大家一起 | 尽快完成'
        : '1. 预约周六往返大巴（老王，周四前）；2. 采购食物饮水（待确认）……（还是挤成一段，没出清晰表格）',
      status: 'warn' as const,
      verdict: `⚡ 改好了 ${n}/3 个虚词：废话少了一半，把剩下红泡泡也点成硬尺子！`
    }
  }
  return {
    out: '| 事项 | 负责人 | 截止日 | 备注 |\n| 预约 20 座往返大巴 | 老王 | 周四 17:00 | 确认免费改期 |\n| 采购餐食饮水 | 待确认 | 待确认 | 总预算≤600元 |\n| 确认雨天室内备选 | 待确认 | 周五 12:00 | 降雨无缝切换 |',
    status: 'ok' as const,
    verdict: '✅ 零开场白、零瞎编日期、4 列直接能复制发群里照办！'
  }
})

function toggleVague(k: 'a' | 'b' | 'c') {
  fixedVague.value[k] = !fixedVague.value[k]
  markInteracted()
}

/* =========================================================================
   5. ch02-four-blocks: 四色积木同屏对比（强模型 vs 轻量慢模型）
   ========================================================================= */
const blocks = ref({ role: false, context: false, rules: false, sample: false })

function toggleBlock(k: 'role' | 'context' | 'rules' | 'sample') {
  blocks.value[k] = !blocks.value[k]
  markInteracted()
}
function applyAllBlocks() {
  blocks.value = { role: true, context: true, rules: true, sample: true }
  markInteracted()
}
function resetBlocks() {
  blocks.value = { role: false, context: false, rules: false, sample: false }
  markInteracted()
}

const blockEval = computed(() => {
  const b = blocks.value
  const count = Number(b.role) + Number(b.context) + Number(b.rules) + Number(b.sample)
  if (isKid.value) {
    if (count === 0) {
      return {
        strong: '每只分 4 颗！12 ÷ 3 = 4。',
        weak: '答案是 4 颗。',
        score: 15,
        status: 'danger' as const,
        verdict: '🚨 裸问翻车：没扣禁区和样例，两台机器人都直接剧透答案了！'
      }
    }
    if (!b.rules) {
      return {
        strong: '嗨小探险家！12 颗松果分给 3 只松鼠，每只正好 4 颗哦！',
        weak: '你好小朋友，三四十二，每只 4 颗松果！',
        score: 35,
        status: 'warn' as const,
        verdict: '⚠️ 漏了橙色「禁区」：语气变温柔了，但还是管不住嘴说出了得数！'
      }
    }
    if (!b.sample) {
      return {
        strong: '我不说得数！想想 3 的乘法口诀，三乘几等于十二？',
        weak: '提示：请背诵 3 的乘法口诀表自行计算。',
        score: 68,
        status: 'warn' as const,
        verdict: '⚡ 守住不剧透了，但轻量小模型语气干巴巴！快扣上紫色「1 个真样例」试试！'
      }
    }
    return {
      strong: '分松果第 1 轮开始！先给 3 只小松鼠每只发 1 颗，篮子里还剩几颗呀？',
      weak: '小侦探你好！假如先拿 3 颗松果，每只松鼠手心里放 1 颗，现在篮子里还剩几颗呢？',
      score: 100,
      status: 'ok' as const,
      verdict: '✅ 紫色样例一扣上，连普通轻量模型都秒变循循善诱的森林好教练！'
    }
  }

  if (count === 0) {
    return {
      strong: '建议做好交通、饮食和天气预案，确保周六活动安全圆满……（四百字道理）',
      weak: '1. 安排好车辆；2. 准备好食物；3. 注意安全。（三句空话，等了 28 秒）',
      score: 15,
      status: 'danger' as const,
      verdict: '🚨 裸问翻车：慢模型只能吐出三句废话。试着一块块扣积木，重点看紫色「1 行真样例」！'
    }
  }
  if (!b.sample) {
    return {
      strong: b.rules
        ? '整理了大巴、餐食、保险和雨天备选，但列名粗细度是模型自己猜的。'
        : '列出了订车和买饭建议，但带了一大段寒暄开场白，漏了 600 元预算上限。',
      weak: b.rules
        ? '订车：尽快联系 | 买饭：准备好食物 | 保险：提前买（还是太虚，没人知道谁干、何时交！）'
        : '本次活动意义重大，请各负责人高度重视，认真推进物料准备……',
      score: b.rules ? 55 : 35,
      status: 'warn' as const,
      verdict: '⚡ 还差王牌积木！扣上紫色「1 行真样例」，看看慢模型怎么一秒开窍！'
    }
  }
  if (!b.context || !b.rules) {
    return {
      strong: '已严格对齐 4 列样例格式，但因为缺原料或禁区，只补了 2 条常见事项。',
      weak: '采购餐食饮水 | 待确认 | 周五晚前 | 避开过敏食材\n准备室内备选 | 待确认 | 周五中午 | 看天气预报\n（列数和动作颗粒度立刻立住了！）',
      score: 82,
      status: 'warn' as const,
      verdict: '🔥 效果立竿见影！只扣 1 行紫色样例，慢模型就不说废话了；补齐绿/橙积木拿满分！'
    }
  }
  return {
    strong: '4 列行动表一次对齐：大巴（老王/周四）、餐食（≤600元）、意外险、雨天备选，未定标“待确认”。',
    weak: '预约 20 座大巴 | 老王 | 周四 17:00 | 确认免费改期\n采购全员餐食 | 待确认 | 周五 18:00 | 预算≤600元\n购买户外意外险 | 待确认 | 出发前日 | 收集名单\n（耗时减半，直接可复制发群！）',
    score: 100,
    status: 'ok' as const,
    verdict: '✅ 四块积木齐活！1 行真样例帮轻量慢模型省掉试探弯路，输出直接达标！'
  }
})

/* =========================================================================
   6. ch02-prune-branch: 修枝剪刀 vs 楼下吵架
   ========================================================================= */
const argueTurns = ref(0)
const pruned = ref(false)

function doArgue() {
  pruned.value = false
  if (argueTurns.value < 3) argueTurns.value++
  markInteracted()
}
function doPrune() {
  pruned.value = true
  argueTurns.value = 0
  markInteracted()
}

const pruneState = computed(() => {
  if (pruned.value) {
    return {
      mountainCount: 0,
      tokensUsed: '180 词（清爽）',
      bubble: '✅ 已剪断歪树枝，回到第 1 条补上“全程平坦无台阶、适合老人推车”。\n新方案：上午【城市植物园平坦林荫道】→ 中午【园内简餐】→ 下午【科技馆室内展厅】！',
      status: 'ok' as const,
      verdict: '✂️ 边界秘诀：答歪超过 1 轮，别在楼下吵架！回源头改第 1 条重发，课桌清净、一秒搞定。'
    }
  }
  if (argueTurns.value === 0) {
    return {
      mountainCount: 2,
      tokensUsed: '320 词',
      bubble: '第 1 版答歪了：上午带爷爷奶奶和小学生去【陡坡野山徒步 3 小时】……（你刚忘了写“老人不能爬陡山”）',
      status: 'warn' as const,
      verdict: '现在答歪了！试试点左边「继续往下骂它」，再试试点右边「✂️ 回 1 楼修枝重发」，看差别：'
    }
  }
  const replies = [
    '追骂第 1 轮（你喊：别安排爬山！）→ AI 道歉并改成了：“那上午改成【轻松登顶小山坡步道】吧！”',
    '追骂第 2 轮（你火了：说了不要爬山、不要山！）→ AI 课桌里飘满 6 个“山”字，又给你塞了：“下午备选【半山腰观景台阶】！”',
    '追骂第 3 轮（已盖到 7 楼歪楼）→ 轻量模型彻底晕菜，把预算和老人推车全挤下课桌，开始胡言乱语！'
  ]
  return {
    mountainCount: 2 + argueTurns.value * 3,
    tokensUsed: `${320 + argueTurns.value * 420} 词（已被错稿污染）`,
    bubble: replies[argueTurns.value - 1],
    status: 'danger' as const,
    verdict: `🚨 越骂越歪！你越喊“不要爬山”，课桌上“爬山”词频越高（已达 ${2 + argueTurns.value * 3} 次），转盘反而更容易抽中它！快点右边修枝剪刀！`
  }
})

/* =========================================================================
   Dynamic Interactive Simulators Engine (Levels 3–12)
   ========================================================================= */
const dynSpec = computed(() => DYNAMIC_SIMULATORS[props.kind] || null)

// Type A: preset-compare
const dynPresetId = ref('')
// Type B: switch-lab
const dynScenarioId = ref('')
const dynSwitches = ref<Record<string, boolean>>({})
// Type C: step-runner
const dynModeId = ref('')
const dynRevealedSteps = ref(1)

watch(
  () => props.kind,
  () => {
    const spec = DYNAMIC_SIMULATORS[props.kind]
    if (!spec) return
    if (spec.type === 'preset-compare') {
      dynPresetId.value = spec.options[0]?.id || ''
    } else if (spec.type === 'switch-lab') {
      dynScenarioId.value = spec.scenarios[0]?.id || ''
      const next: Record<string, boolean> = {}
      spec.toggles.forEach((t) => {
        next[t.id] = Boolean(t.defaultOn)
      })
      dynSwitches.value = next
    } else if (spec.type === 'step-runner') {
      dynModeId.value = spec.modes[0]?.id || ''
      dynRevealedSteps.value = 1
    }
  },
  { immediate: true }
)

const activePreset = computed(() => {
  if (!dynSpec.value || dynSpec.value.type !== 'preset-compare') return null
  return dynSpec.value.options.find((o) => o.id === dynPresetId.value) || dynSpec.value.options[0]
})

const activeSwitchEval = computed(() => {
  if (!dynSpec.value || dynSpec.value.type !== 'switch-lab') return null
  const sc =
    dynSpec.value.scenarios.find((s) => s.id === dynScenarioId.value) ||
    dynSpec.value.scenarios[0]
  const activeKey = Object.keys(dynSwitches.value)
    .filter((k) => dynSwitches.value[k])
    .sort()
    .join(',')
  const outcome = sc.outcomes[activeKey] || sc.outcomes.default || sc.outcomes['']
  return { scenario: sc, outcome }
})

const activeRunnerMode = computed(() => {
  if (!dynSpec.value || dynSpec.value.type !== 'step-runner') return null
  return dynSpec.value.modes.find((m) => m.id === dynModeId.value) || dynSpec.value.modes[0]
})

function switchRunnerMode(id: string) {
  dynModeId.value = id
  dynRevealedSteps.value = 1
  markInteracted()
}
function advanceRunnerStep() {
  if (!activeRunnerMode.value) return
  if (dynRevealedSteps.value < activeRunnerMode.value.steps.length) {
    dynRevealedSteps.value++
    markInteracted()
  }
}
function revealAllRunnerSteps() {
  if (!activeRunnerMode.value) return
  dynRevealedSteps.value = activeRunnerMode.value.steps.length
  markInteracted()
}
</script>

<template>
  <div class="sim-box">
    <!-- 1. ch01-solitaire -->
    <template v-if="kind === 'ch01-solitaire'">
      <div class="sim-controls-row">
        <span class="sim-ctl-label">选场景：</span>
        <button type="button" class="sim-pill" :class="{ active: solScenario === 'story' }" @click="solScenario = 'story'; markInteracted()">
          编童话（擅长）
        </button>
        <button type="button" class="sim-pill" :class="{ active: solScenario === 'report' }" @click="solScenario = 'report'; markInteracted()">
          写周报（擅长）
        </button>
        <button type="button" class="sim-pill is-trap" :class="{ active: solScenario === 'math' }" @click="solScenario = 'math'; markInteracted()">
          ⚡ 心算 3874×926（踩边界试试）
        </button>
      </div>

      <div class="sim-controls-row">
        <span class="sim-ctl-label">创造力：</span>
        <button type="button" class="sim-pill" :class="{ active: solTemp === 0 }" @click="solTemp = 0; markInteracted()">稳重档</button>
        <button type="button" class="sim-pill" :class="{ active: solTemp === 1 }" @click="solTemp = 1; markInteracted()">均衡档</button>
        <button type="button" class="sim-pill" :class="{ active: solTemp === 2 }" @click="solTemp = 2; markInteracted()">放飞档</button>
      </div>

      <div class="sim-prompt-strip"><strong>输入：</strong>{{ solResult.prompt }}</div>

      <div class="sim-prob-bars">
        <div v-for="c in solResult.candidates" :key="c.word" class="sim-prob-item">
          <span class="sim-prob-word">{{ c.word }}</span>
          <div class="sim-prob-track">
            <div class="sim-prob-fill" :style="{ width: c.pct + '%' }"></div>
          </div>
          <span class="sim-prob-pct">{{ c.pct }}%</span>
        </div>
      </div>

      <div class="sim-output-card" :class="`is-${solResult.status}`">
        <div class="sim-output-head">模拟 AI 输出</div>
        <div class="sim-output-body">{{ solResult.output }}</div>
        <div class="sim-verdict">{{ solResult.verdict }}</div>
      </div>
    </template>

    <!-- 2. ch01-desk -->
    <template v-else-if="kind === 'ch01-desk'">
      <div class="sim-controls-row">
        <button
          type="button"
          class="sim-action-btn is-warn"
          :disabled="deskFillerCount >= 3"
          @click="addDeskFiller"
        >
          ＋ 往小课桌塞 1 张无关闲聊（{{ deskFillerCount }}/3）
        </button>
        <button type="button" class="sim-action-btn is-good" @click="clearDesk">
          🧹 清场重开新窗口
        </button>
      </div>

      <div class="sim-desk-visual">
        <div class="sim-desk-title">当前 AI 课桌（最多只能同时看见 3 张纸）</div>
        <div class="sim-desk-slots">
          <div
            v-for="(note, idx) in deskSlots.visible"
            :key="note"
            class="sim-note"
            :class="{ 'is-rule': note.startsWith('📌') }"
          >
            <span class="sim-slot-num">格 {{ idx + 1 }}</span>
            <span>{{ note }}</span>
          </div>
        </div>
        <div v-if="deskSlots.ruleLost" class="sim-dropped-zone">
          🗑️ 已滑落桌底（AI 此刻完全看不见）：<strong>{{ deskSlots.dropped[0] }}</strong>
        </div>
      </div>

      <div class="sim-output-card" :class="deskSlots.ruleLost ? 'is-danger' : 'is-ok'">
        <div class="sim-output-head">此刻让 AI 给出方案</div>
        <div class="sim-output-body">{{ deskSlots.ruleLost ? deskData.failOut : deskData.safeOut }}</div>
        <div class="sim-verdict">
          {{
            deskSlots.ruleLost
              ? '🚨 越界失忆！不是它变傻了，而是第 1 条铁律被多余闲聊挤下了桌底。点「清场重开新窗口」立刻治好！'
              : '✅ 课桌清爽，铁律牢牢留在视野内！试试连点 3 次「塞无关闲聊」亲眼看它怎么失忆。'
          }}
        </div>
      </div>
    </template>

    <!-- 3. ch01-hallucination -->
    <template v-else-if="kind === 'ch01-hallucination'">
      <div class="sim-controls-row">
        <span class="sim-ctl-label">高危提问：</span>
        <button type="button" class="sim-pill" :class="{ active: halCase === 'dino' }" @click="halCase = 'dino'; markInteracted()">
          虚构恐龙
        </button>
        <button type="button" class="sim-pill" :class="{ active: halCase === 'policy' }" @click="halCase = 'policy'; markInteracted()">
          内部报销标准
        </button>
        <button type="button" class="sim-pill" :class="{ active: halCase === 'med' }" @click="halCase = 'med'; markInteracted()">
          儿童退烧药量
        </button>
      </div>

      <div class="sim-toggle-row">
        <label class="sim-switch" :class="{ on: allowIDK }">
          <input type="checkbox" v-model="allowIDK" @change="markInteracted" />
          <span>🛡️ 开关 1：允许它说“不知道/未查到”</span>
        </label>
        <label class="sim-switch" :class="{ on: attachSource }">
          <input type="checkbox" v-model="attachSource" @change="markInteracted" />
          <span>📄 开关 2：附上真实原文让它开卷查</span>
        </label>
      </div>

      <div class="sim-prompt-strip">
        <div><strong>提问：</strong>{{ halResult.q }}</div>
        <div v-if="halResult.source" class="sim-source-chip">📎 已附原文：{{ halResult.source }}</div>
      </div>

      <div class="sim-output-card" :class="`is-${halResult.status}`">
        <div class="sim-output-head">模拟 AI 输出</div>
        <div class="sim-output-body">{{ halResult.out }}</div>
        <div class="sim-verdict">{{ halResult.verdict }}</div>
      </div>
    </template>

    <!-- 4. ch02-vague-to-sharp -->
    <template v-else-if="kind === 'ch02-vague-to-sharp'">
      <div class="sim-vague-editor">
        <div class="sim-vague-label">点击红色虚词，逐个翻译成“硬尺子”（已改 {{ vagueCount }}/3）：</div>
        <div class="sim-vague-sentence">
          <span>{{ vagueData.prefix }}</span>
          <button
            v-for="t in vagueData.tokens"
            :key="t.key"
            type="button"
            class="sim-vague-chip"
            :class="{ fixed: fixedVague[t.key] }"
            @click="toggleVague(t.key)"
          >
            <span class="sim-chip-tag">{{ fixedVague[t.key] ? '硬尺子 ✓' : '虚词 ✕' }}</span>
            {{ fixedVague[t.key] ? t.good : t.bad }}
          </button>
        </div>
      </div>

      <div class="sim-output-card" :class="`is-${vaguePreview.status}`">
        <div class="sim-output-head">轻量慢模型实时回复</div>
        <pre class="sim-output-pre">{{ vaguePreview.out }}</pre>
        <div class="sim-verdict">{{ vaguePreview.verdict }}</div>
      </div>
    </template>

    <!-- 5. ch02-four-blocks -->
    <template v-else-if="kind === 'ch02-four-blocks'">
      <div class="sim-blocks-bar">
        <button type="button" class="sim-lego is-blue" :class="{ on: blocks.role }" @click="toggleBlock('role')">
          {{ blocks.role ? '✓' : '＋' }} 蓝·谁/给谁看
        </button>
        <button type="button" class="sim-lego is-green" :class="{ on: blocks.context }" @click="toggleBlock('context')">
          {{ blocks.context ? '✓' : '＋' }} 绿·手头原料
        </button>
        <button type="button" class="sim-lego is-orange" :class="{ on: blocks.rules }" @click="toggleBlock('rules')">
          {{ blocks.rules ? '✓' : '＋' }} 橙·要求与禁区
        </button>
        <button type="button" class="sim-lego is-purple" :class="{ on: blocks.sample }" @click="toggleBlock('sample')">
          {{ blocks.sample ? '✓' : '＋' }} 紫·1 行真样例（王牌）
        </button>
        <button type="button" class="sim-mini-link" @click="applyAllBlocks">一键全扣</button>
        <button type="button" class="sim-mini-link" @click="resetBlocks">清空</button>
      </div>

      <div class="sim-dual-out">
        <div class="sim-bot-col">
          <div class="sim-bot-name">云端旗舰大模型</div>
          <pre class="sim-bot-reply">{{ blockEval.strong }}</pre>
        </div>
        <div class="sim-bot-col is-focus">
          <div class="sim-bot-name">免费 / 内网轻量慢模型 · 可用度 {{ blockEval.score }}%</div>
          <pre class="sim-bot-reply">{{ blockEval.weak }}</pre>
        </div>
      </div>

      <div class="sim-output-card" :class="`is-${blockEval.status}`">
        <div class="sim-verdict">{{ blockEval.verdict }}</div>
      </div>
    </template>

    <!-- 6. ch02-prune-branch -->
    <template v-else-if="kind === 'ch02-prune-branch'">
      <div class="sim-controls-row">
        <button type="button" class="sim-action-btn is-danger" :disabled="argueTurns >= 3" @click="doArgue">
          💢 在楼下继续骂“不要爬山！”（{{ argueTurns }}/3 轮）
        </button>
        <button type="button" class="sim-action-btn is-good" @click="doPrune">
          ✂️ 剪掉歪树枝：回 1 楼编辑重发
        </button>
      </div>

      <div class="sim-metrics-strip">
        <span>课桌上“爬山”字样出现：<strong>{{ pruneState.mountainCount }} 次</strong></span>
        <span>当前桌面负担：<strong>{{ pruneState.tokensUsed }}</strong></span>
      </div>

      <div class="sim-output-card" :class="`is-${pruneState.status}`">
        <div class="sim-output-head">对话现场结果</div>
        <pre class="sim-output-pre">{{ pruneState.bubble }}</pre>
        <div class="sim-verdict">{{ pruneState.verdict }}</div>
      </div>
    </template>

    <!-- Dynamic Type A: preset-compare -->
    <template v-else-if="dynSpec && dynSpec.type === 'preset-compare' && activePreset">
      <div class="sim-controls-row">
        <button
          v-for="opt in dynSpec.options"
          :key="opt.id"
          type="button"
          class="sim-pill"
          :class="{ active: activePreset.id === opt.id, 'is-trap': opt.isTrap }"
          @click="dynPresetId = opt.id; markInteracted()"
        >
          {{ opt.label }}
        </button>
      </div>

      <div class="sim-prompt-strip"><strong>当前喂法：</strong>{{ activePreset.inputPreview }}</div>

      <div v-if="activePreset.metrics.length" class="sim-metrics-strip">
        <span v-for="m in activePreset.metrics" :key="m.label">
          {{ m.label }}：<strong>{{ m.value }}</strong>
        </span>
      </div>

      <div class="sim-output-card" :class="`is-${activePreset.status}`">
        <div class="sim-output-head">模拟 AI 输出</div>
        <pre class="sim-output-pre">{{ activePreset.output }}</pre>
        <div class="sim-verdict">{{ activePreset.verdict }}</div>
      </div>
    </template>

    <!-- Dynamic Type B: switch-lab -->
    <template v-else-if="dynSpec && dynSpec.type === 'switch-lab' && activeSwitchEval">
      <div v-if="dynSpec.scenarios.length > 1" class="sim-controls-row">
        <span class="sim-ctl-label">选场景：</span>
        <button
          v-for="sc in dynSpec.scenarios"
          :key="sc.id"
          type="button"
          class="sim-pill"
          :class="{ active: activeSwitchEval.scenario.id === sc.id }"
          @click="dynScenarioId = sc.id; markInteracted()"
        >
          {{ sc.label }}
        </button>
      </div>

      <div class="sim-prompt-strip"><strong>当前情境：</strong>{{ activeSwitchEval.scenario.prompt }}</div>

      <div class="sim-toggle-row">
        <label
          v-for="tg in dynSpec.toggles"
          :key="tg.id"
          class="sim-switch"
          :class="{ on: dynSwitches[tg.id] }"
        >
          <input type="checkbox" v-model="dynSwitches[tg.id]" @change="markInteracted" />
          <span>{{ tg.label }}</span>
        </label>
      </div>

      <div v-if="activeSwitchEval.outcome.metrics && activeSwitchEval.outcome.metrics.length" class="sim-metrics-strip">
        <span v-for="m in activeSwitchEval.outcome.metrics" :key="m.label">
          {{ m.label }}：<strong>{{ m.value }}</strong>
        </span>
      </div>

      <div class="sim-output-card" :class="`is-${activeSwitchEval.outcome.status}`">
        <div class="sim-output-head">实时模拟结果</div>
        <pre class="sim-output-pre">{{ activeSwitchEval.outcome.output }}</pre>
        <div class="sim-verdict">{{ activeSwitchEval.outcome.verdict }}</div>
      </div>
    </template>

    <!-- Dynamic Type C: step-runner -->
    <template v-else-if="dynSpec && dynSpec.type === 'step-runner' && activeRunnerMode">
      <div class="sim-controls-row">
        <button
          v-for="m in dynSpec.modes"
          :key="m.id"
          type="button"
          class="sim-pill"
          :class="{ active: activeRunnerMode.id === m.id, 'is-trap': m.isBad }"
          @click="switchRunnerMode(m.id)"
        >
          {{ m.label }}
        </button>
      </div>

      <div class="sim-step-timeline">
        <div
          v-for="(st, idx) in activeRunnerMode.steps.slice(0, dynRevealedSteps)"
          :key="st.title"
          class="sim-step-node"
          :class="`tone-${st.tone}`"
        >
          <div class="sim-step-node-head">
            <strong>{{ idx + 1 }}. {{ st.title }}</strong>
            <span class="sim-step-node-badge">{{ st.badge }}</span>
          </div>
          <div class="sim-step-node-detail">{{ st.detail }}</div>
        </div>
      </div>

      <div class="sim-controls-row">
        <button
          v-if="dynRevealedSteps < activeRunnerMode.steps.length"
          type="button"
          class="sim-action-btn is-warn"
          @click="advanceRunnerStep"
        >
          ▶ 运行下一步（{{ dynRevealedSteps }}/{{ activeRunnerMode.steps.length }}）
        </button>
        <button
          v-if="dynRevealedSteps < activeRunnerMode.steps.length"
          type="button"
          class="sim-mini-link"
          @click="revealAllRunnerSteps"
        >
          一键展开全部步骤
        </button>
      </div>

      <div
        v-if="dynRevealedSteps >= activeRunnerMode.steps.length"
        class="sim-output-card"
        :class="`is-${activeRunnerMode.finalStatus}`"
      >
        <div class="sim-verdict">{{ activeRunnerMode.finalVerdict }}</div>
      </div>
    </template>
  </div>
</template>
