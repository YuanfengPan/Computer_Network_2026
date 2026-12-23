import { eventsUntil, flightView, type FlightSpec, type FlightView } from './motion'

export type HandshakeScenario = 'three' | 'two-fail' | 'old-syn' | 'lost-ack' | 'close' | 'fin-loss'

export interface HandshakeScene {
  durationMs: number
  stateId: string
  caption: string
  clientState: string
  serverState: string
  clientNote: string
  serverNote: string
  packets: FlightView[]
  timerText: string | null
  timerRatio: number | null
  events: { id: string; text: string }[]
}

interface Mark {
  atMs: number
  text: string
}

function timer(timeMs: number, startMs: number, timeoutMs: number, activeUntil: number): { timerText: string | null; timerRatio: number | null } {
  if (timeMs < startMs || timeMs > activeUntil) return { timerText: null, timerRatio: null }
  const elapsed = Math.min(timeoutMs, Math.max(0, timeMs - startMs))
  return {
    timerText: `重传计时 ${(elapsed / 1000).toFixed(1)} / ${(timeoutMs / 1000).toFixed(1)} 秒`,
    timerRatio: elapsed / timeoutMs,
  }
}

function pack(
  durationMs: number,
  timeMs: number,
  flights: FlightSpec[],
  marks: Mark[],
  fields: Omit<HandshakeScene, 'durationMs' | 'packets' | 'events' | 'timerText' | 'timerRatio'> & {
    timerText?: string | null
    timerRatio?: number | null
  },
): HandshakeScene {
  return {
    durationMs,
    packets: flights.map((flight) => flightView(flight, timeMs)),
    events: eventsUntil(marks, timeMs).map((mark, index) => ({ id: `e${index}`, text: mark.text })),
    timerText: fields.timerText ?? null,
    timerRatio: fields.timerRatio ?? null,
    stateId: fields.stateId,
    caption: fields.caption,
    clientState: fields.clientState,
    serverState: fields.serverState,
    clientNote: fields.clientNote,
    serverNote: fields.serverNote,
  }
}

function threeWay(timeMs: number, lostAck: boolean): HandshakeScene {
  const durationMs = lostAck ? 8200 : 4800
  const flights: FlightSpec[] = [
    { id: 'syn', label: 'SYN Seq=100', startMs: 300, endMs: 1200, fromLeft: true, lane: 0 },
    { id: 'synack', label: 'SYNACK Seq=400 Ack=101', startMs: 1400, endMs: 2300, fromLeft: false, lane: 1 },
    {
      id: 'ack',
      label: 'ACK Ack=401',
      startMs: 2500,
      endMs: 3400,
      fromLeft: true,
      lane: 0,
      lostAt: lostAck ? 0.55 : undefined,
    },
  ]
  if (lostAck) {
    flights.push(
      { id: 'synack2', label: '重传 SYNACK Seq=400 Ack=101', startMs: 5000, endMs: 5900, fromLeft: false, lane: 1 },
      { id: 'ack2', label: 'ACK Ack=401', startMs: 6100, endMs: 7000, fromLeft: true, lane: 0 },
    )
  }

  const marks: Mark[] = [
    { atMs: 0, text: '双方初始：客户 CLOSED，服务器 LISTEN。' },
    { atMs: 300, text: '客户发送 SYN，Seq=100，进入 SYN_SENT。' },
    { atMs: 1200, text: '服务器收到 SYN，分配资源，进入 SYN_RCVD。' },
    { atMs: 1400, text: '服务器发送 SYNACK，Seq=400，Ack=101。' },
    { atMs: 2300, text: '客户收到 SYNACK，确认服务器在线，进入 ESTAB，并发送 ACK。' },
  ]
  if (!lostAck) {
    marks.push({ atMs: 3400, text: '服务器收到 ACK，确认客户仍在线，进入 ESTAB。' })
  } else {
    marks.push(
      { atMs: 3000, text: '第三次 ACK 在途中丢失。服务器仍停在 SYN_RCVD。' },
      { atMs: 4300, text: '服务器重传计时走完，SYNACK 仍未确认。' },
      { atMs: 5000, text: '服务器重传 SYNACK。' },
      { atMs: 5900, text: '客户再次收到 SYNACK，重发 ACK。' },
      { atMs: 7000, text: '重传的 ACK 到达，双方进入 ESTAB。' },
    )
  }

  let clientState = 'CLOSED'
  let serverState = 'LISTEN'
  let caption = '准备开始三次握手。客户将发送 SYN。'
  let stateId = 'l09-hs-idle'
  if (timeMs >= 300) {
    clientState = 'SYN_SENT'
    caption = 'SYN 正在飞向服务器。客户状态 SYN_SENT。'
  }
  if (timeMs >= 1200) {
    serverState = 'SYN_RCVD'
    caption = '服务器已收到 SYN，状态变为 SYN_RCVD。'
  }
  if (timeMs >= 1400) caption = 'SYNACK 正在返回客户，携带 Seq=400、Ack=101。'
  if (timeMs >= 2300) {
    clientState = 'ESTAB'
    caption = '客户已确认服务器在线，发出第三次 ACK。'
  }
  if (!lostAck && timeMs >= 3400) {
    serverState = 'ESTAB'
    caption = '第三次 ACK 到达。双方均为 ESTAB，握手完成。'
    stateId = 'l09-hs-estab'
  }
  if (lostAck) {
    if (timeMs >= 3000 && timeMs < 5000) {
      caption = 'ACK 已丢失。服务器计时器继续走，状态仍是 SYN_RCVD。'
      stateId = 'l09-hs-ack-lost'
    }
    if (timeMs >= 5000) caption = '超时后服务器重传 SYNACK，客户再次确认。'
    if (timeMs >= 7000) {
      serverState = 'ESTAB'
      caption = '丢失的 ACK 被重传后到达，连接建立。'
      stateId = 'l09-hs-estab'
    }
  }

  const clock = lostAck ? timer(timeMs, 1400, 2900, 5000) : { timerText: null, timerRatio: null }
  return pack(durationMs, timeMs, flights, marks, {
    stateId,
    caption,
    clientState,
    serverState,
    clientNote: '初始序号 100',
    serverNote: '初始序号 400',
    ...clock,
  })
}

