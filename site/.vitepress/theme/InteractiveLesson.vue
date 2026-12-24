<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { withBase } from 'vitepress'
import type { MicroCourseLesson, TrackMode } from './lessonData'
import { REAL_AI_CARDS } from './realAiCards'
import LessonSimulator from './LessonSimulator.vue'
import LessonPractice from './LessonPractice.vue'

const props = defineProps<{
  lesson: MicroCourseLesson
  track: TrackMode
}>()

const emit = defineEmits<{
  (e: 'switch-book'): void
}>()

const stepIndex = ref(0) // 0..points.length-1 = knowledge points, points.length = practice
const deepDiveOpen = ref(false)
const triedSteps = ref<Record<string, boolean>>({})
const passedLessons = ref<Record<string, boolean>>({})
const realCardOpen = ref(false)
const realCardTab = ref<'kid' | 'adult'>('adult')
const copiedFlag = ref(false)
let copyTimer: ReturnType<typeof setTimeout> | null = null

const STORAGE_KEY = 'family_microcourse_progress_v1'

function loadProgress() {
  if (typeof localStorage === 'undefined') return
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (parsed && typeof parsed === 'object') {
        triedSteps.value = parsed.tried || {}
        passedLessons.value = parsed.passed || {}
      }
    }
  } catch {
    // ignore corrupted storage
  }
}

function saveProgress() {
  if (typeof localStorage === 'undefined') return
  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ tried: triedSteps.value, passed: passedLessons.value })
    )
  } catch {
    // ignore quota errors
  }
}

onMounted(() => {
  loadProgress()
})

watch(
  () => props.lesson.chapterPath,
  () => {
    stepIndex.value = 0
    deepDiveOpen.value = false
    realCardOpen.value = false
    copiedFlag.value = false
  }
)

watch(
  () => props.track,
  (t) => {
    if (t === 'kid') realCardTab.value = 'kid'
    else if (t === 'designer') realCardTab.value = 'adult'
  },
  { immediate: true }
)

watch(stepIndex, () => {
  deepDiveOpen.value = false
})

const totalSteps = computed(() => props.lesson.points.length + 1)
const isPracticeStep = computed(() => stepIndex.value === props.lesson.points.length)
const currentPoint = computed(() =>
  isPracticeStep.value ? null : props.lesson.points[stepIndex.value]
)
const isLessonPassed = computed(() => Boolean(passedLessons.value[props.lesson.chapterPath]))
const realAiSpec = computed(() => REAL_AI_CARDS[props.lesson.chapterPath] || null)
const activeRealVariant = computed(() => {
  if (!realAiSpec.value) return null
  if (props.track === 'kid') return realAiSpec.value.kid
  if (props.track === 'designer') return realAiSpec.value.adult
  return realCardTab.value === 'kid' ? realAiSpec.value.kid : realAiSpec.value.adult
})

function onPointInteracted(id: string) {
  if (!triedSteps.value[id]) {
    triedSteps.value = { ...triedSteps.value, [id]: true }
    saveProgress()
  }
}

function onPracticePassed() {
  passedLessons.value = { ...passedLessons.value, [props.lesson.chapterPath]: true }
  realCardOpen.value = true
  saveProgress()
}

async function copyRealPrompt() {
  if (!activeRealVariant.value || typeof document === 'undefined') return
  const text = activeRealVariant.value.prompt
  let ok = false
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text)
      ok = true
    }
  } catch {
    ok = false
  }
  if (!ok) {
    try {
      const ta = document.createElement('textarea')
      ta.value = text
      ta.setAttribute('readonly', 'true')
      ta.style.position = 'fixed'
      ta.style.opacity = '0'
      document.body.appendChild(ta)
      ta.select()
      document.execCommand('copy')
      document.body.removeChild(ta)
      ok = true
    } catch {
      ok = false
    }
  }
  if (ok) {
    copiedFlag.value = true
    if (copyTimer) clearTimeout(copyTimer)
    copyTimer = setTimeout(() => {
      copiedFlag.value = false
    }, 2600)
  }
}

function goPrev() {
  if (stepIndex.value > 0) stepIndex.value--
}
function goNext() {
  if (stepIndex.value < totalSteps.value - 1) stepIndex.value++
}
</script>

