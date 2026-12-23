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
  const durationMs = 11200
  const flights: FlightSpec[] = [
    { id: 'req1', label: '旧请求 Seq=x', startMs: 300, endMs: 8600, fromLeft: true, lane: 0 },
    { id: 'req2', label: '重传请求 Seq=x', startMs: 2000, endMs: 3000, fromLeft: true, lane: 1 },
    { id: 'acc', label: '同意连接', startMs: 3200, endMs: 4200, fromLeft: false, lane: 1 },
    { id: 'data', label: 'data(x+1)', startMs: 4400, endMs: 5400, fromLeft: true, lane: 1 },
    { id: 'old-acc', label: '误发同意连接', startMs: 9000, endMs: 10000, fromLeft: false, lane: 1 },
  ]
  const marks: Mark[] = [
    { atMs: 300, text: '两次握手：客户发出连接请求 Seq=x，该请求在网络中被延迟。' },
    { atMs: 2000, text: '客户超时，重传连接请求 Seq=x。旧请求仍在路上。' },
    { atMs: 3000, text: '重传请求先到达。服务器进入已建立，并发送同意连接。' },
    { atMs: 4200, text: '客户收到同意，连接建立。' },
    { atMs: 5400, text: 'data(x+1) 到达，连接 x 完成。' },
    { atMs: 6200, text: '客户结束连接。' },
    { atMs: 7200, text: '服务器忘记连接 x。' },
    { atMs: 8600, text: '被延迟的旧请求这时才到达。' },
    { atMs: 10000, text: '服务器把旧请求当成新连接并再次建立。客户已经离开，两次握手失败。' },
  ]

  let clientState = 'CLOSED'
  let serverState = 'LISTEN'
  let caption = '两次握手：请求可能被延迟，也可能被重传。'
  let stateId = 'l09-two-start'
  if (timeMs >= 300) {
    clientState = '等待'
    caption = '客户发出连接请求。该请求被延迟，尚未到达服务器。'
  }
  if (timeMs >= 2000) caption = '客户超时并重传。被延迟的旧请求仍在路上。'
  if (timeMs >= 3000) {
    serverState = 'ESTAB'
    caption = '重传请求先到达。服务器进入已建立，发回同意连接。旧请求仍未到达。'
  }
  if (timeMs >= 4200) {
    clientState = 'ESTAB'
    caption = '客户收到同意，连接建立。旧请求仍在延迟途中。'
  }
  if (timeMs >= 4400 && timeMs < 5400) caption = '客户发送 data(x+1)。旧请求仍在路上。'
  if (timeMs >= 5400) caption = '服务器接收数据，连接 x 完成。旧请求仍未到达。'
  if (timeMs >= 6200) {
    clientState = 'CLOSED'
    caption = '客户已经结束连接。服务器尚未忘记这次连接，旧请求仍在路上。'
  }
  if (timeMs >= 7200) {
    serverState = '已释放'
    caption = '服务器已忘记连接 x。延迟的旧请求仍在路上，尚未到达。'
  }
  if (timeMs >= 8600) {
    serverState = '误建连接'
    clientState = 'CLOSED'
    caption = '旧请求这时才到达。服务器把它当成新连接，再次进入已建立。'
    stateId = 'l09-two-fail'
  }
  if (timeMs >= 10000) {
    caption = '服务器误发同意连接。客户已经离开，两次握手失败。'
  }
  const clock = timer(timeMs, 300, 1700, 2000)
  return pack(durationMs, timeMs, flights, marks, {
    stateId,
    caption,
    clientState,
    serverState,
    clientNote: '两次握手没有第三次确认',
    serverNote: timeMs >= 7200 && timeMs < 8600 ? '连接记录已删除' : '只看到客户的请求',
    ...clock,
  })
}

