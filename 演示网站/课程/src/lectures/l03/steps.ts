import { cueAt, type SlideCue } from '../../shared/player/cue'
import type { DiagramQuestion, Question, SingleQuestion, TextQuestion, TrueFalseQuestion } from '../../shared'
import type { HttpMode } from './httpScene'

const file = '课程资料/01-课件/第二讲_应用层-(1)Web与HTTP.pptx'

export interface HttpCueOptions {
  revisit: boolean
  cacheHit: boolean
  modified: boolean
}

export interface HttpStep {
  id: string
  startMs: number
  endMs: number
  caption: string
  client: string
  middle: string
  server: string
  slide: SlideCue
  question: Question
}

function slide(page: number, alt: string): SlideCue {
  return {
    page,
    src: `${import.meta.env.BASE_URL}slides/l03/page-${page}.png`,
    alt,
  }
}

function source(pages: string) {
  return { file, pages }
}

function single(
  id: string,
  stem: string,
  options: { id: string; text: string }[],
  answer: string,
  explanation: string,
  pages: string,
): SingleQuestion {
  return {
    id,
    lectureId: '03',
    kind: 'single',
    examTag: '重点',
    stem,
    options,
    answer,
    explanation,
    source: source(pages),
  }
}

function fill(id: string, stem: string, accepted: string[], explanation: string, pages: string): TextQuestion {
  return {
    id,
    lectureId: '03',
    kind: 'fill',
    examTag: '重点',
    stem,
    accepted,
    explanation,
    source: source(pages),
  }
}

function judge(
  id: string,
  stem: string,
  answer: boolean,
  explanation: string,
  pages: string,
  acceptedCorrections?: string[],
): TrueFalseQuestion {
  return {
    id,
    lectureId: '03',
    kind: 'truefalse',
    examTag: '重点',
    stem,
    answer,
    acceptedCorrections,
    explanation,
    source: source(pages),
  }
}

function diagram(
  id: string,
  boundState: string,
  stem: string,
  inner: DiagramQuestion['inner'],
  explanation: string,
  pages: string,
): DiagramQuestion {
  return {
    id,
    lectureId: '03',
    kind: 'diagram',
    examTag: '重点',
    boundState,
    stem,
    inner,
    explanation,
    source: source(pages),
  }
}

const SLIDE_43 = slide(43, '课件第 43 页：HTTP1.0 执行过程')
const SLIDE_44 = slide(44, '课件第 44 页：非持久连接和持久连接')
const SLIDE_45 = slide(45, '课件第 45 页：HTTP 1.x 比较')
const SLIDE_46 = slide(46, '课件第 46 页：HTTP 2 多路复用')
const SLIDE_62 = slide(62, '课件第 62 页：代理服务器缓存')
const SLIDE_64 = slide(64, '课件第 64 页：代理缓存性能分析')
const SLIDE_65 = slide(65, '课件第 65 页：缓存一致性与询问式策略')
const SLIDE_66 = slide(66, '课件第 66 页：询问式缓存与条件 GET')
const SLIDE_69 = slide(69, '课件第 69 页：Cookie 保持用户状态')
const SLIDE_70 = slide(70, '课件第 70 页：Cookie 与后端数据库')

const OBJECTS = ['index.html', 'a.jpg', 'b.jpg'] as const

