import { fly, type PacketView } from './motion'

export interface SideScene {
  durationMs: number
  stateId: string
  caption: string
  leftState: string
  rightState: string
  packets: PacketView[]
  events: { id: string; text: string }[]
}

export function dccpDuration(): number {
  return 5200
}

export function dccpScene(timeMs: number): SideScene {
  const packets = [
    fly('req', 'DCCP-Request', timeMs, 200, 900, true, 80),
    fly('resp', 'DCCP-Response', timeMs, 1100, 1800, false, 120),
    fly('ack', 'DCCP-Ack', timeMs, 2000, 2700, true, 80),
    fly('data', 'DCCP-Data', timeMs, 2900, 3600, true, 80),
    fly('dack', 'DCCP-Ack', timeMs, 3800, 4500, false, 120),
  ]
  let leftState = 'CLOSED'
  let rightState = 'CLOSED'
  if (timeMs >= 200) leftState = 'REQUEST'
  if (timeMs >= 900) rightState = 'RESPOND'
  if (timeMs >= 2700) {
    leftState = 'OPEN'
    rightState = 'OPEN'
  }
  return {
    durationMs: 5200,
    stateId: timeMs >= 4500 ? 'l11-dccp-done' : 'l11-dccp-run',
    caption: 'DCCP 在 UDP 之上增加连接和拥塞控制，但仍提供不可靠数据报。了解，非考试重点。',
    leftState,
    rightState,
    packets,
    events: [
      { id: 'd1', text: '客户发送 DCCP-Request。' },
      { id: 'd2', text: '服务器回答 DCCP-Response。' },
      { id: 'd3', text: '连接打开后发送 Data 与 Ack。序号用于拥塞控制，不要求可靠交付。' },
    ].filter((_, index) => timeMs >= [200, 1100, 2900][index]),
  }
}

export function mptcpDuration(): number {
  return 6400
}

export function mptcpScene(failPath: boolean, timeMs: number): SideScene {
  const packets = [
    fly('syn', 'SYN+MP_CAPABLE', timeMs, 200, 900, true, 60),
    fly('sa', 'SYNACK+MP_CAPABLE', timeMs, 1100, 1800, false, 100),
    fly('ack', 'ACK+MP_CAPABLE', timeMs, 2000, 2700, true, 60),
    fly('join', 'SYN+MP_JOIN', timeMs, 2900, 3600, true, 140),
    fly('p1', failPath && timeMs > 4300 ? '子流1 中断' : '子流1 数据', timeMs, 3900, 4700, true, 60, failPath ? 0.5 : undefined),
    fly('p2', '子流2 数据', timeMs, 4100, 4900, true, 150),
  ]
  return {
    durationMs: 6400,
    stateId: failPath && timeMs >= 5000 ? 'l11-mptcp-failover' : timeMs >= 3600 ? 'l11-mptcp-joined' : 'l11-mptcp-start',
    caption: failPath
      ? '一条子流中断后，数据改走仍可用的子流。MPTCP 实现对应用呈现一条连接。了解，非考试重点。'
      : '先建立第一条子流，再用 MP_JOIN 附加第二条子流。了解，非考试重点。',
    leftState: timeMs >= 2700 ? 'MPTCP 已建立' : '建立中',
    rightState: timeMs >= 3600 ? '两条子流' : '一条子流',
    packets,
    events: [
      { id: 'm1', text: 'MP_CAPABLE 完成 MPTCP 连接初始化。' },
      { id: 'm2', text: 'MP_JOIN 把新子流附加到已有连接。' },
      { id: 'm3', text: failPath ? '路径失败后，其余子流继续传输。' : '两条路径同时运送数据。' },
    ].filter((_, index) => timeMs >= [200, 2900, 4100][index]),
  }
}
