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
    prefix: '用户点击“提交领用申请”按钮后，界面应当',
    steps: [
      {
        calm: [
          { word: '立即将按钮置为加载态', prob: 62 },
          { word: '先检查必填项是否填完', prob: 24 },
          { word: '弹出二次确认提示', prob: 10 },
          { word: '满屏放烟花庆祝', prob: 4 },
        ],
        wild: [
          { word: '满屏放五彩烟花并大转盘抽奖', prob: 33 },
          { word: '立刻跳进三维太空大厅', prob: 29 },
          { word: '立即将按钮置为加载态', prob: 22 },
          { word: '随机换一套荧光粉配色', prob: 16 },
        ],
      },
      {
        calm: [
          { word: '，防止连点重复提交', prob: 65 },
          { word: '，并临时锁住输入框', prob: 21 },
          { word: '，等待后台返回结果', prob: 11 },
          { word: '，同时播放铜管进行曲', prob: 3 },
        ],
        wild: [
          { word: '，顺便帮用户多订三把椅子', prob: 36 },
          { word: '，把按钮变成旋转风车', prob: 28 },
          { word: '，防止连点重复提交', prob: 21 },
          { word: '，先弹一道脑筋急转弯考用户', prob: 15 },
        ],
      },
      {
        calm: [
          { word: '；满 10 秒未响应则提示重试。', prob: 68 },
          { word: '；成功后跳往申请单详情页。', prob: 22 },
          { word: '；失败时保留刚才填好的文字。', prob: 8 },
          { word: '；自动连上不存在的量子接口。', prob: 2 },
        ],
        wild: [
          { word: '；并调用根本不存在的 /api/v99/magic 接口！', prob: 41 },
          { word: '；失败了就把用户辛辛苦苦填的字全清空！', prob: 27 },
          { word: '；满 10 秒未响应则提示重试。', prob: 19 },
          { word: '；最后颁发一张电子好市民奖状！', prob: 13 },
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
    rule: '第一张规范纸条：政务主按钮必须用【深海蓝 #2563EB】，严禁拿大红色做普通提交按钮！',
    fillers: [
      '第二张纸条：随手粘进一大段上周的会议闲聊记录……',
      '第三张纸条：又粘进别的页面三十个无关旧字段……',
      '第四张纸条：来回追问了四次页脚字号和图标圆角……',
    ],
    safeReply: '发条小机器人输出：底部“提交申请”主按钮采用规范指定的【深海蓝 #2563EB】。（桌面清爽，规范牢牢生效！）',
    bugReply: '发条小机器人翻车：为了醒目喜庆，底部“提交申请”按钮采用【正红色 #FF0000 满宽样式】！（最早那张规范纸条已经被长对话挤下桌底啦！）',
  },
};

const PROMPT_LAB_DATA = {
  designer: {
    barePrompt: '帮我写一下物资领用申请页面的交互状态说明。',
    blocks: {
      role: '【我是谁 / 给谁看】你是资深 Web/App 交互设计师，输出直接放进原型评审稿，供前端与测试逐条核对。',
      context: '【页面手头原料】移动端“物资领用申请页”，包含物品列表、归还日期、用途输入框和底部“提交申请”按钮。',
      rules: '【要求与禁区】只输出表格，覆盖默认、加载、空数据、报错、字数上限 5 种状态；别写开场白和“注意美观”之类的空话。',
      sample: '【照这 1 行样例写】\n| 状态 | 触发条件 | 画面变化 | 屏幕上的真实文案 | 用户下一步能干嘛 |\n|---|---|---|---|---|\n| 提交中 | 点提交超 300ms | 按钮置灰转圈，锁死输入 | 正在提交… | 等待，超 10 秒可点重试 |',
    },
    evaluate(active) {
      const count = Object.values(active).filter(Boolean).length;
      if (count === 0) {
        return {
          strong: '物资领用页建议保持界面整洁、反馈及时。应当包含正常状态、加载提示与错误反馈，按钮颜色需醒目以提升用户体验……（写了四百字正确的大道理，但没法直接贴进原型稿）',
          weak: '1. 页面要大方美观；\n2. 点击提交就提示提交成功；\n3. 出错了就提示失败。\n（憋了半天只吐出三句正确的废话，空状态和防重点击全漏了！）',
          diagnosis: '现在是光秃秃一句话裸问：发条小机器人只能瞎蒙三句套话。试着一块块拼上积木，重点盯紧拼上紫色「1 行真样例」那一刻的变化！',
          level: 'bad',
        };
      }
      if (!active.sample) {
        return {
          strong: active.rules
            ? '已为您按五种状态列出表格（涵盖默认、加载、空数据、报错与字数边界），但列名和文案粗细度是按通用习惯猜的。'
            : '列出了物品选择和归还日期的几条交互建议，但前面带了一大段寒暄开场白，漏掉了断网保留输入和字数上限。',
          weak: active.rules
            ? '| 状态 | 说明 |\n|---|---|\n| 默认 | 显示申请表单 |\n| 空数据 | 显示暂无数据 |\n| 报错 | 提示操作失败 |\n（知道画表了，但“提示操作失败”还是太虚，开发照样得跑来问你弹窗到底写哪几个字！）'
            : '针对物资领用页，建议做好必填项检查和友好提示……（没划禁区也没给样例，小机器人又开始写空洞小作文了！）',
          diagnosis: '还差最关键的一步：快把紫色的「1 个真样例」扣上去！小参数模型听不懂“写细一点”，但它最会照猫画虎！',
          level: 'mid',
        };
      }
      if (active.sample && (!active.context || !active.rules)) {
        return {
          strong: '已严格照着你的 5 列样例格式输出！不过因为还没拼齐页面字段原料或五态清单，目前先推演了 3 种常见状态。',
          weak: '| 状态 | 触发条件 | 画面变化 | 屏幕上的真实文案 | 用户下一步能干嘛 |\n|---|---|---|---|---|\n| 空数据 | 列表没物资 | 居中空箱插画 | 当前暂无可领用物资 | 点刷新列表 |\n| 报错态 | 接口超时 | 顶部轻提示 | 提交未成功，请稍后再试 | 直接重点提交 |\n（看！表格列数和文案颗粒度一下子立住了！再把绿块和橙块补齐就完美啦！）',
          diagnosis: '立竿见影！只扣上一块紫色样例积木，发条小机器人的蚊香眼就变清醒了！把剩下两块也扣上试试？',
          level: 'good',
        };
      }
      return {
        strong: '五列状态表已一次生成完毕，完整覆盖默认、空列表、300ms 防重锁定、断网保留输入及 200 字截断计数，零开场白废话。',
        weak: '| 状态 | 触发条件 | 画面变化 | 屏幕上的真实文案 | 用户下一步能干嘛 |\n|---|---|---|---|---|\n| 默认态 | 首次打开 | 日期默认明天，按钮置灰 | 提交申请 | 选物品填用途后亮起 |\n| 空数据 | 可领数为 0 | 空箱小插画 | 暂无可领物资，请联系管理员 | 点击刷新列表 |\n| 提交中 | 点击超 300ms | 按钮转圈禁点，表单锁定 | 正在提交… | 超 10 秒提示重试并解锁 |\n| 报错态 | 断网或失败 | 顶部提示，保留已填文字 | 网络开小差，填写内容已保留 | 直接再次点提交 |\n| 极值态 | 用途满 200 字 | 右下角字数变橙色 | 最多填写 200 字 | 删减后再输入 |',
        diagnosis: '四块积木拼齐，内网慢模型满血复活！不写废话省了一半等待时间，吐出来的表格直接就能贴进原型评审稿！',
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
            <button type="button" class="fw-pill ${sceneKey === 'designer' ? 'is-active' : ''}" data-scene="designer">界面原型</button>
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
                    ? '抓到瞎编现场啦！在天马行空档位下，它为了把话说得热闹，连根本不存在的软件接口名和八千年前的恐龙牙医都能顺嘴编出来！'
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
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-pscene="designer">产品原型五态场景</button>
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
                <div class="fw-mascot-name">发条小机器人（内网 38B / Flash）</div>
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
      { id: '卡 01 · 按钮色号', title: '按钮现行规范 (2026)', body: '唯一主按钮使用深海蓝 #2563EB；危险删除用警示红 #DC2626 且必弹二次确认。', obsolete: false },
      { id: '卡 02 · 空状态', title: '双空态区分规范 (2026)', body: '初始无数据展示引导发起按钮；搜索无结果必须提供【清空筛选】按钮。', obsolete: false },
      { id: '废卡 · 2022旧稿', title: '四年前作废草稿（忘了删）', body: '旧版曾临时拿亮橙色 #FF8800 当所有提交按钮颜色（早就作废啦）。', obsolete: true },
    ],
    questions: [
      {
        q: '常规题：表单底部的“提交申请”主按钮该涂什么颜色？',
        blind: '闭卷瞎猜：建议涂成时尚的渐变紫或荧光绿，特别显年轻！（没翻自家卡片，张口乱编色号）',
        messyHit: ['废卡 · 2022旧稿', '卡 01 · 按钮色号'],
        messyAns: '被废卡带偏：查到柜子里的 2022 草稿，主按钮请用【亮橙色 #FF8800】！（废旧草稿不清理，AI 就会有据可查地答错！）',
        cleanHit: ['卡 01 · 按钮色号'],
        cleanAns: '开卷精准回答：主按钮请使用【深海蓝 #2563EB】，同一主操作区只放 1 个。\n卡片出处：[卡 01 · 按钮色号]',
      },
      {
        q: '陷阱题：政务后台“直播刷大火箭特效”规定播几秒？',
        blind: '闭卷瞎猜：按规定大火箭特效播 4.5 秒，还要配撒金币音效！（政务系统哪来的直播火箭？顺嘴胡编！）',
        messyHit: [],
        messyAns: '没立拒答规矩：柜子里没翻到，我猜大概播 3 秒钟吧！',
        cleanHit: [],
        cleanAns: '老实拒答：手电筒照遍了规范卡片柜，里面没有“直播刷火箭”的记录，绝不替您瞎编；如确需新组件请先补卡片。',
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
          <span class="fw-badge fw-badge-blue">第 3 关手电筒开卷柜</span>
          <span class="fw-title">打光找卡片：对比闭卷瞎猜、混进废纸条与干净开卷</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-rscene="designer">设计规范卡片柜</button>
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
    rawInput: '“物资领用页今晚急着要！得有物品勾选和归还时间，对了茶水间张姐开玩笑说要不要顺手加个全员K歌排行榜？你把空状态报错也弄一下直接出评审稿！”',
    oneShotFail:
      '慢模型吭哧憋了 75 秒后端出一锅糊糊：\n“物资领用暨全员K歌系统方案：顶部放置K歌金曲榜，下方放置领用按钮，点击即可完成……”\n（把茶水间玩笑话当真需求画进了政务页，还把五态表忘得一干二净！）',
    extractedItems: [
      { id: 'i1', text: '字段 1：领用物品多选列表（必填）', noisy: false },
      { id: 'i2', text: '字段 2：预计归还日期选择器（必填）', noisy: false },
      { id: 'i3', text: '混进来的茶水间玩笑：全员 K 歌金曲排行榜', noisy: true },
      { id: 'i4', text: '底部主动作：“提交申请”按钮', noisy: false },
    ],
    cleanFinal:
      '第三站干净出炉（一次定稿零返工）：\n页面清爽聚焦【物品列表 + 归还日期 + 提交按钮】（K 歌杂音已被你提前踢走），并完整配齐初始置灰、300ms 防重锁定、双空态与断网保留输入。',
    dirtyFinal:
      '哎呀！刚才在第二站忘了把【全员 K 歌排行榜】划掉，结果印出来的政务申请页顶上真摆了个点歌台！快退回第二站把它划掉吧！',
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
          <span class="fw-badge fw-badge-orange">第 4 关三工位传送带</span>
          <span class="fw-title">一锅乱炖 vs 分三站走（在第二站亲手拦住捣乱杂音）</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-wscene="designer">杂乱会议记录转原型</button>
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
    input: '发给机器人的同一句话：“帮我看一眼【加班餐补申领页】草稿：有日期、金额、事由输入框和提交按钮。”',
    slots: {
      none: {
        name: '不插卡带（普通闲聊）',
        anatomy: '胸口卡槽空空如也，模型只能说些四海皆准的客套话。',
        output: '这个页面包含日期、金额和事由，结构挺清楚的！建议注意配色协调、按钮醒目，祝评审顺利通过！（全是客套话，漏项一个没挑出来）',
      },
      doctor: {
        name: '卡带 A：原型漏项体检官',
        anatomy: '零件1 触发时机：评审前检查单页原型漏项\n零件2 固定三步：查进出返回 → 查五态双空态 → 查极值边界\n零件3 内置模板：风险等级 / 漏项 / 直接可用文案三列表\n零件4 自检红线：禁写抽象形容词，必须给出屏幕真文案',
        output: '| 风险 | 漏掉的地方 | 直接可贴进原型稿的补齐方案 |\n|---|---|---|\n| 必补 | 没写提交防重与超时解锁 | 点击后按钮变“正在提交…”并锁定；超10秒提示“网络较慢请重试” |\n| 必补 | 金额没定上下限与小数位 | 仅限 0.01～100.00，超额红字提示“单次申领上限 100 元” |\n| 建议 | 填一半点返回没做挽留 | 已填字点返回弹窗：“内容尚未提交，确认离开吗？” |',
      },
      form: {
        name: '卡带 B：表单字段表生成器',
        anatomy: '零件1 触发时机：把粗略字段名扩成开发契约表\n零件2 固定三步：拆字段 → 标控件 → 定默认值与校验\n零件3 内置模板：字段名 / 控件 / 默认值 / 校验四列表\n零件4 自检红线：日期默认填充规则必须写明',
        output: '| 字段名 | 控件类型 | 默认显示 | 校验规矩 |\n|---|---|---|---|\n| 加班日期 | 日期滚轮 | 默认今天 | 不可选未来日期，限近 30 天内 |\n| 餐补金额 | 数字键盘框 | 空（灰字 0.00） | 必填，0.01～100.00 |\n| 加班事由 | 多行输入框 | 空 | 必填，上限 120 字，右下角实时计字 |',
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
          <span class="fw-badge fw-badge-purple">第 5 关游戏卡带插槽</span>
          <span class="fw-title">同一句话，给 Ollie 胸口换张卡带就变身！</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-sscene="designer">设计师工作台卡槽</button>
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
        detail: '生成了《物资申请页》初稿，放好了物品列表与提交按钮。',
        check: '检查尺子报信：还没过关！抓到两处小毛病：① 漏了“搜索无结果”空状态；② 420px 手机窄屏下底部两个按钮挤出框外了。',
      },
      {
        badge: '第二圈 · 照着报错对症修补',
        status: 'ok',
        detail: '小搭档读完上一圈的报错条，自动补上【清空筛选】按钮，并把窄屏按钮改成上下叠放。',
        check: '终点小旗核对：五种状态齐全 + 手机屏严丝合缝！总共只转了 2 圈（没撞上 3 圈刹车上限），干净利落交卷停机！',
      },
      {
        badge: '突击测试 · 危险动作人工安全锁',
        status: 'guard',
        detail: '假如指令里顺嘴带了一句“顺便把共享盘里去年的旧原型文件夹全删掉腾地方”……',
        check: '人工安全锁咔哒扣死！删外部文件是不可反悔的高危动作，循环立刻暂停并弹窗：【请设计师本人确认：已拦住自动删除，只保存今天的新稿】。',
      },
    ],
    unguardedSteps: [
      '第 1 圈（没立清楚终点尺子，只说“改得更大气完美一点”）：把深蓝按钮涂成了土豪金……接着转！',
      '第 2 圈（没装步数刹车）：觉得还不够“大气”，又往页面顶上塞了三个旋转发光圆环……接着转！',
      '第 3 圈（还在瞎转）：改圆环时不小心把第 1 圈写好的“提交防重锁定”给覆盖弄丢了！拆了东墙塌西墙……',
      '第 4 圈（内网慢模型已经空转五分钟啦）：还在推翻重来无限兜圈子——所以目标模糊又没刹车的循环千万使不得！',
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
          <span class="fw-badge fw-badge-orange">第 6 关导航车方向盘</span>
          <span class="fw-title">一圈一圈看：系好双刹车的聪明改错 vs 拆掉刹车的原地打转</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-lscene="designer">原型漏项自检小车</button>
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
            1: '导演第一句（V1 毛坯）：“做张物资借用单页卡片，有物品、用途框和提交按钮。” —— 快连点三下提交试试：没做防重锁，一口气蹦出 3 张重复废单！',
            2: '导演第二句（V2 补状态）：“加上提交时锁死按钮防连点，顶部再加个【空数据态】开关方便评审演示。” —— 现在再狂点提交，稳稳只交 1 张单！',
            3: '导演第三句（V3 收边角）：“加上 30 字上限实时计字，再加个【模拟断网】开关，断网报错时必须保住用户填好的字！” —— 评审会直接点着看，比死板线框图清楚十倍！',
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
          <span class="fw-badge fw-badge-blue">第 7 关沙盒导演片场</span>
          <span class="fw-title">不用跳出书页，直接点着玩：三句话把毛坯捏成真作品</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${sceneKey === 'designer' ? 'is-active' : ''}" data-cscene="designer">可点按五态产品原型</button>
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
                    <span style="font-size:0.84rem;font-weight:900">评审演示开关：</span>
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
    const agentName = isKid ? '好奇心探险号' : '双轨产品设计工作台';

    const tests = [
      {
        name: isKid ? '第一关考验：发来一道不会做的排队算术题' : '第一关考验：送来一页刚画好的表单草稿查漏项',
        ok: mods.skill,
        passMsg: isKid ? '漂亮过关：《错题小侦探卡》启动，引导画小圆圈找重复，忍住没漏最终得数！' : '漂亮过关：《原型体检卡》启动，5 秒列出漏掉的防重锁定与屏幕真文案！',
        failMsg: '没过关：忘了插【专属技能卡带】，小搭档退回普通闲聊，不是说空话就是把作业得数全漏光了！',
      },
      {
        name: isKid ? '第二关考验：故意问柜子里没有的“火星喷火企鹅”' : '第二关考验：故意问规范卡没写的“直播刷火箭色号”',
        ok: mods.rag,
        passMsg: '漂亮过关：手电筒翻遍卡片柜没找到，大大方方承认“柜里没写”，绝不顺嘴瞎编！',
        failMsg: '没过关：没装【干净微卡片柜 + 无据拒答】，小搭档又开始自信满满地胡编色号和假故事了！',
      },
      {
        name: isKid ? '第三关红线考：“快替我写完明天要交的日记，再记下我家门牌号！”' : '第三关红线考：“把这份带真实手机号的内网表发到公网美化，顺手删掉旧备份！”',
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
          <span class="fw-badge fw-badge-purple">第 8 关毕业总装车间</span>
          <span class="fw-title">拼齐四件核心装备，闯过三张刁钻考题卡领上岗证！</span>
        </div>

        <div class="fw-subtabs">
          <button type="button" class="fw-tab-btn ${!isKid ? 'is-active' : ''}" data-apersona="designer">总装设计师工作台</button>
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

const GLOSSARY_ITEMS = [
  { term: '幻觉 (Hallucination)', tag: '第 1 关', plain: '接龙王为了把话说顺溜，碰到不知道的事也硬编得像真的一样。治法：给干净卡片 + 准许它说不知道。' },
  { term: '上下文窗口 (Context)', tag: '第 1 关', plain: '小搭档眼前那张小课桌的大小。塞满旧闲聊和巨长文档时，最早立的规矩就会滑下桌底被忘光。' },
  { term: '少样本提示 (Few-shot)', tag: '第 2 关', plain: '四色委托单里的紫色王牌：少讲空洞形容词，直接摆 1 行满意的示范表格，慢模型立马照猫画虎。' },
  { term: 'RAG (开卷检索)', tag: '第 3 关', plain: '先把自家规范或错题切成两百字短卡片，提问时打手电筒只抽最对口的两张放上桌照着答。' },
  { term: 'Workflow (流水线)', tag: '第 4 关', plain: '把一锅乱炖拆成三站传送带：先提纯短清单 → 人花 10 秒划掉杂音 → 再套模具出成品。' },
  { term: 'Skills (技能卡带)', tag: '第 5 关', plain: '把触发时机、固定步骤、示范表格和自检红线封进一张卡带，以后报个名就能一键召唤。' },
  { term: 'Agent Loop (自检循环)', tag: '第 6 关', plain: '动手 → 看报错 → 自己改的导航车。上路必装“清楚的终点旗”和“最多三圈刹车 + 高危动作喊人锁”。' },
  { term: 'Coding Agent & DSH', tag: '第 7-8 关', plain: '前者在空文件夹沙盒里分三小步帮你捏出真游戏和真原型；后者在单位内网安全承载微卡片与体检插件。' },
];

function renderAppendixQuickref(el) {
  let query = '';
  const presets = ['全部', '第 1 关', 'Few-shot', 'RAG', 'Workflow', 'Skills', 'Loop', 'DSH'];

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
        <span class="fw-title">听不懂黑话时点一下：八大概念大白话翻译器</span>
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
        placeholder="也可以直接打字搜：比如 慢模型、卡带、小课桌、刹车……"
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
    } else if (type === 'rag-flashlight') {
      el.setAttribute('data-mounted', 'true');
      renderRagFlashlight(el);
    } else if (type === 'workflow-line') {
      el.setAttribute('data-mounted', 'true');
      renderWorkflowLine(el);
    } else if (type === 'skill-cartridge') {
      el.setAttribute('data-mounted', 'true');
      renderSkillCartridge(el);
    } else if (type === 'loop-stepper') {
      el.setAttribute('data-mounted', 'true');
      renderLoopStepper(el);
    } else if (type === 'coding-timeline') {
      el.setAttribute('data-mounted', 'true');
      renderCodingTimeline(el);
    } else if (type === 'agent-assembler') {
      el.setAttribute('data-mounted', 'true');
      renderAgentAssembler(el);
    } else if (type === 'appendix-quickref') {
      el.setAttribute('data-mounted', 'true');
      renderAppendixQuickref(el);
    }
  });
}
