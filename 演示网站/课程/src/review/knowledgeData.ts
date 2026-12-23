export interface KnowledgeGuide {
  id: string
  title: string
  file: string
  coverage: string
  lecturePath: string
  notes: string[]
}

export const KNOWLEDGE_SOURCE_NOTE =
  '知识清单按对应课件整理，用来核对有没有漏点。讲解以课件为准；清单里多出来的扩展写法不能当成新的讲义。'

export const KNOWLEDGE_GUIDES: KnowledgeGuide[] = [
  {
    id: '01',
    title: '课程介绍',
    file: '复习资料/知识清单/01_第一讲_课程介绍/知识清单.pdf',
    coverage: '课程组织与考核、通信网与计算机网、发展历史、安全与治理、标准化组织。',
    lecturePath: '/lectures/01',
    notes: ['本讲多为课程说明与背景，期末范围以大纲列出的网络基础及各层内容为准。'],
  },
  {
    id: '02',
    title: '网络基础知识',
    file: '复习资料/知识清单/02_第一讲_网络基础知识/知识清单.pdf',
    coverage: '边缘、接入、核心，分组交换与电路交换，性能指标，协议与分层。',
    lecturePath: '/lectures/02',
    notes: ['接入网只需了解各类接入方式在物理介质上的区别，具体细节大纲标明不考。'],
  },
  {
    id: '03',
    title: 'Web 与 HTTP',
    file: '复习资料/知识清单/03_第二讲_Web与HTTP/知识清单.pdf',
    coverage: '应用层与 C/S、P2P，Web 对象与 URL，HTTP 版本、方法、状态码、缓存与 Cookie。',
    lecturePath: '/lectures/03',
    notes: [
      'WWW 相关名词只需掌握名词意思。',
      'Method 只要求 GET 与 POST；状态码掌握典型状态码；启发式缓存策略不要求。',
    ],
  },
  {
    id: '04',
    title: 'DNS 与电子邮件',
    file: '复习资料/知识清单/04_第二讲_DNS与电子邮件/知识清单.pdf',
    coverage: '域名层次、名字服务器、递归与迭代、缓存与 DNS 安全，邮件组成及 SMTP、POP3、IMAP。',
    lecturePath: '/lectures/04',
    notes: ['具体域名与域名管理机构不考。DNS 报文只需了解 3 个部分，具体字段考试会给出。'],
  },
  {
    id: '05',
    title: '其他应用层协议',
    file: '复习资料/知识清单/05_第二讲_其他应用层协议/知识清单.pdf',
    coverage: 'P2P、BitTorrent、DHT，流媒体与 RTP/RTCP/RTSP，以及 CDN、Telnet、FTP、SNMP。',
    lecturePath: '/lectures/05',
    notes: [
      '★ P2P 的基本概念、BitTorrent 与分布式哈希表是重中之重。',
      '流媒体工作过程不要求。',
      'CDN、Telnet、FTP、SNMP 大纲标明不考，页面可保留讲解，复习时标为了解。',
    ],
  },
  {
    id: '06',
    title: 'Socket 编程',
    file: '复习资料/知识清单/06_Tutorial_Socket编程/知识清单.pdf',
    coverage: '套接字位置、地址结构，UDP 与 TCP 的调用顺序，回音服务流程。',
    lecturePath: '/lectures/06',
    notes: ['大纲把 Socket 编程列为绿色重点。实验操作另见实验区。'],
  },
  {
    id: '07',
    title: '传输层基本概念与 UDP',
    file: '复习资料/知识清单/07_第三讲_传输层基本概念与UDP/知识清单.pdf',
    coverage: '套接字与端口、复用与分用、UDP 服务与校验和。',
    lecturePath: '/lectures/07',
    notes: ['★ 复用与分用是重中之重。'],
  },
  {
    id: '08',
    title: '可靠传输',
    file: '复习资料/知识清单/08_第三讲_可靠传输/知识清单.pdf',
    coverage: 'rdt、停等、流水线、滑动窗口、GBN、SR，以及 TCP 可靠传输。',
    lecturePath: '/lectures/08',
    notes: ['★ 一般性可靠传输及其性能优化、★ TCP 可靠传输都是重中之重。'],
  },
  {
    id: '09',
    title: '连接管理、流量与拥塞控制',
    file: '复习资料/知识清单/09_第三讲_连接管理流量与拥塞控制/知识清单.pdf',
    coverage: '握手与关闭、接收窗口与糊涂窗口、慢启动、拥塞避免、Tahoe 与 Reno、AIMD。',
    lecturePath: '/lectures/09',
    notes: ['TCP 报文结构不显式考，但会在其他部分涉及。★ 拥塞控制是重中之重。'],
  },
  {
    id: '10',
    title: '新型拥塞控制',
    file: '复习资料/知识清单/10_第三讲_新型拥塞控制/知识清单.pdf',
    coverage: '初始窗口、NewReno、SACK、BIC、CUBIC、Vegas、Westwood、BBR、DCTCP。',
    lecturePath: '/lectures/10',
    notes: [
      'BIC 与 CUBIC 只考算法基本思想。',
      'BBR 只考优化目标及与传统 TCP 的差异，算法过程不要求。',
      'DCTCP 考发送端、接收端、交换机各自任务；发送端计算公式不要求。',
      'Vegas、Westwood、NewReno、SACK 等其余补充技术，大纲写明其余补充传输层技术不考。',
    ],
  },
  {
    id: '11',
    title: '新型传输层协议',
    file: '复习资料/知识清单/11_第三讲_新型传输层协议/知识清单.pdf',
    coverage: 'DCCP、MPTCP、QUIC 的定位与相对 TCP 的差异。',
    lecturePath: '/lectures/11',
    notes: [
      'QUIC 考网络体系架构与优势，实现方式不要求。',
      'DCCP、MPTCP 属于其余补充传输层技术，大纲标明不考。',
    ],
  },
  {
    id: '12',
    title: '网络层基本概念与路由器',
    file: '复习资料/知识清单/12_第四讲_网络层基本概念与路由器/知识清单.pdf',
    coverage: '转发与路由、数据平面与控制平面、最长前缀匹配、排头阻塞、交换结构与输出调度。',
    lecturePath: '/lectures/12',
    notes: ['ATM 相关内容不要求。'],
  },
  {
    id: '13',
    title: '网络层协议',
    file: '复习资料/知识清单/13_第四讲_网络层协议/知识清单.pdf',
    coverage: 'IPv4 分片、地址与转发、ARP、DHCP、NAT、ICMP 的 Ping 与 Traceroute。',
    lecturePath: '/lectures/13',
    notes: [
      '不考分类地址与特殊 IP 地址。',
      'IPv4 各字段不显式考。ICMP 了解 Ping 与 Traceroute 流程，不要求具体编码值。',
      '★ 路由器转发是重中之重。',
    ],
  },
  {
    id: '14',
    title: '路由技术',
    file: '复习资料/知识清单/14_第四讲_路由技术/知识清单.pdf',
    coverage: '距离向量、链路状态、层次路由、BGP、广播、组播与选播。',
    lecturePath: '/lectures/14',
    notes: [
      '掌握距离向量与链路状态算法。RIP 与 OSPF 协议本身不要求。',
      '组播只要求基本步骤，生成树算法不考。',
    ],
  },
  {
    id: '15',
    title: '软件定义网络',
    file: '复习资料/知识清单/15_第四讲_软件定义网络/知识清单.pdf',
    coverage: 'SDN 思想、流表、OpenFlow、P4 与控制器。',
    lecturePath: '/lectures/15',
    notes: ['★ 软件定义网络是重中之重，含流量工程、数据平面与控制平面。'],
  },
  {
    id: '16',
    title: '网络层增强技术',
    file: '复习资料/知识清单/16_第四讲_网络层增强技术/知识清单.pdf',
    coverage: 'IPv6 与隧道、虚电路、MPLS、VPN、漏桶与令牌桶、综合服务与区分服务、SRv6。',
    lecturePath: '/lectures/16',
    notes: [
      'IPv6 不显式考报文格式；与 IPv4 兼容只要求隧道。',
      'VPN 原理只要求基于隧道。',
      'SRv6 大纲标明不考。',
    ],
  },
  {
    id: '17',
    title: '成帧、差错与访问控制',
    file: '复习资料/知识清单/17_第五讲_链路层概述成帧差错与访问控制/知识清单.pdf',
    coverage: '四种成帧方法、检错纠错、信道划分、ALOHA、CSMA/CD 与轮流协议。',
    lecturePath: '/lectures/17',
    notes: [
      '物理层编码违例只要求 4B/5B。不考 RS 编码。',
      '不考基于泊松分布的 ALOHA 效率分析、大纲所写 CDMA/CD 效率分析、自适应树协议。',
    ],
  },
  {
    id: '18',
    title: '有线局域网',
    file: '复习资料/知识清单/18_第五讲_有线局域网/知识清单.pdf',
    coverage: 'MAC 地址、以太网、交换机学习与转发、VLAN，以及生成树、PPP、PPPoE。',
    lecturePath: '/lectures/18',
    notes: [
      '不考以太网发展历史；帧格式若涉及，题目中会给出。',
      '生成树协议、PPP、PPPoE 大纲标明不考。',
    ],
  },
  {
    id: '19',
    title: '无线网络',
    file: '复习资料/知识清单/19_第五讲_无线网络/知识清单.pdf',
    coverage: '无线链路、隐藏终端、802.11、蜂窝网与移动性管理。',
    lecturePath: '/lectures/19',
    notes: ['★ 无线网络要考。蓝牙、LTE QoS 不考。'],
  },
  {
    id: '20',
    title: '综合例子',
    file: '复习资料/知识清单/20_综合例子/知识清单.pdf',
    coverage: '笔记本接入后访问网页：DHCP、ARP、DNS、TCP、HTTP。',
    lecturePath: '/lectures/20',
    notes: ['按顺序复述每一步的目的、报文，以及何时广播、何时使用网关 MAC。'],
  },
  {
    id: '21',
    title: '考试答题注意事项',
    file: '复习资料/知识清单/21_考试答题注意事项/知识清单.pdf',
    coverage: '名词解释、步骤分、证明题写法，以及 GBN/SR 序号空间例题。',
    lecturePath: '/lectures/21',
    notes: [
      '课件要求 SR 给出反例和改进方向。清单中“至少 6 个序号”来自可靠传输讲义中窗口不超过序号空间一半的结论，不是答题注意事项课件的原句。',
      '课件末尾的实验截止日期属于旧学期记录，不要当成 2026 年安排。',
    ],
  },
]
