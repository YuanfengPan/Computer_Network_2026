# -*- coding: utf-8 -*-
"""Generate 知识清单.pdf and 测试题_含答案.pdf for Socket编程 Tutorial."""
from __future__ import annotations

import os
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT_DIR = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\06_Tutorial_Socket编程")
FIG_DIR = OUT_DIR / "_figs"
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD_PATH = r"C:\Windows\Fonts\msyhbd.ttc"

pdfmetrics.registerFont(TTFont("CN", FONT_PATH, subfontIndex=0))
pdfmetrics.registerFont(TTFont("CN-Bold", FONT_BOLD_PATH, subfontIndex=0))

font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm


def styles():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle(
        name="CNTitle", fontName="CN-Bold", fontSize=18, leading=26,
        alignment=TA_CENTER, spaceAfter=12,
    ))
    ss.add(ParagraphStyle(
        name="CNH1", fontName="CN-Bold", fontSize=14, leading=22,
        spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#1a365d"),
    ))
    ss.add(ParagraphStyle(
        name="CNH2", fontName="CN-Bold", fontSize=12, leading=18,
        spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#2c5282"),
    ))
    ss.add(ParagraphStyle(
        name="CNBody", fontName="CN", fontSize=10.5, leading=16,
        alignment=TA_JUSTIFY, spaceAfter=4,
    ))
    ss.add(ParagraphStyle(
        name="CNBullet", fontName="CN", fontSize=10.5, leading=16,
        leftIndent=12, spaceAfter=2,
    ))
    ss.add(ParagraphStyle(
        name="CNCode", fontName="CN", fontSize=9, leading=13,
        backColor=colors.HexColor("#f7fafc"), leftIndent=6, rightIndent=6,
        spaceBefore=4, spaceAfter=4,
    ))
    ss.add(ParagraphStyle(
        name="CNQ", fontName="CN-Bold", fontSize=11, leading=17,
        spaceBefore=10, spaceAfter=4,
    ))
    ss.add(ParagraphStyle(
        name="CNAns", fontName="CN", fontSize=10.5, leading=16,
        textColor=colors.HexColor("#276749"), spaceAfter=3,
    ))
    ss.add(ParagraphStyle(
        name="CNMeta", fontName="CN", fontSize=9, leading=13,
        textColor=colors.grey, alignment=TA_CENTER, spaceAfter=10,
    ))
    ss.add(ParagraphStyle(
        name="CNSmall", fontName="CN", fontSize=9.5, leading=14, spaceAfter=2,
    ))
    return ss


S = styles()


def P(text, style="CNBody"):
    return Paragraph(text.replace("\n", "<br/>"), S[style])


def H1(t):
    return P(t, "CNH1")


def H2(t):
    return P(t, "CNH2")


def bullets(items):
    return [P(f"• {it}", "CNBullet") for it in items]


def save_fig(fig, name):
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / name
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return str(path)


def img(path, width=16 * cm):
    return Image(path, width=width, height=width * 0.55, kind="proportional")


# --------------- Diagrams ---------------

