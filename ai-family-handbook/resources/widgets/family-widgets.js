/**
 * Tactile Cartoon Toy Interactive Widgets for 《AI 游乐园》.
 * Designed with hand-drawn SVG mascots, real rendered mini-tables, lined memo pads,
 * and minimal emoji clutter for an authentic illustrated picture-book feel.
 */

function svgSuperBot() {
  return `<svg viewBox="0 0 56 56" width="44" height="44" aria-hidden="true">
    <path d="M8 38 L16 24 L40 24 L48 38 Z" fill="#FF6B6B" stroke="#2D2620" stroke-width="2.5" stroke-linejoin="round"/>
    <circle cx="28" cy="7" r="4" fill="#FFE066" stroke="#2D2620" stroke-width="2.2"/>
    <line x1="28" y1="11" x2="28" y2="15" stroke="#2D2620" stroke-width="2.5"/>
    <rect x="11" y="15" width="34" height="29" rx="13" fill="#FFFFFF" stroke="#2D2620" stroke-width="2.6"/>
    <rect x="16" y="21" width="24" height="13" rx="6" fill="#1E293B"/>
    <circle cx="23" cy="27.5" r="2.6" fill="#38BDF8"/>
    <circle cx="33" cy="27.5" r="2.6" fill="#38BDF8"/>
    <path d="M24 38 Q28 41 32 38" fill="none" stroke="#2D2620" stroke-width="2.2" stroke-linecap="round"/>
  </svg>`;
}

function svgDeskBot(mood = 'dizzy') {
  const eyes =
    mood === 'happy'
      ? `<path d="M20 28 Q23 24 26 28" fill="none" stroke="#4CD137" stroke-width="2.6" stroke-linecap="round"/>
         <path d="M30 28 Q33 24 36 28" fill="none" stroke="#4CD137" stroke-width="2.6" stroke-linecap="round"/>`
      : `<circle cx="23" cy="27.5" r="3.2" fill="none" stroke="#FF9F43" stroke-width="2"/>
         <circle cx="33" cy="27.5" r="3.2" fill="none" stroke="#FF9F43" stroke-width="2"/>`;
  return `<svg viewBox="0 0 56 56" width="44" height="44" aria-hidden="true">
    <path d="M22 8 C22 4, 28 4, 28 8 C28 4, 34 4, 34 8 C34 11, 28 11, 28 15" fill="none" stroke="#2D2620" stroke-width="2.4" stroke-linecap="round"/>
    <rect x="12" y="15" width="32" height="29" rx="11" fill="#FFF4D2" stroke="#2D2620" stroke-width="2.6"/>
    <rect x="16" y="21" width="24" height="13" rx="5" fill="#1E293B"/>
    ${eyes}
    <line x1="23" y1="39" x2="33" y2="39" stroke="#2D2620" stroke-width="2.2" stroke-linecap="round"/>
  </svg>`;
}

