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
  title: 'AI 游乐园',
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
    siteTitle: 'AI 游乐园',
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
          { text: '行业扩展卡 · 页面五态委托卡', link: '/resources/samples/dsh-ui-states-prompt-card' },
          { text: '行业扩展卡 · 漏项体检技能卡', link: '/resources/samples/dsh-prd-checklist-skill' },
          { text: '行业扩展卡 · 四站原型接力包', link: '/resources/samples/dsh-4step-prototype-workflow' }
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
        text: '第一岛 · 唤醒大脑与感官',
        items: [
          { text: '第 1 关 · 语言大脑与小课桌', link: '/chapters/01-ai-basics' },
          { text: '第 2 关 · 四色积木委托单', link: '/chapters/02-prompt' },
          { text: '第 3 关 · 多模态眼睛与耳朵', link: '/chapters/03-multimodal' }
        ]
      },
      {
        text: '第二岛 · 外挂记忆与手脚',
        items: [
          { text: '第 4 关 · 开卷资料柜与记忆分层', link: '/chapters/04-rag-memory' },
          { text: '第 5 关 · 工具调用与 MCP 插座', link: '/chapters/05-tool-use-mcp' }
        ]
      },
      {
        text: '第三岛 · 工序、经验与标尺',
        items: [
          { text: '第 6 关 · 三工位清爽流水线', link: '/chapters/06-workflow' },
          { text: '第 7 关 · 即插即用技能卡带', link: '/chapters/07-skills' },
          { text: '第 8 关 · 黄金评测与护栏门禁', link: '/chapters/08-eval-guardrails' }
        ]
      },
      {
        text: '第四岛 · 自主闭环与伙伴协作',
        items: [
          { text: '第 9 关 · 会改错的导航小车', link: '/chapters/09-loop' },
          { text: '第 10 关 · 沙盒小导演造真作品', link: '/chapters/10-coding-agent' },
          { text: '第 11 关 · 写审分离多智能体', link: '/chapters/11-multi-agent' },
          { text: '第 12 关 · 终局总装专属搭档', link: '/chapters/12-personal-agent' },
          { text: '百宝箱 · 急救处方与双公约', link: '/chapters/appendix' }
        ]
      },
      {
        text: '随手拿道具袋',
        items: [
          { text: '少年版 · 四色传声筒卡', link: '/resources/samples/kid-prompt-blocks-card' },
          { text: '少年版 · 错题小侦探卡', link: '/resources/samples/kid-detective-skill-card' },
          { text: '扩展卡 · 五态委托示例', link: '/resources/samples/dsh-ui-states-prompt-card' },
          { text: '扩展卡 · 漏项体检示例', link: '/resources/samples/dsh-prd-checklist-skill' },
          { text: '扩展卡 · 四站接力示例', link: '/resources/samples/dsh-4step-prototype-workflow' }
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
