# -*- coding: utf-8 -*-
"""Generate 知识清单.pdf and 测试题_含答案.pdf for SDN lecture."""
from __future__ import annotations

import os
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, ListFlowable, ListItem, HRFlowable,
)

OUT_DIR = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\15_第四讲_软件定义网络")
FIG_DIR = OUT_DIR / "_figs"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.isfile(p)), None)
if not FONT_PATH:
    raise SystemExit("No Chinese font found")
FONT_NAME = "CN"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH, subfontIndex=0))

# matplotlib Chinese
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

C_PRIMARY = HexColor("#1a365d")
C_ACCENT = HexColor("#2b6cb0")
C_LIGHT = HexColor("#ebf8ff")
C_WARN = HexColor("#c05621")
C_OK = HexColor("#276749")
C_GRAY = HexColor("#4a5568")


def styles():
    ss = getSampleStyleSheet()
    s = {}
    s["title"] = ParagraphStyle(
        "title", fontName=FONT_NAME, fontSize=20, leading=28,
        alignment=TA_CENTER, textColor=C_PRIMARY, spaceAfter=8,
    )
    s["subtitle"] = ParagraphStyle(
        "subtitle", fontName=FONT_NAME, fontSize=11, leading=16,
        alignment=TA_CENTER, textColor=C_GRAY, spaceAfter=16,
    )
    s["h1"] = ParagraphStyle(
        "h1", fontName=FONT_NAME, fontSize=14, leading=22,
        textColor=C_PRIMARY, spaceBefore=14, spaceAfter=6,
        borderPadding=3,
    )
    s["h2"] = ParagraphStyle(
        "h2", fontName=FONT_NAME, fontSize=12, leading=18,
        textColor=C_ACCENT, spaceBefore=10, spaceAfter=4,
    )
    s["body"] = ParagraphStyle(
        "body", fontName=FONT_NAME, fontSize=10, leading=16,
        alignment=TA_JUSTIFY, textColor=black, spaceAfter=3,
    )
    s["bullet"] = ParagraphStyle(
        "bullet", fontName=FONT_NAME, fontSize=10, leading=15,
        leftIndent=12, spaceAfter=2,
    )
    s["item"] = ParagraphStyle(
        "item", fontName=FONT_NAME, fontSize=10, leading=15,
        leftIndent=8, spaceAfter=2,
    )
    s["q"] = ParagraphStyle(
        "q", fontName=FONT_NAME, fontSize=10.5, leading=16,
        textColor=black, spaceBefore=8, spaceAfter=4,
    )
    s["opt"] = ParagraphStyle(
        "opt", fontName=FONT_NAME, fontSize=10, leading=15,
        leftIndent=16, spaceAfter=1,
    )
    s["ans"] = ParagraphStyle(
        "ans", fontName=FONT_NAME, fontSize=10, leading=15,
        textColor=C_OK, spaceBefore=2, spaceAfter=2,
    )
    s["explain"] = ParagraphStyle(
        "explain", fontName=FONT_NAME, fontSize=9.5, leading=14.5,
        textColor=C_GRAY, leftIndent=6, spaceAfter=4,
    )
    s["meta"] = ParagraphStyle(
        "meta", fontName=FONT_NAME, fontSize=9, leading=13,
        textColor=C_GRAY, alignment=TA_CENTER,
    )
    s["small"] = ParagraphStyle(
        "small", fontName=FONT_NAME, fontSize=9, leading=13,
        textColor=C_GRAY,
    )
    return s


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=C_ACCENT, spaceBefore=4, spaceAfter=6)


def save_fig(fig, name, dpi=140):
    path = FIG_DIR / name
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return str(path)


# ===================== FIGURES =====================

