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
const paperOpen = ref(false)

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
  paperOpen.value = false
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
    paperOpen.value = false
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

      <div
        v-else
        class="reader-toolbar is-compact"
        role="region"
        aria-label="学习模式、阅读视角与画纸切换"
      >
        <!-- Compact Single-Row Control Strip -->
        <div class="rt-row">
          <!-- Mode Segmented Control (for micro-course chapters) -->
          <div v-if="currentLesson" class="rt-seg" role="group" aria-label="学习方式">
            <button
              type="button"
              class="rt-seg-btn is-lab"
              :class="{ 'is-active': viewMode === 'lab' }"
              @click="setViewMode('lab')"
            >
              ▶ 微课实操
            </button>
            <button
              type="button"
              class="rt-seg-btn is-book"
              :class="{ 'is-active': viewMode === 'book' }"
              @click="setViewMode('book')"
            >
              📖 绘本长文
            </button>
          </div>

          <!-- Track Segmented Control -->
          <div class="rt-seg" role="group" aria-label="视角切换">
            <button
              type="button"
              class="rt-seg-btn"
              :class="{ 'is-active': track === 'all' }"
              @click="setTrack('all')"
            >
              全家
            </button>
            <button
              type="button"
              class="rt-seg-btn is-kid"
              :class="{ 'is-active': track === 'kid' }"
              @click="setTrack('kid')"
            >
              少年
            </button>
            <button
              type="button"
              class="rt-seg-btn is-designer"
              :class="{ 'is-active': track === 'designer' }"
              @click="setTrack('designer')"
            >
              成人
            </button>
          </div>

          <!-- Collapsible Paper Tone Toggle -->
          <button
            type="button"
            class="rt-paper-trigger"
            :aria-expanded="paperOpen"
            title="切换画纸颜色"
            @click="paperOpen = !paperOpen"
          >
            <span class="rt-swatch" :class="`is-${paper}`"></span>
            <span class="rt-paper-text">画纸</span>
          </button>
        </div>

        <!-- Paper Drawer (Collapsed by Default to Save First-Screen Space) -->
        <div v-if="paperOpen" class="rt-paper-drawer">
          <span class="reader-toolbar-label">选画纸底色：</span>
          <button
            type="button"
            class="paper-dot is-cream"
            :class="{ 'is-active': paper === 'cream' }"
            @click="setPaper('cream')"
          >奶油</button>
          <button
            type="button"
            class="paper-dot is-sunny"
            :class="{ 'is-active': paper === 'sunny' }"
            @click="setPaper('sunny')"
          >暖阳</button>
          <button
            type="button"
            class="paper-dot is-mint"
            :class="{ 'is-active': paper === 'mint' }"
            @click="setPaper('mint')"
          >薄荷</button>
        </div>

        <!-- Keep helpful track hint only in full book mode so micro-course first screen stays razor-clean -->
        <div v-if="(!currentLesson || viewMode === 'book') && track === 'kid'" class="reader-mode-tip is-kid">
          已切到<strong>少年大字版</strong>：字号放大，已收起成人进阶站。
        </div>
        <div v-else-if="(!currentLesson || viewMode === 'book') && track === 'designer'" class="reader-mode-tip is-designer">
          已切到<strong>成人进阶版</strong>：聚焦生活职场拆解与轻量慢模型。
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
