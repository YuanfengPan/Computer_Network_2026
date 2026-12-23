import { host, scene } from '@/engine/helpers'
import type { Scene, Simulator, StepResult } from '@/engine/types'

export function createRdt10Sim(): Simulator {
  let sent = 0
  const total = 3

  const current = (): Scene =>
    scene(
      sent === 0 ? 'rdt 1.0 假设信道完美：不出错、不丢包。' : `已完成 ${sent} 次发送。`,
      '完美信道',
      host('发送方', 'rdt 1.0', sent < total ? '等待上层调用' : '发送结束', [
        'make_pkt(data)',
        'udt_send(packet)',
        `已发送 ${sent} 个分组`,
      ]),
      host('接收方', 'rdt 1.0', '等待下层数据', ['rdt_rcv(packet)', 'deliver_data(data)', `已交付 ${sent} 个分组`]),
      { note: '没有确认，也没有重传。这是乌托邦协议。' },
    )

  return {
    reset() {
      sent = 0
    },
    scene: current,
    done() {
      return sent >= total
    },
    next() {
      if (sent >= total) return null
      sent += 1
      const step: StepResult = {
        caption: `发送方取出数据，封装后直接交给信道。接收方解封装并交付上层。第 ${sent} 个分组。`,
        durationMs: 1200,
        flights: [{ id: `p${sent}`, label: `pkt${sent - 1}`, kind: 'data', from: 'sender' }],
        log: `rdt 1.0 发送并交付 pkt${sent - 1}，双方都不需要反馈。`,
        sceneAfter: current(),
      }
      return step
    },
  }
}
