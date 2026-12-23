export type SocketMode = 'udp' | 'tcp'
export type SocketFault = 'none' | 'server-unbound' | 'connect-before-listen' | 'second-client'

export interface SocketPacket {
  id: string
  label: string
  x: number
  y: number
  tone: 'request' | 'reply' | 'control' | 'drop'
  dropped: boolean
}

export interface SideState {
  title: string
  call: string
  status: string
  fd: string
  port: string
  detail: string
}

export interface SocketView {
  stateId: string
  caption: string
  client: SideState
  server: SideState
  packets: SocketPacket[]
  events: { id: string; text: string; at: number }[]
  durationMs: number
}

interface Phase {
  at: number
  stateId: string
  caption: string
  client: SideState
  server: SideState
  event?: string
}

const CLIENT_X = 248
const SERVER_X = 468

function side(
  title: string,
  call: string,
  status: string,
  fd: string,
  port: string,
  detail: string,
): SideState {
  return { title, call, status, fd, port, detail }
}

function lerp(timeMs: number, t0: number, t1: number, from: number, to: number): number {
  if (timeMs <= t0) return from
  if (timeMs >= t1) return to
  return from + ((to - from) * (timeMs - t0)) / (t1 - t0)
}

function packet(
  id: string,
  label: string,
  timeMs: number,
  t0: number,
  t1: number,
  direction: 'to-server' | 'to-client',
  y: number,
  tone: SocketPacket['tone'],
  dropAt?: number,
): SocketPacket | null {
  if (timeMs < t0) return null
  const dropped = dropAt !== undefined && timeMs >= dropAt
  const end = dropped && dropAt !== undefined ? dropAt : t1
  if (timeMs > end + 400 && dropped) {
    return {
      id,
      label: `${label} × 丢弃`,
      x: SERVER_X - 8,
      y,
      tone: 'drop',
      dropped: true,
    }
  }
  if (timeMs > t1 + 200 && !dropped) return null
  const from = direction === 'to-server' ? CLIENT_X : SERVER_X
  const to = direction === 'to-server' ? SERVER_X : CLIENT_X
  const x = lerp(Math.min(timeMs, end), t0, t1, from, to)
  return {
    id,
    label: dropped ? `${label} ×` : label,
    x,
    y,
    tone: dropped ? 'drop' : tone,
    dropped,
  }
}

function pickPhase(phases: Phase[], timeMs: number): Phase {
  let current = phases[0]
  for (const phase of phases) {
    if (timeMs + 1e-6 >= phase.at) current = phase
  }
  return current
}

