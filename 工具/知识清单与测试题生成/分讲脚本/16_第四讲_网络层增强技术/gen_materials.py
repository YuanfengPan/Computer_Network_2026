# -*- coding: utf-8 -*-
"""Generate 知识清单.pdf and 测试题_含答案.pdf for 网络层增强技术."""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, Polygon
import numpy as np

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

OUT_DIR = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\16_第四讲_网络层增强技术")
FIG_DIR = OUT_DIR / "figs"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ---------- fonts ----------
FONT_REG = "CN"
FONT_BOLD = "CN-Bold"
for cand in [
    (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"),
    (r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\simhei.ttf"),
]:
    if os.path.exists(cand[0]):
        pdfmetrics.registerFont(TTFont(FONT_REG, cand[0], subfontIndex=0))
        bold_path = cand[1] if os.path.exists(cand[1]) else cand[0]
        pdfmetrics.registerFont(TTFont(FONT_BOLD, bold_path, subfontIndex=0))
        break

# matplotlib Chinese
_mpl_font = None
for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        _mpl_font = font_manager.FontProperties(fname=fp)
        plt.rcParams["font.family"] = _mpl_font.get_name()
        break
plt.rcParams["axes.unicode_minus"] = False


def styles():
    ss = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "CNTitle", parent=ss["Title"], fontName=FONT_BOLD, fontSize=18,
            leading=24, alignment=TA_CENTER, spaceAfter=12, textColor=colors.HexColor("#1a365d"),
        ),
        "h1": ParagraphStyle(
            "CNH1", parent=ss["Heading1"], fontName=FONT_BOLD, fontSize=14,
            leading=20, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor("#1a365d"),
        ),
        "h2": ParagraphStyle(
            "CNH2", parent=ss["Heading2"], fontName=FONT_BOLD, fontSize=12,
            leading=16, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#2c5282"),
        ),
        "h3": ParagraphStyle(
            "CNH3", parent=ss["Heading3"], fontName=FONT_BOLD, fontSize=11,
            leading=14, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2d3748"),
        ),
        "body": ParagraphStyle(
            "CNBody", parent=ss["Normal"], fontName=FONT_REG, fontSize=10,
            leading=15, alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "CNBullet", parent=ss["Normal"], fontName=FONT_REG, fontSize=10,
            leading=14, leftIndent=12, spaceAfter=2,
        ),
        "item": ParagraphStyle(
            "CNItem", parent=ss["Normal"], fontName=FONT_REG, fontSize=10,
            leading=14, leftIndent=8, spaceAfter=3,
        ),
        "q": ParagraphStyle(
            "CNQ", parent=ss["Normal"], fontName=FONT_REG, fontSize=10,
            leading=15, spaceBefore=6, spaceAfter=3,
        ),
        "opt": ParagraphStyle(
            "CNOpt", parent=ss["Normal"], fontName=FONT_REG, fontSize=10,
            leading=14, leftIndent=18, spaceAfter=1,
        ),
        "ans": ParagraphStyle(
            "CNAns", parent=ss["Normal"], fontName=FONT_REG, fontSize=10,
            leading=14, spaceAfter=3, textColor=colors.HexColor("#1a202c"),
        ),
        "ans_title": ParagraphStyle(
            "CNAnsTitle", parent=ss["Normal"], fontName=FONT_BOLD, fontSize=10,
            leading=14, spaceBefore=4, spaceAfter=2, textColor=colors.HexColor("#c53030"),
        ),
        "meta": ParagraphStyle(
            "CNMeta", parent=ss["Normal"], fontName=FONT_REG, fontSize=9,
            leading=12, alignment=TA_CENTER, textColor=colors.gray, spaceAfter=8,
        ),
        "note": ParagraphStyle(
            "CNNote", parent=ss["Normal"], fontName=FONT_REG, fontSize=9,
            leading=12, textColor=colors.HexColor("#4a5568"), spaceAfter=4,
        ),
        "cap": ParagraphStyle(
            "CNCap", parent=ss["Normal"], fontName=FONT_REG, fontSize=9,
            leading=12, alignment=TA_CENTER, textColor=colors.HexColor("#4a5568"), spaceAfter=8,
        ),
    }
    return styles


def P(text, style):
    return Paragraph(text.replace("\n", "<br/>"), style)


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#cbd5e0"), spaceBefore=4, spaceAfter=8)


def fig_path(name: str) -> Path:
    return FIG_DIR / name


def save_fig(name: str, dpi=140):
    p = fig_path(name)
    plt.tight_layout()
    plt.savefig(p, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close()
    return p


# ===================== DIAGRAMS =====================

def draw_ipv6_header():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("IPv6 固定首部（40 字节）", fontproperties=_mpl_font, fontsize=12)

    # row0: Ver(4) Traffic(8) Flow(20)
    boxes = [
        (0, 5, 4, 1, "版本\n4bit", "#bee3f8"),
        (4, 5, 8, 1, "流量类型\n8bit", "#90cdf4"),
        (12, 5, 20, 1, "流标签 20bit", "#63b3ed"),
        (0, 4, 16, 1, "有效载荷长度 16bit", "#9ae6b4"),
        (16, 4, 8, 1, "下一个首部\n8bit", "#68d391"),
        (24, 4, 8, 1, "跳数限制\n8bit", "#48bb78"),
        (0, 2.5, 32, 1.5, "源地址 128bit", "#fbd38d"),
        (0, 1, 32, 1.5, "目的地址 128bit", "#f6ad55"),
    ]
    for x, y, w, h, t, c in boxes:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=c, edgecolor="#2d3748", lw=0.8))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(16, 0.3, "32 bit →", ha="center", fontsize=9, fontproperties=_mpl_font)
    return save_fig("ipv6_header.png")


