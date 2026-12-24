<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { withBase } from 'vitepress'
import heroImg from '../../../ai-family-handbook/resources/illustrations/ch00-hero-family.jpg'

const emit = defineEmits<{
  (e: 'pick-track', track: 'all' | 'kid' | 'designer'): void
  (e: 'pick-mode', mode: 'lab' | 'book'): void
}>()

const passedMap = ref<Record<string, boolean>>({})

const passedCount = computed(() => {
  return Object.keys(passedMap.value).filter((k) => passedMap.value[k]).length
})

onMounted(() => {
  if (typeof localStorage === 'undefined') return
  try {
    const raw = localStorage.getItem('family_microcourse_progress_v1')
    if (raw) {
      const parsed = JSON.parse(raw)
      if (parsed && parsed.passed) passedMap.value = parsed.passed
    }
  } catch {
    // ignore
  }
})

const islands = [
  {
    id: 'i1',
    name: '第一岛 · 唤醒大脑与感官（第 1～3 关）',
    items: [
      { num: '序', title: '欢迎来到 AI 游乐园', sub: '一家三口与 Ollie 登场，3 道直觉题热身出发', color: 'cream', link: '/chapters/00-preface.html', lab: false, pathKey: '' },
      { num: '01', title: '语言大脑与小课桌', sub: 'LLM 基础：概率接龙、小课桌记忆与幻觉边界模拟', color: 'blue', link: '/chapters/01-ai-basics.html', lab: true, pathKey: 'chapters/01-ai-basics.md' },
      { num: '02', title: '四色积木委托单', sub: 'Prompt：虚词翻译、1 行样例模拟与修枝剪刀验收', color: 'yellow', link: '/chapters/02-prompt.html', lab: true, pathKey: 'chapters/02-prompt.md' },
      { num: '03', title: '多模态眼睛与耳朵', sub: 'Multimodal：视觉切块、一裁二问与四角隐私安检', color: 'cyan', link: '/chapters/03-multimodal.html', lab: true, pathKey: 'chapters/03-multimodal.md' }
    ]
  },
  {
    id: 'i2',
    name: '第二岛 · 外挂记忆与手脚（第 4～5 关）',
    items: [
      { num: '04', title: '开卷资料柜与记忆分层', sub: 'RAG & Memory：三明治短卡、清废稿与三层记忆模拟', color: 'green', link: '/chapters/04-rag-memory.html', lab: true, pathKey: 'chapters/04-rag-memory.md' },
      { num: '05', title: '工具调用与 MCP 插座', sub: 'Tool Use & MCP：借计算器算准、最小权限与红锁模拟', color: 'orange', link: '/chapters/05-tool-use-mcp.html', lab: true, pathKey: 'chapters/05-tool-use-mcp.md' }
    ]
  },
  {
    id: 'i3',
    name: '第三岛 · 工序、经验与标尺（第 6～8 关）',
    items: [
      { num: '06', title: '单工位清爽流水线', sub: 'Workflow：拆单工位、10 秒把关口与干净交接盒', color: 'orange', link: '/chapters/06-workflow.html', lab: true, pathKey: 'chapters/06-workflow.md' },
      { num: '07', title: '即插即用技能卡带', sub: 'Skills：工具 vs 手艺辨析、按需拆壳与贴补丁养卡', color: 'purple', link: '/chapters/07-skills.html', lab: true, pathKey: 'chapters/07-skills.md' },
      { num: '08', title: '黄金评测与护栏门禁', sub: 'Eval & Guardrails：告别凭感觉、客观尺与一票否决', color: 'red', link: '/chapters/08-eval-guardrails.html', lab: true, pathKey: 'chapters/08-eval-guardrails.md' }
    ]
  },
  {
    id: 'i4',
    name: '第四岛 · 自主闭环与伙伴协作（第 9～12 关）',
    items: [
      { num: '09', title: '会改错的导航小车', sub: 'Agent Loop：ReAct 闭环、双刹车与防假圣旨注入', color: 'coral', link: '/chapters/09-loop.html', lab: true, pathKey: 'chapters/09-loop.md' },
      { num: '10', title: '沙盒小导演造真作品', sub: 'Coding Agent：三层建材、MVP 三步与三句报修法', color: 'teal', link: '/chapters/10-coding-agent.html', lab: true, pathKey: 'chapters/10-coding-agent.md' },
      { num: '11', title: '写审分离多智能体', sub: 'Multi-Agent：打破自评盲区、空白窗挑刺与人类拍板', color: 'pink', link: '/chapters/11-multi-agent.html', lab: true, pathKey: 'chapters/11-multi-agent.md' },
      { num: '12', title: '终局总装专属搭档', sub: 'Personal Agent：四岛合体、透明断舍离与三卡毕业考', color: 'gold', link: '/chapters/12-personal-agent.html', lab: true, pathKey: 'chapters/12-personal-agent.md' }
    ]
  }
]
</script>

