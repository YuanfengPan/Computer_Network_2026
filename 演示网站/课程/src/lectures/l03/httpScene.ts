import { arrived, flightX } from './motion'
import { httpStepAt } from './steps'

export type HttpMode = 'v10' | 'v11' | 'pipe' | 'h2' | 'cookie' | 'proxy'

export interface ScenePacket {
  id: string
  label: string
  x: number
  y: number
  fill: string
}

export interface HttpScene {
  durationMs: number
  caption: string
  stateId: string
  client: string
  middle: string
  server: string
  packets: ScenePacket[]
  events: { id: string; text: string; at: number }[]
  chips: string[]
}

const CX = 92
const MX = 360
const SX = 628
const LANE = 28

export const HTTP_HOST = { halfW: 84, top: 16, height: 96 }
export const HTTP_PACKET = { halfW: 78, halfH: 14 }

interface Flight {
  id: string
  label: string
  t0: number
  t1: number
  from: number
  to: number
  y: number
  fill: string
}

function collectPackets(timeMs: number, flights: Flight[]): ScenePacket[] {
  return flights.flatMap((flight) => {
    const x = flightX(timeMs, flight.t0, flight.t1, flight.from, flight.to)
    if (x === null) return []
    return [{ id: flight.id, label: flight.label, x, y: flight.y, fill: flight.fill }]
  })
}

function eventsUpTo(timeMs: number, events: HttpScene['events']) {
  return events.filter((event) => timeMs >= event.at)
}

function handshake(prefix: string, start: number, from: number, to: number, y: number): Flight[] {
  return [
    { id: `${prefix}-syn`, label: 'SYN', t0: start, t1: start + 350, from, to, y: y + LANE, fill: '#d6e4ff' },
    { id: `${prefix}-synack`, label: 'SYN-ACK', t0: start + 350, t1: start + 700, from: to, to: from, y: y + 28 + LANE, fill: '#d9f7be' },
    { id: `${prefix}-ack`, label: 'ACK', t0: start + 700, t1: start + 1050, from, to, y: y + LANE, fill: '#d6e4ff' },
  ]
}

function sceneV10(timeMs: number): HttpScene {
  const objects = ['index.html', 'a.jpg', 'b.jpg']
  const flights: Flight[] = []
  const events: HttpScene['events'] = []
  let t = 0
  objects.forEach((name, index) => {
    flights.push(...handshake(`o${index}`, t, CX, SX, 150))
    events.push({ id: `tcp-${index}`, text: `为 ${name} 建立第 ${index + 1} 条 TCP 连接`, at: t })
    t += 1050
    flights.push({
      id: `get-${index}`,
      label: `GET ${name}`,
      t0: t,
      t1: t + 450,
      from: CX,
      to: SX,
      y: 150 + LANE,
      fill: '#fff1b8',
    })
    events.push({ id: `get-${index}`, text: `发送 GET ${name}`, at: t })
    t += 450
    flights.push({
      id: `resp-${index}`,
      label: `200 ${name}`,
      t0: t,
      t1: t + 550,
      from: SX,
      to: CX,
      y: 206 + LANE,
      fill: '#ffd591',
    })
    events.push({ id: `resp-${index}`, text: `收到 ${name} 的 200 响应`, at: t + 550 })
    t += 550
    flights.push({
      id: `fin-${index}`,
      label: '关闭连接',
      t0: t,
      t1: t + 350,
      from: SX,
      to: CX,
      y: 150 + LANE,
      fill: '#ffccc7',
    })
    events.push({ id: `fin-${index}`, text: `HTTP/1.0 关闭第 ${index + 1} 条连接`, at: t + 350 })
    t += 450
  })
  const durationMs = t
  const chips = objects.filter((_, index) => arrived(timeMs, 1050 + index * 2400 + 1000))
  const done = timeMs >= durationMs
  const step = httpStepAt('v10', timeMs, { revisit: false, cacheHit: false, modified: false })
  return {
    durationMs,
    caption: step.caption,
    stateId: done ? 'l03-http10-complete' : 'l03-http10-running',
    client: step.client,
    middle: step.middle,
    server: step.server,
    packets: collectPackets(timeMs, flights),
    events: eventsUpTo(timeMs, events),
    chips,
  }
}

