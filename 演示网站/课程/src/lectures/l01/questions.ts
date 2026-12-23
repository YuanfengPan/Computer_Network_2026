import { checkAnswer, type CheckResult, type Question, type Submission } from '../../shared/checker'

function compactAnswer(value: string): string {
  return value.replace(/\s+/g, '')
}

export function checkLecture01Answer(question: Question, submission: Submission): CheckResult {
  if (question.kind === 'term' && submission.kind === 'term') {
    const compactQuestion = { ...question, accepted: question.accepted.map(compactAnswer) }
    return checkAnswer(compactQuestion, { kind: 'term', value: compactAnswer(submission.value) })
  }
  return checkAnswer(question, submission)
}

const source = (pages: string) => ({
  file: '课程资料/01-课件/第一讲_(1) 课程介绍.pptx',
  pages,
})

export const lecture01Questions: Question[] = [
  {
    id: 'l01-q1',
    lectureId: '01',
    kind: 'diagram',
    boundState: 'internet-1969-four-nodes',
    stem: '先把「互联网节点扩展」动画的场景设为「全球主干」，播放或单步到年份落在 1969.0 到 1971.9，画面只出现最初节点。此时出现的四个节点是哪些？',
    explanation: '课件写明 1969 年 ARPANET 诞生，四个节点是 UCLA、SRI、UCSB、Utah。动画在 1969.0–1971.9 只点亮这四个节点。',
    source: source('约第 22 页'),
    examTag: '重点',
    inner: {
      id: 'l01-q1-inner',
      lectureId: '01',
      kind: 'multiple',
      stem: '最初四个节点',
      explanation: '',
      source: source('约第 22 页'),
      options: [
        { id: 'ucla', text: 'UCLA' },
        { id: 'sri', text: 'SRI' },
        { id: 'ucsb', text: 'UCSB' },
        { id: 'utah', text: 'Utah' },
        { id: 'mit', text: 'MIT' },
        { id: 'bbn', text: 'BBN' },
      ],
      answer: ['ucla', 'sri', 'ucsb', 'utah'],
    },
  },
  {
    id: 'l01-q2',
    lectureId: '01',
    kind: 'diagram',
    boundState: 'cred-after-dump',
    stem: '播放「拖库—洗库—撞库」动画，在记录已经离开网站 A、尚未进入洗库阶段时暂停。此刻刚完成的步骤是哪一项？',
    explanation: '课件顺序是拖库、洗库、撞库。拖库是盗走用户资料；此时洗库和撞库都还没开始。',
    source: source('约第 44 页'),
    examTag: '了解',
    inner: {
      id: 'l01-q2-inner',
      lectureId: '01',
      kind: 'single',
      stem: '刚完成的步骤',
      explanation: '',
      source: source('约第 44 页'),
      options: [
        { id: 'dump', text: '拖库：盗走用户资料' },
        { id: 'wash', text: '洗库：黑产把用户数据变现' },
        { id: 'stuff', text: '撞库：到其他网站尝试登录' },
      ],
      answer: 'dump',
    },
  },
  {
    id: 'l01-q3',
    lectureId: '01',
    kind: 'diagram',
    boundState: 'cred-stuff-same',
    stem: '保持「网站 B 与网站 A 使用相同密码」打开，把撞库动画播放到结束。网站 B 的结果是什么？',
    explanation: '撞库是拿已泄露的账号密码到其他网站尝试。若两站密码相同，登录会成功。课件因此提醒检查密码是否足够复杂、是否在不同网站重复使用。',
    source: source('约第 44 页'),
    examTag: '了解',
    inner: {
      id: 'l01-q3-inner',
      lectureId: '01',
      kind: 'single',
      stem: '网站 B 的结果',
      explanation: '',
      source: source('约第 44 页'),
      options: [
        { id: 'ok', text: '相同密码登录成功' },
        { id: 'fail', text: '密码不同，登录失败' },
        { id: 'dump', text: '网站 B 的用户库被直接拖走' },
      ],
      answer: 'ok',
    },
  },
  {
    id: 'l01-q4',
    lectureId: '01',
    kind: 'diagram',
    boundState: 'cred-stuff-diff',
    stem: '关闭「网站 B 与网站 A 使用相同密码」，再把撞库动画播放到结束。判断：此时撞库仍然成功。若判断为错，请写出网站 B 的结果。',
    explanation: '关闭相同密码后，动画结束状态变为 cred-stuff-diff，网站 B 显示「密码不同，登录失败」。',
    source: source('约第 44 页'),
    examTag: '了解',
    inner: {
      id: 'l01-q4-inner',
      lectureId: '01',
      kind: 'truefalse',
      stem: '撞库仍然成功',
      explanation: '',
      source: source('约第 44 页'),
      answer: false,
      acceptedCorrections: [
        '密码不同，登录失败',
        '密码不同登录失败',
        '网站 B 登录失败',
        '撞库失败',
      ],
    },
  },
  {
    id: 'l01-q5',
    lectureId: '01',
    kind: 'term',
    stem: '用课件口径说明 Internet（因特网）是什么。',
    explanation: 'Internet 特指遵循 TCP/IP、用路由器把各种计算机网络互连起来、覆盖全球的特定互连网，是专用名词。internet 才是泛指。',
    source: source('约第 31 页'),
    examTag: '重点',
    accepted: [
      '特指遵循 TCP/IP 标准、利用路由器将各种计算机网络互连起来而形成的、覆盖全球的、特定的互连网',
      '特指遵循TCP/IP标准、利用路由器将各种计算机网络互连起来而形成的、覆盖全球的、特定的互连网',
      '遵循TCP/IP、用路由器互联、覆盖全球的特定互连网',
      '遵循 TCP/IP 标准、利用路由器将各种计算机网络互连起来而形成的、覆盖全球的特定互连网',
    ],
  },
  {
    id: 'l01-q6',
    lectureId: '01',
    kind: 'single',
    stem: '关于病毒和蠕虫，哪一项符合课件？',
    explanation: '病毒需要某种形式的用户交互才能不断传播；蠕虫是无需用户明显交互即可运行和传播的独立程序。',
    source: source('约第 39 页'),
    examTag: '重点',
    options: [
      { id: 'A', text: '病毒无需用户交互即可传播，蠕虫必须由用户打开附件' },
      { id: 'B', text: '病毒需要用户交互才能不断传播，蠕虫无需用户明显交互即可传播' },
      { id: 'C', text: '二者都只能通过网页缓存传播' },
      { id: 'D', text: '蠕虫必须先建立电路交换连接' },
    ],
    answer: 'B',
  },
  {
    id: 'l01-q7',
    lectureId: '01',
    kind: 'fill',
    stem: '本课平时成绩占百分之多少？只填数字。',
    explanation: '课件写明平时 60%，由 4 次编程 Lab 构成，每次 15%；期末闭卷 40%。',
    source: source('约第 7 页'),
    examTag: '了解',
    accepted: ['60', '60%', '百分之60', '百分之六十'],
  },
  {
    id: 'l01-q8',
    lectureId: '01',
    kind: 'short',
    stem: '什么是 Gray Failure？按课件举出的现象作答。',
    explanation: '课件把 Gray Failure 作为网络管理难以复现与测试的例子，例如间歇性或随机丢失数据、性能下降。',
    source: source('约第 51 页'),
    examTag: '了解',
    autoGrade: true,
    reference: 'Gray Failure 指难以直接判定的故障，例如间歇性或随机丢失数据、性能下降，可能由电子元件老化等因素导致。',
    points: [
      {
        id: 'hard',
        label: '指出这是难以复现或难以直接看见的故障',
        keywordGroups: [['Gray Failure', '灰色故障', '难以复现', '难以测试', '间歇']],
      },
      {
        id: 'symptom',
        label: '给出课件中的现象',
        keywordGroups: [['丢失', '丢包', '性能下降', '随机']],
      },
    ],
  },
]