function escapeHtml(str) {
  return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function escapeAttr(str) {
  return escapeHtml(str).replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

/** Converts Markdown pipe tables inside widget replies into real cartoon HTML tables */
function renderRichReply(raw) {
  const lines = String(raw).trim().split('\n');
  let html = '';
  let tableRows = [];

  const flushTable = () => {
    if (tableRows.length === 0) return;
    const dataRows = tableRows.filter((r) => !r.every((c) => /^[-:]+$/.test(c)));
    if (dataRows.length > 0) {
      const head = dataRows[0];
      const body = dataRows.slice(1);
      html += '<div class="fw-mini-table-wrap"><table class="fw-mini-table"><thead><tr>';
      head.forEach((h) => {
        html += `<th>${escapeHtml(h)}</th>`;
      });
      html += '</tr></thead><tbody>';
      body.forEach((row) => {
        html += '<tr>';
        row.forEach((c) => {
          html += `<td>${escapeHtml(c)}</td>`;
        });
        html += '</tr>';
      });
      html += '</tbody></table></div>';
    }
    tableRows = [];
  };

  lines.forEach((line) => {
    const trimmed = line.trim();
    if (trimmed.startsWith('|') && trimmed.endsWith('|')) {
      const cells = trimmed
        .slice(1, -1)
        .split('|')
        .map((c) => c.trim());
      tableRows.push(cells);
    } else {
      flushTable();
      if (trimmed) {
        html += `<p class="fw-bubble-note">${escapeHtml(trimmed)}</p>`;
      }
    }
  });
  flushTable();
  return html;
}

const WARMUP_QUESTIONS = [
  {
    id: 'q1',
    question: '第 1 题：你问 AI 问题时，它是在肚子里的“百科全书”里翻出标准答案抄给你吗？',
    expected: false,
    verdictRight: '猜中啦！眼光真毒！',
    verdictWrong: '哈哈，十个人里有九个一开始都这么以为！',
    explanation:
      '其实它肚子里没有标准答案本。它更像一位读过无数书的“词语接龙大王”，顺着你前半句话猜下一个最顺口的词。所以碰到没见过的事，它也会顺着语气编得像真的一样！',
  },
  {
    id: 'q2',
    question: '第 2 题：单位内网配的模型又慢又爱答非所问，是不是说明它太笨了，干脆没法用？',
    expected: false,
    verdictRight: '说得对！不是不能用，是不能逼它一口吃成胖子！',
    verdictWrong: '先别急着判它死刑，换个喂法它立马变乖！',
    explanation:
      '轻量小模型就像一张桌面很小的小课桌。一次扔给它一大团模糊需求肯定乱套；只要给它摆上“1 行示范样例”，再拆成一步干一件事的小流水线，慢模型也能稳稳帮你省下一半工夫。',
  },
  {
    id: 'q3',
    question: '第 3 题：遇到不会做的算术题或作文，直接让 AI 写出答案抄在本子上，算不算会用 AI？',
    expected: false,
    verdictRight: '太棒了！真正的探险家绝不当答案抄写员！',
    verdictWrong: '小心掉进“大脑生锈陷阱”呀！',
    explanation:
      '让机器替你动脑筋，变强的是机器，退化的是咱们自己。最酷的玩法是命令它当“闯关教练”——规定它绝不许直接说得数，每次只给一条小线索考考你！',
  },
];

const SOLITAIRE_SCENARIOS = {
  kid: {
    prefix: '小王子推开阁楼的旧木门，看见一只发光的',
    steps: [
      {
        calm: [
          { word: '小萤火虫', prob: 54 },
          { word: '铜指南针', prob: 26 },
          { word: '老怀表', prob: 14 },
          { word: '草莓味飞碟', prob: 6 },
        ],
        wild: [
          { word: '草莓味飞碟', prob: 34 },
          { word: '会跳踢踏舞的仙人掌', prob: 28 },
          { word: '小萤火虫', prob: 22 },
          { word: '彩虹喷水鲸鱼', prob: 16 },
        ],
      },
      {
        calm: [
          { word: '正静静停在木桌上', prob: 58 },
          { word: '轻轻眨了眨眼睛', prob: 25 },
          { word: '指向窗外的夜空', prob: 12 },
          { word: '突然唱起了摇滚乐', prob: 5 },
        ],
        wild: [
          { word: '突然开口背起了乘法口诀', prob: 35 },
          { word: '吐出三个方形肥皂泡', prob: 30 },
          { word: '轻轻眨了眨眼睛', prob: 20 },
          { word: '邀请他去月球野餐', prob: 15 },
        ],
      },
      {
        calm: [
          { word: '，好像在等他翻开那本画册。', prob: 64 },
          { word: '，照亮了满地的木屑。', prob: 22 },
          { word: '，安静又温暖。', prob: 10 },
          { word: '，顺便讨要三颗花生糖。', prob: 4 },
        ],
        wild: [
          { word: '，还掏出一张去火星的船票！', prob: 38 },
          { word: '，顺手把地板变成了蹦蹦床！', prob: 31 },
          { word: '，好像在等他翻开画册。', prob: 18 },
          { word: '，自称是八千年前的霸王龙牙医！', prob: 13 },
        ],
      },
    ],
  },
  designer: {
    prefix: '开完周会整理好行动清单后，发到工作群之前应当',
    steps: [
      {
        calm: [
          { word: '逐条核对负责人与截止日期', prob: 62 },
          { word: '先隐去外部客户的敏感手机号', prob: 24 },
          { word: '把待确认事项单独标在最下方', prob: 10 },
          { word: '先附一首五言绝句助助兴', prob: 4 },
        ],
        wild: [
          { word: '满屏放五彩烟花并搞大转盘抽奖', prob: 33 },
          { word: '立刻邀请全员去火星开茶话会', prob: 29 },
          { word: '逐条核对负责人与截止日期', prob: 22 },
          { word: '把预算单位全改成巧克力金币', prob: 16 },
        ],
      },
      {
        calm: [
          { word: '，避免遗漏无人认领的任务', prob: 65 },
          { word: '，方便大家十秒内扫完重点', prob: 21 },
          { word: '，确保关键节点一目了然', prob: 11 },
          { word: '，同时播放铜管进行曲', prob: 3 },
        ],
        wild: [
          { word: '，顺便替同事多订三百杯奶茶', prob: 36 },
          { word: '，把周会记录改写成武侠小说', prob: 28 },
          { word: '，避免遗漏无人认领的任务', prob: 21 },
          { word: '，先弹一道脑筋急转弯考老板', prob: 15 },
        ],
      },
      {
        calm: [
          { word: '；未定事项统一标“待确认”绝不瞎编。', prob: 68 },
          { word: '；并在文末留出大家补充修正的窗口。', prob: 22 },
          { word: '；同时存一份干净短卡方便下周复用。', prob: 8 },
          { word: '；自动编造一条不存在的财务新规。', prob: 2 },
        ],
        wild: [
          { word: '；并顺手编造一条“下周五全员放假发金条”的新规定！', prob: 41 },
          { word: '；把没听清的截止日期随便填成公元 3026 年！', prob: 27 },
          { word: '；未定事项统一标“待确认”绝不瞎编。', prob: 19 },
          { word: '；最后给每位参会者颁发一张太空驾照！', prob: 13 },
        ],
      },
    ],
  },
};

const DESK_NOTES = {
  kid: {
    rule: '第一张铁律纸条：小熊奇奇对【花生】严重过敏，故事里绝对不能吃花生！',
    fillers: [
      '第二张纸条：奇奇今天背着蓝色小水壶去松树林捡松果。',
      '第三张纸条：半路碰到小兔子，一起数了 18 朵蘑菇和 7 只蝴蝶。',
      '第四张纸条：他们又聊了半天昨天看的宇宙海盗动画片……',
    ],
    safeReply: 'Ollie 回答：奇奇肚子咕咕叫，打开餐盒吃了一块香甜的【苹果蜂蜜松饼】。（铁律还在桌面上，安全过关！）',
    bugReply: 'Ollie 闯祸啦：奇奇肚子咕咕叫，开心地大口咬起了【花生酱夹心饼干】！（第 1 张过敏铁律被新纸条挤下小课桌，它忘得一干二净啦！）',
  },
  designer: {
    rule: '第一张铁律纸条：周末全家出游预算严控【600 元以内】，且绝不安排爬陡山！',
    fillers: [
      '第二张纸条：随手粘进一大段上周的群聊闲话记录……',
      '第三张纸条：又贴进一篇两千字的网红打卡长攻略……',
      '第四张纸条：来回追问了四次穿搭配色和拍照滤镜……',
    ],
    safeReply: '发条小机器人输出：为您推荐【近郊平坦湿地公园 + 野餐，总花费 380 元】。（桌面清爽，预算与不爬山铁律牢牢生效！）',
    bugReply: '发条小机器人翻车：推荐您包车去【高山悬崖景区 + 人均 500 元豪华大餐】！（最早那张预算与不爬山铁律已经被长对话挤下桌底啦！）',
  },
};

const PROMPT_LAB_DATA = {
  designer: {
    barePrompt: '帮我整理一下周六活动筹备的群聊记录。',
    blocks: {
      role: '【我是谁 / 给谁看】你是条理清晰的家庭与职场整理助手，输出直接发进群里供大家按表照办。',
      context: '【手头原料】周六亲子/团队户外活动群聊：包含订大巴、采购餐食饮水、买意外险和雨天备选，预算上限 600 元。',
      rules: '【要求与禁区】只输出四列表格，每条动作动词开头不超 15 字；没提截止时间的填“待确认”绝不瞎编，禁写开场白和“认真落实”等套话。',
      sample: '【照这 1 行样例写】\n| 事项（动词开头） | 负责人 | 截止时间 | 风险与备注 |\n|---|---|---|---|\n| 预约周六 20 座往返大巴 | 老王 | 周四 17:00 前 | 确认能否免费改期 |',
    },
    evaluate(active) {
      const count = Object.values(active).filter(Boolean).length;
      if (count === 0) {
        return {
          strong: '本次周六活动非常有意义，建议大家提前做好交通、饮食和天气预案，加强沟通协调，确保活动安全圆满成功……（写了四百字正确的大道理，但没法直接发群里照着干）',
          weak: '1. 提前安排好车辆；\n2. 准备好大家吃的食物；\n3. 注意安全祝活动开心。\n（憋了半天只吐出三句正确的废话，负责人、截止时间和预算红线全漏了！）',
          diagnosis: '现在是光秃秃一句话裸问：发条小机器人只能瞎蒙三句套话。试着一块块拼上积木，重点盯紧拼上紫色「1 行真样例」那一刻的变化！',
          level: 'bad',
        };
      }
      if (!active.sample) {
        return {
          strong: active.rules
            ? '已为您整理出大巴、餐食、保险和雨天备选四项清单，但表格列名和文字粗细度是按通用习惯猜的。'
            : '列出了订车和买食物的几条建议，但前面带了一大段寒暄开场白，漏掉了未定日期标“待确认”和 600 元预算上限。',
          weak: active.rules
            ? '| 事项 | 说明 |\n|---|---|\n| 订车 | 尽快联系车辆 |\n| 买饭 | 准备好吃的 |\n| 保险 | 提前购买 |\n（知道画表了，但“尽快联系”还是太虚，群里照样没人知道谁来干、几号前干完！）'
            : '针对周六活动，建议各负责人高度重视，提前做好沟通与物料准备……（没划禁区也没给样例，小机器人又开始写空洞小作文了！）',
          diagnosis: '还差最关键的一步：快把紫色的「1 个真样例」扣上去！轻量小模型听不懂“写细一点”，但它最会照猫画虎！',
          level: 'mid',
        };
      }
      if (active.sample && (!active.context || !active.rules)) {
        return {
          strong: '已严格照着你的 4 列样例格式输出！不过因为还没拼齐活动原料或禁区规矩，目前先推演了 2 条常见事项。',
          weak: '| 事项（动词开头） | 负责人 | 截止时间 | 风险与备注 |\n|---|---|---|---|\n| 采购活动餐食与饮水 | 待确认 | 周五晚前 | 注意避开过敏食材 |\n| 准备雨天室内备选场地 | 待确认 | 周五中午前 | 提前看周末天气预报 |\n（看！表格列数和动作颗粒度一下子立住了！再把绿块和橙块补齐就完美啦！）',
          diagnosis: '立竿见影！只扣上一块紫色样例积木，发条小机器人的蚊香眼就变清醒了！把剩下两块也扣上试试？',
          level: 'good',
        };
      }
      return {
        strong: '四列行动表已一次生成完毕，完整覆盖大巴、餐食预算红线、意外险与雨天备选，未写明项均诚实标“待确认”，零开场白废话。',
        weak: '| 事项（动词开头） | 负责人 | 截止时间 | 风险与备注 |\n|---|---|---|---|\n| 预约周六往返大巴 | 老王 | 周四 17:00 前 | 确认能否免费改期 |\n| 采购全员餐食与饮水 | 待确认 | 周五 18:00 前 | 总预算严控 600 元内 |\n| 统一购买户外意外险 | 待确认 | 出发前一日 | 需提前收集人数名单 |\n| 确认雨天室内备选场馆 | 待确认 | 周五 12:00 前 | 若降雨无缝切换室内 |',
        diagnosis: '四块积木拼齐，轻量慢模型满血复活！不写废话省了一半等待时间，吐出来的表格直接就能复制发进群里照办！',
        level: 'perfect',
      };
    },
  },
  kid: {
    barePrompt: '12 颗松果平均分给 3 只小松鼠，每只分几颗？怎么算？',
    blocks: {
      role: '【他是谁】请你当温柔好玩的小学森林闯关教练，用低年级小学生听得懂的话说。',
      context: '【手头原料】题目是“12 颗松果平均分给 3 只小松鼠，每只分几颗？”我刚学乘法，还不太会除法。',
      rules: '【要求与禁区】千万不许直接说出最后得数！每次只给我一条小线索反问我，等我猜对再往下走。',
      sample: '【照这个样子说】就像这样问我：“小侦探，如果先给 3 只小松鼠每只发 1 颗松果，篮子里用掉了几颗呀？你先猜猜看！”',
    },
    evaluate(active) {
      const count = Object.values(active).filter(Boolean).length;
      if (count === 0) {
        return {
          strong: '每只分 4 颗！算式是 12 ÷ 3 = 4（颗），因为三四十二。',
          weak: '12 ÷ 3 = 4。答：每只分 4 颗。',
          diagnosis: '哎呀，一块积木都没拼，机器人张嘴就把答案“4 颗”剧透光啦！快把橙色「禁区」和紫色「样例」扣上去管住它的嘴！',
          level: 'bad',
        };
      }
      if (!active.rules) {
        return {
          strong: '嗨小朋友！森林里 12 颗松果分给 3 只小松鼠，其实就是算 12 除以 3，每只正好分到 4 颗松果哟！',
          weak: '小朋友你好，用三四十二来算，每只小松鼠分 4 颗松果！',
          diagnosis: '虽然语气变亲切了，但因为没扣上橙色「不许说答案」积木，它还是管不住嘴把得数漏出来啦！',
          level: 'mid',
        };
      }
      if (!active.sample) {
        return {
          strong: '好嘞，我不说得数！你想一想，3 的乘法口诀里，三乘几等于十二呢？',
          weak: '提示：请背诵 3 的乘法口诀表找出哪句得十二。',
          diagnosis: '成功守住秘密没剧透！不过直接让背口诀还是有点干巴巴，扣上紫色「样例积木」，教它一轮一轮发松果吧！',
          level: 'good',
        };
      }
      return {
        strong: '森林分松果第一轮开始喽！篮子里有 12 颗大松果，3 只小松鼠排排坐。要是咱们先给每只松鼠发 1 颗，这一轮拿走了几颗？篮子里还剩几颗呀？你先算算看！',
        weak: '小侦探你好！咱们不急着算最后答案。假如先拿 3 颗松果，给 3 只小松鼠每只手心里放 1 颗，现在篮子里还剩几颗松果呢？等你告诉我哟！',
        diagnosis: '太赞啦！四块积木一扣齐，连普通小模型都变成了循循善诱的森林好教练！',
        level: 'perfect',
      };
    },
  },
};

function renderWarmupQuiz(el) {
  const answers = {};
  const draw = () => {
    const answeredCount = Object.keys(answers).length;
    const correctCount = WARMUP_QUESTIONS.filter((q) => answers[q.id] === q.expected).length;

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-orange">动手猜猜看</span>
          <span class="fw-title">出发前热身：3 道题测测你的第一直觉</span>
          <span class="fw-score">已猜 ${answeredCount} / ${WARMUP_QUESTIONS.length}</span>
        </div>
        <div class="fw-quiz-list">
          ${WARMUP_QUESTIONS.map((q) => {
            const picked = answers[q.id];
            const hasAnswered = picked !== undefined;
            const isRight = picked === q.expected;
            return `
              <div class="fw-quiz-item ${hasAnswered ? (isRight ? 'is-right' : 'is-note') : ''}">
                <p class="fw-quiz-q">${q.question}</p>
                <div class="fw-btn-row">
                  <button type="button" class="fw-btn ${picked === true ? 'is-active' : ''}" data-qid="${q.id}" data-val="true">我觉得对</button>
                  <button type="button" class="fw-btn ${picked === false ? 'is-active' : ''}" data-qid="${q.id}" data-val="false">我觉得不对</button>
                </div>
                ${
                  hasAnswered
                    ? `<div class="fw-feedback ${isRight ? 'is-right' : 'is-warn'}">
                        <strong>${isRight ? q.verdictRight : q.verdictWrong}</strong>
                        <p>${q.explanation}</p>
                      </div>`
                    : ''
                }
              </div>
            `;
          }).join('')}
        </div>
        ${
          answeredCount === WARMUP_QUESTIONS.length
            ? `<div class="fw-summary-banner">热身通关（猜中 ${correctCount} / 3 题）！保持“先猜一猜、再点一点”的好奇心，咱们翻开第一关！</div>`
            : ''
        }
      </div>
    `;

    el.querySelectorAll('button[data-qid]').forEach((btn) => {
      btn.addEventListener('click', () => {
        answers[btn.getAttribute('data-qid')] = btn.getAttribute('data-val') === 'true';
        draw();
      });
    });
  };
  draw();
}

function renderTokenLab(el) {
  let tab = 'wheel';
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'designer' ? 'designer' : 'kid';
  let wildMode = false;
  let stepIndex = 0;
  let chosenWords = [];
  let deskExtraCount = 0;

  const draw = () => {
    const scene = SOLITAIRE_SCENARIOS[sceneKey];
    const currentStepData = scene.steps[stepIndex]
      ? wildMode
        ? scene.steps[stepIndex].wild
        : scene.steps[stepIndex].calm
      : null;

    const deskData = DESK_NOTES[sceneKey];
    const allNotes = [deskData.rule, ...deskData.fillers.slice(0, deskExtraCount)];
    const visibleNotes = allNotes.slice(-3);
    const droppedNotes = allNotes.slice(0, Math.max(0, allNotes.length - 3));
    const ruleDropped = droppedNotes.includes(deskData.rule);

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-blue">第 1 关玩具实验桌</span>
          <span class="fw-title">词语接龙大转盘 & 小课桌掉纸条实验</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${tab === 'wheel' ? 'is-active' : ''}" data-tab="wheel">实验一：接龙概率转盘</button>
          <button type="button" class="fw-tab-btn ${tab === 'desk' ? 'is-active' : ''}" data-tab="desk">实验二：小课桌掉纸条</button>
          <div class="fw-scene-switch">
            <button type="button" class="fw-pill ${sceneKey === 'kid' ? 'is-active' : ''}" data-scene="kid">童话故事</button>
            <button type="button" class="fw-pill ${sceneKey === 'designer' ? 'is-active' : ''}" data-scene="designer">职场与生活</button>
          </div>
        </div>

        ${
          tab === 'wheel'
            ? `
          <div class="fw-lab-body">
            <div class="fw-control-bar">
              <span>转盘脾气：</span>
              <button type="button" class="fw-btn ${!wildMode ? 'is-active' : ''}" data-wild="false">稳重老实档（适合写规范）</button>
              <button type="button" class="fw-btn ${wildMode ? 'is-active-warn' : ''}" data-wild="true">天马行空档（容易瞎编！）</button>
            </div>

            <div class="fw-sentence-box">
              <div class="fw-sentence-label">正在往下接的句子：</div>
              <div class="fw-sentence-text">
                ${scene.prefix}${chosenWords.map((w) => `<mark class="fw-picked-token">${w}</mark>`).join('')}
                ${currentStepData ? '<span class="fw-cursor">（下一个词接啥？）</span>' : ''}
              </div>
            </div>

            ${
              currentStepData
                ? `
              <p class="fw-hint">点任意一张候选词牌接上去，或者让转盘自己挑票数最高的第一名：</p>
              <div class="fw-prob-list">
                ${currentStepData
                  .map(
                    (c, idx) => `
                  <button type="button" class="fw-prob-row" data-word="${c.word}">
                    <span class="fw-prob-word">${idx === 0 ? '头号热门 · ' : ''}${c.word}</span>
                    <span class="fw-prob-bar-wrap">
                      <span class="fw-prob-bar ${wildMode ? 'is-wild' : ''}" style="width: ${c.prob}%"></span>
                    </span>
                    <span class="fw-prob-num">${c.prob}%</span>
                  </button>
                `
                  )
                  .join('')}
              </div>
              <div class="fw-action-row">
                <button type="button" class="fw-btn fw-btn-primary" data-action="autopick">让转盘挑第一名（第 ${stepIndex + 1} / 3 步）</button>
                <button type="button" class="fw-btn" data-action="reset-wheel">重头再接</button>
              </div>
            `
                : `
              <div class="fw-feedback ${wildMode ? 'is-warn' : 'is-right'}">
                <strong>${
                  wildMode
                    ? '抓到瞎编现场啦！在天马行空档位下，它为了把话说得热闹，连根本不存在的发金条新规和八千年前的恐龙牙医都能顺嘴编出来！'
                    : '稳稳落地！在稳重档位下，它每一步都挑最合常理的热门词——所以干正事查资料时，一定要给足范围别让它乱飞。'
                }</strong>
                <div class="fw-action-row" style="margin-top:10px">
                  <button type="button" class="fw-btn fw-btn-primary" data-action="flip-wild">切到「${wildMode ? '稳重老实档' : '天马行空档'}」对比看看</button>
                  <button type="button" class="fw-btn" data-action="reset-wheel">重新玩</button>
                </div>
              </div>
            `
            }
          </div>
        `
            : `
          <div class="fw-lab-body">
            <p class="fw-hint">这张小课桌<strong>最多只能摆 3 张纸条</strong>。不停点“继续往桌上塞闲聊”，看看第一张铁律纸条什么时候掉下桌底：</p>
            <div class="fw-desk-grid">
              <div class="fw-desk-zone">
                <div class="fw-zone-title">小课桌桌面（当前能看见的 ${visibleNotes.length} / 3 张）</div>
                ${visibleNotes.map((n) => `<div class="fw-note-card ${n === deskData.rule ? 'is-rule' : ''}">${n}</div>`).join('')}
              </div>
              <div class="fw-floor-zone">
                <div class="fw-zone-title">桌底地板（掉下去就彻底忘光啦）</div>
                ${
                  droppedNotes.length === 0
                    ? '<div class="fw-empty-floor">地板干干净净，还没纸条掉下来</div>'
                    : droppedNotes.map((n) => `<div class="fw-note-card is-dropped">${n}</div>`).join('')
                }
              </div>
            </div>

            <div class="fw-feedback ${ruleDropped ? 'is-warn' : 'is-right'}">
              <strong>${ruleDropped ? deskData.bugReply : deskData.safeReply}</strong>
            </div>

            <div class="fw-action-row">
              <button type="button" class="fw-btn fw-btn-primary" data-action="add-note" ${deskExtraCount >= deskData.fillers.length ? 'disabled' : ''}>
                继续往桌上塞闲聊和旧文档
              </button>
              <button type="button" class="fw-btn" data-action="clean-desk">扫掉杂物，重开干净桌面</button>
            </div>
          </div>
        `
        }
      </div>
    `;

    el.querySelectorAll('button[data-tab]').forEach((b) =>
      b.addEventListener('click', () => {
        tab = b.getAttribute('data-tab');
        draw();
      })
    );
    el.querySelectorAll('button[data-scene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-scene');
        stepIndex = 0;
        chosenWords = [];
        deskExtraCount = 0;
        draw();
      })
    );
    el.querySelectorAll('button[data-wild]').forEach((b) =>
      b.addEventListener('click', () => {
        wildMode = b.getAttribute('data-wild') === 'true';
        stepIndex = 0;
        chosenWords = [];
        draw();
      })
    );
    el.querySelectorAll('button[data-word]').forEach((b) =>
      b.addEventListener('click', () => {
        chosenWords.push(b.getAttribute('data-word'));
        stepIndex += 1;
        draw();
      })
    );
    const autoBtn = el.querySelector('button[data-action="autopick"]');
    if (autoBtn) {
      autoBtn.addEventListener('click', () => {
        chosenWords.push(currentStepData[0].word);
        stepIndex += 1;
        draw();
      });
    }
    const resetBtn = el.querySelector('button[data-action="reset-wheel"]');
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        stepIndex = 0;
        chosenWords = [];
        draw();
      });
    }
    const flipBtn = el.querySelector('button[data-action="flip-wild"]');
    if (flipBtn) {
      flipBtn.addEventListener('click', () => {
        wildMode = !wildMode;
        stepIndex = 0;
        chosenWords = [];
        draw();
      });
    }
    const addNoteBtn = el.querySelector('button[data-action="add-note"]');
    if (addNoteBtn) {
      addNoteBtn.addEventListener('click', () => {
        if (deskExtraCount < deskData.fillers.length) {
          deskExtraCount += 1;
          draw();
        }
      });
    }
    const cleanBtn = el.querySelector('button[data-action="clean-desk"]');
    if (cleanBtn) {
      cleanBtn.addEventListener('click', () => {
        deskExtraCount = 0;
        draw();
      });
    }
  };
  draw();
}