function scenePersistent(timeMs: number, pipeline: boolean): HttpScene {
  const objects = ['index.html', 'a.jpg', 'b.jpg']
  const flights: Flight[] = [...handshake('p', 0, CX, SX, 150)]
  const events: HttpScene['events'] = [{ id: 'tcp', text: '建立一条持久 TCP 连接', at: 0 }]
  let cursor = 1050
  if (!pipeline) {
    objects.forEach((name, index) => {
      flights.push({
        id: `get-${index}`,
        label: `GET ${name}`,
        t0: cursor,
        t1: cursor + 400,
        from: CX,
        to: SX,
        y: 150 + LANE,
        fill: '#fff1b8',
      })
      events.push({ id: `get-${index}`, text: `GET ${name}`, at: cursor })
      cursor += 400
      flights.push({
        id: `resp-${index}`,
        label: `200 ${name}`,
        t0: cursor,
        t1: cursor + 500,
        from: SX,
        to: CX,
        y: 206 + LANE,
        fill: '#ffd591',
      })
      events.push({ id: `resp-${index}`, text: `按序收到 ${name}`, at: cursor + 500 })
      cursor += 560
    })
  } else {
    objects.forEach((name, index) => {
      const start = cursor + index * 220
      flights.push({
        id: `get-${index}`,
        label: `GET ${name}`,
        t0: start,
        t1: start + 420,
        from: CX,
        to: SX,
        y: 156 + index * 28,
        fill: '#fff1b8',
      })
      events.push({ id: `get-${index}`, text: `流水线发出 GET ${name}`, at: start })
    })
    cursor += 220 * 2 + 420
    objects.forEach((name, index) => {
      flights.push({
        id: `resp-${index}`,
        label: `200 ${name}`,
        t0: cursor,
        t1: cursor + 480,
        from: SX,
        to: CX,
        y: 178 + index * 28,
        fill: '#ffd591',
      })
      events.push({ id: `resp-${index}`, text: `流水线按序响应 ${name}`, at: cursor + 480 })
      cursor += 520
    })
  }
  flights.push({
    id: 'close',
    label: '保持后关闭',
    t0: cursor,
    t1: cursor + 300,
    from: CX,
    to: SX,
    y: 150 + LANE,
    fill: '#ffccc7',
  })
  const durationMs = cursor + 300
  const done = timeMs >= durationMs
  const chips = objects.filter((_, index) =>
    pipeline ? arrived(timeMs, 1050 + 860 + index * 520 + 480) : arrived(timeMs, 1050 + (index + 1) * 960),
  )
  const step = httpStepAt(pipeline ? 'pipe' : 'v11', timeMs, { revisit: false, cacheHit: false, modified: false })
  return {
    durationMs,
    caption: step.caption,
    stateId: done ? (pipeline ? 'l03-pipeline-complete' : 'l03-http11-complete') : 'l03-http11-running',
    client: step.client,
    middle: step.middle,
    server: step.server,
    packets: collectPackets(timeMs, flights),
    events: eventsUpTo(timeMs, events),
    chips,
  }
}

function sceneH2(timeMs: number): HttpScene {
  const flights: Flight[] = [...handshake('h2', 0, CX, SX, 150)]
  const events: HttpScene['events'] = [{ id: 'tcp', text: 'HTTP/2 仍先建立一条 TCP 连接', at: 0 }]
  const frames = [
    { id: 's1', label: '流1 GET html', t0: 1100, dir: 1, y: 156 },
    { id: 's3', label: '流3 GET a.jpg', t0: 1280, dir: 1, y: 196 },
    { id: 's5', label: '流5 GET b.jpg', t0: 1460, dir: 1, y: 236 },
    { id: 'r3', label: '流3 DATA', t0: 1900, dir: -1, y: 196 },
    { id: 'r1', label: '流1 DATA', t0: 2080, dir: -1, y: 156 },
    { id: 'r5', label: '流5 DATA', t0: 2260, dir: -1, y: 236 },
  ]
  frames.forEach((frame) => {
    flights.push({
      id: frame.id,
      label: frame.label,
      t0: frame.t0,
      t1: frame.t0 + 420,
      from: frame.dir > 0 ? CX : SX,
      to: frame.dir > 0 ? SX : CX,
      y: frame.y,
      fill: frame.dir > 0 ? '#d3adf7' : '#b5f5ec',
    })
    events.push({ id: frame.id, text: frame.label, at: frame.t0 })
  })
  const durationMs = 2800
  const done = timeMs >= durationMs
  const step = httpStepAt('h2', timeMs, { revisit: false, cacheHit: false, modified: false })
  return {
    durationMs,
    caption: step.caption,
    stateId: done ? 'l03-http2-complete' : timeMs >= 2080 && timeMs < 2500 ? 'l03-http2-interleave' : 'l03-http2-running',
    client: step.client,
    middle: step.middle,
    server: step.server,
    packets: collectPackets(timeMs, flights),
    events: eventsUpTo(timeMs, events),
    chips: timeMs >= 2500 ? ['html', 'a.jpg', 'b.jpg'] : [],
  }
}