function v10Steps(): HttpStep[] {
  const steps: HttpStep[] = []
  OBJECTS.forEach((name, index) => {
    const start = index * 2500
    const n = index + 1
    steps.push(
      {
        id: `v10-o${index}-hs`,
        startMs: start,
        endMs: start + 1050,
        caption: `第 ${n} 次连接：正在为 ${name} 做三次握手。`,
        client: `为 ${name} 发起握手`,
        middle: '直连，无代理',
        server: `接受第 ${n} 次握手`,
        slide: SLIDE_43,
        question: single(
          `l03-step-v10-o${index}-hs`,
          `当前正在为哪个对象建立第 ${n} 条 TCP 连接？`,
          [
            { id: 'A', text: 'index.html' },
            { id: 'B', text: 'a.jpg' },
            { id: 'C', text: 'b.jpg' },
            { id: 'D', text: '三个对象共用这一条连接' },
          ],
          index === 0 ? 'A' : index === 1 ? 'B' : 'C',
          `第 43 页：HTTP/1.0 为每个对象单独建立连接。这一步是为 ${name} 握手。`,
          '第 43 页',
        ),
      },
      {
        id: `v10-o${index}-get`,
        startMs: start + 1050,
        endMs: start + 1500,
        caption: `第 ${n} 次连接：浏览器发出 GET /${name}。`,
        client: `发出 GET /${name}`,
        middle: '直连，无代理',
        server: `等待 ${name} 的请求`,
        slide: SLIDE_43,
        question: fill(
          `l03-step-v10-o${index}-get`,
          '这一条在途 GET 正在取哪个对象？只写文件名。',
          [name, `/${name}`, `GET /${name}`, `GET ${name}`],
          `画面上的请求是 GET ${name}，对应第 43 页该次连接的 Request。`,
          '第 43 页',
        ),
      },
      {
        id: `v10-o${index}-resp`,
        startMs: start + 1500,
        endMs: start + 2050,
        caption: `第 ${n} 次连接：服务器返回 ${name} 的 200 响应。`,
        client: `接收 ${name}`,
        middle: '直连，无代理',
        server: `返回 200 ${name}`,
        slide: SLIDE_43,
        question: judge(
          `l03-step-v10-o${index}-resp`,
          `判断：这一步的响应正在送回 ${name}。`,
          true,
          `第 43 页该次连接的 Response 送回当前对象 ${name}。`,
          '第 43 页',
        ),
      },
      {
        id: `v10-o${index}-close`,
        startMs: start + 2050,
        endMs: start + 2500,
        caption: `第 ${n} 次连接：传完 ${name} 后关闭 TCP。`,
        client: index === 0 ? '已收到 index.html' : index === 1 ? '已收到 index.html、a.jpg' : '已收到三个对象',
        middle: '直连，无代理',
        server: `关闭第 ${n} 条连接`,
        slide: SLIDE_43,
        question: single(
          `l03-step-v10-o${index}-close`,
          `传完 ${name} 之后，HTTP/1.0 对这条连接做什么？`,
          [
            { id: 'A', text: '保持连接，继续在同一条 TCP 上取下一个对象' },
            { id: 'B', text: '关闭这条 TCP 连接' },
            { id: 'C', text: '改用 UDP 发送剩余对象' },
            { id: 'D', text: '立刻改走 HTTP/2 多路复用' },
          ],
          'B',
          '第 43、44 页：HTTP/1.0 缺省非持久，响应后关闭连接。',
          '第 43–44 页',
        ),
      },
    )
  })
  steps.push({
    id: 'v10-done',
    startMs: 7500,
    endMs: 7500,
    caption: '三次连接结束：页面加 2 幅图共完成 3 次完整连接。',
    client: '已收到 index.html、a.jpg、b.jpg',
    middle: '直连，无代理',
    server: '三次连接都已关闭',
    slide: SLIDE_43,
    question: diagram(
      'l03-step-v10-done',
      'l03-http10-complete',
      '演示已到 HTTP/1.0 结束。页面含 2 幅图时，一共要几次完整的连接过程？',
      fill(
        'l03-step-v10-done-inner',
        '完整连接次数',
        ['3', '三次', '3次'],
        'HTML 一次，两幅图各一次。',
        '第 43 页',
      ),
      '第 43 页写明该页面包含 2 幅 jpg 时，需要执行三次完整的连接过程。',
      '第 43 页',
    ),
  })
  return steps
}

function v11Steps(): HttpStep[] {
  return [
    {
      id: 'v11-hs',
      startMs: 0,
      endMs: 1050,
      caption: 'HTTP/1.1：先建立一条持久 TCP 连接。',
      client: '正在建立持久连接',
      middle: '一条 TCP 连接',
      server: '接受握手',
      slide: SLIDE_44,
      question: judge(
        'l03-step-v11-hs',
        '判断：HTTP/1.1 缺省使用持久连接，三个对象可以共用这一条 TCP。',
        true,
        '第 44 页：HTTP/1.1 缺省为持久连接。',
        '第 44 页',
      ),
    },
    {
      id: 'v11-get-0',
      startMs: 1050,
      endMs: 1450,
      caption: '持久连接上发出 GET /index.html，此时还没有请求图片。',
      client: '发出 GET /index.html',
      middle: '一条 TCP 连接',
      server: '等待 index.html',
      slide: SLIDE_45,
      question: fill(
        'l03-step-v11-get-0',
        '这一步在途请求取哪个对象？只写文件名。',
        ['index.html', '/index.html', 'GET /index.html'],
        'HTTP/1.1 先取 HTML，图片要等这个响应回来再请求。',
        '第 45 页',
      ),
    },
    {
      id: 'v11-resp-0',
      startMs: 1450,
      endMs: 2010,
      caption: '收到 index.html 的 200 响应，连接保持不关。',
      client: '接收 index.html',
      middle: '连接保持',
      server: '返回 200 index.html',
      slide: SLIDE_45,
      question: judge(
        'l03-step-v11-resp-0',
        '判断：HTTP/1.1 收到 index.html 后必须立刻关闭 TCP。',
        false,
        '第 44 页：持久连接在响应后保持连接，再接收下一个请求。',
        '第 44–45 页',
        ['持久连接在响应后保持，不立刻关闭', 'HTTP/1.1 响应后保持连接'],
      ),
    },
    {
      id: 'v11-get-1',
      startMs: 2010,
      endMs: 2410,
      caption: '同一条连接上发出 GET /a.jpg。',
      client: '发出 GET /a.jpg',
      middle: '连接保持',
      server: '等待 a.jpg',
      slide: SLIDE_45,
      question: fill(
        'l03-step-v11-get-1',
        '当前 GET 正在取哪个对象？只写文件名。',
        ['a.jpg', '/a.jpg', 'GET /a.jpg'],
        '第 45 页中间一列：HTML 响应之后才请求 image1.jpg，演示里对应 a.jpg。',
        '第 45 页',
      ),
    },
    {
      id: 'v11-resp-1',
      startMs: 2410,
      endMs: 2970,
      caption: '收到 a.jpg 的 200 响应，仍不关闭连接。',
      client: '接收 a.jpg',
      middle: '连接保持',
      server: '返回 200 a.jpg',
      slide: SLIDE_45,
      question: single(
        'l03-step-v11-resp-1',
        '这一步送回的是哪个对象？',
        [
          { id: 'A', text: 'index.html' },
          { id: 'B', text: 'a.jpg' },
          { id: 'C', text: 'b.jpg' },
          { id: 'D', text: '三个对象一起返回' },
        ],
        'B',
        '非流水线的 HTTP/1.1 一次只等一个响应，当前是 a.jpg。',
        '第 45 页',
      ),
    },
    {
      id: 'v11-get-2',
      startMs: 2970,
      endMs: 3370,
      caption: '同一条连接上发出 GET /b.jpg。',
      client: '发出 GET /b.jpg',
      middle: '连接保持',
      server: '等待 b.jpg',
      slide: SLIDE_45,
      question: fill(
        'l03-step-v11-get-2',
        '当前 GET 正在取哪个对象？只写文件名。',
        ['b.jpg', '/b.jpg', 'GET /b.jpg'],
        '前两个对象已经返回，现在请求 b.jpg。',
        '第 45 页',
      ),
    },
    {
      id: 'v11-resp-2',
      startMs: 3370,
      endMs: 3930,
      caption: '收到 b.jpg 的 200 响应。三个对象都走同一条 TCP。',
      client: '接收 b.jpg',
      middle: '连接保持',
      server: '返回 200 b.jpg',
      slide: SLIDE_45,
      question: judge(
        'l03-step-v11-resp-2',
        '判断：到这一步为止，三个对象共用了一条 TCP 连接。',
        true,
        '第 44、45 页：持久连接在相同 TCP 上反复请求和响应。',
        '第 44–45 页',
      ),
    },
    {
      id: 'v11-close',
      startMs: 3930,
      endMs: 4230,
      caption: '三个对象都已取回，随后关闭这条持久连接。',
      client: '已收到三个对象',
      middle: '准备关闭',
      server: '保持后关闭',
      slide: SLIDE_44,
      question: single(
        'l03-step-v11-close',
        'HTTP/1.1 取回三个对象，缺省用几条 TCP 连接？',
        [
          { id: 'A', text: '1 条' },
          { id: 'B', text: '2 条' },
          { id: 'C', text: '3 条' },
          { id: 'D', text: '每个报文一条' },
        ],
        'A',
        '持久连接让请求和响应走同一条 TCP。',
        '第 44 页',
      ),
    },
    {
      id: 'v11-done',
      startMs: 4230,
      endMs: 4230,
      caption: 'HTTP/1.1 持久连接结束：三个对象共用一条 TCP，响应后再请求下一个。',
      client: '已收到 index.html、a.jpg、b.jpg',
      middle: '一条 TCP 连接',
      server: '逐个响应完毕',
      slide: SLIDE_45,
      question: diagram(
        'l03-step-v11-done',
        'l03-http11-complete',
        '演示已到 HTTP/1.1 结束。三个对象一共建立了几条 TCP 连接？',
        fill('l03-step-v11-done-inner', 'TCP 连接条数', ['1', '一条', '1条'], '持久连接只需一条。', '第 44 页'),
        '第 44 页：HTTP/1.1 缺省持久连接。',
        '第 44–45 页',
      ),
    },
  ]
}

