import { fly, type PacketView } from './motion'

export type StreamMode = 'tcp' | 'quic'

export interface StreamScene {
  durationMs: number
  stateId: string
  caption: string
  delivered: { red: number; green: number; blue: number }
  blocked: boolean
  packets: PacketView[]
  events: { id: string; text: string }[]
}

export function streamDuration(): number {
  return 7000
}

export function streamScene(mode: StreamMode, timeMs: number): StreamScene {
  const packets = [
    fly('r1', '红流 1', timeMs, 300, 1100, true, 60),
    fly('g1', '绿流 1', timeMs, 500, 1300, true, 100),
    fly('b1', '蓝流 1', timeMs, 700, 900, true, 140, 0.55),
    fly('r2', '红流 2', timeMs, 1500, 2300, true, 60),
    fly('g2', '绿流 2', timeMs, 1700, 2500, true, 100),
    fly('b2', '蓝流重传', timeMs, 3200, 4000, true, 140),
  ]
  const blueLostAt = 700 + (900 - 700) * 0.55
  const blueLost = timeMs >= blueLostAt
  const blueRecovered = timeMs >= 4000
  let delivered = { red: 0, green: 0, blue: 0 }
  if (mode === 'quic') {
    delivered = {
      red: timeMs >= 2300 ? 2 : timeMs >= 1100 ? 1 : 0,
      green: timeMs >= 2500 ? 2 : timeMs >= 1300 ? 1 : 0,
      blue: blueRecovered ? 1 : 0,
    }
  } else {
    const hold = blueLost && !blueRecovered
    delivered = {
      red: hold ? (timeMs >= 1100 ? 1 : 0) : timeMs >= 2300 ? 2 : timeMs >= 1100 ? 1 : 0,
      green: hold ? (timeMs >= 1300 ? 1 : 0) : timeMs >= 2500 ? 2 : timeMs >= 1300 ? 1 : 0,
      blue: blueRecovered ? 1 : 0,
    }
    if (hold && timeMs >= 1500) {
      delivered.red = 1
      delivered.green = 1
    }
  }
  const blocked = mode === 'tcp' && blueLost && !blueRecovered && timeMs >= 1500
  let stateId = 'l11-stream-start'
  let caption = '三条流同时发送。蓝流报文正在路上。'
  if (blueLost && !blueRecovered && timeMs < 1500) {
    caption = '蓝流 1 报文已经丢失。'
  }
  if (blocked) {
    stateId = 'l11-tcp-hol'
    caption = 'TCP 多流复用：蓝流丢包后，红流和绿流已到达的后续数据也不能交给应用。'
  } else if (mode === 'quic' && blueLost && !blueRecovered && timeMs >= 1500) {
    stateId = 'l11-quic-independent'
    caption = 'QUIC 各流独立：蓝流等待重传，红流和绿流继续交付。'
  } else if (blueRecovered) {
    stateId = mode === 'quic' ? 'l11-quic-recovered' : 'l11-tcp-recovered'
    caption = '丢失报文重传到达后，被堵住的数据才继续交付。'
  }
  return {
    durationMs: 7000,
    stateId,
    caption,
    delivered,
    blocked,
    packets,
    events: [
      { id: 's1', text: '红、绿、蓝三条流的报文同时在路上。' },
      { id: 's2', text: '蓝流报文丢失。' },
      { id: 's3', text: mode === 'tcp' ? 'TCP 按连接保序，其他流被队头阻塞。' : 'QUIC 只阻塞蓝流。' },
      { id: 's4', text: '蓝流重传到达。' },
    ].filter((_, index) => timeMs >= [300, blueLostAt, 1500, 4000][index]),
  }
}
