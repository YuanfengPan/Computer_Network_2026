export const ENCAP_DURATION_MS = 12000

export type EncapPhase =
  | 'app'
  | 'transport'
  | 'network'
  | 'link'
  | 'to-switch'
  | 'switch'
  | 'to-router'
  | 'router'
  | 'to-host'
  | 'decap'
  | 'done'

export interface EncapFrame {
  phase: EncapPhase
  caption: string
  stateId: string
  headers: string[]
  payload: string
  packetX: number
  packetY: number
  hostA: string
  switchLabel: string
  routerLabel: string
  hostB: string
  timerMs: number
}

function phaseAt(timeMs: number, withRouter: boolean): EncapPhase {
  if (timeMs < 1000) return 'app'
  if (timeMs < 2200) return 'transport'
  if (timeMs < 3400) return 'network'
  if (timeMs < 4600) return 'link'
  if (timeMs < 6200) return 'to-switch'
  if (timeMs < 7400) return 'switch'
  if (!withRouter) {
    if (timeMs < 9200) return 'to-host'
    if (timeMs < 11000) return 'decap'
    return 'done'
  }
  if (timeMs < 8600) return 'to-router'
  if (timeMs < 10000) return 'router'
  if (timeMs < 11000) return 'to-host'
  if (timeMs < 11800) return 'decap'
  return 'done'
}

export function encapStateId(timeMs: number, withRouter: boolean): string {
  const phase = phaseAt(timeMs, withRouter)
  if (phase === 'link' || phase === 'to-switch') return 'encap-headers-added'
  if (phase === 'router') return 'encap-router-open'
  if (phase === 'done') return 'encap-done'
  return `encap-${phase}`
}

export function encapFrame(timeMs: number, withRouter: boolean): EncapFrame {
  const phase = phaseAt(timeMs, withRouter)
  const headers: string[] = []
  let payload = 'hello'
  let packetX = 70
  let hostA = '应用数据 hello'
  let switchLabel = '等待帧'
  let routerLabel = withRouter ? '等待分组' : '本场景无路由器'
  let hostB = '尚未收到'
  let caption = '发送端从应用数据开始，尚未加首部。'

  if (phase !== 'app') {
    headers.unshift('Ht')
    hostA = '已加传输层首部 Ht'
  }
  if (['network', 'link', 'to-switch', 'switch', 'to-router', 'router', 'to-host', 'decap', 'done'].includes(phase)) {
    headers.unshift('Hn')
    hostA = '已加网络层首部 Hn'
  }
  if (['link', 'to-switch', 'switch', 'to-router', 'router', 'to-host'].includes(phase)) {
    headers.unshift('Hl')
    hostA = '已加链路层首部 Hl，准备发送'
    caption = '发送端层层封装：hello 外依次加上 Ht、Hn、Hl。'
  }

  if (phase === 'app') caption = '应用层交出数据 hello。'
  if (phase === 'transport') caption = '传输层加上首部 Ht，数据成为载荷。'
  if (phase === 'network') caption = '网络层加上首部 Hn。'
  if (phase === 'to-switch') {
    const t = (timeMs - 4600) / 1600
    packetX = 70 + t * 150
    caption = '完整帧沿链路移向交换机。'
  }
  if (phase === 'switch') {
    packetX = 230
    switchLabel = '只处理到链路层：查看 Hl 后转发'
    caption = '传统交换机实现物理层与链路层，不打开网络层首部。'
  }
  if (phase === 'to-router') {
    const t = (timeMs - 7400) / 1200
    packetX = 230 + t * 160
    caption = '帧离开交换机，前往路由器。'
  }
  if (phase === 'router') {
    packetX = 400
    headers.splice(0, headers.length, 'Hn', 'Ht')
    routerLabel = '解到网络层，查看 Hn 后重新封装'
    caption = '路由器实现到网络层：去掉旧的链路层首部，按目的地址转发，再为下一段链路加上新的 Hl。'
  }
  if (phase === 'to-host') {
    const start = withRouter ? 10000 : 7400
    const span = withRouter ? 1000 : 1800
    const from = withRouter ? 400 : 230
    const t = (timeMs - start) / span
    packetX = from + t * (620 - from)
    if (withRouter) headers.splice(0, headers.length, 'Hl', 'Hn', 'Ht')
    caption = '帧移向主机 B。'
  }
  if (phase === 'decap' || phase === 'done') {
    packetX = 620
    headers.splice(0, headers.length)
    hostB = phase === 'done' ? '交付 hello' : '正在层层解封装'
    caption = phase === 'done' ? '接收端层层解封装，把 hello 交给应用。' : '主机 B 去掉 Hl、Hn、Ht。'
    payload = 'hello'
  }

  return {
    phase,
    caption,
    stateId: encapStateId(timeMs, withRouter),
    headers,
    payload,
    packetX,
    packetY: 168,
    hostA,
    switchLabel,
    routerLabel,
    hostB,
    timerMs: timeMs,
  }
}
