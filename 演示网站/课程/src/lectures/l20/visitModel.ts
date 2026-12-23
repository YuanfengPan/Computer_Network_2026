export type VisitScenario = 'full' | 'arp-drop' | 'arp-cached'

export interface VisitPacket {
  id: string
  label: string
  detail: string
  x: number
  y: number
  lost: boolean
}

export interface VisitEvent {
  id: string
  text: string
  at: number
}

export interface VisitView {
  stateId: string
  caption: string
  phase: string
  clockLabel: string
  packets: VisitPacket[]
  events: VisitEvent[]
  hostLines: string[]
  switchLines: string[]
  routerLines: string[]
  stackLines: string[]
  pageShown: boolean
  durationMs: number
}

interface Flight {
  id: string
  label: string
  detail: string
  t0: number
  t1: number
  x0: number
  y0: number
  x1: number
  y1: number
  lost?: boolean
  stateId: string
  caption: string
  phase: string
  stack: string[]
}

interface Mark {
  at: number
  stateId: string
  caption: string
  phase: string
  stack: string[]
  event: string
}

const HOST = { x: 120, y: 348 }
const SWITCH = { x: 330, y: 348 }
const ROUTER = { x: 540, y: 348 }
// WAN hops stay on the lower corridor so packet labels do not climb into the router box.
const DNS = { x: 700, y: 348 }
const WEB = { x: 700, y: 348 }

export const VISIT_LAYOUT = { HOST, SWITCH, ROUTER, DNS, WEB }

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t
}

function flight(
  partial: Omit<Flight, 't0' | 't1'> & { start: number; dur: number },
): Flight {
  return {
    ...partial,
    t0: partial.start,
    t1: partial.start + partial.dur,
  }
}

const DISCOVER_STACK = ['DHCP Discover', 'UDP 68→67', 'IP 0.0.0.0 → 255.255.255.255', 'Eth 目的 FF-FF-FF-FF-FF-FF']
const OFFER_STACK = ['DHCP Offer', 'UDP 67→68', 'IP 含自身IP、网关IP、DNS IP', 'Eth 目的 主机 MAC']
const REQUEST_STACK = ['DHCP Request', 'UDP', 'IP', 'Eth 目的 FF-FF-FF-FF-FF-FF']
const ACK_STACK = ['DHCP ACK', 'UDP', 'IP', 'Eth 目的 主机 MAC']
const ARP_Q_STACK = ['ARP query', '无 IP 载荷', 'Eth 广播 FF-FF-FF-FF-FF-FF']
const ARP_R_STACK = ['ARP reply', '内容为路由器接口 MAC', 'Eth 单播给主机']
const DNS_Q_STACK = ['DNS query www.google.com', 'UDP', 'IP 目的 DNS 服务器', 'Eth 目的 网关 MAC']
const DNS_A_STACK = ['DNS reply', 'UDP', 'IP 目的 主机', 'Eth 逐跳改写']
const SYN_STACK = ['TCP SYN', 'TCP', 'IP 目的 64.233.169.105', 'Eth 目的 网关 MAC']
const SYNACK_STACK = ['TCP SYNACK', 'TCP', 'IP 目的 主机', 'Eth 逐跳改写']
const ACKTCP_STACK = ['TCP ACK', 'TCP', 'IP 目的 64.233.169.105', 'Eth 目的 网关 MAC']
const HTTP_Q_STACK = ['HTTP 请求', 'TCP', 'IP 目的 64.233.169.105', 'Eth 目的 网关 MAC']
const HTTP_A_STACK = ['HTTP 响应（Web 页面）', 'TCP', 'IP 目的 主机', 'Eth 逐跳改写']

function hop(
  id: string,
  label: string,
  detail: string,
  start: number,
  from: { x: number; y: number },
  to: { x: number; y: number },
  stateId: string,
  caption: string,
  phase: string,
  stack: string[],
  lost = false,
): Flight {
  return flight({
    id,
    label,
    detail,
    start,
    dur: 1400,
    x0: from.x,
    y0: from.y,
    x1: to.x,
    y1: to.y,
    stateId,
    caption,
    phase,
    stack,
    lost,
  })
}

