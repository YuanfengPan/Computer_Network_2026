# -*- coding: utf-8 -*-
"""第一讲(2) 网络基础知识：知识清单 + 测试题(含答案)"""
import os
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Rectangle
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, HRFlowable, KeepTogether,
)

OUT = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\02_第一讲_网络基础知识"
FIG = os.path.join(OUT, "_figures")
os.makedirs(FIG, exist_ok=True)

FONT = "MSYH"
pdfmetrics.registerFont(TTFont(FONT, r"C:\Windows\Fonts\msyh.ttc", subfontIndex=0))
FP = font_manager.FontProperties(fname=r"C:\Windows\Fonts\msyh.ttc")
plt.rcParams["axes.unicode_minus"] = False

# 知识清单条目计数（生成时累加）
KNOWLEDGE_ITEMS = []


def count_item(text):
    KNOWLEDGE_ITEMS.append(text)
    return text


def S():
    base = getSampleStyleSheet()

    def st(name, parent, **kw):
        return ParagraphStyle(name, parent=base[parent], fontName=FONT, **kw)

    return {
        "title": st("t", "Title", fontSize=17, leading=24, alignment=TA_CENTER,
                    spaceAfter=10, textColor=colors.HexColor("#1a365d")),
        "h1": st("h1", "Heading1", fontSize=13, leading=20, spaceBefore=12, spaceAfter=6,
                 textColor=colors.HexColor("#1a365d")),
        "h2": st("h2", "Heading2", fontSize=11.5, leading=17, spaceBefore=8, spaceAfter=4,
                 textColor=colors.HexColor("#2c5282")),
        "h3": st("h3", "Heading3", fontSize=10.5, leading=15, spaceBefore=6, spaceAfter=3,
                 textColor=colors.HexColor("#2b6cb0")),
        "body": st("b", "Normal", fontSize=10, leading=15, alignment=TA_JUSTIFY, spaceAfter=3),
        "item": st("i", "Normal", fontSize=10, leading=15, leftIndent=10, spaceAfter=2),
        "sub": st("s", "Normal", fontSize=9.5, leading=14, leftIndent=26, spaceAfter=1,
                  textColor=colors.HexColor("#2d3748")),
        "meta": st("m", "Normal", fontSize=9, leading=12, alignment=TA_CENTER,
                   textColor=colors.HexColor("#4a5568"), spaceAfter=6),
        "q": st("q", "Normal", fontSize=10.5, leading=15, spaceBefore=7, spaceAfter=3),
        "opt": st("o", "Normal", fontSize=10, leading=14, leftIndent=16, spaceAfter=1),
        "ans": st("a", "Normal", fontSize=10, leading=14, leftIndent=4, spaceBefore=2,
                  textColor=colors.HexColor("#276749")),
        "exp": st("e", "Normal", fontSize=9.5, leading=14, leftIndent=4, spaceAfter=5,
                  textColor=colors.HexColor("#2c5282")),
        "tip": st("tip", "Normal", fontSize=9, leading=12, textColor=colors.HexColor("#718096")),
        "warn": st("w", "Normal", fontSize=9.5, leading=14, leftIndent=10, spaceAfter=2,
                   textColor=colors.HexColor("#c05621")),
    }


def P(t, st):
    return Paragraph(str(t).replace("\n", "<br/>"), st)


def hr():
    return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e0"),
                      spaceBefore=3, spaceAfter=6)


def footer(c, doc):
    c.saveState()
    c.setFont(FONT, 8)
    c.setFillColor(colors.grey)
    c.drawCentredString(A4[0] / 2, 12 * mm, f"— {doc.page} —")
    c.restoreState()


def save_fig(fig, name, w=6.5, h=3.4):
    path = os.path.join(FIG, name)
    fig.set_size_inches(w, h)
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def img(path, width=15.5 * cm):
    with PILImage.open(path) as im:
        w, h = im.size
    return Image(path, width=width, height=width * h / w)


# ===================== 画图题用图 =====================
def fig_osi_tcpip():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.2))
    osi = ["应用层", "表示层", "会话层", "传输层", "网络层", "数据链路层", "物理层"]
    tcp = ["应用层", "传输层", "互联网层(网络层)", "网络接口层"]
    colors_osi = ["#fed7d7", "#feebc8", "#faf089", "#c6f6d5", "#bee3f8", "#e9d8fd", "#e2e8f0"]
    colors_tcp = ["#fed7d7", "#c6f6d5", "#bee3f8", "#e9d8fd"]
    for ax, title, layers, cols in [
        (axes[0], "OSI 七层模型", osi, colors_osi),
        (axes[1], "TCP/IP 四层模型", tcp, colors_tcp),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, len(layers) + 1)
        ax.axis("off")
        ax.set_title(title, fontproperties=FP, fontsize=11)
        for i, (lab, c) in enumerate(zip(reversed(layers), reversed(cols))):
            y = i + 0.4
            ax.add_patch(FancyBboxPatch((1.2, y), 7.6, 0.85, boxstyle="round,pad=0.02",
                                        facecolor=c, edgecolor="#2d3748", lw=1))
            ax.text(5, y + 0.42, lab, fontproperties=FP, ha="center", va="center", fontsize=9)
    # 对应关系标注
    axes[1].annotate("", xy=(0.3, 3.7), xytext=(-0.2, 3.7),
                     arrowprops=dict(arrowstyle="-", color="white"))
    return save_fig(fig, "osi_tcpip.png", 7.2, 4.0)


def fig_store_forward():
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("存储-转发：整包收齐后才转发", fontproperties=FP, fontsize=11)
    # 三个节点
    for x, lab in [(1.5, "源"), (6, "路由器"), (10.5, "目的")]:
        ax.add_patch(Circle((x, 2.5), 0.55, facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.5))
        ax.text(x, 2.5, lab, fontproperties=FP, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(5.3, 2.5), xytext=(2.15, 2.5),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.5))
    ax.annotate("", xy=(9.85, 2.5), xytext=(6.65, 2.5),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.5))
    ax.text(3.7, 3.2, "L/R", fontproperties=FP, ha="center", fontsize=9, color="#c53030")
    ax.text(8.2, 3.2, "L/R", fontproperties=FP, ha="center", fontsize=9, color="#c53030")
    # 时间轴示意
    ax.add_patch(Rectangle((2.2, 0.6), 3.2, 0.55, facecolor="#fc8181", edgecolor="#c53030"))
    ax.text(3.8, 0.87, "收完整包", fontproperties=FP, ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((6.6, 0.6), 3.2, 0.55, facecolor="#68d391", edgecolor="#276749"))
    ax.text(8.2, 0.87, "再转发", fontproperties=FP, ha="center", va="center", fontsize=8)
    ax.text(6, 4.4, "发送时延 d_trans = L / R ；N跳存储转发总发送时延 ≈ N·L/R（忽略传播）",
            fontproperties=FP, ha="center", fontsize=8)
    return save_fig(fig, "store_forward.png", 7.0, 3.2)


