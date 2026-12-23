export const SWITCH_DURATION_MS = 12000

export type SwitchMode = 'packet' | 'circuit' | 'both'

export interface SwitchParams {
  lengthBits: number
  rateMbps: number
  hops: number
  propMs: number
  congested: boolean
  mode: SwitchMode
}

export interface PacketView {
  id: string
  label: string
  x: number
  y: number
  visible: boolean
  dropped: boolean
  stored: boolean
}

export interface CircuitBit {
  id: string
  x: number
  y: number
  label: string
}

export interface SwitchFrame {
  simMs: number
  totalSimMs: number
  transMs: number
  propMs: number
  queueMs: number
  procMs: number
  caption: string
  stateId: string
  packetViews: PacketView[]
  circuitBits: CircuitBit[]
  circuitReady: boolean
  queueLength: number
  droppedCount: number
  nodeLabels: string[]
}

export const DEFAULT_SWITCH_PARAMS: SwitchParams = {
  lengthBits: 10000,
  rateMbps: 100,
  hops: 2,
  propMs: 1,
  congested: false,
  mode: 'both',
}

export function transDelayMs(params: SwitchParams): number {
  return (params.lengthBits / (params.rateMbps * 1_000_000)) * 1000
}

export function packetTotalMs(params: SwitchParams): number {
  const trans = transDelayMs(params)
  const proc = 0.2
  const hops = Math.max(1, params.hops)
  const base = hops * (trans + params.propMs) + Math.max(0, hops - 1) * proc
  return params.congested ? base + trans * 4 : base
}

export function circuitTotalMs(params: SwitchParams): number {
  const setup = 1.5 * Math.max(1, params.hops)
  return setup + transDelayMs(params) + params.hops * params.propMs
}

function nodeXs(hops: number): number[] {
  const count = Math.max(1, hops) + 1
  const left = 50
  const right = 670
  return Array.from({ length: count }, (_, index) => left + ((right - left) * index) / (count - 1 || 1))
}

function nodeLabels(hops: number): string[] {
  const labels = ['主机A']
  for (let i = 1; i < hops; i += 1) labels.push(`路由器${i}`)
  labels.push('主机B')
  if (hops === 1) return ['主机A', '主机B']
  return labels
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * Math.min(1, Math.max(0, t))
}