function pipeSteps(): HttpStep[] {
  return [
    {
      id: 'pipe-hs',
      startMs: 0,
      endMs: 1050,
      caption: '流水线开始前，先建立一条持久 TCP 连接。',
      client: '正在建立持久连接',
      middle: '一条 TCP 连接',
      server: '接受握手',
      slide: SLIDE_44,
      question: judge(
        'l03-step-pipe-hs',
        '判断：HTTP/1.1 流水线仍然先建立 TCP 连接。',
        true,
        '流水线发生在已经建立的持久连接上。',
        '第 44 页',
      ),
    },
    {
      id: 'pipe-get-0',
      startMs: 1050,
      endMs: 1270,
      caption: '流水线发出 GET /index.html，后面的图片请求即将跟上。',
      client: '发出 GET /index.html',
      middle: '流水线发送中',
      server: '开始收请求',
      slide: SLIDE_45,
      question: fill(
        'l03-step-pipe-get-0',
        '此刻最先发出的 GET 取哪个对象？只写文件名。',
        ['index.html', '/index.html'],
        '第 45 页右侧：先发出 GET /index.html。',
        '第 45 页',
      ),
    },
    {
      id: 'pipe-get-1',
      startMs: 1270,
      endMs: 1490,
      caption: 'index.html 的响应还没回来，又发出 GET /a.jpg。',
      client: '继续发出 GET /a.jpg',
      middle: '多个 GET 在途',
      server: '请求可以排队进入',
      slide: SLIDE_45,
      question: judge(
        'l03-step-pipe-get-1',
        '判断：流水线允许在前一个响应到达前继续发出下一个 GET。',
        true,
        '第 44、46 页：HTTP/1.1-pipeline 可以同时发送多个请求。',
        '第 44、46 页',
      ),
    },
    {
      id: 'pipe-get-2',
      startMs: 1490,
      endMs: 1910,
      caption: '流水线发出 GET /b.jpg。三个 GET 可以同时在路上。',
      client: '继续发出 GET /b.jpg',
      middle: '三个 GET 在途',
      server: '按收到顺序排队',
      slide: SLIDE_46,
      question: single(
        'l03-step-pipe-get-2',
        '流水线把三个 GET 都发出后，响应必须怎样返回？',
        [
          { id: 'A', text: '可以任意交错返回' },
          { id: 'B', text: '必须按请求顺序返回' },
          { id: 'C', text: '只返回最后一个对象' },
          { id: 'D', text: '每个响应都新建 TCP' },
        ],
        'B',
        '第 46 页：pipeline 要按顺序响应。交错是 HTTP/2 的能力。',
        '第 46 页',
      ),
    },
    {
      id: 'pipe-resp-0',
      startMs: 1910,
      endMs: 2430,
      caption: '流水线按序返回第一个响应：200 index.html。',
      client: '接收 index.html',
      middle: '按序响应',
      server: '先响应 index.html',
      slide: SLIDE_45,
      question: fill(
        'l03-step-pipe-resp-0',
        '按序返回的第一个对象是哪个？只写文件名。',
        ['index.html', '/index.html'],
        '请求顺序是 index.html、a.jpg、b.jpg，响应也按这个顺序。',
        '第 45–46 页',
      ),
    },
    {
      id: 'pipe-resp-1',
      startMs: 2430,
      endMs: 2950,
      caption: '流水线按序返回第二个响应：200 a.jpg。',
      client: '接收 a.jpg',
      middle: '按序响应',
      server: '再响应 a.jpg',
      slide: SLIDE_45,
      question: judge(
        'l03-step-pipe-resp-1',
        '判断：即使 b.jpg 更小，流水线也可以先于 a.jpg 把它送回。',
        false,
        '第 46 页：pipeline 要按顺序响应，不能交错插队。',
        '第 46 页',
        ['流水线必须按请求顺序响应', '不能先返回后面的对象'],
      ),
    },
    {
      id: 'pipe-resp-2',
      startMs: 2950,
      endMs: 3470,
      caption: '流水线按序返回第三个响应：200 b.jpg。',
      client: '接收 b.jpg',
      middle: '按序响应',
      server: '最后响应 b.jpg',
      slide: SLIDE_46,
      question: fill(
        'l03-step-pipe-resp-2',
        '这一步送回的对象文件名是什么？',
        ['b.jpg', '/b.jpg'],
        '三个响应的最后一个是 b.jpg。',
        '第 45 页',
      ),
    },
    {
      id: 'pipe-close',
      startMs: 3470,
      endMs: 3770,
      caption: '三个对象都已按序返回，随后关闭这条连接。',
      client: '已收到三个对象',
      middle: '准备关闭',
      server: '保持后关闭',
      slide: SLIDE_44,
      question: single(
        'l03-step-pipe-close',
        '流水线减少的是哪一类等待？',
        [
          { id: 'A', text: '可以不等前一个响应就发出后续请求' },
          { id: 'B', text: '可以不用建立 TCP' },
          { id: 'C', text: '响应可以任意交错' },
          { id: 'D', text: '不再需要 HTTP 请求' },
        ],
        'A',
        '第 44 页：流水线减少往返等待，但仍按序响应。',
        '第 44 页',
      ),
    },
    {
      id: 'pipe-done',
      startMs: 3770,
      endMs: 3770,
      caption: 'HTTP/1.1 流水线结束：请求可以连续发出，响应仍按请求顺序返回。',
      client: '已收到 index.html、a.jpg、b.jpg',
      middle: '一条 TCP 连接',
      server: '按序响应完毕',
      slide: SLIDE_46,
      question: diagram(
        'l03-step-pipe-done',
        'l03-pipeline-complete',
        '演示已到流水线结束。响应必须怎样返回？',
        single(
          'l03-step-pipe-done-inner',
          '流水线的响应顺序',
          [
            { id: 'A', text: '可以任意交错返回' },
            { id: 'B', text: '必须按请求顺序返回' },
            { id: 'C', text: '服务器可以只响应最后一个请求' },
            { id: 'D', text: '每个响应都要新建一条 TCP 连接' },
          ],
          'B',
          '流水线仍要求按序响应。',
          '第 46 页',
        ),
        '第 44、46 页：pipeline 可以同时发送多个请求，但要按顺序响应。',
        '第 44、46 页',
      ),
    },
  ]
}

