export type SeqProtocol = 'gbn' | 'sr'

export interface SeqPacket {
  id: string
  label: string
  x: number
  y: number
  lost: boolean
}

export interface SeqView {
  stateId: string
  caption: string
  clockLabel: string
  timerLabel: string
  timerRatio: number
  sendWindow: number[]
  recvWindow: number[]
  sendBase: number
  recvBase: number
  seqCount: number
  windowSize: number
  packets: SeqPacket[]
  senderNote: string
  receiverNote: string
  verdict: string
  feasible: boolean
  events: { id: string; text: string; at: number }[]
  durationMs: number
}

const DURATION = 16000
const SEND_X = 150
const RECV_X = 640
const TIMEOUT_AT = 9000
const TIMER_START = 4300
const RETX_VISIBLE_UNTIL = 11800

function laneY(index: number, size: number): number {
  const top = 186
  const bottom = 318
  if (size <= 1) return (top + bottom) / 2
  return top + (index * (bottom - top)) / (size - 1)
}

function mod(value: number, seqCount: number): number {
  return ((value % seqCount) + seqCount) % seqCount
}

function windowSeqs(base: number, size: number, seqCount: number): number[] {
  return Array.from({ length: size }, (_, index) => mod(base + index, seqCount))
}

export function gbnFeasible(windowSize: number, seqCount: number): boolean {
  return seqCount >= windowSize + 1
}

export function srFeasible(windowSize: number, seqCount: number): boolean {
  return windowSize * 2 <= seqCount
}

export function seqDuration(): number {
  return DURATION
}

