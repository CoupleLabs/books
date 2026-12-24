<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRoute, useData, onContentUpdated } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import CartoonHome from './CartoonHome.vue'
import InteractiveLesson from './InteractiveLesson.vue'
import { MICRO_COURSE_LESSONS } from './lessonData'
// @ts-ignore - plain ES module shared from book resources
import { mountFamilyWidgets } from '../../../ai-family-handbook/resources/widgets/family-widgets.js'

const { Layout } = DefaultTheme
const route = useRoute()
const { page } = useData()

const track = ref<'all' | 'kid' | 'designer'>('all')
const paper = ref<'cream' | 'sunny' | 'mint'>('cream')
const viewMode = ref<'lab' | 'book'>('lab')

const isHomePage = computed(() => {
  return page.value.relativePath === 'index.md'
})

const currentLesson = computed(() => {
  return MICRO_COURSE_LESSONS[page.value.relativePath] || null
})

function syncAttributes() {
  if (typeof document === 'undefined') return
  document.documentElement.classList.remove('dark')
  document.documentElement.setAttribute('data-reader-track', track.value)
  document.documentElement.setAttribute('data-paper-tone', paper.value)
  document.documentElement.setAttribute('data-view-mode', viewMode.value)
  document.documentElement.setAttribute(
    'data-has-microcourse',
    currentLesson.value ? 'true' : 'false'
  )
}

function setTrack(next: 'all' | 'kid' | 'designer') {
  track.value = next
  if (typeof localStorage !== 'undefined') {
    localStorage.setItem('family_reader_track', next)
  }
  syncAttributes()
}

function setPaper(next: 'cream' | 'sunny' | 'mint') {
  paper.value = next
  if (typeof localStorage !== 'undefined') {
    localStorage.setItem('family_paper_tone', next)
  }
  syncAttributes()
}

function setViewMode(next: 'lab' | 'book') {
  viewMode.value = next
  if (typeof localStorage !== 'undefined') {
    localStorage.setItem('family_view_mode', next)
  }
  syncAttributes()
}

async function hydrateWidgets() {
  await nextTick()
  syncAttributes()
  mountFamilyWidgets(document)
}

onMounted(() => {
  if (typeof localStorage !== 'undefined') {
    const savedTrack = localStorage.getItem('family_reader_track')
    if (savedTrack === 'all' || savedTrack === 'kid' || savedTrack === 'designer') {
      track.value = savedTrack
    }
    const savedPaper = localStorage.getItem('family_paper_tone')
    if (savedPaper === 'cream' || savedPaper === 'sunny' || savedPaper === 'mint') {
      paper.value = savedPaper
    }
    const savedMode = localStorage.getItem('family_view_mode')
    if (savedMode === 'lab' || savedMode === 'book') {
      viewMode.value = savedMode
    }
  }
  syncAttributes()
  hydrateWidgets()
})

onContentUpdated(() => {
  hydrateWidgets()
})

watch(
  () => [route.path, page.value.relativePath],
  () => {
    hydrateWidgets()
  }
)
</script>

<template>
  <Layout>
    <!-- Cute hand-drawn robot mascot badge in top navbar title -->
    <template #nav-bar-title-before>
      <span class="nav-mascot-icon" aria-hidden="true">
        <svg viewBox="0 0 40 40" width="30" height="30">
          <circle cx="20" cy="5" r="3.5" fill="#38BDF8" stroke="#2D2620" stroke-width="2.2"/>
          <line x1="20" y1="8" x2="20" y2="12" stroke="#2D2620" stroke-width="2.2"/>
          <rect x="6" y="12" width="28" height="23" rx="11" fill="#FFFDF7" stroke="#2D2620" stroke-width="2.5"/>
          <rect x="11" y="17" width="18" height="10" rx="5" fill="#1E293B"/>
          <circle cx="16" cy="22" r="2.2" fill="#FFE066"/>
          <circle cx="24" cy="22" r="2.2" fill="#FFE066"/>
        </svg>
      </span>
    </template>

    <template #doc-before>
      <CartoonHome v-if="isHomePage" @pick-track="setTrack" @pick-mode="setViewMode" />

      <div v-else class="reader-toolbar" role="region" aria-label="学习模式、阅读视角与画纸切换">
        <!-- View Mode Switcher for Micro-Course Enabled Chapters -->
        <div v-if="currentLesson" class="reader-mode-bar">
          <span class="reader-toolbar-label">学习方式：</span>
          <button
            type="button"
            class="reader-chip is-lab"
            :class="{ 'is-active': viewMode === 'lab' }"
            @click="setViewMode('lab')"
          >
            ▶ 分块微课 + 模拟实操（推荐）
          </button>
          <button
            type="button"
            class="reader-chip is-book"
            :class="{ 'is-active': viewMode === 'book' }"
            @click="setViewMode('book')"
          >
            📖 完整绘本长文
          </button>
        </div>

        <div class="reader-toolbar-group">
          <span class="reader-toolbar-label">谁在看书：</span>
          <button
            type="button"
            class="reader-chip"
            :class="{ 'is-active': track === 'all' }"
            @click="setTrack('all')"
          >
            全家一起看
          </button>
          <button
            type="button"
            class="reader-chip is-kid"
            :class="{ 'is-active': track === 'kid' }"
            @click="setTrack('kid')"
          >
            少年大字版
          </button>
          <button
            type="button"
            class="reader-chip is-designer"
            :class="{ 'is-active': track === 'designer' }"
            @click="setTrack('designer')"
          >
            成人进阶版
          </button>
        </div>

        <div class="reader-toolbar-group reader-paper-group">
          <span class="reader-toolbar-label">画纸：</span>
          <button
            type="button"
            class="paper-dot is-cream"
            :class="{ 'is-active': paper === 'cream' }"
            title="奶油画纸"
            @click="setPaper('cream')"
          >奶油</button>
          <button
            type="button"
            class="paper-dot is-sunny"
            :class="{ 'is-active': paper === 'sunny' }"
            title="暖阳米纸"
            @click="setPaper('sunny')"
          >暖阳</button>
          <button
            type="button"
            class="paper-dot is-mint"
            :class="{ 'is-active': paper === 'mint' }"
            title="薄荷护眼纸"
            @click="setPaper('mint')"
          >薄荷</button>
        </div>

        <div v-if="track === 'kid'" class="reader-mode-tip is-kid">
          已切到<strong>少年大字闯关版</strong>：模拟案例与练习已切为小学生场景！
        </div>
        <div v-else-if="track === 'designer'" class="reader-mode-tip is-designer">
          已切到<strong>成人进阶版</strong>：模拟案例与练习聚焦生活职场与轻量慢模型！
        </div>
      </div>

      <InteractiveLesson
        v-if="!isHomePage && currentLesson && viewMode === 'lab'"
        :lesson="currentLesson"
        :track="track"
        @switch-book="setViewMode('book')"
      />
    </template>
  </Layout>
</template>