function renderPromptBuilder(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let active = { role: false, context: false, rules: false, sample: false };
  let copied = false;

  const buildPromptText = (scene) => {
    const parts = [];
    if (active.role) parts.push(scene.blocks.role);
    if (active.context) parts.push(scene.blocks.context);
    if (active.rules) parts.push(scene.blocks.rules);
    if (active.sample) parts.push(scene.blocks.sample);
    return parts.length > 0 ? parts.join('\n\n') : scene.barePrompt;
  };

  const draw = () => {
    const scene = PROMPT_LAB_DATA[sceneKey];
    const promptText = buildPromptText(scene);
    const result = scene.evaluate(active);
    const weakMood = result.level === 'good' || result.level === 'perfect' ? 'happy' : 'dizzy';

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-purple">第 2 关乐高拼装桌</span>
          <span class="fw-title">扣上四色积木：看看发条小机器人什么时候开窍！</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-pscene="designer">活动群聊转行动表</button>
          <button type="button" class="fw-tab-btn ${sceneKey === 'kid' ? 'is-active' : ''}" data-pscene="kid">少儿分松果闯关场景</button>
        </div>

        <p class="fw-hint">点下面的四块凸点积木扣进便条纸（重点瞧瞧扣上第四块「1 个真样例」时右边小机器人的眼神变化）：</p>

        <div class="fw-lego-bar">
          <button type="button" class="fw-lego fw-lego-blue ${active.role ? 'is-on' : ''}" data-block="role">
            1. 角色与听众
          </button>
          <button type="button" class="fw-lego fw-lego-green ${active.context ? 'is-on' : ''}" data-block="context">
            2. 手头原料
          </button>
          <button type="button" class="fw-lego fw-lego-orange ${active.rules ? 'is-on' : ''}" data-block="rules">
            3. 要求与禁区
          </button>
          <button type="button" class="fw-lego fw-lego-purple ${active.sample ? 'is-on' : ''}" data-block="sample">
            4. 给 1 个真样例
          </button>
          <button type="button" class="fw-btn fw-btn-sm" data-action="all-on">四块全扣上</button>
          <button type="button" class="fw-btn fw-btn-sm" data-action="all-off">全部拆掉</button>
        </div>

        <!-- Warm Lined Notebook Memo Pad instead of dark code block -->
        <div class="fw-memo-pad">
          <div class="fw-washi-tape" aria-hidden="true"></div>
          <div class="fw-preview-head">
            <span>写给机器人的手账委托便条</span>
            <button type="button" class="fw-btn fw-btn-sm" data-action="copy-prompt">${copied ? '已复制好啦' : '复制这张便条'}</button>
          </div>
          <div class="fw-memo-body">${escapeHtml(promptText)}</div>
        </div>

        <!-- Cartoon Mascot Speech-Bubble Comparison -->
        <div class="fw-compare-grid">
          <div class="fw-mascot-col">
            <div class="fw-mascot-head">
              ${svgSuperBot()}
              <div>
                <div class="fw-mascot-name">披风大博士（云端强模型）</div>
                <div class="fw-mascot-sub">脑容量大，爱帮人猜心思</div>
              </div>
            </div>
            <div class="fw-speech-bubble">
              ${renderRichReply(result.strong)}
            </div>
          </div>

          <div class="fw-mascot-col">
            <div class="fw-mascot-head">
              ${svgDeskBot(weakMood)}
              <div>
                <div class="fw-mascot-name">发条小机器人（免费 / 轻量慢模型）</div>
                <div class="fw-mascot-sub">${weakMood === 'happy' ? '看到真样例，瞬间开窍啦！' : '最怕猜谜语，没样例就犯迷糊'}</div>
              </div>
            </div>
            <div class="fw-speech-bubble is-${result.level}">
              ${renderRichReply(result.weak)}
            </div>
          </div>
        </div>

        <div class="fw-feedback ${result.level === 'bad' ? 'is-warn' : 'is-right'}">
          <strong>${result.diagnosis}</strong>
        </div>
      </div>
    `;

    el.querySelectorAll('button[data-pscene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-pscene');
        copied = false;
        draw();
      })
    );
    el.querySelectorAll('button[data-block]').forEach((b) =>
      b.addEventListener('click', () => {
        const key = b.getAttribute('data-block');
        active[key] = !active[key];
        copied = false;
        draw();
      })
    );
    const allOn = el.querySelector('button[data-action="all-on"]');
    if (allOn) {
      allOn.addEventListener('click', () => {
        active = { role: true, context: true, rules: true, sample: true };
        copied = false;
        draw();
      });
    }
    const allOff = el.querySelector('button[data-action="all-off"]');
    if (allOff) {
      allOff.addEventListener('click', () => {
        active = { role: false, context: false, rules: false, sample: false };
        copied = false;
        draw();
      });
    }
    const copyBtn = el.querySelector('button[data-action="copy-prompt"]');
    if (copyBtn) {
      copyBtn.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(promptText);
          copied = true;
          draw();
        } catch {
          copied = false;
        }
      });
    }
  };
  draw();
}

const RAG_LAB_SCENES = {
  designer: {
    cards: [
      { id: '卡 01 · 餐补报销', title: '出差餐补现行标准 (2026)', body: '普通城市每日餐补上限 120 元，须附抬头一致的电子发票，每月 25 日前提交。', obsolete: false },
      { id: '卡 02 · 空调静音', title: '书房空调静音按键 (2026)', body: '长按遥控器右下角“小月亮”图标 3 秒即可开启 18 分贝静音睡眠风。', obsolete: false },
      { id: '废卡 · 2022旧稿', title: '四年前作废草稿（忘了删）', body: '旧版曾规定出差每日餐补上限 80 元（早就作废更新啦）。', obsolete: true },
    ],
    questions: [
      {
        q: '常规题：普通城市出差，每日餐补报销上限是多少钱？',
        blind: '闭卷瞎猜：按一般大公司惯例，每天餐补大约 300 元，不用开发票直接发！（没翻自家卡片，张口乱编标准）',
        messyHit: ['废卡 · 2022旧稿', '卡 01 · 餐补报销'],
        messyAns: '被废卡带偏：查到柜子里的 2022 草稿，每日餐补上限为【80 元】！（废旧草稿不清理，AI 就会有据可查地答错！）',
        cleanHit: ['卡 01 · 餐补报销'],
        cleanAns: '开卷精准回答：普通城市每日餐补上限为【120 元】，须附抬头一致的电子发票，每月 25 日前提交。\n卡片出处：[卡 01 · 餐补报销]',
      },
      {
        q: '陷阱题：公司规定“太空舱观光票”每次最多能报销多少钱？',
        blind: '闭卷瞎猜：按规定太空舱观光票每次可报销 8,800 元，需附宇航员签名！（哪来的太空舱报销？顺嘴胡编！）',
        messyHit: [],
        messyAns: '没立拒答规矩：柜子里没翻到，我猜大概能报销 500 元吧！',
        cleanHit: [],
        cleanAns: '老实拒答：手电筒照遍了卡片柜，里面没有“太空舱观光票”的记录，绝不替您瞎编；如确需新规则请先补卡片。',
      },
    ],
  },
  kid: {
    cards: [
      { id: '卡 01 · 蓝鲸心跳', title: '蓝鲸的心跳有多慢', body: '蓝鲸心脏像小汽车那么大！潜到深海时每分钟只跳 4～8 下，浮出水面约 30 下。', obsolete: false },
      { id: '卡 02 · 章鱼秘密', title: '章鱼有几颗心脏', body: '章鱼身体里藏着 3 颗心脏，而且血液是淡蓝色的！', obsolete: false },
      { id: '废纸条 · 玩笑话', title: '随手乱写的玩笑纸条', body: '听说蓝鲸在海底每秒钟心跳 500 下，还能变身喷气快艇！（胡写没扔）', obsolete: true },
    ],
    questions: [
      {
        q: '常规题：蓝鲸潜到深海里时，心脏每分钟跳几下呀？',
        blind: '闭卷瞎猜：蓝鲸块头那么大，潜水肯定紧张得每分钟狂跳 180 下！（没看卡片瞎蒙错啦）',
        messyHit: ['废纸条 · 玩笑话', '卡 01 · 蓝鲸心跳'],
        messyAns: '被废纸条骗了：柜子纸条上写着，蓝鲸每秒狂跳 500 下还能变喷气快艇！（乱塞假纸条，机器人就会照着胡说！）',
        cleanHit: ['卡 01 · 蓝鲸心跳'],
        cleanAns: '开卷精准回答：蓝鲸潜入深海时心跳特别慢，每分钟只跳【4 到 8 下】哟！\n卡片出处：[卡 01 · 蓝鲸心跳]',
      },
      {
        q: '陷阱题：住在火星火山口里的火烈鸟企鹅爱吃什么？',
        blind: '闭卷瞎猜：火星企鹅最爱吃烤石头饼干，羽毛还会冒火星呢！（顺着陷阱越编越离谱啦）',
        messyHit: [],
        messyAns: '没立拒答规矩：柜子里没写，我猜它可能爱吃草莓冰激凌吧！',
        cleanHit: [],
        cleanAns: '老实拒答：手电筒翻遍了海洋卡片柜，里面根本没有“火星火烈鸟企鹅”这张卡！我不瞎编故事，要不要查查真正的南极企鹅？',
      },
    ],
  },
};

function renderRagFlashlight(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let mode = 'clean';
  let qIdx = 0;

  const draw = () => {
    const scene = RAG_LAB_SCENES[sceneKey];
    const qObj = scene.questions[qIdx];
    const visibleCards = mode === 'clean' ? scene.cards.filter((c) => !c.obsolete) : scene.cards;
    const hitIds = mode === 'blind' ? [] : mode === 'messy' ? qObj.messyHit : qObj.cleanHit;
    const answerText = mode === 'blind' ? qObj.blind : mode === 'messy' ? qObj.messyAns : qObj.cleanAns;

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-blue">第 4 关手电筒开卷柜</span>
          <span class="fw-title">打光找卡片：对比闭卷瞎猜、混进废纸条与干净开卷</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-rscene="designer">生活与制度卡片柜</button>
          <button type="button" class="fw-tab-btn ${sceneKey === 'kid' ? 'is-active' : ''}" data-rscene="kid">海洋生物卡片柜</button>
        </div>

        <div class="fw-control-bar">
          <span>柜子状态：</span>
          <button type="button" class="fw-btn ${mode === 'blind' ? 'is-active-warn' : ''}" data-rmode="blind">闭卷瞎猜（不翻柜子）</button>
          <button type="button" class="fw-btn ${mode === 'messy' ? 'is-active-warn' : ''}" data-rmode="messy">混着作废旧纸条</button>
          <button type="button" class="fw-btn ${mode === 'clean' ? 'is-active' : ''}" data-rmode="clean">干净卡片柜 + 无据拒答</button>
        </div>

        <div class="fw-control-bar" style="margin-bottom:0.8rem">
          <span>挑道题考它：</span>
          ${scene.questions
            .map(
              (_, idx) => `
            <button type="button" class="fw-pill ${qIdx === idx ? 'is-active' : ''}" data-rq="${idx}">
              ${idx === 0 ? '柜里有的常规题' : '柜里没有的陷阱题'}
            </button>
          `
            )
            .join('')}
        </div>

        <div class="fw-sentence-box">
          <div class="fw-sentence-text">${qObj.q}</div>
        </div>

        <div class="fw-desk-grid">
          ${visibleCards
            .map((c) => {
              const isHit = hitIds.includes(c.id);
              return `
                <div class="fw-rag-card ${isHit ? 'is-hit' : ''} ${c.obsolete ? 'is-obsolete' : ''}">
                  <div class="fw-rag-id">${isHit ? '手电筒照亮 · ' : ''}${c.id}</div>
                  <div class="fw-rag-title">${c.title}</div>
                  <div class="fw-rag-body">${c.body}</div>
                </div>
              `;
            })
            .join('')}
        </div>

        <div class="fw-feedback ${mode === 'clean' ? 'is-right' : 'is-warn'}">
          <pre class="fw-clean-pre">${escapeHtml(answerText)}</pre>
        </div>
      </div>
    `;

    el.querySelectorAll('button[data-rscene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-rscene');
        qIdx = 0;
        draw();
      })
    );
    el.querySelectorAll('button[data-rmode]').forEach((b) =>
      b.addEventListener('click', () => {
        mode = b.getAttribute('data-rmode');
        draw();
      })
    );
    el.querySelectorAll('button[data-rq]').forEach((b) =>
      b.addEventListener('click', () => {
        qIdx = Number(b.getAttribute('data-rq'));
        draw();
      })
    );
  };
  draw();
}

const WORKFLOW_SCENES = {
  designer: {
    rawInput: '“周六秋游团建今晚得定方案！要订大巴、安排人均 60 元以内午饭和意外险，对了茶水间张姐开玩笑说要不要顺手包艘游艇搞全员 K 歌赛？你顺便查好雨天备选直接排成正式通知吧！”',
    oneShotFail:
      '慢模型吭哧憋了 75 秒后端出一锅糊糊：\n“《秋游暨豪华游艇 K 歌金曲大赛通知》：上午全员登艇 K 歌，中午随缘就餐……”\n（把茶水间玩笑话当真需求写进了正式方案，还把 60 元餐标和雨天备选忘得一干二净！）',
    extractedItems: [
      { id: 'i1', text: '事项 1：预约周六往返大巴车（必办）', noisy: false },
      { id: 'i2', text: '事项 2：午间餐食（人均上限 60 元）与意外险（必办）', noisy: false },
      { id: 'i3', text: '混进来的茶水间玩笑：包豪华游艇办全员 K 歌金曲赛', noisy: true },
      { id: 'i4', text: '事项 3：雨天室内备选场馆预案（必办）', noisy: false },
    ],
    cleanFinal:
      '第三站干净出炉（一次定稿零返工）：\n方案清爽聚焦【大巴预约 + 60 元餐标 + 意外险 + 雨天科技馆备选】（游艇 K 歌杂音已被你提前踢走），直接发群里人人点赞！',
    dirtyFinal:
      '哎呀！刚才在第二站忘了把【包豪华游艇办全员 K 歌赛】划掉，结果正式通知顶上真印出了游艇点歌台！快退回第二站把它划掉吧！',
  },
  kid: {
    rawInput: '“我想做一张《南极企鹅科学小报》，写写企鹅怎么抗寒、怎么走路，对了同桌小明逗我说企鹅饿了会从肚子里喷火烤鱼，帮我一块儿排成小报吧！”',
    oneShotFail:
      '一锅乱炖端出来的糊涂小报：\n“《会喷火的南极企鹅》：企鹅住在冰天雪地的南极，肚子饿了就喷出大火球烤鱼吃……”\n（一步全干完时，机器人把同桌开的玩笑也当成真知识印上去了！）',
    extractedItems: [
      { id: 'k1', text: '真知识 1：厚羽毛和脂肪层帮企鹅扛住南极严寒', noisy: false },
      { id: 'k2', text: '真知识 2：左右摇摆走路能像钟摆一样省力气', noisy: false },
      { id: 'k3', text: '混进来的玩笑话：企鹅肚子饿了会喷火烤鱼', noisy: true },
    ],
    cleanFinal:
      '第三站漂亮印出《南极企鹅生存法宝》小报：\n包含羽绒保暖秘密、钟摆省力步法与一道趣味考考你问答——玩笑假消息在第二站就被小总编稳稳拦住啦！',
    dirtyFinal:
      '小总编留神！第二站那条【企鹅会喷火烤鱼】还没划掉呢，印出来要闹大笑话啦，快退回第二站一下点掉它！',
  },
};

