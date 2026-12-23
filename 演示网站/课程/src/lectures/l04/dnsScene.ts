import { flightPoint } from './motion'

export type DnsMode = 'iterative' | 'recursive'
export type MailMode = 'smtp' | 'pop3' | 'imap'
export type Lecture04Mode = 'dns' | 'mail'

export const DNS_NODES = {
  host: { x: 78, y: 228 },
  local: { x: 246, y: 228 },
  root: { x: 400, y: 62 },
  tld: { x: 528, y: 142 },
  auth: { x: 646, y: 246 },
} as const

export const DNS_NODE_BOX = { halfW: 68, halfH: 32 }
export const DNS_PACKET = { halfW: 72, halfH: 14 }

const HOST = DNS_NODES.host
const LOCAL = DNS_NODES.local
const ROOT = DNS_NODES.root
const TLD = DNS_NODES.tld
const AUTH = DNS_NODES.auth

function overlapsNode(x: number, y: number, node: { x: number; y: number }): boolean {
  const gap = 6
  return (
    x + DNS_PACKET.halfW + gap > node.x - DNS_NODE_BOX.halfW &&
    x - DNS_PACKET.halfW - gap < node.x + DNS_NODE_BOX.halfW &&
    y + DNS_PACKET.halfH + gap > node.y - DNS_NODE_BOX.halfH &&
    y - DNS_PACKET.halfH - gap < node.y + DNS_NODE_BOX.halfH
  )
}

function clampDnsPacket(x: number, y: number): { x: number; y: number } {
  return {
    x: Math.min(720 - DNS_PACKET.halfW - 4, Math.max(DNS_PACKET.halfW + 4, x)),
    y: Math.min(286 - DNS_PACKET.halfH, Math.max(DNS_PACKET.halfH + 4, y)),
  }
}

export function clearDnsPacket(x: number, y: number): { x: number; y: number } {
  const nodes = Object.values(DNS_NODES)
  const free = (px: number, py: number) => nodes.every((node) => !overlapsNode(px, py, node))
  const start = clampDnsPacket(x, y)
  if (free(start.x, start.y)) return start
  for (let radius = 4; radius <= 200; radius += 4) {
    const candidates = [
      [x, y - radius],
      [x, y + radius],
      [x - radius, y - radius],
      [x + radius, y - radius],
      [x - radius, y],
      [x + radius, y],
      [x - radius, y + radius],
      [x + radius, y + radius],
    ]
    for (const [cx, cy] of candidates) {
      const placed = clampDnsPacket(cx, cy)
      if (free(placed.x, placed.y)) return placed
    }
  }
  return start
}

export interface DnsPacket {
  id: string
  label: string
  x: number
  y: number
}

export interface DnsScene {
  durationMs: number
  caption: string
  stateId: string
  host: string
  local: string
  root: string
  tld: string
  auth: string
  packets: DnsPacket[]
  events: { id: string; text: string; at: number }[]
  cacheLeftMs: number | null
}

interface Hop {
  id: string
  label: string
  t0: number
  t1: number
  from: { x: number; y: number }
  to: { x: number; y: number }
  event: string
}

function playHops(timeMs: number, hops: Hop[]): DnsPacket[] {
  return hops.flatMap((hop) => {
    const point = flightPoint(timeMs, hop.t0, hop.t1, hop.from, hop.to)
    if (!point) return []
    const placed = clearDnsPacket(point.x, point.y)
    return [{ id: hop.id, label: hop.label, x: placed.x, y: placed.y }]
  })
}