function udpPhases(fault: SocketFault): { durationMs: number; phases: Phase[] } {
  const serverIdle = side('服务器', '尚未调用', '未创建套接字', '—', '—', '等待 socket()')
  const clientIdle = side('客户', '尚未调用', '未创建套接字', '—', '—', '客户通常不 bind')

  if (fault === 'server-unbound') {
    return {
      durationMs: 9000,
      phases: [
        {
          at: 0,
          stateId: 'l06-start',
          caption: 'UDP 回音：服务器只创建套接字，故意不 bind 到课件样例端口 8000。',
          client: clientIdle,
          server: serverIdle,
          event: '场景开始：服务器不绑定 8000',
        },
        {
          at: 600,
          stateId: 'l06-udp-server-socket',
          caption: '服务器 socket(AF_INET, SOCK_DGRAM, 0) 得到描述符 3。未调用 bind，内核稍后才分配临时端口。',
          client: clientIdle,
          server: side('服务器', 'socket()', '已创建 UDP 套接字', '3', '未指定', '没有 bind，未占用 8000'),
          event: '服务器 socket() → fd 3',
        },
        {
          at: 1800,
          stateId: 'l06-udp-server-recv-unbound',
          caption: '服务器直接 recvfrom。套接字可以收发，但本地端口不是 8000。',
          client: clientIdle,
          server: side('服务器', 'recvfrom()', '阻塞等待', '3', '系统临时端口', '收不到发往 8000 的报文'),
          event: '服务器 recvfrom() 阻塞，端口不是 8000',
        },
        {
          at: 2800,
          stateId: 'l06-udp-client-socket',
          caption: '客户 socket(AF_INET, SOCK_DGRAM, 0)。客户不 bind，发送时由系统分配端口，本例为 49152。',
          client: side('客户', 'socket()', '已创建 UDP 套接字', '3', '尚未分配', '等待 sendto 时分配端口'),
          server: side('服务器', 'recvfrom()', '阻塞等待', '3', '系统临时端口', '仍在等待'),
          event: '客户 socket() → fd 3',
        },
        {
          at: 4000,
          stateId: 'l06-udp-unbound-flight',
          caption: '客户 sendto 把 “hello” 发往服务器地址和端口 8000。报文正在路上。',
          client: side('客户', 'sendto()', '已发出请求', '3', '49152', '目的端口 8000'),
          server: side('服务器', 'recvfrom()', '阻塞等待', '3', '系统临时端口', '8000 上没有套接字'),
          event: '客户 sendto()：目的端口 8000',
        },
        {
          at: 6200,
          stateId: 'l06-udp-no-socket',
          caption: '报文到达主机，但没有套接字绑定在 8000。传输层无法分用，报文被丢弃。服务器 recvfrom 仍在等待。',
          client: side('客户', 'recvfrom()', '等待回音', '3', '49152', '服务器没有回送'),
          server: side('服务器', 'recvfrom()', '仍在阻塞', '3', '系统临时端口', '未收到发往 8000 的数据'),
          event: '目的端口 8000 无套接字，报文丢弃',
        },
      ],
    }
  }

  return {
    durationMs: 11000,
    phases: [
      {
        at: 0,
        stateId: 'l06-start',
        caption: 'UDP 回音服务：先看服务器 socket、bind，再看客户 sendto / recvfrom。',
        client: clientIdle,
        server: serverIdle,
        event: 'UDP 回音场景开始',
      },
      {
        at: 500,
        stateId: 'l06-udp-server-socket',
        caption: '服务器 socket(AF_INET, SOCK_DGRAM, 0) 创建 UDP 套接字，返回描述符 3。',
        client: clientIdle,
        server: side('服务器', 'socket()', '已创建', '3', '未绑定', 'SOCK_DGRAM 表示 UDP'),
        event: '服务器 socket(SOCK_DGRAM) → fd 3',
      },
      {
        at: 1500,
        stateId: 'l06-udp-server-bind',
        caption: '服务器 bind 到 INADDR_ANY 和端口 8000。地址是本地 IP 加端口。',
        client: clientIdle,
        server: side('服务器', 'bind()', '已绑定', '3', '8000', '声明占用 8000'),
        event: '服务器 bind() 端口 8000',
      },
      {
        at: 2500,
        stateId: 'l06-udp-recv-blocked',
        caption: '服务器进入循环，阻塞在 recvfrom，等待任意客户的数据报。',
        client: clientIdle,
        server: side('服务器', 'recvfrom()', '阻塞等待', '3', '8000', '无连接，不 listen'),
        event: '服务器 recvfrom() 阻塞',
      },
      {
        at: 3400,
        stateId: 'l06-udp-client-socket',
        caption: '客户创建 UDP 套接字。课件写明客户不需要 bind，端口由系统分配。',
        client: side('客户', 'socket()', '已创建', '3', '发送时分配', '尚未发出数据'),
        server: side('服务器', 'recvfrom()', '阻塞等待', '3', '8000', '继续等待'),
        event: '客户 socket(SOCK_DGRAM) → fd 3',
      },
      {
        at: 4400,
        stateId: 'l06-udp-request-flight',
        caption: '客户 sendto 发送一行 “hello”。sendto 参数直接给出服务器地址，不必先建立连接。',
        client: side('客户', 'sendto()', '请求在路上', '3', '49152', '目的 8000'),
        server: side('服务器', 'recvfrom()', '阻塞等待', '3', '8000', '数据尚未到达'),
        event: '客户 sendto(“hello”)，系统分配端口 49152',
      },
      {
        at: 6200,
        stateId: 'l06-udp-server-got',
        caption: '服务器 recvfrom 返回，得到数据和客户地址。随后用同一个套接字 sendto 回送。',
        client: side('客户', 'recvfrom()', '等待回音', '3', '49152', '尚未收到'),
        server: side('服务器', 'recvfrom()', '已收到 hello', '3', '8000', '客户地址 49152'),
        event: '服务器 recvfrom 得到 hello，来自 49152',
      },
      {
        at: 7200,
        stateId: 'l06-udp-reply-flight',
        caption: '服务器 sendto 把同一行数据回送给刚才记下的客户地址。',
        client: side('客户', 'recvfrom()', '等待回音', '3', '49152', '回音在路上'),
        server: side('服务器', 'sendto()', '回音已发出', '3', '8000', '回到 49152'),
        event: '服务器 sendto() 回送 hello',
      },
      {
        at: 9000,
        stateId: 'l06-udp-echo-shown',
        caption: '客户 recvfrom 得到回音并显示。服务器回到 recvfrom，继续为下一个数据报服务。',
        client: side('客户', 'recvfrom()', '已显示 hello', '3', '49152', '一次请求完成'),
        server: side('服务器', 'recvfrom()', '再次阻塞', '3', '8000', '循环服务'),
        event: '客户收到回音并显示 hello',
      },
      {
        at: 10200,
        stateId: 'l06-udp-client-close',
        caption: '客户 close 释放 UDP 套接字。UDP 的 close 不发送关闭连接报文，只释放内核资源。',
        client: side('客户', 'close()', '套接字已释放', '—', '—', '本次服务结束'),
        server: side('服务器', 'recvfrom()', '继续等待', '3', '8000', '服务器通常不退出'),
        event: '客户 close() 释放 UDP 套接字',
      },
    ],
  }
}