function twoFail(timeMs: number): HandshakeScene {
  const durationMs = 9000
  const flights: FlightSpec[] = [
    { id: 'req1', label: '连接请求 Seq=x', startMs: 200, endMs: 2800, fromLeft: true, lane: 0 },
    { id: 'req2', label: '重传请求 Seq=x', startMs: 1800, endMs: 2700, fromLeft: true, lane: 1 },
    { id: 'acc', label: '同意连接', startMs: 2900, endMs: 3800, fromLeft: false, lane: 0 },
    { id: 'data', label: 'data(x+1)', startMs: 4000, endMs: 4900, fromLeft: true, lane: 1 },
  ]
  const marks: Mark[] = [
    { atMs: 200, text: '两次握手：客户发出连接请求，该请求被延迟。' },
    { atMs: 1800, text: '客户超时，重传连接请求。' },
    { atMs: 2700, text: '重传请求先到达，服务器进入已建立。' },
    { atMs: 3800, text: '客户收到同意，连接建立并发送数据。' },
    { atMs: 5200, text: '客户结束连接。服务器随后忘记这次连接。' },
    { atMs: 2800, text: '被延迟的旧请求这时才到达。' },
    { atMs: 5600, text: '服务器把旧请求当成新连接，再次进入已建立。两次握手失败。' },
  ]
  let clientState = timeMs < 200 ? 'CLOSED' : timeMs < 3800 ? '等待' : timeMs < 5200 ? 'ESTAB' : 'CLOSED'
  let serverState = timeMs < 2700 ? 'LISTEN' : timeMs < 5400 ? 'ESTAB' : 'ESTAB'
  if (timeMs >= 5200 && timeMs < 5600) serverState = '已释放'
  let caption = '两次握手：请求可能延迟或重传。'
  let stateId = 'l09-two-start'
  if (timeMs >= 2800 && timeMs < 5600) caption = '旧请求仍在路上。重传已经让双方建立了连接。'
  if (timeMs >= 5200) caption = '客户已经结束。延迟的旧请求随后到达。'
  if (timeMs >= 5600) {
    caption = '服务器因旧请求再次建立连接。客户并不在线，两次握手失败。'
    stateId = 'l09-two-fail'
    serverState = '误建连接'
    clientState = 'CLOSED'
  }
  return pack(durationMs, timeMs, flights, marks, {
    stateId,
    caption,
    clientState,
    serverState,
    clientNote: '两次握手没有第三次确认',
    serverNote: '只确认了客户的请求',
  })
}

