export const INTERNET_DURATION_MS = 18000

export type InternetScene = 'global' | 'china'

export interface GrowthNode {
  id: string
  label: string
  x: number
  y: number
  year: number
}

export interface GrowthLink {
  from: string
  to: string
  year: number
}

export interface GrowthFrame {
  year: number
  scene: InternetScene
  nodes: Array<GrowthNode & { visible: boolean; justAppeared: boolean }>
  links: Array<GrowthLink & { progress: number }>
  caption: string
  stateId: string
  clockLabel: string
}

const GLOBAL_NODES: GrowthNode[] = [
  { id: 'ucla', label: 'UCLA', x: 90, y: 210, year: 1969 },
  { id: 'sri', label: 'SRI', x: 170, y: 120, year: 1969 },
  { id: 'ucsb', label: 'UCSB', x: 120, y: 280, year: 1969 },
  { id: 'utah', label: 'Utah', x: 250, y: 190, year: 1969 },
  { id: 'bbn', label: 'BBN', x: 520, y: 140, year: 1972 },
  { id: 'mit', label: 'MIT', x: 560, y: 220, year: 1972 },
  { id: 'rand', label: 'RAND', x: 300, y: 260, year: 1972 },
  { id: 'nsf', label: 'NSF', x: 400, y: 160, year: 1983 },
  { id: 'eu', label: '欧洲', x: 470, y: 300, year: 1986 },
  { id: 'www', label: 'WWW', x: 600, y: 300, year: 1993 },
  { id: 'mobile', label: '移动网', x: 340, y: 90, year: 2007 },
  { id: 'dc', label: '数据中心', x: 620, y: 90, year: 2010 },
]

const GLOBAL_LINKS: GrowthLink[] = [
  { from: 'ucla', to: 'sri', year: 1969 },
  { from: 'ucla', to: 'ucsb', year: 1969 },
  { from: 'sri', to: 'utah', year: 1969 },
  { from: 'ucla', to: 'utah', year: 1970 },
  { from: 'sri', to: 'bbn', year: 1972 },
  { from: 'ucla', to: 'rand', year: 1972 },
  { from: 'bbn', to: 'mit', year: 1972 },
  { from: 'utah', to: 'nsf', year: 1983 },
  { from: 'nsf', to: 'mit', year: 1983 },
  { from: 'rand', to: 'eu', year: 1986 },
  { from: 'mit', to: 'www', year: 1993 },
  { from: 'eu', to: 'www', year: 1995 },
  { from: 'nsf', to: 'mobile', year: 2007 },
  { from: 'www', to: 'dc', year: 2010 },
  { from: 'mobile', to: 'dc', year: 2014 },
]

const CHINA_NODES: GrowthNode[] = [
  { id: 'bj', label: '北京', x: 180, y: 160, year: 1987 },
  { id: 'de', label: '德国', x: 520, y: 140, year: 1987 },
  { id: 'line', label: '64K专线', x: 340, y: 230, year: 1994 },
  { id: 'cstnet', label: 'CSTNET', x: 140, y: 280, year: 1994 },
  { id: 'cernet', label: 'CERNET', x: 260, y: 310, year: 1995 },
  { id: 'chinanet', label: 'CHINANET', x: 400, y: 310, year: 1995 },
  { id: 'unicom', label: 'UNINET', x: 530, y: 280, year: 1996 },
  { id: 'cmnet', label: 'CMNET', x: 600, y: 200, year: 2000 },
  { id: 'g3', label: '3G', x: 300, y: 90, year: 2009 },
  { id: 'g5', label: '5G', x: 470, y: 80, year: 2019 },
]

