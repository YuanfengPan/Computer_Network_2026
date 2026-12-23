import { fly, type PacketView } from './motion'

export type HsMode = 'tcp-tls' | 'opt' | 'quic'

export interface QuicHandshakeScene {
  durationMs: number
  stateId: string
  caption: string
  rttDone: number
  rttNeed: number
  packets: PacketView[]
  events: { id: string; text: string }[]
}

const RTT = 900

function stepPackets(mode: HsMode, timeMs: number): { packets: PacketView[]; rttDone: number; caption: string; stateId: string; events: { id: string; text: string }[] } {
  if (mode === 'tcp-tls') {
    const packets = [
      fly('syn', 'TCP SYN', timeMs, 200, 200 + RTT / 2, true, 70),
      fly('synack', 'TCP SYNACK', timeMs, 700, 700 + RTT / 2, false, 110),
      fly('ack', 'TCP ACK', timeMs, 1200, 1200 + RTT / 2, true, 70),
      fly('ch', 'TLS 密钥请求', timeMs, 1800, 1800 + RTT / 2, true, 150),
      fly('sh', 'TLS 密钥响应', timeMs, 2300, 2300 + RTT / 2, false, 110),
      fly('fin', 'TLS 完成', timeMs, 2900, 2900 + RTT / 2, true, 70),
      fly('data', '加密数据', timeMs, 3500, 3500 + RTT / 2, true, 150),
    ]
    let rttDone = 0
    if (timeMs >= 1600) rttDone = 1
    if (timeMs >= 2700) rttDone = 2
    if (timeMs >= 3400) rttDone = 3
    const stateId = timeMs >= 3900 ? 'l11-tcp-data' : 'l11-tcp-hs'
    return {
      packets,
      rttDone,
      stateId,
      caption: rttDone < 3 ? `TCP+TLS 串行握手，已完成 ${rttDone} 个往返，数据尚未发出。` : 'TCP+TLS 经过 3 个往返后才发出加密数据。',
      events: [
        { id: '1', text: 'TCP 三次握手占用第 1 个往返。' },
        { id: '2', text: 'TLS 再建连，继续消耗往返。' },
        { id: '3', text: '课件口径：传输前需要 3 个 RTT。' },
      ].filter((_, index) => timeMs >= [200, 1800, 3500][index]),
    }
  }
  if (mode === 'opt') {
    const packets = [
      fly('h1', '传输+加密 你好', timeMs, 200, 650, true, 80),
      fly('h2', '密钥响应', timeMs, 800, 1250, false, 120),
      fly('h3', '客户密钥', timeMs, 1400, 1850, true, 80),
      fly('data', '加密数据', timeMs, 2000, 2450, true, 150),
    ]
    const rttDone = timeMs >= 1900 ? 2 : timeMs >= 900 ? 1 : 0
    return {
      packets,
      rttDone,
      stateId: timeMs >= 2400 ? 'l11-opt-data' : 'l11-opt-hs',
      caption: timeMs >= 2400 ? '初步优化把建连压到 2 个往返。' : `初步优化进行中，已完成 ${rttDone} 个往返。`,
      events: [{ id: 'o1', text: '传输建连与加密建连同时进行，建连需要 2 个往返。' }].filter(() => timeMs >= 200),
    }
  }
  const packets = [
    fly('q1', 'QUIC 你好+加密', timeMs, 200, 650, true, 80),
    fly('q2', 'QUIC 密钥', timeMs, 800, 1250, false, 120),
    fly('q3', '密钥与首段数据', timeMs, 1400, 1850, true, 90),
  ]
  return {
    packets,
    rttDone: timeMs >= 1400 ? 1 : 0,
    stateId: timeMs >= 1850 ? 'l11-quic-1rtt' : 'l11-quic-hs',
    caption: timeMs >= 1850 ? 'QUIC 在 1 个往返后即可带上第一段数据。' : 'QUIC 把传输建连和加密建连合在一起。',
    events: [
      { id: 'q1', text: '客户发出 QUIC 握手。' },
      { id: 'q2', text: '服务器返回密钥。' },
      { id: 'q3', text: '客户密钥与第一段数据同时发送，建连仅需 1 个往返。' },
    ].filter((_, index) => timeMs >= [200, 800, 1400][index]),
  }
}

export function quicHandshakeDuration(mode: HsMode): number {
  if (mode === 'tcp-tls') return 4600
  if (mode === 'opt') return 3200
  return 2600
}

export function quicHandshakeScene(mode: HsMode, timeMs: number): QuicHandshakeScene {
  const built = stepPackets(mode, timeMs)
  return {
    durationMs: quicHandshakeDuration(mode),
    rttNeed: mode === 'tcp-tls' ? 3 : mode === 'opt' ? 2 : 1,
    ...built,
  }
}