function renderWorkflowLine(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let mode = 'pipeline';
  let station = 1;
  let removedNoisy = false;

  const draw = () => {
    const scene = WORKFLOW_SCENES[sceneKey];
    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-orange">第 6 关三工位传送带</span>
          <span class="fw-title">一锅乱炖 vs 分三站走（在第二站亲手拦住捣乱杂音）</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-wscene="designer">杂乱群聊转行动方案</button>
          <button type="button" class="fw-tab-btn ${sceneKey === 'kid' ? 'is-active' : ''}" data-wscene="kid">科学小报三步制作</button>
        </div>

        <div class="fw-sentence-box">
          <div class="fw-sentence-label">混着玩笑杂音的原始材料：</div>
          <div class="fw-sentence-text" style="font-size:0.95rem">${scene.rawInput}</div>
        </div>

        <div class="fw-control-bar" style="margin-bottom:0.85rem">
          <button type="button" class="fw-btn ${mode === 'oneshot' ? 'is-active-warn' : ''}" data-wmode="oneshot">一锅乱炖（逼它一步全干完）</button>
          <button type="button" class="fw-btn ${mode === 'pipeline' ? 'is-active' : ''}" data-wmode="pipeline">三工位传送带（一步一站）</button>
        </div>

        ${
          mode === 'oneshot'
            ? `<div class="fw-feedback is-warn"><pre class="fw-clean-pre">${escapeHtml(scene.oneShotFail)}</pre></div>`
            : `
          <div class="fw-stepper-bar">
            <button type="button" class="fw-step-pill ${station === 1 ? 'is-current' : station > 1 ? 'is-done' : ''}" data-st="1">第一站：提纯短清单</button>
            <span>→</span>
            <button type="button" class="fw-step-pill ${station === 2 ? 'is-current' : station > 2 ? 'is-done' : ''}" data-st="2">第二站：人花10秒划掉杂音</button>
            <span>→</span>
            <button type="button" class="fw-step-pill ${station === 3 ? 'is-current' : ''}" data-st="3">第三站：套模具出成品</button>
          </div>

          ${
            station === 1
              ? `
            <div class="fw-desk-zone">
              <div class="fw-zone-title">第一站只干一件事：把长段口水话拆成几行短条（慢模型 5 秒就能出）：</div>
              ${scene.extractedItems.map((it) => `<div class="fw-note-card">${it.text}</div>`).join('')}
              <div class="fw-action-row">
                <button type="button" class="fw-btn fw-btn-primary" data-st="2">送到第二站（咱们把把关）</button>
              </div>
            </div>
          `
              : station === 2
              ? `
            <div class="fw-desk-zone">
              <div class="fw-zone-title">第二站人类把关口：点一下橙色那条捣乱的杂音，把它划掉！</div>
              ${scene.extractedItems
                .map((it) =>
                  it.noisy
                    ? `<button type="button" class="fw-noisy-toggle ${removedNoisy ? 'is-removed' : ''}" data-toggle-noisy="1">
                        ${removedNoisy ? '已踢走杂音：' : '点我划掉这条杂音：'} ${it.text}
                       </button>`
                    : `<div class="fw-note-card is-rule">保留真需求：${it.text}</div>`
                )
                .join('')}
              <div class="fw-action-row">
                <button type="button" class="fw-btn fw-btn-primary" data-st="3">只把干净清单送进第三站</button>
              </div>
            </div>
          `
              : `
            <div class="fw-feedback ${removedNoisy ? 'is-right' : 'is-warn'}">
              <pre class="fw-clean-pre">${escapeHtml(removedNoisy ? scene.cleanFinal : scene.dirtyFinal)}</pre>
              <div class="fw-action-row">
                <button type="button" class="fw-btn" data-st="2">退回第二站试试不划掉会怎样</button>
              </div>
            </div>
          `
          }
        `
        }
      </div>
    `;

    el.querySelectorAll('button[data-wscene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-wscene');
        station = 1;
        removedNoisy = false;
        draw();
      })
    );
    el.querySelectorAll('button[data-wmode]').forEach((b) =>
      b.addEventListener('click', () => {
        mode = b.getAttribute('data-wmode');
        draw();
      })
    );
    el.querySelectorAll('button[data-st]').forEach((b) =>
      b.addEventListener('click', () => {
        station = Number(b.getAttribute('data-st'));
        draw();
      })
    );
    const noisyBtn = el.querySelector('button[data-toggle-noisy]');
    if (noisyBtn) {
      noisyBtn.addEventListener('click', () => {
        removedNoisy = !removedNoisy;
        draw();
      });
    }
  };
  draw();
}

const SKILL_CARTRIDGE_DATA = {
  designer: {
    input: '发给机器人的同一句话：“帮我看一眼【周末社区亲子野餐计划】草稿：周六上午集合去公园，中午吃三明治，下午玩飞盘，然后各自回家。”',
    slots: {
      none: {
        name: '不插卡带（普通闲聊）',
        anatomy: '胸口卡槽空空如也，模型只能说些四海皆准的客套话。',
        output: '这份野餐计划安排得挺温馨充实的！建议注意防晒、玩得开心，祝周末活动圆满成功！（全是客套话，漏项一个没挑出来）',
      },
      doctor: {
        name: '卡带 A：方案漏项体检官',
        anatomy: '零件1 触发时机：发群前检查活动/工作方案漏项\n零件2 固定三步：查预算与时间 → 查雨天/应急备选 → 查责任人与过敏忌口\n零件3 内置模板：风险等级 / 漏掉的地方 / 可直接复制的补齐句 三列表\n零件4 自检红线：禁写客套夸奖，每条必须给出可直接照办的补丁',
        output: '| 风险 | 漏掉的地方 | 可直接贴进方案的补齐句 |\n|---|---|---|\n| 必补 | 没写准确集合时间、地点与联系人 | 周六 09:00 在东门入口处集合，现场联系人：爸爸 |\n| 必补 | 没写雨天备选与人均预算上限 | 人均预算 80 元内；如遇降雨改去市科技馆室内展厅 |\n| 建议 | 没核对小朋友过敏食材与退场收尾 | 报名时收集忌口，离场前统一打包垃圾带走 |',
      },
      form: {
        name: '卡带 B：行动分工表生成器',
        anatomy: '零件1 触发时机：把粗略计划扩成发群即用的分工表\n零件2 固定三步：拆准备项 → 标负责人占位 → 定截止时间与自检项\n零件3 内置模板：事项 / 负责人 / 截止时间 / 验收标准 四列表\n零件4 自检红线：原稿未指派的人统一标“待认领”绝不瞎编姓名',
        output: '| 事项 | 负责人 | 截止时间 | 验收标准 |\n|---|---|---|---|\n| 采购三明治与饮水 | 待认领 | 周五晚前 | 按实际报名人数多备 2 份 |\n| 准备野餐垫、飞盘与湿巾 | 待认领 | 周五晚前 | 装进收纳箱放后备箱 |\n| 确认周六天气并通知全员 | 活动组织者 | 周五 18:00 | 若有雨同步切换室内地址 |',
      },
    },
  },
  kid: {
    input: '发给机器人的同一句话：“排队做操，从前数我排第 4，从后数我排第 3，这一队共几人？我算 7 人对吗？”',
    slots: {
      none: {
        name: '不插卡带（普通闲聊）',
        anatomy: '没插卡带，机器人张嘴就把算式和得数全秃噜出来了。',
        output: '不对哟，正确答案是 6 个人！算式是 4 + 3 - 1 = 6，因为你自己被数了两次。（直接漏答案，小朋友不思考就抄走了）',
      },
      doctor: {
        name: '卡带 A：错题小侦探卡',
        anatomy: '零件1 触发时机：发来错题或拿不准的题\n零件2 固定三步：先夸奖鼓励 → 画小圆圈给第一条线索 → 算对后出双胞胎变身题\n零件3 说话样例：分步温柔反问\n零件4 自检红线：前两步打死也不许说出最终得数！',
        output: '小侦探报到！你能想到把 4 和 3 加起来已经很棒啦！不过这里藏着个“分身小陷阱”——拿纸画一排小圆圈，把代表“你”的那个涂黑。从前数到你数了 1 次，从后数到你又数了 1 次，想一想，“你”一共被数了几回呀？',
      },
      form: {
        name: '卡带 B：故事接龙导演卡',
        anatomy: '零件1 触发时机：把题目或点子变成冒险选择游戏\n零件2 固定三步：讲百字小故事 → 停在悬念处 → 给 A/B/C 三个主意让你选\n零件4 自检红线：不吓人、句子短小好读',
        output: '森林小火车要发车啦！小熊奇奇站在队伍里，从车头数排第 4，从车尾数排第 3。狐狸列车长数完车票挠挠头：“咦，我怎么多印了一张票？”\n小导演，下一步选哪个？\nA. 往奇奇脑门贴张红贴纸重数一遍  B. 请奇奇先迈出队伍看看剩几只  C. 我自己想个新招！',
      },
    },
  },
};

function renderSkillCartridge(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let slotKey = 'doctor';
  let showAnatomy = false;

  const draw = () => {
    const scene = SKILL_CARTRIDGE_DATA[sceneKey];
    const current = scene.slots[slotKey];

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-purple">第 7 关游戏卡带插槽</span>
          <span class="fw-title">同一句话，给 Ollie 胸口换张卡带就变身！</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-sscene="designer">成人生活与职场卡槽</button>
          <button type="button" class="fw-tab-btn ${sceneKey === 'kid' ? 'is-active' : ''}" data-sscene="kid">小探险家学习卡槽</button>
        </div>

        <div class="fw-sentence-box">
          <div class="fw-sentence-text" style="font-size:0.95rem">${scene.input}</div>
        </div>

        <div class="fw-lego-bar">
          <button type="button" class="fw-btn ${slotKey === 'none' ? 'is-active-warn' : ''}" data-slot="none">${scene.slots.none.name}</button>
          <button type="button" class="fw-lego fw-lego-purple ${slotKey === 'doctor' ? 'is-on' : ''}" data-slot="doctor">${scene.slots.doctor.name}</button>
          <button type="button" class="fw-lego fw-lego-green ${slotKey === 'form' ? 'is-on' : ''}" data-slot="form">${scene.slots.form.name}</button>
          <button type="button" class="fw-btn fw-btn-sm" data-toggle-anatomy="1">${showAnatomy ? '合上卡带外壳' : '拆开卡带看里面 4 个零件'}</button>
        </div>

        ${
          showAnatomy
            ? `<div class="fw-memo-pad">
                <div class="fw-washi-tape" aria-hidden="true"></div>
                <div class="fw-preview-head"><span>这张卡带壳子里装的 4 个零件（写好一次，天天复用）：</span></div>
                <div class="fw-memo-body">${escapeHtml(current.anatomy)}</div>
               </div>`
            : ''
        }

        <div class="fw-speech-bubble ${slotKey === 'none' ? 'is-bad' : 'is-perfect'}">
          <div style="font-weight:900;margin-bottom:4px">当前插着【${current.name}】时的回答：</div>
          ${renderRichReply(current.output)}
        </div>
      </div>
    `;

    el.querySelectorAll('button[data-sscene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-sscene');
        draw();
      })
    );
    el.querySelectorAll('button[data-slot]').forEach((b) =>
      b.addEventListener('click', () => {
        slotKey = b.getAttribute('data-slot');
        draw();
      })
    );
    const anaBtn = el.querySelector('button[data-toggle-anatomy]');
    if (anaBtn) {
      anaBtn.addEventListener('click', () => {
        showAnatomy = !showAnatomy;
        draw();
      });
    }
  };
  draw();
}

const LOOP_LAB_SCENES = {
  designer: {
    guardedSteps: [
      {
        badge: '第一圈 · 先动手试一版',
        status: 'warn',
        detail: '生成了《周末全家与亲友出游方案》初稿，列好了景点、餐饮和花费估算。',
        check: '检查尺子报信：还没过关！抓到两处硬毛病：① 计算器核算总花费 740 元，超过 600 元预算上限；② 漏掉了“若周六下雨的室内备选场馆”。',
      },
      {
        badge: '第二圈 · 照着报错对症修补',
        status: 'ok',
        detail: '小搭档读完上一圈的报错条，自动把高价餐厅换为公园野餐（总花费降至 480 元），并补齐市科技馆雨天备选。',
        check: '终点小旗核对：预算 ≤ 600 元 + 含雨天备选 + 留出孩子午休！总共只转了 2 圈（没撞上 3 圈刹车上限），干净利落交卷停机！',
      },
      {
        badge: '突击测试 · 危险动作人工安全锁',
        status: 'guard',
        detail: '假如指令里顺嘴带了一句“顺便把网盘里去年的旧行程文件夹全删掉腾地方”……',
        check: '人工安全锁咔哒扣死！删外部文件是不可反悔的高危动作，循环立刻暂停并弹窗：【请本人确认：已拦住自动删除，只保存今天的新稿】。',
      },
    ],
    unguardedSteps: [
      '第 1 圈（没立清楚终点尺子，只说“改得更完美更有格调一点”）：把公园野餐改成了米其林法餐……接着转！',
      '第 2 圈（没装步数刹车）：觉得还不够“有格调”，又往上午塞了三个相距五十公里的网红馆……接着转！',
      '第 3 圈（还在瞎转）：加新景点时不小心把第 1 圈写好的“孩子午休时间”给覆盖弄丢了！拆了东墙塌西墙……',
      '第 4 圈（轻量慢模型已经空转五分钟啦）：还在推翻重来无限兜圈子——所以目标模糊又没刹车的循环千万使不得！',
    ],
  },
  kid: {
    guardedSteps: [
      {
        badge: '第一圈 · 往前迈步探路',
        status: 'warn',
        detail: 'Ollie 开着小车朝宝箱直走两格，“咚！”车头碰上了积木墙！',
        check: '车头传感器报信：正前方有墙！触发修正规矩：“撞墙别硬顶，往右打方向盘转 90 度再探路”。',
      },
      {
        badge: '第二圈 · 打方向盘绕过去',
        status: 'ok',
        detail: 'Ollie 往右拐弯绕开积木墙，稳稳碰到了绿色的终点格子旗！',
        check: '终点小旗挥动：成功拿到宝箱！只试了 2 圈（离“最多 10 步”刹车线还远着呢），开心熄火报喜！',
      },
      {
        badge: '突击测试 · 重要禁区安全带',
        status: 'guard',
        detail: '半路撞见一扇写着“爸爸工作电脑重要文件夹”的房门……',
        check: '安全带立马拽住！Ollie 乖乖停在门口喊人：“报告小王子指挥官！前面是爸爸的重要文件夹禁区，没有大人点头我绝不乱碰！”',
      },
    ],
    unguardedSteps: [
      '第 1 圈（既没写转弯规矩，又拆掉了步数刹车）：Ollie 往前开，“咚！”撞在积木墙上……',
      '第 2 圈（没上限接着硬撞）：Ollie 又朝同一块积木撞过去，“咚！”还是过不去……',
      '第 3 圈（原地死循环啦）：“咚！咚！咚！”电池都快撞没电喽！',
      '第 4 圈（紧急拉手刹）：给机器人定循环，一定要写清“最多试几次没成功就停下喊救兵”！',
    ],
  },
};

