import { eventsUntil, flightView, type FlightSpec, type FlightView } from './motion'

export interface FlowParams {
  readEveryMs: number
  pauseReads: boolean
}

export interface FlowScene {
  durationMs: number
  stateId: string
  caption: string
  senderNote: string
  receiverNote: string
  bufferUsed: number
  bufferSize: number
  rwnd: number
  lastRead: number
  lastRcvd: number
  packets: FlightView[]
  timerText: string | null
  timerRatio: number | null
  events: { id: string; text: string }[]
}

interface Sample {
  atMs: number
  rcvd: number
  read: number
  sent: number
  acked: number
  caption: string
  stateId: string
  event?: string
}

const BUFFER = 4
const FLIGHT = 700

function rwndOf(rcvd: number, read: number): number {
  return Math.max(0, BUFFER - (rcvd - read))
}

function build(params: FlowParams): { durationMs: number; samples: Sample[]; flights: FlightSpec[]; zeroAt: number | null; probeAt: number | null; reopenAt: number | null } {
  const samples: Sample[] = []
  const flights: FlightSpec[] = []
  let rcvd = 0
  let read = 0
  let sent = 0
  let acked = 0
  let nextRead = params.readEveryMs
  const pauseAt = params.pauseReads ? 3200 : Number.POSITIVE_INFINITY
  const resumeAt = params.pauseReads ? 9800 : Number.POSITIVE_INFINITY
  let zeroAt: number | null = null
  let probeAt: number | null = null
  let reopenAt: number | null = null
  let zeroAckArrived = false
  let probeSent = false

  const push = (atMs: number, caption: string, stateId: string, event?: string) => {
    samples.push({ atMs, rcvd, read, sent, acked, caption, stateId, event })
  }

  push(0, `接收缓存为空，接收窗口为 ${BUFFER} 段。`, 'l09-flow-open', '初始窗口 4。发送方限制未确认段数不超过接收窗口。')

  const sendData = (atMs: number, stateId: string) => {
    sent += 1
    const id = `d${sent}`
    flights.push({
      id,
      label: `数据 ${sent}`,
      startMs: atMs,
      endMs: atMs + FLIGHT,
      fromLeft: true,
      lane: sent % 2,
    })
    push(atMs, `发送方发出数据 ${sent}。当前接收窗口 ${rwndOf(rcvd, read)}。`, stateId, `发送数据 ${sent}。`)
    return atMs + FLIGHT
  }

  const arrive = (atMs: number, stateId: string) => {
    rcvd += 1
    acked = rcvd
    const window = rwndOf(rcvd, read)
    const caption =
      window === 0
        ? `数据 ${rcvd} 到达。已收 ${rcvd}，已读 ${read}，缓存已满，接收窗口变为 0。`
        : `数据 ${rcvd} 到达。已收未读 ${rcvd - read}，接收窗口变为 ${window}。`
    push(
      atMs,
      caption,
      window === 0 ? 'l09-flow-zero' : stateId,
      window === 0 ? '缓存填满，通告零窗口。发送方必须停止发送。' : `数据 ${rcvd} 进入接收缓存，窗口通告 ${window}。`,
    )
    flights.push({
      id: `a${rcvd}`,
      label: `ACK 窗口=${window}`,
      startMs: atMs,
      endMs: atMs + FLIGHT,
      fromLeft: false,
      lane: 2,
    })
    if (window === 0 && zeroAt === null) zeroAt = atMs
    return { window, ackArrives: atMs + FLIGHT }
  }

  const doRead = (atMs: number, stateId: string) => {
    if (read >= rcvd) return
    read += 1
    const window = rwndOf(rcvd, read)
    push(
      atMs,
      `应用读走 1 段。已读边界前移到 ${read}，接收窗口变为 ${window}。`,
      stateId,
      `应用读取后，已读边界前移，接收窗口为 ${window}。`,
    )
  }

  // Open the connection with a few paced segments, reading on the chosen interval.
  let cursor = 400
  for (let i = 0; i < 3; i += 1) {
    const arrival = sendData(cursor, 'l09-flow-open')
    while (nextRead < arrival && nextRead < pauseAt) {
      doRead(nextRead, 'l09-flow-open')
      nextRead += params.readEveryMs
    }
    arrive(arrival, 'l09-flow-open')
    cursor = arrival + 200
    while (nextRead <= cursor && nextRead < pauseAt) {
      doRead(nextRead, 'l09-flow-open')
      nextRead += params.readEveryMs
    }
  }

  if (params.pauseReads) {
    push(pauseAt, `应用暂停读取。已读停在 ${read}，后续到达的数据会占满缓存。`, 'l09-flow-open', '应用暂停从接收缓存读取。')
    cursor = pauseAt + 200
    while (rwndOf(rcvd, read) > 0) {
      const arrival = sendData(cursor, 'l09-flow-open')
      const result = arrive(arrival, 'l09-flow-open')
      cursor = result.ackArrives + 160
      if (result.window === 0) {
        zeroAckArrived = true
        push(result.ackArrives, '发送方收到零窗口通告，停止发送。坚持定时器开始计时。', 'l09-flow-zero', '坚持定时器启动。')
        probeAt = result.ackArrives + 1600
        flights.push({
          id: 'probe',
          label: '零窗口探测',
          startMs: probeAt,
          endMs: probeAt + FLIGHT,
          fromLeft: true,
          lane: 0,
        })
        push(probeAt, '坚持定时器超时，发送零窗口探测。此时画布上的接收窗口仍为 0。', 'l09-flow-probe', '发出零窗口探测，序号为上一段最后一个字节。')
        const probeAckAt = probeAt + FLIGHT
        flights.push({
          id: 'probe-ack',
          label: '探测响应 窗口=0',
          startMs: probeAckAt,
          endMs: probeAckAt + FLIGHT,
          fromLeft: false,
          lane: 2,
        })
        push(probeAckAt, '探测响应仍通告窗口 0。坚持定时器重新启动。', 'l09-flow-probe', '接收方响应探测，窗口仍为 0。')
        probeSent = true
        break
      }
    }
    if (!probeSent || !zeroAckArrived || zeroAt === null || probeAt === null) {
      throw new Error('pause path must advertise a zero window before the probe')
    }
    reopenAt = resumeAt
    if (reopenAt <= probeAt + FLIGHT * 2) reopenAt = probeAt + FLIGHT * 2 + 800
    while (read < rcvd - 1) {
      read += 1
    }
    const window = rwndOf(rcvd, read)
    push(reopenAt, `应用恢复读取。已读边界前移到 ${read}，接收窗口重新打开为 ${window}。`, 'l09-flow-reopen', '应用读走数据，接收方通告非零窗口。')
    flights.push({
      id: 'win',
      label: `窗口更新=${window}`,
      startMs: reopenAt,
      endMs: reopenAt + FLIGHT,
      fromLeft: false,
      lane: 2,
    })
    const sendAt = reopenAt + FLIGHT + 120
    const arrival = sendData(sendAt, 'l09-flow-reopen')
    arrive(arrival, 'l09-flow-reopen')
    doRead(arrival + 240, 'l09-flow-reopen')
    const durationMs = arrival + FLIGHT + 800
    return { durationMs, samples, flights, zeroAt, probeAt, reopenAt }
  }

  // Keep reading so the window stays open and both edges slide forward.
  for (let i = 0; i < 4; i += 1) {
    while (nextRead <= cursor) {
      doRead(nextRead, 'l09-flow-open')
      nextRead += params.readEveryMs
    }
    if (rwndOf(rcvd, read) === 0) {
      doRead(cursor, 'l09-flow-open')
    }
    const arrival = sendData(cursor, 'l09-flow-open')
    while (nextRead < arrival) {
      doRead(nextRead, 'l09-flow-open')
      nextRead += params.readEveryMs
    }
    arrive(arrival, 'l09-flow-open')
    cursor = arrival + 240
  }
  while (read < rcvd) {
    doRead(cursor, 'l09-flow-open')
    cursor += Math.max(300, Math.round(params.readEveryMs / 2))
  }
  push(cursor, '缓存被读空，窗口回到 4。流量控制让发送速度跟上读取速度。', 'l09-flow-open', '接收缓存读空。')
  return { durationMs: cursor + 600, samples, flights, zeroAt, probeAt, reopenAt }
}