export function switchingFrame(timeMs: number, params: SwitchParams): SwitchFrame {
  const hops = Math.min(4, Math.max(1, params.hops))
  const normalized = { ...params, hops }
  const trans = transDelayMs(normalized)
  const proc = 0.2
  const packetTotal = packetTotalMs(normalized)
  const circuitTotal = circuitTotalMs(normalized)
  const totalSimMs =
    params.mode === 'circuit'
      ? circuitTotal
      : params.mode === 'both' && !params.congested
        ? Math.max(packetTotal, circuitTotal)
        : packetTotal
  const simMs = (Math.min(SWITCH_DURATION_MS, Math.max(0, timeMs)) / SWITCH_DURATION_MS) * totalSimMs
  const xs = nodeXs(hops)
  const labels = nodeLabels(hops)
  let stateId = 'sf-running'
  let caption = '播放后，分组或比特会沿路径移动。仿真时钟随画面连续前进。'
  const packetViews: PacketView[] = []
  let queueLength = 0
  let droppedCount = 0
  let queueMs = 0

  if (!params.congested) {
    let cursor = 0
    let x = xs[0]
    let stored = false
    for (let hop = 0; hop < hops; hop += 1) {
      const start = cursor
      const transmitEnd = start + trans
      const propEnd = transmitEnd + params.propMs
      const dwellEnd = hop < hops - 1 ? propEnd + proc : propEnd
      if (simMs < transmitEnd) {
        const t = trans === 0 ? 1 : (simMs - start) / trans
        x = lerp(xs[hop], xs[hop] + 28, t)
        stored = false
        caption = `存储转发：主机或路由器正在把分组发送到第 ${hop + 1} 段链路。发送时延 L/R = ${trans.toFixed(3)} ms。`
        break
      }
      if (simMs < propEnd) {
        const t = params.propMs === 0 ? 1 : (simMs - transmitEnd) / params.propMs
        x = lerp(xs[hop] + 28, xs[hop + 1] - 10, t)
        caption = `分组在第 ${hop + 1} 段链路上传播。传播时延 ${params.propMs.toFixed(2)} ms。`
        break
      }
      if (simMs < dwellEnd) {
        x = xs[hop + 1]
        stored = true
        if (hop === 0) stateId = 'sf-storing'
        caption = `路由器已收齐整个分组，处理并准备向下一跳转发。存储转发要求收齐后才能发送。`
        break
      }
      cursor = dwellEnd
      x = xs[hop + 1]
      if (hop === hops - 1) {
        caption = `分组到达主机B。本场景总时延约 ${packetTotal.toFixed(3)} ms，含各跳传输、传播和处理。`
        stateId = 'sf-delivered'
      }
    }
    packetViews.push({
      id: 'p1',
      label: 'P1',
      x,
      y: 150,
      visible: true,
      dropped: false,
      stored,
    })
  } else {
    const service = Math.max(trans, 0.05)
    const gap = service * 0.25
    const capacity = 2
    const arrivals = [0, 1, 2, 3, 4, 5, 6].map((index) => index * gap)
    const starts: Array<number | null> = arrivals.map(() => null)
    const dropped: boolean[] = arrivals.map(() => false)
    const waiting: number[] = []
    let freeAt = 0

    const drainUntil = (until: number) => {
      while (waiting.length > 0 && freeAt <= until) {
        const next = waiting.shift()
        if (next === undefined) break
        starts[next] = freeAt
        freeAt += service
      }
    }

    arrivals.forEach((arrive, index) => {
      if (arrive > simMs) return
      drainUntil(arrive)
      if (arrive >= freeAt && waiting.length === 0) {
        starts[index] = arrive
        freeAt = arrive + service
      } else if (waiting.length < capacity) {
        waiting.push(index)
      } else {
        dropped[index] = true
      }
    })
    drainUntil(simMs)

    let flyingSlot = 0
    let arrivedSlot = 0
    arrivals.forEach((arrive, index) => {
      if (simMs < arrive) return
      if (dropped[index]) {
        const dropSlot = droppedCount
        droppedCount += 1
        packetViews.push({
          id: `q${index + 1}`,
          label: `P${index + 1} 丢弃`,
          x: 470,
          y: 292 + dropSlot * 30,
          visible: true,
          dropped: true,
          stored: false,
        })
        return
      }
      const start = starts[index]
      if (start === null) {
        const slot = waiting.indexOf(index)
        queueLength += 1
        packetViews.push({
          id: `q${index + 1}`,
          label: `P${index + 1}`,
          x: 16,
          y: 292 + Math.max(0, slot) * 30,
          visible: true,
          dropped: false,
          stored: true,
        })
        return
      }
      if (simMs < start + service) {
        const t = (simMs - start) / service
        const lane = flyingSlot
        flyingSlot += 1
        packetViews.push({
          id: `q${index + 1}`,
          label: `P${index + 1}`,
          x: lerp(xs[0] + 8, xs[Math.min(1, xs.length - 1)] - 20, t),
          y: 186 + lane * 26,
          visible: true,
          dropped: false,
          stored: false,
        })
        return
      }
      const lane = arrivedSlot
      arrivedSlot += 1
      packetViews.push({
        id: `q${index + 1}`,
        label: `P${index + 1}`,
        x: xs[Math.min(1, xs.length - 1)] + 36,
        y: 186 + lane * 26,
        visible: true,
        dropped: false,
        stored: true,
      })
    })

    queueMs = queueLength * service
    if (droppedCount > 0) {
      stateId = 'sf-queue-drop'
      caption = `到达速率超过链路速率：队列已满，后续分组被丢弃。当前队列长度 ${queueLength}，已丢弃 ${droppedCount} 个。`
    } else {
      caption = `瞬时拥塞：分组在输出队列中等待。排队时延随队列长度变化，当前约 ${queueMs.toFixed(3)} ms。`
      stateId = queueLength > 0 ? 'sf-queueing' : 'sf-running'
    }
  }

  const setup = 1.5 * hops
  const circuitReady = simMs >= setup
  const circuitY = params.mode === 'both' ? 318 : 150
  const circuitBits: CircuitBit[] = []
  if (params.mode !== 'packet') {
    if (!circuitReady) {
      const t = setup === 0 ? 1 : simMs / setup
      circuitBits.push({
        id: 'setup',
        x: lerp(xs[0] + 36, xs[xs.length - 1] - 36, t),
        y: circuitY,
        label: '建立',
      })
      if (params.mode === 'circuit') {
        caption = `电路交换：先建立连接并预留带宽。建立过程计时 ${simMs.toFixed(3)} / ${setup.toFixed(3)} ms。`
        stateId = 'circuit-setup'
      }
    } else {
      const stream = simMs - setup
      const travel = Math.max(0.001, hops * params.propMs + trans)
      let flying = 0
      let arrived = 0
      for (let i = 0; i < 6; i += 1) {
        const local = stream - i * Math.max(0.15, travel / 6)
        if (local < 0) continue
        const t = Math.min(1, local / travel)
        const arrivedNow = t >= 1 || simMs + 1e-6 >= circuitTotal
        if (!arrivedNow) {
          circuitBits.push({
            id: `bit-${i}`,
            x: lerp(xs[0] + 36, xs[xs.length - 1] - 36, t),
            y: circuitY,
            label: flying === 0 ? '比特' : '',
          })
          flying += 1
        } else {
          circuitBits.push({
            id: `bit-${i}`,
            x: 80 + arrived * 28,
            y: circuitY + 52,
            label: arrived === 0 ? '已到达' : '',
          })
          arrived += 1
        }
      }
      if (params.mode === 'circuit') {
        caption = '电路交换连接建立后，比特流连续传送，中间节点不再按存储转发收齐整个分组。'
        stateId = stream >= hops * params.propMs + trans ? 'circuit-done' : 'circuit-flow'
      }
    }
  }

  if (params.mode === 'both' && !params.congested) {
    const circuitNote = !circuitReady
      ? '下方电路交换仍在建立连接并预留资源。'
      : simMs + 1e-6 >= circuitTotal
        ? '下方电路交换已完成建立，比特已连续到达主机B。'
        : '下方电路交换连接已建立，比特正在连续传送。'
    caption = `${caption} ${circuitNote}`
  }

  return {
    simMs,
    totalSimMs,
    transMs: trans,
    propMs: params.propMs,
    queueMs,
    procMs: proc,
    caption,
    stateId,
    packetViews,
    circuitBits,
    circuitReady,
    queueLength,
    droppedCount,
    nodeLabels: labels,
  }
}

export function nodePositions(hops: number): number[] {
  return nodeXs(Math.min(4, Math.max(1, hops)))
}