export function buildDnsScene(mode: DnsMode, cacheOn: boolean, cached: boolean, timeMs: number): DnsScene {
  if (cacheOn && cached) {
    const hops: Hop[] = [
      { id: 'q', label: '递归查询 y.abc.com', t0: 0, t1: 500, from: HOST, to: LOCAL, event: '主机向本地 DNS 递归查询' },
      { id: 'a', label: '缓存命中 A 记录', t0: 700, t1: 1200, from: LOCAL, to: HOST, event: '本地 DNS 直接返回缓存中的 IP，不再询问根服务器' },
    ]
    const durationMs = 1400
    return {
      durationMs,
      caption:
        timeMs >= durationMs
          ? '缓存命中：本地 DNS 用上次结果回答。课件典型存放时间是 48 小时，到期后必须重新查询。'
          : '缓存打开且已有记录：查询停在本地 DNS。',
      stateId: timeMs >= 700 && timeMs < 1200 ? 'l04-dns-cache-hit' : timeMs >= durationMs ? 'l04-dns-cache-done' : 'l04-dns-cache-ask',
      host: timeMs >= 1200 ? '得到 IP' : '等待本地',
      local: '已缓存该域名',
      root: '本次未访问',
      tld: '本次未访问',
      auth: '本次未访问',
      packets: playHops(timeMs, hops),
      events: hops.filter((hop) => timeMs >= hop.t0).map((hop) => ({ id: hop.id, text: hop.event, at: hop.t0 })),
      cacheLeftMs: Math.max(0, 4800 - timeMs),
    }
  }

  if (mode === 'iterative') {
    const hops: Hop[] = [
      { id: '1', label: '递归：查 y.abc.com', t0: 0, t1: 400, from: HOST, to: LOCAL, event: '主机到本地 DNS 使用递归查询' },
      { id: '2', label: '迭代：问根', t0: 500, t1: 900, from: LOCAL, to: ROOT, event: '本地 DNS 向根服务器迭代查询' },
      { id: '3', label: '去问 .com', t0: 950, t1: 1350, from: ROOT, to: LOCAL, event: '根服务器返回顶级域服务器地址，不直接给主机 IP' },
      { id: '4', label: '迭代：问 .com', t0: 1450, t1: 1850, from: LOCAL, to: TLD, event: '本地 DNS 再问顶级域服务器' },
      { id: '5', label: '去问权威', t0: 1900, t1: 2300, from: TLD, to: LOCAL, event: '顶级域返回权威服务器地址' },
      { id: '6', label: '迭代：问权威', t0: 2400, t1: 2800, from: LOCAL, to: AUTH, event: '本地 DNS 询问权威服务器' },
      { id: '7', label: 'A 记录', t0: 2850, t1: 3250, from: AUTH, to: LOCAL, event: '权威服务器返回 IP' },
      { id: '8', label: '回答主机', t0: 3350, t1: 3800, from: LOCAL, to: HOST, event: '本地 DNS 把结果递归回答给主机，并可写入缓存' },
    ]
    const durationMs = 4000
    let local = '等待查询'
    if (timeMs >= 3800) local = '可写入缓存'
    else if (timeMs >= 3250) local = '持有 A 记录'
    else if (timeMs >= 2300) local = '已知权威地址'
    else if (timeMs >= 1350) local = '已知 .com 地址'
    else if (timeMs >= 400) local = '开始迭代'
    return {
      durationMs,
      caption:
        timeMs >= durationMs
          ? '迭代解析结束：本地 DNS 自己继续问根、顶级域和权威。打开缓存后再查一次，可以看到命中。'
          : '默认场景按课件：主机到本地 DNS 递归，本地 DNS 之上迭代。',
      stateId:
        timeMs >= 950 && timeMs < 1350
          ? 'l04-iterative-root-referral'
          : timeMs >= durationMs
            ? 'l04-iterative-done'
            : 'l04-iterative-running',
      host: timeMs >= 3800 ? '得到 IP' : '递归等待',
      local,
      root: timeMs >= 900 && timeMs < 1350 ? '返回 TLD 地址' : '知道全部 TLD',
      tld: timeMs >= 1850 && timeMs < 2300 ? '返回权威地址' : '管理二级域',
      auth: timeMs >= 2800 ? '返回 A 记录' : '保存区数据',
      packets: playHops(timeMs, hops),
      events: hops.filter((hop) => timeMs >= hop.t0).map((hop) => ({ id: hop.id, text: hop.event, at: hop.t0 })),
      cacheLeftMs: null,
    }
  }

  const hops: Hop[] = [
    { id: '1', label: '递归查询', t0: 0, t1: 350, from: HOST, to: LOCAL, event: '主机请求本地 DNS 做递归查询' },
    { id: '2', label: '本地继续问根', t0: 400, t1: 800, from: LOCAL, to: ROOT, event: '本地 DNS 不知道答案，替主机继续问根' },
    { id: '3', label: '根再问 TLD', t0: 850, t1: 1250, from: ROOT, to: TLD, event: '根服务器替请求者继续向顶级域查询' },
    { id: '4', label: 'TLD 再问权威', t0: 1300, t1: 1700, from: TLD, to: AUTH, event: '顶级域继续向权威服务器查询' },
    { id: '5', label: '权威回答', t0: 1750, t1: 2150, from: AUTH, to: TLD, event: '权威返回答案' },
    { id: '6', label: '答案回到根', t0: 2200, t1: 2600, from: TLD, to: ROOT, event: '答案沿递归路径返回' },
    { id: '7', label: '答案回到本地', t0: 2650, t1: 3050, from: ROOT, to: LOCAL, event: '根把最终结果交回本地 DNS' },
    { id: '8', label: '回答主机', t0: 3100, t1: 3500, from: LOCAL, to: HOST, event: '主机只等待，不再自己询问其他服务器' },
  ]
  const durationMs = 3700
  return {
    durationMs,
    caption:
      timeMs >= durationMs
        ? '递归查询结束：不知道答案的服务器替请求者继续查，请求者无需额外操作。'
        : '递归查询：中间服务器代为继续询问，答案再沿原路返回。',
    stateId: timeMs >= 1300 && timeMs < 1700 ? 'l04-recursive-tld-asks-auth' : timeMs >= durationMs ? 'l04-recursive-done' : 'l04-recursive-running',
    host: timeMs >= 3500 ? '得到 IP' : '只等待本地',
    local: timeMs >= 3050 ? '收到最终答案' : '代替主机查询',
    root: timeMs >= 800 ? '代为继续查' : '等待',
    tld: timeMs >= 1250 ? '代为继续查' : '等待',
    auth: timeMs >= 1700 ? '给出 A 记录' : '等待',
    packets: playHops(timeMs, hops),
    events: hops.filter((hop) => timeMs >= hop.t0).map((hop) => ({ id: hop.id, text: hop.event, at: hop.t0 })),
    cacheLeftMs: null,
  }
}

