import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitepress'

const require = createRequire(import.meta.url)
const vuePkgDir = dirname(require.resolve('vue/package.json'))
const here = dirname(fileURLToPath(import.meta.url))
const bookRoot = resolve(here, '../../ai-family-handbook')
const samplesSrcDir = join(bookRoot, 'resources/samples')
const base = process.env.VITEPRESS_BASE || '/books/'

export default defineConfig({
  vite: {
    resolve: {
      alias: [
        { find: /^vue\/server-renderer$/, replacement: `${vuePkgDir}/server-renderer/index.mjs` },
        { find: /^vue$/, replacement: `${vuePkgDir}/dist/vue.runtime.esm-bundler.js` }
      ]
    },
    plugins: [
      {
        name: 'serve-standalone-html-samples',
        configureServer(server) {
          server.middlewares.use((req, res, next) => {
            const url = (req.url || '').split('?')[0]
            const prefix = `${base.replace(/\/$/, '')}/resources/samples/`
            if (url.startsWith(prefix) && url.endsWith('.html')) {
              const fileName = url.slice(prefix.length)
              const fullPath = join(samplesSrcDir, fileName)
              if (existsSync(fullPath)) {
                res.setHeader('Content-Type', 'text/html; charset=utf-8')
                res.end(readFileSync(fullPath))
                return
              }
            }
            next()
          })
        }
      }
    ]
  },
  lang: 'zh-CN',
  title: '你好，智能搭档',
  description: '一本可以动手捏的家庭 AI 绘本闯关书',
  base,
  // Lock warm sunny picture-book appearance instead of cold developer dark-mode
  appearance: false,
  srcDir: '../ai-family-handbook',
  srcExclude: ['.drafts/**'],
  rewrites: {
    'README.md': 'index.md'
  },
  ignoreDeadLinks: [
    /resources\/samples\/(kid-space-math-game|kid-dinosaur-card-quiz|designer-apply-prototype)(?:\.html)?$/
  ],
  cleanUrls: false,
  buildEnd(siteConfig) {
    const outSamplesDir = join(siteConfig.outDir, 'resources/samples')
    mkdirSync(outSamplesDir, { recursive: true })
    for (const entry of readdirSync(samplesSrcDir)) {
      if (entry.endsWith('.html')) {
        copyFileSync(join(samplesSrcDir, entry), join(outSamplesDir, entry))
      }
    }
  },
  head: [
    ['meta', { name: 'viewport', content: 'width=device-width, initial-scale=1.0' }],
    ['meta', { name: 'theme-color', content: '#fff8e7' }]
  ],
  themeConfig: {
    siteTitle: '你好，智能搭档',
    // Hide developer-style right-side API TOC tree for clean storybook layout
    aside: false,
    outline: {
      level: [2, 3],
      label: '本关小节'
    },
    nav: [
      { text: '闯关地图', link: '/' },
      { text: '从头读起', link: '/chapters/00-preface' },
      { text: '百宝箱', link: '/chapters/appendix' },
      {
        text: '纸质卡与小游戏',
        items: [
          { text: '四色传声筒填空卡（少年版）', link: '/resources/samples/kid-prompt-blocks-card' },
          { text: '错题侦探技能卡（少年版）', link: '/resources/samples/kid-detective-skill-card' },
          { text: 'DSH 页面五态委托卡（设计版）', link: '/resources/samples/dsh-ui-states-prompt-card' },
          { text: 'DSH 漏项体检技能卡（设计版）', link: '/resources/samples/dsh-prd-checklist-skill' },
          { text: 'DSH 四站原型接力包（设计版）', link: '/resources/samples/dsh-4step-prototype-workflow' }
        ]
      }
    ],
    sidebar: [
      {
        text: '序幕',
        items: [
          { text: '闯关总地图', link: '/' },
          { text: '序章 · 可以动手捏的 AI 书', link: '/chapters/00-preface' }
        ]
      },
      {
        text: '第一岛 · 攒齐五块积木',
        items: [
          { text: '第 1 关 · 接龙王与小课桌', link: '/chapters/01-ai-basics' },
          { text: '第 2 关 · 四色积木委托单', link: '/chapters/02-prompt' },
          { text: '第 3 关 · 手电筒开卷资料柜', link: '/chapters/03-rag' },
          { text: '第 4 关 · 三工位清爽流水线', link: '/chapters/04-workflow' },
          { text: '第 5 关 · 即插即用技能卡带', link: '/chapters/05-skills' }
        ]
      },
      {
        text: '第二岛 · 唤醒智能小搭档',
        items: [
          { text: '第 6 关 · 会改错的导航小车', link: '/chapters/06-loop' },
          { text: '第 7 关 · 沙盒小导演造真作品', link: '/chapters/07-coding-agent' },
          { text: '第 8 关 · 拼出专属数字搭档', link: '/chapters/08-personal-agent' },
          { text: '百宝箱 · 急救处方与双公约', link: '/chapters/appendix' }
        ]
      },
      {
        text: '随手拿道具袋',
        items: [
          { text: '少年版 · 四色传声筒卡', link: '/resources/samples/kid-prompt-blocks-card' },
          { text: '少年版 · 错题小侦探卡', link: '/resources/samples/kid-detective-skill-card' },
          { text: '设计版 · DSH 五态委托卡', link: '/resources/samples/dsh-ui-states-prompt-card' },
          { text: '设计版 · DSH 漏项体检卡', link: '/resources/samples/dsh-prd-checklist-skill' },
          { text: '设计版 · DSH 四站原型包', link: '/resources/samples/dsh-4step-prototype-workflow' }
        ]
      }
    ],
    docFooter: {
      prev: '回到上一关',
      next: '前往下一关'
    },
    sidebarMenuLabel: '关卡地图',
    returnToTopLabel: '飞回顶部',
    search: {
      provider: 'local',
      options: {
        translations: {
          button: {
            buttonText: '找关卡',
            buttonAriaLabel: '搜索书内关卡'
          },
          modal: {
            noResultsText: '没找到这个词，换个词试试吧',
            resetButtonTitle: '清空',
            footer: {
              selectText: '打开',
              navigateText: '上下选',
              closeText: '关掉'
            }
          }
        }
      }
    }
  }
})