def fig_udp_flow():
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("UDP 套接字通信流程", fontsize=14, fontweight="bold")
    ax.text(2, 9.5, "客户端", ha="center", fontsize=12, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#bee3f8"))
    ax.text(8, 9.5, "服务端", ha="center", fontsize=12, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#c6f6d5"))
    ax.plot([2, 2], [1, 9], "k-", lw=1.2)
    ax.plot([8, 8], [1, 9], "k-", lw=1.2)
    steps_c = [(8.2, "socket()"), (6.8, "sendto(request)"), (5.2, "recvfrom(reply)"),
               (3.5, "close()")]
    steps_s = [(8.2, "socket()"), (7.5, "bind()"), (6.8, "recvfrom()"),
               (5.2, "sendto(reply)"), (3.5, "while(true) 循环")]
    for y, t in steps_c:
        ax.text(1.7, y, t, ha="right", va="center", fontsize=10,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#ebf8ff"))
    for y, t in steps_s:
        ax.text(8.3, y, t, ha="left", va="center", fontsize=10,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#f0fff4"))
    ax.annotate("", xy=(7.7, 6.8), xytext=(2.3, 6.8),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.8))
    ax.text(5, 7.05, "request", ha="center", color="#2b6cb0", fontsize=10)
    ax.annotate("", xy=(2.3, 5.2), xytext=(7.7, 5.2),
                arrowprops=dict(arrowstyle="->", color="#276749", lw=1.8))
    ax.text(5, 5.45, "reply", ha="center", color="#276749", fontsize=10)
    ax.text(5, 1.5, "无连接：sendto 指定目标；recvfrom 可来自不同客户端",
            ha="center", fontsize=9, color="#4a5568")
    return save_fig(fig, "udp_flow.png")


def fig_tcp_flow():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ax.set_title("TCP 套接字通信流程", fontsize=14, fontweight="bold")
    ax.text(2, 11.5, "客户端", ha="center", fontsize=12, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#bee3f8"))
    ax.text(8, 11.5, "服务端", ha="center", fontsize=12, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#c6f6d5"))
    ax.plot([2, 2], [0.8, 11], "k-", lw=1.2)
    ax.plot([8, 8], [0.8, 11], "k-", lw=1.2)
    client = [
        (10.5, "socket(AF_INET, SOCK_STREAM)"),
        (9.2, "connect(servaddr)"),
        (7.0, "write(request)"),
        (5.5, "read(reply)"),
        (3.5, "close() → EOF"),
    ]
    server = [
        (10.5, "socket()"),
        (9.8, "bind()"),
        (9.2, "listen()"),
        (8.4, "accept() → connfd"),
        (7.0, "read / write"),
        (5.5, "write / read"),
        (3.5, "close(connfd)"),
        (2.2, "while(true) 继续 accept"),
    ]
    for y, t in client:
        ax.text(1.7, y, t, ha="right", va="center", fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#ebf8ff"))
    for y, t in server:
        ax.text(8.3, y, t, ha="left", va="center", fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="#f0fff4"))
    ax.annotate("", xy=(7.7, 9.2), xytext=(2.3, 9.2),
                arrowprops=dict(arrowstyle="->", color="#c05621", lw=1.6))
    ax.text(5, 9.4, "三次握手(内核)", ha="center", fontsize=9, color="#c05621")
    ax.annotate("", xy=(7.7, 7.0), xytext=(2.3, 7.0),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.6))
    ax.text(5, 7.2, "数据", ha="center", fontsize=9, color="#2b6cb0")
    ax.annotate("", xy=(2.3, 5.5), xytext=(7.7, 5.5),
                arrowprops=dict(arrowstyle="->", color="#276749", lw=1.6))
    ax.text(5, 5.7, "回音", ha="center", fontsize=9, color="#276749")
    ax.annotate("", xy=(7.7, 3.5), xytext=(2.3, 3.5),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1.4))
    ax.text(5, 3.7, "FIN/EOF", ha="center", fontsize=9, color="#718096")
    return save_fig(fig, "tcp_flow.png")


def fig_handshake_socket():
    """三次握手与 socket 调用时序对照图（画图题答案）."""
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 14)
    ax.axis("off")
    ax.set_title("三次握手与 Socket API 调用时序", fontsize=14, fontweight="bold")

    ax.text(2, 13.3, "客户端应用", ha="center", fontsize=11, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#bee3f8"))
    ax.text(6, 13.3, "TCP/内核", ha="center", fontsize=11, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#fefcbf"))
    ax.text(10, 13.3, "服务端应用", ha="center", fontsize=11, fontweight="bold",
            bbox=dict(boxstyle="round", facecolor="#c6f6d5"))
    for x in (2, 6, 10):
        ax.plot([x, x], [1, 12.8], "k-", lw=1.0)

    # Server setup
    ax.text(10.25, 12.2, "socket()", ha="left", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#f0fff4"))
    ax.text(10.25, 11.4, "bind()", ha="left", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#f0fff4"))
    ax.text(10.25, 10.6, "listen()", ha="left", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#f0fff4"))
    ax.text(10.25, 9.8, "accept() 阻塞等待", ha="left", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#e6fffa"))

    # Client connect
    ax.text(1.75, 9.0, "socket()", ha="right", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#ebf8ff"))
    ax.text(1.75, 8.2, "connect()", ha="right", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#feb2b2"))

    # Handshake packets
    ax.annotate("", xy=(9.6, 7.4), xytext=(2.4, 7.8),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.8))
    ax.text(6, 8.0, "① SYN", ha="center", fontsize=10, color="#c53030", fontweight="bold")

    ax.annotate("", xy=(2.4, 6.4), xytext=(9.6, 6.8),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.8))
    ax.text(6, 7.0, "② SYN+ACK", ha="center", fontsize=10, color="#c53030", fontweight="bold")

    ax.annotate("", xy=(9.6, 5.4), xytext=(2.4, 5.8),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.8))
    ax.text(6, 6.0, "③ ACK", ha="center", fontsize=10, color="#c53030", fontweight="bold")

    ax.text(1.75, 4.6, "connect() 返回", ha="right", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#9ae6b4"))
    ax.text(10.25, 4.6, "accept() 返回 connfd", ha="left", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#9ae6b4"))

    ax.text(1.75, 3.6, "write / read", ha="right", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#ebf8ff"))
    ax.text(10.25, 3.6, "read / write(connfd)", ha="left", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#f0fff4"))
    ax.annotate("", xy=(9.6, 3.0), xytext=(2.4, 3.0),
                arrowprops=dict(arrowstyle="<->", color="#2b6cb0", lw=1.5))
    ax.text(6, 3.25, "应用数据", ha="center", fontsize=9, color="#2b6cb0")

    ax.text(6, 1.6,
            "要点：三次握手由内核在 connect/accept 期间完成；\n"
            "accept 返回的是连接套接字 connfd，监听套接字 listenfd 继续 accept。",
            ha="center", fontsize=9, color="#4a5568",
            bbox=dict(boxstyle="round", facecolor="#edf2f7"))
    return save_fig(fig, "handshake_socket.png")


def fig_listen_accept():
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("监听套接字与连接套接字", fontsize=13, fontweight="bold")

    # listenfd box
    ax.add_patch(plt.Rectangle((0.5, 2.5), 2.5, 2.2, fill=True, facecolor="#bee3f8",
                               edgecolor="#2b6cb0", lw=2))
    ax.text(1.75, 4.2, "listenfd", ha="center", fontsize=11, fontweight="bold")
    ax.text(1.75, 3.5, "bind+listen", ha="center", fontsize=9)
    ax.text(1.75, 2.9, "端口: SERV_PORT", ha="center", fontsize=8)

    ax.annotate("", xy=(4.0, 3.6), xytext=(3.1, 3.6),
                arrowprops=dict(arrowstyle="->", lw=1.8))
    ax.text(3.55, 4.0, "accept", ha="center", fontsize=9)

    # queue
    ax.add_patch(plt.Rectangle((4.0, 1.5), 2.2, 3.5, fill=True, facecolor="#fefcbf",
                               edgecolor="#d69e2e", lw=1.5))
    ax.text(5.1, 4.6, "已完成连接队列", ha="center", fontsize=9, fontweight="bold")
    for i, y in enumerate([4.0, 3.3, 2.6], 1):
        ax.add_patch(plt.Rectangle((4.25, y - 0.25), 1.7, 0.5, fill=True,
                                   facecolor="white", edgecolor="#975a16"))
        ax.text(5.1, y, f"连接{i}", ha="center", fontsize=8)

    ax.annotate("", xy=(7.3, 3.6), xytext=(6.3, 3.6),
                arrowprops=dict(arrowstyle="->", lw=1.8))

    # connfds
    for i, y in enumerate([4.5, 3.2, 1.9]):
        ax.add_patch(plt.Rectangle((7.3, y - 0.35), 2.2, 0.9, fill=True,
                                   facecolor="#c6f6d5", edgecolor="#276749", lw=1.5))
        ax.text(8.4, y + 0.15, f"connfd{i+1}", ha="center", fontsize=10, fontweight="bold")
        ax.text(8.4, y - 0.15, "共用 SERV_PORT", ha="center", fontsize=7.5)

    ax.text(5, 0.6,
            "区分连接靠四元组(源IP,源端口,目的IP,目的端口)；connfd 不新分配端口。",
            ha="center", fontsize=9, color="#4a5568")
    return save_fig(fig, "listen_accept.png")


def fig_cs_model():
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("客户-服务器模型与 Socket", fontsize=13, fontweight="bold")
    ax.add_patch(plt.Rectangle((0.5, 1.2), 3.2, 2.8, fill=True, facecolor="#ebf8ff",
                               edgecolor="#2b6cb0", lw=2))
    ax.text(2.1, 3.5, "客户端进程", ha="center", fontsize=11, fontweight="bold")
    ax.text(2.1, 2.7, "主动发起通信", ha="center", fontsize=9)
    ax.text(2.1, 2.1, "socket API", ha="center", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#bee3f8"))

    ax.add_patch(plt.Rectangle((6.3, 1.2), 3.2, 2.8, fill=True, facecolor="#f0fff4",
                               edgecolor="#276749", lw=2))
    ax.text(7.9, 3.5, "服务器进程", ha="center", fontsize=11, fontweight="bold")
    ax.text(7.9, 2.7, "等待服务请求", ha="center", fontsize=9)
    ax.text(7.9, 2.1, "socket API", ha="center", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#c6f6d5"))

    ax.annotate("", xy=(6.2, 2.6), xytext=(3.8, 2.6),
                arrowprops=dict(arrowstyle="<->", color="#744210", lw=2))
    ax.text(5, 3.1, "Internet\n经 socket 收发", ha="center", fontsize=9)
    ax.text(5, 0.5, "Socket：应用进程调用网络发送/接收数据的接口（由 OS 提供）",
            ha="center", fontsize=9, color="#4a5568")
    return save_fig(fig, "cs_model.png")


# --------------- Knowledge PDF ---------------

KNOWLEDGE_ITEMS = []  # filled while building; count reported later


def add_item(story, title, points):
    KNOWLEDGE_ITEMS.append(title)
    story.append(H2(f"{len(KNOWLEDGE_ITEMS)}. {title}"))
    story.extend(bullets(points))


def build_knowledge():
    story = []
    story.append(P("计算机网络 · Tutorial Socket编程", "CNTitle"))
    story.append(P("知识清单（依据课件 Turorial_1(a)_Socket编程.pptx，共35页）", "CNMeta"))
    story.append(P(
        "覆盖：套接字概念、Socket API、TCP/UDP 流程、客户-服务器模型、回音服务样例、"
        "bind/listen/accept 对比、读写接口对比。", "CNBody"))

    story.append(H1("一、基本概念"))
    add_item(story, "网络应用与套接字", [
        "网络应用由客户程序与服务器程序组成，可运行在不同端系统上并通过网络通信。",
        "P2P 架构中每个程序兼具客户端与服务器功能。",
        "Socket（套接字）是程序间调用网络发送/接收数据的接口；应用控制应用层，OS 控制传输层及以下。",
        "学习目标：在程序中创建套接字并进行数据收发。",
    ])
    add_item(story, "样例：回音（echo）服务", [
        "客户从键盘读入一行字符，发送给服务器。",
        "服务器接收后将同样数据回送给客户。",
        "客户接收回送数据并在屏幕显示。",
    ])
    add_item(story, "客户-服务器模型", [
        "客户总是主动发起通信的一方；服务器始终等待客户服务请求到来。",
        "应用通过 socket API 可调用两种传输服务：UDP 不可靠数据报；TCP 可靠字节流。",
    ])

    story.append(H1("二、Socket API 基础"))
    add_item(story, "Socket API 起源与角色", [
        "1981 年于 BSD UNIX 4.1 引入，成为编写因特网程序的标准接口。",
        "应用需显式创建、使用和释放套接字。",
    ])
    add_item(story, "套接字描述符与文件 I/O", [
        "Linux 中通过套接字描述符通信，类型上与文件描述符兼容。",
        "read(fd, buf, count) / write(fd, buf, count) 可用于套接字收发。",
        "仅有 read/write 不够：需先设置通信类型（TCP/UDP）、本机地址、端口、通信对象等。",
    ])
    add_item(story, "进程标识：IP + 端口", [
        "仅主机地址不能唯一标识进程（一机多进程）。",
        "端口号区分同一主机上不同进程；进程标识 = 主机地址 + 端口号。",
    ])
    add_item(story, "socket()", [
        "int socket(int domain, int type, int protocol); 返回套接字描述符，失败返回 -1。",
        "domain：地址家族，常用 AF_INET（IPv4）。",
        "type：SOCK_STREAM=TCP 字节流；SOCK_DGRAM=UDP 数据报。",
        "protocol 通常为 0。",
    ])
    add_item(story, "bind()", [
        "将本地套接字地址（IP+端口）与描述符绑定；通常服务器调用。",
        "客户一般不调用 bind；OS 在约 1024～50000 间分配临时端口。",
        "int bind(int socket_fd, const struct sockaddr *sa, socklen_t sa_len);",
    ])
    add_item(story, "地址结构 sockaddr / sockaddr_in", [
        "struct sockaddr 为通用地址“虚父类”，含 sa_family 与 sa_data[14]。",
        "struct sockaddr_in：sin_family=AF_INET；sin_port（网络字节序）；sin_addr（32位IP）；sin_zero[8]。",
        "用户用 sockaddr_in 初始化，调用 API 时强制转换为 sockaddr*。",
        "常用辅助：bzero、htonl/htons、inet_pton、INADDR_ANY。",
    ])
    add_item(story, "close()", [
        "TCP：close 触发向对端发送关闭连接消息，释放资源。",
        "UDP：close 释放该描述符相关内核资源。",
    ])

    story.append(H1("三、UDP 套接字"))
    add_item(story, "UDP 特点与 API", [
        "无连接：设置好 fd 后可直接收发，无需建立连接。",
        "发送 sendto、接收 recvfrom；可 bind 到本机 IP+端口，也可不 bind（系统分配）。",
        "sendto 在参数中指定目标；不关心对端是否接受（无连接）。",
        "recvfrom 可接收来自不同客户端的消息；一次 sendto/recvfrom 即一次服务。",
        "返回值为实际收发字节数，可能小于请求长度，需注意多次调用。",
    ])
    add_item(story, "UDP 通信流程（客户端 / 服务端）", [
        "客户端：socket → sendto/recvfrom → close。",
        "服务端：socket → bind → while(true){ recvfrom; sendto; }。",
        "服务端在循环中持续为不同客户端服务。",
    ])
    add_item(story, "UDP 回音服务代码要点", [
        "服务端：SOCK_DGRAM；servaddr 填 AF_INET、INADDR_ANY、htons(SERV_PORT)；bind；循环 recvfrom→sendto。",
        "客户端：socket；inet_pton 解析服务器 IP；htons(SERV_PORT)；循环 fgets→sendto→recvfrom→fputs。",
        "客户端 sendto 可自动分配本地端口，可用 getsockname 查看。",
        "课件警告：样例未充分检查 sendto/recvfrom 返回值。",
    ])

    story.append(H1("四、TCP 套接字"))
    add_item(story, "面向连接的字节流管道", [
        "可将 TCP 连接想象为一对套接字之间的封闭管道：字节不丢失、保序。",
        "收发前需建立连接；收发后关闭连接。",
    ])
    add_item(story, "监听套接字与连接套接字", [
        "服务器维护 1 个监听套接字 + 多个连接套接字；每个连接套接字对应一个连接。",
        "客户端 connect 向监听套接字发起请求；系统创建临时连接套接字与客户通信。",
        "并发模式：每连接一进程/线程，监听进程继续 listen/accept；循环模式：单进程处理各连接。",
        "accept 只分配新描述符，不新分配端口；多连接共用服务器监听端口，靠四元组区分。",
    ])
    add_item(story, "connect / listen / accept", [
        "connect(socket_fd, servaddr, addrlen)：客户端发起连接。",
        "listen(socket_fd, backlog)：主动套接字变被动套接字，进入监听；backlog 为队列长度。",
        "accept(socket_fd, cliaddr, addrlen)：从已建立连接队列取出一个客户端，返回通信用临时 fd。",
    ])
    add_item(story, "TCP 通信流程", [
        "客户端：socket → connect → write/read → close。",
        "服务端：socket → bind → listen → while{ accept → read/write → close(connfd) }。",
        "客户端 close 后服务端 read 得到 EOF，结束本次服务并继续 accept。",
    ])
    add_item(story, "TCP 回音服务代码要点", [
        "服务端 listenfd=SOCK_STREAM；bind；listen(LISTENQ)；循环 accept→str_echo(connfd)。",
        "str_echo：循环 read→write；处理 EINTR 软中断重试。",
        "客户端：socket→填 servaddr→connect→str_cli(stdin, sockfd)。",
        "str_cli：fgets→write→read→fputs；若 read==0 则服务器过早终止。",
        "警告：read/write 返回实际字节数，可能小于期望，需处理短读/短写。",
    ])
    add_item(story, "bind、listen、accept 对比", [
        "bind：声明占用某端口（绑定到监听描述符）。",
        "listen：在已占用端口上监听连接请求并入队。",
        "accept：出队并分配新 fd；即使提前关闭监听描述符，已建立连接仍可继续通信。",
    ])
    add_item(story, "读写接口对比", [
        "read/write：与文件统一接口。",
        "send/recv：网络专用，多 flags 参数。",
        "sendto/recvfrom：UDP 常用；UDP 也可用 read/write 或 send/recv，但需另行指定目标/来源。",
    ])
    add_item(story, "进阶方向（课件总结）", [
        "阻塞/非阻塞；I/O 多路复用（select/poll/epoll）；多线程（pthread）。",
        "参考：教材 2.7；Linux man pages；《UNIX 网络编程》。",
    ])

    # embed reference diagrams
    story.append(H1("五、流程示意（课件对应）"))
    story.append(P("下列示意图归纳课件中的客户-服务器与 TCP/UDP 调用顺序，供复习对照。", "CNBody"))
    p1 = fig_cs_model()
    story.append(img(p1, 14 * cm))
    story.append(Spacer(1, 6))
    p2 = fig_udp_flow()
    story.append(img(p2, 15 * cm))
    story.append(Spacer(1, 6))
    p3 = fig_tcp_flow()
    story.append(img(p3, 15 * cm))
    story.append(Spacer(1, 6))
    p4 = fig_listen_accept()
    story.append(img(p4, 15 * cm))

    story.append(Spacer(1, 12))
    story.append(P(f"—— 知识条目合计：{len(KNOWLEDGE_ITEMS)} 条 ——", "CNMeta"))
    return story


# --------------- Test PDF ---------------

QUESTIONS = []  # for counting


def Q(story, qtype, text, answer_paras, fig_paths=None, hard=False):
    QUESTIONS.append({"type": qtype, "hard": hard})
    n = len(QUESTIONS)
    tag = "【难】" if hard else "【简】"
    story.append(P(f"第{n}题　{tag}{qtype}　{text}", "CNQ"))
    story.append(P("【答案与解析】", "CNAns"))
    for a in answer_paras:
        if isinstance(a, str):
            story.append(P(a, "CNAns"))
        else:
            story.append(a)
    if fig_paths:
        for fp in fig_paths:
            story.append(Spacer(1, 4))
            story.append(img(fp, 15.5 * cm))
    story.append(Spacer(1, 6))


def build_test():
    story = []
    story.append(P("计算机网络 · Tutorial Socket编程", "CNTitle"))
    story.append(P("测试题（含答案与画图）— 简单题与难题混合", "CNMeta"))
    story.append(P(
        "题型含：选择题、判断、填空、代码填空/改错、简答、论述、画图。"
        "画图题答案已用 matplotlib 出图并嵌入。", "CNBody"))

    # 1
    Q(story, "单选题",
      "Socket API 最初引入于？",
      ["答案：BSD UNIX 4.1（1981）。",
       "解析：课件明确指出 Socket API 于 1981 年在 BSD UNIX 4.1 中引入，此后成为标准接口。"])

    # 2
    Q(story, "单选题",
      "创建 IPv4 的 TCP 套接字应调用：",
      ["答案：socket(AF_INET, SOCK_STREAM, 0)。",
       "解析：AF_INET 表示 IPv4；SOCK_STREAM 表示 TCP 字节流；protocol 通常为 0。"])

    # 3
    Q(story, "单选题",
      "关于客户端是否调用 bind()，正确的是：",
      ["答案：客户端通常不需要 bind，由操作系统分配临时端口。",
       "解析：课件说明客户程序不需要调用 bind，OS 在 1024～50000 间分配端口号。"])

    # 4
    Q(story, "多选题",
      "下列哪些属于 UDP 套接字典型调用？（可多选）A. connect  B. sendto  C. recvfrom  D. listen",
      ["答案：B、C。",
       "解析：UDP 无连接，用 sendto/recvfrom；listen/connect 属于 TCP 连接建立相关。"])

    # 5
    Q(story, "判断题",
      "accept() 返回的连接套接字会为每个新连接分配一个新的服务器端口号。",
      ["答案：错误。",
       "解析：accept 只分配新描述符，不新分配端口；多连接共用监听端口，靠四元组区分。"],
      hard=True)

    # 6
    Q(story, "判断题",
      "UDP 服务端可以不调用 bind，而客户端必须 bind。",
      ["答案：错误。",
       "解析：通常是服务端 bind 到知名端口；客户端可不 bind，由系统分配。两端语义与“必须”均不符。"])

    # 7
    Q(story, "填空题",
      "进程标识由 ______ 与 ______ 共同组成。",
      ["答案：主机地址（IP）；端口号（port number）。"])

    # 8
    Q(story, "填空题",
      "struct sockaddr_in 中，端口与 IP 应按 ______ 字节序存储；常用转换函数有 htons / htonl。",
      ["答案：网络（大端）字节序。"])

    # 9
    Q(story, "填空题",
      "listen() 的作用是把 ______ 套接字转变为 ______ 套接字，并设定 backlog 队列长度。",
      ["答案：主动；被动（监听）。"])

    # 10 code fill
    Q(story, "代码填空",
      "补全 UDP 回音服务器关键调用：sockfd = socket(AF_INET, _____, 0); 然后 bind；循环中 n=_____ (...); sendto(...);",
      ["答案：SOCK_DGRAM；recvfrom。",
       "解析：UDP 用数据报类型；服务端先 recvfrom 再把同样数据 sendto 回去。"])

    # 11 code error
    Q(story, "代码改错",
      "下列 TCP 服务端片段有何问题？\n"
      "listenfd = socket(AF_INET, SOCK_STREAM, 0);\n"
      "bind(listenfd, ...);\n"
      "connfd = accept(listenfd, ...);\n"
      "listen(listenfd, LISTENQ);",
      ["答案：listen 与 accept 顺序错误。",
       "正确顺序：socket → bind → listen → accept。",
       "解析：必须先 listen 进入监听并形成连接队列，accept 才能从队列取出已完成连接。"],
      hard=True)

    # 12 code error
    Q(story, "代码改错",
      "UDP 客户端：sendto(sockfd, buf, n, 0, (struct sockaddr*)servaddr, sizeof(servaddr));\n"
      "指出类型相关问题。",
      ["答案：servaddr 若为 struct sockaddr_in 变量，强制转换应为 (struct sockaddr *)&servaddr。",
       "解析：课件强调用户结构用 sockaddr_in，调用时转为 sockaddr*；漏写 & 是常见错误。"])

    # 13 short
    Q(story, "简答题",
      "为什么仅有主机 IP 不足以标识一个通信进程？",
      ["答案：同一主机上可运行许多进程；需用端口号区分同机不同进程。",
       "完整进程标识 = IP 地址 + 端口号。"])

    # 14 short
    Q(story, "简答题",
      "比较 read/write、send/recv、sendto/recvfrom。",
      ["答案：",
       "• read/write：与文件描述符统一的收发接口。",
       "• send/recv：面向网络，增加 flags 控制参数。",
       "• sendto/recvfrom：UDP 常用，参数中显式携带对端地址；UDP 也可用前两者但需另行指定地址。"])

    # 15 essay
    Q(story, "论述题",
      "论述 TCP 服务器中监听套接字与连接套接字的分工，以及循环服务与并发服务的差异。",
      ["答案要点：",
       "1. 监听套接字：bind+listen，只负责等待新连接；不直接与某一客户做业务数据交换。",
       "2. 连接套接字：accept 返回，专用于与特定客户通信；服务结束后 close(connfd)。",
       "3. 循环模式：同一进程依次处理各 connfd，处理完一个再 accept 下一个，实现简单但吞吐受限。",
       "4. 并发模式：每连接分配进程/线程处理，主进程继续 accept，可同时服务多客户。",
       "5. 多连接可共用服务器端口，内核用四元组区分连接。"],
      hard=True)

    # 16 essay
    Q(story, "论述题",
      "从“有无连接、调用序列、地址参数、适用场景”四方面比较 UDP 与 TCP 套接字编程。",
      ["答案要点：",
       "• 连接：UDP 无连接；TCP 需 connect/accept 建立连接后再收发。",
       "• 调用：UDP：socket→[bind]→sendto/recvfrom→close；TCP 客户：socket→connect→read/write→close；"
       "TCP 服务：socket→bind→listen→accept→read/write→close。",
       "• 地址：UDP 每次 sendto/recvfrom 携带对端地址；TCP 连接建立后地址已关联，可用 read/write。",
       "• 场景：UDP 适合低开销、可容忍丢失或自带可靠性的应用；TCP 适合可靠有序字节流。"],
      hard=True)

    # Drawing questions with embedded figures
    hs = fig_handshake_socket()
    tcp = fig_tcp_flow()
    udp = fig_udp_flow()
    la = fig_listen_accept()

    Q(story, "画图题",
      "画出 TCP 三次握手与 Socket 调用（connect / listen / accept）的时序对应关系，"
      "并标注握手报文与 API 返回时机。",
      ["参考答案图如下（应用层调用与内核三次握手对照）：",
       "要点：服务端先 socket/bind/listen 并阻塞在 accept；客户端 connect 触发①SYN→②SYN+ACK→③ACK；"
       "握手完成后 connect 返回，accept 返回 connfd，随后双方用 read/write 交换数据。"],
      fig_paths=[hs],
      hard=True)

    Q(story, "画图题",
      "画出基于 TCP 的回音服务客户端与服务器交互图（含 socket/bind/listen/accept/connect 与数据交换、关闭）。",
      ["参考答案图如下："],
      fig_paths=[tcp])

    Q(story, "画图题",
      "画出基于 UDP 的回音服务客户端与服务器交互图。",
      ["参考答案图如下：",
       "注意：无连接；服务端 while 循环中 recvfrom/sendto 可服务不同客户端。"],
      fig_paths=[udp])

    Q(story, "画图题",
      "画出 TCP 服务器监听套接字、已完成连接队列与多个连接套接字（connfd）的关系示意图。",
      ["参考答案图如下："],
      fig_paths=[la],
      hard=True)

    # more mixed
    Q(story, "简答题",
      "课件中 TCP/UDP 样例对返回值有何 Warning？编程时应如何处理？",
      ["答案：样例未充分考虑 sendto/recvfrom 或 read/write 返回的实际字节数可能小于期望。",
       "应检查返回值：处理错误（-1）、EINTR 重试、短读/短写循环直至传完或对端关闭。"])

    Q(story, "单选题",
      "下列关于 close(TCP fd) 的叙述正确的是：",
      ["答案：会向对端发送关闭连接的消息，并在连接关闭后释放资源。",
       "解析：课件区分 TCP close 与 UDP close（UDP 主要释放本地资源）。"])

    Q(story, "填空题",
      "系统内部用 ______、______、______、______ 组成的四元组区分不同 TCP 连接。",
      ["答案：源 IP、源端口、目的 IP、目的端口。"],
      hard=True)

    Q(story, "代码填空",
      "TCP 服务端：listenfd = socket(AF_INET, SOCK_STREAM, 0); … bind; _____ (listenfd, LISTENQ);"
      "循环中 connfd = _____ (listenfd, …); str_echo(connfd);",
      ["答案：listen；accept。"])

    Q(story, "论述题",
      "结合回音服务，说明为何客户端 close 后服务器 str_echo 中的 read 会结束循环。",
      ["答案要点：",
       "客户端 close 使 TCP 发送 FIN；服务器端对该连接的 read 读到 0（EOF）。",
       "str_echo 中 while ((n=read(...))>0) 条件失败从而结束回写；随后可 close(connfd) 并回到 accept。",
       "若服务器过早关闭，客户端 str_cli 中 read==0 则报 server terminated prematurely。"],
      hard=True)

    story.append(PageBreak())
    story.append(H1("试题统计"))
    easy = sum(1 for q in QUESTIONS if not q["hard"])
    hard = sum(1 for q in QUESTIONS if q["hard"])
    types = {}
    for q in QUESTIONS:
        types[q["type"]] = types.get(q["type"], 0) + 1
    story.append(P(f"总题量：{len(QUESTIONS)} 题（简单 {easy} / 较难 {hard}）", "CNBody"))
    story.append(P("题型分布：" + "；".join(f"{k} {v}" for k, v in types.items()), "CNBody"))
    story.append(P("画图题答案均已嵌入矢量/位图示意图。", "CNMeta"))
    return story


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("CN", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(PAGE_W / 2, 1.2 * cm, f"第 {doc.page} 页")
    canvas.restoreState()


def build_pdf(path, story):
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=1.5 * cm,
        bottomMargin=1.8 * cm,
        title=path.stem,
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    k_path = OUT_DIR / "知识清单.pdf"
    t_path = OUT_DIR / "测试题_含答案.pdf"

    print("Building knowledge PDF...")
    build_pdf(k_path, build_knowledge())
    print(f"OK {k_path} items={len(KNOWLEDGE_ITEMS)}")

    print("Building test PDF...")
    build_pdf(t_path, build_test())
    easy = sum(1 for q in QUESTIONS if not q["hard"])
    hard = sum(1 for q in QUESTIONS if q["hard"])
    print(f"OK {t_path} questions={len(QUESTIONS)} easy={easy} hard={hard}")
    print("DONE")


if __name__ == "__main__":
    main()