def draw_tunnel_6in4():
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("IPv6-in-IPv4 隧道封装示意", fontproperties=_mpl_font, fontsize=12)

    # nodes
    nodes = [("A\nIPv6", 1, 4.5), ("B\n入口", 3, 4.5), ("C/D\nIPv4", 5, 4.5), ("E\n出口", 7, 4.5), ("F\nIPv6", 9, 4.5)]
    for name, x, y in nodes:
        ax.add_patch(FancyBboxPatch((x - 0.55, y - 0.45), 1.1, 0.9, boxstyle="round,pad=0.05",
                                    facecolor="#ebf8ff", edgecolor="#2b6cb0"))
        ax.text(x, y, name, ha="center", va="center", fontsize=8, fontproperties=_mpl_font)
    for i in range(len(nodes) - 1):
        ax.annotate("", xy=(nodes[i + 1][1] - 0.6, 4.5), xytext=(nodes[i][1] + 0.6, 4.5),
                    arrowprops=dict(arrowstyle="->", color="#2d3748"))

    # packet stages
    stages = [
        (1, 2.2, "A→B\nIPv6: A→F\n+data", "#c6f6d5"),
        (3.5, 2.2, "B→E 隧道内\n外: IPv4 B→E\n内: IPv6 A→F\n+data", "#fefcbf"),
        (7.5, 2.2, "E→F\n解封装后\nIPv6: A→F\n+data", "#c6f6d5"),
    ]
    for x, y, t, c in stages:
        ax.add_patch(FancyBboxPatch((x - 1.0, y - 0.9), 2.0, 1.8, boxstyle="round,pad=0.05",
                                    facecolor=c, edgecolor="#744210"))
        ax.text(x, y, t, ha="center", va="center", fontsize=7.5, fontproperties=_mpl_font)
    ax.text(5, 0.5, "注意：封装后报文变长，需 Path MTU 发现，避免途中分片", fontsize=8,
            ha="center", fontproperties=_mpl_font, color="#c53030")
    return save_fig("tunnel_6in4.png")


def draw_vc_label_swap():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("虚电路标签交换（建立后数据转发）", fontproperties=_mpl_font, fontsize=12)

    routers = [("A", 1, 4), ("R1", 3.5, 4), ("R2", 6.5, 4), ("R3", 9.5, 4), ("B", 11.5, 4)]
    for name, x, y in routers:
        color = "#faf089" if name in ("A", "B") else "#90cdf4"
        ax.add_patch(Circle((x, y), 0.45, facecolor=color, edgecolor="#2d3748"))
        ax.text(x, y, name, ha="center", va="center", fontsize=10, fontproperties=_mpl_font, fontweight="bold")
    for i in range(len(routers) - 1):
        ax.annotate("", xy=(routers[i + 1][1] - 0.5, 4), xytext=(routers[i][1] + 0.5, 4),
                    arrowprops=dict(arrowstyle="->", lw=1.5, color="#2d3748"))

    # labels on links
    labels = ["标签11", "标签22", "标签33", "标签44"]
    for i, lab in enumerate(labels):
        x = (routers[i][1] + routers[i + 1][1]) / 2
        ax.text(x, 4.55, lab, ha="center", fontsize=8, fontproperties=_mpl_font, color="#c53030")

    # tables
    tables = [
        (3.5, 1.6, "R1 转发表\n入口1/11 → 出口4/22"),
        (6.5, 1.6, "R2 转发表\n入口1/22 → 出口3/33"),
        (9.5, 1.6, "R3 转发表\n入口1/33 → 出口4/44"),
    ]
    for x, y, t in tables:
        ax.add_patch(FancyBboxPatch((x - 1.3, y - 0.7), 2.6, 1.4, boxstyle="round,pad=0.05",
                                    facecolor="#edf2f7", edgecolor="#4a5568"))
        ax.text(x, y, t, ha="center", va="center", fontsize=7.5, fontproperties=_mpl_font)
    ax.text(6, 0.35, "转发决策基于虚电路号（标签），逐跳改写标签", fontsize=9,
            ha="center", fontproperties=_mpl_font)
    return save_fig("vc_label_swap.png")