function h2Steps(): HttpStep[] {
  return [
    {
      id: 'h2-hs',
      startMs: 0,
      endMs: 1100,
      caption: 'HTTP/2 仍先建立一条 TCP 连接。',
      client: '正在建立 TCP',
      middle: '二进制帧 / 多条流',
      server: '接受握手',
      slide: SLIDE_46,
      question: judge(
        'l03-step-h2-hs',
        '判断：HTTP/2 把传输层从 TCP 换成了 UDP。',
        false,
        '第 46–47 页：HTTP/2 仍用 TCP。换成 UDP+QUIC 的是 HTTP/3。',
        '第 46–47 页',
        ['HTTP/2 仍使用 TCP', '换成 UDP 的是 HTTP/3'],
      ),
    },
    {
      id: 'h2-req-1',
      startMs: 1100,
      endMs: 1280,
      caption: '流 1 发出 GET index.html。',
      client: '流 1 请求 html',
      middle: '多条流',
      server: '可交错接收',
      slide: SLIDE_46,
      question: fill(
        'l03-step-h2-req-1',
        '流 1 正在请求哪个对象？只写文件名。',
        ['index.html', 'html', '/index.html'],
        '演示里流 1 对应 GET html。',
        '第 46 页',
      ),
    },
    {
      id: 'h2-req-3',
      startMs: 1280,
      endMs: 1460,
      caption: '流 3 发出 GET a.jpg，不必等流 1 的响应。',
      client: '流 3 请求 a.jpg',
      middle: '多条流交错',
      server: '可交错接收',
      slide: SLIDE_46,
      question: judge(
        'l03-step-h2-req-3',
        '判断：HTTP/2 可以在一条连接上同时推进多条流。',
        true,
        '第 46 页：HTTP/2 请求和响应允许交错。',
        '第 46 页',
      ),
    },
    {
      id: 'h2-req-5',
      startMs: 1460,
      endMs: 1900,
      caption: '流 5 发出 GET b.jpg。三条请求流都已出发。',
      client: '流 5 请求 b.jpg',
      middle: '三条流已发出',
      server: '准备交错响应',
      slide: SLIDE_46,
      question: single(
        'l03-step-h2-req-5',
        'HTTP/2 相对 HTTP/1.1 流水线，响应顺序有何不同？',
        [
          { id: 'A', text: '仍然必须等前一个对象全部收完' },
          { id: 'B', text: '请求和响应可以交错' },
          { id: 'C', text: '不再使用连接' },
          { id: 'D', text: '只能返回一个对象' },
        ],
        'B',
        '第 46 页：HTTP/2 请求/响应允许交错。',
        '第 46 页',
      ),
    },
    {
      id: 'h2-data-3',
      startMs: 1900,
      endMs: 2080,
      caption: '流 3 先送回 a.jpg 的 DATA，不必等 html。',
      client: '先收到 a.jpg 帧',
      middle: '响应交错',
      server: '先发流 3',
      slide: SLIDE_46,
      question: fill(
        'l03-step-h2-data-3',
        '这一步先返回的是哪个对象？只写文件名。',
        ['a.jpg', '/a.jpg'],
        '演示里流 3 的 DATA 先于流 1 返回，这正是交错。',
        '第 46 页',
      ),
    },
    {
      id: 'h2-data-1',
      startMs: 2080,
      endMs: 2260,
      caption: '流 1 送回 index.html 的 DATA，与其他流交错。',
      client: '收到 html 帧',
      middle: '响应交错',
      server: '再发流 1',
      slide: SLIDE_46,
      question: judge(
        'l03-step-h2-data-1',
        '判断：此时画面处于 HTTP/2 响应交错阶段。',
        true,
        '流 1 的 DATA 在流 3 之后到达，请求和响应没有按单一顺序排队。',
        '第 46 页',
      ),
    },
    {
      id: 'h2-data-5',
      startMs: 2260,
      endMs: 2500,
      caption: '流 5 送回 b.jpg 的 DATA。',
      client: '收到 b.jpg 帧',
      middle: '响应交错',
      server: '再发流 5',
      slide: SLIDE_46,
      question: fill(
        'l03-step-h2-data-5',
        '这一步返回的对象文件名是什么？',
        ['b.jpg', '/b.jpg'],
        '流 5 对应 b.jpg。',
        '第 46 页',
      ),
    },
    {
      id: 'h2-delivered',
      startMs: 2500,
      endMs: 2800,
      caption: '三条流都已交付，连接上的帧已经交错传完。',
      client: '三条流都已交付',
      middle: '二进制帧 / 多条流',
      server: '交错响应完毕',
      slide: SLIDE_46,
      question: single(
        'l03-step-h2-delivered',
        '课件里 HTTP/2 增加的能力不包括哪一项？',
        [
          { id: 'A', text: '多路复用' },
          { id: 'B', text: '头部压缩' },
          { id: 'C', text: '服务器推送' },
          { id: 'D', text: '默认改用 UDP' },
        ],
        'D',
        '第 46 页列出多路复用、压缩和推送。UDP 属于第 47 页的 HTTP/3。',
        '第 46–47 页',
      ),
    },
    {
      id: 'h2-done',
      startMs: 2800,
      endMs: 2800,
      caption: 'HTTP/2 多路复用结束：请求和响应可以交错，不必等前一个对象全部收完。',
      client: '三条流都已交付',
      middle: '二进制帧 / 多条流',
      server: '可交错响应',
      slide: SLIDE_46,
      question: diagram(
        'l03-step-h2-done',
        'l03-http2-complete',
        '演示已到 HTTP/2 结束。HTTP/2 的响应能否交错？',
        judge(
          'l03-step-h2-done-inner',
          '判断：HTTP/2 允许请求和响应交错。',
          true,
          '第 46 页写明请求/响应允许交错。',
          '第 46 页',
        ),
        '第 46 页：HTTP/2 请求/响应允许交错，还可以自定义优先级。',
        '第 46 页',
      ),
    },
  ]
}

