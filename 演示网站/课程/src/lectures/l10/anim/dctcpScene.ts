export interface DctcpParams {
  thresholdK: number
  classicTcp: boolean
}

export interface DctcpPacket {
  id: string
  label: string
  x: number
  marked: boolean
  visible: boolean
}

export interface DctcpScene {
  durationMs: number
  stateId: string
  caption: string
  queue: number
  cwnd: number
  marking: boolean
  packets: DctcpPacket[]
  events: { id: string; text: string }[]
}

const DURATION = 9000

export function dctcpDuration(): number {
  return DURATION
}

export function dctcpScene(params: DctcpParams, timeMs: number): DctcpScene {
  const k = params.thresholdK
  let queue = Math.min(40, timeMs / 120)
  let cwnd = 16
  let marking = false
  let stateId = 'l10-dctcp-rise'
  let caption = `队列正在增长。交换机阈值 K=${k}。`
  if (params.classicTcp) {
    if (queue >= 32) {
      queue = 18 + ((timeMs / 400) % 10)
      cwnd = 8
      stateId = 'l10-dctcp-classic-drop'
      caption = '传统 TCP 等到丢包才把窗口减半，队列更高且波动更大。'
    }
  } else if (queue > k) {
    marking = true
    const over = timeMs - k * 120
    cwnd = Math.max(6, 16 * (1 - Math.min(0.6, over / 8000)))
    queue = Math.max(k - 1, k + 4 - over / 400)
    stateId = over > 800 ? 'l10-dctcp-marked' : 'l10-dctcp-cross'
    caption = marking
      ? `队列超过 K=${k}，交换机打上 ECN 标记，发送端按拥塞程度减小窗口。`
      : caption
  }
  if (!params.classicTcp && timeMs > 6500) {
    stateId = 'l10-dctcp-stable'
    caption = 'DCTCP 把队列稳定在较低水平，给突发流量留出缓冲。'
    queue = Math.max(2, k - 2)
  }

  const packets: DctcpPacket[] = [0, 1, 2].map((index) => {
    const start = 400 + index * 700
    const local = timeMs - start
    const visible = local >= 0 && local <= 1600
    const x = 180 + Math.min(1, Math.max(0, local / 1400)) * 340
    return {
      id: `p${index}-${Math.floor(timeMs / 1800)}`,
      label: marking && !params.classicTcp ? `段 ${index + 1} ECN` : `段 ${index + 1}`,
      x,
      marked: marking && !params.classicTcp,
      visible,
    }
  })

  const events = [
    { id: 'd0', text: '发送端按当前窗口发出报文。' },
    { id: 'd1', text: `队列长度随到达速率上升。` },
    {
      id: 'd2',
      text: params.classicTcp ? '队列继续增长直到丢包。' : `队列超过 K=${k} 后，交换机设置 ECN 标记。`,
    },
    {
      id: 'd3',
      text: params.classicTcp
        ? '传统 TCP 在丢包后减半窗口。'
        : '接收端在标记出现时立即 ACK；发送端减小窗口。发送端公式了解即可。',
    },
  ].filter((_, index) => timeMs >= [0, 800, k * 120, k * 120 + 600][index])

  return { durationMs: DURATION, stateId, caption, queue, cwnd, marking, packets, events }
}