def fig_traditional_vs_sdn():
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6))
    # Traditional
    ax = axes[0]
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
    ax.set_title("传统网络：每跳自带控制平面", fontsize=11, pad=8)
    for i, (x, y) in enumerate([(1.5, 4), (5, 6), (5, 2), (8.5, 4)]):
        ax.add_patch(FancyBboxPatch((x-0.9, y-1.1), 1.8, 2.2, boxstyle="round,pad=0.05",
                                    facecolor="#fed7d7", edgecolor="#c53030", lw=1.2))
        ax.text(x, y+0.55, "控制平面", ha="center", fontsize=8, color="#742a2a")
        ax.text(x, y-0.15, f"R{i+1}", ha="center", fontsize=9, fontweight="bold")
        ax.text(x, y-0.65, "数据平面", ha="center", fontsize=8, color="#742a2a")
    ax.annotate("", xy=(4.1, 5.5), xytext=(2.4, 4.5),
                arrowprops=dict(arrowstyle="<->", color="#718096"))
    ax.annotate("", xy=(4.1, 2.5), xytext=(2.4, 3.5),
                arrowprops=dict(arrowstyle="<->", color="#718096"))
    ax.annotate("", xy=(7.6, 4.5), xytext=(5.9, 5.5),
                arrowprops=dict(arrowstyle="<->", color="#718096"))
    ax.annotate("", xy=(7.6, 3.5), xytext=(5.9, 2.5),
                arrowprops=dict(arrowstyle="<->", color="#718096"))
    ax.text(5, 0.4, "分布式路由协议相互协商", ha="center", fontsize=8, color="#4a5568")

    # SDN
    ax = axes[1]
    ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
    ax.set_title("SDN：中心化控制器 + 轻量 CA", fontsize=11, pad=8)
    ax.add_patch(FancyBboxPatch((2.5, 6.2), 5, 1.3, boxstyle="round,pad=0.05",
                                facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.4))
    ax.text(5, 6.85, "Remote Controller（逻辑中心）", ha="center", fontsize=9, fontweight="bold")
    for i, x in enumerate([1.5, 3.5, 5.5, 7.5, 9.0]):
        ax.add_patch(FancyBboxPatch((x-0.7, 1.5), 1.4, 2.4, boxstyle="round,pad=0.04",
                                    facecolor="#c6f6d5", edgecolor="#276749", lw=1.1))
        ax.text(x, 3.3, "CA", ha="center", fontsize=8, color="#22543d")
        ax.text(x, 2.5, f"SW{i+1}", ha="center", fontsize=8, fontweight="bold")
        ax.text(x, 1.85, "数据平面", ha="center", fontsize=7)
        ax.annotate("", xy=(x, 3.9), xytext=(5, 6.2),
                    arrowprops=dict(arrowstyle="-", color="#2b6cb0", lw=0.9))
    ax.text(5, 0.4, "南向协议（如 OpenFlow）下发流表", ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    return save_fig(fig, "trad_vs_sdn.png")


def fig_sdn_three_layers():
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.axis("off")
    ax.set_title("SDN 三层架构", fontsize=12, pad=6)
    # apps
    colors_app = ["#faf089", "#faf089", "#faf089"]
    labels_app = ["routing", "access control", "load balance"]
    for i, (lab, c) in enumerate(zip(labels_app, colors_app)):
        ax.add_patch(FancyBboxPatch((1.5+i*3.2, 6.2), 2.8, 1.2, boxstyle="round,pad=0.05",
                                    facecolor=c, edgecolor="#975a16", lw=1.1))
        ax.text(2.9+i*3.2, 6.8, lab, ha="center", fontsize=9)
    ax.text(6, 7.7, "网络控制应用（北向接口之上）", ha="center", fontsize=9, color="#744210")
    # northbound
    ax.annotate("", xy=(6, 5.5), xytext=(6, 6.2),
                arrowprops=dict(arrowstyle="<->", color="#805ad5", lw=1.5))
    ax.text(8.3, 5.75, "northbound API", fontsize=8, color="#553c9a")
    # controller
    ax.add_patch(FancyBboxPatch((2, 4.0), 8, 1.5, boxstyle="round,pad=0.06",
                                facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.4))
    ax.text(6, 4.75, "SDN Controller（网络操作系统）\n维护全网状态 · 可分布式集群",
            ha="center", va="center", fontsize=9)
    # southbound
    ax.annotate("", xy=(6, 2.6), xytext=(6, 4.0),
                arrowprops=dict(arrowstyle="<->", color="#dd6b20", lw=1.5))
    ax.text(8.3, 3.2, "southbound API\n(OpenFlow等)", fontsize=8, color="#9c4221")
    # switches
    for i, x in enumerate([1.8, 4.2, 6.6, 9.0]):
        ax.add_patch(FancyBboxPatch((x-0.85, 0.6), 1.7, 1.8, boxstyle="round,pad=0.04",
                                    facecolor="#c6f6d5", edgecolor="#276749", lw=1.1))
        ax.text(x, 1.7, f"SW{i+1}", ha="center", fontsize=9, fontweight="bold")
        ax.text(x, 1.05, "流表转发", ha="center", fontsize=7)
    ax.text(6, 0.2, "数据平面：SDN 交换机（可多厂商）", ha="center", fontsize=9, color="#22543d")
    fig.tight_layout()
    return save_fig(fig, "sdn_layers.png")


def fig_openflow_match():
    fig, ax = plt.subplots(figsize=(9.5, 2.8))
    ax.set_xlim(0, 20); ax.set_ylim(0, 6); ax.axis("off")
    ax.set_title("OpenFlow 流表项：匹配域 + 动作 + 统计 + 优先级", fontsize=11)
    fields = [
        ("Port", 0.3), ("MAC\nsrc", 1.5), ("MAC\ndst", 2.7), ("Eth\ntype", 3.9),
        ("VLAN", 5.1), ("IP\nSrc", 6.3), ("IP\nDst", 7.5), ("IP\nProt", 8.7),
        ("TCP\nsport", 9.9), ("TCP\ndport", 11.1),
    ]
    for lab, x in fields:
        ax.add_patch(Rectangle((x, 3.2), 1.1, 1.8, facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1))
        ax.text(x+0.55, 4.1, lab, ha="center", va="center", fontsize=7)
    ax.text(6, 5.3, "Rule / 匹配域（链路层→网络层→传输层）", ha="center", fontsize=8, color="#2b6cb0")
    ax.add_patch(Rectangle((12.8, 3.2), 2.4, 1.8, facecolor="#fefcbf", edgecolor="#975a16", lw=1))
    ax.text(14, 4.1, "Action\n转发/丢弃/\n送控制器/改字段", ha="center", va="center", fontsize=7)
    ax.add_patch(Rectangle((15.5, 3.2), 2.0, 1.8, facecolor="#c6f6d5", edgecolor="#276749", lw=1))
    ax.text(16.5, 4.1, "Stats\n包/字节计数", ha="center", va="center", fontsize=7)
    ax.add_patch(Rectangle((17.8, 3.2), 1.6, 1.8, facecolor="#fed7d7", edgecolor="#c53030", lw=1))
    ax.text(18.6, 4.1, "Priority", ha="center", va="center", fontsize=8)
    ax.text(10, 1.8, "示例：src=1.2.*.*, dest=3.4.5.* → drop    |    dest=3.4.*.* → forward(2)    |    src=10.1.2.3 → controller",
            ha="center", fontsize=8, color="#4a5568")
    ax.text(10, 0.7, "同一报文多条匹配时按 Priority 选择；* 为通配符", ha="center", fontsize=8)
    fig.tight_layout()
    return save_fig(fig, "of_match.png")


def fig_openflow_topo_example():
    """Slide 26 style topology with path S3->S1->S2."""
    fig, ax = plt.subplots(figsize=(8.8, 4.5))
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
    ax.set_title("OpenFlow 路径编排示例：h5/h6 → h3/h4 经 S3→S1→S2", fontsize=11)

    # switches
    sw = {"s1": (6, 5.5), "s2": (9.5, 5.5), "s3": (2.5, 5.5)}
    for name, (x, y) in sw.items():
        ax.add_patch(FancyBboxPatch((x-0.7, y-0.55), 1.4, 1.1, boxstyle="round,pad=0.04",
                                    facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.3))
        ax.text(x, y, name, ha="center", va="center", fontsize=10, fontweight="bold")

    # links between switches (highlighted path)
    ax.plot([3.2, 5.3], [5.5, 5.5], color="#e53e3e", lw=2.5)
    ax.plot([6.7, 8.8], [5.5, 5.5], color="#e53e3e", lw=2.5)
    ax.text(4.5, 5.9, "指定路径", ha="center", fontsize=8, color="#c53030")

    # hosts
    hosts = {
        "h1\n10.1.0.1": (5.2, 7.8), "h2\n10.1.0.2": (6.8, 7.8),
        "h3\n10.2.0.3": (8.7, 3.0), "h4\n10.2.0.4": (10.3, 3.0),
        "h5\n10.3.0.5": (1.5, 3.0), "h6\n10.3.0.6": (3.5, 3.0),
    }
    for lab, (x, y) in hosts.items():
        ax.add_patch(Circle((x, y), 0.55, facecolor="#c6f6d5", edgecolor="#276749", lw=1))
        ax.text(x, y, lab, ha="center", va="center", fontsize=6.5)

    ax.plot([5.2, 6], [7.25, 6.05], color="#718096", lw=1)
    ax.plot([6.8, 6], [7.25, 6.05], color="#718096", lw=1)
    ax.plot([1.5, 2.5], [3.55, 4.95], color="#718096", lw=1)
    ax.plot([3.5, 2.5], [3.55, 4.95], color="#718096", lw=1)
    ax.plot([8.7, 9.5], [3.55, 4.95], color="#718096", lw=1)
    ax.plot([10.3, 9.5], [3.55, 4.95], color="#718096", lw=1)

    # controller
    ax.add_patch(FancyBboxPatch((4.5, 0.4), 3, 0.9, boxstyle="round,pad=0.04",
                                facecolor="#faf089", edgecolor="#975a16", lw=1.1))
    ax.text(6, 0.85, "controller", ha="center", fontsize=9)
    ax.annotate("", xy=(6, 4.95), xytext=(6, 1.3),
                arrowprops=dict(arrowstyle="-", color="#975a16", ls="--", lw=1))

    ax.text(6, 2.2,
            "s3: IP Src=10.3.*.* Dst=10.2.*.* → fwd(与s1相连端口)\n"
            "s1: 按入端口与目的区分 → fwd 至 s2\n"
            "s2: 按目的主机 → fwd(3) 或 fwd(4)  —— OSPF 做不到这种显式路径编排",
            ha="center", fontsize=7.5, color="#4a5568",
            bbox=dict(boxstyle="round", facecolor="#edf2f7", edgecolor="#a0aec0", pad=0.4))
    fig.tight_layout()
    return save_fig(fig, "of_topo.png")


def fig_link_failure_sequence():
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.set_xlim(0, 14); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("链路故障后的 SDN 控制闭环（课件整体例子）", fontsize=11)

    # switches
    for i, (x, y, n) in enumerate([(2, 2.5, "s1"), (5, 2.5, "s2"), (8, 2.5, "s3"), (11, 2.5, "s4")]):
        face = "#fed7d7" if n == "s1" else "#c6f6d5"
        ax.add_patch(FancyBboxPatch((x-0.7, y-0.45), 1.4, 0.9, boxstyle="round,pad=0.03",
                                    facecolor=face, edgecolor="#2d3748", lw=1))
        ax.text(x, y, n, ha="center", va="center", fontsize=9, fontweight="bold")
    ax.plot([2.7, 4.3], [2.5, 2.5], "k-", lw=1)
    ax.plot([5.7, 7.3], [2.5, 2.5], color="#e53e3e", lw=2.5, linestyle="--")
    ax.text(6.5, 1.9, "故障", ha="center", fontsize=8, color="#c53030")
    ax.plot([8.7, 10.3], [2.5, 2.5], "k-", lw=1)

    # controller stack
    ax.add_patch(FancyBboxPatch((3.5, 6.8), 7, 2.4, boxstyle="round,pad=0.05",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.3))
    ax.text(7, 8.7, "SDN 控制器", ha="center", fontsize=10, fontweight="bold")
    ax.text(5.2, 7.9, "分布式状态库\n链路/交换机/主机/统计/流表", ha="center", fontsize=7)
    ax.text(8.8, 7.9, "接口模块\nnetwork graph / intent\nRESTful API", ha="center", fontsize=7)

    ax.add_patch(FancyBboxPatch((5.5, 5.2), 3, 1.0, boxstyle="round,pad=0.04",
                                facecolor="#faf089", edgecolor="#975a16", lw=1))
    ax.text(7, 5.7, "Dijkstra 路由应用", ha="center", fontsize=8)

    steps = [
        (1, "s1 以「端口状态」上报故障"),
        (2, "控制器更新链路状态数据库"),
        (3, "北向监听回调路由应用"),
        (4, "Dijkstra 重算路径"),
        (5, "生成新流表项"),
        (6, "OpenFlow「修改状态」安装流表"),
    ]
    for i, (n, t) in enumerate(steps):
        y = 4.3 - i * 0.35
        # place as two columns
    ax.text(0.3, 9.2, "①端口状态 → ②更新库 → ③回调应用 → ④重算 → ⑤写流表库 → ⑥修改状态下发",
            fontsize=8, color="#2d3748",
            bbox=dict(boxstyle="round", facecolor="#fff5f5", edgecolor="#fc8181"))
    for i, (n, t) in enumerate(steps):
        col = i // 3
        row = i % 3
        ax.text(0.4 + col * 7, 4.5 - row * 0.55, f"{n}. {t}", fontsize=8.5)
    fig.tight_layout()
    return save_fig(fig, "failure_seq.png")


def fig_traffic_engineering():
    """Traffic engineering graph from slides 7-10."""
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.set_xlim(-0.5, 6.5); ax.set_ylim(-0.5, 4.5); ax.axis("off")
    ax.set_title("流量工程示意：多最短路交汇易拥塞", fontsize=11)
    pos = {
        "u": (0.5, 2), "v": (2, 3.5), "w": (3.5, 3.5),
        "x": (2, 0.5), "y": (3.5, 0.5), "z": (5.5, 2),
    }
    edges = [
        ("u", "v", "2"), ("u", "x", "1"), ("v", "w", "3"), ("x", "y", "1"),
        ("v", "x", "1"), ("w", "y", "2"), ("w", "z", "5"), ("y", "z", "5"),
        ("u", "w", "2"), ("x", "w", "3"),
    ]
    for a, b, c in edges:
        x1, y1 = pos[a]; x2, y2 = pos[b]
        ax.plot([x1, x2], [y1, y2], color="#a0aec0", lw=1.5, zorder=1)
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.12, c, fontsize=8, color="#4a5568")
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.28, facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.2, zorder=2))
        ax.text(x, y, n, ha="center", va="center", fontsize=10, fontweight="bold", zorder=3)
    ax.text(3, -0.2, "基于最短路：对单路由器局部最优，未必全局最优；多最短路交汇易拥塞",
            ha="center", fontsize=8, color="#c05621")
    fig.tight_layout()
    return save_fig(fig, "te_graph.png")


