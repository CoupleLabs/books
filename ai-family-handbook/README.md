# 《AI 游乐园：从第一次对话到专属 Agent 的互动图解指南》

> 一本可以“动手捏”的家庭 AI 科普书——给好奇小学生与普通成人的可探索读物。

## 书籍定位

- **书名**：AI 游乐园
- **副标题**：从第一次对话到专属 Agent 的互动图解指南
- **口吻与形态**：公开出版物级家庭图解科普读物，由**小王子**、**妈妈**、**爸爸**一家三口与智能小机器人 **Ollie** 全程伴读闯关。源码以纯净 Markdown 维护，配绘本插画与矢量原理图，可构建为交互式 GitHub Pages 阅读网站与离线便携阅读包。
- **双读者主线**：
  - **🌱 少年探索线（小学低年级及少年读者）**：大字舒展排版、生活隐喻、点按式网页互动沙盒与“四色填空积木卡”（支持语音输入），把 AI 变成科学好奇心陪练与小游戏制造机，严防代写作业依赖。
  - **🧭 成人进阶线（通用生活与职场实战，兼容轻量/慢模型）**：面向普通家长与各行业成人读者，围绕规划出行、整理杂乱文档/报销、搭建私人资料库与制作个人小工具等日常高频场景，同时保留通用化的“样例锚定 + 微卡片检索 + 单步流水线 + 自动自检闭环”轻量慢模型驯服方法；现有企业内网 UI 原型与 DSH 实战卡片作为**行业扩展卡示例**收录在道具袋中。

**先试一次（无需模型账号）**　在交互阅读站打开[第 1 章：超级接龙王与小课桌记性](chapters/01-ai-basics.md)转动“概率接龙转盘”，或打开[第 2 章：把猜心思变成四色委托单](chapters/02-prompt.md)在“提示词四色积木台”上同屏对比强模型与内网弱模型在加入“1 条标准样例”前后的输出变化。

**直接拿去用**　少年读者可打开[四色传声筒填空卡](resources/samples/kid-prompt-blocks-card.md)、全屏试玩[《太空算术清道夫》](resources/samples/kid-space-math-game.html)与[《真假恐龙侦探翻翻卡》](resources/samples/kid-dinosaur-card-quiz.html)；成人与产品/设计扩展实战可参考[页面五态委托扩展卡](resources/samples/dsh-ui-states-prompt-card.md)、[四站原型接力扩展包](resources/samples/dsh-4step-prototype-workflow.md)以及[《五态切换交互原型》母版](resources/samples/designer-apply-prototype.html)。

## 章节结构与当前状态

当前 **`v2.0` 四岛十二关完全体（序章 + 第 1–12 关 + 附录，共 14 篇正式章节）已全部完稿**，按九维写作宪章配齐真实科技史起源小故事与人类思维跃迁卡，并配套 28 幅插图（章首绘本插画 + 响应式中文矢量原理图）、14 个免模型网页内嵌交互沙盒与 8 份实战卡片/独立可玩 HTML 作品，打通 VitePress 双视角交互阅读站与 GitHub Pages 自动部署。

| 状态 | 文件 | 章节与核心主题 | 网页内嵌交互沙盒 |
|---|---|---|---|
| ✅ v2.0 定稿 | [`chapters/00-preface.md`](chapters/00-preface.md) | 序章：欢迎来到 AI 游乐园 —— 一本可以“动手捏”的 AI 书 | 阅读视角切换器 & 3 题 AI 直觉热身测验 |
| ✅ v2.0 定稿 | [`chapters/01-ai-basics.md`](chapters/01-ai-basics.md) | 第 1 关：语言大脑（LLM 基础）—— 超级接龙王与小课桌 | 概率接龙转盘、小课桌记忆滑块与幻觉显形器 |
| ✅ v2.0 定稿 | [`chapters/02-prompt.md`](chapters/02-prompt.md) | 第 2 关：提问契约（Prompt 工程）—— 四色积木委托单 | 提示词四色积木拼装台（强模型 vs 轻量慢模型双视图） |
| ✅ v2.0 定稿 | [`chapters/03-multimodal.md`](chapters/03-multimodal.md) | 第 3 关：多模态感官（Multimodal）—— 眼睛、耳朵与画笔 | 视觉切块与跨媒介转换实验室（只打字 vs 糊图 vs 裁净特写） |
| ✅ v2.0 定稿 | [`chapters/04-rag-memory.md`](chapters/04-rag-memory.md) | 第 4 关：外部知识与记忆分层（RAG & Memory）—— 三明治资料柜 | 手电筒开卷检索与无资料拒答模拟器 |
| ✅ v2.0 定稿 | [`chapters/05-tool-use-mcp.md`](chapters/05-tool-use-mcp.md) | 第 5 关：工具调用与万能插座（Tool Use & MCP）—— 长出真实手脚 | MCP 万能扩展坞与只读/写入红锁开关台 |
| ✅ v2.0 定稿 | [`chapters/06-workflow.md`](chapters/06-workflow.md) | 第 6 关：工作流拆解（Workflow）—— 单工位清爽流水线 | 单步直出翻车 vs 三工位流水线拆解器 |
| ✅ v2.0 定稿 | [`chapters/07-skills.md`](chapters/07-skills.md) | 第 7 关：技能封装（Skills）—— 即插即用老师傅卡带 | 技能卡带内部四零件拆解与插拔试验台 |
| ✅ v2.0 定稿 | [`chapters/08-eval-guardrails.md`](chapters/08-eval-guardrails.md) | 第 8 关：评测与护栏（Eval & Guardrails）—— 黄金试金石门禁 | 凭感觉放行 vs 4 题黄金试金石与红线一票否决台 |
| ✅ v2.0 定稿 | [`chapters/09-loop.md`](chapters/09-loop.md) | 第 9 关：自主循环（Agent Loop）—— 会看路改错的导航车 | Agent Loop 步进回放器与死循环刹车开关 |
| ✅ v2.0 定稿 | [`chapters/10-coding-agent.md`](chapters/10-coding-agent.md) | 第 10 关：沙盒造物（Coding Agent）—— 零代码当导演造真作品 | 一句话变真应用·三轮真应用演进试玩台 |
| ✅ v2.0 定稿 | [`chapters/11-multi-agent.md`](chapters/11-multi-agent.md) | 第 11 关：多智能体分工（Multi-Agent）—— 运动员不当自己裁判 | 单体自审 vs 写审分离小队三棒左右互搏演练场 |
| ✅ v2.0 定稿 | [`chapters/12-personal-agent.md`](chapters/12-personal-agent.md) | 第 12 关：终局总装（Personal Agent）—— 拼出专属数字搭档 | 专属智能体总装台与三卡压力测试场 |
| ✅ v2.0 定稿 | [`chapters/appendix.md`](chapters/appendix.md) | 附录：家庭随手查卡片箱与安全双公约 | 十二关核心概念大白话实时检索器 & 轻量慢模型急救表 |

## 目录结构

```text
ai-family-handbook/
├── README.md
├── chapters/
│   ├── 00-preface.md
│   ├── 01-ai-basics.md
│   ├── 02-prompt.md
│   ├── 03-multimodal.md
│   ├── 04-rag-memory.md
│   ├── 05-tool-use-mcp.md
│   ├── 06-workflow.md
│   ├── 07-skills.md
│   ├── 08-eval-guardrails.md
│   ├── 09-loop.md
│   ├── 10-coding-agent.md
│   ├── 11-multi-agent.md
│   ├── 12-personal-agent.md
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
