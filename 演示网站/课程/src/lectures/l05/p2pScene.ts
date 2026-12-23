export type P2pMode = 'dist' | 'bt' | 'chord' | 'vod'

export interface Moving {
  id: string
  label: string
  x: number
  y: number
}

function clamp01(value: number) {
  return Math.min(1, Math.max(0, value))
}

function move(
  timeMs: number,
  t0: number,
  t1: number,
  from: { x: number; y: number },
  to: { x: number; y: number },
): { x: number; y: number } | null {
  if (timeMs < t0 || timeMs >= t1) return null
  const t = clamp01((timeMs - t0) / Math.max(1, t1 - t0))
  return { x: from.x + (to.x - from.x) * t, y: from.y + (to.y - from.y) * t }
}

export function distributionTimes(n: number) {
  const F = 1000
  const us = 10
  const dmin = 10
  const ui = 1
  const cs = Math.max((n * F) / us, F / dmin)
  const p2p = Math.max(F / us, F / dmin, (n * F) / (us + n * ui))
  return { F, us, dmin, ui, cs, p2p }
}

export interface DistScene {
  durationMs: number
  caption: string
  stateId: string
  csProgress: number
  p2pProgress: number
  packets: Moving[]
  events: { id: string; text: string; at: number }[]
  n: number
  csBound: number
  p2pBound: number
}

export function buildDistScene(n: number, timeMs: number): DistScene {
  const times = distributionTimes(n)
  const durationMs = 6000
  const csProgress = clamp01(timeMs / durationMs) * Math.min(1, times.p2p / times.cs + 0.15)
  const p2pProgress = clamp01(timeMs / (durationMs * (times.p2p / Math.max(times.cs, times.p2p))))
  const packets: Moving[] = []
  const serverSend = move(timeMs, 200, 1400, { x: 80, y: 90 }, { x: 220, y: 90 })
  if (serverSend) packets.push({ id: 'cs-up', label: 'C/S 上传', ...serverSend })
  const p2pSend = move(timeMs, 200, 1200, { x: 80, y: 210 }, { x: 220, y: 210 })
  if (p2pSend) packets.push({ id: 'p2p-up', label: '服务器上传 1 次', ...p2pSend })
  if (n >= 2) {
    const peer = move(timeMs, 1600, 2800, { x: 260, y: 210 }, { x: 420, y: 250 })
    if (peer) packets.push({ id: 'peer', label: '结点互传', ...peer })
  }
  const done = timeMs >= durationMs
  return {
    durationMs,
    caption: done
      ? `N=${n} 时，C/S 下界 ${times.cs.toFixed(0)} 秒，P2P 下界 ${times.p2p.toFixed(1)} 秒。结点数增大后，P2P 增长慢于 C/S 的线性增长。`
      : '左边是客户/服务器分发，右边是 P2P：服务器至少上传一次，结点之间也可以互传。',
    stateId: timeMs >= 1600 && timeMs < 2800 && n >= 2 ? 'l05-p2p-peer-upload' : done ? 'l05-dist-done' : 'l05-dist-running',
    csProgress: Math.min(1, csProgress),
    p2pProgress: Math.min(1, p2pProgress),
    packets,
    events: [
      { id: 'start', text: `开始向 ${n} 个结点分发文件`, at: 0 },
      { id: 'cs', text: 'C/S 中服务器要按结点逐个上传', at: 200 },
      { id: 'share', text: 'P2P 结点获得数据后开始向其他结点上传', at: 1600 },
    ].filter((event) => timeMs >= event.at),
    n,
    csBound: times.cs,
    p2pBound: times.p2p,
  }
}

const inventories: Record<string, number[]> = {
  Alice: [1, 2],
  Bob: [1, 2, 3, 4],
  Cara: [1, 3],
  Drew: [2, 4],
}

export interface BtScene {
  durationMs: number
  caption: string
  stateId: string
  rarest: number
  inventories: Record<string, number[]>
  packets: Moving[]
  events: { id: string; text: string; at: number }[]
  unchoke: string
}

export function buildBtScene(timeMs: number, preferRare: boolean): BtScene {
  const counts = [1, 2, 3, 4].map((chunk) => ({
    chunk,
    holders: Object.values(inventories).filter((list) => list.includes(chunk)).length,
  }))
  const rarest = counts.reduce((best, item) => (item.holders < best.holders ? item : best)).chunk
  const target = preferRare ? rarest : 1
  const packets: Moving[] = []
  const ask = move(timeMs, 400, 1100, { x: 120, y: 80 }, { x: 400, y: 80 })
  if (ask) packets.push({ id: 'ask', label: `请求块 ${target}`, ...ask })
  const data = move(timeMs, 1400, 2200, { x: 400, y: 120 }, { x: 120, y: 120 })
  if (data) packets.push({ id: 'data', label: `块 ${target}`, ...data })
  const durationMs = 2800
  const nextInv = { ...inventories, Alice: timeMs >= 2200 ? [...inventories.Alice, target] : inventories.Alice }
  return {
    durationMs,
    caption: preferRare
      ? timeMs >= durationMs
        ? `稀缺块优先：块 ${rarest} 的持有者最少，Alice 先下载它。`
        : 'Alice 比较各块的持有人数，优先请求最稀缺的块。'
      : '已关闭稀缺优先：Alice 改请求块 1，即使它并不稀缺。控件改变了后续下载对象。',
    stateId:
      timeMs >= 400 && timeMs < 1100
        ? preferRare
          ? 'l05-bt-rarest-request'
          : 'l05-bt-common-request'
        : timeMs >= durationMs
          ? 'l05-bt-done'
          : 'l05-bt-running',
    rarest,
    inventories: nextInv,
    packets,
    events: [
      { id: 'list', text: 'peers 交换块清单', at: 0 },
      { id: 'rare', text: preferRare ? `选择稀缺块 ${rarest}` : '未按稀缺程度选择，改下块 1', at: 400 },
      { id: 'got', text: `Alice 收到块 ${target}`, at: 2200 },
    ].filter((event) => timeMs >= event.at),
    unchoke: timeMs < 1800 ? '按上传速度选择伙伴' : '乐观解除阻塞一名 peer',
  }
}