function cookieSteps(revisit: boolean): HttpStep[] {
  if (!revisit) {
    return [
      {
        id: 'cookie-first-get',
        startMs: 0,
        endMs: 700,
        caption: '首次访问：浏览器发出不含 Cookie 的 GET /。',
        client: '尚无 Cookie',
        middle: '无代理',
        server: '尚未分配 Cookie',
        slide: SLIDE_69,
        question: judge(
          'l03-step-cookie-first-get',
          '判断：首次请求已经携带服务器分配的 Cookie。',
          false,
          '第 69 页：第一次是常规 HTTP 请求，此时还没有 Cookie。',
          '第 69 页',
          ['首次请求不带 Cookie', 'Cookie 在首次响应里才分配'],
        ),
      },
      {
        id: 'cookie-first-set',
        startMs: 700,
        endMs: 1300,
        caption: '服务器用 Set-Cookie: SID=1678 分配标识，并写入后端库。',
        client: '尚无 Cookie',
        middle: '无代理',
        server: '数据库记录 SID=1678',
        slide: SLIDE_70,
        question: fill(
          'l03-step-cookie-first-set',
          '课件例子里，服务器分配给该用户的 Cookie 编号是多少？',
          ['1678', 'SID=1678', 'SID=1678'],
          '第 70 页：产生 cookie 1678 给用户。',
          '第 70 页',
        ),
      },
      {
        id: 'cookie-first-save',
        startMs: 1300,
        endMs: 1600,
        caption: '浏览器把 SID=1678 写入本机 Cookie 文件。',
        client: 'Cookie 文件写入 SID=1678',
        middle: '无代理',
        server: '数据库记录 SID=1678',
        slide: SLIDE_70,
        question: single(
          'l03-step-cookie-first-save',
          'Cookie 保存在哪里？',
          [
            { id: 'A', text: '只存在服务器内存，用户主机不保存' },
            { id: 'B', text: '用户主机，由浏览器管理' },
            { id: 'C', text: '路由器的转发表' },
            { id: 'D', text: 'DNS 缓存' },
          ],
          'B',
          '第 69 页：Cookie 保存在用户的主机中，由浏览器管理。',
          '第 69 页',
        ),
      },
      {
        id: 'cookie-first-done',
        startMs: 1600,
        endMs: 1600,
        caption: '首次访问结束：浏览器保存 Cookie。打开“再次访问”可看到后续请求带回 Cookie。',
        client: 'Cookie 文件写入 SID=1678',
        middle: '无代理',
        server: '数据库记录 SID=1678',
        slide: SLIDE_70,
        question: diagram(
          'l03-step-cookie-first-done',
          'l03-cookie-first-done',
          '首次访问已经结束。服务器靠什么给这次用户一个标识？',
          fill(
            'l03-step-cookie-first-done-inner',
            '响应首部中的关键字',
            ['Set-Cookie', 'set-cookie', 'Set Cookie'],
            '服务器在响应首部使用 Set-Cookie。',
            '第 69 页',
          ),
          '第 69 页：服务器在 HTTP 响应首部使用 set-cookie。',
          '第 69–70 页',
        ),
      },
    ]
  }
  return [
    {
      id: 'cookie-revisit-get',
      startMs: 0,
      endMs: 550,
      caption: '再次访问：请求携带 Cookie: SID=1678。',
      client: '请求携带 SID=1678',
      middle: '无代理',
      server: '等待带 Cookie 的请求',
      slide: SLIDE_70,
      question: fill(
        'l03-step-cookie-revisit-get',
        '这次请求带回的 Cookie 编号是多少？',
        ['1678', 'SID=1678', 'Cookie: SID=1678'],
        '第 70 页：一周以后再次访问时请求携带 cookie 1678。',
        '第 70 页',
      ),
    },
    {
      id: 'cookie-revisit-lookup',
      startMs: 550,
      endMs: 800,
      caption: '服务器以 Cookie 为关键字查后端数据库。',
      client: '请求携带 SID=1678',
      middle: '无代理',
      server: '查到该 Cookie 的记录',
      slide: SLIDE_70,
      question: judge(
        'l03-step-cookie-revisit-lookup',
        '判断：服务器用 Cookie 作为关键字查询后端数据库。',
        true,
        '第 69–70 页：后端数据库以 cookie 作为关键字。',
        '第 69–70 页',
      ),
    },
    {
      id: 'cookie-revisit-resp',
      startMs: 800,
      endMs: 1600,
      caption: '服务器按该用户状态返回页面。',
      client: '请求携带 SID=1678',
      middle: '无代理',
      server: '按 SID 返回页面',
      slide: SLIDE_69,
      question: single(
        'l03-step-cookie-revisit-resp',
        '后续请求携带 Cookie，主要是为了什么？',
        [
          { id: 'A', text: '表明这是之前请求的后续，接上用户状态' },
          { id: 'B', text: '替换 TCP 三次握手' },
          { id: 'C', text: '把 HTTP 改成有连接的传输层协议' },
          { id: 'D', text: '让代理停止缓存' },
        ],
        'A',
        '第 69 页：后继请求使用 Cookie，表明这是之前请求的后续。',
        '第 69 页',
      ),
    },
    {
      id: 'cookie-revisit-done',
      startMs: 1600,
      endMs: 1600,
      caption: '再次访问结束：请求带着 Cookie，服务器据此识别同一用户。',
      client: '请求携带 SID=1678',
      middle: '无代理',
      server: '查到该 Cookie 的记录',
      slide: SLIDE_70,
      question: diagram(
        'l03-step-cookie-revisit-done',
        'l03-cookie-revisit-done',
        '再次访问已经结束。请按演示排出 Cookie 过程的顺序。',
        {
          id: 'l03-step-cookie-revisit-done-inner',
          lectureId: '03',
          kind: 'order',
          stem: 'Cookie 过程顺序',
          steps: [
            { id: 'req', text: '浏览器发送不含 Cookie 的请求' },
            { id: 'set', text: '服务器响应 Set-Cookie 并在后端建记录' },
            { id: 'save', text: '浏览器保存 Cookie' },
            { id: 'next', text: '后续请求携带 Cookie，服务器按关键字查询' },
          ],
          answer: ['req', 'set', 'save', 'next'],
          explanation: '首次访问结束时浏览器已保存 SID=1678；再次访问结束时请求已带回该 Cookie。',
          source: source('第 69–70 页'),
        },
        '第 69–70 页：首次响应分配 Cookie，浏览器保存，后续请求带回，服务器以 Cookie 查后端数据库。',
        '第 69–70 页',
      ),
    },
  ]
}

