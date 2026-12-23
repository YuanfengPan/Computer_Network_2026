export type DemuxMode = 'udp' | 'tcp'
export type DestPort = 5775 | 6428 | 9157 | 9999

export interface DemuxPacket {
  id: string
  label: string
  x: number
  y: number
  destPort: number
  srcPort: number
  deliveredTo: string | null
  dropped: boolean
}

export interface SocketBox {
  id: string
  title: string
  portLabel: string
  status: string
  active: boolean
}

export interface DemuxView {
  stateId: string
  caption: string
  senderNote: string
  sockets: SocketBox[]
  packets: DemuxPacket[]
  events: { id: string; text: string; at: number }[]
  durationMs: number
}

const DURATION = 10000
const START_X = 280
const END_X = 418
const DROP_X = 418
const DELIVER_X = 430

function lerp(timeMs: number, t0: number, t1: number): number {
  if (timeMs <= t0) return START_X
  if (timeMs >= t1) return END_X
  return START_X + ((END_X - START_X) * (timeMs - t0)) / (t1 - t0)
}

function udpTarget(port: DestPort): { id: string; title: string } | null {
  if (port === 5775) return { id: 'sock-5775', title: '套接字 5775' }
  if (port === 6428) return { id: 'sock-6428', title: '套接字 6428' }
  if (port === 9157) return { id: 'sock-9157', title: '套接字 9157' }
  return null
}

export function demuxView(
  timeMs: number,
  mode: DemuxMode,
  destPort: DestPort,
  sameClientPort: boolean,
): DemuxView {
  if (mode === 'tcp') return tcpView(timeMs, sameClientPort)
  return udpView(timeMs, destPort)
}

function udpView(timeMs: number, destPort: DestPort): DemuxView {
  const target = udpTarget(destPort)
  const packets: DemuxPacket[] = []

  const make = (
    id: string,
    srcPort: number,
    t0: number,
    t1: number,
    y: number,
  ): DemuxPacket | null => {
    if (timeMs < t0) return null
    const arrived = timeMs >= t1
    const dropped = arrived && !target
    if (arrived && timeMs > t1 + 800 && dropped) {
      return {
        id,
        label: `${srcPort}至${destPort} ×`,
        x: DROP_X,
        y,
        destPort,
        srcPort,
        deliveredTo: null,
        dropped: true,
      }
    }
    if (arrived && target) {
      return {
        id,
        label: `${srcPort}至${destPort}`,
        x: DELIVER_X,
        y: id === 'udp-a' ? 118 : 198,
        destPort,
        srcPort,
        deliveredTo: target.id,
        dropped: false,
      }
    }
    return {
      id,
      label: `${srcPort}至${destPort}`,
      x: lerp(timeMs, t0, t1),
      y,
      destPort,
      srcPort,
      deliveredTo: null,
      dropped: false,
    }
  }

  const first = make('udp-a', 9157, 1600, 4200, 120)
  const second = make('udp-b', 5775, 2400, 5000, 200)
  if (first) packets.push(first)
  if (second) packets.push(second)

  const delivered = timeMs >= 5000
  const sockets: SocketBox[] = [
    {
      id: 'sock-6428',
      title: '进程 P3',
      portLabel: 'UDP 6428',
      status: delivered && target?.id === 'sock-6428' ? '收到 2 个报文' : '等待',
      active: delivered && target?.id === 'sock-6428',
    },
    {
      id: 'sock-5775',
      title: '进程 P1',
      portLabel: 'UDP 5775',
      status: delivered && target?.id === 'sock-5775' ? '收到 2 个报文' : '等待',
      active: delivered && target?.id === 'sock-5775',
    },
    {
      id: 'sock-9157',
      title: '进程 P4',
      portLabel: 'UDP 9157',
      status: delivered && target?.id === 'sock-9157' ? '收到 2 个报文' : '等待',
      active: delivered && target?.id === 'sock-9157',
    },
  ]

  const events: DemuxView['events'] = []
  if (timeMs >= 0) events.push({ id: 'd0', text: '三个 UDP 套接字分别绑定 5775、6428、9157', at: 0 })
  if (timeMs >= 1600) events.push({ id: 'd1', text: `源端口 9157 发出报文，目的端口 ${destPort}`, at: 1600 })
  if (timeMs >= 2400) events.push({ id: 'd2', text: `源端口 5775 发出报文，目的端口仍是 ${destPort}`, at: 2400 })
  if (timeMs >= 5000) {
    events.push({
      id: 'd3',
      text: target
        ? `分用只看目的端口 ${destPort}，两个报文进入${target.title}`
        : `目的端口 ${destPort} 没有套接字，两个报文丢弃`,
      at: 5000,
    })
  }

  let stateId = 'l07-demux-ready'
  let caption = `接收主机上有三个 UDP 套接字。当前目的端口是 ${destPort}。UDP 分用看目的 IP 和目的端口，与源端口无关。`
  if (timeMs >= 1600 && timeMs < 5000) {
    stateId = 'l07-demux-inflight'
    caption = `两个 UDP 报文正在路上，标签分别是 9157至${destPort} 和 5775至${destPort}。`
  } else if (timeMs >= 5000) {
    if (target) {
      stateId = `l07-deliver-${destPort}`
      caption = `两个报文的源端口不同，但目的端口都是 ${destPort}，因此都交付给${target.title}。`
    } else {
      stateId = 'l07-drop-9999'
      caption = `目的端口 ${destPort} 没有对应套接字，报文被丢弃，三个套接字都保持等待。`
    }
  }

  return {
    stateId,
    caption,
    senderNote: '发送端复用：两个进程的数据都交给网络层',
    sockets,
    packets,
    events,
    durationMs: DURATION,
  }
}

