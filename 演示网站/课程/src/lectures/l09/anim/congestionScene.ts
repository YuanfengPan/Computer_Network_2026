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

function build(variant: CcVariant, loss: CcLoss): Built {
  const points: CwndPoint[] = [{ t: 0, cwnd: 1 }]
  const flights: FlightSpec[] = []
  const marks: { atMs: number; text: string }[] = [{ atMs: 0, text: '新建连接：cwnd=1 MSS，ssthresh=8 MSS。' }]
  const phases: Built['phases'] = [
    { atMs: 0, phase: '慢启动', cwnd: 1, ssthresh: 8, stateId: 'l09-cc-slow', caption: '慢启动：每收到一个确认，cwnd 增加 1 MSS。' },
  ]
  let t = 200
  let cwnd = 1
  let ssthresh = 8
  const rtt = 1500
  let round = 0
  let timer: Built['timer']
  const lossRound = loss === 'none' ? 99 : 4

  while (round < 7) {
    const phase = cwnd < ssthresh ? '慢启动' : '拥塞避免'
    marks.push({ atMs: t, text: `第 ${round + 1} 轮，${phase}，发送 ${cwnd} 个报文段。` })
    const lossHere = round === lossRound
    for (let i = 0; i < cwnd; i += 1) {
      const start = t + i * 80
      const lost = lossHere && ((loss === 'timeout' && i === 0) || (loss === 'dupack' && i === 1))
      flights.push({
        id: `d-${round}-${i}`,
        label: lost ? `段 ${round + 1}.${i + 1}` : `段 ${round + 1}.${i + 1}`,
        startMs: start,
        endMs: start + 520,
        fromLeft: true,
        lane: i % 3,
        lostAt: lost ? 0.55 : undefined,
      })
      if (!lost) {
        flights.push({
          id: `a-${round}-${i}`,
          label: lossHere && loss === 'dupack' && i > 1 ? '重复 ACK' : 'ACK',
          startMs: start + 560,
          endMs: start + 1080,
          fromLeft: false,
          lane: i % 3,
        })
      }
    }

    if (lossHere && loss === 'timeout') {
      timer = { startMs: t, timeoutMs: 1300, untilMs: t + 1300 }
      marks.push({ atMs: t + 300, text: '最早未确认段丢失。计时器继续走，信道上仍有其他段或确认。' })
      marks.push({ atMs: t + 1300, text: '超时。超时说明网络传输能力很差。' })
      cwnd = 1
      ssthresh = Math.max(1, Math.floor((points.at(-1)?.cwnd ?? 8) / 2) || 4)
      // ssthresh should be half of cwnd at loss. cwnd currently is window size this round.
      ssthresh = Math.max(2, Math.floor(cwnd === 1 ? 4 : 8))
      const lostCwnd = phases.at(-1)?.cwnd ?? 8
      ssthresh = Math.max(2, Math.floor(lostCwnd / 2))
      points.push({ t: t + 1300, cwnd: 1 })
      phases.push({
        atMs: t + 1300,
        phase: '慢启动',
        cwnd: 1,
        ssthresh,
        stateId: 'l09-cc-timeout',
        caption: `超时后 ssthresh=${ssthresh}，cwnd 回到 1 MSS，重新慢启动。`,
      })
      flights.push({
        id: 'rtx-to',
        label: '超时重传',
        startMs: t + 1400,
        endMs: t + 1920,
        fromLeft: true,
        lane: 0,
      })
      t += 2200
      round += 1
      cwnd = 1
      continue
    }

    if (lossHere && loss === 'dupack') {
      marks.push({ atMs: t + 400, text: '第 2 个段丢失。后续段到达后，接收方连续发回重复 ACK。' })
      const thirdDup = t + 80 * 3 + 1080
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
          caption: 'Tahoe 不区分超时和 3 个重复 ACK，都把 cwnd 降到 1 并重新慢启动。',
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
        cwnd = ssthresh
        points.push({ t: thirdDup + 700, cwnd })
        phases.push({
          atMs: thirdDup + 1400,
          phase: '拥塞避免',
          cwnd,
          ssthresh,
          stateId: 'l09-cc-reno-ca',
          caption: '收到新的确认后，Reno 把 cwnd 降到 ssthresh，进入拥塞避免。',
        })
      }
      flights.push({
        id: 'rtx-fr',
        label: '快速重传',
        startMs: thirdDup + 40,
        endMs: thirdDup + 560,
        fromLeft: true,
        lane: 1,
      })
      t = thirdDup + 1600
      round += 1
      continue
    }

    const ackAt = t + rtt
    if (cwnd < ssthresh) cwnd = cwnd * 2
    else cwnd += 1
    points.push({ t: ackAt, cwnd })
    phases.push({
      atMs: ackAt,
      phase: cwnd < ssthresh ? '慢启动' : '拥塞避免',
      cwnd,
      ssthresh,
      stateId: cwnd < ssthresh ? 'l09-cc-slow' : 'l09-cc-ca',
      caption: cwnd <= ssthresh ? `确认返回，慢启动把 cwnd 增至 ${cwnd}。` : `拥塞避免：本轮结束后 cwnd=${cwnd}。`,
    })
    t = ackAt + 180
    round += 1
  }

  return { durationMs: t + 400, points, flights, marks, phases, timer }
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
  return {
    durationMs: built.durationMs,
    stateId: current.stateId,
    caption: current.caption,
    phase: current.phase,
    cwnd: current.cwnd,
    ssthresh: current.ssthresh,
    points: built.points,
    packets: built.flights.map((flight) => flightView(flight, timeMs, 64)),
    timerText,
    timerRatio,
    events: eventsUntil(built.marks, timeMs).map((mark, index) => ({ id: `c${index}`, text: mark.text })),
  }
}
