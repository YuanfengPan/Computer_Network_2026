import { eventsUntil, flightView, type FlightSpec, type FlightView } from './motion'

export type CcVariant = 'tahoe' | 'reno'
export type CcLoss = 'none' | 'timeout' | 'dupack'

export interface CwndPoint {
  t: number
  cwnd: number
}

export interface CongestionScene {
  durationMs: number
  stateId: string
  caption: string
  phase: string
  cwnd: number
  ssthresh: number
  points: CwndPoint[]
  packets: FlightView[]
  timerText: string | null
  timerRatio: number | null
  events: { id: string; text: string }[]
}

interface Built {
  durationMs: number
  points: CwndPoint[]
  flights: FlightSpec[]
  marks: { atMs: number; text: string }[]
  phases: { atMs: number; phase: string; cwnd: number; ssthresh: number; stateId: string; caption: string }[]
  timer?: { startMs: number; timeoutMs: number; untilMs: number }
}

const DATA_FLIGHT = 640
const ACK_GAP = 40
const ACK_FLIGHT = 640
const LOST_LINGER = 980

function build(variant: CcVariant, loss: CcLoss): Built {
  const points: CwndPoint[] = [{ t: 0, cwnd: 1 }]
  const flights: FlightSpec[] = []
  const marks: { atMs: number; text: string }[] = [{ atMs: 0, text: '新建连接：cwnd=1 MSS，ssthresh=8 MSS。' }]
  const phases: Built['phases'] = [
    { atMs: 0, phase: '慢启动', cwnd: 1, ssthresh: 8, stateId: 'l09-cc-slow', caption: '慢启动：每收到一个确认，cwnd 增加 1 MSS。当前 cwnd=1。' },
  ]
  let t = 240
  let cwnd = 1
  let ssthresh = 8
  let round = 0
  let timer: Built['timer']

  const sendOne = (start: number, label: string, lost: boolean, ackLabel: string | null) => {
    flights.push({
      id: `d-${label}-${start}`,
      label,
      startMs: start,
      endMs: start + DATA_FLIGHT,
      fromLeft: true,
      lane: 0,
      lostAt: lost ? 0.5 : undefined,
    })
    if (!lost && ackLabel) {
      flights.push({
        id: `a-${label}-${start}`,
        label: ackLabel,
        startMs: start + DATA_FLIGHT + ACK_GAP,
        endMs: start + DATA_FLIGHT + ACK_GAP + ACK_FLIGHT,
        fromLeft: false,
        lane: 2,
      })
    }
    const lostUntil = lost ? start + DATA_FLIGHT * 0.5 + LOST_LINGER : 0
    const ackDone = lost ? lostUntil : start + DATA_FLIGHT + ACK_GAP + ACK_FLIGHT
    return Math.max(start + DATA_FLIGHT + 180, ackDone + 80)
  }

  while (round < 8) {
    const phase = cwnd < ssthresh ? '慢启动' : '拥塞避免'
    marks.push({ atMs: t, text: `第 ${round + 1} 轮，${phase}，cwnd=${cwnd}，发送报文段。` })
    phases.push({
      atMs: t,
      phase,
      cwnd,
      ssthresh,
      stateId: phase === '慢启动' ? 'l09-cc-slow' : 'l09-cc-ca',
      caption: `${phase}：当前 cwnd=${cwnd} MSS，ssthresh=${ssthresh}。`,
    })

    const lossHere = loss !== 'none' && cwnd >= 9
    if (lossHere && loss === 'timeout') {
      const lostStart = t
      t = sendOne(lostStart, `段 ${round + 1}.1`, true, null)
      marks.push({ atMs: lostStart + DATA_FLIGHT * 0.5, text: '最早未确认段丢失。计时器继续走。' })
      const otherDone = sendOne(t, `段 ${round + 1}.2`, false, 'ACK')
      const timeoutAt = lostStart + 2200
      timer = { startMs: lostStart, timeoutMs: 2200, untilMs: timeoutAt }
      phases.push({
        atMs: lostStart + DATA_FLIGHT * 0.5,
        phase: '等待超时',
        cwnd,
        ssthresh,
        stateId: 'l09-cc-wait-timeout',
        caption: `段已丢失，超时计时仍在走。当前 cwnd 仍为 ${cwnd} MSS。`,
      })
      t = Math.max(otherDone, timeoutAt)
      marks.push({ atMs: timeoutAt, text: '超时。超时说明网络传输能力很差。' })
      const lostCwnd = cwnd
      ssthresh = Math.max(2, Math.floor(lostCwnd / 2))
      cwnd = 1
      points.push({ t: timeoutAt, cwnd: 1 })
      phases.push({
        atMs: timeoutAt,
        phase: '慢启动',
        cwnd: 1,
        ssthresh,
        stateId: 'l09-cc-timeout',
        caption: `超时后 ssthresh=${ssthresh}，cwnd 回到 1 MSS，重新慢启动。`,
      })
      t = sendOne(timeoutAt + 160, '超时重传', false, 'ACK')
      round += 1
      continue
    }

    if (lossHere && loss === 'dupack') {
      t = sendOne(t, `段 ${round + 1}.1`, false, 'ACK')
      const lostStart = t
      t = sendOne(lostStart, `段 ${round + 1}.2`, true, null)
      marks.push({ atMs: lostStart + DATA_FLIGHT * 0.5, text: '第 2 个段丢失。后续段到达后，接收方发回重复 ACK。' })
      t = sendOne(t, `段 ${round + 1}.3`, false, '重复 ACK')
      t = sendOne(t, `段 ${round + 1}.4`, false, '重复 ACK')
      const thirdStart = t
      t = sendOne(thirdStart, `段 ${round + 1}.5`, false, '重复 ACK')
      const thirdDup = thirdStart + DATA_FLIGHT + ACK_GAP + ACK_FLIGHT
      marks.push({ atMs: thirdDup, text: '发送方收到 3 个重复 ACK。网络仍能交付后续段。' })
      const lostCwnd = cwnd
      ssthresh = Math.max(2, Math.floor(lostCwnd / 2))
      if (variant === 'tahoe') {
        cwnd = 1
        points.push({ t: thirdDup, cwnd: 1 })
        phases.push({
          atMs: thirdDup,
          phase: '慢启动',
          cwnd: 1,
          ssthresh,
          stateId: 'l09-cc-tahoe-restart',
          caption: 'Tahoe 不区分超时和 3 个重复 ACK，都把 cwnd 降到 1 并重新慢启动。当前 cwnd=1。',
        })
      } else {
        cwnd = ssthresh + 3
        points.push({ t: thirdDup, cwnd })
        phases.push({
          atMs: thirdDup,
          phase: '快速恢复',
          cwnd,
          ssthresh,
          stateId: 'l09-cc-reno-fr',
          caption: `Reno 进入快速恢复：ssthresh=${ssthresh}，cwnd=${ssthresh}+3=${cwnd}。`,
        })
        const recoverAt = thirdDup + 900
        cwnd = ssthresh
        points.push({ t: recoverAt, cwnd })
        phases.push({
          atMs: recoverAt,
          phase: '拥塞避免',
          cwnd,
          ssthresh,
          stateId: 'l09-cc-reno-ca',
          caption: `收到新的确认后，Reno 把 cwnd 降到 ssthresh=${ssthresh}，进入拥塞避免。`,
        })
        t = Math.max(t, recoverAt)
      }
      t = sendOne(Math.max(t, thirdDup) + 80, '快速重传', false, 'ACK')
      round += 1
      break
    }

    const shown = Math.min(2, cwnd)
    for (let i = 0; i < shown; i += 1) {
      t = sendOne(t, `段 ${round + 1}.${i + 1}`, false, 'ACK')
    }
    if (cwnd < ssthresh) cwnd = cwnd * 2
    else cwnd += 1
    points.push({ t, cwnd })
    phases.push({
      atMs: t,
      phase: cwnd < ssthresh ? '慢启动' : '拥塞避免',
      cwnd,
      ssthresh,
      stateId: cwnd < ssthresh ? 'l09-cc-slow' : 'l09-cc-ca',
      caption: cwnd <= ssthresh ? `确认返回，慢启动把 cwnd 增至 ${cwnd}。` : `拥塞避免：确认返回后 cwnd=${cwnd}。`,
    })
    t += 160
    round += 1
  }

  return { durationMs: t + 500, points, flights, marks, phases, timer }
}