def fig_delay_components():
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("端到端时延组成：d_total = d_proc + d_queue + d_trans + d_prop",
                 fontproperties=FP, fontsize=10)
    parts = [
        (0.5, "处理时延\nd_proc", "#e9d8fd", "查表/校验"),
        (3.7, "排队时延\nd_queue", "#fed7d7", "最不确定"),
        (6.9, "传输时延\nd_trans=L/R", "#bee3f8", "推上链路"),
        (10.3, "传播时延\nd_prop=d/s", "#c6f6d5", "介质传播"),
    ]
    for x, lab, fc, tip in parts:
        ax.add_patch(FancyBboxPatch((x, 1.2), 2.9, 1.8, boxstyle="round,pad=0.05",
                                    facecolor=fc, edgecolor="#2d3748", lw=1.2))
        ax.text(x + 1.45, 2.3, lab, fontproperties=FP, ha="center", va="center", fontsize=9)
        ax.text(x + 1.45, 0.7, tip, fontproperties=FP, ha="center", fontsize=8, color="#4a5568")
    return save_fig(fig, "delay_parts.png", 7.2, 3.0)


def fig_encapsulation():
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("发送端层层封装 / 接收端层层解封装", fontproperties=FP, fontsize=11)
    layers = [
        (6.5, "应用数据 Data", "#fed7d7", 8.5),
        (5.2, "Ht | Data", "#feebc8", 8.5),
        (3.9, "Hn | Ht | Data", "#bee3f8", 9.2),
        (2.6, "Hl | Hn | Ht | Data", "#c6f6d5", 9.8),
        (1.3, "比特流 01011…", "#e2e8f0", 9.8),
    ]
    for y, lab, fc, w in layers:
        x = (12 - w) / 2
        ax.add_patch(FancyBboxPatch((x, y), w, 1.0, boxstyle="round,pad=0.03",
                                    facecolor=fc, edgecolor="#2d3748", lw=1))
        ax.text(6, y + 0.5, lab, fontproperties=FP, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(10.5, 1.8), xytext=(10.5, 7.2),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.text(11.2, 4.5, "封装\n↓", fontproperties=FP, ha="center", va="center", fontsize=8,
            color="#2b6cb0")
    ax.text(1.2, 7.3, "应用层", fontproperties=FP, fontsize=7, color="#718096")
    ax.text(1.2, 1.5, "物理层", fontproperties=FP, fontsize=7, color="#718096")
    return save_fig(fig, "encap.png", 7.0, 3.8)


def fig_packet_vs_circuit():
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4))
    # 电路交换
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("电路交换（预留资源）", fontproperties=FP, fontsize=10)
    ax.plot([1, 9], [4.5, 4.5], "k-", lw=2)
    ax.plot([1, 9], [3.0, 3.0], color="#a0aec0", lw=2)
    ax.plot([1, 9], [1.5, 1.5], color="#a0aec0", lw=2)
    ax.text(5, 4.8, "专用时隙/频段（即使空闲也不共享）", fontproperties=FP, ha="center", fontsize=8)
    ax.text(5, 0.5, "适合恒定速率；难应对突发", fontproperties=FP, ha="center", fontsize=8,
            color="#c53030")
    # 分组交换
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("分组交换（统计复用）", fontproperties=FP, fontsize=10)
    ax.plot([1, 9], [3, 3], "k-", lw=2.5)
    for i, (x, c) in enumerate([(2, "#fc8181"), (3.5, "#63b3ed"), (5, "#fc8181"),
                                 (6.5, "#68d391"), (8, "#63b3ed")]):
        ax.add_patch(Rectangle((x - 0.35, 2.55), 0.7, 0.9, facecolor=c, edgecolor="#2d3748"))
    ax.text(5, 4.5, "按需共享带宽（红/蓝/绿分组混传）", fontproperties=FP, ha="center", fontsize=8)
    ax.text(5, 0.8, "适合突发；可能排队/丢包", fontproperties=FP, ha="center", fontsize=8,
            color="#2b6cb0")
    return save_fig(fig, "pkt_ckt.png", 7.4, 3.4)


def fig_isp_hierarchy():
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("互联网层级结构示意", fontproperties=FP, fontsize=11)

    def box(x, y, w, h, text, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03",
                                    facecolor=fc, edgecolor="#2d3748", lw=1))
        ax.text(x + w / 2, y + h / 2, text, fontproperties=FP, ha="center", va="center", fontsize=8)

    box(3.5, 8.2, 5, 1.0, "Tier-1 ISP（全球主干，对等互不结算）", "#feb2b2")
    box(1.5, 6.2, 3.5, 1.0, "地区 ISP / Tier-2", "#faf089")
    box(7.0, 6.2, 3.5, 1.0, "地区 ISP / Tier-2", "#faf089")
    box(0.5, 4.0, 2.8, 0.9, "Access ISP", "#bee3f8")
    box(3.6, 4.0, 2.8, 0.9, "Access ISP", "#bee3f8")
    box(6.7, 4.0, 2.8, 0.9, "校园/企业网", "#bee3f8")
    box(9.5, 4.0, 2.2, 0.9, "家庭", "#bee3f8")
    box(4.0, 2.0, 4.0, 1.0, "内容提供商网络 / CDN（如Google）", "#c6f6d5")
    box(0.3, 7.5, 1.8, 0.7, "IXP", "#e9d8fd")
    ax.annotate("", xy=(4.5, 8.2), xytext=(3.2, 7.1),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1))
    ax.annotate("", xy=(6.5, 8.2), xytext=(8.5, 7.1),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1))
    ax.text(6, 0.6, "IXP：互联网交换点；对等(peering)链路连接大ISP", fontproperties=FP,
            ha="center", fontsize=8, color="#4a5568")
    return save_fig(fig, "isp_hier.png", 7.2, 4.0)


