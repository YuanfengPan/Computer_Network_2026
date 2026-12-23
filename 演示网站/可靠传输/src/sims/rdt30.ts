import { consume, host, scene, seqStrip } from '@/engine/helpers'
import type { InjectFlags, Scene, Simulator } from '@/engine/types'

type Phase = 'send' | 'data' | 'ack' | 'timeout' | 'done'

export function createRdt30Sim(): Simulator {
  let seq = 0
  let expect = 0
  let lastAck = 1
  let delivered = 0
  let success = 0
  let phase: Phase = 'send'
  let timerOn = false
  let pending: { seq: number; lost: boolean; corrupt: boolean } | null = null
  let ackFlight: { seq: number; lost: boolean; delayed: boolean } | null = null
  let retransmit = false
  let event = 'rdt 3.0：信道可出错，也可丢包。发送方启动计时器，超时后重传。'
  const total = 2

  const current = (): Scene =>
    scene(
      event,
      '有错且可丢包，本场景不考虑乱序',
      host(
        '发送方',
        'rdt 3.0',
        phase === 'done' ? '完成' : timerOn ? '等待 ACK' : '准备发送',
        [`seq = ${seq}`, `已确认 ${success}/${total}`, retransmit ? '即将重传' : '停等发送'],
        timerOn ? { label: '计时器运行中', ratio: 0.65 } : null,
      ),
      host('接收方', '与 rdt 2.2 相同', '等待数据', [`期望 seq = ${expect}`, `最近 ACK = ${lastAck}`, `已交付 ${delivered}`]),
      {
        seq: seqStrip(2, (value) => (value === seq ? 'window' : value === lastAck ? 'acked' : 'idle')),
        note: '停等协议序号只需 1 bit。',
      },
    )

  return {
    reset() {
      seq = 0
      expect = 0
      lastAck = 1
      delivered = 0
      success = 0
      phase = 'send'
      timerOn = false
      pending = null
      ackFlight = null
      retransmit = false
      event = 'rdt 3.0：信道可出错，也可丢包。发送方启动计时器，超时后重传。'
    },
    scene: current,
    done() {
      return phase === 'done'
    },
    next(flags: InjectFlags) {
      if (phase === 'done') return null

      if (phase === 'send') {
        const lost = consume(flags, 'loseNextPacket')
        const corrupt = !lost && consume(flags, 'corruptNextPacket')
        pending = { seq, lost, corrupt }
        timerOn = true
        phase = 'data'
        event = `${retransmit ? '超时重传' : '发送'} pkt${seq}，并启动计时器。`
        retransmit = false
        return {
          caption: event,
          durationMs: lost ? 1500 : 1300,
          flights: [{ id: `d-${seq}-${success}-${lost}-${corrupt}`, label: `pkt${seq}`, kind: 'data', from: 'sender', lost, corrupt }],
          log: event + (lost ? ' 数据包丢失。' : corrupt ? ' 数据包出错。' : ''),
          sceneAfter: current(),
        }
      }

      if (phase === 'data') {
        const packet = pending
        if (!packet) return null
        if (packet.lost) {
          phase = 'timeout'
          event = '接收方收不到分组，也不会发出确认。发送方只能等待超时。'
          return {
            caption: event,
            durationMs: 1100,
            flights: [],
            log: event,
            sceneAfter: current(),
          }
        }

        const duplicate = packet.corrupt || packet.seq !== expect
        if (!duplicate) {
          delivered += 1
          lastAck = packet.seq
          expect = 1 - expect
        }
        const lostAck = consume(flags, 'loseNextAck')
        const delayed = !lostAck && consume(flags, 'delayNextAck')
        ackFlight = { seq: lastAck, lost: lostAck, delayed }
        phase = delayed ? 'timeout' : 'ack'
        event = duplicate
          ? `接收方检测重复或出错，丢弃数据并重发 ACK ${lastAck}。`
          : `接收方交付 pkt${packet.seq}，发送 ACK ${lastAck}。`
        pending = null
        return {
          caption: event + (lostAck ? ' ACK 随后丢失。' : delayed ? ' ACK 被延迟。' : ''),
          durationMs: delayed ? 2000 : 1200,
          flights: [
            {
              id: `a-${lastAck}-${delivered}-${lostAck}`,
              label: `ACK ${lastAck}`,
              kind: 'ack',
              from: 'receiver',
              lost: lostAck,
              delayed,
            },
          ],
          log: event + (lostAck ? ' ACK 丢失。' : delayed ? ' ACK 延迟，可能引起过早超时。' : ''),
          sceneAfter: current(),
        }
      }

      if (phase === 'ack') {
        const ack = ackFlight
        ackFlight = null
        if (!ack || ack.lost) {
          phase = 'timeout'
          event = '发送方没有收到有效确认。'
          return {
            caption: event,
            durationMs: 900,
            flights: [],
            log: 'ACK 丢失或尚未到达。',
            sceneAfter: current(),
          }
        }
        timerOn = false
        success += 1
        seq = 1 - seq
        phase = success >= total ? 'done' : 'send'
        event = `发送方收到 ACK ${ack.seq}，停止计时器。`
        return {
          caption: event,
          durationMs: 700,
          flights: [],
          log: event,
          sceneAfter: current(),
        }
      }

      if (phase === 'timeout') {
        if (ackFlight?.delayed) {
          event = 'ACK 延迟尚未到达，发送方计时器先超时，准备重传。'
          retransmit = true
          phase = 'send'
          timerOn = false
          return {
            caption: event,
            durationMs: 900,
            flights: [],
            log: event,
            sceneAfter: current(),
          }
        }
        event = '计时器超时，发送方再次发送同一分组。'
        retransmit = true
        phase = 'send'
        timerOn = false
        return {
          caption: event,
          durationMs: 900,
          flights: [],
          log: event,
          sceneAfter: current(),
        }
      }

      return null
    },
  }
}