# ===================== KNOWLEDGE PDF =====================

KNOWLEDGE_STATS = {"sections": 0, "items": 0}


def add_items(story, s, items):
    for it in items:
        story.append(P(f"• {it}", s["item"]))
        KNOWLEDGE_STATS["items"] += 1


def build_knowledge():
    s = styles()
    story = []
    story.append(P("计算机网络 · 知识清单", s["title"]))
    story.append(P("第四讲（4）软件定义网络 SDN", s["subtitle"]))
    story.append(P("依据课件：网络层（4）软件定义网络 · 黄群 · 2026年秋 · 教材对应 4.4、5.5", s["meta"]))
    story.append(Spacer(1, 4))
    story.append(hr())

    # 1
    KNOWLEDGE_STATS["sections"] += 1
    story.append(P("一、SDN 思想：为何要重新思考网络层", s["h1"]))
    story.append(P("1.1 传统 Internet 网络层回顾", s["h2"]))
    add_items(story, s, [
        "每个路由器运行路由算法模块，互相协作完成主机到主机路径计算。",
        "数据平面：根据报文头部查转发表，高速转发。",
        "控制平面：分布式运行在各路由器上（与数据平面同设备）。",
        "转发靠 IP；路由靠通用协议（OSPF、BGP）或厂商专有协议；管理接口多为厂商专有。",
        "网络层还包含防火墙、NAT、负载均衡等大量专用设备。",
    ])
    story.append(P("1.2 传统数据平面缺陷（封闭系统）", s["h2"]))
    add_items(story, s, [
        "数据平面硬件、操作系统、网络应用三者紧耦合，形成封闭系统。",
        "设备间不兼容，配置与管理困难。",
        "不可编程，难以实现高效、按需的数据传输。",
        "三特征：（1）固定硬件功能；（2）专有接口；（3）专有处理器/OS/应用。",
        "类比：从封闭专用计算设备 → 开放接口的通用 PC（硬件开放 + OS 多样 + 应用繁荣）。",
    ])
    story.append(P("1.3 传统控制平面缺陷：路由计算", s["h2"]))
    add_items(story, s, [
        "路由器以“接力棒”方式向邻居传播消息，效率低。",
        "距离向量（DV）：收敛慢，可能无穷计数。",
        "链路状态（LS）：链路信息传播耗时长。",
        "设备数量持续增加；划分 AS/区域不能从根本上解决。",
    ])
    story.append(P("1.4 传统控制平面缺陷：流量工程", s["h2"]))
    add_items(story, s, [
        "流量工程：根据流量预测规划传输路径，提高带宽利用率、避免拥塞；常需线性规划、网络流算法。",
        "基于最短路的路由：对单路由器局部最优，未必全局最优；多最短路交汇处易拥塞。",
        "问题1：让 u→z 走 uvwz、x→z 走 xwyz——调链路代价不一定可行；新 TE 方法需源-目标流量矩阵，传统分布式架构实现难、代价大。",
        "问题2：让 u→z 流量在 uvwz 与 uxyz 间分流——传统最短路无法得到。",
        "问题3：让路由器 w 区别对待不同组流量——仅基于目的地址转发无法区分。",
    ])
    p1 = fig_traffic_engineering()
    story.append(Image(p1, width=14*cm, height=7.8*cm))
    story.append(P("图：课件中流量工程拓扑示意（链路旁为代价）", s["small"]))

    story.append(P("1.5 SDN 技术要点与优势", s["h2"]))
    add_items(story, s, [
        "要点1：基于流表（flow table）的通用转发（如 OpenFlow 接口）。",
        "要点2：控制平面与数据平面分离。",
        "要点3：中心化控制平面（逻辑中心，物理上可为服务器集群）。",
        "要点4：应用程序可编程开发（routing / access control / load balance …）。",
        "每台路由器仅保留轻量级控制代理 CA，与远程控制器交互，无需复杂本地计算。",
        "优势：数据平面开放可编程；中心化带来全局视角、更快链路状态传播/收敛、支持全局更优流量工程、减少单路由器故障导致的配置错误、网络编程更容易。",
        "约 2005 年起重新思考网络层体系架构。",
    ])
    p2 = fig_traditional_vs_sdn()
    story.append(Image(p2, width=16*cm, height=6.3*cm))

    # 2
    KNOWLEDGE_STATS["sections"] += 1
    story.append(P("二、SDN 总体架构与历史现状", s["h1"]))
    story.append(P("2.1 三层结构", s["h2"]))
    add_items(story, s, [
        "数据平面：简单高性能 SDN 交换机；流表“匹配-动作”；流表由控制器计算并安装；经开放协议（OpenFlow）与控制器交互；可多厂商。",
        "控制平面 / SDN 控制器（网络操作系统）：维护全网状态；南向 API 连交换机；北向 API 服务上层应用；常以分布式系统实现（性能、扩展、容错）；可与交换机异厂商。",
        "网络应用：基于北向接口实现路由、准入、负载均衡等；可由第三方开发，不限于设备厂商。",
    ])
    p3 = fig_sdn_three_layers()
    story.append(Image(p3, width=15*cm, height=7.4*cm))
    story.append(P("2.2 历史与现状", s["h2"]))
    add_items(story, s, [
        "早期：多种网络可编程尝试；2006–2007 斯坦福 Ethane（中心控制器做安全控制）与校园流量管理；2008 OpenFlow；2014 P4。",
        "SDN 更像思想/理念，而非单一技术。",
        "数据平面技术：OpenFlow、P4、Open vSwitch；控制平面：OpenDaylight、OpenStack、NFV 等。",
        "狭义 SDN：OpenFlow；广义 SDN：一切控制与转发分离、可对数据平面编程的技术。",
        "挑战：高校与 ONF 市场/工程影响力有限；牵涉利益，传统厂商抵触。",
        "实际案例：Google B4（全球数据中心流量工程，SIGCOMM 2013）。",
    ])

    # 3
    KNOWLEDGE_STATS["sections"] += 1
    story.append(P("三、SDN 数据平面：流表、OpenFlow、P4", s["h1"]))
    story.append(P("3.1 流表与通用转发", s["h2"]))
    add_items(story, s, [
        "每台交换机维护流表，由控制器写入。",
        "流表项通常含：头部（匹配）、计数器（统计）、动作（匹配后操作）；形式可任意。",
        "Flow：由报文头部若干字段定义；字段值相同的报文组成一条流。",
    ])
    story.append(P("3.2 OpenFlow 流表", s["h2"]))
    add_items(story, s, [
        "目前最流行的流表结构；最早的 SDN 技术之一。",
        "流表项四部分：模式（匹配值）、动作、优先级、计数器（报文数/字节数）。",
        "动作包括：转发、修改、丢弃、送往控制器等。",
        "匹配域覆盖交换机端口、MAC、Ethertype、VLAN、IP、IP协议、TCP 端口等（链路/网络/传输层）。",
        "通配符 * 可匹配任意；多匹配时按优先级。",
        "课件例子：src=1.2.*.*, dest=3.4.5.* → drop；dest=3.4.*.* → forward(2)；src=10.1.2.3 → send to controller。",
    ])
    p4 = fig_openflow_match()
    story.append(Image(p4, width=16*cm, height=4.7*cm))
    story.append(P("3.3 OpenFlow 抽象统一多种设备", s["h2"]))
    add_items(story, s, [
        "路由器：匹配最长目的 IP 前缀 → 转发端口。",
        "链路层交换机：匹配目的 MAC → 转发或泛洪。",
        "防火墙：匹配特定 IP/端口 → 允许或丢弃。",
        "NAT：匹配 IP+端口 → 改字段并转发。",
        "“匹配-动作”可统一实现上述功能；基于开放设备实现多种网络功能又称网络功能虚拟化（NFV）。",
        "配置例：目的 IP 51.6.0.8 → port6；TCP dport=22 → drop（禁 SSH）；目的 MAC 22:A7:23:11:E1:02 → port3。",
    ])
    story.append(P("3.4 路径编排例子（OSPF 做不到）", s["h2"]))
    add_items(story, s, [
        "主机 h5/h6（10.3.*）发往 h3/h4（10.2.*），显式路径 S3→S1→S2。",
        "在各交换机安装带入端口、源/目的 IP 的匹配与转发动作即可。",
        "传统 OSPF 等最短路协议无法完成这种显式、跨设备一致的路径编排。",
    ])
    p5 = fig_openflow_topo_example()
    story.append(Image(p5, width=15.5*cm, height=8*cm))
    story.append(P("3.5 Open vSwitch 与 P4", s["h2"]))
    add_items(story, s, [
        "Open vSwitch：支持 OpenFlow 的软件交换机；易迭代；多用于云计算/虚拟化。",
        "OVS 内部：转发在内核态；与控制器交互在用户态。",
        "OpenFlow 局限：匹配字段与动作固定；不支持有状态处理（如按时间窗口限速）。",
        "P4：协议无关的更一般网络编程——可编程解析器（自定义字段）、Match-Action 流水线、可编程重组器；支持常见运算与内存访问。",
    ])

    # 4
    KNOWLEDGE_STATS["sections"] += 1
    story.append(P("四、SDN 控制平面：架构、OpenFlow 协议、控制器", s["h1"]))
    story.append(P("4.1 控制器内部模块", s["h2"]))
    add_items(story, s, [
        "分布式数据库：管理全网分布式状态（链路、交换机、主机、统计、流表等）。",
        "通信模块：与交换机交互（OpenFlow、SNMP 等）。",
        "接口模块：提供网络抽象（network graph、intent、RESTful API 等）给上层应用。",
    ])
    story.append(P("4.2 OpenFlow 协议消息", s["h2"]))
    add_items(story, s, [
        "用于控制器与 OpenFlow 交换机交互；基于 TCP；可选加密。",
        "两类方向：控制器→交换机；交换机→控制器。",
        "控制器→交换机：读状态；配置；修改状态（增删改流表项）；Packet-out（经交换机某口注入流量）。",
        "交换机→控制器：流删除（控制器触发或超时）；端口状态（状态/统计上报）；Packet-in（常因匹配失败上送）。",
    ])
    story.append(P("4.3 链路故障闭环例子（6 步）", s["h2"]))
    add_items(story, s, [
        "① 交换机以端口状态消息通知控制器链路故障。",
        "② 控制器更新数据库中的链路状态。",
        "③ 已注册监听的 Dijkstra 路由应用被回调。",
        "④ 应用读取链路/拓扑数据，重算路径。",
        "⑤ 新路径写入流表数据库，生成流表项。",
        "⑥ 控制器用 OpenFlow「修改状态」将流表安装到相关交换机。",
    ])
    p6 = fig_link_failure_sequence()
    story.append(Image(p6, width=15.5*cm, height=8.3*cm))
    story.append(P("4.4 控制器实例与挑战", s["h2"]))
    add_items(story, s, [
        "OpenDaylight (ODL)：基本网络服务（拓扑/转发/交换机/主机/统计管理等）+ SAL（Service Abstraction Layer）互联内部/外部应用与组件；南向可 OpenFlow/SNMP/OVSDB；北向 REST；应用可内嵌或外置。",
        "ONOS：应用独立在控制器外；分布式核心（可靠性、功能、故障恢复）；Intent 框架——声明“要实现什么”由框架落地，而非传统 API 的“怎么做”；北向抽象含 intent/统计/设备/主机/链路/路径/流规则/拓扑等。",
        "控制器挑战：更强性能/可靠性/安全性；超低时延；跨 AS、ISP 的管理控制。",
    ])

    # 5
    KNOWLEDGE_STATS["sections"] += 1
    story.append(P("五、易混点与记忆要点", s["h1"]))
    add_items(story, s, [
        "分离 ≠ 无控制：数据平面仍有 CA，复杂决策上移到控制器。",
        "逻辑中心 ≠ 单点物理机：控制器可为集群，追求扩展与容错。",
        "南向 vs 北向：南向管交换机（OpenFlow）；北向服务应用（REST/Intent 等）。",
        "狭义 SDN（OpenFlow）⊂ 广义 SDN（控制转发分离 + 可编程数据平面，含 P4 等）。",
        "OpenFlow 固定匹配/动作；P4 可编程解析与流水线，可做有状态处理。",
        "流表“匹配-动作”统一路由器/交换机/防火墙/NAT → 通向 NFV。",
        "流量工程三类难题（指定路径、多路径分流、按流区分）凸显中心化全局视角的价值。",
        "小结三条：思想（分离+中心化）；数据平面（OpenFlow/P4）；控制平面（架构+协议）。",
        "延申：The road to SDN（CCR 2014）；P4 论文（CCR 2014）。",
    ])

    story.append(Spacer(1, 10))
    story.append(hr())
    story.append(P(
        f"本清单共 {KNOWLEDGE_STATS['sections']} 大节，约 {KNOWLEDGE_STATS['items']} 条知识点（含图示说明）。",
        s["meta"],
    ))

    out = OUT_DIR / "知识清单.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=1.6*cm, rightMargin=1.6*cm,
        topMargin=1.4*cm, bottomMargin=1.4*cm,
        title="知识清单-软件定义网络",
    )
    doc.build(story)
    return out