function oldSyn(timeMs: number): HandshakeScene {
  const base = threeWay(Math.min(timeMs, 3600), false)
  const durationMs = 8200
  const flights: FlightSpec[] = [
    { id: 'syn', label: 'SYN Seq=100', startMs: 300, endMs: 1200, fromLeft: true, lane: 0 },
    { id: 'synack', label: 'SYNACK Seq=400 Ack=101', startMs: 1400, endMs: 2300, fromLeft: false, lane: 1 },
    { id: 'ack', label: 'ACK Ack=401', startMs: 2500, endMs: 3400, fromLeft: true, lane: 0 },
    { id: 'old', label: '旧 SYN Seq=20', startMs: 4200, endMs: 5400, fromLeft: true, lane: 2 },
    { id: 'synack-old', label: 'SYNACK Ack=21', startMs: 5600, endMs: 6500, fromLeft: false, lane: 1 },
    { id: 'rst', label: '拒绝：确认序号不符', startMs: 6700, endMs: 7600, fromLeft: true, lane: 0 },
  ]
  const marks: Mark[] = [
    ...base.events.map((event, index) => ({ atMs: [0, 300, 1200, 1400, 2300, 3400][index] ?? 3400, text: event.text })),
    { atMs: 4200, text: '一个延迟的旧 SYN 到达。序号是旧连接的 20。' },
    { atMs: 5400, text: '服务器按三次握手回复 SYNACK，确认号 21。' },
    { atMs: 6500, text: '客户发现这不是当前连接的序号，拒绝这次旧请求。' },
    { atMs: 7600, text: '服务器收不到正确确认，最终丢弃半连接。旧 SYN 不能误建连接。' },
  ]
  if (timeMs < 3600) return { ...threeWay(timeMs, false), durationMs }
  let caption = '当前连接已建立。延迟的旧 SYN 正在路上。'
  let stateId = 'l09-hs-estab'
  let serverState = 'ESTAB'
  let clientState = 'ESTAB'
  if (timeMs >= 5400) {
    serverState = 'SYN_RCVD'
    caption = '旧 SYN 到达，服务器发出 SYNACK。当前连接仍保留。'
    stateId = 'l09-old-syn'
  }
  if (timeMs >= 6500) caption = '客户拒绝错误确认号。三次握手避免了两次握手的误建连接。'
  if (timeMs >= 7600) {
    serverState = 'ESTAB'
    caption = '旧半连接被丢弃。原连接保持 ESTAB。'
    stateId = 'l09-old-syn-rejected'
  }
  return pack(durationMs, timeMs, flights, marks, {
    stateId,
    caption,
    clientState,
    serverState,
    clientNote: '当前序号 100',
    serverNote: timeMs >= 5400 && timeMs < 7600 ? '半连接等待确认' : '当前序号 400',
  })
}

