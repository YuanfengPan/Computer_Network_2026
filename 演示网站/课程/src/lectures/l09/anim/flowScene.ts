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
const DURATION = 11000

function samples(params: FlowParams): Sample[] {
  const slow = params.readEveryMs >= 1200
  const rows: Sample[] = [
    { atMs: 0, rcvd: 0, read: 0, sent: 0, acked: 0, caption: '接收缓存为空，接收窗口为 4 段。', stateId: 'l09-flow-open', event: '初始窗口 4。发送方限制未确认段数不超过接收窗口。' },
    { atMs: 400, rcvd: 0, read: 0, sent: 1, acked: 0, caption: '发送方发出数据 1。', stateId: 'l09-flow-open', event: '发送数据 1。' },
    { atMs: 1200, rcvd: 1, read: 0, sent: 2, acked: 0, caption: '数据 1 到达。已收未读 1，窗口变为 3。', stateId: 'l09-flow-open', event: '数据 1 进入接收缓存，窗口通告 3。' },
    { atMs: 2000, rcvd: 2, read: slow ? 0 : 1, sent: 3, acked: 1, caption: slow ? '应用读得慢，缓存继续增加。' : '应用读走 1 段，窗口回升。', stateId: 'l09-flow-open', event: slow ? '应用尚未读取，窗口继续缩小。' : '应用读取后，接收窗口增大。' },
    { atMs: 2800, rcvd: 3, read: slow ? 1 : 2, sent: 4, acked: 2, caption: '窗口边界随已收和已读移动。', stateId: 'l09-flow-open', event: '接收窗口继续更新。' },
  ]

  if (params.pauseReads) {
    rows.push(
      { atMs: 3600, rcvd: 4, read: 1, sent: 4, acked: 3, caption: '应用暂停读取，缓存被填满，接收窗口变为 0。', stateId: 'l09-flow-zero', event: '通告零窗口。发送方必须停止发送。' },
      { atMs: 4600, rcvd: 4, read: 1, sent: 4, acked: 4, caption: '发送方已停发。坚持定时器正在计时。', stateId: 'l09-flow-zero', event: '坚持定时器启动。' },
      { atMs: 6200, rcvd: 4, read: 1, sent: 4, acked: 4, caption: '坚持定时器超时，发送零窗口探测。', stateId: 'l09-flow-probe', event: '发出零窗口探测，序号为上一段最后一个字节。' },
      { atMs: 7200, rcvd: 4, read: 1, sent: 4, acked: 4, caption: '探测响应仍通告窗口 0。定时器重新启动。', stateId: 'l09-flow-probe', event: '接收方响应探测，窗口仍为 0。' },
      { atMs: 8600, rcvd: 4, read: 3, sent: 4, acked: 4, caption: '应用恢复读取，窗口重新打开。', stateId: 'l09-flow-reopen', event: '应用读走数据，接收方通告非零窗口。' },
      { atMs: 9600, rcvd: 4, read: 3, sent: 5, acked: 4, caption: '发送方按新窗口继续发送数据 5。', stateId: 'l09-flow-reopen', event: '窗口打开后恢复发送。' },
      { atMs: 10600, rcvd: 5, read: 4, sent: 6, acked: 5, caption: '窗口边界继续前移。', stateId: 'l09-flow-reopen', event: '后续数据到达并被读取。' },
    )
  } else {
    rows.push(
      { atMs: 3800, rcvd: 4, read: 3, sent: 5, acked: 3, caption: '应用持续读取，窗口保持非零。', stateId: 'l09-flow-open', event: '非零窗口下继续发送。' },
      { atMs: 5200, rcvd: 5, read: 4, sent: 6, acked: 4, caption: '已读边界前移，缓存占用下降。', stateId: 'l09-flow-open', event: '应用读取使接收窗口增大。' },
      { atMs: 7000, rcvd: 6, read: 6, sent: 7, acked: 6, caption: '缓存被读空，窗口回到 4。', stateId: 'l09-flow-open', event: '接收缓存读空。' },
      { atMs: 9000, rcvd: 7, read: 7, sent: 8, acked: 7, caption: '流量控制让发送速度跟上接收方读取速度。', stateId: 'l09-flow-open', event: '发送与读取保持平衡。' },
    )
  }
  return rows
}

