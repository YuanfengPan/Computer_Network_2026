export interface CompareParams {
  bandwidthMbps: number
  rttMs: number
}

export interface SeriesPoint {
  t: number
  reno: number
  cubic: number
  bbr: number
  renoQueue: number
  cubicQueue: number
  bbrQueue: number
}

export interface CompareScene {
  durationMs: number
  stateId: string
  caption: string
  bdp: number
  reno: number
  cubic: number
  bbr: number
  renoQueue: number
  bbrQueue: number
  points: SeriesPoint[]
  cursorT: number
  events: { id: string; text: string }[]
}

const DURATION = 10000
const MSS_BITS = 1500 * 8

export function bdpPackets(params: CompareParams): number {
  const bits = params.bandwidthMbps * 1_000_000 * (params.rttMs / 1000)
  return Math.max(4, Math.round(bits / MSS_BITS))
}

function renoWindow(round: number, bdp: number): { cwnd: number; queue: number } {
  let cwnd = 1
  const buffer = Math.max(4, Math.round(bdp * 0.5))
  for (let i = 0; i < round; i += 1) {
    if (cwnd < bdp) cwnd = Math.min(bdp, cwnd * 2)
    else cwnd += 1
    if (cwnd > bdp + buffer) cwnd = Math.max(1, Math.floor(cwnd / 2))
  }
  return { cwnd, queue: Math.max(0, cwnd - bdp) }
}

function cubicWindow(timeMs: number, bdp: number): { cwnd: number; queue: number } {
  const t = timeMs / 1000
  const wmax = Math.max(4, bdp)
  const c = 0.4
  const k = Math.cbrt(Math.max(0.001, wmax - 1) / c)
  const raw = c * (t - k) ** 3 + wmax
  const cwnd = Math.max(1, raw)
  return { cwnd, queue: Math.max(0, cwnd - bdp) }
}

function bbrWindow(timeMs: number, bdp: number): { cwnd: number; queue: number } {
  const rise = Math.min(1, timeMs / 2500)
  const cwnd = 1 + (Math.max(1, bdp) - 1) * rise
  return { cwnd, queue: timeMs < 2500 ? Math.max(0, cwnd - bdp * 0.9) * 0.15 : 0.4 }
}

export function compareDuration(): number {
  return DURATION
}

export function compareScene(params: CompareParams, timeMs: number): CompareScene {
  const bdp = bdpPackets(params)
  const points: SeriesPoint[] = []
  const lastT = Math.max(0, Math.min(DURATION, timeMs))
  for (let t = 0; t <= lastT; t += 250) {
    const round = Math.floor(t / Math.max(200, params.rttMs * 4))
    const reno = renoWindow(round, bdp)
    const cubic = cubicWindow(t, bdp)
    const bbr = bbrWindow(t, bdp)
    points.push({
      t,
      reno: reno.cwnd,
      cubic: cubic.cwnd,
      bbr: bbr.cwnd,
      renoQueue: reno.queue,
      cubicQueue: cubic.queue,
      bbrQueue: bbr.queue,
    })
  }
  if (points.at(-1)?.t !== lastT) {
    const roundNow = Math.floor(lastT / Math.max(200, params.rttMs * 4))
    const renoNow = renoWindow(roundNow, bdp)
    const cubicNow = cubicWindow(lastT, bdp)
    const bbrNow = bbrWindow(lastT, bdp)
    points.push({
      t: lastT,
      reno: renoNow.cwnd,
      cubic: cubicNow.cwnd,
      bbr: bbrNow.cwnd,
      renoQueue: renoNow.queue,
      cubicQueue: cubicNow.queue,
      bbrQueue: bbrNow.queue,
    })
  }
  const round = Math.floor(timeMs / Math.max(200, params.rttMs * 4))
  const reno = renoWindow(round, bdp)
  const cubic = cubicWindow(timeMs, bdp)
  const bbr = bbrWindow(timeMs, bdp)
  let stateId = 'l10-compare-start'
  let caption = `三条曲线都从窗口 1 开始。瓶颈带宽 ${params.bandwidthMbps} Mb/s，时延 ${params.rttMs} ms，BDP 约 ${bdp} 段。`
  if (timeMs >= 2000) {
    stateId = 'l10-compare-mid'
    caption = `Reno 窗口 ${reno.cwnd.toFixed(1)}，CUBIC ${cubic.cwnd.toFixed(1)}，BBR 目标靠近 BDP ${bdp}。`
  }
  if (timeMs >= 7000) {
    stateId = 'l10-compare-late'
    caption = `BBR 让队列保持较低；基于丢包的 Reno 会把队列填得更高。当前 Reno 队列 ${reno.queue.toFixed(1)}，BBR 队列 ${bbr.queue.toFixed(1)}。`
  }
  const events = [
    { id: 'c0', text: `按当前带宽和时延，BDP 约为 ${bdp} 个报文段。` },
    { id: 'c1', text: 'Reno 在拥塞避免阶段每个 RTT 大约增加 1 段，大 BDP 时爬升较慢。' },
    { id: 'c2', text: 'CUBIC 的窗口取决于距上次调整的时间，减轻 RTT 不公平。' },
    { id: 'c3', text: 'BBR 的目标是工作在 BDP 附近，而不是把缓冲填到丢包。算法过程了解即可。' },
  ].filter((_, index) => timeMs >= index * 1800)
  return {
    durationMs: DURATION,
    stateId,
    caption,
    bdp,
    reno: reno.cwnd,
    cubic: cubic.cwnd,
    bbr: bbr.cwnd,
    renoQueue: reno.queue,
    bbrQueue: bbr.queue,
    points,
    cursorT: timeMs,
    events,
  }
}