function currentSample(rows: Sample[], timeMs: number): Sample {
  let current = rows[0]
  for (const row of rows) {
    if (row.atMs <= timeMs) current = row
  }
  return current
}

export function flowDuration(params: FlowParams = { readEveryMs: 800, pauseReads: true }): number {
  return build(params).durationMs
}

export function flowScene(params: FlowParams, timeMs: number): FlowScene {
  const built = build(params)
  const sample = currentSample(built.samples, timeMs)
  const used = Math.max(0, sample.rcvd - sample.read)
  const rwnd = rwndOf(sample.rcvd, sample.read)
  let timerText: string | null = null
  let timerRatio: number | null = null
  if (built.probeAt !== null && built.zeroAt !== null) {
    const timerStart = built.samples.find((row) => row.event === '坚持定时器启动。')?.atMs
    if (timerStart !== undefined && timeMs >= timerStart && timeMs < built.probeAt) {
      const span = built.probeAt - timerStart
      const elapsed = timeMs - timerStart
      timerText = `坚持定时器 ${(elapsed / 1000).toFixed(1)} / ${(span / 1000).toFixed(1)} 秒`
      timerRatio = Math.min(1, elapsed / span)
    }
    const secondStart = built.probeAt + FLIGHT
    if (built.reopenAt !== null && timeMs >= secondStart && timeMs < built.reopenAt && rwnd === 0) {
      const span = built.reopenAt - secondStart
      const elapsed = timeMs - secondStart
      timerText = `坚持定时器 ${(elapsed / 1000).toFixed(1)} / ${(span / 1000).toFixed(1)} 秒`
      timerRatio = Math.min(1, elapsed / Math.max(1, span))
    }
  }
  const stateId =
    built.probeAt !== null && timeMs >= built.probeAt
      ? built.reopenAt !== null && timeMs >= built.reopenAt
        ? 'l09-flow-reopen'
        : 'l09-flow-probe'
      : rwnd === 0
        ? 'l09-flow-zero'
        : sample.stateId
  return {
    durationMs: built.durationMs,
    stateId,
    caption: sample.caption,
    senderNote: `已发送 ${sample.sent}，已确认 ${sample.acked}`,
    receiverNote: `已收 ${sample.rcvd}，已读 ${sample.read}`,
    bufferUsed: used,
    bufferSize: BUFFER,
    rwnd,
    lastRead: sample.read,
    lastRcvd: sample.rcvd,
    packets: built.flights.map((flight) => flightView(flight, timeMs, 78)),
    timerText,
    timerRatio,
    events: eventsUntil(
      built.samples.filter((row) => row.event).map((row) => ({ atMs: row.atMs, text: row.event ?? '' })),
      timeMs,
    ).map((row, index) => ({ id: `f${index}`, text: row.text })),
  }
}