function sceneCookie(timeMs: number, revisit: boolean): HttpScene {
  const flights: Flight[] = []
  const events: HttpScene['events'] = []
  if (!revisit) {
    flights.push(
      { id: 'req1', label: 'GET /', t0: 0, t1: 500, from: CX, to: SX, y: 150 + LANE, fill: '#fff1b8' },
      { id: 'set', label: 'Set-Cookie: SID=1678', t0: 700, t1: 1300, from: SX, to: CX, y: 206 + LANE, fill: '#ffadd2' },
    )
    events.push(
      { id: 'req1', text: '首次访问，请求不带 Cookie', at: 0 },
      { id: 'set', text: '服务器用 Set-Cookie 分配 SID=1678，并写入后端库', at: 700 },
    )
    const durationMs = 1600
    const done = timeMs >= durationMs
    const step = httpStepAt('cookie', timeMs, { revisit: false, cacheHit: false, modified: false })
    return {
      durationMs,
      caption: step.caption,
      stateId: done ? 'l03-cookie-first-done' : 'l03-cookie-first',
      client: step.client,
      middle: step.middle,
      server: step.server,
      packets: collectPackets(timeMs, flights),
      events: eventsUpTo(timeMs, events),
      chips: [],
    }
  }
  flights.push(
    { id: 'req2', label: 'Cookie: SID=1678', t0: 0, t1: 550, from: CX, to: SX, y: 150 + LANE, fill: '#ffadd2' },
    { id: 'resp2', label: '按 SID 返回页面', t0: 800, t1: 1400, from: SX, to: CX, y: 206 + LANE, fill: '#ffd591' },
  )
  events.push(
    { id: 'req2', text: '再次请求携带 Cookie: SID=1678', at: 0 },
    { id: 'db', text: '服务器以 Cookie 为关键字查后端数据库', at: 550 },
    { id: 'resp2', text: '服务器按该用户状态返回响应', at: 800 },
  )
  const durationMs = 1600
  const done = timeMs >= durationMs
  const step = httpStepAt('cookie', timeMs, { revisit: true, cacheHit: false, modified: false })
  return {
    durationMs,
    caption: step.caption,
    stateId: timeMs >= 550 && timeMs < 800 ? 'l03-cookie-revisit-lookup' : done ? 'l03-cookie-revisit-done' : 'l03-cookie-revisit',
    client: step.client,
    middle: step.middle,
    server: step.server,
    packets: collectPackets(timeMs, flights),
    events: eventsUpTo(timeMs, events),
    chips: [],
  }
}

