import { consume, host, scene } from '@/engine/helpers'
import type { InjectFlags, Scene, Simulator, StepResult } from '@/engine/types'

type Mode = 'rdt20' | 'rdt21' | 'rdt22'

interface PacketState {
  seq: number
  corrupt: boolean
}

export function createStopWaitSim(mode: Mode): Simulator {
  let seq = 0
  let expect = 0
  let lastAck = 1
  let delivered = 0
  let waiting: 'idle' | 'ack' | 'done' = 'idle'
  let inflight: PacketState | null = null
  let needRetransmit = false
  let finishedPackets = 0
  const total = 2
  let lastEvent = '准备发送第 1 个分组。停等式：发出 1 个分组后停下来等待确认。'

  const current = (): Scene => {
    const proto = mode === 'rdt20' ? 'rdt 2.0' : mode === 'rdt21' ? 'rdt 2.1' : 'rdt 2.2'
    return scene(
      lastEvent,
      mode === 'rdt20' ? '有错但不丢包' : '有错但不丢包，确认也可能出错',
      host('发送方', proto, waiting === 'ack' ? '等待 ACK/NAK' : waiting === 'done' ? '完成' : '可发送', [
        mode === 'rdt20' ? '无序号' : `当前 seq = ${seq}`,
        needRetransmit ? '需要重传' : `已成功 ${finishedPackets} 个`,
        '停下来等待反馈',
      ]),
      host('接收方', proto, '等待数据', [
        mode === 'rdt20' ? '只做差错检测' : `期望 seq = ${expect}`,
        `已交付 ${delivered} 个`,
        mode === 'rdt22' ? `最近 ACK = ${lastAck}` : 'ACK/NAK 为哑帧',
      ]),
      { note: lastEvent },
    )
  }

  const sendData = (flags: InjectFlags, retransmit: boolean): StepResult => {
    const corrupt = consume(flags, 'corruptNextPacket')
    inflight = { seq, corrupt }
    waiting = 'ack'
    needRetransmit = false
    lastEvent = retransmit
      ? `重传分组${mode === 'rdt20' ? '' : ` seq=${seq}`}。`
      : `发送分组${mode === 'rdt20' ? '' : ` seq=${seq}`}，然后停等确认。`
    return {
      caption: lastEvent,
      durationMs: 1300,
      flights: [
        {
          id: `d-${seq}-${finishedPackets}-${retransmit ? 'r' : 'n'}-${corrupt ? 'c' : 'ok'}`,
          label: mode === 'rdt20' ? (corrupt ? '出错数据' : '数据') : `seq=${seq}`,
          kind: 'data',
          from: 'sender',
          corrupt,
        },
      ],
      log: lastEvent + (corrupt ? ' 该分组在信道中出错。' : ''),
      sceneAfter: current(),
    }
  }

  return {
    reset() {
      seq = 0
      expect = 0
      lastAck = 1
      delivered = 0
      waiting = 'idle'
      inflight = null
      needRetransmit = false
      finishedPackets = 0
      lastEvent = '准备发送第 1 个分组。停等式：发出 1 个分组后停下来等待确认。'
    },
    scene: current,
    done() {
      return waiting === 'done'
    },
    next(flags) {
      if (waiting === 'done') return null

      if (waiting === 'idle' || needRetransmit) {
        return sendData(flags, needRetransmit)
      }

      const packet = inflight
      if (!packet) return null

      if (mode === 'rdt20') {
        if (packet.corrupt) {
          lastEvent = '接收方检测出错，回送哑帧 NAK。发送方收到后重传。'
          inflight = null
          needRetransmit = true
          waiting = 'idle'
          return {
            caption: lastEvent,
            durationMs: 1200,
            flights: [{ id: `nak-${finishedPackets}`, label: 'NAK', kind: 'nak', from: 'receiver' }],
            log: 'rdt 2.0：出错则 NAK，正确则 ACK。ACK 与 NAK 都不携带额外信息。',
            sceneAfter: current(),
          }
        }
        delivered += 1
        finishedPackets += 1
        inflight = null
        waiting = finishedPackets >= total ? 'done' : 'idle'
        lastEvent = '接收方检测正确，交付上层并回送哑帧 ACK。'
        return {
          caption: lastEvent,
          durationMs: 1200,
          flights: [{ id: `ack-${finishedPackets}`, label: 'ACK', kind: 'ack', from: 'receiver' }],
          log: `收到正确分组，交付上层。已完成 ${finishedPackets}/${total}。`,
          sceneAfter: current(),
        }
      }

      const duplicate = packet.seq !== expect
      const bad = packet.corrupt
      if (!bad && !duplicate) {
        delivered += 1
        lastAck = packet.seq
        expect = 1 - expect
      }

      if (mode === 'rdt21') {
        const nak = bad
        lastEvent = bad
          ? '分组出错，接收方回送 NAK。'
          : duplicate
            ? `收到重复 seq=${packet.seq}，丢弃并再次确认。`
            : `按序收到 seq=${packet.seq}，交付并回送 ACK。`
        const feedbackLost = consume(flags, 'loseNextAck')
        inflight = null
        if (feedbackLost) {
          needRetransmit = true
          waiting = 'idle'
          lastEvent += ' 反馈在途中损坏，发送方随后重传同一序号。'
        } else if (nak) {
          needRetransmit = true
          waiting = 'idle'
        } else if (!duplicate) {
          seq = 1 - seq
          finishedPackets += 1
          waiting = finishedPackets >= total ? 'done' : 'idle'
        } else {
          seq = 1 - seq
          finishedPackets += 1
          waiting = finishedPackets >= total ? 'done' : 'idle'
        }
        return {
          caption: lastEvent,
          durationMs: 1200,
          flights: [
            {
              id: `fb-${packet.seq}-${delivered}-${nak ? 'n' : 'a'}`,
              label: nak ? 'NAK' : 'ACK',
              kind: nak ? 'nak' : 'ack',
              from: 'receiver',
              lost: feedbackLost,
              corrupt: feedbackLost,
            },
          ],
          log: lastEvent,
          sceneAfter: current(),
        }
      }

      const ackSeq = bad || duplicate ? lastAck : packet.seq
      lastEvent = bad
        ? `rdt 2.2 不用 NAK。分组出错时，重发最近一次正确接收的 ACK ${ackSeq}。`
        : duplicate
          ? `重复分组，丢弃并再次发送 ACK ${ackSeq}。`
          : `正确收到 seq=${packet.seq}，ACK 携带序号 ${ackSeq}。`
      const ackBad = consume(flags, 'loseNextAck')
      inflight = null
      if (ackBad || (bad && !duplicate)) {
        if (bad) {
          needRetransmit = true
          waiting = 'idle'
        } else if (ackBad) {
          needRetransmit = true
          waiting = 'idle'
          lastEvent += ' ACK 出错或序号不符，发送方重传。'
        }
      } else if (!duplicate && !bad) {
        seq = 1 - seq
        finishedPackets += 1
        waiting = finishedPackets >= total ? 'done' : 'idle'
      } else {
        seq = 1 - seq
        finishedPackets += 1
        waiting = finishedPackets >= total ? 'done' : 'idle'
      }
      if (bad) {
        needRetransmit = true
        waiting = 'idle'
      }
      return {
        caption: lastEvent,
        durationMs: 1200,
        flights: [
          {
            id: `ack22-${ackSeq}-${delivered}`,
            label: `ACK ${ackSeq}`,
            kind: 'ack',
            from: 'receiver',
            lost: ackBad,
            corrupt: ackBad,
          },
        ],
        log: lastEvent,
        sceneAfter: current(),
      }
    },
  }
}
