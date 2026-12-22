# -*- coding: utf-8 -*-
"""Generate 知识清单.pdf and 测试题_含答案.pdf for lecture 16: 网络层增强技术."""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, FancyArrow
import matplotlib.patches as mpatches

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
FIG_DIR = OUT_DIR / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
FONT_PATH = next(p for p in FONT_CANDIDATES if os.path.exists(p))
FONT_NAME = "CNFont"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH, subfontIndex=0))

# matplotlib Chinese
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.sans-serif"] = [font_manager.FontProperties(fname=FONT_PATH).get_name()]
plt.rcParams["axes.unicode_minus"] = False

# ---------- styles ----------
def make_styles():
    base = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "CNTitle", parent=base["Title"], fontName=FONT_NAME, fontSize=18,
            leading=24, alignment=TA_CENTER, spaceAfter=12,
        ),
        "h1": ParagraphStyle(
            "CNH1", parent=base["Heading1"], fontName=FONT_NAME, fontSize=14,
            leading=20, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor("#1a365d"),
        ),
        "h2": ParagraphStyle(
            "CNH2", parent=base["Heading2"], fontName=FONT_NAME, fontSize=12,
            leading=17, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#2c5282"),
        ),
        "h3": ParagraphStyle(
            "CNH3", parent=base["Heading3"], fontName=FONT_NAME, fontSize=11,
            leading=15, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2d3748"),
        ),
        "body": ParagraphStyle(
            "CNBody", parent=base["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=15, alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "CNBullet", parent=base["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=14, leftIndent=12, spaceAfter=2,
        ),
        "meta": ParagraphStyle(
            "CNMeta", parent=base["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=13, textColor=colors.HexColor("#4a5568"), alignment=TA_CENTER,
        ),
        "q": ParagraphStyle(
            "CNQ", parent=base["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=15, spaceBefore=6, spaceAfter=3,
        ),
        "opt": ParagraphStyle(
            "CNOpt", parent=base["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=14, leftIndent=18, spaceAfter=1,
        ),
        "ans": ParagraphStyle(
            "CNAns", parent=base["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=15, spaceAfter=3, textColor=colors.HexColor("#1a202c"),
        ),
        "score": ParagraphStyle(
            "CNScore", parent=base["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=13, textColor=colors.HexColor("#718096"),
        ),
    }
    return styles


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def bullets(items, style):
    return [P(f"• {it}", style) for it in items]


# ========== FIGURES ==========
def fig_ipv6_header(path: Path):
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("IPv6 固定首部（40 字节）", fontsize=12, pad=8)
    # row1: version(4) traffic(8) flow(20)
    boxes = [
        (0, 4, 4, 1, "版本\n4bit", "#bee3f8"),
        (4, 4, 8, 1, "流量类型\n8bit", "#90cdf4"),
        (12, 4, 20, 1, "流标签 20bit", "#63b3ed"),
        (0, 3, 16, 1, "有效载荷长度 16bit", "#c6f6d5"),
        (16, 3, 8, 1, "下一个首部\n8bit", "#9ae6b4"),
        (24, 3, 8, 1, "跳数限制\n8bit", "#68d391"),
        (0, 2, 32, 1, "源地址 128bit", "#fbd38d"),
        (0, 1, 32, 1, "目的地址 128bit", "#f6ad55"),
        (0, 0, 32, 1, "（扩展头…）→ 上层协议（TCP/UDP/ICMPv6）", "#e2e8f0"),
    ]
    for x, y, w, h, label, c in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0",
                                    facecolor=c, edgecolor="#2d3748", linewidth=0.8))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=8)
    ax.text(16, -0.35, "32 bit →", ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_tunnel_6in4(path: Path):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("IPv6-in-IPv4 隧道（物理视图）", fontsize=12)

    def node(x, y, name, color):
        ax.add_patch(FancyBboxPatch((x - 0.55, y - 0.35), 1.1, 0.7,
                                    boxstyle="round,pad=0.02", facecolor=color,
                                    edgecolor="#2d3748"))
        ax.text(x, y, name, ha="center", va="center", fontsize=9, fontweight="bold")

    # IPv6 islands
    node(1.2, 4.5, "A\nIPv6", "#c6f6d5")
    node(3.2, 4.5, "B\nIPv6", "#c6f6d5")
    node(8.8, 4.5, "E\nIPv6", "#c6f6d5")
    node(10.8, 4.5, "F\nIPv6", "#c6f6d5")
    node(5.0, 2.2, "C\nIPv4", "#fed7d7")
    node(7.2, 2.2, "D\nIPv4", "#fed7d7")

    ax.annotate("", xy=(2.6, 4.5), xytext=(1.8, 4.5),
                arrowprops=dict(arrowstyle="->", color="#2f855a"))
    ax.annotate("", xy=(8.2, 4.5), xytext=(3.8, 4.5),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=2,
                                connectionstyle="arc3,rad=-0.25"))
    ax.annotate("", xy=(10.2, 4.5), xytext=(9.4, 4.5),
                arrowprops=dict(arrowstyle="->", color="#2f855a"))
    ax.annotate("", xy=(4.4, 2.6), xytext=(3.5, 4.1),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.2))
    ax.annotate("", xy=(8.5, 4.1), xytext=(7.5, 2.6),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.2))
    ax.annotate("", xy=(6.6, 2.2), xytext=(5.6, 2.2),
                arrowprops=dict(arrowstyle="->", color="#c53030"))

    ax.add_patch(FancyBboxPatch((4.2, 1.4), 4.0, 1.8, boxstyle="round,pad=0.05",
                                facecolor="#fff5f5", edgecolor="#c53030", linestyle="--"))
    ax.text(6.2, 1.15, "IPv4 隧道区域（B→E 封装 IPv6）", ha="center", fontsize=9, color="#c53030")

    ax.text(6.0, 5.4, "逻辑：B 与 E 间建立 IPv4 隧道连接两片 IPv6 网络",
            ha="center", fontsize=9, color="#2d3748")
    # packet annotation
    ax.text(6.0, 0.45,
            "B→E：外层 IPv4(src=B,dst=E) + 内层 IPv6(src=A,dst=F)",
            ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_vc_label_swap(path: Path):
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("虚电路标签交换与转发表", fontsize=12)

    positions = [(1.2, 2.8, "A"), (3.5, 2.8, "R1"), (6.0, 2.8, "R2"),
                 (8.5, 2.8, "R3"), (11.0, 2.8, "B")]
    for x, y, name in positions:
        ax.add_patch(Circle((x, y), 0.45, facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(x, y, name, ha="center", va="center", fontsize=10, fontweight="bold")
    for i in range(len(positions) - 1):
        x1, y1, _ = positions[i]
        x2, y2, _ = positions[i + 1]
        ax.annotate("", xy=(x2 - 0.5, y2), xytext=(x1 + 0.5, y1),
                    arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.5))
    labels = ["L=11", "L=22", "L=33", "L=44"]
    mids = [2.35, 4.75, 7.25, 9.75]
    for m, lab in zip(mids, labels):
        ax.text(m, 3.5, lab, ha="center", fontsize=9, color="#c53030", fontweight="bold")

    # tables
    tbl = [
        ["路由器", "入端口/标签", "出端口/标签"],
        ["R1", "1 / 11", "4 / 22"],
        ["R2", "1 / 22", "3 / 33"],
        ["R3", "1 / 33", "4 / 44"],
    ]
    ax.table(cellText=tbl, loc="bottom", cellLoc="center",
             bbox=[0.15, 0.02, 0.7, 0.32])
    ax.text(7.0, 1.55, "数据阶段：分组携带短标签，沿已建立虚电路逐跳换标签转发",
            ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_mpls_stack(path: Path):
    fig, ax = plt.subplots(figsize=(9.5, 3.0))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("MPLS 报文结构（2.5 层，4 字节标签栈）", fontsize=12)
    parts = [
        (0, 2.2, 3.5, 1.2, "帧首部", "#e2e8f0"),
        (3.5, 2.2, 6.5, 1.2, "MPLS 标记\n标签20 + Exp3 + S1 + TTL8", "#fbd38d"),
        (10.0, 2.2, 4.0, 1.2, "IP 首部", "#90cdf4"),
        (14.0, 2.2, 4.0, 1.2, "IP 数据", "#bee3f8"),
        (18.0, 2.2, 2.0, 1.2, "帧尾", "#e2e8f0"),
    ]
    for x, y, w, h, lab, c in parts:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(x + w / 2, y + h / 2, lab, ha="center", va="center", fontsize=8)
    # detail of label
    ax.add_patch(FancyBboxPatch((3.5, 0.4), 3.5, 1.0, boxstyle="square,pad=0",
                                facecolor="#feebc8", edgecolor="#c05621"))
    ax.text(5.25, 0.9, "标签值 20bit", ha="center", va="center", fontsize=8)
    ax.add_patch(FancyBboxPatch((7.0, 0.4), 1.0, 1.0, boxstyle="square,pad=0",
                                facecolor="#faf089", edgecolor="#c05621"))
    ax.text(7.5, 0.9, "Exp\n3", ha="center", va="center", fontsize=7)
    ax.add_patch(FancyBboxPatch((8.0, 0.4), 0.7, 1.0, boxstyle="square,pad=0",
                                facecolor="#fc8181", edgecolor="#c05621"))
    ax.text(8.35, 0.9, "S\n1", ha="center", va="center", fontsize=7)
    ax.add_patch(FancyBboxPatch((8.7, 0.4), 1.3, 1.0, boxstyle="square,pad=0",
                                facecolor="#9ae6b4", edgecolor="#c05621"))
    ax.text(9.35, 0.9, "TTL\n8", ha="center", va="center", fontsize=7)
    ax.annotate("", xy=(6.5, 1.5), xytext=(6.5, 2.15),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(10.5, 0.9, "S=1 表示栈底；TTL 防环", ha="left", fontsize=8, color="#744210")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_vpn_tunnel(path: Path):
    fig, ax = plt.subplots(figsize=(10, 4.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("VPN 隧道封装（公共网上模拟专用链路）", fontsize=12)

    # sites
    ax.add_patch(FancyBboxPatch((0.4, 3.5), 2.6, 2.0, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(1.7, 5.1, "部门 A 专用网", ha="center", fontsize=9, fontweight="bold")
    ax.text(1.7, 4.5, "X\n172.16.0.3", ha="center", fontsize=8)
    ax.text(1.7, 3.8, "本地 172.16.0.0/20", ha="center", fontsize=7)

    ax.add_patch(FancyBboxPatch((9.0, 3.5), 2.6, 2.0, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(10.3, 5.1, "部门 B 专用网", ha="center", fontsize=9, fontweight="bold")
    ax.text(10.3, 4.5, "Y\n192.168.1.3", ha="center", fontsize=8)
    ax.text(10.3, 3.8, "本地 192.168.1.0/24", ha="center", fontsize=7)

    ax.add_patch(Circle((3.6, 4.5), 0.4, facecolor="#90cdf4", edgecolor="#2b6cb0"))
    ax.text(3.6, 4.5, "R1", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.add_patch(Circle((8.4, 4.5), 0.4, facecolor="#90cdf4", edgecolor="#2b6cb0"))
    ax.text(8.4, 4.5, "R2", ha="center", va="center", fontsize=9, fontweight="bold")

    ax.add_patch(FancyBboxPatch((4.3, 3.9), 3.4, 1.2, boxstyle="round,pad=0.04",
                                facecolor="#fed7d7", edgecolor="#c53030", linestyle="--"))
    ax.text(6.0, 4.7, "Internet 公共网", ha="center", fontsize=8, color="#c53030")
    ax.text(6.0, 4.2, "隧道：125.1.2.3 → 194.4.5.6", ha="center", fontsize=8)

    ax.annotate("", xy=(3.15, 4.5), xytext=(3.0, 4.5),
                arrowprops=dict(arrowstyle="-", color="#276749"))
    ax.annotate("", xy=(8.0, 4.5), xytext=(7.7, 4.5),
                arrowprops=dict(arrowstyle="-", color="#c53030", lw=2))
    ax.annotate("", xy=(9.0, 4.5), xytext=(8.85, 4.5),
                arrowprops=dict(arrowstyle="-", color="#276749"))

    # outer packet
    ax.add_patch(FancyBboxPatch((1.5, 0.6), 9.0, 2.4, boxstyle="round,pad=0.05",
                                facecolor="#fffaf0", edgecolor="#744210"))
    ax.text(6.0, 2.7, "公共网上可见的外部数据报", ha="center", fontsize=9, fontweight="bold")
    ax.add_patch(FancyBboxPatch((1.8, 1.5), 3.2, 0.9, boxstyle="square,pad=0",
                                facecolor="#fbd38d", edgecolor="#744210"))
    ax.text(3.4, 1.95, "外层 IP\nsrc=125.1.2.3\ndst=194.4.5.6", ha="center", va="center", fontsize=7)
    ax.add_patch(FancyBboxPatch((5.1, 1.5), 5.1, 0.9, boxstyle="square,pad=0",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(7.65, 1.95, "被安全封装的内部数据报\n(X→Y 私有地址)", ha="center", va="center", fontsize=8)
    ax.text(6.0, 1.0, "隧道入口加密/认证，隧道出口解密校验", ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_leaky_vs_token(path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    # leaky
    ax = axes[0]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("漏桶算法", fontsize=11)
    ax.add_patch(FancyBboxPatch((1.5, 1.5), 3, 3.2, boxstyle="round,pad=0.05",
                                facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(3.0, 4.3, "缓冲区容量 b", ha="center", fontsize=9)
    ax.annotate("突发到达", xy=(3.0, 4.7), xytext=(3.0, 5.6),
                arrowprops=dict(arrowstyle="->", color="#c53030"), ha="center", fontsize=8)
    ax.annotate("恒定速率 r\n注入网络", xy=(3.0, 1.5), xytext=(3.0, 0.3),
                arrowprops=dict(arrowstyle="->", color="#2f855a"), ha="center", fontsize=8)
    ax.text(3.0, 2.8, "满则丢弃", ha="center", fontsize=8, color="#c53030")

    # token
    ax = axes[1]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("令牌桶算法", fontsize=11)
    ax.add_patch(FancyBboxPatch((1.5, 2.2), 3, 2.4, boxstyle="round,pad=0.05",
                                facecolor="#fefcbf", edgecolor="#b7791f"))
    ax.text(3.0, 4.2, "令牌桶（上限）", ha="center", fontsize=9)
    for i, yy in enumerate([3.6, 3.1, 2.6]):
        ax.add_patch(Circle((2.2 + i * 0.8, yy), 0.18, facecolor="#ecc94b", edgecolor="#744210"))
    ax.annotate("速率 r 产令牌", xy=(3.0, 4.6), xytext=(3.0, 5.5),
                arrowprops=dict(arrowstyle="->", color="#b7791f"), ha="center", fontsize=8)
    ax.annotate("消耗令牌发送\n（可突发）", xy=(3.0, 2.2), xytext=(3.0, 0.5),
                arrowprops=dict(arrowstyle="->", color="#2f855a"), ha="center", fontsize=8)
    ax.text(3.0, 1.5, "令牌不足则丢弃/等待", ha="center", fontsize=8, color="#c53030")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_srv6_srh(path: Path):
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("SRv6：IPv6 头 + SRH（Routing Type=4）", fontsize=12)

    rows = [
        (6.8, "IPv6 头：Next Header=43；DA = 当前活跃 Segment", "#90cdf4"),
        (5.8, "SRH：Routing Type=4；Segments Left；Last Entry", "#fbd38d"),
        (4.8, "Segment List[0] = 路径最后一段（128bit）", "#feebc8"),
        (3.8, "Segment List[…] …", "#feebc8"),
        (2.8, "Segment List[n] = 路径第一段", "#feebc8"),
        (1.8, "Optional TLV / Payload", "#e2e8f0"),
    ]
    for y, text, c in rows:
        ax.add_patch(FancyBboxPatch((1.0, y), 8.0, 0.85, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(5.0, y + 0.42, text, ha="center", va="center", fontsize=9)

    ax.text(5.0, 0.7, "Segment = Locator | Function | Args（128bit 指令）",
            ha="center", fontsize=9, color="#2c5282")
    ax.text(5.0, 0.2, "源节点压入有序 Segment 列表；途中按 Segments Left 推进",
            ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_sr_path(path: Path):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Segment Routing：源路由压栈示例", fontsize=12)
    nodes = [(1.5, 2.5, "1"), (3.5, 3.5, "2"), (3.5, 1.5, "3"),
             (6.0, 2.5, "4"), (8.0, 3.5, "5"), (8.0, 1.5, "6"), (10.5, 2.5, "7")]
    for x, y, n in nodes:
        ax.add_patch(Circle((x, y), 0.4, facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(x, y, n, ha="center", va="center", fontsize=10, fontweight="bold")
    # path 1->4->5->7
    edges = [(1.5, 2.5, 6.0, 2.5), (6.0, 2.5, 8.0, 3.5), (8.0, 3.5, 10.5, 2.5)]
    for x1, y1, x2, y2 in edges:
        ax.annotate("", xy=(x2 - 0.35 * (x2 - x1) / max(abs(x2 - x1), 0.1),
                            y2 - 0.35 * (y2 - y1) / max(abs(y2 - y1) + 0.01, 0.1)),
                    xytext=(x1 + 0.35 * (x2 - x1) / max(abs(x2 - x1), 0.1),
                            y1 + 0.35 * (y2 - y1) / max(abs(y2 - y1) + 0.01, 0.1)),
                    arrowprops=dict(arrowstyle="->", color="#c53030", lw=2))
    ax.text(6.0, 4.5, "源节点压入 Segment 列表：16004 → 16045 → 16007",
            ha="center", fontsize=9, color="#c53030")
    ax.text(6.0, 0.5, "每个 Segment 是指令：到哪？怎么去？（最短路/指定出接口）",
            ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def fig_intserv_diffserv(path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    ax = axes[0]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("综合服务 IntServ", fontsize=11)
    for i, (lab, y) in enumerate([("主机 RSVP 预留", 4.0), ("逐跳建流状态", 2.8), ("每流分类调度", 1.6)]):
        ax.add_patch(FancyBboxPatch((1.0, y - 0.4), 4.0, 0.8, boxstyle="round,pad=0.03",
                                    facecolor="#fed7d7", edgecolor="#c53030"))
        ax.text(3.0, y, lab, ha="center", va="center", fontsize=9)
        if i < 2:
            ax.annotate("", xy=(3.0, y - 0.55), xytext=(3.0, y - 0.95),
                        arrowprops=dict(arrowstyle="->", color="#718096"))
    ax.text(3.0, 0.5, "难规模部署", ha="center", fontsize=8, color="#c53030")

    ax = axes[1]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("区分服务 DiffServ", fontsize=11)
    ax.add_patch(FancyBboxPatch((0.8, 3.4), 4.4, 1.0, boxstyle="round,pad=0.03",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(3.0, 3.9, "边缘标记 DSCP（6bit）", ha="center", va="center", fontsize=9)
    ax.add_patch(FancyBboxPatch((0.8, 1.8), 4.4, 1.0, boxstyle="round,pad=0.03",
                                facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(3.0, 2.3, "核心按 DSCP 调度转发", ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(3.0, 2.9), xytext=(3.0, 3.35),
                arrowprops=dict(arrowstyle="->", color="#718096"))
    ax.text(3.0, 0.7, "可扩展；需防 DS 滥用", ha="center", fontsize=8, color="#2b6cb0")
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)


def make_all_figures():
    paths = {}
    paths["ipv6"] = FIG_DIR / "ipv6_header.png"
    paths["tunnel"] = FIG_DIR / "tunnel_6in4.png"
    paths["vc"] = FIG_DIR / "vc_label.png"
    paths["mpls"] = FIG_DIR / "mpls_stack.png"
    paths["vpn"] = FIG_DIR / "vpn_tunnel.png"
    paths["shape"] = FIG_DIR / "leaky_token.png"
    paths["srv6"] = FIG_DIR / "srv6_srh.png"
    paths["sr"] = FIG_DIR / "sr_path.png"
    paths["qos"] = FIG_DIR / "intserv_diffserv.png"
    fig_ipv6_header(paths["ipv6"])
    fig_tunnel_6in4(paths["tunnel"])
    fig_vc_label_swap(paths["vc"])
    fig_mpls_stack(paths["mpls"])
    fig_vpn_tunnel(paths["vpn"])
    fig_leaky_vs_token(paths["shape"])
    fig_srv6_srh(paths["srv6"])
    fig_sr_path(paths["sr"])
    fig_intserv_diffserv(paths["qos"])
    return paths


# ========== knowledge checklist ==========
KNOWLEDGE_ITEMS = []  # filled while building for count


def add_items(section_items):
    KNOWLEDGE_ITEMS.extend(section_items)
    return section_items


def build_knowledge(styles, figs):
    story = []
    story.append(P("计算机网络 · 知识清单", styles["title"]))
    story.append(P("第四讲（5）网络层增强技术", styles["title"]))
    story.append(P("依据课件：第四讲_网络层(5)网络层增强技术(1).pptx（不含 Lab0-1）", styles["meta"]))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2c5282")))

    # TOC overview
    story.append(P("一、本讲结构总览", styles["h1"]))
    overview = add_items([
        "四大模块：IPv6 协议；面向连接增强（虚电路 / MPLS / VPN）；服务质量增强；Segment Routing 与 SRv6",
        "现有 Internet：无连接分组交换 + 尽力而为；本讲讨论在其上叠加的连接性与 QoS 增强",
        "教材对应提示：4.3.5(IPv6)、6.5(MPLS)、8.7.1(VPN)",
    ])
    story.extend(bullets(overview, styles["bullet"]))

    # IPv6
    story.append(P("二、IPv6 协议", styles["h1"]))
    story.append(P("2.1 动机与基本特征", styles["h2"]))
    ipv6_basic = add_items([
        "初始动机：解决 32-bit IPv4 地址耗尽（CIDR、NAT 不能从根本上解决）",
        "后续动机：简化头部加快转发；提升服务质量支持",
        "地址长度 128 bit（IPv4 的 4 倍），空间约 3×10^38",
        "表示：冒分十六进制 x:x:x:x:x:x:x:x；前导 0 可省；连续全 0 可用 ::（仅一次）",
        "例：2001:0DA8:0000:0000:200C:0000:0000:00A5 → 2001:DA8:0000:0000:200C::A5",
        "数据报：固定 40 字节首部；途中不允许分片（仅源端分片）",
    ])
    story.extend(bullets(ipv6_basic, styles["bullet"]))

    story.append(P("2.2 IPv6 首部字段", styles["h2"]))
    story.append(RLImage(str(figs["ipv6"]), width=16 * cm, height=5.1 * cm))
    ipv6_hdr = add_items([
        "版本 4bit=6；流量类型 8bit（服务类别/优先级）；流标签 20bit（同一数据流）",
        "有效载荷长度 16bit：首部之后载荷（含扩展头），最大 64K",
        "下一个首部 8bit：可为 TCP/UDP/ICMP 或扩展头类型",
        "跳数限制 8bit：类似 TTL，每跳减 1，为 0 丢弃",
        "源/目的地址各 128 bit",
        "相对 IPv4 的简化：去掉首部长度、首部校验和、分片相关字段（移至扩展头）→ 提升转发速度",
        "分片：仅源端；有分段扩展头；支持 Path MTU Discovery",
    ])
    story.extend(bullets(ipv6_hdr, styles["bullet"]))

    story.append(P("2.3 扩展头", styles["h2"]))
    ext = add_items([
        "可串联多个扩展头，各含“下一个首部”；须按规定顺序出现",
        "逐跳选项头：路径上每个节点都检查",
        "路由头：源路由，指明途经节点",
        "分段头：片偏移、更多段标志、标识符（类 IPv4 分片）",
        "目的地选项头：目的端处理的信息",
    ])
    story.extend(bullets(ext, styles["bullet"]))

    story.append(P("2.4 地址分类与配置", styles["h2"]))
    addr = add_items([
        "未指定 ::/128；回环 ::1/128（类 127.0.0.1）",
        "组播 FF00::/8；链路本地 FE80::/10（按 MAC 自动生成，仅本地链路）",
        "全局单播：其余常规可路由地址",
        "配置：手动；DHCPv6；无状态自动配置（邻居前缀 + 本机链路层地址）",
    ])
    story.extend(bullets(addr, styles["bullet"]))

    story.append(P("2.5 ICMPv6 邻居发现相关消息", styles["h2"]))
    icmp = add_items([
        "邻居请求 NS：类 ARP 请求；获链路层地址、可达性、DAD",
        "邻居通告 NA：类 ARP 应答",
        "路由器请求 RS / 路由器通告 RA：前缀与自动配置信息",
        "重定向 Redirect：通知主机改用正确下一跳",
    ])
    story.extend(bullets(icmp, styles["bullet"]))

    story.append(P("2.6 IPv6 路由协议与过渡", styles["h2"]))
    route_trans = add_items([
        "RIPng（RFC2080）：链路本地地址作源地址发更新",
        "OSPFv3（RFC5340）：链路本地作源/下一跳；7 种 LSA，新增 Link LSA、Intra-Area Prefix LSA",
        "MP-BGP（RFC4760）：多协议 NLRI，可在 IPv4/IPv6 会话上传其他协议路由，支持组播",
        "IPv4/IPv6 不兼容；过渡要素：端到端透明、编址规划、路由可扩展、少维护映射状态",
        "主流过渡：隧道技术、翻译技术",
        "隧道：同质网络跨越异构中间网；4in6 / 6in4、GRE；还有应用层/传输层/链路层隧道",
        "6in4：入口封装外层 IPv4，出口解封；注意封装后长度增大→需 Path MTU / 提前分片",
        "翻译：头字段、传输层伪头部校验和、ICMPv6 Type/Code、FTP/DNS 等内嵌地址应用层难点",
        "案例：Google B4——集群内纯 IPv6，跨区 IPv6-in-IPv4 隧道，SDN 流量工程",
    ])
    story.extend(bullets(route_trans, styles["bullet"]))
    story.append(RLImage(str(figs["tunnel"]), width=16 * cm, height=6.5 * cm))

    # Connection oriented
    story.append(P("三、面向连接的增强", styles["h1"]))
    story.append(P("3.1 虚电路（Virtual Circuit）", styles["h2"]))
    vc = add_items([
        "面向连接：先建立逻辑连接（非物理电路），分组沿同一虚电路存储转发",
        "目标：H1→H2 所有分组走同一虚电路；利于按序；不必然保证可靠（链路仍可能失效）",
        "三阶段：建立连接（请求/确认）→ 传数据 → 释放连接（拆除/确认）",
        "转发依据：短标签（虚电路号）而非每次最长前缀匹配目的地址；逐跳可换标签",
        "与数据报对比：连接必须/否；地址短标签/完整地址；固定路由/每包独立；按序/可能乱序；失效影响面；拥塞控制难易",
        "历史：分组交换主导；虚电路仍见于 MPLS、企业静态专线等",
    ])
    story.extend(bullets(vc, styles["bullet"]))
    story.append(RLImage(str(figs["vc"]), width=16 * cm, height=6.0 * cm))

    story.append(P("3.2 MPLS（多协议标签交换）", styles["h2"]))
    mpls = add_items([
        "思想：IP 转发 → 标签转发；“交换”指标签交换",
        "初衷加速查找；三大应用：面向连接 QoS、流量工程、VPN",
        "位置：链路层帧头与 IP 头之间插入 4 字节 MPLS 头 → 称 2.5 层；可承载 IP/IPv6/IPX",
        "字段：标签 20bit + Exp 3bit + S（栈底）1bit + TTL 8bit；可堆栈",
        "核心要素：LSR（标签交换路由器）、MPLS 域、LDP（标签分发协议）",
        "基本操作：入口加标签 → 域内标签交换 → 出口去标签后普通 IP 转发",
        "标签仅邻接 LSR 间有意义；转发表：入接口/入标记 → 出接口/出标记",
        "FEC（转发等价类）：同类处理的报文组共享标签（前缀、QoS、VPN、同 BGP 下一跳等）",
        "VPN 角色：CE / PE / P；用标签区分不同 VPN，与客户私网地址无关",
    ])
    story.extend(bullets(mpls, styles["bullet"]))
    story.append(RLImage(str(figs["mpls"]), width=15.5 * cm, height=4.8 * cm))

    story.append(P("3.3 VPN（虚拟专用网）", styles["h2"]))
    vpn = add_items([
        "动机：专用网昂贵；VPN 建于 Internet 上，用加密认证保持逻辑隔离",
        "原则：安全、隧道与加密、数据/用户验证、防火墙与攻击检测",
        "原理：公共网上模拟点到点逻辑专线；网关间定义隧道",
        "封装：内部私有数据报作为外部公网 IP 载荷（隧道起终点公网地址）",
        "安全：隧道段加密+认证；ISP 只需承载隧道协议",
        "分类：CPE-based / Network-based；Access / Intranet / Extranet",
        "层次：二层 L2TP/PPTP/L2F；三层 GRE/IPSec/MPLS；传输层 SSL/TLS",
        "模型：VPDN、VPRN、VPLS、VLL",
    ])
    story.extend(bullets(vpn, styles["bullet"]))
    story.append(RLImage(str(figs["vpn"]), width=16 * cm, height=6.3 * cm))

    # QoS
    story.append(P("四、服务质量（QoS）增强", styles["h1"]))
    qos = add_items([
        "QoS：带宽、时延、抖动、丢包等可量化指标；有限带宽下差异化竞争资源",
        "机制：数据包调度、流量工程、流量整形（漏桶/令牌桶）、综合服务、区分服务",
    ])
    story.extend(bullets(qos, styles["bullet"]))

    story.append(P("4.1 数据包调度", styles["h2"]))
    sched = add_items([
        "输出端口决定缓冲中哪些包上链路：FCFS、公平队列 FQ、加权公平 WFQ、优先级调度",
        "理想：shortest job first；实践难在“如何判断最短作业”（信息无关调度等研究）",
    ])
    story.extend(bullets(sched, styles["bullet"]))

    story.append(P("4.2 流量工程", styles["h2"]))
    te = add_items([
        "据流量预测规划路径：提高利用率、避拥塞；常用线性规划（多目标时优于纯网络流）",
        "需 MPLS/SDN 等配合做流量区分",
        "两阶段：路径选择（k-最短路、链路不相交最短路、Oblivious Routing）+ 流量分配",
        "LP 目标例：最小化最大链路利用率；最大化总吞吐；最大化满足 OD 需求",
        "局限：依赖历史流量；多目标难兼容；大规模计算重",
    ])
    story.extend(bullets(te, styles["bullet"]))

    story.append(P("4.3 流量整形", styles["h2"]))
    shape = add_items([
        "限制流出流量与突发，使之较均匀",
        "漏桶：缓冲≤b，满则丢；以恒定速率 r 注入 → 强平滑",
        "令牌桶：速率 r 产令牌，桶有上限；发包耗令牌；令牌够则过（允许受控突发），否则丢/等",
    ])
    story.extend(bullets(shape, styles["bullet"]))
    story.append(RLImage(str(figs["shape"]), width=16 * cm, height=5.6 * cm))

    story.append(P("4.4 IntServ 与 DiffServ", styles["h2"]))
    story.append(RLImage(str(figs["qos"]), width=16 * cm, height=5.3 * cm))
    isds = add_items([
        "IntServ：RSVP 面向连接；逐节点维护每流路径/预留状态；每流分类调度 → 难大规模部署",
        "DiffServ：IP 头 DS 字段中 6bit DSCP 分类；核心按 DSCP 调度 → 可扩展",
        "DiffServ 风险：DS 使用失控 → “公地悲剧”",
    ])
    story.extend(bullets(isds, styles["bullet"]))

    # SR
    story.append(P("五、Segment Routing 与 SRv6", styles["h1"]))
    sr = add_items([
        "背景痛点：纯 IP 缺路径规划；LDP 缺规划；RSVP-TE 配置复杂/难 ECMP；分布式非全局最优",
        "经典 SDN 局限：流表膨胀、单点、故障更新海量；SDN+SR：减表项、集中+分布结合、收敛主要更新头节点",
        "原理：源节点压入有序 Segment 列表；Segment=指令（到哪/怎么去）",
        "数据平面：SR-MPLS 与 SRv6",
        "SRv6：SRH 为 Routing Header 一种（Next Header=43，Routing Type=4）",
        "SRH 要点：Segments Left；Segment List 从路径最后一段开始编码（List[0]=最后一段）",
        "Segment 128bit = Locator（路由）| Function（操作）| Args",
        "例 SegmentList：A2::23, A3::34, … 组成有序 SID 列表",
    ])
    story.extend(bullets(sr, styles["bullet"]))
    story.append(RLImage(str(figs["sr"]), width=16 * cm, height=5.5 * cm))
    story.append(RLImage(str(figs["srv6"]), width=15.5 * cm, height=7.0 * cm))

    story.append(P("六、易混点速记", styles["h1"]))
    mix = add_items([
        "IPv6 途中不分片 ≠ 不能分片：源端可分片 + Path MTU",
        "虚电路“面向连接”≠ 必然可靠传输",
        "MPLS 标签局部有意义；FEC 才是“同类流量”抽象",
        "漏桶强平滑；令牌桶允许突发",
        "IntServ 每流状态难扩展；DiffServ 靠 DSCP 聚合",
        "SR 源路由指令栈；SRv6 用 IPv6 地址形态的 SID + SRH",
        "VPN 安全靠网关隧道加密认证，不是靠隐藏私网地址 alone",
    ])
    story.extend(bullets(mix, styles["bullet"]))

    story.append(Spacer(1, 10))
    story.append(P(f"—— 本清单条目合计：{len(KNOWLEDGE_ITEMS)} 条 ——", styles["meta"]))
    return story


# ========== exams ==========
def build_exam(styles, figs):
    story = []
    story.append(P("计算机网络 · 测试题（含答案）", styles["title"]))
    story.append(P("第四讲（5）网络层增强技术", styles["title"]))
    story.append(P("说明：先题目后答案；含简单题与难题；画图题答案嵌入示意图。不含 Lab0-1。", styles["meta"]))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#2c5282")))

    # ---- Part A MCQ ----
    story.append(P("第一部分　单项选择题（每题 2 分，共 10 题）", styles["h1"]))
    mcq = [
        ("IPv6 地址长度为", ["32 bit", "64 bit", "128 bit", "256 bit"], "C", "课件明确 128bit，为 IPv4 的 4 倍。"),
        ("IPv6 固定首部长度为", ["20 字节", "40 字节", "可变", "60 字节"], "B", "固定 40 字节，故无“首部长度”字段。"),
        ("关于 IPv6 分片，正确的是",
         ["途中路由器可分片", "仅源端可分片", "完全禁止分片", "仅目的端分片"],
         "B", "不允许途中分片；源端用分段扩展头；配合 Path MTU。"),
        ("链路本地地址前缀属于", ["::1/128", "FF00::/8", "FE80::/10", "2000::/3"], "C", "FE80::/10 仅本地链路，常由 MAC 生成。"),
        ("MPLS 标签栈中 S 位的含义是", ["优先级", "栈底标志", "实验位", "TTL"], "B", "S=1 表示栈底；Exp 为试验/QoS，另有 TTL。"),
        ("MPLS 通常被称为", ["第 1 层", "第 2 层", "2.5 层", "第 4 层"], "C", "插在帧头与 IP 头之间，上层可多协议。"),
        ("虚电路转发主要依据", ["目的 IP 最长前缀", "源 IP", "短标签/虚电路号", "MAC 地址"], "C", "建立后用标签表转发并可换标签。"),
        ("区分服务中用于分类的是", ["RSVP 流标识", "DSCP（约 6bit）", "MPLS TTL", "VLAN ID"], "B", "DS 字段中 6bit DSCP。"),
        ("SRv6 的 SRH 中 Routing Type 为", ["0", "2", "4", "43"], "C", "Next Header=43 表示路由头；Routing Type=4 表示 SRH。"),
        ("令牌桶相对漏桶的突出特点是", ["绝对禁止突发", "允许受控突发", "不能限制平均速率", "不需要令牌"], "B", "令牌积累后可突发；漏桶输出更恒定。"),
    ]
    for i, (q, opts, _, _) in enumerate(mcq, 1):
        story.append(P(f"{i}. {q}", styles["q"]))
        for j, o in enumerate(opts):
            story.append(P(f"{'ABCD'[j]}. {o}", styles["opt"]))

    story.append(P("第二部分　多项选择题（每题 3 分，共 4 题；少选得部分分）", styles["h1"]))
    multi = [
        ("IPv6 相对 IPv4 首部的简化包括",
         ["去除首部长度字段", "去除首部校验和", "分片字段移出基本首部", "取消跳数限制"],
         "ABC", "跳数限制保留（类 TTL）。校验和去掉以加速转发。"),
        ("ICMPv6 邻居发现相关消息包括",
         ["NS", "NA", "RS/RA", "TCP SYN"],
         "ABC", "TCP SYN 属传输层，不是 ICMPv6 ND。"),
        ("MPLS 的主要应用方向包括",
         ["流量工程", "VPN", "面向连接的服务质量", "替代 TCP 可靠传输"],
         "ABC", "MPLS 不替代传输层可靠机制。"),
        ("下列属于三层隧道 VPN 技术的有",
         ["GRE", "IPSec", "MPLS", "PPTP"],
         "ABC", "PPTP 课件归为二层隧道 VPN。"),
    ]
    for i, (q, opts, _, _) in enumerate(multi, 1):
        story.append(P(f"{i}. {q}", styles["q"]))
        for j, o in enumerate(opts):
            story.append(P(f"{'ABCD'[j]}. {o}", styles["opt"]))

    story.append(P("第三部分　判断题（每题 1 分，共 8 题；正确√错误×）", styles["h1"]))
    tf = [
        ("IPv6 地址压缩时，“::”可以在同一地址中出现多次。", "×", "只能出现一次，否则歧义。"),
        ("IPv6 扩展头通过“下一个首部”串联，且有规定顺序。", "√", "课件明确顺序要求。"),
        ("虚电路面向连接，因此一定能保证可靠无差错交付。", "×", "面向连接≠可靠；链路仍可能失效。"),
        ("MPLS 标签在全网全局唯一且永久有效。", "×", "标签仅在相邻 LSR 间有意义。"),
        ("VPN 依赖公共 Internet，通过隧道与加密实现逻辑专用。", "√", "核心定义。"),
        ("综合服务 IntServ 易于在超大型互联网上全面部署。", "×", "每流状态导致难以实现/扩展。"),
        ("流量工程两阶段常概括为：路径选择 + 流量分配。", "√", "课件明确。"),
        ("Segment List[0] 编码的是路径的第一段。", "×", "从最后一段开始编码，List[0] 为最后一段。"),
    ]
    for i, (q, _, _) in enumerate(tf, 1):
        story.append(P(f"{i}. {q}（　）", styles["q"]))

    story.append(P("第四部分　填空题（每空 1 分，共 10 空）", styles["h1"]))
    fill = [
        "IPv6 回环地址是 ________。",
        "IPv6 组播地址前缀为 ________。",
        "OSPFv3 使用路由器的 ________ 地址作为源地址与下一跳。",
        "IPv4/IPv6 主流过渡技术包括 ________ 技术与 ________ 技术。",
        "MPLS 入口操作是 ________，出口操作是 ________。",
        "漏桶算法以常量速率 ________ 将数据注入网络。",
        "SR 按数据平面可分为 ________ 与 ________。",
    ]
    for i, q in enumerate(fill, 1):
        story.append(P(f"{i}. {q}", styles["q"]))

    story.append(P("第五部分　简答题（每题 6 分，共 4 题）", styles["h1"]))
    short_q = [
        "简述 IPv6 基本首部相比 IPv4 做了哪些关键简化，以及这些简化如何有利于转发。",
        "比较虚电路服务与数据报服务在“连接建立、地址、路由、顺序、失效影响”上的差异。",
        "解释 FEC（转发等价类）为何重要，并举出课件中的两种 FEC 定义方式。",
        "说明漏桶与令牌桶在“平滑突发”方面的差异。",
    ]
    for i, q in enumerate(short_q, 1):
        story.append(P(f"{i}. {q}", styles["q"]))
        story.append(Spacer(1, 28))

    story.append(P("第六部分　计算/分析题（每题 8 分，共 2 题）", styles["h1"]))
    story.append(P(
        "1. 将 IPv6 地址 2001:0DB8:0000:0000:0000:FF00:0042:8329 按规则尽可能简化，并说明“::”使用约束。",
        styles["q"]))
    story.append(Spacer(1, 20))
    story.append(P(
        "2. 某 LSR 转发表含：入接口 0、入标记 3 → 出接口 1、出标记 1。"
        "若从接口 0 收到标记为 3 的分组，描述转发动作；若标记为 5 会怎样（概念层面）？",
        styles["q"]))
    story.append(Spacer(1, 20))

    story.append(P("第七部分　画图题（每题 10 分，共 3 题）", styles["h1"]))
    story.append(P(
        "1. 画出 IPv6 固定首部主要字段布局（标明版本、流量类型、流标签、载荷长度、下一个首部、跳数限制、源/目的地址）。",
        styles["q"]))
    story.append(P(
        "2. 画出 IPv6-in-IPv4 隧道示意：两片 IPv6 站点经 IPv4 云互联，标注封装发生位置与内外层地址关系（A→F 经 B-E 隧道）。",
        styles["q"]))
    story.append(P(
        "3. 画出 VPN 网关隧道封装：标出内部私有报文与外部公网报文，并注明加密/认证作用区间。",
        styles["q"]))
    story.append(Spacer(1, 8))
    story.append(P("（答题纸可另附；标准答图见后文“答案与解析”。）", styles["score"]))

    story.append(P("第八部分　论述题（每题 12 分，共 2 题）", styles["h1"]))
    story.append(P(
        "1. 结合课件，论述为何需要 IPv4/IPv6 过渡技术，比较隧道与翻译两类方案的适用点与主要困难，"
        "并说明封装导致的 MTU/分片问题应如何应对。",
        styles["q"]))
    story.append(P("评分要点提示：动机完整性、方案对比、MTU、案例加分。", styles["score"]))
    story.append(Spacer(1, 16))
    story.append(P(
        "2. 从“纯 IP / LDP / RSVP-TE / 经典 SDN”的局限出发，论述 Segment Routing（含 SRv6）如何兼顾路径规划、可扩展与可靠性；"
        "请解释 Segment 的本质与 SRH 关键字段。",
        styles["q"]))
    story.append(P("评分要点提示：背景痛点、SDN+SR 优势、SID/SRH、SR-MPLS vs SRv6。", styles["score"]))

    # ========== ANSWERS ==========
    story.append(PageBreak())
    story.append(P("答案与详细解析", styles["title"]))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#c53030")))

    story.append(P("一、单选答案", styles["h1"]))
    for i, (q, opts, ans, exp) in enumerate(mcq, 1):
        story.append(P(f"{i}. 【{ans}】 {exp}", styles["ans"]))

    story.append(P("二、多选答案", styles["h1"]))
    for i, (q, opts, ans, exp) in enumerate(multi, 1):
        story.append(P(f"{i}. 【{ans}】 {exp}", styles["ans"]))

    story.append(P("三、判断答案", styles["h1"]))
    for i, (q, ans, exp) in enumerate(tf, 1):
        story.append(P(f"{i}. 【{ans}】 {exp}", styles["ans"]))

    story.append(P("四、填空答案", styles["h1"]))
    fill_ans = [
        "::1/128（或 ::1）",
        "FF00::/8",
        "链路本地（link-local）",
        "隧道；翻译",
        "加标签；去标签",
        "r（字节/秒）",
        "SR-MPLS；SRv6",
    ]
    for i, a in enumerate(fill_ans, 1):
        story.append(P(f"{i}. {a}", styles["ans"]))

    story.append(P("五、简答参考答案", styles["h1"]))
    story.append(P(
        "1. 去掉首部长度（固定 40B）、首部校验和（依赖传输层伪头校验、加速转发）、"
        "基本首部分片字段（改扩展头）。选项/分片等移出基本头，查表转发更轻量。",
        styles["ans"]))
    story.append(P(
        "2. 虚电路：必须建连；短 VC 号；固定路由；按序；路由器失效使相关 VC 终止。"
        "数据报：无建连；完整地址；每包独立选路；可能乱序；失效可绕路但可能丢包。",
        styles["ans"]))
    story.append(P(
        "3. 不可能每包独立标签；同类处理归为 FEC 并共享标签。例子：同前缀目的、同 QoS、同 VPN、"
        "同 BGP 下一跳、特定组播组等。",
        styles["ans"]))
    story.append(P(
        "4. 漏桶：缓冲后以恒定 r 输出，强力平滑，满则丢。令牌桶：以 r 积令牌，允许在令牌充足时突发，"
        "更灵活地控制平均速率同时保留突发能力。",
        styles["ans"]))

    story.append(P("六、计算/分析参考答案", styles["h1"]))
    story.append(P(
        "1. 压缩前导 0 并把最长连续 0 段换为 ::：2001:DB8::FF00:42:8329。"
        "约束：:: 在同一地址中只能出现一次。",
        styles["ans"]))
    story.append(P(
        "2. 将分组从出接口 1 转出，并把标记替换为 1（标签交换）。"
        "若入标记 5 无匹配表项，则无法按 MPLS 转发（丢弃或按实现上送/例外处理）；"
        "强调标签仅在有映射时有效。",
        styles["ans"]))

    story.append(P("七、画图题标准答图", styles["h1"]))
    story.append(P("画图题 1：IPv6 首部布局", styles["h2"]))
    story.append(RLImage(str(figs["ipv6"]), width=16 * cm, height=5.1 * cm))
    story.append(P(
        "解析：必须体现固定 40 字节与各字段位宽；下一个首部可指向扩展头或上层协议。",
        styles["ans"]))

    story.append(P("画图题 2：IPv6-in-IPv4 隧道", styles["h2"]))
    story.append(RLImage(str(figs["tunnel"]), width=16 * cm, height=6.5 * cm))
    story.append(P(
        "解析：B→E 为隧道；外层 IPv4 src=B dst=E，内层 IPv6 仍为 A→F；出口 E 解封后交 IPv6 转发。"
        "注意封装增大会引发 MTU 问题。",
        styles["ans"]))

    story.append(P("画图题 3：VPN 隧道封装与安全区间", styles["h2"]))
    story.append(RLImage(str(figs["vpn"]), width=16 * cm, height=6.3 * cm))
    story.append(P(
        "解析：隧道定义在网关；公共路径上是外层公网地址；内部私有报文被加密认证；"
        "ISP 只需支持承载协议。",
        styles["ans"]))

    story.append(P("补充示意：虚电路标签交换 / MPLS 头 / 流量整形 / SR / SRv6 / IntServ-DiffServ", styles["h2"]))
    for key, caption in [
        ("vc", "虚电路换标签"),
        ("mpls", "MPLS 头"),
        ("shape", "漏桶 vs 令牌桶"),
        ("sr", "SR 源路由"),
        ("srv6", "SRH"),
        ("qos", "IntServ vs DiffServ"),
    ]:
        story.append(P(caption, styles["h3"]))
        story.append(RLImage(str(figs[key]), width=15.5 * cm, height=5.2 * cm if key != "srv6" else 6.5 * cm))

    story.append(P("八、论述题参考答案与评分要点", styles["h1"]))
    story.append(P("论述 1（隧道 vs 翻译）", styles["h2"]))
    story.append(P(
        "要点：①IPv4/IPv6 不兼容，迁移涉及用户/ISP/ICP/设备，需长期共存；"
        "②过渡要素：端到端透明、编址、路由可扩展、少状态；"
        "③隧道：同质网跨越异构中间域（如 6in4），优点是端系统可保持 IPv6 语义，难点是封装增长大、途中分片重组伤性能，应对=Path MTU + 源端提前分片；"
        "④翻译：字段/校验和/ICMP 类型码/应用层内嵌地址（FTP、DNS）困难；"
        "⑤案例：Google B4 集群内 IPv6、跨区 6in4、SDN TE。",
        styles["ans"]))
    story.append(P(
        "评分：动机 3 + 隧道/翻译对比 4 + MTU 对策 3 + 案例/条理 2（可浮动）。",
        styles["score"]))

    story.append(P("论述 2（SR / SRv6）", styles["h2"]))
    story.append(P(
        "要点：①IP 缺显式路径规划；LDP 缺规划；RSVP-TE 复杂且难 ECMP；分布式难全局最优；"
        "②经典 SDN 表项多、单点、故障更新重；SDN+SR 减表表项、集中+分布、收敛侧重头节点；"
        "③源节点压 Segment 列表，Segment=指令（到哪/怎么去）；SR-MPLS 与 SRv6；"
        "④SRv6：SRH（NH=43, RT=4），Segments Left，List 从末段编码；SID=Locator|Function|Args。",
        styles["ans"]))
    story.append(P(
        "评分：背景局限 3 + SDN+SR 优势 3 + 原理/SRH/SID 4 + 表达 2。",
        styles["score"]))

    # stats footer
    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    story.append(P(
        "题量统计：单选10 + 多选4 + 判断8 + 填空7题(10空) + 简答4 + 计算分析2 + 画图3 + 论述2 ＝ 40 题（填空按题计）。",
        styles["meta"]))
    return story, {
        "单选": 10, "多选": 4, "判断": 8, "填空": 7, "简答": 4,
        "计算分析": 2, "画图": 3, "论述": 2,
    }


def main():
    print("Generating figures...")
    figs = make_all_figures()
    styles = make_styles()

    print("Building 知识清单.pdf ...")
    kn_path = OUT_DIR / "知识清单.pdf"
    doc = SimpleDocTemplate(
        str(kn_path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title="网络层增强技术-知识清单",
    )
    kn_story = build_knowledge(styles, figs)
    doc.build(kn_story)

    print("Building 测试题_含答案.pdf ...")
    ex_path = OUT_DIR / "测试题_含答案.pdf"
    doc2 = SimpleDocTemplate(
        str(ex_path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title="网络层增强技术-测试题含答案",
    )
    ex_story, stats = build_exam(styles, figs)
    doc2.build(ex_story)

    total_q = sum(stats.values())
    print("DONE")
    print(f"KNOWLEDGE_ITEMS={len(KNOWLEDGE_ITEMS)}")
    print(f"QUESTIONS_TOTAL={total_q}")
    print(f"STATS={stats}")
    print(f"PDF1={kn_path}")
    print(f"PDF2={ex_path}")
    print(f"SIZE1={kn_path.stat().st_size}")
    print(f"SIZE2={ex_path.stat().st_size}")


if __name__ == "__main__":
    main()