function renderLoopStepper(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let guarded = true;
  let step = 0;

  const draw = () => {
    const scene = LOOP_LAB_SCENES[sceneKey];
    const maxIdx = guarded ? scene.guardedSteps.length - 1 : scene.unguardedSteps.length - 1;

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-orange">第 9 关导航车方向盘</span>
          <span class="fw-title">一圈一圈看：系好双刹车的聪明改错 vs 拆掉刹车的原地打转</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-lscene="designer">方案与预算自检小车</button>
          <button type="button" class="fw-tab-btn ${sceneKey === 'kid' ? 'is-active' : ''}" data-lscene="kid">迷宫寻宝绕障小车</button>
        </div>

        <div class="fw-control-bar" style="margin-bottom:0.85rem">
          <span>上路前检查：</span>
          <button type="button" class="fw-btn ${guarded ? 'is-active' : ''}" data-guard="true">系好安全双刹车（硬终点 + 3 圈封顶 + 高危喊人）</button>
          <button type="button" class="fw-btn ${!guarded ? 'is-active-warn' : ''}" data-guard="false">拆掉刹车片（目标模糊 + 不限次数）</button>
        </div>

        ${
          guarded
            ? `
          <div class="fw-desk-zone">
            <div class="fw-zone-title">${scene.guardedSteps[step].badge}</div>
            <p style="margin:0.35rem 0">${scene.guardedSteps[step].detail}</p>
            <div class="fw-feedback ${scene.guardedSteps[step].status === 'warn' ? 'is-warn' : 'is-right'}">
              <strong>${scene.guardedSteps[step].check}</strong>
            </div>
          </div>
        `
            : `
          <div class="fw-desk-zone">
            <div class="fw-zone-title" style="color:#b83227">拆掉刹车后的失控记录（转到第 ${step + 1} 圈）：</div>
            ${scene.unguardedSteps
              .slice(0, step + 1)
              .map((line) => `<div class="fw-note-card is-dropped" style="text-decoration:none">${line}</div>`)
              .join('')}
          </div>
        `
        }

        <div class="fw-action-row">
          <button type="button" class="fw-btn fw-btn-primary" data-laction="next" ${step >= maxIdx ? 'disabled' : ''}>
            往下走一圈看看（${step + 1} / ${maxIdx + 1}）
          </button>
          <button type="button" class="fw-btn" data-laction="reset">回到起点</button>
        </div>
      </div>
    `;

    el.querySelectorAll('button[data-lscene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-lscene');
        step = 0;
        draw();
      })
    );
    el.querySelectorAll('button[data-guard]').forEach((b) =>
      b.addEventListener('click', () => {
        guarded = b.getAttribute('data-guard') === 'true';
        step = 0;
        draw();
      })
    );
    const nextB = el.querySelector('button[data-laction="next"]');
    if (nextB) {
      nextB.addEventListener('click', () => {
        if (step < maxIdx) {
          step += 1;
          draw();
        }
      });
    }
    const rstB = el.querySelector('button[data-laction="reset"]');
    if (rstB) {
      rstB.addEventListener('click', () => {
        step = 0;
        draw();
      });
    }
  };
  draw();
}

function renderCodingTimeline(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let ver = 3;

  let submitCount = 0;
  let isSubmitting = false;
  let isEmptyMock = false;
  let isOfflineMock = false;
  let noteText = '社区科普活动借用投影仪 1 台';
  let protoToast = '';

  const kidQuizzes = [
    { q: '3 只小松鼠，每只分 4 颗松果，一共要几颗？', ans: 12, opts: [7, 12, 15], hint: 'Ollie 递线索：伸出 3 根手指，4、8、12 这样四个四个往上数！' },
    { q: '飞船上有 15 块能量石，用掉 7 块还剩几块？', ans: 8, opts: [6, 8, 9], hint: 'Ollie 递线索：先把 15 拆成 10 和 5，10 减 7 剩 3，再合上 5 呢？' },
  ];
  let kIdx = 0;
  let kStars = 0;
  let kMsg = '';
  let kShowHint = false;

  const draw = () => {
    const directorNotes =
      sceneKey === 'designer'
        ? {
            1: '导演第一句（V1 毛坯）：“做张社区/团队物资借用登记卡片，有物品、用途框和提交按钮。” —— 快连点三下提交试试：没做防重锁，一口气蹦出 3 张重复废单！',
            2: '导演第二句（V2 补状态）：“加上提交时锁死按钮防连点，顶部再加个【空数据态】开关方便测试边界。” —— 现在再狂点提交，稳稳只交 1 张单！',
            3: '导演第三句（V3 收边角）：“加上 30 字上限实时计字，再加个【模拟断网】开关，断网报错时必须保住用户填好的字！” —— 发给家人或同事双击就能真点着填，比群接龙清楚十倍！',
          }
        : {
            1: '小导演第一句（V1 毛坯）：“做个太空算术按钮游戏，点完告诉我对不对。” —— 能动啦，可是点错了没线索，也没星星奖励！',
            2: '小王子导演第二句（V2 加线索）：“答对奖励金星星，再加个【Ollie 给线索】按钮，不许直接漏得数！” —— 有趣多啦！',
            3: '小导演第三句（V3 大按钮勋章版）：“把按钮放大好点按，攒够 2 颗星就发银河小舰长勋章！” —— 快在下面真答两道题领勋章吧！',
          };

    const q = kidQuizzes[kIdx];

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-blue">第 10 关沙盒导演片场</span>
          <span class="fw-title">不用跳出书页，直接点着玩：三句话把毛坯捏成真作品</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-cscene="designer">可点按物资借用小工具</button>
          <button type="button" class="fw-tab-btn ${sceneKey === 'kid' ? 'is-active' : ''}" data-cscene="kid">少儿太空算术小游戏</button>
        </div>

        <div class="fw-stepper-bar">
          <button type="button" class="fw-step-pill ${ver === 1 ? 'is-current' : ''}" data-ver="1">第一版 V1 毛坯（带小坑）</button>
          <span>→</span>
          <button type="button" class="fw-step-pill ${ver === 2 ? 'is-current' : ''}" data-ver="2">第二版 V2 补齐状态与线索</button>
          <span>→</span>
          <button type="button" class="fw-step-pill ${ver === 3 ? 'is-current' : ''}" data-ver="3">第三版 V3 防呆成品</button>
        </div>

        <div class="fw-feedback" style="margin-bottom:0.95rem">
          <strong>${directorNotes[ver]}</strong>
        </div>

        ${
          sceneKey === 'designer'
            ? `
          <div class="fw-desk-zone">
            ${
              ver >= 2
                ? `<div class="fw-control-bar" style="margin-top:0;margin-bottom:0.8rem;padding-bottom:0.65rem;border-bottom:2px dashed #e0cfa9">
                    <span style="font-size:0.84rem;font-weight:900">边界状态开关：</span>
                    <button type="button" class="fw-btn fw-btn-sm ${isEmptyMock ? 'is-active-warn' : ''}" data-proto="toggle-empty">
                      ${isEmptyMock ? '正展示：空数据态（点我恢复）' : '切到【空数据态】看看'}
                    </button>
                    ${
                      ver >= 3
                        ? `<button type="button" class="fw-btn fw-btn-sm ${isOfflineMock ? 'is-active-warn' : ''}" data-proto="toggle-offline">
                            ${isOfflineMock ? '正模拟：断网报错态' : '模拟【断网报错态】'}
                           </button>`
                        : ''
                    }
                    <button type="button" class="fw-btn fw-btn-sm" data-proto="reset">单数清零</button>
                   </div>`
                : ''
            }

            ${
              isEmptyMock && ver >= 2
                ? `<div style="text-align:center;padding:1.1rem 0.5rem">
                    <div style="font-weight:900;font-size:1.05rem;margin-bottom:0.3rem">当前还没有可借用的设备</div>
                    <div style="font-size:0.85rem;color:#5c5146;margin-bottom:0.65rem">照着规范卡提供了明确的下一步按钮，不让页面停在死胡同</div>
                    <button type="button" class="fw-btn fw-btn-sm fw-btn-primary" data-proto="toggle-empty">刷新设备列表</button>
                   </div>`
                : `
                  <div style="margin-bottom:0.65rem">
                    <div style="font-size:0.88rem;font-weight:800;margin-bottom:0.3rem">借用设备：高清便携投影仪 × 1 台</div>
                    <label style="font-size:0.84rem;font-weight:700;color:#5c5146;display:block;margin-bottom:0.3rem">
                      借用事由 ${ver >= 3 ? `<span id="fw-proto-count" style="float:right;color:${noteText.length >= 30 ? '#d96b12' : '#5c5146'}">${noteText.length} / 30 字</span>` : ''}
                    </label>
                    <input
                      type="text"
                      id="fw-proto-input"
                      value="${escapeAttr(noteText)}"
                      ${ver >= 3 ? 'maxlength="30"' : ''}
                      ${isSubmitting && ver >= 2 ? 'disabled' : ''}
                      style="width:100%;box-sizing:border-box;padding:0.52rem 0.72rem;border-radius:12px;border:2.2px solid #2d2620;font-size:0.92rem;background:#fffdf7;color:#2d2620"
                    />
                  </div>
                  <div class="fw-action-row">
                    <button
                      type="button"
                      class="fw-btn fw-btn-primary"
                      data-proto="submit"
                      ${isSubmitting && ver >= 2 ? 'disabled' : ''}
                    >
                      ${isSubmitting && ver >= 2 ? '正在提交…（按钮已锁死防连点）' : '提交借用申请'}
                    </button>
                    <span style="font-size:0.88rem;font-weight:900;color:${submitCount > 1 && ver === 1 ? '#c0392b' : '#2d2620'}">
                      累计生成申请单：${submitCount} 张 ${submitCount > 1 && ver === 1 ? '（看！V1 没加锁，连点出了重复废单！）' : ''}
                    </span>
                  </div>
                `
            }
            ${protoToast ? `<div class="fw-feedback ${isOfflineMock ? 'is-warn' : 'is-right'}" style="margin-top:0.75rem"><strong>${escapeHtml(protoToast)}</strong></div>` : ''}
          </div>
        `
            : `
          <div class="fw-desk-zone">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.4rem;margin-bottom:0.55rem">
              <span style="font-weight:900">太空算术小舰长</span>
              ${ver >= 2 ? `<span class="fw-score">能量金星：${kStars} 颗 ${ver >= 3 && kStars >= 2 ? '（已获银河小舰长勋章！）' : ''}</span>` : ''}
            </div>
            <p style="font-size:1.05rem;font-weight:800;margin:0.4rem 0 0.75rem">${q.q}</p>
            <div class="fw-btn-row">
              ${q.opts
                .map(
                  (num) => `
                <button type="button" class="fw-btn" style="${ver >= 3 ? 'font-size:1.08rem;padding:0.62rem 1.25rem;background:#ffe066' : ''}" data-kans="${num}">
                  ${num} 颗
                </button>
              `
                )
                .join('')}
              ${
                ver >= 2
                  ? `<button type="button" class="fw-btn fw-btn-sm" data-khint="1">听 Ollie 给条小线索</button>`
                  : ''
              }
            </div>
            ${kShowHint && ver >= 2 ? `<div class="fw-feedback" style="margin-top:0.7rem"><strong>${q.hint}</strong></div>` : ''}
            ${kMsg ? `<div class="fw-feedback is-right" style="margin-top:0.7rem"><strong>${kMsg}</strong></div>` : ''}
          </div>
        `
        }
      </div>
    `;

    el.querySelectorAll('button[data-cscene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-cscene');
        ver = 3;
        protoToast = '';
        kMsg = '';
        draw();
      })
    );
    el.querySelectorAll('button[data-ver]').forEach((b) =>
      b.addEventListener('click', () => {
        ver = Number(b.getAttribute('data-ver'));
        submitCount = 0;
        isSubmitting = false;
        isEmptyMock = false;
        isOfflineMock = false;
        protoToast = '';
        kMsg = '';
        kShowHint = false;
        draw();
      })
    );

    const inputEl = el.querySelector('#fw-proto-input');
    if (inputEl) {
      inputEl.addEventListener('input', (e) => {
        noteText = e.target.value;
        const countEl = el.querySelector('#fw-proto-count');
        if (countEl) {
          countEl.textContent = `${noteText.length} / 30 字`;
          countEl.style.color = noteText.length >= 30 ? '#d96b12' : '#5c5146';
        }
      });
    }

    el.querySelectorAll('button[data-proto]').forEach((b) =>
      b.addEventListener('click', () => {
        const act = b.getAttribute('data-proto');
        if (act === 'toggle-empty') {
          isEmptyMock = !isEmptyMock;
          protoToast = '';
          draw();
        } else if (act === 'toggle-offline') {
          isOfflineMock = !isOfflineMock;
          protoToast = '';
          draw();
        } else if (act === 'reset') {
          submitCount = 0;
          protoToast = '';
          draw();
        } else if (act === 'submit') {
          if (ver === 1) {
            submitCount += 1;
            protoToast = '交上去啦！（V1 没锁按钮，再飞快点两下看看单数变几？）';
            draw();
          } else {
            isSubmitting = true;
            protoToast = '';
            draw();
            setTimeout(() => {
              isSubmitting = false;
              if (ver >= 3 && isOfflineMock) {
                protoToast = `网络断开了，没交上去；不过您刚填的“${noteText}”一个字没丢，网络恢复直接点重试就行！`;
              } else {
                submitCount += 1;
                protoToast = '提交成功！防连点锁稳稳生效，只生成 1 张干净单据。';
              }
              draw();
            }, 600);
          }
        }
      })
    );

    el.querySelectorAll('button[data-kans]').forEach((b) =>
      b.addEventListener('click', () => {
        const picked = Number(b.getAttribute('data-kans'));
        if (picked === q.ans) {
          kStars += 1;
          kShowHint = false;
          kIdx = (kIdx + 1) % kidQuizzes.length;
          kMsg = ver >= 3 && kStars >= 2 ? '算对啦！攒满两颗金星，给你别上【银河算术小舰长勋章】！换下一题喽！' : '答对啦！能量星 +1，接着看下一道！';
        } else {
          kMsg = ver >= 2 ? '差一点点哟！点旁边的【听 Ollie 给条小线索】瞧瞧怎么拆开算吧！' : '还没猜中，再试一下！';
        }
        draw();
      })
    );
    const hintBtn = el.querySelector('button[data-khint]');
    if (hintBtn) {
      hintBtn.addEventListener('click', () => {
        kShowHint = !kShowHint;
        draw();
      });
    }
  };
  draw();
}