def draw_mpls_stack():
    fig, ax = plt.subplots(figsize=(10, 2.8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("MPLS 报文结构（2.5 层标签）", fontproperties=_mpl_font, fontsize=12)

    parts = [
        (0.3, 1.2, 2.2, 1.6, "帧首部\n(L2)", "#a0aec0"),
        (2.5, 1.2, 3.5, 1.6, "MPLS 首部\n标签20 + Exp3\n+S1 + TTL8\n= 4 字节", "#f6ad55"),
        (6.0, 1.2, 2.5, 1.6, "IP 首部", "#63b3ed"),
        (8.5, 1.2, 3.0, 1.6, "IP 数据部分", "#90cdf4"),
        (11.5, 1.2, 2.0, 1.6, "帧尾部", "#a0aec0"),
    ]
    for x, y, w, h, t, c in parts:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(7, 0.4, "标签插在链路层帧首部与 IP 首部之间；域入口加标签、域内交换、出口去标签",
            ha="center", fontsize=8, fontproperties=_mpl_font)
    return save_fig("mpls_stack.png")


def draw_vpn_tunnel():
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("VPN 隧道封装（内网私有地址穿越公网）", fontproperties=_mpl_font, fontsize=12)

    # sites
    ax.add_patch(FancyBboxPatch((0.3, 3.5), 2.5, 2, boxstyle="round,pad=0.05", facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(1.55, 4.9, "部门A\n172.16.0.0/20", ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(1.55, 3.9, "主机X\n172.16.0.3", ha="center", fontsize=8, fontproperties=_mpl_font)

    ax.add_patch(FancyBboxPatch((9.2, 3.5), 2.5, 2, boxstyle="round,pad=0.05", facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(10.45, 4.9, "部门B\n192.168.1.0/24", ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(10.45, 3.9, "主机Y\n192.168.1.3", ha="center", fontsize=8, fontproperties=_mpl_font)

    ax.add_patch(FancyBboxPatch((3.2, 3.8), 1.6, 1.2, boxstyle="round,pad=0.05", facecolor="#fefcbf", edgecolor="#975a16"))
    ax.text(4.0, 4.4, "R1\n125.1.2.3", ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.add_patch(FancyBboxPatch((7.2, 3.8), 1.6, 1.2, boxstyle="round,pad=0.05", facecolor="#fefcbf", edgecolor="#975a16"))
    ax.text(8.0, 4.4, "R2\n194.4.5.6", ha="center", fontsize=8, fontproperties=_mpl_font)

    ax.add_patch(FancyBboxPatch((4.8, 3.9), 2.2, 1.0, boxstyle="round,pad=0.05", facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(5.9, 4.4, "Internet\n公共网络", ha="center", fontsize=8, fontproperties=_mpl_font)

    ax.annotate("", xy=(7.2, 4.4), xytext=(4.8, 4.4), arrowprops=dict(arrowstyle="<->", color="#c53030", lw=2))
    ax.text(5.9, 5.3, "隧道：外层 125.1.2.3 → 194.4.5.6", ha="center", fontsize=8,
            fontproperties=_mpl_font, color="#c53030")

    ax.add_patch(FancyBboxPatch((2.5, 0.6), 7, 2.2, boxstyle="round,pad=0.05", facecolor="#edf2f7", edgecolor="#4a5568"))
    ax.text(6, 2.3, "公网上看到的封装报文", ha="center", fontsize=9, fontproperties=_mpl_font, fontweight="bold")
    ax.text(6, 1.5, "外层IP头(隧道端点)  +  加密/认证后的内部数据报(X→Y)\n内部：源172.16.0.3 目的192.168.1.3",
            ha="center", fontsize=8, fontproperties=_mpl_font)
    return save_fig("vpn_tunnel.png")


def draw_leaky_vs_token():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    # leaky
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("漏桶算法", fontproperties=_mpl_font, fontsize=11)
    ax.add_patch(Polygon([(3, 7), (7, 7), (6.2, 2), (3.8, 2)], closed=True, facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.annotate("突发到达", xy=(5, 7.2), xytext=(5, 9), arrowprops=dict(arrowstyle="->"),
                ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.annotate("恒定速率 r\n注入网络", xy=(5, 1.8), xytext=(5, 0.3), arrowprops=dict(arrowstyle="->"),
                ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(5, 4.5, "缓冲 ≤ b\n满则丢弃", ha="center", fontsize=8, fontproperties=_mpl_font)

    # token
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("令牌桶算法", fontproperties=_mpl_font, fontsize=11)
    ax.add_patch(FancyBboxPatch((3, 4), 4, 3.5, boxstyle="round,pad=0.05", facecolor="#fefcbf", edgecolor="#975a16"))
    ax.text(5, 7.8, "令牌以速率 r 注入\n桶满则丢弃多余令牌", ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.annotate("数据包", xy=(2, 5.5), xytext=(0.5, 5.5), arrowprops=dict(arrowstyle="->"),
                fontsize=8, fontproperties=_mpl_font)
    ax.annotate("消耗令牌后\n输出", xy=(7.2, 5.5), xytext=(8.5, 5.5), arrowprops=dict(arrowstyle="->"),
                fontsize=8, fontproperties=_mpl_font, ha="left")
    ax.text(5, 5.5, "令牌桶", ha="center", fontsize=10, fontproperties=_mpl_font)
    ax.text(5, 2.2, "允许受控突发；令牌不足则丢弃/排队", ha="center", fontsize=8, fontproperties=_mpl_font)
    return save_fig("leaky_token.png")


def draw_srv6_srh():
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("SRv6：源节点压入 Segment List + SRH", fontproperties=_mpl_font, fontsize=12)

    # path nodes
    xs = [1, 3, 5, 7, 9]
    names = ["源", "A2", "A3", "A4", "目的"]
    for x, n in zip(xs, names):
        ax.add_patch(Circle((x, 6.5), 0.4, facecolor="#90cdf4", edgecolor="#2c5282"))
        ax.text(x, 6.5, n, ha="center", va="center", fontsize=8, fontproperties=_mpl_font)
    for i in range(len(xs) - 1):
        ax.annotate("", xy=(xs[i + 1] - 0.45, 6.5), xytext=(xs[i] + 0.45, 6.5),
                    arrowprops=dict(arrowstyle="->", color="#2d3748"))

    ax.add_patch(FancyBboxPatch((1.5, 0.8), 7, 4.5, boxstyle="round,pad=0.05",
                                facecolor="#edf2f7", edgecolor="#4a5568"))
    ax.text(5, 4.9, "IPv6 头 + SRH（Routing Type=4, Next Header=43）", ha="center",
            fontsize=9, fontproperties=_mpl_font, fontweight="bold")
    ax.text(5, 4.0, "Destination Address ← 当前活跃 Segment", ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(5, 3.2, "Segment List（末段在 List[0]）：\nA6::100 , A5::56 , A4::45 , A3::34 , A2::23",
            ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(5, 2.0, "Segments Left：剩余段数，每到一节点减 1\nSegment = Locator(路由) + Function(操作) + Args",
            ha="center", fontsize=8, fontproperties=_mpl_font)
    ax.text(5, 1.1, "每跳按指令转发：最短路径 / 指定出接口 / ECMP 等", ha="center",
            fontsize=8, fontproperties=_mpl_font, color="#2b6cb0")
    return save_fig("srv6_srh.png")


def draw_qos_mechanisms():
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("网络层 QoS 相关机制一览", fontproperties=_mpl_font, fontsize=12)
    items = [
        (1.5, 4.2, "数据包调度\nFCFS / FQ\nWFQ / 优先级"),
        (5, 4.2, "流量工程\n路径选择+\n流量分配(LP)"),
        (8.5, 4.2, "流量整形\n漏桶 / 令牌桶"),
        (3, 1.5, "综合服务 IntServ\nRSVP 逐流预留"),
        (7, 1.5, "区分服务 DiffServ\nDSCP 分类转发"),
    ]
    for x, y, t in items:
        ax.add_patch(FancyBboxPatch((x - 1.4, y - 1.0), 2.8, 2.0, boxstyle="round,pad=0.05",
                                    facecolor="#e9d8fd", edgecolor="#553c9a"))
        ax.text(x, y, t, ha="center", va="center", fontsize=8, fontproperties=_mpl_font)
    return save_fig("qos_overview.png")


def generate_all_figs():
    return {
        "ipv6_header": draw_ipv6_header(),
        "tunnel_6in4": draw_tunnel_6in4(),
        "vc_label_swap": draw_vc_label_swap(),
        "mpls_stack": draw_mpls_stack(),
        "vpn_tunnel": draw_vpn_tunnel(),
        "leaky_token": draw_leaky_vs_token(),
        "srv6_srh": draw_srv6_srh(),
        "qos_overview": draw_qos_mechanisms(),
    }


# ===================== KNOWLEDGE LIST =====================

KNOWLEDGE_SECTIONS = [
    ("一、总览与学习目标", [
        "本讲主题：网络层增强技术——在经典 IP 尽力而为之上扩展地址、连接语义、QoS 与可编程路径。",
        "四大模块：① IPv6 协议；② 面向连接的增强（虚电路 / MPLS / VPN）；③ 服务质量增强；④ Segment Routing 与 SRv6。",
        "与教材对应：4.3.5(IPv6)、6.5(MPLS)、8.7.1(VPN) 等（课件总结页）。",
        "不含范围：Lab0-1 实验内容不在本讲材料范围内。",
    ]),
    ("二、IPv6 协议", [
        "动机：IPv4 32bit 地址耗尽；CIDR/NAT 无法根本解决；后续动机含简化头部、加快转发、提升 QoS。",
        "地址长度：128bit（IPv4 的 4 倍）；地址空间约 3×10^38。",
        "表示法：冒分十六进制 x:x:x:x:x:x:x:x；前导 0 可省；连续全 0 段可用 :: 且仅能出现一次。",
        "示例：2001:0DA8:0000:0000:200C:0000:0000:00A5 → 2001:DA8:0000:0000:200C::A5（课件写法）。",
        "数据报：固定 40 字节首部；不允许传输途中分片（仅源端分片）。",
        "首部字段：版本(4)=6；流量类型(8)；流标签(20)；有效载荷长度(16，含扩展头，最大 64K)；下一个首部(8)；跳数限制(8)；源/目的地址各 128bit。",
        "相对 IPv4 删除：首部长度（固定 40B）；首部校验和（提升转发速度）；分片相关字段移至分段扩展头。",
        "扩展头：可多个串联，均含“下一个首部”；按规定顺序；类型含逐跳选项、路由头、分段头、目的地选项等。",
        "逐跳选项头：路径上每个节点都需检查；路由头：源路由；分段头：片偏移/更多段/标识；目的地选项：目的端处理。",
        "地址分类：未指定 ::/128；回环 ::1/128；组播 FF00::/8；链路本地 FE80::/10（可据 MAC 自动生成）；其余多为全局单播。",
        "地址配置：手动；DHCPv6；无状态地址自动配置（前缀 + 链路层地址）。",
        "ICMPv6（邻居发现类）：NS 邻居请求（类 ARP 请求/可达性/DAD）；NA 邻居通告；RS 路由器请求；RA 路由器通告（前缀等）；Redirect 重定向。",
        "路由协议：RIPng（RFC2080，链路本地源地址）；OSPFv3（RFC5340，7 种 LSA，新增 Link LSA、Intra-Area Prefix LSA）；MP-BGP（RFC4760，多协议 NLRI，可 IPv4/IPv6 承载）。",
        "过渡关键要素：端到端透明；编址规划；路由可扩展；减少状态维护。",
        "主流过渡技术：隧道技术；翻译技术。",
        "隧道：同类型网络跨越异构中间网；将一种包作另一种载荷；层次含应用层(SSH/HTTPS)、传输层(TCP/UDP 隧道)、网络层(4in6/6in4/GRE)、链路层(L2TP/PPTP)。",
        "IPv6-in-IPv4：入口封装、出口解封装；报文变长易引发分片——宜 Path MTU 发现并提前分片。",
        "翻译：报头字段/选项对应；传输层校验和（涉 IPv6 地址）；ICMPv6 类型码；应用层内嵌地址（FTP/DNS 等）困难。",
        "应用现状：Google 等 >40% 客户端经 IPv6；部署已历约二十年仍将继续。",
        "案例 Google B4：集群内纯 IPv6；跨地区 IPv6-in-IPv4 隧道；全球流量工程用 SDN。",
    ]),
    ("三、面向连接的增强：虚电路", [
        "Internet 本质：无连接分组交换 + 尽力而为；仍可叠加面向连接与 QoS 机制。",
        "虚电路：逻辑连接，建立在分组交换之上；分组沿同一逻辑路径存储转发，并非真正物理电路。",
        "目标：同一对主机通信的所有分组沿同一虚电路传送。",
        "面向连接不一定等于可靠：链路任一环节可失效；但通常期望按序到达。",
        "三阶段：① 建立连接（请求/确认，分配标签）；② 发送数据（按标签转发并改写）；③ 释放连接（拆除/确认）。",
        "转发：基于虚电路号（标签）查表，而非每包最长前缀匹配目的地址。",
        "对比数据报：可靠由网络 vs 主机；需连接 vs 不需；短 VC 号 vs 完整地址；固定路由 vs 独立选路；按序 vs 可能乱序；路由器失效影响全部 VC vs 可绕路；拥塞控制较易 vs 较难。",
        "历史：分组交换成主流；突发业务(Email/Web)适应尽力而为；虚电路仍见于 MPLS、租用专线等（常静态）。",
    ]),
    ("四、MPLS", [
        "全称：MultiProtocol Label Switching（多协议标签交换）。",
        "思想：IP 转发 → 标签转发；“交换”指标签交换。",
        "初衷：加快查找；应用：面向连接 QoS、流量工程、VPN。",
        "报文：在 L2 帧首部与 IP 首部之间插入 4 字节 MPLS 首部；又称 2.5 层；可承载 IP/IPv6/IPX 等。",
        "MPLS 首部：标签值 20bit + Exp(试验) 3bit + S(栈底) 1bit + TTL 8bit。",
        "核心要素：LSR（标签交换路由器，兼标签交换与路由）；MPLS 域；LDP（标签分配协议，传播 Label 映射）。",
        "基本操作：入口加标签 → 域内标签交换 → 出口去标签后按 IP 转发。",
        "标签局部性：仅相邻 LSR 间有意义；转发表：入接口/入标记 → 出接口/出标记。",
        "FEC（转发等价类）：以相同方式处理的报文集合，通常一个 FEC 一个标签；可按前缀、组播组、QoS、VPN、BGP 下一跳等划分。",
        "MPLS VPN：CE（客户侧）、PE（边缘）、P（核心）；用标签区分不同 VPN，与私网地址无关。",
        "流量工程：可用 MPLS 显式路径疏导流量（课件示意）。",
    ]),
    ("五、VPN", [
        "背景：机构要专用网隔离但专线昂贵；VPN 在 Internet 上用加密/认证保持逻辑隔离。",
        "设计原则：安全性、隧道与加密、数据验证、用户验证、防火墙与攻击检测。",
        "原理：公网上模拟点到点逻辑专线；内部私有地址封装在公网隧道端点地址之间。",
        "实现要点：隧道定义在两端 VPN 网关；中间 ISP 需支持承载协议；中间段可认证+加密。",
        "安全处理：对原始包 Hash（完整性/来源）并加密，对端解密再 Hash 校验。",
        "分类—功能位置：CPE-based / Network-based。",
        "分类—业务：Access VPN / Intranet VPN / Extranet VPN。",
        "分类—层次：二层(L2TP/PPTP/L2F)；三层(GRE/IPSec/MPLS)；传输层(SSL/TLS)。",
        "分类—组网：VPDN、VPRN、VPLS、VLL。",
    ]),
    ("六、服务质量（QoS）增强", [
        "QoS：满足带宽、时延、抖动、丢包率等可量化指标的服务请求；端到端保障。",
        "有限带宽下允许不平等竞争：语音/视频/关键数据可优先。",
        "机制清单：数据包调度；流量工程；流量整形（漏桶、令牌桶）；综合服务；区分服务。",
        "调度：输出端口选择送出哪个包——FCFS、公平队列 FQ、加权公平队列 WFQ、优先级调度。",
        "理想：shortest job first；难点是如何判定 shortest（数据中心流调度研究）。",
        "流量工程：据预测规划路径，提高利用率、避免拥塞；常用线性规划；需 MPLS/SDN 等区分流。",
        "两阶段：路径选择（k-最短路、链路不相交最短路、Oblivious Routing 等）+ 流量分配。",
        "LP 目标示例：最小化最大链路利用率；最大化总吞吐；最大化满足源-目的需求。",
        "LP 局限：依赖历史流量；多目标难兼容；计算量大难扩至超大网。",
        "流量整形：限制流出连接的速率与突发，使流量更均匀。",
        "漏桶：缓冲≤b，满则丢；以恒定速率 r 输出，平滑突发。",
        "令牌桶：以 r 产令牌，桶满丢多余令牌；包消耗令牌，令牌够则发，否则丢弃（或排队，课件表述为丢弃）。",
        "IntServ：RSVP 面向连接；逐节点维护每流状态与资源预留；需全网支持——现实难部署。",
        "DiffServ：IP 头 DS 字段中 6bit DSCP 分类；节点按 DSCP 调度转发；问题是 DS 使用难控→公地悲剧。",
    ]),
    ("七、Segment Routing 与 SRv6", [
        "背景瓶颈：纯 IP 缺路径规划；LDP 维护复杂；RSVP-TE 规模与 ECMP 难兼得。",
        "经典 SDN 不足：流表庞大、单点故障、故障时海量表项更新。",
        "SDN+SR：减表项；集中+分布结合保连通；收敛主要更新头结点。",
        "SR 原理：源路由——源节点在报文中压入有序 Segment 列表；Segment 是指令（去哪/怎么去）。",
        "数据平面：SR-MPLS 与 SRv6 两种。",
        "SRv6：SRH 是 Routing Header 一种（Next Header=43，Routing Type=4）。",
        "SRH 关键字段：Segments Left；Segment List[n]（末段在 List[0]）；Optional TLV。",
        "Segment 结构：128bit = Locator（路由）+ Function（操作）+ Args。",
        "Segment List 示例：A2::23, A3::34, A4::45, A5::56, A6::100 等有序 SID。",
    ]),
    ("八、易混点与记忆要点", [
        "IPv6 不分片在途中 ≠ 不能分片：只允许源端分片 + 分段扩展头 + PMTUD。",
        "IPv6 无首部校验和：依赖链路/传输层；加快路由器处理。",
        "虚电路“面向连接”≠ 必然可靠；与电路交换“类似但不相同”。",
        "MPLS 标签局部有效；FEC 才是“同样处理”的分组集合。",
        "VPN 的隔离是逻辑的：靠隧道+加密认证，物理上走公网。",
        "漏桶强制平滑；令牌桶允许受控突发——常考点。",
        "IntServ 每流状态难扩展；DiffServ 可扩展但难防滥用。",
        "SRv6 Segment List 编码顺序：最后一段在 List[0]。",
        "过渡：隧道保端到端同协议栈；翻译改写报头/校验/应用内嵌地址，更复杂。",
    ]),
]

ENTRY_COUNT = sum(len(items) for _, items in KNOWLEDGE_SECTIONS)


def build_knowledge_pdf(figs):
    S = styles()
    path = OUT_DIR / "知识清单.pdf"
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
    )
    story = []
    story.append(P("计算机网络 · 第四讲（5）网络层增强技术", S["title"]))
    story.append(P("知识清单（复习提纲）", S["title"]))
    story.append(P("依据课件：第四讲_网络层(5)网络层增强技术(1).pptx　｜　不含 Lab0-1", S["meta"]))
    story.append(hr())
    story.append(P(f"共 {len(KNOWLEDGE_SECTIONS)} 个模块，约 <b>{ENTRY_COUNT}</b> 条知识点。", S["note"]))

    # overview figure
    story.append(P("模块关系示意（QoS 机制）", S["h2"]))
    story.append(RLImage(str(figs["qos_overview"]), width=15 * cm, height=5.5 * cm))
    story.append(P("图：本讲 QoS 相关机制一览", S["cap"]))

    idx = 0
    for title, items in KNOWLEDGE_SECTIONS:
        story.append(P(title, S["h1"]))
        for it in items:
            idx += 1
            story.append(P(f"<b>{idx}.</b> {it}", S["item"]))

        # insert relevant figures after certain sections
        if "IPv6 协议" in title:
            story.append(P("附图：IPv6 首部", S["h3"]))
            story.append(RLImage(str(figs["ipv6_header"]), width=15.5 * cm, height=4.5 * cm))
            story.append(P("附图：IPv6-in-IPv4 隧道", S["h3"]))
            story.append(RLImage(str(figs["tunnel_6in4"]), width=15.5 * cm, height=6.5 * cm))
        if "虚电路" in title:
            story.append(P("附图：虚电路标签交换", S["h3"]))
            story.append(RLImage(str(figs["vc_label_swap"]), width=15.5 * cm, height=6 * cm))
        if title.startswith("四、MPLS"):
            story.append(P("附图：MPLS 报文结构", S["h3"]))
            story.append(RLImage(str(figs["mpls_stack"]), width=15.5 * cm, height=4 * cm))
        if title.startswith("五、VPN"):
            story.append(P("附图：VPN 隧道", S["h3"]))
            story.append(RLImage(str(figs["vpn_tunnel"]), width=15.5 * cm, height=5.8 * cm))
        if "服务质量" in title:
            story.append(P("附图：漏桶 vs 令牌桶", S["h3"]))
            story.append(RLImage(str(figs["leaky_token"]), width=15.5 * cm, height=5.5 * cm))
        if "Segment Routing" in title:
            story.append(P("附图：SRv6 / SRH", S["h3"]))
            story.append(RLImage(str(figs["srv6_srh"]), width=15.5 * cm, height=6.5 * cm))

    story.append(Spacer(1, 8))
    story.append(hr())
    story.append(P("—— 知识清单结束 ——", S["meta"]))
    doc.build(story)
    return path, ENTRY_COUNT


# ===================== TESTS =====================

# Each question: dict with type, level, stem, options?, answer, explain, fig_q?, fig_a?

def build_questions(figs):
    Q = []

    # ---- 单选 8 ----
    Q.append(dict(
        type="单选", level="简单",
        stem="IPv6 地址长度为？",
        options=["A. 32 bit", "B. 64 bit", "C. 128 bit", "D. 256 bit"],
        answer="C",
        explain="课件明确：IPv6 地址 128bit，是 IPv4（32bit）的 4 倍。",
    ))
    Q.append(dict(
        type="单选", level="简单",
        stem="IPv6 固定首部长度为？",
        options=["A. 20 字节", "B. 40 字节", "C. 60 字节", "D. 可变"],
        answer="B",
        explain="IPv6 固定 40 字节首部；选项放在扩展头中，故去掉 IPv4 的“首部长度”字段。",
    ))
    Q.append(dict(
        type="单选", level="简单",
        stem="关于 IPv6 分片，下列正确的是？",
        options=[
            "A. 任意路由器都可分片",
            "B. 只允许源端分片，途中不分片",
            "C. 完全禁止一切分片",
            "D. 仅目的端可分片",
        ],
        answer="B",
        explain="IPv6 不允许传输途中分片；分片字段在分段扩展头中，由源端结合 Path MTU 发现处理。",
    ))
    Q.append(dict(
        type="单选", level="简单",
        stem="链路本地 IPv6 地址的前缀是？",
        options=["A. FF00::/8", "B. FE80::/10", "C. ::1/128", "D. 2000::/3"],
        answer="B",
        explain="链路本地（Link-local）为 FE80::/10；FF00::/8 为组播；::1 为回环。",
    ))
    Q.append(dict(
        type="单选", level="中等",
        stem="MPLS 首部插在何处？",
        options=[
            "A. IP 首部之前、链路层帧首部之后",
            "B. IP 数据部分内部",
            "C. 以太网 FCS 之后",
            "D. TCP 首部与数据之间",
        ],
        answer="A",
        explain="“给 IP 数据报加标签”：在链路层帧首部与 IP 首部之间插入 4 字节 MPLS 首部，故称 2.5 层。",
    ))
    Q.append(dict(
        type="单选", level="中等",
        stem="下列哪一项不是课件列出的 MPLS 主要应用？",
        options=["A. 面向连接的服务质量管理", "B. 流量工程", "C. 虚拟专用网 VPN", "D. 替代 TCP 可靠传输"],
        answer="D",
        explain="课件三点应用：QoS、流量工程、VPN。MPLS 不替代传输层可靠机制。",
    ))
    Q.append(dict(
        type="单选", level="简单",
        stem="区分服务 DiffServ 主要使用 IP 头中哪一部分进行分类？",
        options=["A. 协议号全部 8bit", "B. DS 字段中 6bit DSCP", "C. 标识字段", "D. 选项字段"],
        answer="B",
        explain="在 8 位 DS 字段中用 6 位 DSCP 指明分组类型，节点据此调度转发。",
    ))
    Q.append(dict(
        type="单选", level="中等",
        stem="SRv6 的 SRH 中，Routing Type 与 Next Header 正确组合是？",
        options=[
            "A. Next Header=6，Routing Type=0",
            "B. Next Header=43，Routing Type=4",
            "C. Next Header=17，Routing Type=1",
            "D. Next Header=58，Routing Type=2",
        ],
        answer="B",
        explain="课件：SRH 是 Routing Header 一种，Next Header=43；Routing Type=4。",
    ))

    # ---- 多选 4 ----
    Q.append(dict(
        type="多选", level="中等",
        stem="IPv6 相对 IPv4 首部删除或移出的内容包括：",
        options=[
            "A. 首部长度字段",
            "B. 首部校验和",
            "C. 分片相关字段（移至扩展头）",
            "D. 源地址字段",
        ],
        answer="A、B、C",
        explain="删除首部长度与校验和；分片字段移至分段扩展头；源/目的地址仍在且扩展为 128bit。",
    ))
    Q.append(dict(
        type="多选", level="中等",
        stem="IPv4/IPv6 过渡的主流技术包括：",
        options=["A. 隧道技术", "B. 翻译技术", "C. 完全丢弃 IPv4 路由协议即可瞬间完成", "D. 仅增加 NAT 即可彻底解决"],
        answer="A、B",
        explain="课件主流过渡技术：隧道与翻译。CIDR/NAT 不能根本解决地址短缺；迁移需很长时间。",
    ))
    Q.append(dict(
        type="多选", level="难",
        stem="虚电路服务相对数据报服务的特点有：",
        options=[
            "A. 必须先建立连接",
            "B. 分组总是按序到达（按课件对比表）",
            "C. 每个分组携带完整源/目的地址而非短 VC 号",
            "D. 路由器失效时所有经该路由器的虚电路都要终止",
        ],
        answer="A、B、D",
        explain="课件对比表：需建连；短 VC 号；按序；失效导致相关 VC 终止。C 描述的是数据报。",
    ))
    Q.append(dict(
        type="多选", level="中等",
        stem="下列属于流量整形算法的是：",
        options=["A. 漏桶算法", "B. 令牌桶算法", "C. Dijkstra 最短路", "D. WFQ"],
        answer="A、B",
        explain="课件：流量整形含漏桶与令牌桶。Dijkstra 属路由；WFQ 属调度。",
    ))

    # ---- 判断 6 ----
    Q.append(dict(
        type="判断", level="简单",
        stem="IPv6 地址简化时，“::”可以在一个地址中出现多次。",
        answer="错误",
        explain="课件：“::”只能出现 1 次，否则无法唯一还原。",
    ))
    Q.append(dict(
        type="判断", level="简单",
        stem="虚电路是真正建立的物理连接，与电路交换完全相同。",
        answer="错误",
        explain="虚电路只是逻辑连接；分组仍存储转发；与电路交换类似但并不完全相同。",
    ))
    Q.append(dict(
        type="判断", level="中等",
        stem="MPLS 标签在全局网络中具有全局唯一意义。",
        answer="错误",
        explain="标签仅仅在两个 LSR 之间才有意义（局部有效）。",
    ))
    Q.append(dict(
        type="判断", level="中等",
        stem="综合服务 IntServ 要求路径上路由器维护每个流的状态，现实中难以大规模实现。",
        answer="正确",
        explain="课件强调需全网支持、逐流状态，现实“难以实现”。",
    ))
    Q.append(dict(
        type="判断", level="简单",
        stem="令牌桶算法不允许任何突发，输出速率必须恒定。",
        answer="错误",
        explain="令牌桶允许突发但受令牌约束；恒定速率平滑更接近漏桶。",
    ))
    Q.append(dict(
        type="判断", level="中等",
        stem="SRv6 的 Segment List[0] 包含路径的最后一段。",
        answer="正确",
        explain="课件：从路径最后一段开始编码，List[0] 为最后一段。",
    ))

    # ---- 填空 6 ----
    Q.append(dict(
        type="填空", level="简单",
        stem="IPv6 跳数限制字段作用类似于 IPv4 的 ______；值为 0 时分组被丢弃。",
        answer="TTL（生存时间）",
        explain="课件：跳数限制类似 TTL，每跳减 1，到 0 丢弃。",
    ))
    Q.append(dict(
        type="填空", level="简单",
        stem="ICMPv6 中类似于 IPv4 ARP 请求的消息是 ______（英文缩写亦可）。",
        answer="邻居请求 / Neighbor Solicitation / NS",
        explain="NS 用于获取邻居链路层地址、验证可达、重复地址检测。",
    ))
    Q.append(dict(
        type="填空", level="中等",
        stem="若一组报文在网络上以同样方式处理，则构成一个 ______（FEC）。",
        answer="转发等价类（Forwarding Equivalence Class）",
        explain="通常对一个 FEC 分配唯一标签。",
    ))
    Q.append(dict(
        type="填空", level="中等",
        stem="MPLS VPN 场景中，与客户网络直接相连的 MPLS 侧路由器称为 ______，客户侧称为 ______。",
        answer="PE；CE",
        explain="CE=Customer Edge；PE=Provider Edge；P 为 Provider 内部路由器。",
    ))
    Q.append(dict(
        type="填空", level="中等",
        stem="现代流量工程通常分为两个阶段：______ 与 ______。",
        answer="路径选择；流量分配",
        explain="课件明确两阶段模型；流量分配常用线性规划。",
    ))
    Q.append(dict(
        type="填空", level="难",
        stem="SRv6 中一个 128bit Segment 通常由 Locator、______、Args 三部分组成。",
        answer="Function（功能/操作）",
        explain="Locator 用于路由；Function 为执行的操作；Args 为参数。",
    ))

    # ---- 简答 4 ----
    Q.append(dict(
        type="简答", level="中等",
        stem="简述 IPv6 扩展头如何串联，并举出至少三种扩展头类型及其作用。",
        answer="每个扩展头含“下一个首部”，可指向下一扩展头或上层协议（TCP/UDP/ICMP）；多扩展头按规定顺序。类型例：逐跳选项（每节点检查）、路由头（源路由节点列表）、分段头（分片信息）、目的地选项（目的端处理）等。",
        explain="考查扩展头链式结构与典型类型，紧扣课件第 8 页。",
    ))
    Q.append(dict(
        type="简答", level="中等",
        stem="说明 MPLS 在 MPLS 域内的三种基本操作。",
        answer="① 入口 LSR 加标签；② 域内 LSR 按标签交换（改写出标签并转发）；③ 出口 LSR 去标签，其后按普通 IP 转发。",
        explain="加标签—标签交换—去标签是核心流程。",
    ))
    Q.append(dict(
        type="简答", level="难",
        stem="比较漏桶与令牌桶在“突发”处理上的差异。",
        answer="漏桶：将突发缓冲后以恒定速率 r 注入网络，强调平滑；桶满丢包。令牌桶：以速率 r 积累令牌，允许在令牌足够时发送突发，从而可受控突发；令牌不足则不能发送（课件表述为丢弃）。",
        explain="常考对比点：平滑 vs 允许突发。",
    ))
    Q.append(dict(
        type="简答", level="中等",
        stem="为什么说“经典 SDN 不是万能良药”，SR 如何补强？",
        answer="经典 SDN：表项复杂庞大（扩展性）、控制器单点故障（可靠性）、故障需海量表项更新（性能）。SDN+SR：减少表项；集中与分布结合，集中故障时分布仍可维持连通；收敛主要更新头结点，提高性能。",
        explain="对应课件 SR 背景页。",
    ))

    # ---- 计算 3 ----
    Q.append(dict(
        type="计算", level="中等",
        stem="将 IPv6 地址 2001:0DB8:0000:0000:0000:FF00:0042:8329 按规则尽量简化（允许使用一次 ::）。写出简化结果并说明步骤。",
        answer="2001:DB8::FF00:42:8329",
        explain="① 去掉每段前导 0：2001:DB8:0:0:0:FF00:42:8329；② 将最长连续 0 段压成 ::（三段 0），得 2001:DB8::FF00:42:8329。注意 :: 只能一次。",
    ))
    Q.append(dict(
        type="计算", level="难",
        stem="令牌桶：令牌产生速率 r=2×10^6 token/s（假设 1 token=1 bit），桶容量 b=8×10^6 token，初始满桶。求最大突发长度（bit）以及在突发耗尽令牌后的长期可持续速率。",
        answer="最大突发约 b=8×10^6 bit（满桶瞬间可发送）；长期可持续速率为 r=2×10^6 bit/s。",
        explain="令牌桶允许的瞬时突发受桶深 b 限制；长期平均不能超过令牌产生率 r。若包长以字节计，需按课件“大包多耗令牌”同比例换算，本题按 1 token=1 bit 简化。",
    ))
    Q.append(dict(
        type="计算", level="中等",
        stem="某 LSR 转发表含：入接口 0、入标记 3 → 出接口 1、出标记 1。现从接口 0 收到标记为 3 的分组，写出转发动作。",
        answer="从出接口 1 转发出去，同时将标记替换为 1。",
        explain="直接套用课件表项含义示例。",
    ))

    # ---- 画图 4 ----
    Q.append(dict(
        type="画图", level="中等",
        stem="画出 IPv6 固定首部主要字段布局（标明版本、流量类型、流标签、有效载荷长度、下一个首部、跳数限制、源/目的地址及大致比特宽度）。",
        answer="见答案附图（IPv6 首部结构图）。",
        explain="对照课件头部两页：40 字节固定布局，选项不在基本首部。",
        fig_a=figs["ipv6_header"],
    ))
    Q.append(dict(
        type="画图", level="难",
        stem="画出 IPv6-in-IPv4 隧道场景：IPv6 主机 A—路由器 B—（IPv4 云）—路由器 E—IPv6 主机 F。标明 A→B、隧道内、E→F 三段报文封装关系（内外层地址）。",
        answer="见答案附图。要点：隧道内为 IPv4(B→E) 封装 IPv6(A→F)+data；两端为纯 IPv6。",
        explain="考查隧道封装与 Path MTU/分片注意点。",
        fig_a=figs["tunnel_6in4"],
    ))
    Q.append(dict(
        type="画图", level="难",
        stem="画出虚电路数据传输阶段：A—R1—R2—R3—B，并示意各路由器标签改写（可用 11→22→33→44）。",
        answer="见答案附图（标签交换路径与表示意）。",
        explain="强调转发基于标签而非目的地址最长前缀。",
        fig_a=figs["vc_label_swap"],
    ))
    Q.append(dict(
        type="画图", level="中等",
        stem="画出 SRv6 源路由示意：源节点压入 Segment List，并简要标注 SRH 中 Segments Left 与 List 编码顺序（末段在 List[0]）。",
        answer="见答案附图。",
        explain="Segment 为指令；SR-MPLS 与 SRv6 两种数据平面。",
        fig_a=figs["srv6_srh"],
    ))

    # ---- 论述 3 ----
    Q.append(dict(
        type="论述", level="难",
        stem="从“地址、报文格式、地址配置、ICMP、路由协议、过渡技术”六个方面系统论述 IPv6 相对 IPv4 的增强，并说明为何迁移缓慢。",
        answer=(
            "评分要点：① 地址 128bit 与表示/分类；② 固定 40B 首部、去校验和/途中分片、扩展头；③ 手动/DHCPv6/SLAAC；"
            "④ ICMPv6 NS/NA/RS/RA/Redirect；⑤ RIPng/OSPFv3/MP-BGP；⑥ 隧道与翻译及痛点；⑦ 生态涉及用户/ISP/ICP/设备，不兼容导致漫长共存（如 Google B4 混合部署）。"
        ),
        explain="综合本讲 IPv6 全节，要求结构化论述而非罗列名词。",
    ))
    Q.append(dict(
        type="论述", level="难",
        stem="论述 Internet 为何最终以无连接数据报为主，而虚电路/MPLS/VPN 仍有生命力；并结合 QoS（IntServ vs DiffServ）说明“增强”如何叠在 IP 之上。",
        answer=(
            "评分要点：① 历史预期语音/电视需电路，但 Email/Web 突发业务使应用适应尽力而为；② 虚电路仍用于 MPLS、专线等；"
            "③ MPLS 用标签做 TE/VPN/QoS；VPN 用隧道+加密在公网上逻辑专网；④ IntServ 每流预留难扩展，DiffServ 用 DSCP 可扩展但有公地悲剧；"
            "⑤ 结论：核心仍是 IP 数据报，增强技术在边缘/运营商域按需叠加。"
        ),
        explain="串联“面向连接增强”与“QoS 增强”两章思想。",
    ))
    Q.append(dict(
        type="论述", level="难",
        stem="阐述 Segment Routing（尤其 SRv6）如何同时缓解“传统控制平面能力短板”与“经典 SDN 扩展性/可靠性问题”。请结合 Segment/SRH 机制说明。",
        answer=(
            "评分要点：① IP/LDP/RSVP-TE/ECMP 各自局限（路径规划、维护、规模、负载分担难兼得）；② SDN 流表膨胀、单点、更新风暴；"
            "③ SR 源压 Segment 列表，指令化转发；④ SRv6 用 SRH（NH=43, type=4），Segments Left + List，SID=Locator+Function+Args；"
            "⑤ SDN+SR：少表项、分布保底、头结点更新即可收敛。"
        ),
        explain="对应课件末章，强调机制与动机对应。",
    ))

    return Q


def type_stats(questions):
    from collections import Counter
    c = Counter(q["type"] for q in questions)
    return c, len(questions)


def build_exam_pdf(figs):
    S = styles()
    questions = build_questions(figs)
    path = OUT_DIR / "测试题_含答案.pdf"
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
    )
    story = []
    story.append(P("计算机网络 · 第四讲（5）网络层增强技术", S["title"]))
    story.append(P("测试题（含答案与详解）", S["title"]))
    story.append(P("简单+难题梯度　｜　多题型　｜　画图题答案含图　｜　不含 Lab0-1", S["meta"]))
    story.append(hr())

    stats, total = type_stats(questions)
    order = ["单选", "多选", "判断", "填空", "简答", "计算", "画图", "论述"]
    stat_line = "　".join([f"{t} {stats[t]}题" for t in order if stats[t]])
    story.append(P(f"共 <b>{total}</b> 题：{stat_line}", S["note"]))
    story.append(P("作答区与答案区分隔：先全部题目，再“参考答案与详解”。", S["note"]))
    story.append(Spacer(1, 6))

    # group by type for nicer layout
    groups = {}
    for i, q in enumerate(questions, 1):
        q = dict(q)
        q["no"] = i
        groups.setdefault(q["type"], []).append(q)

    part_no = 0
    for t in order:
        if t not in groups:
            continue
        part_no += 1
        story.append(P(f"第{part_no}部分　{t}题", S["h1"]))
        for q in groups[t]:
            level = q.get("level", "")
            story.append(P(f"<b>{q['no']}.</b>（{level}）{q['stem']}", S["q"]))
            for opt in q.get("options") or []:
                story.append(P(opt, S["opt"]))
            if t == "画图":
                story.append(P("【作答要求】请在草稿纸/答题区绘图，标清关键字段或地址。", S["note"]))
            if t == "论述":
                story.append(P("【作答要求】分点论述，建议 300–500 字；阅卷看评分要点覆盖度。", S["note"]))
            story.append(Spacer(1, 4))

    story.append(PageBreak())
    story.append(P("参考答案与详解", S["title"]))
    story.append(hr())

    for t in order:
        if t not in groups:
            continue
        story.append(P(f"{t}题答案", S["h1"]))
        for q in groups[t]:
            story.append(P(f"<b>{q['no']}.</b> 答案：{q['answer']}", S["ans_title"]))
            story.append(P(f"解析：{q['explain']}", S["ans"]))
            if q.get("fig_a"):
                story.append(RLImage(str(q["fig_a"]), width=15 * cm, height=6.2 * cm))
                story.append(P(f"图：第{q['no']}题参考图", S["cap"]))
            # extra figs for related questions
            if t == "画图" and "VPN" in q["stem"]:
                pass
        # add supplemental figures for shaping/mpls in answer section once
        if t == "简答" and any("漏桶" in q["stem"] for q in groups[t]):
            story.append(P("补充示意图：漏桶与令牌桶", S["h3"]))
            story.append(RLImage(str(figs["leaky_token"]), width=15 * cm, height=5.2 * cm))
        if t == "简答" and any("MPLS" in q["stem"] for q in groups[t]):
            story.append(P("补充示意图：MPLS 报文结构", S["h3"]))
            story.append(RLImage(str(figs["mpls_stack"]), width=15 * cm, height=3.8 * cm))
        if t == "论述" and any("VPN" in q["stem"] or "虚电路" in q["stem"] for q in groups[t]):
            story.append(P("补充示意图：VPN 隧道封装", S["h3"]))
            story.append(RLImage(str(figs["vpn_tunnel"]), width=15 * cm, height=5.5 * cm))

    story.append(Spacer(1, 10))
    story.append(hr())
    story.append(P("—— 测试题与答案结束 ——", S["meta"]))
    doc.build(story)
    return path, total, dict(stats)


def main():
    print("Generating figures...")
    figs = generate_all_figs()
    print("Building knowledge PDF...")
    kpath, kcount = build_knowledge_pdf(figs)
    print("Building exam PDF...")
    epath, qcount, qstats = build_exam_pdf(figs)
    print("OK")
    print(f"KNOWLEDGE_PDF={kpath}")
    print(f"EXAM_PDF={epath}")
    print(f"KNOWLEDGE_ENTRIES={kcount}")
    print(f"QUESTION_COUNT={qcount}")
    print(f"QUESTION_STATS={qstats}")


if __name__ == "__main__":
    main()