function oldSyn(timeMs: number): HandshakeScene {
  const durationMs = 8600
  const flights: FlightSpec[] = [
    { id: 'syn', label: 'SYN Seq=100', startMs: 300, endMs: 1200, fromLeft: true, lane: 0 },
    { id: 'synack', label: 'SYNACK Seq=400 Ack=101', startMs: 1400, endMs: 2300, fromLeft: false, lane: 1 },
    { id: 'ack', label: 'ACK Ack=401', startMs: 4600, endMs: 5600, fromLeft: true, lane: 0 },
    { id: 'old', label: '旧 SYN Seq=20', startMs: 2800, endMs: 3800, fromLeft: true, lane: 2 },
    { id: 'synack-old', label: 'SYNACK Ack=21', startMs: 4000, endMs: 5000, fromLeft: false, lane: 1 },
    { id: 'rst', label: '拒绝：确认号不符', startMs: 5200, endMs: 6200, fromLeft: true, lane: 2 },
  ]
  const marks: Mark[] = [
    { atMs: 300, text: '客户发送 SYN Seq=100，进入 SYN_SENT。' },
    { atMs: 1200, text: '服务器收到 SYN，进入 SYN_RCVD，尚未收到第三次确认。' },
    { atMs: 1400, text: '服务器发送 SYNACK，Seq=400，Ack=101。' },
    { atMs: 2300, text: '客户收到 SYNACK，进入 ESTAB，第三次 ACK 尚未发出。' },
    { atMs: 2800, text: '延迟的旧 SYN Seq=20 开始到达途中。服务器仍停在 SYN_RCVD。' },
    { atMs: 3800, text: '旧 SYN 到达。服务器仍在 SYN_RCVD，没有退回，也没有进入 ESTAB。' },
    { atMs: 4000, text: '服务器按旧序号回复 SYNACK Ack=21。' },
    { atMs: 5000, text: '客户发现确认号不是当前连接的 401，拒绝这次旧确认。' },
    { atMs: 5600, text: '当前连接的 ACK Ack=401 到达，服务器这才进入 ESTAB。' },
    { atMs: 7000, text: '旧半连接被丢弃。课件第 15 页的情形发生在服务器仍处于 SYN_RCVD 时。' },
  ]

  let clientState = 'CLOSED'
  let serverState = 'LISTEN'
  let caption = '准备演示：旧 SYN 到达时，服务器仍停在 SYN_RCVD。'
  let stateId = 'l09-old-syn'
  if (timeMs >= 300) {
    clientState = 'SYN_SENT'
    caption = '客户发送 SYN。服务器仍在 LISTEN。'
  }
  if (timeMs >= 1200) {
    serverState = 'SYN_RCVD'
    caption = '服务器收到当前 SYN，进入 SYN_RCVD。第三次确认还没有到达。'
  }
  if (timeMs >= 1400) caption = 'SYNACK 正在返回。服务器保持 SYN_RCVD。'
  if (timeMs >= 2300) {
    clientState = 'ESTAB'
    caption = '客户已收到 SYNACK。服务器仍在 SYN_RCVD，等待第三次 ACK。'
  }
  if (timeMs >= 2800 && timeMs < 3800) caption = '旧 SYN 正在路上。服务器仍停在 SYN_RCVD。'
  if (timeMs >= 3800) {
    caption = '旧 SYN 到达。服务器仍是 SYN_RCVD，状态没有退回，也还没有建立当前连接。'
  }
  if (timeMs >= 4000 && timeMs < 5000) caption = '服务器对旧 SYN 回复 Ack=21。当前连接的确认仍未到达。'
  if (timeMs >= 5000 && timeMs < 5600) caption = '客户拒绝错误确认号。服务器仍在等待当前连接的 ACK。'
  if (timeMs >= 5600) {
    serverState = 'ESTAB'
    caption = '当前连接的 ACK 到达，服务器进入 ESTAB。旧 SYN 没有把已确认的连接改回去。'
    stateId = 'l09-old-syn-rejected'
  }
  if (timeMs >= 7000) caption = '旧请求被拒绝。三次握手避免了服务器在未确认客户时误建连接。'

  return pack(durationMs, timeMs, flights, marks, {
    stateId,
    caption,
    clientState,
    serverState,
    clientNote: timeMs >= 2300 ? '当前序号 100' : '初始序号 100',
    serverNote: serverState === 'SYN_RCVD' ? '仍在等待第三次确认' : '当前序号 400',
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
      return 11200
    case 'old-syn':
      return 8600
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
