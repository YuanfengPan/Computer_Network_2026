export const INTERNET_DURATION_MS = 18000

export type InternetScene = 'global' | 'china'

export interface GrowthNode {
  id: string
  label: string
  x: number
  y: number
  year: number
  yearOnSlide: boolean
  eventText: string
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
  { id: 'ucla', label: 'UCLA', x: 90, y: 210, year: 1969, yearOnSlide: true, eventText: '1969 年节点出现：UCLA' },
  { id: 'sri', label: 'SRI', x: 170, y: 120, year: 1969, yearOnSlide: true, eventText: '1969 年节点出现：SRI' },
  { id: 'ucsb', label: 'UCSB', x: 120, y: 280, year: 1969, yearOnSlide: true, eventText: '1969 年节点出现：UCSB' },
  { id: 'utah', label: 'Utah', x: 250, y: 190, year: 1969, yearOnSlide: true, eventText: '1969 年节点出现：Utah' },
  { id: 'sites', label: '更多站点', x: 430, y: 250, year: 1972, yearOnSlide: true, eventText: '1972 年底约 24 个站点' },
  { id: 'tcp', label: 'TCP/IP', x: 400, y: 150, year: 1983, yearOnSlide: true, eventText: '1983 年 ARPANET 采用 TCP/IP' },
  { id: 'eu', label: '欧洲', x: 470, y: 310, year: 1985, yearOnSlide: false, eventText: '80 年代中期节点出现：欧洲' },
  { id: 'nsf', label: 'NSF', x: 560, y: 150, year: 1990, yearOnSlide: true, eventText: '1990 年 ARPANET 退役并移交 NSF' },
  { id: 'www', label: 'WWW', x: 600, y: 300, year: 1993, yearOnSlide: true, eventText: '1993 年起：WWW' },
  { id: 'mobile', label: '移动网', x: 340, y: 90, year: 2000, yearOnSlide: true, eventText: '2000 年起：移动互联网' },
  { id: 'dc', label: '数据中心', x: 620, y: 80, year: 2006, yearOnSlide: true, eventText: '2006 年起：数据中心网络' },
]

const GLOBAL_LINKS: GrowthLink[] = [
  { from: 'ucla', to: 'sri', year: 1969 },
  { from: 'ucla', to: 'ucsb', year: 1969 },
  { from: 'sri', to: 'utah', year: 1969 },
  { from: 'ucla', to: 'utah', year: 1970 },
  { from: 'utah', to: 'sites', year: 1972 },
  { from: 'sri', to: 'tcp', year: 1983 },
  { from: 'sites', to: 'eu', year: 1985 },
  { from: 'tcp', to: 'nsf', year: 1990 },
  { from: 'eu', to: 'www', year: 1993 },
  { from: 'tcp', to: 'mobile', year: 2000 },
  { from: 'www', to: 'dc', year: 2006 },
  { from: 'mobile', to: 'dc', year: 2006 },
]

const CHINA_NODES: GrowthNode[] = [
  { id: 'bj', label: '北京', x: 150, y: 170, year: 1987, yearOnSlide: true, eventText: '1987 年节点出现：北京' },
  { id: 'de', label: '德国', x: 560, y: 250, year: 1987, yearOnSlide: true, eventText: '1987 年节点出现：德国' },
  { id: 'line', label: '64K专线', x: 340, y: 210, year: 1994, yearOnSlide: true, eventText: '1994 年节点出现：64K专线' },
  {
    id: 'cstnet',
    label: 'CSTNET',
    x: 120,
    y: 310,
    year: 1994.4,
    yearOnSlide: false,
    eventText: '节点出现：CSTNET（课件未给出建网年份）',
  },
  {
    id: 'cernet',
    label: 'CERNET',
    x: 240,
    y: 330,
    year: 1995.2,
    yearOnSlide: false,
    eventText: '节点出现：CERNET（课件未给出建网年份）',
  },
  {
    id: 'chinanet',
    label: 'CHINANET',
    x: 370,
    y: 330,
    year: 1996,
    yearOnSlide: false,
    eventText: '节点出现：CHINANET（课件未给出建网年份）',
  },
  {
    id: 'unicom',
    label: 'UNINET',
    x: 500,
    y: 320,
    year: 1996.8,
    yearOnSlide: false,
    eventText: '节点出现：UNINET（课件未给出建网年份）',
  },
  {
    id: 'cmnet',
    label: 'CMNET',
    x: 630,
    y: 310,
    year: 1997.6,
    yearOnSlide: false,
    eventText: '节点出现：CMNET（课件未给出建网年份）',
  },
  { id: 'g3', label: '3G', x: 250, y: 80, year: 2009, yearOnSlide: true, eventText: '2009 年节点出现：3G' },
  { id: 'g4', label: '4G', x: 360, y: 70, year: 2013, yearOnSlide: true, eventText: '2013 年节点出现：4G' },
  { id: 'g5', label: '5G', x: 470, y: 80, year: 2019, yearOnSlide: true, eventText: '2019 年节点出现：5G' },
]

const CHINA_LINKS: GrowthLink[] = [
  { from: 'bj', to: 'de', year: 1987 },
  { from: 'bj', to: 'line', year: 1994 },
  { from: 'line', to: 'de', year: 1994 },
  { from: 'bj', to: 'cstnet', year: 1994.4 },
  { from: 'bj', to: 'cernet', year: 1995.2 },
  { from: 'line', to: 'chinanet', year: 1996 },
  { from: 'chinanet', to: 'unicom', year: 1996.8 },
  { from: 'unicom', to: 'cmnet', year: 1997.6 },
  { from: 'cernet', to: 'g3', year: 2009 },
  { from: 'g3', to: 'g4', year: 2013 },
  { from: 'g4', to: 'g5', year: 2019 },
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
    if (year < 2009) return '1994 年通过 64K 专线实现全功能接入。五大网络 CSTNET、CERNET、CHINANET、UNINET、CMNET 的名称见课件，建网年份课件未给出。'
    if (year < 2019) return '2009 年三大运营商获得 3G 牌照；2013 年获得 4G 牌照。节点和链路随年份继续增加。'
    return '2019 年三大运营商和中国广电获得 5G 商用牌照。节点和链路随年份继续增加。'
  }
  if (year < 1969) return '1969 年以前，分组交换实验网络尚未连成 ARPANET。'
  if (year < 1972) return '1969 年 ARPANET 诞生，最初四个节点是 UCLA、SRI、UCSB、Utah，采用分组交换。'
  if (year < 1983) return '1972 年底约 24 个站点。70 年代开始把各个小网络互相连接。'
  if (year < 1990) return '1983 年 ARPANET 采用 TCP/IP。这是互联网诞生的另一种说法。'
  if (year < 1993) return '1990 年 ARPANET 退役并移交 NSF。1995 年 NSF 网络退役，互联网完全商业化。'
  if (year < 2000) return '90 年代 WWW 出现，互联网开始爆炸式增长。'
  if (year < 2006) return '2000 年起进入移动互联网。'
  return '2006 年起出现数据中心网络，并继续以 TCP/IP 为根基扩展。'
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
