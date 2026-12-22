# -*- coding: utf-8 -*-
"""Knowledge pack: lecture 20 综合例子."""
from __future__ import annotations

from pathlib import Path

from pdf_kit import arrow, box, clear_ax

OUT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\20_综合例子")


def fig_map(ax):
    clear_ax(ax, "综合例子五步：从插网线到打开网页")
    steps = ["1 DHCP\n拿地址", "2 ARP\n找网关MAC", "3 DNS\n解析域名", "4 TCP\n三次握手", "5 HTTP\n取回页面"]
    x = 0.3
    for s in steps:
        box(ax, x, 2.6, 1.8, 1.3, s, fontsize=8)
        x += 1.95
    ax.text(5.0, 4.6, "场景：笔记本连网线，访问 www.google.com", ha="center", fontsize=10)
    ax.text(5.0, 1.4, "每一步都要经过 UDP 或 TCP、IP、以太网、物理层封装", ha="center", fontsize=9)


def fig_topo(ax):
    clear_ax(ax, "课件拓扑：校园网、运营商、Google 网络")
    box(ax, 0.3, 3.5, 2.6, 1.3, "校园网\n68.80.2.0/24\n浏览器主机")
    box(ax, 3.6, 3.5, 2.8, 1.3, "运营商网络\n68.80.0.0/13\n含 DNS")
    box(ax, 7.1, 3.5, 2.6, 1.3, "Google\n64.233.160.0/19\n服务器 64.233.169.105")
    arrow(ax, 2.9, 4.15, 3.6, 4.15)
    arrow(ax, 6.4, 4.15, 7.1, 4.15)
    box(ax, 2.4, 1.4, 5.2, 1.2, "第一跳路由器同时承担 DHCP 服务器角色", fc="#fffaf0")


def fig_stack(ax):
    clear_ax(ax, "一次 DNS 查询的封装")
    box(ax, 3.2, 4.6, 3.6, 0.7, "DNS 查询")
    box(ax, 3.2, 3.8, 3.6, 0.7, "UDP")
    box(ax, 3.2, 3.0, 3.6, 0.7, "IP：源=主机，目的=DNS")
    box(ax, 3.2, 2.2, 3.6, 0.7, "以太网：目的=网关 MAC")
    box(ax, 3.2, 1.4, 3.6, 0.7, "物理层比特")


def fig_flow(ax):
    clear_ax(ax, "发送用户数据前必须完成的准备链")
    box(ax, 0.4, 3.8, 2.0, 1.0, "DHCP\n四步")
    box(ax, 2.8, 3.8, 2.0, 1.0, "ARP\n网关 MAC")
    box(ax, 5.2, 3.8, 2.0, 1.0, "DNS\n域名到 IP")
    box(ax, 7.6, 3.8, 2.0, 1.0, "TCP\n再 HTTP")
    arrow(ax, 2.4, 4.3, 2.8, 4.3)
    arrow(ax, 4.8, 4.3, 5.2, 4.3)
    arrow(ax, 7.2, 4.3, 7.6, 4.3)
    ax.text(5.0, 2.2, "ARP 广播在本局域网；DNS 查询要出网关；TCP SYN 要到达 Web 服务器", ha="center", fontsize=8)