const chordNodes = [0, 1, 3]

export function successor(key: number): number {
  const found = chordNodes.find((node) => node >= key)
  return found ?? chordNodes[0]
}

export interface ChordScene {
  durationMs: number
  caption: string
  stateId: string
  key: number
  owner: number
  tokenAngle: number
  hopLabel: string
  events: { id: string; text: string; at: number }[]
}

export function buildChordScene(key: number, timeMs: number): ChordScene {
  const owner = successor(key)
  const durationMs = 3600
  const startAngle = -90
  const ownerAngle = (owner / 8) * 360 - 90
  const travel = timeMs < 800 ? 0 : clamp01((timeMs - 800) / 2200)
  const tokenAngle = startAngle + travel * (((ownerAngle - startAngle + 360) % 360) || 360)
  return {
    durationMs,
    caption:
      timeMs >= durationMs
        ? `关键字 ${key} 由顺时针方向的下一个结点 ${owner} 负责。查找失败时继续沿顺时针询问。`
        : `在 Chord 环上查找关键字 ${key}，查询标记沿顺时针移动。`,
    stateId: timeMs >= 800 && timeMs < 3000 ? 'l05-chord-lookup' : timeMs >= durationMs ? 'l05-chord-done' : 'l05-chord-start',
    key,
    owner,
    tokenAngle,
    hopLabel: timeMs < 800 ? '从结点 0 出发' : timeMs < 3000 ? '顺时针查找' : `到达结点 ${owner}`,
    events: [
      { id: 'hash', text: `关键字 ${key} 落在环上`, at: 0 },
      { id: 'walk', text: '沿顺时针走向后继结点', at: 800 },
      { id: 'hit', text: `结点 ${owner} 负责该关键字`, at: 3000 },
    ].filter((event) => timeMs >= event.at),
  }
}

export interface VodScene {
  durationMs: number
  caption: string
  stateId: string
  buffer: number
  playing: boolean
  stalled: boolean
  packets: Moving[]
  events: { id: string; text: string; at: number }[]
  low: number
  high: number
}

export function buildVodScene(timeMs: number, jitter: boolean): VodScene {
  const durationMs = 8000
  const low = 0.25
  const high = 0.75
  let buffer = 0.15
  let stalled = false
  const step = 50
  for (let t = 0; t <= timeMs; t += step) {
    const late = jitter && t > 2200 && t < 6200
    let arrive = late ? 0 : 0.014
    if (!late && buffer > high) arrive = 0.006
    const play = t > 800 && buffer > 0.001 ? 0.01 : 0
    buffer = Math.min(1, Math.max(0, buffer + arrive - play))
    stalled = t > 800 && buffer <= 0.001
  }
  const packets: Moving[] = []
  const period = jitter && timeMs > 2500 && timeMs < 5200 ? 900 : 400
  const phase = timeMs % period
  if (phase < period * 0.7) {
    const local = phase / (period * 0.7)
    packets.push({
      id: 'media',
      label: '媒体分组',
      x: 80 + local * 280,
      y: 70,
    })
  }
  return {
    durationMs,
    caption: stalled
      ? '缓冲区低于低阈值并且播放耗尽，画面停顿。打开抖动后可以看到这次停顿。'
      : buffer < low
        ? '缓冲低于低阈值，需要加速传输。'
        : buffer > high
          ? '缓冲高于高阈值，可以减慢传输。'
          : '客户端播放本地缓冲区，而不是到达即播放。',
    stateId: stalled ? 'l05-vod-stall' : timeMs >= durationMs ? 'l05-vod-done' : 'l05-vod-running',
    buffer,
    playing: !stalled && timeMs > 600,
    stalled,
    packets,
    events: [
      { id: 'meta', text: '浏览器取得元文件后，播放器开始取媒体', at: 0 },
      { id: 'play', text: '缓冲达到可播放水平后开始播放', at: 600 },
      { id: 'stall', text: '抖动造成到达变慢，缓冲下降', at: jitter ? 2500 : 9000 },
    ].filter((event) => timeMs >= event.at),
    low,
    high,
  }
}
