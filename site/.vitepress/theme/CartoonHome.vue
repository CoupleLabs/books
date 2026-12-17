<script setup lang="ts">
import { withBase } from 'vitepress'
import heroImg from '../../../ai-family-handbook/resources/illustrations/ch00-hero-family.jpg'

const emit = defineEmits<{
  (e: 'pick-track', track: 'all' | 'kid' | 'designer'): void
}>()

const levels = [
  { num: '序', title: '欢迎来到智能搭档时代', sub: '一家三口与 Ollie 登场，3 道直觉题热身出发', color: 'cream', link: '/chapters/00-preface.html' },
  { num: '01', title: '超级接龙王与小课桌', sub: 'AI 基础：转动概率大转盘，抓住瞎编小尾巴', color: 'blue', link: '/chapters/01-ai-basics.html' },
  { num: '02', title: '四色积木委托单', sub: 'Prompt：扣上紫色样例积木，慢模型也开窍', color: 'yellow', link: '/chapters/02-prompt.html' },
  { num: '03', title: '手电筒开卷资料柜', sub: 'RAG：只抽两张干净短卡，没写就老实说不知道', color: 'green', link: '/chapters/03-rag.html' },
  { num: '04', title: '三工位清爽流水线', sub: 'Workflow：告别一锅乱炖，半路花 10 秒剔除杂音', color: 'orange', link: '/chapters/04-workflow.html' },
  { num: '05', title: '即插即用技能卡带', sub: 'Skills：把拿手好戏封进卡带，一句话召唤高手', color: 'purple', link: '/chapters/05-skills.html' },
  { num: '06', title: '会改错的导航小车', sub: 'Loop：撞墙自己打方向盘，但一定要装双刹车', color: 'coral', link: '/chapters/06-loop.html' },
  { num: '07', title: '沙盒小导演造真作品', sub: 'Coding Agent：爸爸圈好沙盒，捏出真游戏与真原型', color: 'teal', link: '/chapters/07-coding-agent.html' },
  { num: '08', title: '总装专属数字搭档', sub: 'Personal Agent：通过三卡压力考，领上岗出生证', color: 'gold', link: '/chapters/08-personal-agent.html' }
]
</script>

<template>
  <div class="cartoon-home">
    <!-- Hero Storybook Cover Card -->
    <section class="ch-hero">
      <div class="ch-hero-copy">
        <div class="ch-sticker-tag">家庭互动绘本科普书</div>
        <h1 class="ch-hero-title">你好，智能搭档！</h1>
        <p class="ch-hero-sub">
          跟着小王子、妈妈、爸爸和智能小机器人 Ollie，像搭积木、转转盘、插游戏卡带一样，从第一次对话一路玩到亲手拼出自家的智能小搭档。
        </p>

        <div class="ch-role-row">
          <a
            :href="withBase('/chapters/00-preface.html')"
            class="ch-toy-btn is-green"
            @click="emit('pick-track', 'kid')"
          >
            我是小王子同龄探险家（大字闯关）
          </a>
          <a
            :href="withBase('/chapters/00-preface.html')"
            class="ch-toy-btn is-purple"
            @click="emit('pick-track', 'designer')"
          >
            我是设计师 / 产品创作者（驯服慢模型）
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
          <p>网页与 App 设计师兼产品原型，用一行真样例、两百字微卡片与四站流水线把单位内网慢模型调教得服服帖帖。</p>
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

    <!-- 9 Clickable Adventure Island Level Cards -->
    <section class="ch-map-section">
      <h2 class="ch-section-heading">八关冒险岛地图（点任意一关直接开玩）</h2>
      <div class="ch-level-grid">
        <a
          v-for="lv in levels"
          :key="lv.num"
          :href="withBase(lv.link)"
          class="ch-level-card"
          :class="`tone-${lv.color}`"
        >
          <span class="ch-level-num">{{ lv.num }}</span>
          <div class="ch-level-body">
            <h3>{{ lv.title }}</h3>
            <p>{{ lv.sub }}</p>
          </div>
        </a>
      </div>
    </section>

    <!-- Playable Showcase Drawer -->
    <section class="ch-showcase-box">
      <div>
        <h2>先玩三件造好的真作品！</h2>
        <p>第 7 关里一行代码不写捏出来的单文件网页作品，点开就能全屏体验：</p>
      </div>
      <div class="ch-role-row">
        <a :href="withBase('/resources/samples/kid-space-math-game.html')" target="_blank" class="ch-toy-btn is-yellow">
          玩《太空算术清道夫》
        </a>
        <a :href="withBase('/resources/samples/kid-dinosaur-card-quiz.html')" target="_blank" class="ch-toy-btn is-green">
          玩《恐龙真假侦探翻翻卡》
        </a>
        <a :href="withBase('/resources/samples/designer-apply-prototype.html')" target="_blank" class="ch-toy-btn is-blue">
          点《五态切换产品交互原型》
        </a>
      </div>
    </section>
  </div>
</template>