<template>
  <section class="mc-shell" aria-label="分层分块互动微课">
    <!-- Top Compact Header -->
    <header class="mc-header">
      <div class="mc-header-top">
        <span class="mc-level-pill">{{ lesson.levelNum }}</span>
        <span class="mc-meta-pill">⚡ 约 {{ lesson.estimatedMinutes }} 分钟 · 边看边练</span>
        <span v-if="isLessonPassed" class="mc-pass-pill">🏆 本关已通关</span>
      </div>
      <h1 class="mc-title">{{ lesson.title }}</h1>
      <p class="mc-subtitle">{{ lesson.subtitle }}</p>

      <!-- Stepper Navigation -->
      <nav class="mc-stepper" aria-label="知识点进度">
        <button
          v-for="(pt, idx) in lesson.points"
          :key="pt.id"
          type="button"
          class="mc-step-tab"
          :class="{
            active: stepIndex === idx,
            done: triedSteps[pt.id]
          }"
          @click="stepIndex = idx"
        >
          <span class="mc-step-dot">{{ triedSteps[pt.id] ? '✓' : idx + 1 }}</span>
          <span class="mc-step-name">{{ pt.shortTab }}</span>
        </button>

        <button
          type="button"
          class="mc-step-tab is-practice"
          :class="{
            active: isPracticeStep,
            done: isLessonPassed
          }"
          @click="stepIndex = lesson.points.length"
        >
          <span class="mc-step-dot">{{ isLessonPassed ? '★' : '练' }}</span>
          <span class="mc-step-name">{{ lesson.practice.shortTab }}</span>
        </button>
      </nav>
    </header>

    <!-- Knowledge Point Card (L1 Focused View) -->
    <article v-if="currentPoint" class="mc-card">
      <div class="mc-card-kicker">
        <span class="mc-tag">{{ currentPoint.tag }}</span>
        <span class="mc-progress-text">知识点 {{ stepIndex + 1 }} / {{ lesson.points.length }}</span>
      </div>

      <h2 class="mc-card-title">{{ currentPoint.title }}</h2>
      <p class="mc-summary">{{ currentPoint.summary }}</p>

      <!-- Structured I/O & Boundary Spec -->
      <div class="mc-io-grid">
        <div class="mc-io-col is-in">
          <div class="mc-io-head"><span class="mc-io-dot is-in">入</span> 输入（给它什么）</div>
          <ul>
            <li v-for="item in currentPoint.io.input" :key="item">{{ item }}</li>
          </ul>
        </div>
        <div class="mc-io-col is-out">
          <div class="mc-io-head"><span class="mc-io-dot is-out">出</span> 输出（它吐什么）</div>
          <ul>
            <li v-for="item in currentPoint.io.output" :key="item">{{ item }}</li>
          </ul>
        </div>
        <div class="mc-io-col is-limit">
          <div class="mc-io-head"><span class="mc-io-dot is-limit">限</span> 边界限制（何时翻车）</div>
          <ul>
            <li v-for="item in currentPoint.io.boundary" :key="item">{{ item }}</li>
          </ul>
        </div>
      </div>

      <!-- Immediate Hands-On Scenario Simulator -->
      <div class="mc-sim-section">
        <div class="mc-sim-head">
          <span class="mc-sim-badge">动手场景模拟</span>
          <span class="mc-sim-lead">{{ currentPoint.simulatorLead }}</span>
        </div>
        <LessonSimulator
          :kind="currentPoint.simulator"
          :track="track"
          @interacted="onPointInteracted(currentPoint.id)"
        />
      </div>

      <!-- L2 Collapsible Deep Dive -->
      <div class="mc-deep-wrap">
        <button
          type="button"
          class="mc-deep-toggle"
          :aria-expanded="deepDiveOpen"
          @click="deepDiveOpen = !deepDiveOpen"
        >
          <span>{{ deepDiveOpen ? '▾ 收起延伸背景' : '▸ 想看科技小故事 / 思维卡片？（可选，不看也能做题）' }}</span>
        </button>

        <div v-if="deepDiveOpen" class="mc-deep-body">
          <div v-for="d in currentPoint.deepDive" :key="d.title" class="mc-deep-item">
            <span class="mc-deep-badge">{{ d.badge }}</span>
            <strong>{{ d.title }}</strong>
            <p>{{ d.body }}</p>
          </div>
          <button type="button" class="mc-book-link" @click="emit('switch-book')">
            📖 切换到完整绘本长文版查看插画与课外工坊 →
          </button>
        </div>
      </div>
    </article>

    <!-- Final Step: Hands-On Practice Mission -->
    <article v-else class="mc-card is-practice-card">
      <div class="mc-card-kicker">
        <span class="mc-tag is-gold">综合模拟验收</span>
        <span class="mc-progress-text">实战过关</span>
      </div>
      <h2 class="mc-card-title">{{ lesson.practice.title }}</h2>
      <p class="mc-summary">
        {{ track === 'kid' ? lesson.practice.leadKid : lesson.practice.leadAdult }}
      </p>

      <LessonPractice
        :kind="lesson.practice.kind"
        :track="track"
        @passed="onPracticePassed"
      />

      <!-- Bridge to Real AI: One-Click Copyable Action Card -->
      <div v-if="realAiSpec && activeRealVariant" class="mc-real-card" :class="{ 'is-unlocked': isLessonPassed || realCardOpen }">
        <div class="mc-real-top">
          <div class="mc-real-title-wrap">
            <span class="mc-real-badge">真 AI 亲测</span>
            <strong class="mc-real-title">{{ activeRealVariant.title }}</strong>
          </div>
          <button
            v-if="!isLessonPassed && !realCardOpen"
            type="button"
            class="mc-real-expand-btn"
            @click="realCardOpen = true"
          >
            展开复制指令 ▾
          </button>
        </div>

        <template v-if="isLessonPassed || realCardOpen">
          <p class="mc-real-where">{{ realAiSpec.where }}</p>

          <div v-if="track === 'all'" class="mc-real-track-tabs">
            <button
              type="button"
              class="sim-pill"
              :class="{ active: realCardTab === 'adult' }"
              @click="realCardTab = 'adult'; copiedFlag = false"
            >
              成人实战指令
            </button>
            <button
              type="button"
              class="sim-pill"
              :class="{ active: realCardTab === 'kid' }"
              @click="realCardTab = 'kid'; copiedFlag = false"
            >
              少年探险指令
            </button>
          </div>

          <pre class="mc-real-prompt">{{ activeRealVariant.prompt }}</pre>

          <div class="mc-real-actions">
            <button
              type="button"
              class="mc-copy-btn"
              :class="{ copied: copiedFlag }"
              @click="copyRealPrompt"
            >
              {{ copiedFlag ? '✅ 已复制！去粘进常用 AI 试试' : '📋 一键复制这段指令去真 AI 试跑' }}
            </button>
          </div>

          <div class="mc-real-verify">
            <strong>怎么算试对了：</strong>{{ activeRealVariant.verifyTip }}
          </div>
        </template>
        <p v-else class="mc-real-teaser">
          通关后自动解锁本关「可一键复制的真 AI 实跑指令卡」，把站内模拟立刻变成真机手感！
        </p>
      </div>

      <!-- 3-Line Boundary Recap Card -->
      <div class="mc-recap-card">
        <div class="mc-recap-title">本关 3 句话收口（带走边界感）</div>
        <div class="mc-recap-row">
          <span class="mc-recap-tag is-can">能干嘛</span>
          <span>{{ lesson.takeaways.canDo }}</span>
        </div>
        <div class="mc-recap-row">
          <span class="mc-recap-tag is-cant">干不了</span>
          <span>{{ lesson.takeaways.cannotDo }}</span>
        </div>
        <div class="mc-recap-row">
          <span class="mc-recap-tag is-next">下一关</span>
          <span>{{ lesson.takeaways.nextHook }}</span>
        </div>
      </div>
    </article>

    <!-- Bottom Step Navigation -->
    <footer class="mc-footer-nav">
      <button
        type="button"
        class="mc-nav-btn"
        :disabled="stepIndex === 0"
        @click="goPrev"
      >
        ← 上一步
      </button>

      <button
        v-if="!isPracticeStep"
        type="button"
        class="mc-nav-btn is-primary"
        @click="goNext"
      >
        {{
          stepIndex === lesson.points.length - 1
            ? '懂了，进入本关模拟练习 →'
            : `懂了，看下一个知识点（${stepIndex + 2}/${lesson.points.length}）→`
        }}
      </button>

      <a
        v-else
        :href="withBase(lesson.nextLink)"
        class="mc-nav-btn is-primary"
      >
        {{ lesson.nextTitle }} →
      </a>
    </footer>
  </section>
</template>