def fig_routing_forwarding():
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("路由（全局规划）与转发（本地执行）", fontproperties=FP, fontsize=11)
    # 路由算法框
    ax.add_patch(FancyBboxPatch((0.5, 4.5), 3.2, 1.8, boxstyle="round,pad=0.05",
                                facecolor="#e9d8fd", edgecolor="#6b46c1", lw=1.2))
    ax.text(2.1, 5.4, "路由算法\n（全局）", fontproperties=FP, ha="center", va="center", fontsize=9)
    # 路由表
    ax.add_patch(FancyBboxPatch((4.5, 3.8), 3.5, 2.8, boxstyle="round,pad=0.05",
                                facecolor="#fefcbf", edgecolor="#975a16", lw=1.2))
    ax.text(6.25, 6.2, "路由表", fontproperties=FP, ha="center", fontsize=9)
    ax.text(6.25, 5.4, "目的前缀 → 出端口", fontproperties=FP, ha="center", fontsize=8)
    ax.text(6.25, 4.6, "0111 → 2\n0100 → 3", fontproperties=FP, ha="center", fontsize=8)
    # 转发
    ax.add_patch(FancyBboxPatch((8.8, 4.5), 2.8, 1.8, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749", lw=1.2))
    ax.text(10.2, 5.4, "转发\n（本地查表）", fontproperties=FP, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(4.4, 5.4), xytext=(3.8, 5.4),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.3))
    ax.annotate("", xy=(8.7, 5.4), xytext=(8.1, 5.4),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.3))
    ax.text(6, 2.2, "路由：算路径、写路由表；转发：看分组目的地址，选输出链路",
            fontproperties=FP, ha="center", fontsize=8.5)
    ax.text(6, 1.2, "可在路由器 / 子网 / ISP 等不同粒度体现", fontproperties=FP,
            ha="center", fontsize=8, color="#4a5568")
    return save_fig(fig, "route_fwd.png", 7.0, 3.6)


def fig_fdm_tdm():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2))
    ax = axes[0]
    ax.set_title("FDM 频分复用", fontproperties=FP, fontsize=10)
    for i, c in enumerate(["#fc8181", "#63b3ed", "#68d391", "#f6ad55"]):
        ax.add_patch(Rectangle((0.5, i + 0.3), 8, 0.7, facecolor=c, edgecolor="#2d3748"))
        ax.text(4.5, i + 0.65, f"用户{i+1}", fontproperties=FP, ha="center", va="center", fontsize=8)
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 4.5)
    ax.set_xlabel("时间 →", fontproperties=FP, fontsize=8)
    ax.set_ylabel("频率", fontproperties=FP, fontsize=8)
    ax.set_yticks([])
    ax.set_xticks([])

    ax = axes[1]
    ax.set_title("TDM 时分复用", fontproperties=FP, fontsize=10)
    cols = ["#fc8181", "#63b3ed", "#68d391", "#f6ad55"]
    for t in range(8):
        c = cols[t % 4]
        ax.add_patch(Rectangle((t + 0.5, 1.2), 0.9, 2.0, facecolor=c, edgecolor="#2d3748"))
        ax.text(t + 0.95, 2.2, f"U{(t % 4)+1}", fontproperties=FP, ha="center", va="center", fontsize=7)
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 4.5)
    ax.set_xlabel("时间 →", fontproperties=FP, fontsize=8)
    ax.set_ylabel("频率", fontproperties=FP, fontsize=8)
    ax.set_yticks([])
    ax.set_xticks([])
    return save_fig(fig, "fdm_tdm.png", 7.2, 3.2)


def fig_host_stack():
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("主机内部：用户态 / 内核 / 网卡", fontproperties=FP, fontsize=11)
    rows = [
        (5.2, "用户软件（调用 socket 收发）", "#fed7d7"),
        (3.6, "内核协议栈（与网卡无关）", "#bee3f8"),
        (2.0, "内核驱动（特定网卡）", "#c6f6d5"),
        (0.5, "网卡 NIC（对外通信硬件）", "#e2e8f0"),
    ]
    for y, lab, fc in rows:
        ax.add_patch(FancyBboxPatch((1.5, y), 7, 1.2, boxstyle="round,pad=0.04",
                                    facecolor=fc, edgecolor="#2d3748", lw=1.1))
        ax.text(5, y + 0.6, lab, fontproperties=FP, ha="center", va="center", fontsize=9)
    return save_fig(fig, "host_stack.png", 6.5, 3.6)


