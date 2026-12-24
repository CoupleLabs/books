export type TrackMode = 'all' | 'kid' | 'designer'

export type SimulatorKind =
  | 'ch01-solitaire'
  | 'ch01-desk'
  | 'ch01-hallucination'
  | 'ch02-vague-to-sharp'
  | 'ch02-four-blocks'
  | 'ch02-prune-branch'
  | string

export type PracticeKind = 'ch01-rescue' | 'ch02-prompt-forge' | string

export interface DeepDiveItem {
  badge: string
  title: string
  body: string
}

export interface KnowledgePoint {
  id: string
  shortTab: string
  title: string
  tag: string
  summary: string
  io: {
    input: string[]
    output: string[]
    boundary: string[]
  }
  simulator: SimulatorKind
  simulatorLead: string
  deepDive: DeepDiveItem[]
}

export interface MicroCourseLesson {
  chapterPath: string
  levelNum: string
  title: string
  subtitle: string
  estimatedMinutes: number
  takeaways: {
    canDo: string
    cannotDo: string
    nextHook: string
  }
  nextLink: string
  nextTitle: string
  points: KnowledgePoint[]
  practice: {
    id: string
    shortTab: string
    title: string
    leadKid: string
    leadAdult: string
    kind: PracticeKind
  }
}

import { EXTRA_LESSONS } from './lessonDataExtra'