# ===================== QUIZ PDF =====================

QUIZ_STATS = {
    "单选": 0, "多选": 0, "判断": 0, "填空": 0,
    "简答": 0, "计算/分析": 0, "画图": 0, "论述": 0,
}


def build_quiz():
    s = styles()
    story = []
    answers = []  # deferred answer section pieces

    story.append(P("计算机网络 · 测试题（含答案与详解）", s["title"]))
    story.append(P("第四讲（4）软件定义网络 SDN", s["subtitle"]))
    story.append(P("说明：先做题后翻答案。题型含简单与提高；画图题答案附真实插图。", s["meta"]))
    story.append(hr())

    def Q(typ, text):
        QUIZ_STATS[typ] += 1
        n = sum(QUIZ_STATS.values())
        story.append(P(f"【{typ}】第{n}题　{text}", s["q"]))
        return n

    def opts(*lines):
        for ln in lines:
            story.append(P(ln, s["opt"]))

    def ans_block(n, typ, ans, explain, img=None):
        answers.append(("q", n, typ, ans, explain, img))

    # ----- 单选 -----
    story.append(P("一、单项选择题", s["h1"]))
    n = Q("单选", "传统 Internet 网络层中，路由计算通常运行在何处？")
    opts("A. 仅远端集中式控制器", "B. 每个路由器本地的控制平面模块", "C. 仅终端主机操作系统", "D. 仅链路层交换机 ASIC")
    ans_block(n, "单选", "B",
              "课件回顾：每个路由器运行路由算法模块并协作完成路径计算；控制平面与数据平面同在路由器上。SDN 才把复杂控制上移到远程控制器。")

    n = Q("单选", "关于 SDN 中的控制器，下列说法正确的是：")
    opts("A. 必须是单台物理服务器，否则无法保证中心化",
         "B. 逻辑上是中心，物理上可由多台服务器组成集群",
         "C. 只能与同厂商交换机配合",
         "D. 不维护全网状态，只做报文转发")
    ans_block(n, "单选", "B",
              "课件明确：控制器是逻辑中心系统，实际上可能是多服务器集群；可与交换机异厂商；负责维护全网状态，而非数据平面转发。")

    n = Q("单选", "OpenFlow 流表项通常不包含下列哪一项？")
    opts("A. 模式（匹配值）", "B. 动作", "C. 完整路由协议邻接表", "D. 优先级与计数器")
    ans_block(n, "单选", "C",
              "OpenFlow 流表项四部分：模式、动作、优先级、计数器。路由邻接/协议状态属于控制平面，不作为流表项必备字段。")

    n = Q("单选", "控制器通过交换机某接口主动发送（注入）数据报，对应 OpenFlow 消息是：")
    opts("A. Packet-in", "B. Packet-out", "C. 流删除", "D. 端口状态")
    ans_block(n, "单选", "B",
              "控制器→交换机的 Packet-out 用于经某口发送数据报；Packet-in 是交换机→控制器上送报文。")

    n = Q("单选", "狭义 SDN 与广义 SDN 的划分中，狭义 SDN 主要指：")
    opts("A. 任意 NFV 方案", "B. OpenFlow", "C. 仅 Google B4", "D. 仅 P4 语言")
    ans_block(n, "单选", "B",
              "课件：狭义 SDN＝OpenFlow；广义 SDN＝控制与转发分离且可对数据平面编程的技术。")

    n = Q("单选", "OpenFlow 的主要局限之一是：")
    opts("A. 不能基于 TCP 传输", "B. 匹配字段与动作相对固定，且不支持有状态处理",
         "C. 无法丢弃报文", "D. 不能把报文送给控制器")
    ans_block(n, "单选", "B",
              "课件 Beyond OpenFlow：匹配字段、动作固定；不支持有状态处理（如按时段限速），故引出 P4。")

    # ----- 多选 -----
    story.append(P("二、多项选择题（至少两个正确）", s["h1"]))
    n = Q("多选", "SDN 的技术要点包括：")
    opts("A. 基于流表的通用转发", "B. 控制平面与数据平面分离",
         "C. 中心化控制平面", "D. 应用程序可编程开发")
    ans_block(n, "多选", "A、B、C、D",
              "课件 SDN 技术要点四条全部列出，全选。")

    n = Q("多选", "OpenFlow 匹配成功后，动作可以包括：")
    opts("A. 转发到端口", "B. 丢弃", "C. 封装并送往控制器", "D. 修改字段")
    ans_block(n, "多选", "A、B、C、D",
              "课件流表项动作：Forward、Encapsulate and forward to controller、Drop、Modify Fields、送处理流水线等。")

    n = Q("多选", "下列属于 SDN 数据平面相关技术/组件的是：")
    opts("A. OpenFlow", "B. P4", "C. Open vSwitch", "D. ONOS Intent Framework")
    ans_block(n, "多选", "A、B、C",
              "课件现状：数据平面 OpenFlow/P4/OVS；ONOS Intent 属控制平面北向抽象。")

    # ----- 判断 -----
    story.append(P("三、判断题（正确打√，错误打×并改错）", s["h1"]))
    n = Q("判断", "传统基于最短路的路由对单个路由器局部最优，因此一定全局最优。")
    ans_block(n, "判断", "×",
              "课件：局部最优未必全局最优；多最短路交汇易拥塞。流量工程需要全局视角。")

    n = Q("判断", "SDN 交换机上的流表由控制器计算并安装，交换机通过开放协议与控制器交互。")
    ans_block(n, "判断", "√",
              "与课件 SDN 数据平面描述一致。")

    n = Q("判断", "北向接口连接控制器与 SDN 交换机，南向接口连接控制器与网络应用。")
    ans_block(n, "判断", "×",
              "相反：南向（southbound）连交换机；北向（northbound）服务上层网络应用。")

    n = Q("判断", "ONOS 的 Intent 框架强调由应用规定“如何逐步实现”，而不是声明“需要什么功能”。")
    ans_block(n, "判断", "×",
              "课件：传统 API＝怎么实现；Intent＝需要实现某功能，由框架自动完成实现。")

    # ----- 填空 -----
    story.append(P("四、填空题", s["h1"]))
    n = Q("填空", "传统网络设备数据平面硬件、______ 和网络应用紧耦合，形成封闭系统。")
    ans_block(n, "填空", "操作系统", "课件“传统网络数据平面的缺陷”原文三点耦合。")

    n = Q("填空", "SDN 中每台路由器上维护轻量级 ______（CA）与远程控制器交互。")
    ans_block(n, "填空", "控制代理 / control agent", "课件回顾软件定义网络配图说明。")

    n = Q("填空", "OpenFlow 使用 ______ 传输消息，并可选择加密。")
    ans_block(n, "填空", "TCP", "课件 OpenFlow 协议页。")

    n = Q("填空", "交换机因匹配失败等原因将报文送给控制器，该消息称为 ______。")
    ans_block(n, "填空", "Packet-in", "课件：交换机→控制器消息。")

    n = Q("填空", "P4 全称与核心思想相关：Programming Protocol-Independent ______。")
    ans_block(n, "填空", "Packet Processors", "课件 P4 标题。")

    # ----- 简答 -----
    story.append(P("五、简答题", s["h1"]))
    n = Q("简答", "用三点概括传统控制平面在“流量工程”上的困境（结合课件问题1–3的思想）。")
    ans_block(n, "简答",
              "①指定非最短/差异化路径时，仅调链路代价不一定可行，且新 TE 需流量矩阵，分布式难实现；"
              "②多路径分流不是最短路算法天然结果；③仅按目的地址转发无法在中间节点按“流组”区别对待。",
              "评分要点：点出最短路局限、分布式实现代价、缺乏全局/细粒度流信息。不必默写节点名，思想正确即可。")

    n = Q("简答", "说明 OpenFlow“匹配-动作”如何分别抽象路由器、二层交换机、防火墙与 NAT。")
    ans_block(n, "简答",
              "路由器：最长目的 IP 前缀→转发端口；交换机：目的 MAC→转发/复制；防火墙：特定 IP/端口→允许/丢弃；"
              "NAT：IP+端口→改字段并转发。统一抽象通向 NFV。",
              "对照课件“OpenFlow 抽象能力”一页四行表格。")

    n = Q("简答", "简述 Open vSwitch 在云计算场景中“内核态/用户态”分工。")
    ans_block(n, "简答",
              "转发功能在内核态；与控制器交互在用户态。软件交换机易更新迭代，适合虚拟化场景。",
              "课件 Open vSwitch 页。")

    # ----- 分析 -----
    story.append(P("六、分析题", s["h1"]))
    n = Q("计算/分析",
          "给定 OpenFlow 规则（优先级自上而下递减）：\n"
          "(1) src=10.1.2.3, dest=*.*.*.* → send to controller\n"
          "(2) src=1.2.*.*, dest=3.4.5.* → drop\n"
          "(3) src=*.*.*.*, dest=3.4.*.* → forward(2)\n"
          "报文 A：src=1.2.9.9, dest=3.4.5.6；报文 B：src=10.1.2.3, dest=3.4.1.1；报文 C：src=8.8.8.8, dest=3.4.9.1。\n"
          "分别说明匹配结果与动作，并解释优先级作用。")
    ans_block(n, "计算/分析",
              "A：匹配(2)→drop（也匹配(3)，但(2)更具体/优先）。"
              "B：匹配(1)→controller（同时可能匹配(3)，优先(1)）。"
              "C：仅匹配(3)→forward(2)。"
              "优先级：多规则命中时选优先者；通配越宽通常优先级越低（课件示例排序）。",
              "考点：通配匹配 + 多命中时的优先级。实际系统以表项 Priority 字段为准。")

    n = Q("计算/分析",
          "要禁止所有 SSH（TCP 目的端口 22），并让目的 IP=51.6.0.8 的报文从 port6 离开。"
          "写出两条流表意图（匹配域关键字段 + 动作），并说明为何二者不冲突。")
    ans_block(n, "计算/分析",
              "规则1：IP_Dst=51.6.0.8（其余*）→ forward(port6)；"
              "规则2：TCP_dport=22（其余*）→ drop。"
              "若报文既是 51.6.0.8 又是 dport22，需靠优先级明确（例如安全策略优先 drop）。"
              "无端口22的 51.6.0.8 正常转发；非该 IP 的 SSH 被丢弃。",
              "对应课件配置例子两张表示意。")

    # ----- 画图 -----
    story.append(P("七、画图题", s["h1"]))
    n = Q("画图",
          "画出 SDN 与传统网络在控制/数据平面组织上的对比示意图："
          "传统侧体现每台路由器自带控制平面并与邻居交互；"
          "SDN 侧体现远程控制器、各交换机 CA、以及南向连接。")
    ans_block(n, "画图", "见答案区插图（传统 vs SDN）。",
              "评分要点：传统分布式控制；SDN 逻辑中心+CA；标明数据平面。",
              img=fig_traditional_vs_sdn())

    n = Q("画图",
          "根据课件，画出 SDN 三层：网络应用、控制器（含南北向 API 标注）、SDN 交换机，并注明北向/南向。")
    ans_block(n, "画图", "见答案区插图（三层架构）。",
              "评分要点：三层顺序正确；northbound/southbound 方向不颠倒。",
              img=fig_sdn_three_layers())

    n = Q("画图",
          "针对课件 OpenFlow 拓扑例子：标注 s1/s2/s3 与 h3–h6，用醒目线条标出 h5/h6→h3/h4 的指定路径 S3→S1→S2，"
          "并在图旁写出至少一条 s2 上按目的区分 forward(3)/forward(4) 的流表意图。")
    ans_block(n, "画图", "见答案区插图（路径编排）。",
              "评分要点：路径方向正确；流表体现入端口/IP 匹配与转发；点明 OSPF 难做显式编排。",
              img=fig_openflow_topo_example())

    n = Q("画图",
          "画出链路故障后控制器闭环的 6 步流程（可用交换机 s1–s4 + 控制器模块示意），"
          "标明“端口状态”“修改状态”等消息出现的步骤。")
    ans_block(n, "画图", "见答案区插图（故障闭环）。",
              "评分要点：①端口状态 ②更新库 ③回调 ④Dijkstra ⑤生成流表 ⑥修改状态下发，顺序不能乱。",
              img=fig_link_failure_sequence())

    # ----- 论述 -----
    story.append(P("八、论述题", s["h1"]))
    n = Q("论述",
          "有人说：“SDN 就是把路由器换成 OpenFlow 交换机。”请结合课件，从思想、数据平面、控制平面三方面评述该说法，"
          "并说明 OpenFlow 与 P4、狭义与广义 SDN 的关系。（建议 300–500 字）")
    ans_block(n, "论述",
              "【参考论述要点】\n"
              "1. 思想：SDN 核心是控制/数据分离 + 逻辑中心化控制 + 可编程，而不是简单换硬件品牌。"
              "OpenFlow 交换机只是实现通用“匹配-动作”数据平面的一种途径。\n"
              "2. 数据平面：流表由控制器安装；OpenFlow 提供固定匹配域/动作；P4 进一步协议无关可编程，弥补有状态处理等局限；"
              "OVS 等软件交换机服务云场景。狭义 SDN≈OpenFlow，广义 SDN 涵盖一切控制转发分离且可编程的技术。\n"
              "3. 控制平面：控制器作网络 OS，南向管设备、北向服务应用；ODL/ONOS 等提供状态库、抽象与 Intent；"
              "故障时端口状态→重算→修改状态下发，体现全局闭环。\n"
              "结论：把 SDN 等同于“换 OpenFlow 盒”窄化了理念；OpenFlow 是重要里程碑，但非 SDN 全部。",
              "评分建议：思想准确 30%；数据平面（含 OF/P4/狭义广义）30%；控制平面（南北向/闭环/控制器）30%；结构与表述 10%。")

    n = Q("论述",
          "从“流量工程的三个问题”出发，论述中心化控制平面为何更有利于全局路径优化与细粒度流管控，"
          "并指出控制器仍面临的主要挑战。")
    ans_block(n, "论述",
              "【参考要点】传统最短路局部最优、难指定差异路径、难分流、难按流组区分；中心化拥有全局拓扑与流量视图，"
              "可用 TE/线性规划等算路并统一下发流表，从而指定路径、多路径、细粒度匹配。"
              "挑战：控制器性能、可靠性、安全性、超低时延、跨 AS/ISP 管理等（课件）。"
              "可结合 Google B4 说明 TE 落地。",
              "评分：三个问题对应清楚；能连到流表可编程；挑战不少于两点。")

    # ----- 题目结束，答案区 -----
    story.append(PageBreak())
    story.append(P("参考答案与详细解析", s["title"]))
    story.append(P("（与前面题号一一对应）", s["meta"]))
    story.append(hr())

    for item in answers:
        _, n, typ, ans, explain, img = item
        story.append(P(f"第{n}题（{typ}）", s["h2"]))
        story.append(P(f"答案：{ans}", s["ans"]))
        story.append(P(f"解析：{explain}", s["explain"]))
        if img:
            # scale by type
            w = 15.5*cm
            story.append(Spacer(1, 4))
            story.append(Image(img, width=w, height=w * 0.52))
            story.append(Spacer(1, 6))

    story.append(Spacer(1, 8))
    story.append(hr())
    total = sum(QUIZ_STATS.values())
    parts = "、".join(f"{k}{v}题" for k, v in QUIZ_STATS.items() if v)
    story.append(P(f"题量统计：共 {total} 题（{parts}）。", s["meta"]))

    out = OUT_DIR / "测试题_含答案.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=1.6*cm, rightMargin=1.6*cm,
        topMargin=1.4*cm, bottomMargin=1.4*cm,
        title="测试题-软件定义网络",
    )
    doc.build(story)
    return out, total


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    k = build_knowledge()
    q, total = build_quiz()
    print("=== DONE ===")
    print(f"知识清单: {k}")
    print(f"知识章节: {KNOWLEDGE_STATS['sections']}")
    print(f"知识条目: {KNOWLEDGE_STATS['items']}")
    print(f"测试题: {q}")
    print(f"题量总计: {total}")
    print("题型:", dict(QUIZ_STATS))
    print(f"知识清单大小: {k.stat().st_size}")
    print(f"测试题大小: {q.stat().st_size}")


if __name__ == "__main__":
    main()
