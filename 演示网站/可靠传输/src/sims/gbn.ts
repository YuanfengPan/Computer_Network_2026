import { host, scene, seqStrip } from '@/engine/helpers'
import type { Scene, Simulator, StepResult } from '@/engine/types'
import { scriptedSim } from './scripted'

export function createGbnSim(windowSize: number, loseSeq: number | null): Simulator {
  const n = windowSize
  const total = 6
  let sendBase = 0
  let nextSeq = 0
  let expected = 0
  let lastAck = -1
  let lostOnce = false
  const acked = new Set<number>()
  const queue: number[] = []

  const paint = (value: number) => {
    if (acked.has(value) || value < sendBase) return 'acked' as const
    if (value >= sendBase && value < nextSeq) return 'sent' as const
    if (value >= sendBase && value < sendBase + n && value < total) return 'window' as const
    return 'idle' as const
  }

  const snap = (caption: string): Scene =>
    scene(
      caption,
      '流水线信道 · 回退 N',
      host('发送方', `GBN  N=${n}`, nextSeq === sendBase ? '窗口空闲' : '等待累积确认', [
        `send_base = ${sendBase}`,
        `nextseqnum = ${nextSeq}`,
        `未确认 ${Math.max(0, nextSeq - sendBase)} 个`,
        '一个计时器对准最早未确认分组',
      ]),
      host('接收方', '只收按序分组', '等待期望序号', [
        `expected = ${expected}`,
        lastAck >= 0 ? `最近 ACK ${lastAck}` : '尚未确认',
        '失序分组丢弃，不缓存',
      ]),
      { seq: seqStrip(total, paint) },
    )

  const steps: StepResult[] = []
  const initial = snap('回退 N：窗口为 N，接收方不缓存失序分组。可先选择丢失哪一个分组。')

  const sendAvailable = (why: string) => {
    const launching: number[] = []
    while (nextSeq < sendBase + n && nextSeq < total) {
      launching.push(nextSeq)
      queue.push(nextSeq)
      nextSeq += 1
    }
    if (!launching.length) return
    steps.push({
      caption: `${why}发送 ${launching.map((v) => `pkt${v}`).join('、')}。窗口内最多 ${n} 个未确认分组。`,
      durationMs: 1400,
      flights: launching.map((seq, index) => ({
        id: `gbn-d-${seq}-${steps.length}`,
        label: `pkt${seq}`,
        kind: 'data' as const,
        from: 'sender' as const,
        stagger: index * 0.12,
        lost: loseSeq === seq && !lostOnce,
      })),
      log: `发送方发出 ${launching.join(', ')}。`,
      sceneAfter: snap(`已发出至 pkt${nextSeq - 1}`),
    })
  }

  sendAvailable('窗口允许连续')

  while ((queue.length > 0 || expected < total) && steps.length < 80) {
    if (queue.length === 0) {
      if (loseSeq !== null && expected === loseSeq && lostOnce) {
        steps.push({
          caption: `最早未确认的 pkt${loseSeq} 超时。GBN 重传所有已发送但未确认的分组。`,
          durationMs: 900,
          flights: [],
          log: `pkt${loseSeq} 超时，回退重传。`,
          sceneAfter: snap('超时，准备回退 N 步'),
        })
        nextSeq = sendBase
        sendAvailable('超时后回退')
        continue
      }
      sendAvailable('继续发送')
      if (queue.length === 0) break
    }

    const seq = queue.shift()
    if (seq === undefined) break

    if (loseSeq === seq && !lostOnce) {
      lostOnce = true
      steps.push({
        caption: `pkt${seq} 丢失。后续分组即使到达，GBN 接收方也会丢弃。`,
        durationMs: 800,
        flights: [],
        log: `pkt${seq} 丢失。`,
        sceneAfter: snap(`等待中：pkt${seq} 未到达`),
      })
      continue
    }

    if (seq === expected) {
      expected += 1
      lastAck = seq
      steps.push({
        caption: `按序收到 pkt${seq}，交付上层并发送累积确认 ACK ${seq}。`,
        durationMs: 1100,
        flights: [{ id: `gbn-a-${seq}-${steps.length}`, label: `ACK ${seq}`, kind: 'ack', from: 'receiver' }],
        log: `接收方接受 pkt${seq}，ACK ${seq}。`,
        sceneAfter: snap(`接收方期望 ${expected}`),
      })
      sendBase = seq + 1
      acked.add(seq)
      steps.push({
        caption: `发送方收到 ACK ${seq}，send_base 前移到 ${sendBase}。`,
        durationMs: 700,
        flights: [],
        log: `累积确认 ACK ${seq}，窗口滑动。`,
        sceneAfter: snap(`窗口滑动到 ${sendBase}`),
      })
      sendAvailable('窗口滑动后继续')
    } else if (seq > expected) {
      steps.push({
        caption: `收到失序 pkt${seq}，丢弃并重发 ACK ${Math.max(lastAck, 0)}。`,
        durationMs: 1100,
        flights: [
          {
            id: `gbn-dup-${seq}-${steps.length}`,
            label: `ACK ${Math.max(lastAck, 0)}`,
            kind: 'ack',
            from: 'receiver',
          },
        ],
        log: `GBN 丢弃失序 pkt${seq}，重复 ACK ${Math.max(lastAck, 0)}。`,
        sceneAfter: snap('失序分组未缓存'),
      })
    }
  }

  steps.push({
    caption: '全部分组按序交付。GBN 用累积确认和回退重传换取接收方简单。',
    durationMs: 600,
    flights: [],
    log: 'GBN 演示结束。',
    sceneAfter: snap('传输完成'),
  })

  return scriptedSim(initial, steps)
}