# ===================== 知识清单 =====================
def build_knowledge(st):
    story = []
    story.append(P("计算机网络 · 知识清单", st["title"]))
    story.append(P("第一讲（2）网络基础知识｜紧扣课件｜可复习", st["meta"]))
    story.append(hr())

    # 1
    story.append(P("一、课程主线与“分而治之”", st["h1"]))
    for t in [
        count_item("基本目标：信息的传输；终极目标：更快、更稳定、更好用。"),
        count_item("方法论：把大问题分解为小问题 → 逐一解决 → 归并成大问题的解（分而治之）。"),
        count_item("网络学什么：实体、服务、协议、实现与管理；怎么学：分层架构。"),
        count_item("主要问题维度：对等实体识别与命名、组织形式、服务与传输接口、性能与可靠性/安全、协议格式语义顺序、功能到实体的映射与资源调度。"),
    ]:
        story.append(P("• " + t, st["item"]))

    # 2
    story.append(P("二、实体：网络构成与命名", st["h1"]))
    story.append(P("2.1 按覆盖范围分类", st["h2"]))
    for t in [
        count_item("PAN 个域网：短距离（约10米内），如蓝牙耳机。"),
        count_item("LAN 局域网：局部区域（办公楼/办公室），如企业以太网、WLAN。"),
        count_item("MAN 城域网：覆盖一座城市。"),
        count_item("WAN 广域网：跨地区/国家的大范围网络。"),
        count_item("今天的互联网 = “网络的网络”，由多层子网嵌套构成；ISP 提供接入与互连。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("2.2 边缘 / 接入 / 核心", st["h2"]))
    for t in [
        count_item("网络边缘：端系统（主机 Host）——桌面机、移动设备、服务器、物联网终端等。"),
        count_item("主机功能：运行应用程序；向接入网发送/接收数据。"),
        count_item("接入网：连接边缘端系统与边缘路由器（通往远程主机路径上的第一台路由器）。"),
        count_item("网络核心：路由器、链路层交换机与通信链路构成的网状网；关键技术是分组交换。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("2.3 主机内部与命名", st["h2"]))
    for t in [
        count_item("硬件：网卡；内核：驱动（依赖网卡）+ 协议栈（与网卡无关）；用户态经 socket 调用。"),
        count_item("MAC 地址：48位设备ID，厂商分配保证全球唯一，烧录在网卡，不便修改。"),
        count_item("IP 地址：IPv4 32位 / IPv6 128位，可配置，便于管理与路由。"),
        count_item("主机名：便于记忆的字符串（再经DNS等映射到IP）。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("2.4 物理介质与单位易混点", st["h2"]))
    for t in [
        count_item("传输单元：bit；引导型介质（双绞线/同轴/光纤）vs 非引导型（无线电/卫星）。"),
        count_item("双绞线：网线4对；Cat5约100Mbps~1Gbps，Cat6可达10Gbps。同轴：同心铜导线，多频率通道。"),
        count_item("光纤：光脉冲传bit；高速、低误码、抗电磁干扰、中继距离远。"),
        count_item("无线：半双工；受反射/遮挡/干扰影响。WiFi约10米；蜂窝约10km；同步卫星往返约280ms。"),
        count_item("【易混】存储常用Byte，K/M/G按2^10；传输常用bit，K/M/G按10^3；1B=8b（大小写敏感）。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("2.5 接入技术对比", st["h2"]))
    for t in [
        count_item("DSL：电话线到DSLAM；语音与数据可同时；ADSL上下行不对称（标称下行可达数十Mbps，实际上行常&lt;1Mbps）。拨号不能语音数据同时。"),
        count_item("同轴Cable/HFC：多家庭共享头端；下行可达约40Mbps–1.2Gbps。"),
        count_item("FTTH：光纤到户；AON每户独立（快但贵/耗能）；PON共享分光（便宜），OLT在ISP侧，ONU/ONT在用户侧。"),
        count_item("无线接入：WLAN/WiFi（建筑内）与广域蜂窝（2G–5G，运营商）。家庭常混合有线以太网+WiFi（路由/防火墙/NAT常合一）。"),
        count_item("企业网：内部以太网交换机+WiFi，经网关/专线接入ISP。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("2.6 Internet 架构与 ISP 层级", st["h2"]))
    for t in [
        count_item("Access ISP 两两直连不可扩展：链路数 O(N²)。"),
        count_item("演进：Access → Global ISP → 多Global ISP互连 → IXP/peering → Regional ISP 夹在中间。"),
        count_item("Tier-1：全球最高级，互不结算对等；Tier-2常需向上游付流量费。"),
        count_item("IXP/IX：互联网交换点，便于多方交换流量。POP：point-of-presence。"),
        count_item("内容提供商网络/CDN：大厂自建网络贴近用户，通常不为他人转发业务流量。"),
    ]:
        story.append(P("• " + t, st["item"]))

    # 3
    story.append(P("三、服务：路由转发、交换方式与性能", st["h1"]))
    story.append(P("3.1 路由与转发", st["h2"]))
    for t in [
        count_item("路由（规划，全局）：路由算法算路径，结果写入路由表。"),
        count_item("转发（执行，本地）：查本地路由表，把分组送到下一跳输出链路。"),
        count_item("粒度可变：单台路由器 / 子网 / ISP 均可视为“结点”。"),
        count_item("路由器逻辑：各输入端口经出口选择与交换结构（Switch Fabric）到输出端口。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("3.2 分组交换 vs 电路交换", st["h2"]))
    for t in [
        count_item("分组交换：消息切成packet，首部含地址；存储-转发；路径可独立选择；统计多路复用。"),
        count_item("存储转发：整包收齐才发；单跳发送时延 L/R；带来额外发送时延。"),
        count_item("电路交换：先建连并预留带宽/交换能力；资源独占；故障则中断；用FDM/TDM等复用。"),
        count_item("对比：电路有性能保障但难灵活复用；分组灵活、抗毁、适合突发，但易拥塞排队/丢包，难严格QoS。"),
        count_item("虚电路：用分组模拟电路，开销大且仍与其他流量竞争，非公认终极方案。"),
        count_item("算例：1Mbps链路，用户活跃时占100kb/s且10%时间活跃 → 电路最多10用户；分组可支持更多（二项分布估计同时活跃超10的概率极小）。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("3.3 面向连接 / 无连接", st["h2"]))
    for t in [
        count_item("面向连接：先建立对话再传数据（类比电话）；六原语：连接请求/接受、数据请求/应答、断开请求/确认。"),
        count_item("无连接：无需事先建连（类比邮政/快递）；过程中不必逐步应答。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("3.4 性能指标（核心公式）", st["h2"]))
    for t in [
        count_item("带宽：信道最高数据率（bit/s）。吞吐量：实际通过某点的数据率；goodput为有用信息率。"),
        count_item("比特率：主机往信道发送的数据率。利用率：信道被占用时间比例。丢包率：丢失占比。"),
        count_item("包转发率PPS：每秒转发包数；线速=满负载达端口最高速率。【易混】大包PPS更小，交换机上通常大包更容易线速。"),
        count_item("总时延 d_total = d_proc + d_queue + d_trans + d_prop。"),
        count_item("d_trans = L/R（长度/链路速率）；d_prop = Distance/s（距离/传播速度；光纤约2/3光速）。"),
        count_item("排队：到达率&gt;链路速率则排队；缓冲满则丢包；排队最不确定，严重可达秒级。"),
        count_item("Little定律：L = A × W（平均队长=平均到达率×平均等待时间）。"),
        count_item("RTT：发出到收到确认的往返时间（可用ping测）。时延带宽积=传播时延×带宽（“管道”中的bit数）。"),
        count_item("抖动Jitter：时延变化；多媒体中延迟过大可致“延迟丢包”。"),
        count_item("其他保障：可靠性（恰好一次）、完整性、隐私性、可审计性。"),
    ]:
        story.append(P("• " + t, st["item"]))

    # 4
    story.append(P("四、协议与实现管理", st["h1"]))
    for t in [
        count_item("协议：为数据交换建立的规则/标准/约定；双方共同遵守。"),
        count_item("三要素：语法（格式）、语义（含义与动作）、时序（顺序）。"),
        count_item("封装：Header + Payload；头部指示如何处理分组。"),
        count_item("实现权衡：如丢包重传放在端系统还是网络核心；资源分配兼顾效率、公平与开销。"),
        count_item("例：UDP=主机端到端不可靠；TCP=主机端到端可靠；DCTCP=主机+交换机，带一定性能保障。"),
    ]:
        story.append(P("• " + t, st["item"]))

    # 5
    story.append(P("五、分层架构", st["h1"]))
    story.append(P("5.1 为何分层", st["h2"]))
    for t in [
        count_item("好处：降复杂度、模块独立、统一接口互通、加速演进（应用不必为每种接入单独开发）。"),
        count_item("坏处：额外开销；有时需要跨层信息。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("5.2 OSI 与 TCP/IP", st["h2"]))
    for t in [
        count_item("OSI七层（底→顶）：物理、数据链路、网络、传输、会话、表示、应用。先有模型后设计协议，偏通用。"),
        count_item("物理层：机械/电气/时序/介质，传0/1。链路层：成帧、检错纠错、MAC地址、共享信道接入、流量控制防淹没。"),
        count_item("网络层：host-to-host，路由与路由协议、QoS、异构互联（IPv4 32位/IPv6 128位）。"),
        count_item("传输层：进程到进程（端口）；可靠(TCP类)或不可靠(UDP类)。会话/表示：会话同步与数据表示；应用层提供应用服务调用。"),
        count_item("TCP/IP四层：网络接口、互联网、传输、应用（Vint Cerf & Bob Kahn，1974；先有协议栈后有模型描述）。"),
        count_item("对应：TCP/IP应用层≈OSI应用+表示+会话；互联网层≈网络层且仅无连接(IP)；接口层含物理+链路思想。"),
        count_item("OSI不足：实现少、分层不均、功能重复、政治因素等。TCP/IP不足：核心概念区分弱、接口层非严格分层、模型未完整含物理/链路。"),
        count_item("史实：多数人曾以为TCP临时、OSI终局；教材后改口“OSI失败：糟糕时机/技术/实现/政策”。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(P("5.3 本课程分层（实用视角）", st["h2"]))
    for t in [
        count_item("以TCP/IP为基础学通用原理；常借用OSI术语：L2链路、L3网络/互联网、L4传输、L7应用。"),
        count_item("接入层(L1+L2)：实体=网卡，命名=MAC，协议如以太网/WiFi；成帧、检错、链路复用；接口=单链路。"),
        count_item("网络层：实体=主机，命名=IP，协议IP/BGP/ICMP/ARP；路由/流量工程；接口=跨多跳主机通信。"),
        count_item("传输层：实体=套接字，命名=IP+端口，TCP/UDP；连接、重传、拥塞控制；接口=端到端（屏蔽路径）。"),
        count_item("应用层：实体=应用程序，命名=域名+端口；HTTP/DNS/FTP等；面向应用优化。"),
        count_item("协议是水平的（对等实体对话）；接口是垂直的（上层调用下层）。"),
        count_item("发送层层加头，接收层层剥头；交换机多做L1–L2，路由器到L3，主机实现全栈。"),
        count_item("端到端原则：聪明终端+简单网络；复杂可靠功能多在端系统 → 核心可扩展。"),
        count_item("IP沙漏：IP over everything & Everything over IP；核心简单查表转发。"),
        count_item("局限：层间功能重叠；IP难升级；资源/性能依赖端系统粗粒度控制；端间缺乏协同。"),
    ]:
        story.append(P("• " + t, st["item"]))

    story.append(Spacer(1, 8))
    story.append(hr())
    story.append(P(f"本清单共整理知识条目：{len(KNOWLEDGE_ITEMS)} 条｜参考课件第一讲_(2) 网络基础知识｜教材1.1–1.5",
                   st["meta"]))
    return story


# ===================== 测试题 =====================
def build_quiz(st, figs):
    story = []
    story.append(P("计算机网络 · 测试题（含答案与详解）", st["title"]))
    story.append(P("第一讲（2）网络基础知识｜含简单题与难题｜答案附后", st["meta"]))
    story.append(hr())

    questions = []  # (id, type, stem_flowables_fn, answer, explanation, difficulty)

    # ---- 单选 ----
    questions.append({
        "id": 1, "type": "单选", "diff": "简单",
        "stem": "下列关于PAN/LAN/MAN/WAN的描述，正确的是：",
        "opts": [
            "A. PAN覆盖一座城市，典型如城域光纤环",
            "B. LAN覆盖范围一般限于局部区域，如企业/办公楼网络",
            "C. WAN半径通常在10米以内，如蓝牙",
            "D. MAN一定是全球级Tier-1网络",
        ],
        "ans": "B",
        "exp": "课件：PAN约10米内；LAN局部；MAN城市；WAN跨地区/国家。B正确。",
    })
    questions.append({
        "id": 2, "type": "单选", "diff": "简单",
        "stem": "边缘路由器是指：",
        "opts": [
            "A. 数据中心内部任意一台核心交换机",
            "B. 端系统去往任何其他远程端系统路径上的第一台路由器",
            "C. 仅负责二层转发的家庭AP",
            "D. Tier-1骨干上的任意一台路由器",
        ],
        "ans": "B",
        "exp": "接入网目标是把主机连到边缘路由器；定义即路径上第一台路由器。",
    })
    questions.append({
        "id": 3, "type": "单选", "diff": "简单",
        "stem": "IPv4与IPv6地址长度分别为：",
        "opts": ["A. 48位与128位", "B. 32位与128位", "C. 32位与64位", "D. 64位与128位"],
        "ans": "B",
        "exp": "课件明确：IPv4 32位，IPv6 128位；MAC才是48位。",
    })
    questions.append({
        "id": 4, "type": "单选", "diff": "简单",
        "stem": "存储-转发机制下，将L bit分组以速率R发送到链路上的发送时延为：",
        "opts": ["A. L·R", "B. R/L", "C. L/R", "D. 2L/R"],
        "ans": "C",
        "exp": "d_trans = L/R。例：L=10kb，R=100Mbps → 0.1ms。",
    })
    questions.append({
        "id": 5, "type": "单选", "diff": "中等",
        "stem": "关于DSL与拨号上网，正确的是：",
        "opts": [
            "A. 拨号可同时传语音与数据，DSL不能",
            "B. 现代DSL可在电话线上同时传语音与数据，数据进Internet、语音进电话网",
            "C. ADSL上下行严格对称且实际上行通常高于下行",
            "D. DSL必须使用同轴电缆头端HFC",
        ],
        "ans": "B",
        "exp": "课件对比：拨号无法语音数据同时；DSL经DSLAM，ADSL不对称。",
    })
    questions.append({
        "id": 6, "type": "单选", "diff": "中等",
        "stem": "Access ISP两两建立链路的主要问题是：",
        "opts": [
            "A. 物理层无法编码",
            "B. 链路数量随ISP数N呈O(N²)增长，可扩展性差",
            "C. 无法支持IP",
            "D. 必须使用电路交换",
        ],
        "ans": "B",
        "exp": "课件强调可扩展性问题：O(N²)链路，新ISP需连已有全部ISP。",
    })
    questions.append({
        "id": 7, "type": "单选", "diff": "中等",
        "stem": "下列哪项最符合“转发”的定义？",
        "opts": [
            "A. 全局运行路由算法更新全网拓扑视图",
            "B. 本地根据目的地址查路由表，将分组送到输出链路",
            "C. 在应用层选择HTTP或FTP",
            "D. 仅在电路交换中存在的操作",
        ],
        "ans": "B",
        "exp": "路由=全局规划；转发=本地执行查表。",
    })
    questions.append({
        "id": 8, "type": "单选", "diff": "难题",
        "stem": "1 Mb/s链路，每用户活跃时占100 kb/s且仅10%时间活跃。电路交换最多支持用户数、以及“35用户时同时活跃>10人概率很小”所依据的模型，正确的是：",
        "opts": [
            "A. 最多100用户；泊松过程到达",
            "B. 最多10用户；二项分布",
            "C. 最多10用户；只由中心极限定理保证",
            "D. 最多35用户；均匀分布",
        ],
        "ans": "B",
        "exp": "1000/100=10，电路最多10；课件写明用二项分布估算35用户时>10人同时传的概率&lt;0.0004。",
    })
    questions.append({
        "id": 9, "type": "单选", "diff": "难题",
        "stem": "在交换机上实现线速时，下列判断更合理的是：",
        "opts": [
            "A. 小包一定更容易线速，因为处理更简单",
            "B. 大包通常更容易线速，因为同样带宽下PPS更小",
            "C. 线速与包长无关",
            "D. 只有UDP包能线速",
        ],
        "ans": "B",
        "exp": "课件笔记：大包PPS更小，交换机上大包更容易实现线速。",
    })
    questions.append({
        "id": 10, "type": "单选", "diff": "中等",
        "stem": "TCP/IP参考模型与OSI比较，正确的是：",
        "opts": [
            "A. TCP/IP先有完整七层模型，再发明TCP与IP",
            "B. TCP/IP互联网层同时强制支持面向连接与无连接",
            "C. TCP/IP应用层大致包含OSI的应用、表示、会话层功能",
            "D. OSI网络层只能做无连接通信",
        ],
        "ans": "C",
        "exp": "先有TCP/IP协议栈后有模型；IP无连接；OSI网络层可支持两种；应用层合并上层。",
    })

    # ---- 多选 ----
    questions.append({
        "id": 11, "type": "多选", "diff": "简单",
        "stem": "下列属于引导型传输介质的有：",
        "opts": ["A. 双绞线", "B. 同轴电缆", "C. 光纤", "D. 陆地无线电"],
        "ans": "A、B、C",
        "exp": "引导型在固体介质中传播；无线电属非引导型。",
    })
    questions.append({
        "id": 12, "type": "多选", "diff": "中等",
        "stem": "分组交换相对电路交换的优点包括：",
        "opts": [
            "A. 更适合突发流量，统计复用提高利用率",
            "B. 无需先建立连接即可发送",
            "C. 天然提供严格的端到端带宽预留与零抖动保证",
            "D. 路径可切换，抗毁性较好",
        ],
        "ans": "A、B、D",
        "exp": "分组交换缺点恰是难QoS、易排队丢包；C不是优点。",
    })
    questions.append({
        "id": 13, "type": "多选", "diff": "中等",
        "stem": "端到端总时延通常包括以下哪些成分？",
        "opts": ["A. 处理时延", "B. 排队时延", "C. 传输时延", "D. 传播时延"],
        "ans": "A、B、C、D",
        "exp": "d_total = d_proc + d_queue + d_trans + d_prop。",
    })
    questions.append({
        "id": 14, "type": "多选", "diff": "难题",
        "stem": "关于FTTH中AON与PON，正确的有：",
        "opts": [
            "A. AON每用户独立线路，速度快但成本高、能耗大",
            "B. PON用户共享线路，经无源分光器连到OLT",
            "C. OLT位于用户家中，ONU位于ISP机房",
            "D. 我国已大规模采用FTTH",
        ],
        "ans": "A、B、D",
        "exp": "OLT在ISP侧，ONU/ONT在用户侧；C颠倒。",
    })
    questions.append({
        "id": 15, "type": "多选", "diff": "难题",
        "stem": "下列关于分层实现的说法正确的有：",
        "opts": [
            "A. 协议是水平的，接口是垂直的",
            "B. 传统交换机侧重相邻可达，传统路由器支持多跳",
            "C. 端到端原则主张“笨终端、聪明网络”以提升可扩展性",
            "D. IP沙漏使上层应用与下层物理网络可相对独立演进",
        ],
        "ans": "A、B、D",
        "exp": "端到端原则是聪明终端+简单网络，C说反了。",
    })

    # ---- 判断 ----
    tf = [
        (16, "简单", "MAC地址由IEEE把命名空间分给厂商，厂商保证出厂不重名，通常全球唯一且不便修改。",
         "正确", "课件主机命名部分。"),
        (17, "简单", "传输中常用的K/M/G与存储中完全相同，都按2^10进位，且1B=1b。",
         "错误", "传输按10^3、单位bit；存储常2^10、Byte；1B=8b。"),
        (18, "中等", "同步卫星高度约36000km，往返时延约280ms。",
         "正确", "课件无线链路类型。"),
        (19, "中等", "电路交换中预留资源后，即使空闲也可被其他连接统计共享。",
         "错误", "资源专用，空闲也不共享。"),
        (20, "中等", "排队时延是四种时延中最不确定的因素，严重时可达秒级。",
         "正确", "课件性能指标。"),
        (21, "难题", "OSI模型因为技术完美且厂家广泛支持，最终取代了TCP/IP成为互联网事实标准。",
         "错误", "相反：TCP/IP成事实标准；OSI缺少支持，教材称时机/技术/实现/政策糟糕。"),
        (22, "难题", "内容提供商自建网络通常服务于把自己数据中心连近用户，并不一定为其他客户转发任意流量。",
         "正确", "课件：不服务于其他流量。"),
    ]
    for qid, diff, stem, ans, exp in tf:
        questions.append({
            "id": qid, "type": "判断", "diff": diff,
            "stem": stem, "opts": [], "ans": ans, "exp": exp,
        })

    # ---- 填空 ----
    questions.append({
        "id": 23, "type": "填空", "diff": "简单",
        "stem": "网络协议三要素是：______、______、______。",
        "opts": [],
        "ans": "语法；语义；时序（顺序）",
        "exp": "格式、含义功能、操作顺序。",
    })
    questions.append({
        "id": 24, "type": "填空", "diff": "简单",
        "stem": "Little定律：平均队列长度 L = ______ × ______。",
        "opts": [],
        "ans": "平均到达率 A；平均等待时间 W（L=A×W）",
        "exp": "课件给出 L = A × W。",
    })
    questions.append({
        "id": 25, "type": "填空", "diff": "中等",
        "stem": "时延带宽积 = ______ × ______，可理解为按比特计数的链路“管道”长度。",
        "opts": [],
        "ans": "传播时延；带宽",
        "exp": "例：20ms×10Mb/s=2×10^5 bit。",
    })
    questions.append({
        "id": 26, "type": "填空", "diff": "中等",
        "stem": "面向连接服务的六个核心原语包括：连接请求、______、请求数据、应答、请求断开、______。",
        "opts": [],
        "ans": "接受响应（接受连接）；断开连接（确认断开）",
        "exp": "课件六原语配对。",
    })
    questions.append({
        "id": 27, "type": "填空", "diff": "难题",
        "stem": "本课程常用说法中：数据链路层为第__层，互联网/网络层为第__层，传输层为第__层，应用层常称第__层。",
        "opts": [],
        "ans": "2；3；4；7",
        "exp": "省略OSI的5、6层编号习惯。",
    })

    # ---- 简答 ----
    questions.append({
        "id": 28, "type": "简答", "diff": "简单",
        "stem": "简述主机内部“网卡—驱动—协议栈—用户软件”的分工。",
        "opts": [],
        "ans": "网卡负责对外通信硬件；驱动管理特定网卡；内核协议栈做与网卡无关的网络数据处理；用户软件通过socket调用内核接口收发。",
        "exp": "对应课件主机内部结构分层。",
    })
    questions.append({
        "id": 29, "type": "简答", "diff": "中等",
        "stem": "解释统计多路复用，并说明它与电路交换预留的区别。",
        "opts": [],
        "ans": "统计多路复用指多路流量按需共享链路带宽（分组到达才占用）。电路交换为连接预留专用资源，空闲也不给别人。前者利用率高、适合突发；后者性能可预期但浪费且不灵活。",
        "exp": "课件分组交换示意图与对比表。",
    })
    questions.append({
        "id": 30, "type": "简答", "diff": "中等",
        "stem": "为什么说“路由是全局的、转发是本地的”？可举不同粒度例子。",
        "opts": [],
        "ans": "路由通过算法在更大范围计算到达目的的路径并形成表项；转发只在本结点查表选下一跳。粒度可以是路由器、子网或ISP。",
        "exp": "课件网络两大功能。",
    })
    questions.append({
        "id": 31, "type": "简答", "diff": "难题",
        "stem": "从可扩展性与可靠性实现位置角度，阐述端到端原则及其好处。",
        "opts": [],
        "ans": "主张聪明终端、简单网络：丢失恢复等复杂功能主要由端系统完成，网络核心保持简单（如IP转发）。可在不可靠部件上构建可靠服务，并因核心简单而大幅提升可扩展性。",
        "exp": "对比电话网笨终端聪明网络。",
    })

    # ---- 计算 ----
    questions.append({
        "id": 32, "type": "计算", "diff": "简单",
        "stem": "分组长度L=10千比特，链路速率R=100 Mbps。求单跳发送时延（ms）。",
        "opts": [],
        "ans": "0.1 ms",
        "exp": "L=10×10^3 bit，R=100×10^6 bit/s，L/R=10^4/10^8=10^-4 s=0.1 ms。",
    })
    questions.append({
        "id": 33, "type": "计算", "diff": "中等",
        "stem": "传播时延20 ms，带宽10 Mb/s。求时延带宽积（bit）。链路要“充满”才充分利用，含义是什么？",
        "opts": [],
        "ans": "2×10^5 bit；含义：第一个bit到达终点时，已发出的bit数等于时延带宽积，都在管道中。",
        "exp": "20/1000 × 10×10^6 = 2×10^5。",
    })
    questions.append({
        "id": 34, "type": "计算", "diff": "中等",
        "stem": "两台主机比特率分别为100 Mbps与80 Mbps，共同注入同一信道。若信道带宽1000 Mbps，估算该场景下信道吞吐与利用率（假设二者流量都能进入信道且无其他开销）。",
        "opts": [],
        "ans": "吞吐量约180 Mbps；利用率约18%",
        "exp": "课件示例：吞吐180Mbps，带宽1000Mbps，利用率18%。",
    })
    questions.append({
        "id": 35, "type": "计算", "diff": "难题",
        "stem": "存储转发网络中，源到目的经3段速率均为R的链路（2台中间路由器），分组长度L，忽略传播、处理与排队。从源开始发送到目的收齐整包，总时间是多少？若改为电路交换且忽略建链时间、资源独占速率R，总时间又是多少？",
        "opts": [],
        "ans": "分组交换：3L/R；电路交换（忽略建链）：L/R（比特流连续，无需每跳整包存完再发）",
        "exp": "存储转发每跳都要L/R，共3跳；电路一旦通路建立，发送时延近似一次L/R（本题忽略传播）。",
    })
    questions.append({
        "id": 36, "type": "计算", "diff": "难题",
        "stem": "某链路R=1.5 Mbps。平均到达率A=1000包/秒，测得平均队长L=40包。用Little定律估平均排队等待时间W；并简述若缓冲很小会发生什么。",
        "opts": [],
        "ans": "W=L/A=0.04 s=40 ms；缓冲过小则队列易满而丢包。",
        "exp": "L=A×W ⇒ W=40/1000；课件：队列满丢包。",
    })

    # ---- 画图 ----
    questions.append({
        "id": 37, "type": "画图", "diff": "中等",
        "stem": "画出OSI七层与TCP/IP四层模型，并标注两模型上层大致对应关系（文字说明即可）。",
        "opts": [],
        "ans": "见下图。对应：TCP/IP应用层≈OSI应用+表示+会话；传输层对传输层；互联网层≈网络层；网络接口层≈数据链路+物理。",
        "exp": "紧扣课件对比表。",
        "fig_ans": figs["osi"],
    })
    questions.append({
        "id": 38, "type": "画图", "diff": "中等",
        "stem": "画出端到端时延四个组成部分的示意图，并写出d_trans与d_prop公式。",
        "opts": [],
        "ans": "见下图。d_trans=L/R；d_prop=Distance/s。",
        "exp": "处理/排队/传输/传播。",
        "fig_ans": figs["delay"],
    })
    questions.append({
        "id": 39, "type": "画图", "diff": "难题",
        "stem": "画出分组在发送端的层层封装过程（至少标出链路头Hl、网络头Hn、传输头Ht与数据）。",
        "opts": [],
        "ans": "见下图：Data → Ht|Data → Hn|Ht|Data → Hl|Hn|Ht|Data → 比特流。",
        "exp": "发送封装、接收解封装。",
        "fig_ans": figs["encap"],
    })
    questions.append({
        "id": 40, "type": "画图", "diff": "难题",
        "stem": "画出互联网ISP层级示意（含Tier-1、地区ISP、Access、IXP、内容提供商网络中至少四类）。",
        "opts": [],
        "ans": "见下图。",
        "exp": "课件Internet架构演进与层级。",
        "fig_ans": figs["isp"],
    })

    # ---- 论述 ----
    questions.append({
        "id": 41, "type": "论述", "diff": "中等",
        "stem": "比较分组交换与电路交换：机制、复用方式、适用流量、主要优缺点，并说明为何互联网主流采用分组交换。",
        "opts": [],
        "ans": ("电路：建连预留，FDM/TDM等，资源独占，性能稳但浪费、不适应突发、故障中断。"
               "分组：切包存储转发，统计复用，灵活抗毁利用率高，但排队丢包、难严格QoS。"
               "互联网流量突发显著、规模巨大，需要灵活互连与高利用率，故主流分组交换；QoS需求再用别机制补。"),
        "exp": "综合课件对比与算例。",
    })
    questions.append({
        "id": 42, "type": "论述", "diff": "难题",
        "stem": "论述分层的好处与代价，并结合“直播App是否要为3G/4G/5G/WiFi分别开发”“WiFi6是否要改微信”说明接口稳定的意义；最后指出IP中心化实现的优势与现有局限。",
        "opts": [],
        "ans": ("好处：降复杂、独立演进、标准互通；代价：开销与跨层困难。"
               "稳定上下层接口使应用与接入技术解耦：直播不必按每种无线单独开发；WiFi6升级通常也不迫使上层App改协议。"
               "IP沙漏：over everything / everything over IP，核心简单、易互联、上下可创新。"
               "局限：功能重叠、IP难升级、性能依赖端系统、端间协同不足，催生SDN等改进。"),
        "exp": "课件分层好处例题+IP沙漏+局限性。",
    })

    # 题目正文
    story.append(P("【试题部分】", st["h1"]))
    for q in questions:
        head = f"{q['id']}.（{q['type']}·{q['diff']}）{q['stem']}"
        block = [P(head, st["q"])]
        for o in q.get("opts") or []:
            block.append(P(o, st["opt"]))
        if q["type"] == "画图":
            block.append(P("（请在答题纸绘图；标准答案图见解析部分）", st["tip"]))
        story.append(KeepTogether(block))

    story.append(PageBreak())
    story.append(P("【参考答案与详细解析】", st["h1"]))
    story.append(hr())

    for q in questions:
        story.append(P(f"{q['id']}.【{q['type']}】答案：{q['ans']}", st["ans"]))
        story.append(P(f"解析：{q['exp']}", st["exp"]))
        if q.get("fig_ans"):
            story.append(img(q["fig_ans"], width=14.5 * cm))
            story.append(Spacer(1, 6))

    story.append(Spacer(1, 10))
    story.append(hr())
    n = len(questions)
    types = {}
    for q in questions:
        types[q["type"]] = types.get(q["type"], 0) + 1
    type_str = "、".join(f"{k}{v}" for k, v in types.items())
    story.append(P(f"共 {n} 题（{type_str}）｜答案解析含画图嵌入", st["meta"]))
    return story, n, types


def main():
    print("generating figures...")
    figs = {
        "osi": fig_osi_tcpip(),
        "sf": fig_store_forward(),
        "delay": fig_delay_components(),
        "encap": fig_encapsulation(),
        "pkt": fig_packet_vs_circuit(),
        "isp": fig_isp_hierarchy(),
        "rf": fig_routing_forwarding(),
        "fdm": fig_fdm_tdm(),
        "host": fig_host_stack(),
    }
    st = S()

    # 知识清单（插入部分示意供复习）
    print("building knowledge pdf...")
    kn = build_knowledge(st)
    # 在分层与交换相关章节后插入示意（追加在文末复习图）
    kn.append(PageBreak())
    kn.append(P("附录：重点示意图（复习用）", st["h1"]))
    kn.append(P("图1 OSI与TCP/IP", st["h3"]))
    kn.append(img(figs["osi"]))
    kn.append(P("图2 存储转发", st["h3"]))
    kn.append(img(figs["sf"]))
    kn.append(P("图3 时延组成", st["h3"]))
    kn.append(img(figs["delay"]))
    kn.append(P("图4 封装过程", st["h3"]))
    kn.append(img(figs["encap"]))
    kn.append(P("图5 分组交换 vs 电路交换", st["h3"]))
    kn.append(img(figs["pkt"]))
    kn.append(P("图6 ISP层级", st["h3"]))
    kn.append(img(figs["isp"]))
    kn.append(P("图7 路由与转发", st["h3"]))
    kn.append(img(figs["rf"]))
    kn.append(P("图8 FDM/TDM", st["h3"]))
    kn.append(img(figs["fdm"]))
    kn.append(P("图9 主机协议栈位置", st["h3"]))
    kn.append(img(figs["host"]))

    kn_path = os.path.join(OUT, "知识清单.pdf")
    doc = SimpleDocTemplate(
        kn_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.8 * cm,
        title="网络基础知识-知识清单",
    )
    doc.build(kn, onFirstPage=footer, onLaterPages=footer)

    print("building quiz pdf...")
    quiz, nq, types = build_quiz(st, figs)
    quiz_path = os.path.join(OUT, "测试题_含答案.pdf")
    doc2 = SimpleDocTemplate(
        quiz_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.8 * cm,
        title="网络基础知识-测试题含答案",
    )
    doc2.build(quiz, onFirstPage=footer, onLaterPages=footer)

    # 写统计
    stat = os.path.join(OUT, "_stats.txt")
    with open(stat, "w", encoding="utf-8") as f:
        f.write(f"knowledge_items={len(KNOWLEDGE_ITEMS)}\n")
        f.write(f"questions={nq}\n")
        f.write(f"types={types}\n")
        f.write(f"knowledge_pdf={kn_path}\n")
        f.write(f"quiz_pdf={quiz_path}\n")
    print("DONE")
    print("knowledge_items", len(KNOWLEDGE_ITEMS))
    print("questions", nq, types)
    print(kn_path)
    print(quiz_path)


if __name__ == "__main__":
    main()
