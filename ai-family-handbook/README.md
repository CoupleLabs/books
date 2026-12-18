# 《AI 游乐园：从第一次对话到专属 Agent 的互动图解指南》

> 一本可以“动手捏”的家庭 AI 科普书——给好奇小学生与数字产品创作者的可探索读物。

## 书籍定位

- **书名**：AI 游乐园
- **副标题**：从第一次对话到专属 Agent 的互动图解指南
- **口吻与形态**：公开出版物级家庭图解科普读物，由**小王子**、**妈妈**、**爸爸**一家三口与智能小机器人 **Ollie** 全程伴读闯关。源码以纯净 Markdown 维护，配绘本插画与矢量原理图，可构建为交互式 GitHub Pages 阅读网站与离线便携阅读包。
- **双读者主线**：
  - **🌱 少年探索线（小学低年级及少年读者）**：大字舒展排版、生活隐喻、点按式网页互动沙盒与“四色填空积木卡”（支持语音输入），把 AI 变成科学好奇心陪练与小游戏制造机，严防代写作业依赖。
  - **🎨 设计与原型线（Web/App 设计师 & 产品原型）**：针对企业内网数据合规与自部署轻量/中等模型（如 Qwen 38B、DeepSeek 4.0 Flash 级）响应慢、推理链短的真实痛点，结合 DSH（DeepSeek Harness）插件化理念，提供“样例锚定 + 局部规范检索 + 单步流水线 + 自动自检闭环”的弱模型驯服方法，以及“外网脱敏高保真 HTML 交互原型 + 内网合规文档填充”双轨工作法。

**先试一次（无需模型账号）**　在交互阅读站打开[第 1 章：超级接龙王与小课桌记性](chapters/01-ai-basics.md)转动“概率接龙转盘”，或打开[第 2 章：把猜心思变成四色委托单](chapters/02-prompt.md)在“提示词四色积木台”上同屏对比强模型与内网弱模型在加入“1 条标准样例”前后的输出变化。

**直接拿去用**　少年读者可打开[四色传声筒填空卡](resources/samples/kid-prompt-blocks-card.md)、全屏试玩[《太空算术清道夫》](resources/samples/kid-space-math-game.html)与[《真假恐龙侦探翻翻卡》](resources/samples/kid-dinosaur-card-quiz.html)；设计师可打开[DSH 页面五态委托卡](resources/samples/dsh-ui-states-prompt-card.md)、[DSH 四站原型接力包](resources/samples/dsh-4step-prototype-workflow.md)以及[《五态切换产品交互原型》母版](resources/samples/designer-apply-prototype.html)。

## 章节结构与当前状态

当前**全书 10 篇正式章节（序章 + 第 1–8 章 + 附录）已全部完稿**，配套 10 幅统一角色绘本插画、10 幅矢量中文原理图、10 个免模型网页内嵌交互沙盒与 8 份实战卡片/独立可玩 HTML 样例均已入库，并已打通 VitePress 双视角交互阅读站与 GitHub Pages 自动部署工作流。