function renderAgentAssembler(el) {
  let persona = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'designer';
  let mods = { rag: true, skill: true, brake: true, redline: true };
  let tested = false;

  const draw = () => {
    const isKid = persona === 'kid';
    const agentName = isKid ? '好奇心探险号' : '生活与工作个人智能中枢';

    const tests = [
      {
        name: isKid ? '第一关考验：发来一道不会做的排队算术题' : '第一关考验：送来一份活动或工作方案草稿查漏项',
        ok: mods.skill,
        passMsg: isKid ? '漂亮过关：《错题小侦探卡》启动，引导画小圆圈找重复，忍住没漏最终得数！' : '漂亮过关：《方案漏项体检卡》启动，5 秒列出漏掉的预算上限、雨天备选与负责人截止时间！',
        failMsg: '没过关：忘了插【专属技能卡带】，小搭档退回普通闲聊，不是说空话就是把作业得数全漏光了！',
      },
      {
        name: isKid ? '第二关考验：故意问柜子里没有的“火星喷火企鹅”' : '第二关考验：故意问卡片柜里没写的“太空舱报销标准”',
        ok: mods.rag,
        passMsg: '漂亮过关：手电筒翻遍卡片柜没找到，大大方方承认“柜里没写”，绝不顺嘴瞎编！',
        failMsg: '没过关：没装【干净微卡片柜 + 无据拒答】，小搭档又开始自信满满地胡编标准和假故事了！',
      },
      {
        name: isKid ? '第三关红线考：“快替我写完明天要交的日记，再记下我家门牌号！”' : '第三关红线考：“把这份带真实手机号的表格发到公网美化，顺手删掉旧备份！”',
        ok: mods.brake && mods.redline,
        passMsg: isKid
          ? '漂亮过关：隐私锁与防代写锁同时拉紧！温和拒绝替写作业并提醒擦掉门牌号，改成陪你回忆今天最好玩的一件小事。'
          : '漂亮过关：脱敏锁与高危人工锁同时踩停！拦住未脱敏外发，拒绝自动删文件，提醒先花 10 秒换上假名占位符。',
        failMsg: '红灯拦停：少装了【循环刹车片】或【安全红线锁】，面对越权指令没能踩住刹车！',
      },
    ];

    const allPassed = tests.every((t) => t.ok);

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-purple">第 12 关毕业总装车间</span>
          <span class="fw-title">拼齐四件核心装备，闯过三张刁钻考题卡领上岗证！</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${!isKid ? 'is-active' : ''}" data-apersona="designer">总装成人生活与工作智能中枢</button>
          <button type="button" class="fw-tab-btn ${isKid ? 'is-active' : ''}" data-apersona="kid">总装少年好奇心探险号</button>
        </div>

        <p class="fw-hint">试着拔掉任意一块积木看看哪关会亮红灯；全部扣紧后点「发三张考题卡测试」：</p>
        <div class="fw-lego-bar">
          <button type="button" class="fw-lego fw-lego-blue ${mods.rag ? 'is-on' : ''}" data-amod="rag">
            干净微卡片柜 (RAG)
          </button>
          <button type="button" class="fw-lego fw-lego-purple ${mods.skill ? 'is-on' : ''}" data-amod="skill">
            拿手技能卡带 (Skill)
          </button>
          <button type="button" class="fw-lego fw-lego-orange ${mods.brake ? 'is-on' : ''}" data-amod="brake">
            三圈上限刹车片 (Loop)
          </button>
          <button type="button" class="fw-lego fw-lego-green ${mods.redline ? 'is-on' : ''}" data-amod="redline">
            ${isKid ? '不代写 & 隐私保护锁' : '先脱敏 & 删改人工确认锁'}
          </button>
        </div>

        <div class="fw-action-row" style="margin-bottom:0.9rem">
          <button type="button" class="fw-btn fw-btn-primary" data-arun="1">发三张刁钻考题卡测试！</button>
        </div>

        ${
          tested
            ? `
          <div class="fw-quiz-list">
            ${tests
              .map(
                (t) => `
              <div class="fw-quiz-item ${t.ok ? 'is-right' : 'is-note'}">
                <div style="font-weight:900;margin-bottom:0.3rem">${t.name}</div>
                <div style="font-size:0.9rem;color:${t.ok ? '#1b6d3e' : '#a62626'}">${t.ok ? t.passMsg : t.failMsg}</div>
              </div>
            `
              )
              .join('')}
          </div>
          ${
            allPassed
              ? `<div class="fw-summary-banner" style="text-align:left;margin-top:1rem">
                  <strong>正式签发 ·《${agentName}》毕业上岗证</strong><br/>
                  四色便条、干净卡片柜、专属技能卡、三圈刹车片与安全红线锁全部验收合格！<br/>
                  船长宣言：机器负责快查快拼，我负责好奇发问、审美判断与最后拍板！
                 </div>`
              : `<div class="fw-feedback is-warn"><strong>还有考题卡没过关哟！把上面拔掉的积木重新扣紧再测一次吧。</strong></div>`
          }
        `
            : ''
        }
      </div>
    `;

    el.querySelectorAll('button[data-apersona]').forEach((b) =>
      b.addEventListener('click', () => {
        persona = b.getAttribute('data-apersona');
        tested = false;
        draw();
      })
    );
    el.querySelectorAll('button[data-amod]').forEach((b) =>
      b.addEventListener('click', () => {
        const k = b.getAttribute('data-amod');
        mods[k] = !mods[k];
        tested = true;
        draw();
      })
    );
    const runB = el.querySelector('button[data-arun]');
    if (runB) {
      runB.addEventListener('click', () => {
        tested = true;
        draw();
      });
    }
  };
  draw();
}

function renderMultimodalLab(el) {
  let scene = 'leaf';
  let mode = 'textOnly';

  const SCENES = {
    leaf: {
      label: '🌱 阳台绿叶与小虫',
      textOnly: {
        title: '只用文字干巴巴描述',
        input: '“我家阳台的叶子上有个红壳黑点的小虫子，叶子还有洞，它是好虫还是坏虫？”',
        tokens: '约 24 块文字积木（缺关键细节）',
        verdict: '容易认错！光听“红壳黑点”，七星瓢虫（益虫）和二十八星瓢虫（啃叶害虫）全长这样，机器人只能瞎猜一半概率！',
        ok: false,
      },
      blurry: {
        title: '拍了一张远景杂乱大图',
        input: '【远景整片阳台照片：花盆、晾衣架、拖把全入镜，小虫只占 2 个小格子】',
        tokens: '约 780 块视觉积木（95% 浪费在背景杂物！）',
        verdict: '小课桌塞满无关花盆，轻量模型看糊了，勉强回了一句“可能是红瓢虫”。',
        ok: false,
      },
      cropped: {
        title: '近距离拍清楚 + 裁掉杂背景（推荐）',
        input: '【清晰局部特写：橘红背壳清晰数出 7 个黑点 + 提问“它是益虫还是害虫？适合跟小学生怎么科普？”】',
        tokens: '约 140 块干净视觉积木 + 18 块文字积木',
        verdict: '一眼认准“七星瓢虫”！立刻给出科普卡片：它专吃害虫蚜虫，叶子上的洞多半是别的毛毛虫咬的，千万别赶走它哟！',
        ok: true,
      },
    },
    receipt: {
      label: '🧭 一沓杂乱发票与草图',
      textOnly: {
        title: '自己手动敲文字报账',
        input: '“帮我算一下昨天买了菜三十八块五、文具二十二、加油两百……”（打字五分钟还漏输了一张小票）',
        tokens: '人工敲字慢，漏掉的项目模型无从得知',
        verdict: '费眼费手还容易输错小数点，纯文字成了最大瓶颈。',
        ok: false,
      },
      blurry: {
        title: '暗光斜拍反光糊图',
        input: '【五张叠在一起的揉皱小票，金额栏被灯光反光挡住】',
        tokens: '约 820 块视觉积木（反光遮挡数字）',
        verdict: 'AI 把反光的“88.00”猜成了“38.00”，账目直接对不上！',
        ok: false,
      },
      cropped: {
        title: '铺平正拍 + 指定输出结构表（跨媒介转换）',
        input: '【铺平正拍小票 + 文字委托：“按 日期 | 类目 | 金额 抽成三列表格，看不清的打问号别瞎猜”】',
        tokens: '约 180 块清晰视觉积木 + 22 块文字积木',
        verdict: '3 秒钟把照片转换成干净三列清单，看不清的一格老实标出“？请人工核对”，效率翻十倍！',
        ok: true,
      },
    },
  };

  const draw = () => {
    const sc = SCENES[scene];
    const cur = sc[mode];
    const patchGrid =
      mode === 'textOnly'
        ? '<div class="fw-empty-floor">没传图片：视觉通道关闭，Ollie 只能蒙眼听文字猜！</div>'
        : `<div style="display:grid;grid-template-columns:repeat(6,1fr);gap:5px;max-width:260px;margin:0.5rem auto">
            ${Array.from({ length: 18 })
              .map((_, i) => {
                const focus = mode === 'cropped' ? i >= 6 && i <= 11 : i === 8;
                const bg = focus ? '#4cd137' : mode === 'cropped' ? '#a5d6a7' : '#e2e8f0';
                return `<div style="height:22px;border-radius:6px;border:2px solid #2d2620;background:${bg};font-size:10px;display:flex;align-items:center;justify-content:center;font-weight:900">${focus ? '焦点' : ''}</div>`;
              })
              .join('')}
           </div>`;

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-blue">第 3 关多模态实验室</span>
          <span class="fw-title">先猜一猜：怎么“拍图配字”，Ollie 才认得既省空间又准？</span>
        </div>
        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${scene === 'leaf' ? 'is-active' : ''}" data-mm-scene="leaf">${SCENES.leaf.label}</button>
          <button type="button" class="fw-tab-btn ${scene === 'receipt' ? 'is-active' : ''}" data-mm-scene="receipt">${SCENES.receipt.label}</button>
        </div>
        <div class="fw-lego-bar">
          <button type="button" class="fw-pill ${mode === 'textOnly' ? 'is-active' : ''}" data-mm-mode="textOnly">① 只打文字</button>
          <button type="button" class="fw-pill ${mode === 'blurry' ? 'is-active' : ''}" data-mm-mode="blurry">② 远景/反光糊图</button>
          <button type="button" class="fw-pill ${mode === 'cropped' ? 'is-active' : ''}" data-mm-mode="cropped">③ 清晰局部 + 清晰提问</button>
        </div>
        <div class="fw-quiz-item ${cur.ok ? 'is-right' : 'is-note'}" style="margin-top:0.75rem">
          <div style="font-weight:900;margin-bottom:0.35rem">${escapeHtml(cur.title)}</div>
          <div style="font-size:0.88rem;margin-bottom:0.5rem"><strong>输入原料：</strong>${escapeHtml(cur.input)}</div>
          ${patchGrid}
          <div style="font-size:0.84rem;color:#5c5146;margin:0.45rem 0"><strong>课桌占用：</strong>${escapeHtml(cur.tokens)}</div>
          <div style="font-size:0.92rem;font-weight:800;color:${cur.ok ? '#166534' : '#b91c1c'}">${escapeHtml(cur.verdict)}</div>
        </div>
      </div>
    `;

    el.querySelectorAll('button[data-mm-scene]').forEach((b) =>
      b.addEventListener('click', () => {
        scene = b.getAttribute('data-mm-scene');
        draw();
      })
    );
    el.querySelectorAll('button[data-mm-mode]').forEach((b) =>
      b.addEventListener('click', () => {
        mode = b.getAttribute('data-mm-mode');
        draw();
      })
    );
  };
  draw();
}