export const CORE_LESSONS: Record<string, MicroCourseLesson> = {
  'chapters/01-ai-basics.md': {
    chapterPath: 'chapters/01-ai-basics.md',
    levelNum: '第 1 关',
    title: '语言大脑与小课桌',
    subtitle: '3 个核心点 + 1 场急救模拟，3 分钟摸清 AI 的能力与翻车边界',
    estimatedMinutes: 3,
    takeaways: {
      canDo: '顺着上下文做灵感发散、文字整理、通识问答与对话互动',
      cannotDo: '不能当标准百科盲信，不能靠嘴硬算大数，也记不住被挤下课桌的旧规矩',
      nextHook: '光摸清脾气还不够——怎么写委托单，才能让 AI（尤其是慢模型）听话不跑偏？'
    },
    nextLink: '/chapters/02-prompt.html',
    nextTitle: '前往第 2 关：四色积木委托单',
    points: [
      {
        id: 'ch01-kp1',
        shortTab: '1. 概率接龙',
        title: 'AI 不是查百科，是在按概率“接龙”',
        tag: '核心原理',
        summary: '大模型肚子里没有标准答案库，它只是顺着你的前半句话，一词一词猜“下一个最顺口的词”。',
        io: {
          input: ['前半句话与语气线索', '创造力档位（稳重 ↔ 放飞）'],
          output: ['按概率滚雪球接出的下文', '发散灵感、故事或初稿'],
          boundary: ['只追求“顺口”，不保证“真实”', '直接心算大数或数英文字母极易蒙错']
        },
        simulator: 'ch01-solitaire',
        simulatorLead: '切一个场景、拨动创造力滑块，亲自试出它“擅长接龙”和“算大数翻车”的边界：',
        deepDive: [
          {
            badge: '科技起源 · 1951 → 2017',
            title: '从香农“猜字母游戏”到 Transformer 聚光灯',
            body: '1951 年香农发现人光靠上下文概率就能猜出英文下一个字母；2017 年 Google 提出 Transformer 注意力机制，让机器能一次看清整段话里的词际关联；2022 年结合人类反馈（RLHF），才长成今天能自然对话的大脑。'
          },
          {
            badge: '冷知识 · 拼图眼镜',
            title: '为什么它会数错 strawberry 里有几个 r？',
            body: 'AI 看句子不是逐字母读，而是按词块（Token）切积木：straw 是一整块、berry 是另一整块。让它不拆开硬数，就像隔着盒子猜里面有几颗红珠子。精确算数要靠第 5 关接上真计算器。'
          }
        ]
      },
      {
        id: 'ch01-kp2',
        shortTab: '2. 小课桌记忆',
        title: '它没有永久记性，全靠眼前的“小课桌”',
        tag: '记忆边界',
        summary: '每次你发新消息，AI 都要把当前留在课桌上的旧纸条重读一遍；桌面塞满时，最早立的规矩会滑下桌底。',
        io: {
          input: ['当前窗口残留的旧对话', '你刚刚发出的新指令'],
          output: ['基于桌面可见纸条拼出的回答', '桌面越清，响应越快越准'],
          boundary: ['对话太长会“失忆”，忘掉开头红线', '轻量/内网慢模型桌面更窄，塞废纸会卡顿变笨']
        },
        simulator: 'ch01-desk',
        simulatorLead: '这张小课桌最多放 3 张纸。点按钮不断塞闲聊，亲眼看第 1 条铁律掉下桌底后 AI 怎么闯祸：',
        deepDive: [
          {
            badge: '实战技巧 · 清场术',
            title: '换一件事，立刻点“新建对话”',
            body: '免费轻量模型和单位内网慢模型变慢变糊涂，一半是因为桌上堆了十几轮陈年旧聊。换主题立刻开新窗口，把桌面只留给当下 200 字原料，速度和准确度往往立竿见影翻倍。'
          },
          {
            badge: '思维卡',
            title: '工作记忆有限，人类大脑也一样',
            body: '同时往脑子里塞五件事谁都会漏项。学会每次只清出一张干净桌面、只解决眼前一件事，是驾驭 AI 也是提升自己专注力的基本功。'
          }
        ]
      },
      {
        id: 'ch01-kp3',
        shortTab: '3. 幻觉边界',
        title: '为什么它会“一本正经地胡说八道”？',
        tag: '风险红线',
        summary: '碰到没公开的私事、内部制度或你瞎编的名词，接龙大王为了把话接顺，会顺嘴编造听起来极像真的细节。',
        io: {
          input: ['带未知前提的提问或冷门数字', '是否开启“允许说不知道”与真资料'],
          output: ['语气非常自信的回答', '无约束时容易产出“高仿假话”'],
          boundary: ['表达流利 ≠ 事实真实', '药量、钱数、内部规定绝不能闭卷轻信']
        },
        simulator: 'ch01-hallucination',
        simulatorLead: '选一个高危问题，亲手开关“诚实出口”和“参考资料”，感受幻觉是如何出现又如何被锁住的：',
        deepDive: [
          {
            badge: '思维跃迁卡',
            title: '把问题分成“发散区”与“求证区”',
            body: '编故事、起名字、头脑风暴属于灵感发散区，放心交给高概率联想；药量、钱数、历史年份、单位规章属于事实确定区，必须给资料开卷核对或人工复核一手来源。'
          },
          {
            badge: '隐私红线',
            title: '真实姓名、住址、证件和内部报价绝不裸发',
            body: '给外部云端模型提问前，花 10 秒换个假马甲（如“王小明 / 某市公园小区 / 预算等比例缩放”），逻辑丝毫不受影响，安全稳稳守住。'
          }
        ]
      }
    ],
    practice: {
      id: 'ch01-practice',
      shortTab: '模拟练习',
      title: '通关实战：急救这台正在胡言乱语的轻量 AI',
      leadKid: 'Ollie 正在给对花生过敏的小熊编故事，但它已经失忆乱编了！请你亲手调整 3 处设置，再点运行验收。',
      leadAdult: '轻量助手正在规划周末 600 元全家出游，但已经超预算、塞进了爬山还瞎编了票价！请你动手排雷修复，再点运行验收。',
      kind: 'ch01-rescue'
    }
  },

  'chapters/02-prompt.md': {
    chapterPath: 'chapters/02-prompt.md',
    levelNum: '第 2 关',
    title: '四色积木委托单',
    subtitle: '3 个核心点 + 1 场委托单拼装验收，彻底告别“说了很多却吐套话”',
    estimatedMinutes: 3,
    takeaways: {
      canDo: '用硬尺子 + 4 块积木 + 1 行真样例，把免费/慢模型调教得一次对齐格式',
      cannotDo: '写得再完美的 Prompt 也变不出它没见过的实时数据、私房手册或精确计算器',
      nextHook: '纯打字说不清照片、手绘草图和票据怎么办？下一关给 AI 装上眼睛和耳朵！'
    },
    nextLink: '/chapters/03-multimodal.html',
    nextTitle: '前往第 3 关：多模态眼睛与耳朵',
    points: [
      {
        id: 'ch02-kp1',
        shortTab: '1. 虚词陷阱',
        title: '别再说“专业、详细、实用”这三个害人虚词',
        tag: '避坑第一招',
        summary: '“专业、实用”只是人类脑子里的缩写词；在 AI 眼里它们没有尺子，只能接出一大段正确的废话套话。',
        io: {
          input: ['空洞形容词（专业 / 生动 / 实用）', '替换为可量化硬词（列数 / 字数 / 禁区）'],
          output: ['场面话小作文 → 直接照办的清单/引导'],
          boundary: ['轻量/慢模型最听不懂抽象夸奖词', '要求越客气模糊，废话开场白越长']
        },
        simulator: 'ch02-vague-to-sharp',
        simulatorLead: '点击下面提问里标红的“虚词泡泡”，逐个把它们翻译成硬尺子，实时看 AI 回复的变化：',
        deepDive: [
          {
            badge: '思维跃迁卡',
            title: '把“猜我心思”换成“可量化的清晰契约”',
            body: '这招关掉电脑照样灵：让家人买菜别说“买点新鲜蔬菜”，改说“买两斤青梗小油菜、不要黄叶”；给同事派活把验收标准说清，返工直接少九成。'
          }
        ]
      },
      {
        id: 'ch02-kp2',
        shortTab: '2. 四色积木',
        title: '四块积木拼齐，尤其是王牌“1 行真样例”',
        tag: '核心招式',
        summary: '好提示词不是背咒语，而是拼齐「谁/给谁看 + 原料 + 禁区 + 1 个真样例」；轻量模型最擅长照猫画虎。',
        io: {
          input: ['蓝：角色受众 · 绿：原料', '橙：要求禁区 · 紫：1 行真样例'],
          output: ['强模型更稳，轻量慢模型瞬间开窍对齐格式', '省掉寒暄废话，等待时间直接缩短'],
          boundary: ['缺样例时慢模型极易漏列或写空话', '提示词能控格式，但管不了外部实时事实']
        },
        simulator: 'ch02-four-blocks',
        simulatorLead: '逐块扣上四色积木，重点盯紧扣上紫色「1 行真样例」那一刻，右边慢模型发生了什么变化：',
        deepDive: [
          {
            badge: '科技起源 · 2020 GPT-3',
            title: '一行代码不改，摆 1～3 个例子就突然开窍',
            body: '2020 年 GPT-3 论文发现少样本提示（Few-shot）现象：不用重新训练，只要在问题前放 1～3 个示范，模型就能当场悟出格式规矩；2022 年又发现“分步思考”（思维链）能大幅提升逻辑准确率。'
          },
          {
            badge: '进阶锦囊 · 双样例',
            title: '改不掉某个坏毛病？摆“一好一坏”两张牌',
            body: '如果小模型总爱写“积极推进相关工作”这类套话，直接并排贴一行“合格示范”和一行“严禁出现的废话写法”，再木讷的小模型也能一秒避坑。'
          }
        ]
      },
      {
        id: 'ch02-kp3',
        shortTab: '3. 修枝剪刀',
        title: '答歪了别在楼下吵架，回一楼“修枝重发”',
        tag: '纠偏边界',
        summary: '在错答案底下连喊五遍“不要爬山”，只会让课桌堆满“爬山”和错草稿；直接编辑第 1 条重发才最快。',
        io: {
          input: ['错版后继续追骂 vs 点小铅笔改第 1 条重发'],
          output: ['越改越乱的歪楼 vs 一秒清静的干净新答案'],
          boundary: ['连续追问超 2 轮仍不满意，继续聊收益为负', '想不全条件时，可让它“先问我 3 个问题再动手”']
        },
        simulator: 'ch02-prune-branch',
        simulatorLead: 'AI 给老人孩子排了陡坡爬山行程！试试分别点“继续往下骂”和“剪掉歪树枝重发”，亲眼看差别：',
        deepDive: [
          {
            badge: '偷懒妙招 · 反客为主',
            title: '自己也想不全条件？让它先考你 3 道题',
            body: '在提问末尾加一句：“先别急着出最终结果！如果信息不够全，请先向我提 3 个最要紧的确认问题，等我答完你再动手。”做三道简答题，原料积木就自动补齐了。'
          }
        ]
      }
    ],
    practice: {
      id: 'ch02-practice',
      shortTab: '模拟练习',
      title: '通关实战：从 7 张卡片里挑出正确积木，驯服慢模型',
      leadKid: '桌面混进了 3 张会害机器人“剧透答案或说废话”的坑卡！挑出真正有效的 4 张积木拼成委托单，点运行测试。',
      leadAdult: '要把一团乱麻的周六活动群聊整理成可直接照办的行动表。桌上有 7 张备选指令卡（含 3 张坑卡），挑出正确的 4 张喂给慢模型测试！',
      kind: 'ch02-prompt-forge'
    }
  }
}

export const MICRO_COURSE_LESSONS: Record<string, MicroCourseLesson> = {
  ...CORE_LESSONS,
  ...EXTRA_LESSONS
}