const CHINA_LINKS: GrowthLink[] = [
  { from: 'bj', to: 'de', year: 1987 },
  { from: 'bj', to: 'line', year: 1994 },
  { from: 'line', to: 'de', year: 1994 },
  { from: 'bj', to: 'cstnet', year: 1994 },
  { from: 'bj', to: 'cernet', year: 1995 },
  { from: 'line', to: 'chinanet', year: 1995 },
  { from: 'chinanet', to: 'unicom', year: 1996 },
  { from: 'unicom', to: 'cmnet', year: 2000 },
  { from: 'cernet', to: 'g3', year: 2009 },
  { from: 'cmnet', to: 'g5', year: 2019 },
]

export function yearAt(timeMs: number, scene: InternetScene, durationMs = INTERNET_DURATION_MS): number {
  const t = Math.min(1, Math.max(0, timeMs / Math.max(1, durationMs)))
  if (scene === 'china') return 1986 + t * (2020 - 1986)
  return 1968 + t * (2020 - 1968)
}

function linkProgress(year: number, born: number): number {
  if (year < born) return 0
  return Math.min(1, (year - born) / 0.6)
}

export function internetStateId(year: number, scene: InternetScene): string {
  if (scene === 'global' && year >= 1969 && year < 1972) return 'internet-1969-four-nodes'
  if (scene === 'global' && year >= 1983 && year < 1990) return 'internet-1983-tcpip'
  if (scene === 'china' && year >= 1987 && year < 1994) return 'china-1987-email'
  if (scene === 'china' && year >= 1994 && year < 1996) return 'china-1994-full-access'
  return scene === 'global' ? 'internet-growing' : 'china-growing'
}

function captionFor(year: number, scene: InternetScene): string {
  if (scene === 'china') {
    if (year < 1987) return '中国尚未发出第一封电子邮件。年份时钟随播放连续前进。'
    if (year < 1994) return '1987 年建成第一个电子邮件节点，北京向德国发出第一封邮件：“越过长城，走向世界”。'
    if (year < 2009) return '1994 年通过 64K 专线实现全功能接入。随后出现 CSTNET、CERNET、CHINANET 等网络。'
    return '2009 年三大运营商获得 3G 牌照；2019 年获得 5G 商用牌照。节点和链路随年份继续增加。'
  }
  if (year < 1969) return '1969 年以前，分组交换实验网络尚未连成 ARPANET。'
  if (year < 1972) return '1969 年 ARPANET 诞生，最初四个节点是 UCLA、SRI、UCSB、Utah，采用分组交换。'
  if (year < 1983) return '1972 年底约 24 个站点。70 年代开始把各个小网络互相连接。'
  if (year < 1990) return '1983 年 ARPANET 采用 TCP/IP。这是互联网诞生的另一种说法。'
  if (year < 1993) return '1990 年 ARPANET 退役并移交 NSF。1995 年 NSF 网络退役，互联网完全商业化。'
  if (year < 2007) return '90 年代 WWW 出现，互联网开始爆炸式增长。'
  return '21 世纪进入移动互联网、数据中心网络，并继续以 TCP/IP 为根基扩展。'
}

export function internetFrame(
  timeMs: number,
  scene: InternetScene,
  durationMs = INTERNET_DURATION_MS,
): GrowthFrame {
  const year = yearAt(timeMs, scene, durationMs)
  const nodes = (scene === 'china' ? CHINA_NODES : GLOBAL_NODES).map((node) => ({
    ...node,
    visible: year >= node.year,
    justAppeared: year >= node.year && year < node.year + 0.45,
  }))
  const links = (scene === 'china' ? CHINA_LINKS : GLOBAL_LINKS).map((link) => ({
    ...link,
    progress: linkProgress(year, link.year),
  }))
  return {
    year,
    scene,
    nodes,
    links,
    caption: captionFor(year, scene),
    stateId: internetStateId(year, scene),
    clockLabel: `年份 ${year.toFixed(1)}`,
  }
}

export function visibleNodeIds(frame: GrowthFrame): string[] {
  return frame.nodes.filter((node) => node.visible).map((node) => node.id)
}