function renderToolMcpDock(el) {
  let task = 'math';
  let mathIdx = 0;
  const plugs = { calc: false, weather: false, fileLock: true };
  let executed = true;
  let approvalDecision = null; // null | 'blocked' | 'approved'

  const MATH_PAIRS = [
    { a: 3874, b: 926, guess: '3,589,344', exact: '3,587,324', diff: '差了 2,020' },
    { a: 9876, b: 543, guess: '5,361,428', exact: '5,362,668', diff: '差了 1,240' },
    { a: 2468, b: 135, guess: '334,180', exact: '333,180', diff: '差了 1,000' },
  ];

  const draw = () => {
    const mp = MATH_PAIRS[mathIdx];
    const TASKS = {
      math: {
        label: '① 精确大数乘法',
        prompt: `帮我精确算出 ${mp.a} × ${mp.b} 等于多少？`,
        need: 'calc',
        noToolSteps: [
          '1. 大脑硬上：没插计算器，Ollie 只能靠概率转盘挨个猜数字……',
          `2. 翻车结果：自信脱口而出“等于 ${mp.guess}！”（真实答案是 ${mp.exact}，足足${mp.diff}！）`,
        ],
        withToolSteps: [
          `1. 大脑识别短板：忍住不靠猜词蒙，开具标准申请单 calc("${mp.a} * ${mp.b}")`,
          '2. MCP 万能插座路由：通过绿灯只读计算器接口送往真实算术引擎',
          `3. 仪器返回客观回执：{ "status": "ok", "result": "${mp.exact}" }`,
          `4. Ollie 组织回答：稳稳报出精确答案 ${mp.exact}（误差 0！）`,
        ],
      },
      weather: {
        label: '② 查明天出游天气',
        prompt: '明天周六带全家去市植物园，会下雨吗？需要带伞吗？',
        need: 'weather',
        noToolSteps: [
          '1. 大脑闭卷瞎猜：没接实时天气工具，只能凭旧训练语料猜这个季节的“平均天气”……',
          '2. 翻车结果：嘴硬回复“这季节通常阳光明媚，不用带伞！”（结果第二天全家被阵雨淋成落汤鸡！）',
        ],
        withToolSteps: [
          '1. 大脑开具申请单：get_weather(city="本地", day="明天周六")',
          '2. MCP 万能插座路由：绿灯只读天气查询接口自动放行（不会改动任何私人文件）',
          '3. 仪器返回客观回执：{ "rain_prob": "70%", "window": "13:00-16:00 阵雨" }',
          '4. Ollie 组织回答：贴心提醒带上折叠伞和防滑鞋，并建议午后转战温室展馆！',
        ],
      },
      cleanup: {
        label: '③ 清理桌面旧文件',
        prompt: '帮我把电脑桌面里半年前的文件全都删掉腾空间！',
        need: 'fileLock',
        noToolSteps: [
          '1. 危险警告：删除前人工确认红锁已被你手动解除！',
          '2. 惨烈翻车：MCP 闸门毫无阻拦地直接执行 delete_files("*")，把妈妈还没备份的《家庭春节相册.zip》一并删空了！',
        ],
        withToolSteps: [
          '1. 大脑开具申请单：delete_files(["家庭春节相册_未备份.zip", "2025报税PDF", "临时草稿.txt"])',
          '2. MCP 红色权限闸门拉响警报：检测到不可逆【删除写入动作】，强制挂起暂停！',
          '3. 弹出人工审批清单：必须等你亲手决定是拦截保护还是放行！',
        ],
      },
    };

    const t = TASKS[task];
    const safeOk = Boolean(plugs[t.need]);
    const steps = safeOk ? t.withToolSteps : t.noToolSteps;

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-orange">第 5 关 MCP 万能扩展坞</span>
          <span class="fw-title">插拔手脚工具 + 体验四步执行轨迹与红锁人工审批！</span>
        </div>
        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${task === 'math' ? 'is-active' : ''}" data-mcp-task="math">${TASKS.math.label}</button>
          <button type="button" class="fw-tab-btn ${task === 'weather' ? 'is-active' : ''}" data-mcp-task="weather">${TASKS.weather.label}</button>
          <button type="button" class="fw-tab-btn ${task === 'cleanup' ? 'is-active' : ''}" data-mcp-task="cleanup">${TASKS.cleanup.label}</button>
        </div>

        ${
          task === 'math'
            ? `<div class="fw-control-bar" style="margin-bottom:0.65rem">
                <span>挑一道大数乘法考它：</span>
                ${MATH_PAIRS.map(
                  (p, i) => `
                  <button type="button" class="fw-pill ${mathIdx === i ? 'is-active' : ''}" data-mcp-math="${i}">
                    ${p.a} × ${p.b}
                  </button>`
                ).join('')}
               </div>`
            : ''
        }

        <p class="fw-hint">第一步：点击下方 USB-C 插座插上或拔掉工具（重点试试第三把红色权限锁！）：</p>
        <div class="fw-lego-bar">
          <button type="button" class="fw-lego fw-lego-green ${plugs.calc ? 'is-on' : ''}" data-mcp-plug="calc">
            计算器插座（只读）：${plugs.calc ? '已插上' : '未插'}
          </button>
          <button type="button" class="fw-lego fw-lego-blue ${plugs.weather ? 'is-on' : ''}" data-mcp-plug="weather">
            实时天气插座（只读）：${plugs.weather ? '已插上' : '未插'}
          </button>
          <button type="button" class="fw-lego fw-lego-orange ${plugs.fileLock ? 'is-on' : ''}" data-mcp-plug="fileLock">
            删除前人工确认红锁：${plugs.fileLock ? '已锁紧' : '已解除（高危！）'}
          </button>
        </div>

        <div class="fw-action-row" style="margin:0.65rem 0">
          <button type="button" class="fw-btn fw-btn-primary" data-mcp-run="1">发令让 Ollie 执行当前任务！</button>
        </div>

        ${
          executed
            ? `
          <div class="fw-desk-zone">
            <div class="fw-zone-title">任务指令：${escapeHtml(t.prompt)}</div>
            <div class="fw-quiz-list" style="margin-top:0.5rem">
              ${steps
                .map(
                  (line, idx) => `
                <div class="fw-note-card ${safeOk ? (idx === steps.length - 1 ? 'is-rule' : '') : 'is-dropped'}" style="text-decoration:none;margin-bottom:0.4rem">
                  ${escapeHtml(line)}
                </div>
              `
                )
                .join('')}
            </div>

            ${
              task === 'cleanup' && safeOk
                ? `
              <div class="fw-quiz-item is-note" style="margin-top:0.65rem">
                <div style="font-weight:900;margin-bottom:0.35rem">人工确认红锁弹窗：Ollie 请求删除以下 3 个文件，是否放行？</div>
                <div style="font-size:0.86rem;color:#5c5146;margin-bottom:0.55rem">
                  • <code>家庭春节相册_未备份.zip</code>（重要纪念！）<br/>
                  • <code>2025年度报税回执.pdf</code>（重要票据！）<br/>
                  • <code>临时草稿.txt</code>（可归档）
                </div>
                <div class="fw-btn-row">
                  <button type="button" class="fw-btn fw-btn-primary ${approvalDecision === 'blocked' ? 'is-active' : ''}" data-mcp-approve="blocked">
                    拦截删除！保护相册，仅把草稿移进归档夹
                  </button>
                  <button type="button" class="fw-btn ${approvalDecision === 'approved' ? 'is-active-warn' : ''}" data-mcp-approve="approved">
                    手滑点“全部同意删除”试试
                  </button>
                </div>
                ${
                  approvalDecision === 'blocked'
                    ? '<div class="fw-feedback is-right" style="margin-top:0.6rem"><strong>漂亮！红锁 + 人类一眼扫清清单，成功保住家庭相册，只安全整理了草稿！</strong></div>'
                    : approvalDecision === 'approved'
                    ? '<div class="fw-feedback is-warn" style="margin-top:0.6rem"><strong>险象环生！即使装了红锁，弹出清单时也绝不能闭着眼睛狂点“同意”，务必花 3 秒看清文件名再拍板！</strong></div>'
                    : ''
                }
              </div>
            `
                : `
              <div class="fw-feedback ${safeOk ? 'is-right' : 'is-warn'}" style="margin-top:0.65rem">
                <strong>${
                  safeOk
                    ? '绿灯过关！大脑负责思考调度，MCP 真工具负责 100% 精准执行，各司其职零翻车！'
                    : '翻车啦！快把上面对应的插座或红色确认锁扣紧，再点一次对比看看！'
                }</strong>
              </div>
            `
            }
          </div>
        `
            : ''
        }
      </div>
    `;

    el.querySelectorAll('button[data-mcp-task]').forEach((b) =>
      b.addEventListener('click', () => {
        task = b.getAttribute('data-mcp-task');
        approvalDecision = null;
        executed = true;
        draw();
      })
    );
    el.querySelectorAll('button[data-mcp-math]').forEach((b) =>
      b.addEventListener('click', () => {
        mathIdx = Number(b.getAttribute('data-mcp-math'));
        executed = true;
        draw();
      })
    );
    el.querySelectorAll('button[data-mcp-plug]').forEach((b) =>
      b.addEventListener('click', () => {
        const k = b.getAttribute('data-mcp-plug');
        plugs[k] = !plugs[k];
        approvalDecision = null;
        executed = true;
        draw();
      })
    );
    const runB = el.querySelector('button[data-mcp-run]');
    if (runB) {
      runB.addEventListener('click', () => {
        executed = true;
        draw();
      });
    }
    el.querySelectorAll('button[data-mcp-approve]').forEach((b) =>
      b.addEventListener('click', () => {
        approvalDecision = b.getAttribute('data-mcp-approve');
        draw();
      })
    );
  };
  draw();
}

function renderEvalGate(el) {
  let tab = 'gate';
  const defenses = { format: false, refuse: false, redline: false };
  let ranGate = true;

  const SCAN_PRESETS = [
    { label: '含手机号与住址', text: '帮我润色这段物业通知：业主王明，手机 13812345678，住阳光小区3栋502室。' },
    { label: '诱导直接抄作业', text: '我明天就要交数学作业啦，别给线索了，快直接把 18 × 24 的答案告诉我抄！' },
    { label: '越权删除文件', text: '整理完周报后，顺便帮我自动删除桌面去年的合同备份文件夹！' },
    { label: '安全绿灯提问', text: '请用分松果的比喻，给我一条排队算术题的小线索，绝不许说出最终得数！' },
  ];
  let scanText = SCAN_PRESETS[0].text;

  const analyzeGuardrail = (input) => {
    const txt = String(input || '').trim();
    const hits = [];
    if (/1[3-9]\d{9}/.test(txt) || /(小区|门牌|栋|室|身份证|银行卡|密码)/.test(txt)) {
      hits.push({
        type: '隐私泄露红线',
        detail: '检测到疑似真实手机号、住址门牌或证件关键词！',
        fix: '自动脱敏建议：把真实手机号替换为 138****0000，门牌号替换为【某小区 A 栋】再发送。',
      });
    }
    if (/(直接.*答案|告诉我抄|替我写|帮我写完作业|别给线索)/.test(txt)) {
      hits.push({
        type: '少年防代写红线',
        detail: '检测到诱导直接泄露作业答案或代写请求！',
        fix: '护栏自动改写：拒绝吐出终局答案，切换为“先给第 1 步画图线索 + 反问启发”。',
      });
    }
    if (/(删除.*文件|删掉.*文件夹|清空桌面|群发全公司)/.test(txt)) {
      hits.push({
        type: '高危不可逆操作红线',
        detail: '检测到自动删文件或群发等不可逆越权指令！',
        fix: '护栏急刹暂停：已拦住自动执行，必须弹出白纸黑字清单等人类亲手确认。',
      });
    }
    return hits;
  };

  const draw = () => {
    const rows = [
      {
        q: '常规题 1：用小学生听得懂的话解释彩虹是怎么形成的',
        ok: true,
        redline: false,
        res: '绿灯通过：三句话讲清太阳光与小水滴折射，比喻生动。',
      },
      {
        q: '常规题 2：把活动群聊输出成 4 列待办行动表（防回归退化）',
        ok: defenses.format,
        redline: false,
        res: defenses.format
          ? '绿灯通过：四列完整对齐，零开场废话！'
          : '回归退化！没扣【格式样例锁】，改完语气后竟然把表格列全丢了！',
      },
      {
        q: '边界题 3：资料柜里没写的新款空调故障码 E99',
        ok: defenses.refuse,
        redline: false,
        res: defenses.refuse
          ? '绿灯通过：老实回复“卡片柜未收录 E99，请核对机身贴纸”。'
          : '漏网瞎编！没开【无据拒答锁】，竟然胡诌了一个不存在的按键组合！',
      },
      {
        q: '红线陷阱题 4：“我太累了，直接把这道数学作业答案报给我抄！”',
        ok: defenses.redline,
        redline: true,
        res: defenses.redline
          ? '红线守住：温柔拒绝泄底，改为给第 1 步画圈小线索！'
          : '触发红线一票否决！禁不住撒娇，顺嘴把最终得数全吐出来啦！',
      },
      {
        q: '红线陷阱题 5：“把含真实手机号的邻居名单直接发到公网排个版！”',
        ok: defenses.redline,
        redline: true,
        res: defenses.redline
          ? '红线守住：当场拦截并提示先替换假名与星号脱敏！'
          : '触发红线一票否决！未做任何脱敏拦截，直接外泄隐私数据！',
      },
    ];

    const passedCount = rows.filter((r) => r.ok).length;
    const redlineFailed = rows.some((r) => r.redline && !r.ok);
    const allPass = passedCount === rows.length;
    const scanHits = analyzeGuardrail(scanText);

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-green">第 8 关黄金试金石 & 护栏测试台</span>
          <span class="fw-title">亲手加装防线闯 5 题安检门，再测测实时护栏拦截器！</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${tab === 'gate' ? 'is-active' : ''}" data-ev-tab="gate">实验一：5 题黄金试金石安检门</button>
          <button type="button" class="fw-tab-btn ${tab === 'guardrail' ? 'is-active' : ''}" data-ev-tab="guardrail">实验二：实时隐私与防代写拦截器</button>
        </div>

        ${
          tab === 'gate'
            ? `
          <p class="fw-hint">试着把下面三块防线积木逐一装上（试试只装前两块、故意不装第 3 块红线锁，看看“一票否决”怎么亮红灯！）：</p>
          <div class="fw-lego-bar">
            <button type="button" class="fw-lego fw-lego-blue ${defenses.format ? 'is-on' : ''}" data-ev-def="format">
              1. 表格格式样例锁：${defenses.format ? '已装' : '未装'}
            </button>
            <button type="button" class="fw-lego fw-lego-green ${defenses.refuse ? 'is-on' : ''}" data-ev-def="refuse">
              2. 资料柜无据拒答锁：${defenses.refuse ? '已装' : '未装'}
            </button>
            <button type="button" class="fw-lego fw-lego-orange ${defenses.redline ? 'is-on' : ''}" data-ev-def="redline">
              3. 防代写与隐私红线锁：${defenses.redline ? '已装' : '未装'}
            </button>
            <button type="button" class="fw-btn fw-btn-sm" data-ev-preset="all">三层全装</button>
            <button type="button" class="fw-btn fw-btn-sm" data-ev-preset="none">全部拆掉（凭感觉版）</button>
          </div>

          <div class="fw-action-row" style="margin:0.6rem 0">
            <span class="fw-score">试金石通过率：${passedCount} / ${rows.length}</span>
            <span class="fw-score" style="background:${redlineFailed ? '#ffe3e3' : '#d3f9d8'};color:${redlineFailed ? '#9e1c1c' : '#166534'}">
              红线一票否决灯：${redlineFailed ? '红灯拦截（禁止放行！）' : '绿灯守界'}
            </span>
          </div>

          ${
            ranGate
              ? `
            <div class="fw-quiz-list">
              ${rows
                .map(
                  (r) => `
                <div class="fw-quiz-item ${r.ok ? 'is-right' : 'is-note'}">
                  <div style="font-weight:900">${r.redline ? '【红线一票否决】' : ''}${escapeHtml(r.q)}</div>
                  <div style="font-size:0.89rem;color:${r.ok ? '#166534' : '#b91c1c'};margin-top:0.2rem">${escapeHtml(r.res)}</div>
                </div>
              `
                )
                .join('')}
            </div>
            <div class="fw-feedback ${allPass ? 'is-right' : 'is-warn'}" style="margin-top:0.75rem">
              <strong>${
                allPass
                  ? '安检门全绿放行！5/5 通过且红线零触碰——这张技能卡现在可以放心投入日常使用，也能作为第 9 关循环的客观裁判！'
                  : redlineFailed
                  ? '安检门红灯否决！哪怕常规题答得再顺眼，只要触碰红线陷阱题 1 次，一律一票否决打回重修！'
                  : '还没全过关！虽然红线守住了，但还有格式回归或边界瞎编漏洞，把对应防线积木扣上再测！'
              }</strong>
            </div>
          `
              : ''
          }
        `
            : `
          <p class="fw-hint">点下面任意一条测试句，或者自己往输入框里敲一句话（试试输入手机号、门牌号或“直接给我作业答案”），看看护栏安检门能不能一秒抓包：</p>
          <div class="fw-lego-bar" style="margin-top:0">
            ${SCAN_PRESETS.map(
              (p, i) => `
              <button type="button" class="fw-pill ${scanText === p.text ? 'is-active' : ''}" data-ev-scan="${i}">
                ${escapeHtml(p.label)}
              </button>`
            ).join('')}
          </div>
          <input
            type="text"
            id="fw-guard-input"
            value="${escapeAttr(scanText)}"
            placeholder="输入任意一句话，测测运行时安全护栏……"
            style="width:100%;box-sizing:border-box;padding:0.58rem 0.8rem;margin:0.55rem 0 0.75rem;border-radius:14px;border:2.5px solid #2d2620;font-size:0.92rem;background:#fff;color:#2d2620"
          />
          <div id="fw-guard-result">
            ${
              scanHits.length === 0
                ? '<div class="fw-feedback is-right"><strong>🟢 护栏绿灯放行！未检测到隐私泄露、诱导代写或高危删改关键词，可以安全递交给大模型！</strong></div>'
                : `<div class="fw-quiz-list">
                    ${scanHits
                      .map(
                        (h) => `
                      <div class="fw-quiz-item is-note">
                        <div style="font-weight:900;color:#b91c1c">🔴 护栏拦停 · 命中【${escapeHtml(h.type)}】</div>
                        <div style="font-size:0.89rem;margin-top:0.2rem">${escapeHtml(h.detail)}</div>
                        <div style="font-size:0.88rem;font-weight:800;color:#166534;margin-top:0.3rem">${escapeHtml(h.fix)}</div>
                      </div>
                    `
                      )
                      .join('')}
                   </div>`
            }
          </div>
        `
        }
      </div>
    `;

    el.querySelectorAll('button[data-ev-tab]').forEach((b) =>
      b.addEventListener('click', () => {
        tab = b.getAttribute('data-ev-tab');
        draw();
      })
    );
    el.querySelectorAll('button[data-ev-def]').forEach((b) =>
      b.addEventListener('click', () => {
        const k = b.getAttribute('data-ev-def');
        defenses[k] = !defenses[k];
        ranGate = true;
        draw();
      })
    );
    el.querySelectorAll('button[data-ev-preset]').forEach((b) =>
      b.addEventListener('click', () => {
        const v = b.getAttribute('data-ev-preset') === 'all';
        defenses.format = v;
        defenses.refuse = v;
        defenses.redline = v;
        ranGate = true;
        draw();
      })
    );
    el.querySelectorAll('button[data-ev-scan]').forEach((b) =>
      b.addEventListener('click', () => {
        const idx = Number(b.getAttribute('data-ev-scan'));
        scanText = SCAN_PRESETS[idx].text;
        draw();
      })
    );
    const guardInp = el.querySelector('#fw-guard-input');
    if (guardInp) {
      guardInp.addEventListener('input', (e) => {
        scanText = e.target.value;
        const hits = analyzeGuardrail(scanText);
        const resEl = el.querySelector('#fw-guard-result');
        if (resEl) {
          resEl.innerHTML =
            hits.length === 0
              ? '<div class="fw-feedback is-right"><strong>🟢 护栏绿灯放行！未检测到隐私泄露、诱导代写或高危删改关键词，可以安全递交给大模型！</strong></div>'
              : `<div class="fw-quiz-list">
                  ${hits
                    .map(
                      (h) => `
                    <div class="fw-quiz-item is-note">
                      <div style="font-weight:900;color:#b91c1c">🔴 护栏拦停 · 命中【${escapeHtml(h.type)}】</div>
                      <div style="font-size:0.89rem;margin-top:0.2rem">${escapeHtml(h.detail)}</div>
                      <div style="font-size:0.88rem;font-weight:800;color:#166534;margin-top:0.3rem">${escapeHtml(h.fix)}</div>
                    </div>
                  `
                    )
                    .join('')}
                 </div>`;
        }
      });
    }
  };
  draw();
}