function buildScript(scenario: VisitScenario): { flights: Flight[]; marks: Mark[]; durationMs: number } {
  const flights: Flight[] = []
  const marks: Mark[] = []
  let t = 0

  const addMark = (stateId: string, caption: string, phase: string, stack: string[], event: string, hold = 700) => {
    marks.push({ at: t, stateId, caption, phase, stack, event })
    t += hold
  }

  addMark(
    'l20-start',
    '笔记本刚连上网线。主机还没有 IP，交换机表为空。下一步用 DHCP 取得自身 IP、网关 IP 和 DNS 服务器 IP。',
    '连网准备',
    ['尚未封装'],
    '主机接入校园网 68.80.2.0/24',
    900,
  )

  const d1 = t
  flights.push(
    hop(
      'discover-1',
      'DHCP Discover',
      '广播 FF-FF-FF-FF-FF-FF',
      d1,
      HOST,
      SWITCH,
      'l20-dhcp-discover-flight',
      'DHCP Discover 经 UDP、IP、以太网封装后发出。以太网目的地址是广播地址 FF-FF-FF-FF-FF-FF。',
      '连网准备',
      DISCOVER_STACK,
    ),
  )
  t = d1 + 1400
  flights.push(
    hop(
      'discover-2',
      'DHCP Discover',
      '交换机泛洪，并逆向学习主机 MAC',
      t,
      SWITCH,
      ROUTER,
      'l20-dhcp-discover-flight',
      '交换机已收到广播并开始泛洪，同时逆向学习主机 MAC。Discover 仍在前往路由器，路由器尚未收到该帧。',
      '连网准备',
      DISCOVER_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-dhcp-discover-arrived',
    '路由器解封装以太网、IP、UDP 头部，得到 DHCP 请求。',
    '连网准备',
    DISCOVER_STACK,
    'DHCP 服务器解封装，得到 Discover',
  )

  flights.push(
    hop(
      'offer-1',
      'DHCP Offer',
      '单播，交换机已有主机表项',
      t,
      ROUTER,
      SWITCH,
      'l20-dhcp-offer-flight',
      'DHCP Offer 带上分配给主机的 IP、第一跳路由器 IP 和 DNS 服务器 IP。帧发往交换机。',
      '连网准备',
      OFFER_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'offer-2',
      'DHCP Offer',
      '正在转发给主机',
      t,
      SWITCH,
      HOST,
      'l20-dhcp-offer-flight',
      '交换机已按 MAC 地址表转发 Offer，并逆向学习路由器 MAC。这一帧仍在前往主机，主机尚未收到 Offer。',
      '连网准备',
      OFFER_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-dhcp-offer-learned',
    '主机从 Offer 看到三项地址，但课件过程还要继续：主机广播 DHCP Request，服务器再用 DHCP ACK 确认。',
    '连网准备',
    OFFER_STACK,
    '主机收到 Offer：自身 IP、网关 IP、DNS IP',
    900,
  )

  flights.push(
    hop(
      'request-1',
      'DHCP Request',
      '广播 FF-FF-FF-FF-FF-FF',
      t,
      HOST,
      SWITCH,
      'l20-dhcp-request-flight',
      '主机接收 Offer 后广播 DHCP Request。',
      '连网准备',
      REQUEST_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'request-2',
      'DHCP Request',
      '正在广播到路由器',
      t,
      SWITCH,
      ROUTER,
      'l20-dhcp-request-flight',
      '交换机正在把 DHCP Request 广播给路由器。路由器尚未解封装这一帧。',
      '连网准备',
      REQUEST_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'ack-1',
      'DHCP ACK',
      '确认地址分配',
      t,
      ROUTER,
      SWITCH,
      'l20-dhcp-ack-flight',
      'DHCP 服务器用 DHCP ACK 确认。',
      '连网准备',
      ACK_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'ack-2',
      'DHCP ACK',
      '正在交给主机',
      t,
      SWITCH,
      HOST,
      'l20-dhcp-ack-flight',
      'DHCP ACK 正在从交换机交给主机。主机仍在等待，尚未收到确认，连网准备还没有完成。',
      '连网准备',
      ACK_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-dhcp-done',
    '主机已获得自身 IP、第一跳路由器 IP 和 DNS 服务器 IP。下一步要发 DNS 查询，先要知道网关接口的 MAC。',
    '连网准备',
    ['DHCP 完成', '主机 IP 68.80.2.101', '网关 68.80.2.1', 'DNS 68.80.0.53'],
    'DHCP 四步完成',
    900,
  )

  if (scenario !== 'arp-cached') {
    flights.push(
      hop(
        'arp-q-1',
        'ARP query',
        '广播查询网关 MAC',
        t,
        HOST,
        SWITCH,
        'l20-arp-query-flight',
        '主机已封装 DNS 查询，但还不知道网关 MAC。它广播 ARP query，询问路由器 IP 对应的 MAC。',
        'ARP',
        ARP_Q_STACK,
      ),
    )
    t += 1400
    flights.push(
      hop(
        'arp-q-2',
        'ARP query',
        '正在广播到路由器',
        t,
        SWITCH,
        ROUTER,
        'l20-arp-query-flight',
        'ARP 查询正在局域网中广播，尚未到达路由器。目的仍是网关 IP，不是 www.google.com。',
        'ARP',
        ARP_Q_STACK,
      ),
    )
    t += 1400
    addMark(
      'l20-arp-query-arrived',
      '路由器收到针对自己 IP 的 ARP 查询，准备单播回复自身 MAC。',
      'ARP',
      ARP_Q_STACK,
      '路由器收到 ARP query',
    )

    if (scenario === 'arp-drop') {
      flights.push(
        hop(
          'arp-r-drop',
          'ARP reply ×',
          '回复在回程丢失',
          t,
          ROUTER,
          SWITCH,
          'l20-arp-reply-dropped',
          'ARP reply 在返回途中丢失。主机仍不知道网关 MAC，因此 DNS 查询发不出去。',
          'ARP',
          ARP_R_STACK,
          true,
        ),
      )
      t += 1600
      addMark(
        'l20-arp-reply-dropped',
        'ARP 回复丢失。主机缓存里没有网关 MAC，DNS、TCP 和 HTTP 都还不能开始。',
        'ARP',
        ['ARP 失败', '网关 MAC 未知', 'DNS 查询未发出'],
        'ARP reply 丢失，过程停在获取网关 MAC 之前',
        2400,
      )
      return { flights, marks, durationMs: t }
    }

    flights.push(
      hop(
        'arp-r-1',
        'ARP reply',
        '路由器 MAC 单播返回',
        t,
        ROUTER,
        SWITCH,
        'l20-arp-reply-flight',
        '路由器单播 ARP reply，内容为自身 MAC 地址。',
        'ARP',
        ARP_R_STACK,
      ),
    )
    t += 1400
    flights.push(
      hop(
        'arp-r-2',
        'ARP reply',
        '正在交给主机',
        t,
        SWITCH,
        HOST,
        'l20-arp-reply-flight',
        'ARP reply 正在交给主机。主机还没有记下网关 MAC，DNS 查询还不能发送。',
        'ARP',
        ARP_R_STACK,
      ),
    )
    t += 1400
    addMark(
      'l20-arp-done',
      'ARP 完成。DNS 查询的 IP 目的地址是 DNS 服务器，以太网目的地址是网关 MAC。',
      'ARP',
      ['ARP 缓存：网关 68.80.2.1 → 路由器 MAC'],
      '主机获得网关 MAC',
    )
  } else {
    addMark(
      'l20-arp-cached',
      '参数改为本地已缓存网关 MAC。主机跳过 ARP 广播，直接把 DNS 查询封装成发给网关的单播帧。',
      'ARP',
      ['使用已有 ARP 缓存', '不再发送 ARP query'],
      'ARP 缓存命中，跳过广播查询',
      1100,
    )
  }

  flights.push(
    hop(
      'dns-q-1',
      'DNS query',
      '单播给网关 MAC',
      t,
      HOST,
      SWITCH,
      'l20-dns-query-flight',
      '封装后的 DNS 查询发往第一跳路由器。以太网目的地址是网关 MAC，IP 目的地址是 DNS 服务器。',
      'DNS',
      DNS_Q_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'dns-q-2',
      'DNS query',
      '交换机按表转发',
      t,
      SWITCH,
      ROUTER,
      'l20-dns-query-flight',
      '交换机正在按 MAC 地址表转发 DNS 查询。这一帧还在前往路由器。',
      'DNS',
      DNS_Q_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-dns-at-router',
    '路由器解封装以太网头部，按路由表把 IP 报文转发往 DNS 服务器。课件写明路由表由 RIP、OSPF、BGP 得到。RIP 与 OSPF 协议细节了解，非考试重点。',
    'DNS',
    DNS_Q_STACK,
    '路由器按路由表转发 DNS 查询',
    1100,
  )
  flights.push(
    hop(
      'dns-q-3',
      'DNS query',
      'IP 不变，链路层地址改写',
      t,
      ROUTER,
      DNS,
      'l20-dns-query-flight',
      '查询正在进入运营商网络 68.80.0.0/13。IP 目的地址保持为 DNS 服务器，链路层地址已改写，查询尚未到达 DNS 服务器。',
      'DNS',
      DNS_Q_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-dns-at-server',
    'DNS 服务器解封装，得到对 www.google.com 的查询。',
    'DNS',
    DNS_Q_STACK,
    'DNS 服务器收到查询',
  )
  flights.push(
    hop(
      'dns-a-1',
      'DNS reply',
      '返回 www.google.com 的 IP',
      t,
      DNS,
      ROUTER,
      'l20-dns-reply-flight',
      'DNS 服务器把 www.google.com 的 IP 地址 64.233.169.105 回复给主机。',
      'DNS',
      DNS_A_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'dns-a-2',
      'DNS reply',
      '路由器改写以太网首部',
      t,
      ROUTER,
      SWITCH,
      'l20-dns-reply-flight',
      '回复经第一跳路由器回到校园网。',
      'DNS',
      DNS_A_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'dns-a-3',
      'DNS reply',
      '正在交给主机',
      t,
      SWITCH,
      HOST,
      'l20-dns-reply-flight',
      'DNS reply 正在交给主机。主机尚未得到 Web 服务器 IP。',
      'DNS',
      DNS_A_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-dns-resolved',
    'DNS 完成。主机打开到 Web 服务器的 TCP 连接，先发送 SYN。',
    'DNS',
    ['www.google.com → 64.233.169.105'],
    '主机得到 64.233.169.105',
  )

  flights.push(
    hop(
      'syn-1',
      'TCP SYN',
      '发往 Web 服务器',
      t,
      HOST,
      SWITCH,
      'l20-tcp-syn-flight',
      '主机发送 TCP SYN，目的 IP 为 64.233.169.105，以太网目的地址仍是网关 MAC。',
      'TCP',
      SYN_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'syn-2',
      'TCP SYN',
      '正在前往第一跳路由器',
      t,
      SWITCH,
      ROUTER,
      'l20-tcp-syn-flight',
      'TCP SYN 正在前往第一跳路由器，尚未到达。',
      'TCP',
      SYN_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'syn-3',
      'TCP SYN',
      '正在路由到 Web 服务器',
      t,
      ROUTER,
      WEB,
      'l20-tcp-syn-flight',
      'TCP SYN 正在被路由到 Web 服务器 64.233.169.105，尚未到达。',
      'TCP',
      SYN_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'synack-1',
      'TCP SYNACK',
      '服务器返回',
      t,
      WEB,
      ROUTER,
      'l20-tcp-synack-flight',
      'Web 服务器返回 TCP SYNACK。',
      'TCP',
      SYNACK_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'synack-2',
      'TCP SYNACK',
      '正在回到校园网',
      t,
      ROUTER,
      SWITCH,
      'l20-tcp-synack-flight',
      'TCP SYNACK 正在经路由器回到交换机，主机尚未收到。',
      'TCP',
      SYNACK_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'synack-3',
      'TCP SYNACK',
      '正在交给主机',
      t,
      SWITCH,
      HOST,
      'l20-tcp-synack-flight',
      'TCP SYNACK 正在交给主机。主机尚未收到，因此还没有发送 ACK。',
      'TCP',
      SYNACK_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'tcp-ack-1',
      'TCP ACK',
      '第三次握手',
      t,
      HOST,
      ROUTER,
      'l20-tcp-ack-flight',
      '主机发送 ACK。这一帧在画面上从主机走向路由器，表示确认正在返回服务器。',
      'TCP',
      ACKTCP_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'tcp-ack-2',
      'TCP ACK',
      '正在前往 Web 服务器',
      t,
      ROUTER,
      WEB,
      'l20-tcp-ack-flight',
      'TCP ACK 正在前往 Web 服务器，尚未到达。连接要等服务器收到 ACK 后才建立。',
      'TCP',
      ACKTCP_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-tcp-established',
    '主机发送 ACK 后，TCP 连接成功建立。随后才能通过该连接发送 HTTP 请求。',
    'TCP',
    ['TCP 已建立', '下一步 HTTP'],
    'TCP 三次握手完成',
    900,
  )

  flights.push(
    hop(
      'http-q-1',
      'HTTP 请求',
      '经已建立的 TCP 连接',
      t,
      HOST,
      ROUTER,
      'l20-http-request-flight',
      '主机通过 TCP 套接字发送 HTTP 请求。封装后的 IP 报文路由到 www.google.com。',
      'HTTP',
      HTTP_Q_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'http-q-2',
      'HTTP 请求',
      '正在前往 Web 服务器',
      t,
      ROUTER,
      WEB,
      'l20-http-request-flight',
      'HTTP 请求正在前往 Web 服务器 64.233.169.105，尚未到达。',
      'HTTP',
      HTTP_Q_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'http-a-1',
      'HTTP 响应',
      '包含 Web 页面',
      t,
      WEB,
      ROUTER,
      'l20-http-response-flight',
      'Web 服务器回复 HTTP 响应，其中包含 Web 页面。',
      'HTTP',
      HTTP_A_STACK,
    ),
  )
  t += 1400
  flights.push(
    hop(
      'http-a-2',
      'HTTP 响应',
      '正在路由回主机',
      t,
      ROUTER,
      HOST,
      'l20-http-response-flight',
      '封装了 HTTP 响应的 IP 报文正在路由回主机。浏览器尚未显示页面。',
      'HTTP',
      HTTP_A_STACK,
    ),
  )
  t += 1400
  addMark(
    'l20-page-displayed',
    '浏览器显示页面。五步结束：DHCP、ARP、DNS、TCP、HTTP。',
    'HTTP',
    ['页面已显示', 'www.google.com'],
    '浏览器显示 www.google.com',
    1600,
  )

  return { flights, marks, durationMs: t }
}

const SCRIPTS: Record<VisitScenario, ReturnType<typeof buildScript>> = {
  full: buildScript('full'),
  'arp-drop': buildScript('arp-drop'),
  'arp-cached': buildScript('arp-cached'),
}

export function visitDuration(scenario: VisitScenario): number {
  return SCRIPTS[scenario].durationMs
}

function activeMark(marks: Mark[], timeMs: number): Mark {
  let current = marks[0]
  for (const mark of marks) {
    if (mark.at <= timeMs) current = mark
    else break
  }
  return current
}

function hostLines(timeMs: number, scenario: VisitScenario, script: ReturnType<typeof buildScript>): string[] {
  const offerAt = script.marks.find((mark) => mark.stateId === 'l20-dhcp-offer-learned')?.at ?? Infinity
  const dhcpDone = script.marks.find((mark) => mark.stateId === 'l20-dhcp-done')?.at ?? Infinity
  const arpDone =
    scenario === 'arp-cached'
      ? (script.marks.find((mark) => mark.stateId === 'l20-arp-cached')?.at ?? Infinity)
      : (script.marks.find((mark) => mark.stateId === 'l20-arp-done')?.at ?? Infinity)
  const dnsDone = script.marks.find((mark) => mark.stateId === 'l20-dns-resolved')?.at ?? Infinity
  const tcpDone = script.marks.find((mark) => mark.stateId === 'l20-tcp-established')?.at ?? Infinity
  const page = script.marks.find((mark) => mark.stateId === 'l20-page-displayed')?.at ?? Infinity
  const lines = ['MAC 00:16:3E:20:00:0A']
  if (timeMs < offerAt) lines.push('IP：尚未获得', '网关 / DNS：未知')
  else if (timeMs < dhcpDone) lines.push('已看到 Offer 三项', '等待 Request / ACK')
  else lines.push('IP 68.80.2.101', '网关 68.80.2.1', 'DNS 68.80.0.53')
  if (timeMs >= dhcpDone && timeMs < arpDone) lines.push('网关 MAC：未知')
  if (timeMs >= arpDone && scenario !== 'arp-drop') lines.push('网关 MAC 已记下')
  if (scenario === 'arp-drop' && timeMs >= (script.marks.find((mark) => mark.stateId === 'l20-arp-reply-dropped')?.at ?? Infinity)) {
    lines.push('网关 MAC：仍未知')
  }
  if (timeMs >= dnsDone) lines.push('Web IP 已解析')
  if (timeMs >= tcpDone) lines.push('TCP：已建立')
  if (timeMs >= page) lines.push('页面：已显示')
  return lines
}

function switchLines(timeMs: number, script: ReturnType<typeof buildScript>): string[] {
  const learnedHost = script.flights.find((item) => item.id === 'discover-2')?.t0 ?? Infinity
  const learnedRouter = script.flights.find((item) => item.id === 'offer-2')?.t0 ?? Infinity
  const lines = ['交换机 MAC 表']
  if (timeMs < learnedHost) lines.push('空表')
  else lines.push('主机 MAC → 端口 1')
  if (timeMs >= learnedRouter) lines.push('路由器 MAC → 端口 2')
  return lines
}

export function visitView(timeMs: number, scenario: VisitScenario): VisitView {
  const script = SCRIPTS[scenario]
  const clamped = Math.min(Math.max(0, timeMs), script.durationMs)
  const flying = script.flights.filter((item) => clamped >= item.t0 && clamped < item.t1 + (item.lost ? 800 : 0))
  const currentFlight = script.flights.find((item) => clamped >= item.t0 && clamped < item.t1)
  const mark = activeMark(script.marks, clamped)
  const stateId = currentFlight?.stateId ?? mark.stateId
  const caption = currentFlight?.caption ?? mark.caption
  const phase = currentFlight?.phase ?? mark.phase
  const stack = currentFlight?.stack ?? mark.stack

  const packets: VisitPacket[] = flying.map((item) => {
    const span = Math.max(1, item.t1 - item.t0)
    const raw = (Math.min(clamped, item.t1) - item.t0) / span
    const progress = item.lost ? Math.min(raw, 0.72) : raw
    const lostNow = Boolean(item.lost && clamped >= item.t0 + span * 0.72)
    return {
      id: item.id,
      label: lostNow ? `${item.label}` : item.label,
      detail: lostNow ? '丢失 ×' : item.detail,
      x: lerp(item.x0, item.x1, progress),
      y: lerp(item.y0, item.y1, progress) - 36,
      lost: lostNow,
    }
  })

  const events: VisitEvent[] = []
  for (const markItem of script.marks) {
    if (markItem.at <= clamped) events.push({ id: `m-${markItem.stateId}-${markItem.at}`, text: markItem.event, at: markItem.at })
  }
  for (const item of script.flights) {
    if (item.t0 <= clamped) {
      events.push({
        id: `f-${item.id}`,
        text: item.lost && clamped >= item.t0 + (item.t1 - item.t0) * 0.72 ? `${item.label} 丢失` : `${item.label}：${item.detail}`,
        at: item.t0,
      })
    }
  }
  events.sort((a, b) => a.at - b.at)

  const pageShown = script.marks.some((item) => item.stateId === 'l20-page-displayed' && item.at <= clamped)

  return {
    stateId,
    caption,
    phase,
    clockLabel: `过程时钟 ${(clamped / 1000).toFixed(1)} 秒`,
    packets,
    events,
    hostLines: hostLines(clamped, scenario, script),
    switchLines: switchLines(clamped, script),
    routerLines: [
      '运行 DHCP',
      '接口 68.80.2.1',
      'MAC …00:01',
      clamped >= (script.marks.find((item) => item.stateId === 'l20-dns-at-router')?.at ?? Infinity)
        ? '按路由表转发 IP'
        : scenario === 'arp-drop' && timeMs >= (script.marks.find((mark) => mark.stateId === 'l20-arp-reply-dropped')?.at ?? Infinity)
          ? 'DNS 尚未开始'
          : '等待后续报文',
    ],
    stackLines: stack,
    pageShown,
    durationMs: script.durationMs,
  }
}