function sceneProxy(timeMs: number, hit: boolean, modified: boolean): HttpScene {
  const flights: Flight[] = [
    { id: 'c2p', label: 'GET 对象', t0: 0, t1: 450, from: CX, to: MX, y: 150 + LANE, fill: '#fff1b8' },
  ]
  const events: HttpScene['events'] = [{ id: 'c2p', text: '浏览器把请求发给代理', at: 0 }]
  if (hit && !modified) {
    flights.push({
      id: 'hit',
      label: '缓存命中，直接返回',
      t0: 700,
      t1: 1200,
      from: MX,
      to: CX,
      y: 206 + LANE,
      fill: '#b7eb8f',
    })
    events.push({ id: 'hit', text: '代理缓存命中，原始服务器不参与', at: 700 })
    const durationMs = 1400
    const done = timeMs >= durationMs
    const step = httpStepAt('proxy', timeMs, { revisit: false, cacheHit: true, modified: false })
    return {
      durationMs,
      caption: step.caption,
      stateId: done ? 'l03-proxy-hit' : 'l03-proxy-hit-running',
      client: step.client,
      middle: step.middle,
      server: step.server,
      packets: collectPackets(timeMs, flights),
      events: eventsUpTo(timeMs, events),
      chips: [],
    }
  }
  if (hit && modified) {
    flights.push(
      {
        id: 'cond',
        label: 'If-modified-since',
        t0: 600,
        t1: 1050,
        from: MX,
        to: SX,
        y: 150 + LANE,
        fill: '#adc6ff',
      },
      {
        id: 'code',
        label: '200 OK + 新对象',
        t0: 1200,
        t1: 1700,
        from: SX,
        to: MX,
        y: 206 + LANE,
        fill: '#ffd591',
      },
      {
        id: 'back',
        label: '更新后的对象',
        t0: 1800,
        t1: 2300,
        from: MX,
        to: CX,
        y: 206 + LANE,
        fill: '#ffd591',
      },
    )
    events.push(
      { id: 'cond', text: '副本可能过期，代理用 If-modified-since 询问原始服务器', at: 600 },
      { id: 'code', text: '对象已修改，服务器返回 200 OK 并带数据', at: 1200 },
    )
    const durationMs = 2500
    const step = httpStepAt('proxy', timeMs, { revisit: false, cacheHit: true, modified: true })
    return {
      durationMs,
      caption: step.caption,
      stateId: timeMs >= durationMs ? 'l03-proxy-modified' : 'l03-proxy-cond',
      client: step.client,
      middle: step.middle,
      server: step.server,
      packets: collectPackets(timeMs, flights),
      events: eventsUpTo(timeMs, events),
      chips: [],
    }
  }
  flights.push(
    { id: 'p2s', label: '未命中，转向源站', t0: 600, t1: 1050, from: MX, to: SX, y: 150 + LANE, fill: '#ffa39e' },
    { id: 's2p', label: '200 对象', t0: 1200, t1: 1700, from: SX, to: MX, y: 206 + LANE, fill: '#ffd591' },
    { id: 'p2c', label: '代理回给浏览器', t0: 1850, t1: 2350, from: MX, to: CX, y: 206 + LANE, fill: '#ffd591' },
  )
  events.push(
    { id: 'miss', text: '代理未命中，向原始服务器请求对象', at: 600 },
    { id: 'store', text: '代理保存副本后再返回给浏览器', at: 1700 },
  )
  const durationMs = 2500
  const done = timeMs >= durationMs
  const step = httpStepAt('proxy', timeMs, { revisit: false, cacheHit: false, modified: false })
  return {
    durationMs,
    caption: step.caption,
    stateId: timeMs >= 600 && timeMs < 1200 ? 'l03-proxy-miss-origin' : done ? 'l03-proxy-miss-done' : 'l03-proxy-miss',
    client: step.client,
    middle: step.middle,
    server: step.server,
    packets: collectPackets(timeMs, flights),
    events: eventsUpTo(timeMs, events),
    chips: [],
  }
}

export function buildHttpScene(
  mode: HttpMode,
  timeMs: number,
  options: { revisit: boolean; cacheHit: boolean; modified: boolean },
): HttpScene {
  if (mode === 'v10') return sceneV10(timeMs)
  if (mode === 'v11') return scenePersistent(timeMs, false)
  if (mode === 'pipe') return scenePersistent(timeMs, true)
  if (mode === 'h2') return sceneH2(timeMs)
  if (mode === 'cookie') return sceneCookie(timeMs, options.revisit)
  return sceneProxy(timeMs, options.cacheHit, options.modified)
}

export function httpDuration(mode: HttpMode, options: { revisit: boolean; cacheHit: boolean; modified: boolean }): number {
  return buildHttpScene(mode, 0, options).durationMs
}