PACK = {
    "seq": "20",
    "title": "综合例子",
    "out_dir": str(OUT),
    "goals_intro": "本讲只有 8 页，但把应用层到链路层的关键协议串成一次完整上网过程。场景是：笔记本电脑插上网线，访问 www.google.com。复习时不要只记协议名字，而要能按顺序说出每一步的目的、报文、封装和广播/单播属性。",
    "goals": [
        "按课件顺序复述 DHCP、ARP、DNS、TCP、HTTP 五步。",
        "说明每一步的封装层次，以及以太网目的地址何时是广播、何时是网关 MAC。",
        "解释交换机何时逆向学习、路由器何时查路由表。",
        "把校园网、运营商网络和 Google 网络的地址前缀对应到课件拓扑。",
    ],
    "map_fig": "map",
    "map_caption": "图1 综合例子的五步主线。",
    "figures": {"map": fig_map, "topo": fig_topo, "stack": fig_stack, "flow": fig_flow},
    "sections": [
        {
            "title": "场景与拓扑",
            "paras": [
                "课件给出三块网络。校园网前缀是 68.80.2.0/24，笔记本和第一跳路由器在这里。运营商网络是 68.80.0.0/13，DNS 服务器位于运营商网络。Google 网络是 64.233.160.0/19，Web 服务器地址是 64.233.169.105。浏览器最终要显示网页。",
                "第一跳路由器同时运行 DHCP。主机刚接入时还没有 IP，因此必须先完成连网准备，而不能直接发 HTTP。",
            ],
            "fig": "topo",
            "fig_caption": "图2 课件中的校园网、运营商网络与 Google 网络。",
        },
        {
            "title": "第一步：DHCP 获得地址",
            "intuition": "主机要上网，至少先知道三件事：自己的 IP、第一跳路由器 IP、DNS 服务器 IP。这三件事课件都交给 DHCP。",
            "paras": [
                "主机生成 DHCP Discover，经 UDP、IP、以太网封装。此时以太网目的地址是广播地址 FF-FF-FF-FF-FF-FF，因为主机还不知道 DHCP 服务器在哪。帧在局域网中广播，运行 DHCP 的路由器收到它。交换机在这一步做逆向学习，记下主机 MAC 与端口的对应关系。",
                "DHCP 服务器解开以太网、IP、UDP 头，得到请求，然后生成 DHCP Offer。Offer 中包含分配给主机的 IP、第一跳路由器 IP 和 DNS 服务器 IP。服务器把 Offer 封装后交给交换机，交换机按 MAC 表把帧交给主机；路由器自己的 MAC 也会被交换机逆向学习。",
                "课件在这一讲把“获得三项配置”作为 DHCP 的结果。结合课程里其他应用层讲义，完整交互通常还包括主机广播 DHCP Request、服务器回 DHCP ACK。复习时至少要能说出 Discover、Offer，以及主机最终拿到的三项信息。",
            ],
            "terms": [
                {
                    "name": "DHCP",
                    "def": "动态主机配置协议。本场景中由第一跳路由器提供，为主机分配 IP，并告知网关和 DNS。",
                    "why": "没有这些配置，主机无法做 ARP 找网关，也无法发 DNS 查询。",
                    "vs": "ARP 解决的是已知 IP 求 MAC；DHCP 解决的是主机尚未配置时的地址获取。",
                }
            ],
        },
        {
            "title": "第二步：ARP 找到网关 MAC",
            "paras": [
                "要发 HTTP，先得知道 www.google.com 的 IP，这需要 DNS。可是 DNS 查询本身也是一个要离开本局域网的 IP 数据报，必须先交给第一跳路由器。主机此时只知道路由器的 IP，还不知道路由器接口的 MAC。",
                "于是主机广播 ARP 查询，询问该路由器 IP 对应的 MAC。路由器收到后，用 ARP 应答告诉主机自己的 MAC。ARP 查询走以太网广播；ARP 应答按单播回到主机。拿到网关 MAC 后，主机才能把 DNS 查询封装进发往路由器的以太网帧。",
            ],
            "fig": "stack",
            "fig_caption": "图3 DNS 查询离开主机前的封装：UDP、IP、以太网，以太网目的地址是网关 MAC。",
        },
        {
            "title": "第三步：DNS 解析域名",
            "paras": [
                "封装后的 DNS 查询先在校园局域网到达第一跳路由器。路由器去掉以太网头，根据路由表转发 IP 数据报。课件写明，路由表由 RIP、OSPF、BGP 等协议得到。数据报被送到运营商网络中的 DNS 服务器。",
                "DNS 服务器解封装，读出查询，把 www.google.com 对应的 IP 地址回复给主机。主机至此才具备向 Web 服务器发起传输层连接的条件。",
            ],
        },
        {
            "title": "第四步与第五步：TCP 连接与 HTTP",
            "paras": [
                "HTTP 运行在 TCP 之上。主机先打开 TCP 套接字，向 Web 服务器 64.233.169.105 发送 SYN。SYN 被路由到服务器。服务器返回 SYNACK。课件接着写：主机再发送 ACK 后，TCP 连接建立成功。这就是三次握手。",
                "连接建立后，主机通过 TCP 套接字发送 HTTP 请求。携带请求的 IP 数据报被路由到 www.google.com 的服务器。服务器返回 HTTP 响应，其中包含网页。响应数据报被路由回主机，浏览器最终显示页面。",
                "注意每一跳的链路层帧都会变化，但端到端的 IP 地址在校园网到 Google 的路径上，始终指向最终源和最终目的；真正改变的是每一跳的 MAC 地址和帧封装。",
            ],
            "fig": "flow",
            "fig_caption": "图4 从地址配置到取回网页的依赖顺序：前一步没完成，后一步发不出去。",
            "steps": [
                "DHCP：获得主机 IP、网关 IP、DNS IP。",
                "ARP：广播查询网关 IP 对应的 MAC，接收单播应答。",
                "DNS：经网关查询域名，得到 Web 服务器 IP。",
                "TCP：SYN、SYNACK、ACK 建立连接。",
                "HTTP：发送请求，接收响应，显示页面。",
            ],
        },
    ],
    "compare_intro": "综合题最容易把广播范围、地址类型和协议层次弄混。",
    "compares": [
        {
            "title": "哪些消息是广播",
            "table": {
                "headers": ["消息", "是否广播", "原因"],
                "rows": [
                    ["DHCP Discover", "是，以太网广播", "主机还不知道服务器位置"],
                    ["ARP 查询", "是，以太网广播", "主机还不知道目标 MAC"],
                    ["ARP 应答", "否，单播", "查询方 MAC 已在请求中"],
                    ["DNS 查询", "否，先发给网关 MAC", "目的 IP 是 DNS 服务器，但本跳 MAC 是网关"],
                    ["TCP SYN / HTTP", "否", "已有服务器 IP，本跳仍先交给网关"],
                ],
            },
        },
        {
            "title": "交换机与路由器在本场景中的分工",
            "points": [
                "交换机看 MAC，学习主机和路由器的位置，并转发局域网内的帧。",
                "路由器看 IP，把 DNS、TCP、HTTP 数据报送出校园网。",
                "DHCP 和 ARP 主要发生在本局域网；DNS、TCP、HTTP 需要跨网络。",
            ],
        },
    ],
    "pitfalls": [
        "不要一上来就写 HTTP。没有 DHCP 和 ARP，DNS 查询都发不出去。",
        "DNS 查询的 IP 目的地址是 DNS 服务器，不是 www.google.com；以太网目的地址是网关，不是 Google 服务器。",
        "跨网络时，帧的 MAC 目的地址是下一跳，不是最终服务器。",
        "TCP 三次握手完成之前，不能发送 HTTP 请求。",
        "交换机逆向学习发生在主机第一次广播时，不要把它写成路由协议。",
    ],
    "summary_intro": "综合例子是全课程的串讲：应用层协议要跑起来，下面每一层都得先就位。",
    "summary_fig": "map",
    "summary_caption": "图5 五步顺序不可颠倒。",
    "summary": [
        "先 DHCP，再 ARP，再 DNS，再 TCP，最后 HTTP。",
        "封装始终是应用数据加上传输层、网络层、链路层。",
        "广播用于“我还不知道对方在哪”；知道下一跳之后改为单播。",
    ],
    "memory": [
        "主机上网三要素：自己的 IP、网关 IP、DNS IP。",
        "ARP 广播，DNS 查询经网关转发。",
        "TCP：SYN、SYNACK、ACK。",
        "最终服务器地址课件给出 64.233.169.105。",
    ],
}