<template>
  <div class="cartoon-home">
    <!-- Hero Storybook Cover Card -->
    <section class="ch-hero">
      <div class="ch-hero-copy">
        <div class="ch-sticker-tag">家庭互动绘本科普书</div>
        <h1 class="ch-hero-title">AI 游乐园</h1>
        <p class="ch-hero-sub">
          跟着小王子、妈妈、爸爸和智能小机器人 Ollie，像搭积木、转转盘、插游戏卡带一样，从第一次对话一路玩到亲手拼出自家的智能小搭档。
        </p>

        <div class="ch-role-row">
          <a
            :href="withBase('/chapters/01-ai-basics.html')"
            class="ch-toy-btn is-yellow"
            @click="emit('pick-mode', 'lab')"
          >
            ⚡ 3 分钟直接开玩：第 1 关分块微课实操
          </a>
          <a
            :href="withBase('/chapters/01-ai-basics.html')"
            class="ch-toy-btn is-green"
            @click="emit('pick-track', 'kid'); emit('pick-mode', 'lab')"
          >
            少年探险版
          </a>
          <a
            :href="withBase('/chapters/01-ai-basics.html')"
            class="ch-toy-btn is-purple"
            @click="emit('pick-track', 'designer'); emit('pick-mode', 'lab')"
          >
            成人实战版
          </a>
        </div>
      </div>

      <div class="ch-hero-frame">
        <img :src="heroImg" alt="小王子、妈妈、爸爸与小机器人 Ollie 在书桌前一起拼装闯关地图" />
      </div>
    </section>

    <!-- 4 Recurring Family Cast Cards -->
    <section class="ch-cast-strip">
      <div class="ch-cast-card">
        <div class="ch-avatar is-boy">
          <svg viewBox="0 0 64 64" width="48" height="48" aria-hidden="true">
            <circle cx="32" cy="32" r="29" fill="#FFE0B2" stroke="#2D2620" stroke-width="3"/>
            <polygon points="22,13 26,6 32,11 38,6 42,13" fill="#FFE066" stroke="#2D2620" stroke-width="2" stroke-linejoin="round"/>
            <path d="M13 29 C13 15, 51 15, 51 29 C43 23, 21 23, 13 29 Z" fill="#3E2723" stroke="#2D2620" stroke-width="2.5"/>
            <circle cx="24" cy="35" r="3" fill="#2D2620"/>
            <circle cx="40" cy="35" r="3" fill="#2D2620"/>
            <path d="M26 45 Q32 50 38 45" fill="none" stroke="#D84315" stroke-width="3" stroke-linecap="round"/>
          </svg>
        </div>
        <div>
          <strong>小王子</strong>
          <p>好奇心满满的小学生探险家，口袋里揣着小放大镜，最爱考倒机器人抓瞎编尾巴，自己当小导演做太空算术与恐龙翻翻卡游戏。</p>
        </div>
      </div>

      <div class="ch-cast-card">
        <div class="ch-avatar is-mom">
          <svg viewBox="0 0 64 64" width="48" height="48" aria-hidden="true">
            <circle cx="32" cy="32" r="29" fill="#D7F3EE" stroke="#2D2620" stroke-width="3"/>
            <path d="M13 38 C11 15, 53 15, 51 38 C49 24, 15 24, 13 38 Z" fill="#2D2620"/>
            <circle cx="24" cy="33" r="2.8" fill="#2D2620"/>
            <circle cx="40" cy="33" r="2.8" fill="#2D2620"/>
            <path d="M27 43 Q32 47 37 43" fill="none" stroke="#0F766E" stroke-width="2.8" stroke-linecap="round"/>
          </svg>
        </div>
        <div>
          <strong>妈妈</strong>
          <p>偏爱创意与审美，手边总带着一本速写本，擅长把零散想法理顺成好懂的清单、表格与可视化方案，也能把轻量慢模型调教得服服帖帖。</p>
        </div>
      </div>

      <div class="ch-cast-card">
        <div class="ch-avatar is-dad">
          <svg viewBox="0 0 64 64" width="48" height="48" aria-hidden="true">
            <circle cx="32" cy="32" r="29" fill="#EBF3C8" stroke="#2D2620" stroke-width="3"/>
            <path d="M14 26 C15 13, 49 13, 50 26 C42 20, 22 20, 14 26 Z" fill="#2D2620"/>
            <circle cx="23" cy="33" r="6.2" fill="#FFFFFF" stroke="#2D2620" stroke-width="2.4"/>
            <circle cx="41" cy="33" r="6.2" fill="#FFFFFF" stroke="#2D2620" stroke-width="2.4"/>
            <line x1="29.2" y1="33" x2="34.8" y2="33" stroke="#2D2620" stroke-width="2.4"/>
            <circle cx="23" cy="33" r="2.3" fill="#2D2620"/>
            <circle cx="41" cy="33" r="2.3" fill="#2D2620"/>
            <path d="M26 45 Q32 49 38 45" fill="none" stroke="#556B2F" stroke-width="2.8" stroke-linecap="round"/>
          </svg>
        </div>
        <div>
          <strong>爸爸</strong>
          <p>家里的技术后援与安全官，帮小王子圈好电脑空白沙盒文件夹、系紧三圈刹车片，周末还蒙着眼睛在客厅扮迷宫寻宝车。</p>
        </div>
      </div>

      <div class="ch-cast-card">
        <div class="ch-avatar is-bot">
          <svg viewBox="0 0 64 64" width="48" height="48" aria-hidden="true">
            <line x1="32" y1="5" x2="32" y2="14" stroke="#2D2620" stroke-width="3"/>
            <circle cx="32" cy="5.5" r="4.8" fill="#FFE066" stroke="#2D2620" stroke-width="2.5"/>
            <rect x="12" y="15" width="40" height="36" rx="16" fill="#FFFFFF" stroke="#2D2620" stroke-width="3"/>
            <rect x="18" y="23" width="28" height="16" rx="7" fill="#1E293B"/>
            <circle cx="25" cy="31" r="3.2" fill="#38BDF8"/>
            <circle cx="39" cy="31" r="3.2" fill="#38BDF8"/>
            <rect x="23" y="43" width="18" height="5" rx="2.5" fill="#D6A2E8" stroke="#2D2620" stroke-width="1.5"/>
          </svg>
        </div>
        <div>
          <strong>Ollie</strong>
          <p>头顶发光小天线、胸口能插彩色技能卡带的智能小搭档。记性只有小课桌那么大，最喜欢清楚的四色委托便条。</p>
        </div>
      </div>
    </section>

    <!-- Four Islands × Twelve Levels Adventure Map -->
    <section class="ch-map-section">
      <div class="ch-map-head-row">
        <h2 class="ch-section-heading">四岛十二关冒险地图（全部支持分块微课 + 模拟实操）</h2>
        <span class="ch-progress-pill">🏆 已通关 {{ passedCount }} / 12 关</span>
      </div>
      <div v-for="island in islands" :key="island.id" class="ch-island-group">
        <div class="ch-island-badge" :class="`is-${island.id}`">{{ island.name }}</div>
        <div class="ch-level-grid">
          <a
            v-for="lv in island.items"
            :key="lv.num"
            :href="withBase(lv.link)"
            class="ch-level-card"
            :class="`tone-${lv.color}`"
          >
            <span class="ch-level-num">{{ lv.num }}</span>
            <div class="ch-level-body">
              <div class="ch-level-title-row">
                <h3>{{ lv.title }}</h3>
                <span v-if="lv.pathKey && passedMap[lv.pathKey]" class="ch-mini-badge is-pass">已通关</span>
                <span v-else-if="lv.lab" class="ch-mini-badge is-lab">⚡ 微课实操</span>
              </div>
              <p>{{ lv.sub }}</p>
            </div>
          </a>
        </div>
      </div>
    </section>

    <!-- Playable Showcase Drawer -->
    <section class="ch-showcase-box">
      <div>
        <h2>先玩三件造好的真作品！</h2>
        <p>第 10 关里一行代码不写捏出来的单文件网页作品，点开就能全屏体验：</p>
      </div>
      <div class="ch-role-row">
        <a :href="withBase('/resources/samples/kid-space-math-game.html')" target="_blank" class="ch-toy-btn is-yellow">
          玩《太空算术清道夫》
        </a>
        <a :href="withBase('/resources/samples/kid-dinosaur-card-quiz.html')" target="_blank" class="ch-toy-btn is-green">
          玩《恐龙真假侦探翻翻卡》
        </a>
        <a :href="withBase('/resources/samples/designer-apply-prototype.html')" target="_blank" class="ch-toy-btn is-blue">
          点《共享设备借用表单小工具》（行业扩展样例）
        </a>
      </div>
    </section>
  </div>
</template>