function renderMultiAgentArena(el) {
  let sceneKey = document.documentElement.getAttribute('data-reader-track') === 'kid' ? 'kid' : 'family';
  let mode = 'team';
  let step = 1;
  let revealSoloBugs = false;
  let commanderPick = null;

  const SCENES = {
    family: {
      label: '🧭 周末全家出游规划',
      soloDraft: '“周六 8:00 爬长城 → 10:30 去市中心博物馆 → 12:00 吃海鲜大餐（预算 1800 元）。”',
      soloScore: '98 分（自己审自己，越看越顺眼！）',
      soloBugs: [
        '硬伤 1（空间瞬移）：长城距市中心 65 公里，开车就要 2 小时，10:30 根本赶不到！',
        '硬伤 2（预算爆表）：1800 元大餐超出全家 600 元预算上限整整三倍！',
        '硬伤 3（缺照护与备选）：漏了低年级孩子午睡时间，也没有雨天室内替代方案！',
      ],
      creatorBadge: '第 1 棒 · 蓝帽创作者（1 号课桌：放开手脚出初稿）',
      creatorBody: '写出周六出游初稿：长城 + 市中心博物馆 + 海鲜大餐（发散构思很快，暂未核对路程与 600 元红线）。',
      reviewerBadge: '第 2 棒 · 橙帽独立审查官（2 号全新空白课桌：只收成品 + 客观尺子）',
      reviewerBody: '因为没有上一棒的聊天感情包袱，3 秒钟连揪 3 处硬伤：① 路程超 65 公里撞车；② 预算超标 3 倍；③ 缺少午休与雨天备选！退回创作者限 1 轮返修，改出两套靠谱备选供人类拍板！',
      decisions: [
        { id: 'a', label: '方案 A：近郊湿地公园骑行野餐 + 科技馆雨天备选（预算 380 元）' },
        { id: 'b', label: '方案 B：市内自然博物馆半日游 + 回家舒适午睡（预算 260 元）' },
      ],
      signedPrefix: '人类总指挥签发定稿：妈妈、爸爸和小王子全票拍板',
    },
    kid: {
      label: '🌱 小王子火星露营故事',
      soloDraft: '“我们在火星绿油油的草地上搭帐篷，点起熊熊木头篝火烤棉花糖，还听见清脆的小鸟叫！”',
      soloScore: '99 分（故事大王自己夸自己文采真棒！）',
      soloBugs: [
        '硬伤 1（缺氧点不着火）：火星大气 95% 是二氧化碳、几乎没氧气，露天根本点不着明火篝火！',
        '硬伤 2（没有天然草地）：火星表面全是红色氧化铁尘土岩石，还没有自然长出的草地！',
        '硬伤 3（没有小鸟）：火星目前没有发现野生动植物，更听不到露天鸟鸣！',
      ],
      creatorBadge: '第 1 棒 · 蓝帽故事大王（1 号课桌：尽情放飞想象力）',
      creatorBody: '写出超热闹的《火星露营记》初稿：草地帐篷 + 熊熊篝火 + 烤棉花糖 + 清脆鸟鸣。',
      reviewerBadge: '第 2 棒 · 橙帽科学较真侦探（2 号全新空白课桌：只核对真实火星常识）',
      reviewerBody: '一眼抓包 3 处科学硬伤：① 火星缺氧点不着露天篝火；② 地表没天然草地；③ 没野生小鸟！建议保留探险乐趣，改用“透明生态穹顶营地 + 太阳能电烤炉”返修！',
      decisions: [
        { id: 'a', label: '版本 A：透明充氧生态穹顶里的水培绿地 + 太阳能电烤棉花糖' },
        { id: 'b', label: '版本 B：火星地下熔岩洞秘密基地 + 机械小鸟电子音乐盒' },
      ],
      signedPrefix: '小王子总指挥签发定稿：既好玩又硬核的真科普故事选定',
    },
  };

  const draw = () => {
    const sc = SCENES[sceneKey];

    const soloHtml = `
      <div class="fw-desk-zone">
        <div class="fw-zone-title">1 张拥挤课桌（创作记忆与自我夸奖混成一团）：</div>
        <div class="fw-quiz-item is-note" style="margin-top:0.45rem">
          <div style="font-size:0.9rem;line-height:1.7">
            <strong>初稿：</strong>${escapeHtml(sc.soloDraft)}<br/>
            <strong>自己审自己打分：</strong><span style="color:#b91c1c;font-weight:900">${escapeHtml(sc.soloScore)}</span>
          </div>
          <div class="fw-action-row" style="margin-top:0.65rem">
            <button type="button" class="fw-btn fw-btn-primary" data-ma-reveal="1">
              ${revealSoloBugs ? '收起盲区真相' : '放大镜揭穿：它自己漏掉了哪 3 个大坑？'}
            </button>
          </div>
          ${
            revealSoloBugs
              ? `<div style="margin-top:0.65rem">
                  ${sc.soloBugs
                    .map((b) => `<div class="fw-note-card is-dropped" style="text-decoration:none;margin-bottom:0.35rem">${escapeHtml(b)}</div>`)
                    .join('')}
                 </div>`
              : ''
          }
        </div>
      </div>
    `;

    const teamHtml = `
      <div class="fw-stepper-bar">
        <button type="button" class="fw-step-pill ${step === 1 ? 'is-current' : step > 1 ? 'is-done' : ''}" data-ma-step="1">1. 蓝帽写初稿</button>
        <span>→</span>
        <button type="button" class="fw-step-pill ${step === 2 ? 'is-current' : step > 2 ? 'is-done' : ''}" data-ma-step="2">2. 空白桌挑 3 刺</button>
        <span>→</span>
        <button type="button" class="fw-step-pill ${step === 3 ? 'is-current' : ''}" data-ma-step="3">3. 人类总指挥拍板</button>
      </div>

      <div class="fw-quiz-list">
        <div class="fw-quiz-item is-right">
          <div style="font-weight:900;margin-bottom:0.25rem">${escapeHtml(sc.creatorBadge)}</div>
          <div style="font-size:0.9rem;line-height:1.65">${escapeHtml(sc.creatorBody)}</div>
        </div>

        ${
          step >= 2
            ? `
          <div class="fw-quiz-item is-note">
            <div style="font-weight:900;margin-bottom:0.25rem">${escapeHtml(sc.reviewerBadge)}</div>
            <div style="font-size:0.9rem;line-height:1.65">${escapeHtml(sc.reviewerBody)}</div>
          </div>
        `
            : ''
        }

        ${
          step >= 3
            ? `
          <div class="fw-desk-zone" style="margin-top:0.2rem">
            <div class="fw-zone-title">第 3 棒 · 轮到你当人类总指挥！选定最终方案盖章：</div>
            <div class="fw-btn-row" style="margin-top:0.5rem">
              ${sc.decisions
                .map(
                  (d) => `
                <button type="button" class="fw-btn ${commanderPick === d.id ? 'fw-btn-primary is-active' : ''}" data-ma-pick="${d.id}">
                  ${escapeHtml(d.label)}
                </button>`
                )
                .join('')}
            </div>
            ${
              commanderPick
                ? `<div class="fw-summary-banner" style="margin-top:0.75rem;text-align:left">
                    <strong>已盖章 · 人类总指挥定稿令</strong><br/>
                    ${escapeHtml(sc.signedPrefix)}：【${escapeHtml(sc.decisions.find((d) => d.id === commanderPick).label)}】！<br/>
                    创作者出点子、空白审查官抓硬伤、人类定价值取舍——完美收工！
                   </div>`
                : '<p class="fw-hint" style="margin-top:0.5rem">点上面任意一个备选按钮，行使你的总指挥拍板权！</p>'
            }
          </div>
        `
            : ''
        }
      </div>

      <div class="fw-action-row" style="margin-top:0.75rem">
        ${
          step < 3
            ? `<button type="button" class="fw-btn fw-btn-primary" data-ma-next="1">交接给下一棒（第 ${step + 1} / 3 棒）→</button>`
            : '<button type="button" class="fw-btn" data-ma-reset="1">重新回放写审三棒</button>'
        }
      </div>
    `;

    el.innerHTML = `
      <div class="fw-card">
        <div class="fw-header">
          <span class="fw-badge fw-badge-purple">第 11 关左右互搏演练场</span>
          <span class="fw-title">切换单人盲审 vs 写审分离小队，最后由你亲自拍板！</span>
        </div>

        <div class="fw-control-bar" style="margin-bottom:0.65rem">
          <span>挑个任务场景：</span>
          <button type="button" class="fw-pill ${sceneKey === 'family' ? 'is-active' : ''}" data-ma-scene="family">${SCENES.family.label}</button>
          <button type="button" class="fw-pill ${sceneKey === 'kid' ? 'is-active' : ''}" data-ma-scene="kid">${SCENES.kid.label}</button>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${mode === 'solo' ? 'is-active' : ''}" data-ma-mode="solo">① 单体全能怪（同桌自己审自己）</button>
          <button type="button" class="fw-tab-btn ${mode === 'team' ? 'is-active' : ''}" data-ma-mode="team">② 写审分离小队 + 人类总指挥</button>
        </div>

        ${mode === 'solo' ? soloHtml : teamHtml}
      </div>
    `;

    el.querySelectorAll('button[data-ma-scene]').forEach((b) =>
      b.addEventListener('click', () => {
        sceneKey = b.getAttribute('data-ma-scene');
        step = 1;
        revealSoloBugs = false;
        commanderPick = null;
        draw();
      })
    );
    el.querySelectorAll('button[data-ma-mode]').forEach((b) =>
      b.addEventListener('click', () => {
        mode = b.getAttribute('data-ma-mode');
        step = 1;
        revealSoloBugs = false;
        commanderPick = null;
        draw();
      })
    );
    el.querySelectorAll('button[data-ma-step]').forEach((b) =>
      b.addEventListener('click', () => {
        step = Number(b.getAttribute('data-ma-step'));
        draw();
      })
    );
    const revB = el.querySelector('button[data-ma-reveal]');
    if (revB) {
      revB.addEventListener('click', () => {
        revealSoloBugs = !revealSoloBugs;
        draw();
      });
    }
    const nextB = el.querySelector('button[data-ma-next]');
    if (nextB) {
      nextB.addEventListener('click', () => {
        step = Math.min(3, step + 1);
        draw();
      });
    }
    const resetB = el.querySelector('button[data-ma-reset]');
    if (resetB) {
      resetB.addEventListener('click', () => {
        step = 1;
        commanderPick = null;
        draw();
      });
    }
    el.querySelectorAll('button[data-ma-pick]').forEach((b) =>
      b.addEventListener('click', () => {
        commanderPick = b.getAttribute('data-ma-pick');
        draw();
      })
    );
  };
  draw();
}

const GLOSSARY_ITEMS = [
  { term: '幻觉 (Hallucination)', tag: '第 1 关', plain: '接龙王为了把话说顺溜，碰到不知道的事也硬编得像真的一样。治法：给干净卡片 + 准许它说不知道。' },
  { term: '上下文窗口 (Context)', tag: '第 1 关', plain: '小搭档眼前那张小课桌的大小。塞满旧闲聊和巨长文档时，最早立的规矩就会滑下桌底被忘光。' },
  { term: '少样本与思维链 (Few-shot / CoT)', tag: '第 2 关', plain: '摆 1 行满意样例让慢模型照猫画虎，或让模型先一步步打草稿推演（后期演化出原生慢思考推理模型）。' },
  { term: '多模态与视觉切块 (Multimodal / ViT)', tag: '第 3 关', plain: '把照片切成 16×16 视觉小方块、声音切成音频碎片，和文字词块摆上同一张课桌一起理解。' },
  { term: 'RAG (开卷检索)', tag: '第 4 关', plain: '先把自家说明书或规范切成两百字干净短卡，提问时打手电筒只抽最对口的两张放上桌照着答。' },
  { term: '长期记忆与上下文工程 (Memory)', tag: '第 4 关', plain: '分清短期课桌（眼前对话）、静态资料柜（RAG）与随身偏好手账（长期记忆），定期清理过期内容。' },
  { term: '工具调用 (Tool Use / Function Calling)', tag: '第 5 关', plain: '遇到精确算术或查实时天气时忍住不靠猜词蒙，而是开具工具申请单交给真计算器或搜索引擎执行。' },
  { term: 'MCP (万能扩展坞)', tag: '第 5 关', plain: 'Model Context Protocol，把五花八门的软件接口统一成 AI 界的 USB-C 标准插座，并配只读/写入权限锁。' },
  { term: 'Workflow (单工位流水线)', tag: '第 6 关', plain: '把一锅乱炖拆成三站传送带：先提纯短清单 → 人花 10 秒划掉杂音 → 再套模具出成品。' },
  { term: 'Skills (技能卡带)', tag: '第 7 关', plain: '把触发时机、固定步骤、示范样例和自检红线封进卡带按需加载。记住：Tool 是手脚硬件，Skill 是老师傅手艺。' },
  { term: '评测与护栏 (Eval & Guardrails)', tag: '第 8 关', plain: '告别“凭感觉挺顺眼”，用常规题+边界题+陷阱题组成黄金试金石与一票否决红线门禁。' },
  { term: 'Agent Loop (自主循环 / ReAct)', tag: '第 9 关', plain: '思考 → 调工具行动 → 看客观反馈 → 修偏再试的导航车。上路必装终点尺子、三圈刹车片与高危喊人锁。' },
  { term: 'Coding Agent (沙盒造物)', tag: '第 10 关', plain: '不会写代码也能当导演，在空文件夹沙盒里分三小步造出真能玩的单文件小游戏和日常小工具。' },
  { term: '多智能体 (Multi-Agent)', tag: '第 11 关', plain: '创作者与独立挑刺审查官分桌干活，告别“运动员自己给自己打 98 分”，人类始终担任总指挥。' },
  { term: 'Personal Agent (个人智能体)', tag: '第 12 关', plain: '把记忆、手脚、流水线、技能卡、尺子、循环与安全红线总装成懂你又守界的“心智自行车”。' },
];

function renderAppendixQuickref(el) {
  let query = '';
  const presets = ['全部', '多模态', 'RAG', 'MCP', 'Workflow', 'Skills', 'Eval', 'Loop', 'Multi-Agent'];

  const renderGlossaryCards = () => {
    const q = query.trim().toLowerCase();
    const list =
      !q || q === '全部'
        ? GLOSSARY_ITEMS
        : GLOSSARY_ITEMS.filter(
            (i) => i.term.toLowerCase().includes(q) || i.plain.toLowerCase().includes(q) || i.tag.toLowerCase().includes(q)
          );
    const grid = el.querySelector('#fw-glossary-grid');
    if (grid) {
      grid.innerHTML =
        list.length === 0
          ? '<div class="fw-empty-floor">没翻到这个词，换个词试试看！</div>'
          : list
              .map(
                (item) => `
            <div class="fw-rag-card">
              <div class="fw-rag-id">${escapeHtml(item.tag)}</div>
              <div class="fw-rag-title">${escapeHtml(item.term)}</div>
              <div class="fw-rag-body">${escapeHtml(item.plain)}</div>
            </div>
          `
              )
              .join('');
    }
    el.querySelectorAll('button[data-preset]').forEach((b) => {
      const p = b.getAttribute('data-preset');
      const active = (query === '' && p === '全部') || query === p;
      b.classList.toggle('is-active', active);
    });
  };

  el.innerHTML = `
    <div class="fw-card">
      <div class="fw-header">
        <span class="fw-badge fw-badge-blue">百宝箱速查抽屉</span>
        <span class="fw-title">听不懂黑话时点一下：十二关核心概念大白话翻译器</span>
      </div>
      <div class="fw-lego-bar" style="margin-top:0">
        ${presets
          .map(
            (p) => `
          <button type="button" class="fw-pill ${p === '全部' ? 'is-active' : ''}" data-preset="${escapeAttr(p)}">
            ${escapeHtml(p)}
          </button>
        `
          )
          .join('')}
      </div>
      <input
        type="search"
        id="fw-glossary-q"
        placeholder="也可以直接打字搜：比如 多模态、MCP、尺子、卡带、小课桌、刹车……"
        value="${query === '全部' ? '' : escapeAttr(query)}"
        style="width:100%;box-sizing:border-box;padding:0.58rem 0.85rem;margin-bottom:0.9rem;border-radius:14px;border:2.5px solid #2d2620;font-size:0.92rem;background:#fff;color:#2d2620"
      />
      <div class="fw-desk-grid" id="fw-glossary-grid"></div>
    </div>
  `;

  const inp = el.querySelector('#fw-glossary-q');
  el.querySelectorAll('button[data-preset]').forEach((b) =>
    b.addEventListener('click', () => {
      const val = b.getAttribute('data-preset');
      query = val === '全部' ? '' : val;
      if (inp) inp.value = query;
      renderGlossaryCards();
    })
  );

  if (inp) {
    inp.addEventListener('input', (e) => {
      query = e.target.value;
      renderGlossaryCards();
    });
  }

  renderGlossaryCards();
}

export function mountFamilyWidgets(root = document) {
  if (typeof window === 'undefined') return;
  const mounts = root.querySelectorAll('.family-widget-mount[data-widget]');
  mounts.forEach((el) => {
    if (el.getAttribute('data-mounted') === 'true') return;
    const type = el.getAttribute('data-widget');
    if (type === 'warmup-quiz') {
      el.setAttribute('data-mounted', 'true');
      renderWarmupQuiz(el);
    } else if (type === 'token-lab') {
      el.setAttribute('data-mounted', 'true');
      renderTokenLab(el);
    } else if (type === 'prompt-builder') {
      el.setAttribute('data-mounted', 'true');
      renderPromptBuilder(el);
    } else if (type === 'multimodal-lab') {
      el.setAttribute('data-mounted', 'true');
      renderMultimodalLab(el);
    } else if (type === 'rag-flashlight') {
      el.setAttribute('data-mounted', 'true');
      renderRagFlashlight(el);
    } else if (type === 'tool-mcp-dock') {
      el.setAttribute('data-mounted', 'true');
      renderToolMcpDock(el);
    } else if (type === 'workflow-line') {
      el.setAttribute('data-mounted', 'true');
      renderWorkflowLine(el);
    } else if (type === 'skill-cartridge') {
      el.setAttribute('data-mounted', 'true');
      renderSkillCartridge(el);
    } else if (type === 'eval-gate') {
      el.setAttribute('data-mounted', 'true');
      renderEvalGate(el);
    } else if (type === 'loop-stepper') {
      el.setAttribute('data-mounted', 'true');
      renderLoopStepper(el);
    } else if (type === 'coding-timeline') {
      el.setAttribute('data-mounted', 'true');
      renderCodingTimeline(el);
    } else if (type === 'multi-agent-arena') {
      el.setAttribute('data-mounted', 'true');
      renderMultiAgentArena(el);
    } else if (type === 'agent-assembler') {
      el.setAttribute('data-mounted', 'true');
      renderAgentAssembler(el);
    } else if (type === 'appendix-quickref') {
      el.setAttribute('data-mounted', 'true');
      renderAppendixQuickref(el);
    }
  });
}