export interface MailScene {
  durationMs: number
  caption: string
  stateId: string
  aliceUa: string
  aliceSrv: string
  bobSrv: string
  bobUa: string
  packets: DnsPacket[]
  events: { id: string; text: string; at: number }[]
  mailbox: string
}

export const MAIL_NODES = {
  aliceUa: { x: 86, y: 176 },
  aliceSrv: { x: 252, y: 176 },
  bobSrv: { x: 468, y: 176 },
  bobUa: { x: 634, y: 176 },
} as const

export const MAIL_NODE_BOX = { halfW: 70, halfH: 34 }
export const MAIL_PACKET = { halfW: 68, halfH: 14 }
const MAIL_LANE_Y = 92

const AUA = MAIL_NODES.aliceUa
const AS = MAIL_NODES.aliceSrv
const BS = MAIL_NODES.bobSrv
const BUA = MAIL_NODES.bobUa

function placeMailPacket(x: number): { x: number; y: number } {
  const nodes = Object.values(MAIL_NODES)
  let px = x
  const py = MAIL_LANE_Y
  for (const node of nodes) {
    const gap = 6
    const hit =
      px + MAIL_PACKET.halfW + gap > node.x - MAIL_NODE_BOX.halfW &&
      px - MAIL_PACKET.halfW - gap < node.x + MAIL_NODE_BOX.halfW &&
      py + MAIL_PACKET.halfH + gap > node.y - MAIL_NODE_BOX.halfH &&
      py - MAIL_PACKET.halfH - gap < node.y + MAIL_NODE_BOX.halfH
    if (hit) {
      const left = node.x - MAIL_NODE_BOX.halfW - MAIL_PACKET.halfW - 8
      const right = node.x + MAIL_NODE_BOX.halfW + MAIL_PACKET.halfW + 8
      px = Math.abs(px - left) <= Math.abs(px - right) ? left : right
    }
  }
  px = Math.min(720 - MAIL_PACKET.halfW - 4, Math.max(MAIL_PACKET.halfW + 4, px))
  return { x: px, y: py }
}

