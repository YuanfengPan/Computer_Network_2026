export type SyllabusMark = 'star' | 'key' | 'normal' | 'limit' | 'exclude'

export interface SyllabusItem {
  id: string
  text: string
  mark: SyllabusMark
  lectures: string[]
}

export interface SyllabusSection {
  id: string
  title: string
  items: SyllabusItem[]
}

export const SYLLABUS_SOURCE = '课程资料/03-大纲通知/期末复习大纲2026.docx'

export const SYLLABUS_RULES = [
  '题型：名词解释、辨析与简答、计算与证明。',
  '答题可以用图表或例子配文字，不需要长篇大论。',
  '大纲中的内容，尤其是绿色文字为重点；标有 ★ 的部分为重中之重。',
  '不在本大纲中的内容不考。',
  '不显式考报文数据格式。涉及数据格式的题目会给出各个字段。',
]

export const SYLLABUS_SECTIONS: SyllabusSection[] = [
  {
    id: 'basics',
    title: '一、计算机网络基础',
    items: [
      {
        id: 'b1',
        text: '网络的构成：网络边缘、接入网、网络核心。',
        mark: 'normal',
        lectures: ['02'],
      },
      {
        id: 'b2',
        text: '接入网只需了解各类接入方式在物理介质上的区别，具体细节不考。',
        mark: 'exclude',
        lectures: ['02'],
      },
      {
        id: 'b3',
        text: '网络核心：分组交换、电路交换、转发与路由、存储转发、排队与丢包、Internet 架构。',
        mark: 'key',
        lectures: ['02'],
      },
      {
        id: 'b4',
        text: '网络服务：面向连接与无连接、性能指标。',
        mark: 'normal',
        lectures: ['02'],
      },
      {
        id: 'b5',
        text: '网络协议基本概念、分层模型、各层实现位置。',
        mark: 'key',
        lectures: ['02'],
      },
    ],
  },
  {
    id: 'app',
    title: '应用层',
    items: [
      {
        id: 'a1',
        text: '基本概念：客户端-服务器模式、P2P 模式。',
        mark: 'normal',
        lectures: ['03', '05'],
      },
      {
        id: 'a2',
        text: 'WWW、Web 对象、URL、静态 Web 对象、动态 Web 对象：只需掌握名词意思。',
        mark: 'limit',
        lectures: ['03'],
      },
      {
        id: 'a3',
        text: '★ HTTP：服务过程、报文格式、缓存、Cookie、各版本。',
        mark: 'star',
        lectures: ['03'],
      },
      {
        id: 'a4',
        text: '请求报文：Method 字段只要求掌握 GET 与 POST 的作用。',
        mark: 'limit',
        lectures: ['03'],
      },
      {
        id: 'a5',
        text: '响应报文：状态码掌握典型状态码。',
        mark: 'limit',
        lectures: ['03'],
      },
      {
        id: 'a6',
        text: '缓存部分：启发式策略不要求。',
        mark: 'exclude',
        lectures: ['03'],
      },
      {
        id: 'a7',
        text: 'DNS：域名服务器、域名解析过程、DNS 安全。其中域名解析过程为大纲绿色重点。',
        mark: 'key',
        lectures: ['04'],
      },
      {
        id: 'a8',
        text: '具体域名不考、域名管理机构不考。',
        mark: 'exclude',
        lectures: ['04'],
      },
      {
        id: 'a9',
        text: 'DNS 报文格式只需了解 3 个部分，每部分具体字段不要求（考试会给出）。',
        mark: 'limit',
        lectures: ['04'],
      },
      {
        id: 'a10',
        text: '电子邮件：电子邮件系统的组成、各个协议的功能。',
        mark: 'normal',
        lectures: ['04'],
      },
      {
        id: 'a11',
        text: '★ P2P：基本概念、BitTorrent、分布式哈希表。',
        mark: 'star',
        lectures: ['05'],
      },
      {
        id: 'a12',
        text: 'Socket 编程。',
        mark: 'key',
        lectures: ['06'],
      },
      {
        id: 'a13',
        text: '流媒体：三种服务模式，RTSP、RTP、RTCP 功能。',
        mark: 'key',
        lectures: ['05'],
      },
      {
        id: 'a13b',
        text: '流媒体工作过程不要求。',
        mark: 'limit',
        lectures: ['05'],
      },
      {
        id: 'a14',
        text: 'CDN、Telnet、FTP、SNMP 均不考。',
        mark: 'exclude',
        lectures: ['05'],
      },
    ],
  },
  {
    id: 'transport',
    title: '传输层',
    items: [
      {
        id: 't1',
        text: '传输层基本概念：套接字、端口号、★ 复用与分用。',
        mark: 'star',
        lectures: ['07'],
      },
      {
        id: 't2',
        text: 'UDP。',
        mark: 'key',
        lectures: ['07'],
      },
      {
        id: 't3',
        text: '★ 一般性可靠传输及其性能优化。',
        mark: 'star',
        lectures: ['08'],
      },
      {
        id: 't4',
        text: '★ TCP 可靠传输。',
        mark: 'star',
        lectures: ['08'],
      },
      {
        id: 't5',
        text: 'TCP 报文结构：不显式考，但会在其他部分涉及。',
        mark: 'limit',
        lectures: ['09'],
      },
      {
        id: 't6',
        text: 'TCP 连接建立与关闭。',
        mark: 'key',
        lectures: ['09'],
      },
      {
        id: 't7',
        text: 'TCP 流量控制：非零窗口、糊涂窗口。',
        mark: 'key',
        lectures: ['09'],
      },
      {
        id: 't8',
        text: '★ TCP 拥塞控制：慢启动、拥塞避免、快速恢复、Tahoe 与 Reno 的区别、AIMD 吞吐量与公平性。',
        mark: 'star',
        lectures: ['09'],
      },
      {
        id: 't9',
        text: 'BIC 与 CUBIC：算法基本思想。',
        mark: 'limit',
        lectures: ['10'],
      },
      {
        id: 't10',
        text: 'BBR：算法优化目标（与传统 TCP 的差异），算法过程不要求。',
        mark: 'limit',
        lectures: ['10'],
      },
      {
        id: 't11',
        text: 'DCTCP：发送端、接收端、交换机各自任务。发送端计算公式不要求，如考到题目中会给出。',
        mark: 'limit',
        lectures: ['10'],
      },
      {
        id: 't12',
        text: 'QUIC：网络体系架构与优势，实现方式不要求。',
        mark: 'limit',
        lectures: ['11'],
      },
      {
        id: 't13',
        text: '其余补充传输层技术不考。',
        mark: 'exclude',
        lectures: ['10', '11'],
      },
    ],
  },
  {
    id: 'network',
    title: '网络层',
    items: [
      {
        id: 'n1',
        text: '网络层基本概念。',
        mark: 'key',
        lectures: ['12'],
      },
      {
        id: 'n1b',
        text: 'ATM 相关内容不要求。',
        mark: 'exclude',
        lectures: ['12'],
      },
      {
        id: 'n2',
        text: '路由器架构。',
        mark: 'key',
        lectures: ['12'],
      },
      {
        id: 'n3',
        text: 'IPv4：分片。报文各字段不显式考，但会在其他部分涉及。',
        mark: 'limit',
        lectures: ['13'],
      },
      {
        id: 'n4',
        text: 'IP 地址、★ 路由器转发。',
        mark: 'star',
        lectures: ['13'],
      },
      {
        id: 'n4b',
        text: '不考分类地址与特殊 IP 地址。',
        mark: 'exclude',
        lectures: ['13'],
      },
      {
        id: 'n5',
        text: 'ARP、DHCP、NAT：掌握功能、交互流程。',
        mark: 'key',
        lectures: ['13'],
      },
      {
        id: 'n6',
        text: 'ICMP：如何实现 Ping 与 Traceroute。了解流程，不要求具体编码值。',
        mark: 'limit',
        lectures: ['13'],
      },
      {
        id: 'n7',
        text: '★ 距离向量、★ 链路状态、层次路由、BGP 路由通告与路由策略。',
        mark: 'star',
        lectures: ['14'],
      },
      {
        id: 'n8',
        text: '距离向量与链路状态掌握算法，具体对应协议 RIP 与 OSPF 不要求。',
        mark: 'exclude',
        lectures: ['14'],
      },
      {
        id: 'n9',
        text: '广播、组播、选播。组播只要求掌握基本步骤，生成树算法不考。',
        mark: 'limit',
        lectures: ['14'],
      },
      {
        id: 'n10',
        text: '★ 软件定义网络：流量工程、SDN 思想与基本概念、数据平面、控制平面。',
        mark: 'star',
        lectures: ['15'],
      },
      {
        id: 'n11',
        text: 'IPv6 协议（不显式考报文格式）；与 IPv4 兼容只要求隧道技术。',
        mark: 'limit',
        lectures: ['16'],
      },
      {
        id: 'n11b',
        text: '不考 SRv6。',
        mark: 'exclude',
        lectures: ['16'],
      },
      {
        id: 'n12',
        text: '网络服务质量：数据包调度、流量工程、漏桶算法、令牌桶算法；综合服务、区分服务。',
        mark: 'key',
        lectures: ['16'],
      },
      {
        id: 'n13',
        text: '虚电路与 MPLS：转发过程。',
        mark: 'normal',
        lectures: ['16'],
      },
      {
        id: 'n14',
        text: 'VPN：背景、原理（只要求基于隧道）。',
        mark: 'limit',
        lectures: ['16'],
      },
    ],
  },
  {
    id: 'link',
    title: '数据链路层',
    items: [
      {
        id: 'l1',
        text: '基本概念。',
        mark: 'key',
        lectures: ['17'],
      },
      {
        id: 'l2',
        text: '成帧：字节计数、带字节填充的定界符、带比特填充的定界符、物理层编码违例（只要求 4B/5B）。',
        mark: 'key',
        lectures: ['17'],
      },
      {
        id: 'l3',
        text: '★ 差错控制：基本概念、奇偶校验、校验和、CRC、海明码、海明距离、纠正单比特错误所需校验位下界。',
        mark: 'star',
        lectures: ['17'],
      },
      {
        id: 'l3b',
        text: '不考 RS 编码。',
        mark: 'exclude',
        lectures: ['17'],
      },
      {
        id: 'l4',
        text: '★ 多路访问控制。',
        mark: 'star',
        lectures: ['17'],
      },
      {
        id: 'l5',
        text: '不考：基于泊松分布的 ALOHA 效率分析、CDMA/CD 效率分析、自适应树协议。大纲原文写作「CDMA/CD」。',
        mark: 'exclude',
        lectures: ['17'],
      },
      {
        id: 'l6',
        text: '★ 局域网内数据传输（链路层交换、逆向学习、MAC 地址表转发）、★ 局域网间数据传输（联系网络层内容）。',
        mark: 'star',
        lectures: ['18'],
      },
      {
        id: 'l7',
        text: '以太网：帧格式如果涉及，题目中会给出。',
        mark: 'limit',
        lectures: ['18'],
      },
      {
        id: 'l7b',
        text: '不考以太网发展历史。',
        mark: 'exclude',
        lectures: ['18'],
      },
      {
        id: 'l8',
        text: '虚拟局域网。',
        mark: 'normal',
        lectures: ['18'],
      },
      {
        id: 'l9',
        text: '不考：生成树协议、PPP、PPPoE。',
        mark: 'exclude',
        lectures: ['18'],
      },
      {
        id: 'l10',
        text: '★ 无线网络。',
        mark: 'star',
        lectures: ['19'],
      },
      {
        id: 'l10b',
        text: '不考蓝牙、LTE QoS。',
        mark: 'exclude',
        lectures: ['19'],
      },
    ],
  },
]

export const MARK_LABEL: Record<SyllabusMark, string> = {
  star: '★ 重中之重',
  key: '重点',
  normal: '大纲范围',
  limit: '只要求到这里',
  exclude: '了解，非考试重点',
}