function proxySteps(hit: boolean, modified: boolean): HttpStep[] {
  if (hit && !modified) {
    return [
      {
        id: 'proxy-hit-req',
        startMs: 0,
        endMs: 700,
        caption: '浏览器把 GET 发给代理，代理先查本地副本。',
        client: '等待代理',
        middle: '收到请求',
        server: '本次未访问',
        slide: SLIDE_62,
        question: judge(
          'l03-step-proxy-hit-req',
          '判断：浏览器把 HTTP 请求发给代理，而不是直接发给原始服务器。',
          true,
          '第 62 页：浏览器将所有 HTTP 请求发送到代理服务器。',
          '第 62 页',
        ),
      },
      {
        id: 'proxy-hit-return',
        startMs: 700,
        endMs: 1400,
        caption: '缓存命中：代理直接返回对象，原始服务器不参与。',
        client: '等待代理',
        middle: '缓存命中',
        server: '本次未访问',
        slide: SLIDE_62,
        question: single(
          'l03-step-proxy-hit-return',
          '缓存命中时，原始服务器是否参与这次传输？',
          [
            { id: 'A', text: '参与，必须重新传送整个对象' },
            { id: 'B', text: '不参与，代理直接返回副本' },
            { id: 'C', text: '只参与关闭连接' },
            { id: 'D', text: '改由浏览器访问 DNS 根服务器' },
          ],
          'B',
          '第 62 页：如果缓存中有被请求的对象，则直接返回对象。',
          '第 62 页',
        ),
      },
      {
        id: 'proxy-hit-done',
        startMs: 1400,
        endMs: 1400,
        caption: '代理命中结束：对象从校园缓存返回。课件例子中命中率 40% 时总时延约 1.2 秒。',
        client: '从代理拿到对象',
        middle: '缓存命中',
        server: '本次未访问',
        slide: SLIDE_64,
        question: diagram(
          'l03-step-proxy-hit-done',
          'l03-proxy-hit',
          '演示已到缓存命中结束。课件例子中命中率 40% 时，总时延约多少秒？',
          fill('l03-step-proxy-hit-done-inner', '总时延（秒）', ['1.2', '1.2秒', '约1.2'], '第 64 页算出约 1.2 秒。', '第 64 页'),
          '第 64 页：命中率 40% 时总时延约 1.2 秒。',
          '第 64 页',
        ),
      },
    ]
  }
  if (hit && modified) {
    return [
      {
        id: 'proxy-mod-req',
        startMs: 0,
        endMs: 600,
        caption: '缓存里有副本，但还要确认它和原始服务器是否一致。',
        client: '等待条件请求结果',
        middle: '收到请求',
        server: '尚未被访问',
        slide: SLIDE_65,
        question: judge(
          'l03-step-proxy-mod-req',
          '判断：缓存命中后就不必再考虑副本和原始对象是否一致。',
          false,
          '第 65 页：Web 缓存与原始服务器对象存在一致性问题。',
          '第 65 页',
          ['命中后仍可能要确认一致性', '询问式策略用 If-modified-since'],
        ),
      },
      {
        id: 'proxy-mod-cond',
        startMs: 600,
        endMs: 1200,
        caption: '代理向原始服务器发出 If-modified-since，询问对象是否已修改。',
        client: '等待条件请求结果',
        middle: '询问是否修改',
        server: '比较修改时间',
        slide: SLIDE_66,
        question: fill(
          'l03-step-proxy-mod-cond',
          '询问式缓存使用的请求首部关键字是什么？',
          ['If-modified-since', 'If-Modified-Since', 'if-modified-since'],
          '第 65–66 页：通过 If-modified-since 询问副本是否已更新。',
          '第 65–66 页',
        ),
      },
      {
        id: 'proxy-mod-200',
        startMs: 1200,
        endMs: 1800,
        caption: '对象已修改，服务器返回 200 OK 并带上新对象。',
        client: '等待条件请求结果',
        middle: '询问是否修改',
        server: '返回 200 OK',
        slide: SLIDE_66,
        question: single(
          'l03-step-proxy-mod-200',
          '对象已修改时，服务器返回什么？',
          [
            { id: 'A', text: '304 Not Modified，且不带对象' },
            { id: 'B', text: '200 OK，并带上新对象' },
            { id: 'C', text: '404 Not Found' },
            { id: 'D', text: '只关闭 TCP，不返回状态码' },
          ],
          'B',
          '第 66 页：对象已修改则响应 200 OK 并带数据。',
          '第 66 页',
        ),
      },
      {
        id: 'proxy-mod-back',
        startMs: 1800,
        endMs: 2500,
        caption: '代理更新缓存，再把新对象送回浏览器。',
        client: '等待条件请求结果',
        middle: '更新缓存',
        server: '返回 200 OK',
        slide: SLIDE_66,
        question: judge(
          'l03-step-proxy-mod-back',
          '判断：这次条件 GET 的结果是 304，响应里没有对象数据。',
          false,
          '对象已修改，所以是 200 而不是 304。',
          '第 66 页',
          ['对象已修改时返回 200 并带数据', '304 只用于对象未修改'],
        ),
      },
      {
        id: 'proxy-mod-done',
        startMs: 2500,
        endMs: 2500,
        caption: '条件 GET 结束：对象已更新，所以不是 304，而是 200 并带回新数据。',
        client: '收到新对象',
        middle: '更新缓存',
        server: '返回 200 OK',
        slide: SLIDE_66,
        question: diagram(
          'l03-step-proxy-mod-done',
          'l03-proxy-modified',
          '演示已到对象已修改的条件 GET 结束。未修改时应返回哪个状态码？',
          fill(
            'l03-step-proxy-mod-done-inner',
            '未修改时的状态码',
            ['304', '304 Not Modified'],
            '未修改返回 304。',
            '第 66 页',
          ),
          '第 66 页：对象未修改时响应 304 Not Modified。本题演示的是已修改分支。',
          '第 66 页',
        ),
      },
    ]
  }
  return [
    {
      id: 'proxy-miss-req',
      startMs: 0,
      endMs: 600,
      caption: '浏览器把 GET 发给代理，代理发现缓存未命中。',
      client: '等待代理转发',
      middle: '收到请求',
      server: '尚未被访问',
      slide: SLIDE_62,
      question: judge(
        'l03-step-proxy-miss-req',
        '判断：未命中时，代理仍可以在不访问原始服务器的情况下编造对象。',
        false,
        '第 62 页：否则代理向原始服务器请求对象，再返回给客户端。',
        '第 62 页',
        ['未命中时要向原始服务器请求', '代理不能凭空返回未缓存对象'],
      ),
    },
    {
      id: 'proxy-miss-origin',
      startMs: 600,
      endMs: 1200,
      caption: '未命中：代理向原始服务器请求该对象。',
      client: '等待代理转发',
      middle: '缓存未命中',
      server: '源站正在或已经响应',
      slide: SLIDE_62,
      question: diagram(
        'l03-step-proxy-miss-origin',
        'l03-proxy-miss-origin',
        '分组仍在代理与源站之间。此时原始服务器是否参与？',
        single(
          'l03-step-proxy-miss-origin-inner',
          '未命中时源站是否参与',
          [
            { id: 'A', text: '不参与，代理直接返回空对象' },
            { id: 'B', text: '参与，代理向原始服务器请求该对象' },
            { id: 'C', text: '浏览器绕过代理直接访问源站' },
            { id: 'D', text: '源站只返回 304' },
          ],
          'B',
          '未命中路径包含代理到源站的请求与响应。',
          '第 62 页',
        ),
        '未命中时，代理向原始服务器请求对象。',
        '第 62 页',
      ),
    },
    {
      id: 'proxy-miss-store',
      startMs: 1200,
      endMs: 1850,
      caption: '原始服务器返回 200 对象，代理准备保存副本。',
      client: '等待代理转发',
      middle: '缓存未命中',
      server: '源站正在或已经响应',
      slide: SLIDE_62,
      question: single(
        'l03-step-proxy-miss-store',
        '代理拿到对象后，除了返回给浏览器，还会做什么？',
        [
          { id: 'A', text: '丢弃对象，下次再去源站' },
          { id: 'B', text: '保存副本，供下次命中' },
          { id: 'C', text: '改写 URL 主机名' },
          { id: 'D', text: '关闭浏览器' },
        ],
        'B',
        '第 62 页：代理缓存已访问过的副本。',
        '第 62 页',
      ),
    },
    {
      id: 'proxy-miss-back',
      startMs: 1850,
      endMs: 2500,
      caption: '代理把对象回给浏览器，并留下副本。',
      client: '等待代理转发',
      middle: '已写入缓存',
      server: '源站正在或已经响应',
      slide: SLIDE_62,
      question: judge(
        'l03-step-proxy-miss-back',
        '判断：这一步浏览器正在从代理接收对象。',
        true,
        '未命中路径的最后一段是代理把对象返回客户端。',
        '第 62 页',
      ),
    },
    {
      id: 'proxy-miss-done',
      startMs: 2500,
      endMs: 2500,
      caption: '代理未命中结束：请求走了原始服务器，代理留下副本，供下次命中。',
      client: '经代理拿到对象',
      middle: '已写入缓存',
      server: '源站正在或已经响应',
      slide: SLIDE_62,
      question: diagram(
        'l03-step-proxy-miss-done',
        'l03-proxy-miss-done',
        '演示已到未命中结束。代理缓存的目标之一是什么？',
        fill(
          'l03-step-proxy-miss-done-inner',
          '用四个字概括对原始服务器的效果',
          ['减少参与', '尽量减少原始服务器参与', '减少原始服务器参与'],
          '第 62 页：尽量减少原始服务器参与。',
          '第 62 页',
        ),
        '第 62 页：代理缓存的目标是尽量减少原始服务器参与。',
        '第 62 页',
      ),
    },
  ]
}

export function httpSteps(mode: HttpMode, options: HttpCueOptions): HttpStep[] {
  if (mode === 'v10') return v10Steps()
  if (mode === 'v11') return v11Steps()
  if (mode === 'pipe') return pipeSteps()
  if (mode === 'h2') return h2Steps()
  if (mode === 'cookie') return cookieSteps(options.revisit)
  return proxySteps(options.cacheHit, options.modified)
}

export function httpStepAt(mode: HttpMode, timeMs: number, options: HttpCueOptions): HttpStep {
  return cueAt(httpSteps(mode, options), timeMs)
}