function tcpPhases(fault: SocketFault): { durationMs: number; phases: Phase[] } {
  const clientIdle = side('客户', '尚未调用', '未创建套接字', '—', '—', '随后 connect')
  const serverIdle = side('服务器', '尚未调用', '未创建套接字', '—', '—', '监听套接字尚未创建')

  if (fault === 'connect-before-listen') {
    return {
      durationMs: 9000,
      phases: [
        {
          at: 0,
          stateId: 'l06-start',
          caption: 'TCP：服务器只 bind，不调用 listen。客户随后 connect。',
          client: clientIdle,
          server: serverIdle,
          event: '场景开始：服务器不 listen',
        },
        {
          at: 500,
          stateId: 'l06-tcp-server-socket',
          caption: '服务器 socket(AF_INET, SOCK_STREAM, 0)，SOCK_STREAM 表示 TCP。',
          client: clientIdle,
          server: side('服务器', 'socket()', '已创建', '3', '未绑定', '监听描述符尚未就绪'),
          event: '服务器 socket(SOCK_STREAM) → listenfd 3',
        },
        {
          at: 1400,
          stateId: 'l06-tcp-bind-only',
          caption: '服务器 bind 到端口 8000，但没有 listen，套接字还不是被动监听套接字。',
          client: clientIdle,
          server: side('服务器', 'bind()', '已绑定未监听', '3', '8000', 'listen 之前不能接受连接'),
          event: '服务器 bind()，尚未 listen',
        },
        {
          at: 2600,
          stateId: 'l06-tcp-client-socket',
          caption: '客户 socket 创建 TCP 套接字，准备 connect。',
          client: side('客户', 'socket()', '已创建', '3', '49152', '系统分配客户端口'),
          server: side('服务器', 'bind()', '停在 bind 之后', '3', '8000', '没有进入 accept'),
          event: '客户 socket() → fd 3',
        },
        {
          at: 3600,
          stateId: 'l06-tcp-connect-flight',
          caption: '客户 connect 发出连接请求。请求正在前往端口 8000。',
          client: side('客户', 'connect()', '等待连接结果', '3', '49152', '服务器尚未监听'),
          server: side('服务器', '未调用 listen', '不能接受连接', '3', '8000', '连接请求尚未处理'),
          event: '客户 connect() 发出连接请求',
        },
        {
          at: 5600,
          stateId: 'l06-tcp-connect-refused',
          caption: '端口 8000 没有处于监听状态，连接请求被拒绝。accept 无从取出连接，回音无法开始。',
          client: side('客户', 'connect()', '连接失败', '3', '49152', '没有进入读写'),
          server: side('服务器', '未调用 listen', '无连接队列', '3', '8000', 'listen 必须先于 accept'),
          event: '连接请求被拒绝：服务器未 listen',
        },
      ],
    }
  }

  const second = fault === 'second-client'
  return {
    durationMs: second ? 15000 : 12000,
    phases: [
      {
        at: 0,
        stateId: 'l06-start',
        caption: 'TCP 回音：服务器 socket、bind、listen、accept；客户 connect 后 read/write。',
        client: clientIdle,
        server: serverIdle,
        event: second ? 'TCP 场景：稍后第二个客户也会连接' : 'TCP 回音场景开始',
      },
      {
        at: 400,
        stateId: 'l06-tcp-server-socket',
        caption: '服务器 socket(AF_INET, SOCK_STREAM, 0) 得到监听将要使用的描述符 3。',
        client: clientIdle,
        server: side('服务器', 'socket()', '已创建', 'listenfd 3', '未绑定', 'SOCK_STREAM'),
        event: '服务器 socket() → listenfd 3',
      },
      {
        at: 1200,
        stateId: 'l06-tcp-bind',
        caption: 'bind 把监听描述符绑定到端口 8000。',
        client: clientIdle,
        server: side('服务器', 'bind()', '已绑定', 'listenfd 3', '8000', '尚未监听'),
        event: '服务器 bind() 端口 8000',
      },
      {
        at: 2000,
        stateId: 'l06-tcp-listen',
        caption: 'listen 把主动套接字变成被动套接字，backlog 设定已完成连接队列长度。',
        client: clientIdle,
        server: side('服务器', 'listen()', '正在监听', 'listenfd 3', '8000', '等待连接请求'),
        event: '服务器 listen()',
      },
      {
        at: 2800,
        stateId: 'l06-tcp-accept-blocked',
        caption: '服务器阻塞在 accept。此时还没有连接套接字。',
        client: clientIdle,
        server: side('服务器', 'accept()', '阻塞等待', 'listenfd 3', '8000', '已完成队列为空'),
        event: '服务器 accept() 阻塞',
      },
      {
        at: 3600,
        stateId: 'l06-tcp-client-socket',
        caption: '客户创建 TCP 套接字。客户端口由系统分配为 49152。',
        client: side('客户', 'socket()', '已创建', '3', '49152', '尚未连接'),
        server: side('服务器', 'accept()', '阻塞等待', 'listenfd 3', '8000', '等待客户'),
        event: '客户 socket(SOCK_STREAM) → fd 3',
      },
      {
        at: 4400,
        stateId: 'l06-tcp-handshake',
        caption: '客户 connect 发起连接。连接请求、确认和最后确认依次在路上，accept 仍未返回。',
        client: side('客户', 'connect()', '连接建立中', '3', '49152', '等待 connect 返回'),
        server: side('服务器', 'accept()', '阻塞等待', 'listenfd 3', '8000', '内核处理连接'),
        event: '客户 connect()，连接请求发出',
      },
      {
        at: 6400,
        stateId: 'l06-tcp-accept-returned',
        caption: '连接完成后，accept 返回新的连接描述符 4。监听描述符 3 继续留着，多个连接共用端口 8000。',
        client: side('客户', 'connect()', '连接已建立', '3', '49152', '可以 write'),
        server: side('服务器', 'accept()', '已返回', 'connfd 4', '8000', 'listenfd 3 仍在'),
        event: 'accept() 返回 connfd 4，listenfd 3 继续监听',
      },
      {
        at: 7400,
        stateId: 'l06-tcp-write-flight',
        caption: '客户 write 把 “hello” 写入连接套接字。TCP 是字节流，课件提醒实际字节数可能小于期望值。',
        client: side('客户', 'write()', '数据在路上', '3', '49152', '发送 hello'),
        server: side('服务器', 'read()', '等待字节', 'connfd 4', '8000', '在连接套接字上读'),
        event: '客户 write(“hello”)',
      },
      {
        at: 9000,
        stateId: 'l06-tcp-server-read',
        caption: '服务器在 connfd 4 上 read 到 hello，再用同一连接 write 回送。',
        client: side('客户', 'read()', '等待回音', '3', '49152', '回音尚未到达'),
        server: side('服务器', 'read()', '已读到 hello', 'connfd 4', '8000', '准备 write 回送'),
        event: '服务器 read() 得到 hello',
      },
      {
        at: 9800,
        stateId: 'l06-tcp-echo-flight',
        caption: '服务器 write 回送 hello。回音走已建立的连接，不再经过 listen。',
        client: side('客户', 'read()', '等待回音', '3', '49152', '回音在路上'),
        server: side('服务器', 'write()', '回音已发出', 'connfd 4', '8000', '回送到客户'),
        event: '服务器 write() 回送 hello',
      },
      {
        at: 11200,
        stateId: 'l06-tcp-echo-shown',
        caption: second
          ? '第一个客户 read 到回音。监听描述符仍在，第二个客户可以再 connect。'
          : '客户 read 到回音并显示。随后双方 close；TCP 的 close 会发出关闭连接的消息。',
        client: side('客户', 'read()', '已显示 hello', '3', '49152', '一次回音完成'),
        server: side('服务器', 'read()', '本次服务结束', 'connfd 4', '8000', 'listenfd 3 仍监听'),
        event: '客户 read() 显示 hello',
      },
      ...(second
        ? [
            {
              at: 12200,
              stateId: 'l06-tcp-second-connect',
              caption: '第二个客户从端口 49153 connect。第一个连接套接字可以关闭，监听套接字继续 accept。',
              client: side('客户 2', 'connect()', '第二次连接中', '5', '49153', '仍指向端口 8000'),
              server: side('服务器', 'accept()', '再次阻塞', 'listenfd 3', '8000', 'connfd 4 可关闭'),
              event: '第二个客户 connect()，源端口 49153',
            },
            {
              at: 14000,
              stateId: 'l06-tcp-second-accepted',
              caption: 'accept 再次返回新的连接描述符 5。两个连接都使用服务器端口 8000，靠四元组区分。',
              client: side('客户 2', 'connect()', '已连接', '5', '49153', '新的连接套接字'),
              server: side('服务器', 'accept()', '再次返回', 'connfd 5', '8000', 'listenfd 3 仍在'),
              event: 'accept() 返回 connfd 5',
            },
          ]
        : [
            {
              at: 11600,
              stateId: 'l06-tcp-closed',
              caption: '双方 close。连接套接字关闭后，服务器样例回到 accept，继续等下一个客户。',
              client: side('客户', 'close()', '已关闭', '—', '—', '连接结束'),
              server: side('服务器', 'accept()', '再次等待', 'listenfd 3', '8000', '循环服务'),
              event: '双方 close()，服务器回到 accept',
            },
          ]),
    ],
  }
}