function closeScene(timeMs: number, finLoss: boolean): HandshakeScene {
  const durationMs = finLoss ? 9800 : 7600
  const flights: FlightSpec[] = [
    { id: 'fin', label: 'FIN Seq=300', startMs: 300, endMs: 1200, fromLeft: true, lane: 0, lostAt: finLoss ? 0.5 : undefined },
    { id: 'ack1', label: 'ACK Ack=301', startMs: 1500, endMs: 2400, fromLeft: false, lane: 1 },
    { id: 'data', label: '剩余数据', startMs: 2600, endMs: 3500, fromLeft: false, lane: 0 },
    { id: 'fin2', label: 'FIN Seq=700', startMs: 3800, endMs: 4700, fromLeft: false, lane: 1 },
    { id: 'ack2', label: 'ACK Ack=701', startMs: 5000, endMs: 5900, fromLeft: true, lane: 0 },
  ]
  if (finLoss) {
    flights.splice(
      1,
      1,
      { id: 'fin-r', label: '重传 FIN Seq=300', startMs: 3200, endMs: 4100, fromLeft: true, lane: 0 },
      { id: 'ack1b', label: 'ACK Ack=301', startMs: 4300, endMs: 5200, fromLeft: false, lane: 1 },
    )
    flights[2] = { id: 'data', label: '剩余数据', startMs: 5400, endMs: 6300, fromLeft: false, lane: 0 }
    flights[3] = { id: 'fin2', label: 'FIN Seq=700', startMs: 6600, endMs: 7500, fromLeft: false, lane: 1 }
    flights[4] = { id: 'ack2', label: 'ACK Ack=701', startMs: 7800, endMs: 8700, fromLeft: true, lane: 0 }
  }

  const tAck1 = finLoss ? 5200 : 2400
  const tData = finLoss ? 6300 : 3500
  const tFin2 = finLoss ? 7500 : 4700
  const tAck2 = finLoss ? 8700 : 5900
  const tDone = finLoss ? 9400 : 7000

  const marks: Mark[] = [
    { atMs: 300, text: '客户关闭连接，发送 FIN，进入 FIN_WAIT_1。发出 FIN 后不再发送数据。' },
    { atMs: 1500, text: finLoss ? 'FIN 丢失，客户计时器继续走。' : '服务器确认 FIN，进入 CLOSE_WAIT，仍可发送剩余数据。' },
  ]
  if (finLoss) {
    marks.push(
      { atMs: 2800, text: 'FIN 计时超时，客户重传 FIN。' },
      { atMs: 4100, text: '重传 FIN 到达，服务器确认。' },
    )
  }
  marks.push(
    { atMs: tAck1, text: '客户收到 ACK，进入 FIN_WAIT_2，等待服务器关闭。' },
    { atMs: tData, text: '服务器把剩余数据发完。' },
    { atMs: tFin2, text: '服务器发送 FIN，进入 LAST_ACK。' },
    { atMs: tAck2, text: '客户确认服务器的 FIN，进入 TIME_WAIT，等待 2 倍最大报文生存时间。' },
    { atMs: tDone, text: '服务器收到最后 ACK 后 CLOSED。客户等待结束后 CLOSED。' },
  )

  let clientState = 'ESTAB'
  let serverState = 'ESTAB'
  let caption = '双方已建立连接，准备关闭。'
  let stateId = 'l09-close-idle'
  if (timeMs >= 300) {
    clientState = 'FIN_WAIT_1'
    caption = '客户发出 FIN。此后客户不再发送数据，但仍可接收。'
  }
  if (!finLoss && timeMs >= 1200) {
    serverState = 'CLOSE_WAIT'
    caption = '服务器收到 FIN 并准备确认。'
  }
  if (finLoss && timeMs >= 750 && timeMs < 3200) {
    caption = 'FIN 已丢失。客户计时器继续前进，随后重传。'
    stateId = 'l09-fin-lost'
  }
  if (timeMs >= tAck1) {
    clientState = 'FIN_WAIT_2'
    serverState = 'CLOSE_WAIT'
    caption = '客户进入 FIN_WAIT_2。服务器仍可发送数据。'
  }
  if (timeMs >= (finLoss ? 6600 : 3800)) {
    serverState = 'LAST_ACK'
    caption = '服务器数据发完，发出自己的 FIN。'
  }
  if (timeMs >= tFin2) {
    clientState = 'TIME_WAIT'
    caption = '客户确认对方 FIN，进入 TIME_WAIT。'
    stateId = 'l09-close-timewait'
  }
  if (timeMs >= tAck2) serverState = 'CLOSED'
  if (timeMs >= tDone) {
    clientState = 'CLOSED'
    caption = '四次挥手完成。双方回到 CLOSED。'
    stateId = 'l09-close-done'
  }

  const clock = finLoss ? timer(timeMs, 300, 2500, 3200) : { timerText: null, timerRatio: null }
  return pack(durationMs, timeMs, flights, marks, {
    stateId,
    caption,
    clientState,
    serverState,
    clientNote: '关闭发起方',
    serverNote: serverState === 'CLOSE_WAIT' ? '仍可发送数据' : '被动关闭方',
    ...clock,
  })
}

export function handshakeDuration(scenario: HandshakeScenario): number {
  switch (scenario) {
    case 'three':
      return 4800
    case 'lost-ack':
      return 8200
    case 'two-fail':
      return 9000
    case 'old-syn':
      return 8200
    case 'close':
      return 7600
    case 'fin-loss':
      return 9800
  }
}

export function handshakeScene(scenario: HandshakeScenario, timeMs: number): HandshakeScene {
  switch (scenario) {
    case 'three':
      return threeWay(timeMs, false)
    case 'lost-ack':
      return threeWay(timeMs, true)
    case 'two-fail':
      return twoFail(timeMs)
    case 'old-syn':
      return oldSyn(timeMs)
    case 'close':
      return closeScene(timeMs, false)
    case 'fin-loss':
      return closeScene(timeMs, true)
  }
}