export function seqView(timeMs: number, protocol: SeqProtocol, windowSize: number, seqCount: number): SeqView {
  const clamped = Math.min(Math.max(0, timeMs), DURATION)
  const size = Math.max(1, Math.min(windowSize, seqCount))
  const count = Math.max(2, seqCount)
  const feasible = protocol === 'gbn' ? gbnFeasible(size, count) : srFeasible(size, count)

  const recvBase = clamped >= 4000 ? size : 0
  const sendSlid = clamped >= 12800 && feasible
  const sendWindow = windowSeqs(sendSlid ? size : 0, size, count)
  const recvWindow = windowSeqs(recvBase, size, count)

  const packets: SeqPacket[] = []
  const events: { id: string; text: string; at: number }[] = [
    { id: 'start', text: `窗口 ${size}，序号 0 到 ${count - 1}，协议 ${protocol === 'gbn' ? 'GBN' : 'SR'}`, at: 0 },
  ]

  const dataFlights = Array.from({ length: size }, (_, index) => {
    const t0 = 800 + index * 700
    const t1 = t0 + 1600
    return { seq: mod(index, count), t0, t1, y: laneY(index, size) }
  })

  for (const item of dataFlights) {
    if (clamped >= item.t0 && clamped < item.t1) {
      const p = (clamped - item.t0) / (item.t1 - item.t0)
      packets.push({
        id: `data-${item.seq}`,
        label: `数据 ${item.seq}`,
        x: SEND_X + (RECV_X - SEND_X) * p,
        y: item.y,
        lost: false,
      })
    }
    if (clamped >= item.t0) events.push({ id: `send-${item.seq}`, text: `发送方发出数据 ${item.seq}`, at: item.t0 })
  }

  const ackFlights = Array.from({ length: size }, (_, index) => {
    const t0 = 2800 + index * 700
    const t1 = t0 + 1500
    return { seq: mod(index, count), t0, t1, y: laneY(index, size) }
  })

  ackFlights.forEach((item, index) => {
    if (clamped >= item.t0 && clamped < RETX_VISIBLE_UNTIL) {
      const p = Math.min(1, (clamped - item.t0) / (item.t1 - item.t0))
      const lost = clamped >= 4300
      packets.push({
        id: `ack-${item.seq}`,
        label: lost ? `ACK ${item.seq} ×` : `ACK ${item.seq}`,
        x: lost ? RECV_X - 78 - index * 6 : RECV_X - (RECV_X - SEND_X) * p,
        y: item.y,
        lost,
      })
    }
    if (clamped >= item.t0) events.push({ id: `ack-${item.seq}`, text: `接收方发出 ACK ${item.seq}`, at: item.t0 })
  })
  if (clamped >= 4300) events.push({ id: 'ack-lost', text: '确认在返回途中丢失，发送方收不到', at: 4300 })

  if (clamped >= TIMEOUT_AT) {
    events.push({ id: 'timeout', text: '计时器到期，发送方重传', at: TIMEOUT_AT })
    const retx = protocol === 'gbn' ? windowSeqs(0, size, count) : [0]
    retx.forEach((seq, index) => {
      const t0 = TIMEOUT_AT + index * 280
      const t1 = t0 + 1800
      if (clamped >= t0 && clamped < RETX_VISIBLE_UNTIL) {
        const p = Math.min(1, (clamped - t0) / (t1 - t0))
        const arrived = clamped >= t1
        packets.push({
          id: `retx-${seq}`,
          label: arrived && protocol === 'sr' && !feasible ? `重传 ${seq} 误收` : `重传 ${seq}`,
          x: SEND_X + (RECV_X - 220 - SEND_X) * p,
          y: laneY(index, Math.max(retx.length, 1)),
          lost: false,
        })
      } else if (clamped >= t1 && clamped >= RETX_VISIBLE_UNTIL) {
        packets.push({
          id: `retx-${seq}`,
          label: protocol === 'sr' && !feasible ? `重传 ${seq} 误收` : `重传 ${seq}`,
          x: RECV_X - 220,
          y: laneY(index, Math.max(retx.length, 1)),
          lost: false,
        })
      }
    })
  }

  let timerLabel = '计时器未启动'
  let timerRatio = 0
  if (clamped >= TIMER_START && clamped < TIMEOUT_AT) {
    const elapsed = clamped - TIMER_START
    const total = TIMEOUT_AT - TIMER_START
    timerRatio = elapsed / total
    timerLabel = `等待确认 ${(elapsed / 1000).toFixed(1)} / ${(total / 1000).toFixed(1)} 秒`
  } else if (clamped >= TIMEOUT_AT) {
    timerRatio = 1
    timerLabel = '计时器已到期'
  }

  let stateId = 'l21-seq-start'
  let caption = `发送窗口和接收窗口都画在序号轴上。当前窗口 ${size}，序号个数 ${count}。`
  let senderNote = `发送窗口 [${windowSeqs(0, size, count).join(', ')}]`
  let receiverNote = protocol === 'gbn' ? 'GBN 接收方等待按序到达的序号' : `SR 接收窗口 [${windowSeqs(0, size, count).join(', ')}]`
  let verdict = feasible ? '这一组参数下该协议可行' : '这一组参数下该协议不可行'

  if (clamped >= 800 && clamped < 4300) {
    stateId = 'l21-seq-inflight'
    caption = '数据分组正在信道上飞向接收方。窗口边界仍停在初始位置，确认尚未返回。'
  }
  if (clamped >= 4300 && clamped < TIMEOUT_AT) {
    stateId = 'l21-seq-waiting'
    caption = '确认已丢失。信道上仍能看见尚未被发送方收到的确认痕迹，计时器继续走动，直到超时。'
    senderNote = '未收到确认，窗口不能前移'
  }
  if (clamped >= TIMEOUT_AT && clamped < 11800) {
    stateId = protocol === 'gbn' ? 'l21-seq-gbn-retx' : 'l21-seq-sr-retx'
    caption =
      protocol === 'gbn'
        ? 'GBN 超时后重传窗口内全部未确认分组。接收方不缓存乱序报文，用当前等待序号区分新旧。'
        : 'SR 超时后只重传最早未确认分组。若接收窗口已经前移，旧序号可能落入新窗口。'
  }
  if (clamped >= 11800) {
    if (protocol === 'gbn') {
      stateId = feasible ? 'l21-seq-gbn-ok' : 'l21-seq-gbn-bad'
      caption = feasible
        ? `GBN 可行：序号个数 ${count} 至少比窗口 ${size} 大 1。重传序号与接收方当前等待序号不同，接收方丢弃这些旧分组。`
        : `GBN 不可行：序号个数 ${count} 没有比窗口 ${size} 大 1。重传序号可能与接收方等待序号相同，旧分组会被当成新数据。`
      receiverNote = feasible ? `等待序号 ${mod(size, count)}，丢弃重传的旧分组` : '等待序号与重传序号冲突'
      senderNote = feasible ? '确认最终可区分，窗口可以继续' : '窗口空间不足'
    } else {
      stateId = feasible ? 'l21-seq-sr-ok' : 'l21-seq-sr-bad'
      const newWindow = windowSeqs(size, size, count)
      const oldSeqFallsIn = newWindow.includes(0)
      caption = feasible
        ? `SR 可行：窗口 ${size} 不超过序号空间 ${count} 的一半。重传的旧序号 0 不在新接收窗口 [${newWindow.join(', ')}] 内。`
        : `SR 反例：接收窗口已前移到 [${newWindow.join(', ')}]。重传的旧序号 0 ${oldSeqFallsIn ? '落入' : '可能落入'} 新窗口，被当成新数据。`
      receiverNote = feasible ? '旧序号落在窗口外，丢弃' : '把旧序号 0 误当成新报文'
      senderNote = 'SR 只重传超时的那个分组'
    }
    verdict = feasible ? '结论：可行' : '结论：不可行'
  }

  if (protocol === 'gbn' && clamped >= 4000) {
    receiverNote = `GBN 已按序收完，等待序号 ${mod(size, count)}`
  }
  if (protocol === 'sr' && clamped >= 4000) {
    receiverNote = `SR 接收窗口前移到 [${windowSeqs(size, size, count).join(', ')}]`
  }

  return {
    stateId,
    caption,
    clockLabel: `过程时钟 ${(clamped / 1000).toFixed(1)} 秒`,
    timerLabel,
    timerRatio,
    sendWindow,
    recvWindow,
    sendBase: sendSlid ? size : 0,
    recvBase,
    seqCount: count,
    windowSize: size,
    packets,
    senderNote,
    receiverNote,
    verdict,
    feasible,
    events,
    durationMs: DURATION,
  }
}