export function buildMailScene(mode: MailMode, timeMs: number): MailScene {
  const hops: Hop[] = [
    { id: 'submit', label: '提交邮件', t0: 0, t1: 400, from: AUA, to: AS, event: 'Alice 的用户代理把邮件交给她的邮件服务器' },
    { id: '220', label: '220 就绪', t0: 500, t1: 850, from: BS, to: AS, event: 'Bob 的服务器返回 220' },
    { id: 'helo', label: 'HELO', t0: 900, t1: 1250, from: AS, to: BS, event: 'SMTP 客户端发送 HELO' },
    { id: 'mail', label: 'MAIL FROM', t0: 1300, t1: 1650, from: AS, to: BS, event: 'MAIL FROM 声明发件人' },
    { id: 'rcpt', label: 'RCPT TO', t0: 1700, t1: 2050, from: AS, to: BS, event: 'RCPT TO 声明收件人' },
    { id: 'data', label: 'DATA 正文', t0: 2100, t1: 2550, from: AS, to: BS, event: 'DATA 传送邮件，以单独一行的点结束' },
    { id: '250', label: '250 接受', t0: 2600, t1: 2950, from: BS, to: AS, event: '服务器返回 250 Message accepted' },
  ]
  const retrieve: Hop[] =
    mode === 'smtp'
      ? []
      : mode === 'pop3'
        ? [
            { id: 'user', label: 'USER / PASS', t0: 3200, t1: 3600, from: BUA, to: BS, event: 'POP3 认证阶段：USER 与 PASS' },
            { id: 'retr', label: 'RETR 取信', t0: 3700, t1: 4150, from: BS, to: BUA, event: 'POP3 事务阶段把邮件取到用户代理' },
            { id: 'quit', label: 'QUIT 更新', t0: 4250, t1: 4600, from: BUA, to: BS, event: 'QUIT 进入更新阶段，可删除已取走的邮件' },
          ]
        : [
            { id: 'imap', label: 'IMAP 读取', t0: 3200, t1: 3700, from: BUA, to: BS, event: 'IMAP 在端口 143 读取邮件' },
            { id: 'keep', label: '邮件仍留在服务器', t0: 3800, t1: 4250, from: BS, to: BUA, event: 'IMAP 不要求用户把邮件取走，服务器继续保存' },
          ]
  const all = [...hops, ...retrieve]
  const durationMs = mode === 'smtp' ? 3100 : mode === 'pop3' ? 4800 : 4500
  const delivered = timeMs >= 2950
  let mailbox = 'Bob 邮箱为空'
  if (delivered && mode === 'pop3' && timeMs >= 4600) mailbox = 'POP3 更新后邮件已从服务器取走'
  else if (delivered) mailbox = '邮件已在 Bob 邮箱'
  const bobSrvStatus =
    delivered && mode === 'pop3' && timeMs >= 4600 ? '邮件已取走' : delivered ? '邮箱已有邮件' : '邮箱为空'
  return {
    durationMs,
    caption:
      mode === 'smtp'
        ? timeMs >= durationMs
          ? 'SMTP 投递结束。取信是拉操作，SMTP 是推协议，所以还要用 POP3、IMAP 或 Webmail。'
          : 'SMTP 用 TCP 端口 25，把邮件从 Alice 的服务器推到 Bob 的服务器。'
        : mode === 'pop3'
          ? '先播放 SMTP 投递，再进入 POP3 收取。POP3 端口 110，分认证、事务、更新三阶段。'
          : '先播放 SMTP 投递，再进入 IMAP 读取。IMAP 把邮件留在服务器上。',
    stateId:
      timeMs >= 2600 && timeMs < 2950
        ? 'l04-smtp-250'
        : mode === 'imap' && timeMs >= 4250
          ? 'l04-imap-kept'
          : mode === 'pop3' && timeMs >= 4600
            ? 'l04-pop3-done'
            : timeMs >= durationMs
              ? 'l04-mail-done'
              : 'l04-mail-running',
    aliceUa: timeMs >= 400 ? '已提交' : '撰写邮件',
    aliceSrv: timeMs >= 2950 ? 'SMTP 发送完成' : '输出队列',
    bobSrv: bobSrvStatus,
    bobUa: mode === 'smtp' ? '尚未取信' : timeMs >= 3700 ? '已看到邮件' : '准备收取',
    packets: playHops(timeMs, all).map((packet) => {
      const placed = placeMailPacket(packet.x)
      return { ...packet, x: placed.x, y: placed.y }
    }),
    events: all.filter((hop) => timeMs >= hop.t0).map((hop) => ({ id: hop.id, text: hop.event, at: hop.t0 })),
    mailbox,
  }
}