function currentSample(rows: Sample[], timeMs: number): Sample {
  let current = rows[0]
  for (const row of rows) {
    if (row.atMs <= timeMs) current = row
  }
  return current
}

function flights(params: FlowParams): FlightSpec[] {
  const list: FlightSpec[] = [
    { id: 'd1', label: '数据 1', startMs: 400, endMs: 1100, fromLeft: true, lane: 0 },
    { id: 'a1', label: 'ACK 窗口=3', startMs: 1200, endMs: 1900, fromLeft: false, lane: 1 },
    { id: 'd2', label: '数据 2', startMs: 1300, endMs: 2000, fromLeft: true, lane: 0 },
    { id: 'd3', label: '数据 3', startMs: 2100, endMs: 2800, fromLeft: true, lane: 2 },
    { id: 'a2', label: 'ACK 窗口更新', startMs: 2900, endMs: 3600, fromLeft: false, lane: 1 },
  ]
  if (params.pauseReads) {
    list.push(
      { id: 'd4', label: '数据 4', startMs: 3000, endMs: 3600, fromLeft: true, lane: 0 },
      { id: 'z', label: 'ACK 窗口=0', startMs: 3700, endMs: 4400, fromLeft: false, lane: 1 },
      { id: 'probe', label: '零窗口探测', startMs: 6200, endMs: 6900, fromLeft: true, lane: 0 },
      { id: 'probe-ack', label: '探测响应 窗口=0', startMs: 7000, endMs: 7700, fromLeft: false, lane: 1 },
      { id: 'win', label: '窗口更新=2', startMs: 8600, endMs: 9300, fromLeft: false, lane: 1 },
      { id: 'd5', label: '数据 5', startMs: 9400, endMs: 10100, fromLeft: true, lane: 0 },
    )
  } else {
    list.push(
      { id: 'd4', label: '数据 4', startMs: 3200, endMs: 3900, fromLeft: true, lane: 0 },
      { id: 'd5', label: '数据 5', startMs: 4300, endMs: 5000, fromLeft: true, lane: 2 },
      { id: 'a5', label: 'ACK 窗口=3', startMs: 5200, endMs: 5900, fromLeft: false, lane: 1 },
      { id: 'd6', label: '数据 6', startMs: 6400, endMs: 7100, fromLeft: true, lane: 0 },
    )
  }
  return list
}

export function flowDuration(): number {
  return DURATION
}

export function flowScene(params: FlowParams, timeMs: number): FlowScene {
  const rows = samples(params)
  const sample = currentSample(rows, timeMs)
  const used = Math.max(0, sample.rcvd - sample.read)
  const rwnd = Math.max(0, BUFFER - used)
  let timerText: string | null = null
  let timerRatio: number | null = null
  if (params.pauseReads && timeMs >= 4600 && timeMs < 6200) {
    const elapsed = timeMs - 4600
    timerText = `坚持定时器 ${(elapsed / 1000).toFixed(1)} / 1.6 秒`
    timerRatio = Math.min(1, elapsed / 1600)
  }
  if (params.pauseReads && timeMs >= 7200 && timeMs < 8600) {
    const elapsed = timeMs - 7200
    timerText = `坚持定时器 ${(elapsed / 1000).toFixed(1)} / 1.4 秒`
    timerRatio = Math.min(1, elapsed / 1400)
  }
  return {
    durationMs: DURATION,
    stateId: sample.stateId,
    caption: sample.caption,
    senderNote: `已发送 ${sample.sent}，已确认 ${sample.acked}`,
    receiverNote: `已收 ${sample.rcvd}，已读 ${sample.read}`,
    bufferUsed: used,
    bufferSize: BUFFER,
    rwnd,
    lastRead: sample.read,
    lastRcvd: sample.rcvd,
    packets: flights(params).map((flight) => flightView(flight, timeMs, 72)),
    timerText,
    timerRatio,
    events: rows
      .filter((row) => row.event && row.atMs <= timeMs)
      .map((row, index) => ({ id: `f${index}`, text: row.event ?? '' })),
  }
}

export function flowEventsReady(timeMs: number): boolean {
  return eventsUntil([{ atMs: 0 }], timeMs).length === 1
}