export function socketDuration(mode: SocketMode, fault: SocketFault): number {
  return (mode === 'udp' ? udpPhases(fault) : tcpPhases(fault)).durationMs
}

export function allowedFaults(mode: SocketMode): SocketFault[] {
  return mode === 'udp' ? ['none', 'server-unbound'] : ['none', 'connect-before-listen', 'second-client']
}

export function socketView(timeMs: number, mode: SocketMode, fault: SocketFault): SocketView {
  const safeFault = allowedFaults(mode).includes(fault) ? fault : 'none'
  const built = mode === 'udp' ? udpPhases(safeFault) : tcpPhases(safeFault)
  const phase = pickPhase(built.phases, timeMs)
  const packets: SocketPacket[] = []

  if (mode === 'udp' && safeFault === 'none') {
    const req = packet('udp-req', 'hello 到8000', timeMs, 4400, 6000, 'to-server', 168, 'request')
    const rep = packet('udp-rep', 'hello 回49152', timeMs, 7200, 8800, 'to-client', 214, 'reply')
    if (req) packets.push(req)
    if (rep) packets.push(rep)
  } else if (mode === 'udp' && safeFault === 'server-unbound') {
    const req = packet('udp-drop', 'hello 到8000', timeMs, 4000, 6000, 'to-server', 180, 'request', 6000)
    if (req) packets.push(req)
  } else if (mode === 'tcp' && safeFault === 'connect-before-listen') {
    const syn = packet('tcp-syn-fail', '连接请求', timeMs, 3600, 5200, 'to-server', 180, 'control', 5400)
    if (syn) packets.push(syn)
  } else if (mode === 'tcp') {
    const syn = packet('syn', '连接请求', timeMs, 4400, 5000, 'to-server', 132, 'control')
    const synack = packet('synack', '连接确认', timeMs, 5000, 5600, 'to-client', 176, 'control')
    const ack = packet('ack', '确认', timeMs, 5600, 6200, 'to-server', 220, 'control')
    const data = packet('tcp-data', 'hello 发出', timeMs, 7400, 8800, 'to-server', 168, 'request')
    const echo = packet('tcp-echo', 'hello 回送', timeMs, 9800, 11000, 'to-client', 214, 'reply')
    for (const item of [syn, synack, ack, data, echo]) {
      if (item) packets.push(item)
    }
    if (safeFault === 'second-client') {
      const syn2 = packet('syn2', '客户2 连接请求', timeMs, 12200, 13000, 'to-server', 150, 'control')
      const synack2 = packet('synack2', '客户2 连接确认', timeMs, 13000, 13600, 'to-client', 200, 'control')
      if (syn2) packets.push(syn2)
      if (synack2) packets.push(synack2)
    }
  }

  const events = built.phases
    .filter((item) => item.event && timeMs + 1e-6 >= item.at)
    .map((item) => ({ id: `${item.stateId}-${item.at}`, text: item.event as string, at: item.at }))

  return {
    stateId: phase.stateId,
    caption: phase.caption,
    client: phase.client,
    server: phase.server,
    packets,
    events,
    durationMs: built.durationMs,
  }
}