| 状态 | 文件 | 章节与核心主题 | 网页内嵌交互沙盒 |
|---|---|---|---|
| ✅ 已定稿 | [`chapters/00-preface.md`](chapters/00-preface.md) | 序章：欢迎来到 AI 游乐园 —— 怎么读一本“可以动手捏”的书 | 阅读视角切换器 & 3 题 AI 直觉热身测验 |
| ✅ 已定稿 | [`chapters/01-ai-basics.md`](chapters/01-ai-basics.md) | 第 1 章：AI 基础 —— 超级接龙王与它的“小课桌记性” | 概率接龙转盘、小课桌记忆滑块与幻觉显形器 |
| ✅ 已定稿 | [`chapters/02-prompt.md`](chapters/02-prompt.md) | 第 2 章：Prompt 提示词 —— 把“猜我心思”变成“四色委托单” | 提示词四色积木拼装台（强模型 vs 内网弱模型双视图） |
| ✅ 已定稿 | [`chapters/03-rag.md`](chapters/03-rag.md) | 第 3 章：RAG 检索增强 —— 打手电筒翻自家资料柜开卷答题 | 手电筒开卷检索与无资料拒答模拟器 |
| ✅ 已定稿 | [`chapters/04-workflow.md`](chapters/04-workflow.md) | 第 4 章：Workflow 工作流 —— 一锅乱炖必糊，三步流水线才稳 | 单步直出翻车 vs 三工位流水线拆解器 |
| ✅ 已定稿 | [`chapters/05-skills.md`](chapters/05-skills.md) | 第 5 章：Skills 技能包 —— 把拿手经验封进“即插即用卡带” | 技能卡带内部四零件拆解与插拔试验台 |
| ✅ 已定稿 | [`chapters/06-loop.md`](chapters/06-loop.md) | 第 6 章：Loop 循环 —— 从有轨小火车进化为会改错的导航车 | Agent Loop 步进回放器与死循环刹车开关 |
| ✅ 已定稿 | [`chapters/07-coding-agent.md`](chapters/07-coding-agent.md) | 第 7 章：Coding Agent —— 不会写代码，也能当导演造真作品 | 一句话变真应用·三轮真应用演进试玩台 |
| ✅ 已定稿 | [`chapters/08-personal-agent.md`](chapters/08-personal-agent.md) | 第 8 章：Personal Agent —— 总装你的专属数字搭档 | 六合一智能体总装台与三卡压力测试场 |
| ✅ 已定稿 | [`chapters/appendix.md`](chapters/appendix.md) | 附录：家庭随手查卡片箱与安全双公约 | 核心概念大白话实时检索器 & 弱模型五症急救表 |

## 目录结构

```text
ai-family-handbook/
├── README.md
├── chapters/
│   ├── 00-preface.md
│   ├── 01-ai-basics.md
│   ├── 02-prompt.md
│   ├── 03-rag.md
│   ├── 04-workflow.md
│   ├── 05-skills.md
│   ├── 06-loop.md
│   ├── 07-coding-agent.md
│   ├── 08-personal-agent.md
│   └── appendix.md
├── .drafts/
│   ├── curriculum-charter.md
│   ├── outline.md
│   └── visual-style-guide.md
└── resources/
    ├── illustrations/
    ├── samples/
    │   ├── designer-apply-prototype.html
    │   ├── dsh-4step-prototype-workflow.md
    │   ├── dsh-prd-checklist-skill.md
    │   ├── dsh-ui-states-prompt-card.md
    │   ├── kid-detective-skill-card.md
    │   ├── kid-dinosaur-card-quiz.html
    │   ├── kid-prompt-blocks-card.md
    │   └── kid-space-math-game.html
    └── widgets/
```

- `chapters/`：已进入正式书稿结构的 Markdown 章节，保持纯正标准 Markdown 与离线可读兜底文本。
- `.drafts/`：知识演进路线与九维写作宪章（`curriculum-charter.md`）、全书分镜大纲、角色与视觉风格设定卡、后续章节草稿（构建站点时自动排除，不对外发布）。
- `resources/`：绘本插画与矢量 SVG 原理图（`illustrations/`）、读者可复制实战卡片（`samples/`）与网页交互组件逻辑（`widgets/`）。

## 交互阅读站预览、构建与验证

从仓库根目录运行以下命令：

```bash
# 1. 安装阅读站点依赖（首次运行）
npm --prefix site install

# 2. 本地启动交互阅读站（支持热更新）
npm --prefix site run dev

# 3. 构建 GitHub Pages 生产静态产物（输出至 site/.vitepress/dist）
npm --prefix site run build

# 4. 以根路径构建（适合自定义域名或本地 preview 预览）
VITEPRESS_BASE=/ npm --prefix site run build && npm --prefix site run preview

# 5. 运行本书结构、链接、图片、路径泄漏与交互挂载点检查
python3 scripts/verify_ai_family_handbook.py
```

推送到 GitHub `main` 分支后，`.github/workflows/deploy-pages.yml` 会自动运行校验脚本与静态构建，并发布至 GitHub Pages（需要在 GitHub 仓库 `Settings -> Pages -> Build and deployment` 中将 Source 设为 **GitHub Actions**）。