function tcpView(timeMs: number, sameClientPort: boolean): DemuxView {
  const clientBPort = sameClientPort ? 9157 : 5775
  const packets: DemuxPacket[] = []
  const flight = (id: string, srcPort: number, t0: number, t1: number, y: number, destSocket: string) => {
    if (timeMs < t0) return
    const arrived = timeMs >= t1
    packets.push({
      id,
      label: `${srcPort}至80`,
      x: arrived ? DELIVER_X : lerp(timeMs, t0, t1),
      y,
      destPort: 80,
      srcPort,
      deliveredTo: arrived ? destSocket : null,
      dropped: false,
    })
  }
  flight('tcp-a', 9157, 1600, 4200, 130, 'conn-a')
  flight('tcp-b', clientBPort, 2400, 5000, 210, sameClientPort ? 'conn-a' : 'conn-b')

  const delivered = timeMs >= 5000
  const sockets: SocketBox[] = [
    {
      id: 'listen',
      title: '监听套接字',
      portLabel: 'TCP 80',
      status: '等待新的连接请求',
      active: false,
    },
    {
      id: 'conn-a',
      title: '连接 A：客户 9157',
      portLabel: '仍用端口 80',
      status: delivered ? '按四元组收到报文' : '等待',
      active: delivered,
    },
    {
      id: 'conn-b',
      title: sameClientPort ? '没有第二条连接' : '连接 B：客户 5775',
      portLabel: '仍用端口 80',
      status: delivered && !sameClientPort ? '按四元组收到报文' : sameClientPort ? '源端口相同则不是新连接' : '等待',
      active: delivered && !sameClientPort,
    },
  ]

  const events: DemuxView['events'] = []
  if (timeMs >= 0) events.push({ id: 't0', text: 'TCP 服务器保留监听套接字，并为每个客户准备连接套接字', at: 0 })
  if (timeMs >= 1600) events.push({ id: 't1', text: '客户 A 源端口 9157，目的端口 80', at: 1600 })
  if (timeMs >= 2400) events.push({ id: 't2', text: `客户 B 源端口 ${clientBPort}，目的端口 80`, at: 2400 })
  if (timeMs >= 5000) {
    events.push({
      id: 't3',
      text: sameClientPort
        ? '两个报文四元组相同，都进入连接 A'
        : '目的端口都是 80，但源端口不同，分别进入连接 A 和连接 B',
      at: 5000,
    })
  }

  let stateId = 'l07-tcp-ready'
  let caption = 'TCP 连接套接字用四元组标识。两个客户都可以把目的端口设为 80。'
  if (timeMs >= 1600 && timeMs < 5000) {
    stateId = 'l07-tcp-inflight'
    caption = '两个 TCP 报文段正在前往服务器端口 80。'
  } else if (timeMs >= 5000) {
    stateId = sameClientPort ? 'l07-tcp-same-tuple' : 'l07-tcp-two-conns'
    caption = sameClientPort
      ? '把客户 B 的源端口也改成 9157 后，四元组与客户 A 相同，报文进入同一个连接套接字。'
      : '目的端口相同，但源端口 9157 与 5775 不同，分用进入两个连接套接字。'
  }

  return {
    stateId,
    caption,
    senderNote: 'TCP 发送端同样把多个套接字的数据复用到网络层',
    sockets,
    packets,
    events,
    durationMs: DURATION,
  }
}

export const DEMUX_DURATION_MS = DURATION
