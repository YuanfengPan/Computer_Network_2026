import { host, scene, seqStrip } from '@/engine/helpers'
import type { Scene, Simulator, StepResult } from '@/engine/types'
import { scriptedSim } from './scripted'

export function createSrSim(windowSize: number, loseSeq: number | null, loseAck: number | null): Simulator {
  const n = windowSize
  const total = 6
  let sendBase = 0
  let nextSeq = 0
  let rcvBase = 0
  let packetLost = false
  let ackLost = false
  const acked = new Set<number>()
  const buffered = new Set<number>()
  const received = new Set<number>()

  const paint = (value: number) => {
    if (buffered.has(value)) return 'buffer' as const
    if (acked.has(value) || value < sendBase) return 'acked' as const
    if (value >= sendBase && value < sendBase + n && value < total) return 'window' as const
    if (value >= sendBase && value < nextSeq) return 'sent' as const
    return 'idle' as const
  }

  const snap = (caption: string): Scene =>
    scene(
      caption,
      '流水线信道 · 选择重传',
      host('发送方', `SR  N=${n}`, '逐分组确认', [
        `send_base = ${sendBase}`,
        `nextseqnum = ${nextSeq}`,
        `已单独确认 ${acked.size} 个`,
        '超时只重传该分组',
      ]),
      host('接收方', '缓存失序分组', '维护接收窗口', [
        `rcv_base = ${rcvBase}`,
        buffered.size ? `缓存 ${[...buffered].sort((a, b) => a - b).join(',')}` : '缓存为空',
        '每个正确分组单独 ACK',
      ]),
      { seq: seqStrip(total, paint) },
    )

  const steps: StepResult[] = []
  const initial = snap('选择重传：每个分组单独确认，接收方缓存失序分组。')

  const push = (caption: string, log: string, flights: StepResult['flights'], durationMs = 1100) => {
    steps.push({ caption, durationMs, flights, log, sceneAfter: snap(caption) })
  }

  const launch = (why: string) => {
    const launching: number[] = []
    while (nextSeq < sendBase + n && nextSeq < total) {
      launching.push(nextSeq)
      nextSeq += 1
    }
    if (!launching.length) return launching
    push(
      `${why}发送 ${launching.map((v) => `pkt${v}`).join('、')}。`,
      `SR 发送 ${launching.join(', ')}。`,
      launching.map((seq, index) => ({
        id: `sr-d-${seq}-${steps.length}`,
        label: `pkt${seq}`,
        kind: 'data' as const,
        from: 'sender' as const,
        stagger: index * 0.12,
        lost: loseSeq === seq && !packetLost,
      })),
      1400,
    )
    return launching
  }

  const receive = (seq: number) => {
    if (loseSeq === seq && !packetLost) {
      packetLost = true
      push(`pkt${seq} 丢失。选择重传只等待这一个分组，其他分组仍可被接收并缓存。`, `pkt${seq} 丢失。`, [], 800)
      return
    }
    if (received.has(seq) || seq < rcvBase) {
      push(
        `再次收到 pkt${seq}。若它落在 [rcv_base-N, rcv_base-1]，接收方仍发送 ACK ${seq}，以便发送窗口前进。`,
        `重复 pkt${seq}，重发 ACK ${seq}。`,
        [{ id: `sr-reack-${seq}-${steps.length}`, label: `ACK ${seq}`, kind: 'ack', from: 'receiver' }],
      )
      return
    }
    received.add(seq)
    if (seq === rcvBase) {
      rcvBase += 1
      while (buffered.has(rcvBase) || received.has(rcvBase)) {
        buffered.delete(rcvBase)
        rcvBase += 1
      }
      push(
        `按序收到 pkt${seq}，并交付已连续缓存的分组，当前 rcv_base=${rcvBase}。发送 ACK ${seq}。`,
        `接收方交付至 ${rcvBase - 1}，ACK ${seq}。`,
        [{ id: `sr-a-${seq}-${steps.length}`, label: `ACK ${seq}`, kind: 'ack', from: 'receiver', lost: loseAck === seq && !ackLost }],
      )
    } else {
      buffered.add(seq)
      push(
        `pkt${seq} 失序到达，缓存并单独发送 ACK ${seq}。`,
        `缓存 pkt${seq}，ACK ${seq}。`,
        [{ id: `sr-a-${seq}-${steps.length}`, label: `ACK ${seq}`, kind: 'ack', from: 'receiver', lost: loseAck === seq && !ackLost }],
      )
    }
    if (loseAck === seq && !ackLost) {
      ackLost = true
      push(`ACK ${seq} 丢失。发送方还不知道该分组已被接收。`, `ACK ${seq} 丢失。`, [], 700)
      return
    }
    acked.add(seq)
    while (acked.has(sendBase)) sendBase += 1
    push(`发送方标记 pkt${seq} 已确认。send_base=${sendBase}。`, `ACK ${seq} 到达。`, [], 700)
    launch('窗口前移后继续')
  }

  let batch = launch('窗口允许连续')
  const seen = new Set<number>()
  const drain = () => {
    for (let seq = 0; seq < nextSeq; seq += 1) {
      if (seen.has(seq)) continue
      if (seq >= sendBase - n && seq < nextSeq) {
        seen.add(seq)
        receive(seq)
      }
    }
  }
  drain()

  if (packetLost && loseSeq !== null) {
    push(`pkt${loseSeq} 的计时器超时。SR 只重传这一个分组。`, `只重传 pkt${loseSeq}。`, [], 800)
    push(`重传 pkt${loseSeq}。`, `重传 pkt${loseSeq}。`, [
      { id: `sr-rtx-${loseSeq}`, label: `pkt${loseSeq}`, kind: 'data', from: 'sender' },
    ])
    receive(loseSeq)
  }

  if (ackLost && loseAck !== null) {
    push(`ACK ${loseAck} 超时未归。SR 只重传 pkt${loseAck}。`, `因 ACK 丢失准备重传 pkt${loseAck}。`, [], 800)
    push(`重传 pkt${loseAck}。`, `重传 pkt${loseAck}。`, [
      { id: `sr-rtx-ack-${loseAck}`, label: `pkt${loseAck}`, kind: 'data', from: 'sender' },
    ])
    receive(loseAck)
    acked.add(loseAck)
    while (acked.has(sendBase)) sendBase += 1
    launch('确认补齐后继续')
    drain()
  }

  while (nextSeq < total || rcvBase < total) {
    batch = launch('发送剩余分组')
    drain()
    if (!batch.length && rcvBase >= total) break
    if (steps.length > 90) break
    if (!batch.length) break
  }

  push('选择重传结束。接收方缓存换来更少的重传。', 'SR 演示结束。', [], 600)
  return scriptedSim(initial, steps)
}