export function congestionDuration(variant: CcVariant, loss: CcLoss): number {
  return build(variant, loss).durationMs
}

export function congestionScene(variant: CcVariant, loss: CcLoss, timeMs: number): CongestionScene {
  const built = build(variant, loss)
  let current = built.phases[0]
  for (const phase of built.phases) {
    if (phase.atMs <= timeMs) current = phase
  }
  let timerText: string | null = null
  let timerRatio: number | null = null
  if (built.timer && timeMs >= built.timer.startMs && timeMs <= built.timer.untilMs) {
    const elapsed = Math.min(built.timer.timeoutMs, timeMs - built.timer.startMs)
    timerText = `超时计时 ${(elapsed / 1000).toFixed(1)} / ${(built.timer.timeoutMs / 1000).toFixed(1)} 秒`
    timerRatio = elapsed / built.timer.timeoutMs
  }
  const points = built.points.filter((point) => point.t <= timeMs)
  const last = points.at(-1)
  if (!last || last.t < timeMs || last.cwnd !== current.cwnd) {
    points.push({ t: timeMs, cwnd: current.cwnd })
  }
  return {
    durationMs: built.durationMs,
    stateId: current.stateId,
    caption: current.caption,
    phase: current.phase,
    cwnd: current.cwnd,
    ssthresh: current.ssthresh,
    points,
    packets: built.flights.map((flight) => flightView(flight, timeMs, 78)),
    timerText,
    timerRatio,
    events: eventsUntil(built.marks, timeMs).map((mark, index) => ({ id: `c${index}`, text: mark.text })),
  }
}
