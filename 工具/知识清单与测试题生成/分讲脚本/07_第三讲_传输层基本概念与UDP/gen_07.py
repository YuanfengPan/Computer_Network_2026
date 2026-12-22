# -*- coding: utf-8 -*-
"""生成 07_第三讲_传输层基本概念与UDP：知识清单.pdf / 测试题_含答案.pdf"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, ListFlowable, ListItem, HRFlowable,
)

OUT_DIR = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\07_第三讲_传输层基本概念与UDP")
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR = OUT_DIR / "_figs"
FIG_DIR.mkdir(exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\msyh.ttc", "MSYH", 0),
    (r"C:\Windows\Fonts\simhei.ttf", "SimHei", None),
    (r"C:\Windows\Fonts\simsun.ttc", "SimSun", 0),
]
FONT_NAME = "Helvetica"


def register_font():
    global FONT_NAME
    for path, name, sub in FONT_CANDIDATES:
        if not os.path.exists(path):
            continue
        try:
            if path.lower().endswith(".ttc") and sub is not None:
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=sub))
            else:
                pdfmetrics.registerFont(TTFont(name, path))
            FONT_NAME = name
            print(f"Font registered: {name} <- {path}")
            return
        except Exception as e:
            print(f"Font fail {path}: {e}")
    print("WARNING: fallback Helvetica (Chinese may break)")


def setup_mpl_font():
    for path, _, _ in FONT_CANDIDATES:
        if os.path.exists(path):
            from matplotlib import font_manager
            font_manager.fontManager.addfont(path)
            prop = font_manager.FontProperties(fname=path)
            plt.rcParams["font.family"] = prop.get_name()
            plt.rcParams["axes.unicode_minus"] = False
            print(f"MPL font: {prop.get_name()}")
            return prop
    return None


register_font()
MPL_PROP = setup_mpl_font()


def styles():
    ss = getSampleStyleSheet()
    base = dict(fontName=FONT_NAME, encoding="utf-8")
    s = {
        "title": ParagraphStyle(
            "T", parent=ss["Title"], fontName=FONT_NAME, fontSize=18,
            leading=24, alignment=TA_CENTER, spaceAfter=8, textColor=HexColor("#1a365d"),
        ),
        "h1": ParagraphStyle(
            "H1", parent=ss["Heading1"], fontName=FONT_NAME, fontSize=14,
            leading=20, spaceBefore=14, spaceAfter=6, textColor=HexColor("#1a365d"),
        ),
        "h2": ParagraphStyle(
            "H2", parent=ss["Heading2"], fontName=FONT_NAME, fontSize=12,
            leading=17, spaceBefore=10, spaceAfter=4, textColor=HexColor("#2c5282"),
        ),
        "h3": ParagraphStyle(
            "H3", parent=ss["Heading3"], fontName=FONT_NAME, fontSize=11,
            leading=15, spaceBefore=6, spaceAfter=3, textColor=HexColor("#2d3748"),
        ),
        "body": ParagraphStyle(
            "B", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=15, alignment=TA_JUSTIFY, spaceAfter=3,
        ),
        "item": ParagraphStyle(
            "I", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=14.5, leftIndent=12, spaceAfter=2,
        ),
        "subitem": ParagraphStyle(
            "SI", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9.5,
            leading=13.5, leftIndent=26, spaceAfter=1,
        ),
        "q": ParagraphStyle(
            "Q", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10.5,
            leading=15, spaceBefore=6, spaceAfter=3,
        ),
        "ans": ParagraphStyle(
            "A", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=14.5, leftIndent=8, textColor=HexColor("#1a202c"), spaceAfter=2,
        ),
        "meta": ParagraphStyle(
            "M", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=12, alignment=TA_CENTER, textColor=HexColor("#4a5568"),
        ),
        "tag": ParagraphStyle(
            "TAG", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=12, textColor=HexColor("#c05621"), spaceAfter=2,
        ),
        "caption": ParagraphStyle(
            "CAP", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=12, alignment=TA_CENTER, textColor=HexColor("#4a5568"), spaceAfter=8,
        ),
    }
    return s


S = styles()
KW_COUNT = 0  # knowledge items


def kw(text: str) -> Paragraph:
    global KW_COUNT
    KW_COUNT += 1
    return Paragraph(f"□ {KW_COUNT}. {text}", S["item"])


def sub(text: str) -> Paragraph:
    return Paragraph(f"· {text}", S["subitem"])


# ===================== FIGURES =====================
def fig_multiplexing():
    path = FIG_DIR / "mux_demux.png"
    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("多路复用（发送端）与多路分用（接收端）", fontsize=12, pad=8)

    # left host
    for i, (y, label) in enumerate([(3.6, "P1"), (2.6, "P2"), (1.6, "P3")]):
        ax.add_patch(FancyBboxPatch((0.3, y), 1.4, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(1.0, y + 0.35, f"进程 {label}\n套接字", ha="center", va="center", fontsize=8)

    ax.add_patch(FancyBboxPatch((2.2, 1.5), 1.6, 2.8, boxstyle="round,pad=0.03",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(3.0, 3.9, "传输层\n复用", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(3.0, 2.6, "收集多路\n报文段", ha="center", va="center", fontsize=8)

    ax.annotate("", xy=(2.15, 3.95), xytext=(1.75, 3.95),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.annotate("", xy=(2.15, 2.95), xytext=(1.75, 2.95),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.annotate("", xy=(2.15, 1.95), xytext=(1.75, 1.95),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))

    ax.add_patch(FancyBboxPatch((4.3, 2.2), 1.4, 1.0, boxstyle="round,pad=0.03",
                                facecolor="#fefcbf", edgecolor="#975a16"))
    ax.text(5.0, 2.7, "网络层\n(IP分组)", ha="center", va="center", fontsize=8)
    ax.annotate("", xy=(4.25, 2.7), xytext=(3.85, 2.7),
                arrowprops=dict(arrowstyle="->", color="#975a16", lw=1.5))
    ax.annotate("", xy=(6.15, 2.7), xytext=(5.75, 2.7),
                arrowprops=dict(arrowstyle="->", color="#975a16", lw=1.5))

    ax.add_patch(FancyBboxPatch((6.2, 1.5), 1.6, 2.8, boxstyle="round,pad=0.03",
                                facecolor="#fed7d7", edgecolor="#c53030"))
    ax.text(7.0, 3.9, "传输层\n分用", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(7.0, 2.6, "按端口号\n交付套接字", ha="center", va="center", fontsize=8)

    for i, (y, label) in enumerate([(3.6, "P3"), (2.6, "P4")]):
        ax.add_patch(FancyBboxPatch((8.3, y), 1.4, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(9.0, y + 0.35, f"进程 {label}\n套接字", ha="center", va="center", fontsize=8)
    ax.annotate("", xy=(8.25, 3.95), xytext=(7.85, 3.6),
                arrowprops=dict(arrowstyle="->", color="#c53030"))
    ax.annotate("", xy=(8.25, 2.95), xytext=(7.85, 2.7),
                arrowprops=dict(arrowstyle="->", color="#c53030"))

    ax.text(3.0, 0.6, "发送主机", ha="center", fontsize=9)
    ax.text(7.0, 0.6, "接收主机", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_udp_header():
    path = FIG_DIR / "udp_header.png"
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("UDP 报文段首部（共 8 字节）", fontsize=12, pad=6)

    # bit scale
    for b in range(0, 33, 8):
        ax.plot([b, b], [4.55, 4.75], color="#4a5568", lw=0.8)
        ax.text(b, 4.85, str(b), ha="center", va="bottom", fontsize=7, color="#4a5568")
    ax.plot([0, 32], [4.55, 4.55], color="#4a5568", lw=0.6)
    ax.text(16, 4.95, "32 bits", ha="center", fontsize=8, color="#2d3748")

    # row1: src port | dest port
    ax.add_patch(Rectangle((0, 3.0), 16, 1.2, facecolor="#90cdf4", edgecolor="#2b6cb0", lw=1.2))
    ax.add_patch(Rectangle((16, 3.0), 16, 1.2, facecolor="#9ae6b4", edgecolor="#276749", lw=1.2))
    ax.text(8, 3.6, "源端口号\n(16 bit)", ha="center", va="center", fontsize=9)
    ax.text(24, 3.6, "目的端口号\n(16 bit)", ha="center", va="center", fontsize=9)

    # row2: length | checksum
    ax.add_patch(Rectangle((0, 1.6), 16, 1.2, facecolor="#fefcbf", edgecolor="#975a16", lw=1.2))
    ax.add_patch(Rectangle((16, 1.6), 16, 1.2, facecolor="#fbb6ce", edgecolor="#b83280", lw=1.2))
    ax.text(8, 2.2, "长度 length\n(16 bit)", ha="center", va="center", fontsize=9)
    ax.text(24, 2.2, "校验和 checksum\n(16 bit)", ha="center", va="center", fontsize=9)

    # payload
    ax.add_patch(Rectangle((0, 0.3), 32, 1.1, facecolor="#e2e8f0", edgecolor="#4a5568", lw=1.2))
    ax.text(16, 0.85, "应用数据（payload / message）", ha="center", va="center", fontsize=10)

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_udp_vs_tcp_demux():
    path = FIG_DIR / "udp_tcp_demux.png"
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8))

    # UDP
    ax = axes[0]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("UDP 分用：二元组 <IP, 端口>", fontsize=10)
    ax.add_patch(FancyBboxPatch((1.8, 3.5), 2.4, 0.9, boxstyle="round,pad=0.02",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(3.0, 3.95, "服务器套接字\n端口 6428", ha="center", va="center", fontsize=8)
    for i, (src, y) in enumerate([("客户A:9157", 2.4), ("客户B:5775", 1.2)]):
        ax.add_patch(FancyBboxPatch((0.3, y), 1.6, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(1.1, y + 0.35, src, ha="center", va="center", fontsize=7)
        ax.annotate("", xy=(1.8, 3.7), xytext=(1.9, y + 0.35),
                    arrowprops=dict(arrowstyle="->", color="#718096", connectionstyle="arc3,rad=0.1"))
    ax.text(3.0, 0.4, "同一目的端口 → 同一套接字\n与源地址无关", ha="center", fontsize=8, color="#c53030")

    # TCP
    ax = axes[1]
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("TCP 分用：四元组标识连接套接字", fontsize=10)
    ax.add_patch(FancyBboxPatch((2.0, 4.0), 2.2, 0.7, boxstyle="round,pad=0.02",
                                facecolor="#fefcbf", edgecolor="#975a16"))
    ax.text(3.1, 4.35, "监听套接字 :80", ha="center", va="center", fontsize=8)
    for i, (lab, y, c) in enumerate([
        ("连接套接字\nA:9157↔B:80", 2.6, "#fed7d7"),
        ("连接套接字\nC:5775↔B:80", 1.2, "#e9d8fd"),
    ]):
        ax.add_patch(FancyBboxPatch((1.8, y), 2.6, 0.9, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#4a5568"))
        ax.text(3.1, y + 0.45, lab, ha="center", va="center", fontsize=7.5)
    ax.text(3.1, 0.35, "不同客户 → 不同连接套接字\n即使目的端口相同", ha="center", fontsize=8, color="#c53030")

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_checksum_example():
    path = FIG_DIR / "checksum_ex.png"
    fig, ax = plt.subplots(figsize=(8.2, 3.0))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.set_title("UDP 校验和计算示例（16-bit 加法 + 回卷 + 取反）", fontsize=11)

    lines = [
        ("加数1", "1110 0101 0101 0101"),
        ("加数2", "1111 0011 0011 0011"),
        ("求和(含进位回卷)", "1101 1101 1101 1100"),
        ("校验和(=取反)", "0010 0010 0010 0011"),
    ]
    # Use simplified illustrative numbers matching lecture idea
    rows = [
        "  1 1 1 0  0 1 0 1  0 1 0 1  0 1 0 1",
        "+ 1 1 1 1  0 0 1 1  0 0 1 1  0 0 1 1",
        "─────────────────────────────",
        "  1 1 0 1  1 1 0 1  1 1 0 1  1 1 0 0   ← sum (wraparound)",
        "  0 0 1 0  0 0 1 0  0 0 1 0  0 0 1 1   ← checksum = ~sum",
    ]
    y = 3.2
    for r in rows:
        ax.text(0.5, y, r, fontsize=9, family="monospace", va="center")
        y -= 0.55
    ax.text(5.0, 0.35, "最高位进位回卷加到低16位；最终按位取反写入 checksum 字段",
            ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_layer_interface():
    path = FIG_DIR / "layer_iface.png"
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("传输层在协议栈中的位置与逻辑端到端", fontsize=11)
    layers = [
        (4.5, "应用层 application", "#bee3f8"),
        (3.5, "传输层 transport", "#9ae6b4"),
        (2.5, "网络层 network", "#fefcbf"),
        (1.5, "链路层 data link", "#fbb6ce"),
        (0.5, "物理层 physical", "#e2e8f0"),
    ]
    for y, lab, c in layers:
        ax.add_patch(FancyBboxPatch((0.5, y), 2.8, 0.85, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(1.9, y + 0.42, lab, ha="center", va="center", fontsize=9)
        ax.add_patch(FancyBboxPatch((4.7, y), 2.8, 0.85, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(6.1, y + 0.42, lab, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(4.7, 3.9), xytext=(3.3, 3.9),
                arrowprops=dict(arrowstyle="<->", color="#c53030", lw=2))
    ax.text(4.0, 4.55, "逻辑端到端传输", ha="center", fontsize=9, color="#c53030", fontweight="bold")
    ax.text(1.9, 5.55, "主机 A", ha="center", fontsize=10)
    ax.text(6.1, 5.55, "主机 B", ha="center", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ===================== KNOWLEDGE PDF =====================
def build_knowledge():
    global KW_COUNT
    KW_COUNT = 0
    path = OUT_DIR / "知识清单.pdf"
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
    )
    story = []
    story.append(Paragraph("计算机网络 · 知识清单", S["title"]))
    story.append(Paragraph("第三讲（1）传输层基本概念、UDP", S["title"]))
    story.append(Paragraph("对应课件：第三讲_传输层(1)基本概念、UDP.pptx（29页）｜阅读：教材 3.1–3.3", S["meta"]))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#2c5282")))
    story.append(Spacer(1, 6))

    # Part 1
    story.append(Paragraph("一、传输层基本概念", S["h1"]))

    story.append(Paragraph("1.1 传输层的位置与接口", S["h2"]))
    story.append(kw("传输层位于应用层与网络层之间，基于网络层服务向不同主机上的应用程序提供通信服务。"))
    story.append(kw("网络视角：屏蔽应用复杂性（因特网设计原则——网络设计不必考虑具体应用程序）。"))
    story.append(kw("应用视角：屏蔽底层网络复杂性，提供进程之间通信的抽象（仿佛两端进程直接相连）。"))
    story.append(kw("逻辑端到端传输：传输层在两端主机上实现端到端语义，中间路由器通常只处理到网络层。"))
    p = fig_layer_interface()
    story.append(Spacer(1, 4))
    story.append(Image(str(p), width=14 * cm, height=7.5 * cm))
    story.append(Paragraph("图：协议栈与传输层逻辑端到端", S["caption"]))

    story.append(Paragraph("1.2 套接字（Socket）", S["h2"]))
    story.append(kw("套接字是应用层与传输层的接口，也是应用程序与网络之间的 API（“门”的比喻）。"))
    story.append(kw("发送：进程把报文推到门外；网络把报文送到对端门口；接收：进程打开门取走报文。"))
    story.append(kw("套接字由操作系统控制底层，应用开发者控制应用侧逻辑。"))

    story.append(Paragraph("1.3 传输层 vs 网络层", S["h2"]))
    story.append(kw("网络层：主机—主机通信接口，可能经多跳链路传输。"))
    story.append(kw("传输层：主机上一对应用程序（进程）之间通信；调用网络层并做必要增强。"))
    story.append(kw("类比：主机=大学，程序=学生，消息=信件；网络层=两校快递站之间传递；传输层=从发送者取件并交给对应接收者。"))

    story.append(Paragraph("1.4 网络层尽力而为与传输层能力边界", S["h2"]))
    story.append(kw("Internet 网络层提供 best-effort：不保证交付成功、按序、数据完整、延迟、带宽。"))
    story.append(kw("传输层有所为：可通过差错恢复、重排序等提供可靠、按序交付。"))
    story.append(kw("传输层有所不为：无法提供延迟保证、带宽保证等（受网络层能力限制）。"))

    story.append(Paragraph("1.5 UDP 与 TCP 概览", S["h2"]))
    story.append(kw("UDP：最低限度传输服务——对网络层最简单封装，主机交付→进程交付；单位是数据报；可检错。"))
    story.append(kw("TCP：最低限度 + 增强——字节流、可靠传输、流量控制、拥塞控制。"))
    story.append(kw("应用层按需求选择 UDP 或 TCP。"))

    story.append(Paragraph("1.6 端口号", S["h2"]))
    story.append(kw("端口号是套接字标识的一部分，16 比特整数。"))
    story.append(kw("熟知端口 0–1023，由公共域协议使用（如 HTTP 80、SSH 22）；由 IANA 分配管理。"))
    story.append(kw("报文段中有源端口号与目的端口号字段。"))
    story.append(kw("端口分配：客户端常由 OS 自动分配；服务器常指定熟知/保留端口。"))

    story.append(Paragraph("1.7 多路复用与分用", S["h2"]))
    story.append(kw("复用（multiplexing，发送端）：传输层从多个套接字收集数据，交给网络层发送。"))
    story.append(kw("分用（demultiplexing，接收端）：传输层将从网络层收到的数据交付给正确的套接字。"))
    story.append(kw("无论 UDP 还是 TCP，都基于复用/分用实现进程—进程交付。"))
    story.append(kw("类比：信封上有收信人地址与姓名；报文段中包含接收套接字标识。"))
    p = fig_multiplexing()
    story.append(Image(str(p), width=15.5 * cm, height=7.2 * cm))
    story.append(Paragraph("图：复用与分用示意", S["caption"]))

    story.append(Paragraph("1.8 UDP 分用", S["h2"]))
    story.append(kw("UDP 套接字用 <IP地址, 端口号> 二元组标识。"))
    story.append(kw("接收端根据目的端口号交付；相同 <目的IP, 目的端口> 的 UDP 段交给同一套接字，与源地址无关。"))
    story.append(kw("源 IP/源端口供接收进程用于回送响应。"))

    story.append(Paragraph("1.9 TCP 套接字与分用", S["h2"]))
    story.append(kw("TCP 服务器：监听套接字（众所周知端口等待连接）+ 连接套接字（每客户一个）。"))
    story.append(kw("连接套接字用四元组标识：源IP、目的IP、源端口、目的端口。"))
    story.append(kw("连接套接字只接收匹配该四元组的报文段；可与监听套接字共用服务器端口号。"))
    p = fig_udp_vs_tcp_demux()
    story.append(Image(str(p), width=15.5 * cm, height=6.2 * cm))
    story.append(Paragraph("图：UDP 与 TCP 分用对比", S["caption"]))

    story.append(Paragraph("1.10 传输粒度与报文边界", S["h2"]))
    story.append(kw("UDP：以报文为单位，应用可感知报文边界；每次 recv 一个报文。"))
    story.append(kw("TCP：字节流，应用感知不到报文边界；可能划分/合并；每次 recv 若干字节。"))

    story.append(Paragraph("1.11 UDP/TCP 套接字比较小结", S["h2"]))
    story.append(kw("UDP：二元组；服务器一个套接字服务所有客户。"))
    story.append(kw("TCP：四元组标识连接套接字；一监听 + 多连接套接字，每连接服务一客户。"))

    # Part 2 UDP
    story.append(Paragraph("二、UDP 协议", S["h1"]))

    story.append(Paragraph("2.1 UDP 提供的服务", S["h2"]))
    story.append(kw("UDP = 网络层 + 多路复用/分用（将主机—主机交付变为进程—进程交付）。"))
    story.append(kw("可选：报文完整性检查（检测并丢弃出错报文）。"))
    story.append(kw("实现要素：复用/分用（必须）；报文检错（可选）。"))
    story.append(kw("不保证可靠、顺序、带宽、延迟（继承 best-effort）。"))

    story.append(Paragraph("2.2 UDP 报文段结构", S["h2"]))
    story.append(kw("报头 + 载荷（payload）。报头 8 字节。"))
    story.append(kw("字段：源端口、目的端口、长度（报文总字节数）、校验和。"))
    p = fig_udp_header()
    story.append(Image(str(p), width=14.5 * cm, height=5.5 * cm))
    story.append(Paragraph("图：UDP 首部格式", S["caption"]))

    story.append(Paragraph("2.3 校验和原理", S["h2"]))
    story.append(kw("发送方：把报文段看成 16-bit 整数序列，求和（含溢出回卷）后取反，写入 checksum。"))
    story.append(kw("接收方：同样计算并与 checksum 比较；不等则有错，相等则认为无错。"))
    story.append(kw("作用：对传输报文段检错（非纠错）。"))

    story.append(Paragraph("2.4 校验和计算步骤", S["h2"]))
    story.append(kw("步骤：① 划分为 16-bit 整数；② 累加，最高位溢出则回卷加到低 16 位；③ 最终结果取反。"))
    p = fig_checksum_example()
    story.append(Image(str(p), width=14 * cm, height=5.2 * cm))
    story.append(Paragraph("图：校验和计算示意（课件思路）", S["caption"]))

    story.append(Paragraph("2.5 UDP 校验和覆盖范围与伪首部", S["h2"]))
    story.append(kw("计算覆盖：伪首部 + UDP 头 + 数据；计算时 checksum 字段填 0。"))
    story.append(kw("伪首部取自 IP：源IP、目的IP、协议号、UDP 长度；用于避免 IP 地址错误导致误投递。"))
    story.append(kw("校验和可选：不计算则字段填 0。"))
    story.append(kw("接收方对 UDP 报文（含校验和）及伪首部求和，结果为 0xFFFF 则认为无错。"))

    story.append(Paragraph("2.6 检错局限与为何仍用 checksum", S["h2"]))
    story.append(kw("仍可能漏检（如两数同一 bit 位同时 0↔1 翻转）；此时需应用层发现处理。"))
    story.append(kw("传输层错误概率很小：链路层已处理大部分传输错误；传输层错误多来自主机软硬件故障。"))
    story.append(kw("checksum 计算开销小，性价比高。"))

    story.append(Paragraph("2.7 UDP 缓冲区", S["h2"]))
    story.append(kw("常见实现（如 Linux）：无发送缓冲区、有接收缓冲区。"))
    story.append(kw("发送：应用数据加 UDP 头后直接交网络层；长消息分片/缓冲依赖网络层/链路层。"))
    story.append(kw("接收：每 socket 一缓冲区，可存来自不同发送方的报文；每次取一个完整报文 → 应用感知边界。"))

    story.append(Paragraph("2.8 为何需要 UDP / 适用场景", S["h2"]))
    story.append(kw("优点：无连接建立延迟；不限制发送速率（无拥塞/流量控制）；报头开销小；处理简单。"))
    story.append(kw("适合：容忍丢包但对延迟敏感（如流媒体）；单次请求/响应为主（如 DNS）。"))
    story.append(kw("若要在 UDP 上可靠：由应用层自行实现可靠性。"))
    story.append(kw("注意：部分防火墙可能只放行少数 UDP（如 DNS），其余丢弃。"))

    story.append(Paragraph("三、本讲小结（自检）", S["h1"]))
    story.append(kw("服务：进程—进程传输；实体：套接字；协议：UDP/TCP；机制：复用与分用。"))
    story.append(kw("UDP ≈ 网络层 + 复用/分用；校验和可选。"))
    story.append(kw("完成教材阅读：3.1、3.2、3.3。"))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.8, color=HexColor("#a0aec0")))
    story.append(Paragraph(f"知识条目合计：{KW_COUNT} 条（勾选式自检清单）", S["meta"]))

    doc.build(story)
    print(f"Knowledge PDF: {path} | items={KW_COUNT}")
    return path, KW_COUNT


# ===================== TEST PDF =====================
QUESTIONS = []  # filled in build


def Q(qid, typ, level, stem, answer, fig=None, answer_fig=None):
    return dict(qid=qid, typ=typ, level=level, stem=stem, answer=answer,
                fig=fig, answer_fig=answer_fig)


def build_questions(figs):
    f_mux, f_udp, f_demux, f_chk, f_layer = figs
    qs = []

    # ---- 选择题 简单 ----
    qs.append(Q(1, "选择题", "简单",
        "传输层位于协议栈的哪两层之间？\nA. 应用层与网络层　B. 网络层与链路层　C. 链路层与物理层　D. 应用层与链路层",
        "答案：A\n详解：传输层在应用层之下、网络层之上，基于网络层向应用提供进程间通信服务。"))

    qs.append(Q(2, "选择题", "简单",
        "在 TCP/IP 中，应用层与传输层的接口称为？\nA. 网关　B. 套接字（socket）　C. 路由器　D. 网桥",
        "答案：B\n详解：课件将 socket 比作“门”，是应用与网络之间的 API。"))

    qs.append(Q(3, "选择题", "简单",
        "熟知端口号的范围是？\nA. 0–255　B. 0–1023　C. 1024–49151　D. 49152–65535",
        "答案：B\n详解：0～1023 为熟知端口，供公共域协议使用（如 HTTP 80、SSH 22）。"))

    qs.append(Q(4, "选择题", "简单",
        "UDP 报文段首部长度通常为？\nA. 4 字节　B. 8 字节　C. 20 字节　D. 40 字节",
        "答案：B\n详解：源端口、目的端口、长度、校验和各 16 bit，共 64 bit = 8 字节。"))

    qs.append(Q(5, "选择题", "简单",
        "下列哪项是 UDP 不具备而 TCP 具备的服务？\nA. 复用与分用　B. 端口号字段　C. 可靠数据传输　D. 封装到 IP",
        "答案：C\n详解：UDP 只做最低限度封装+可选检错；可靠传输、流量/拥塞控制属于 TCP。"))

    # ---- 选择题 难 ----
    qs.append(Q(6, "选择题", "难",
        "关于 UDP 分用，下列说法正确的是？\n"
        "A. 必须用四元组才能唯一确定套接字\n"
        "B. 相同目的 IP 与目的端口的报文段一定交付给同一 UDP 套接字，与源地址无关\n"
        "C. 源端口号对接收端交付套接字是必需的\n"
        "D. UDP 服务器必须为每个客户创建新套接字",
        "答案：B\n详解：UDP 套接字用 <IP, 端口> 二元组标识；分用只看目的端口（及本机目的 IP）。"
        "源地址用于回送，但不参与“投到哪个 socket”。服务器通常一个套接字服务所有客户。"))

    qs.append(Q(7, "选择题", "难",
        "TCP 服务器上，某连接套接字与客户 C 通信。下列哪组信息用于标识该连接套接字？\n"
        "A. 仅服务器端口号　B. 仅客户 IP\n"
        "C. <源IP, 目的IP, 源端口, 目的端口> 四元组　D. 仅 <服务器IP, 服务器端口>",
        "答案：C\n详解：TCP 连接套接字必须用四元组区分同时服务的多个客户；即使目的端口同为 80，"
        "不同源 IP/端口对应不同连接套接字。"))

    qs.append(Q(8, "选择题", "难",
        "计算 UDP 校验和时，下列哪项正确？\n"
        "A. 只需对 payload 求和　B. 覆盖伪首部+UDP头+数据，计算时 checksum 字段填 0\n"
        "C. 必须强制开启，字段不能为 0　D. 接收方求和得 0 才表示正确",
        "答案：B\n详解：伪首部含源/目的 IP、协议号、UDP 长度。若不计算校验和则字段填 0。"
        "接收方含校验和一起求和，无错时结果为 0xFFFF（全 1）。"))

    # ---- 填空 ----
    qs.append(Q(9, "填空题", "简单",
        "Internet 网络层提供________服务，不保证交付成功、按序、完整、延迟与带宽。",
        "答案：尽力而为（best-effort）\n详解：网络层尽最大努力交付，但不做承诺；可靠性等可由传输层（TCP）增强。"))

    qs.append(Q(10, "填空题", "简单",
        "发送端传输层从多个套接字收集数据交给网络层，称为________；接收端按标识交付到正确套接字，称为________。",
        "答案：复用（multiplexing）；分用（demultiplexing）"))

    qs.append(Q(11, "填空题", "难",
        "UDP 套接字标识为________元组；TCP 连接套接字标识为________元组。",
        "答案：二（<IP, 端口>）；四（<源IP, 目的IP, 源端口, 目的端口>）"))

    qs.append(Q(12, "填空题", "难",
        "UDP 伪首部信息取自 IP 报头，主要包括：________、________、________、________。",
        "答案：源 IP 地址；目的 IP 地址；协议号（UDP）；UDP 报文段总长度\n"
        "详解：包含伪首部是为了减少因 IP 地址错误等造成的误投递。"))

    # ---- 判断 ----
    qs.append(Q(13, "判断题", "简单",
        "传输层可以提供延迟保证与带宽保证。（　）",
        "答案：错误\n详解：传输层“有所不为”——无法提供延迟/带宽保证；只能在 best-effort 之上尽力做可靠、按序等。"))

    qs.append(Q(14, "判断题", "简单",
        "UDP 以报文为单位传输，应用可以感知报文边界；TCP 是字节流，应用感知不到报文边界。（　）",
        "答案：正确"))

    qs.append(Q(15, "判断题", "难",
        "UDP 校验和能检测出所有比特错误。（　）",
        "答案：错误\n详解：仍可能漏检，例如两个 16 位整数在同一 bit 位同时发生 0-1 翻转；此时需应用层处理。"))

    qs.append(Q(16, "判断题", "难",
        "典型端系统实现中，UDP 常有发送缓冲区、无接收缓冲区。（　）",
        "答案：错误\n详解：课件指出常见实现（如 Linux）：无发送缓冲区、有接收缓冲区；发送侧加头后直接交网络层。"))

    # ---- 简答 ----
    qs.append(Q(17, "简答题", "简单",
        "用“大学寄快递”类比，说明网络层与传输层的分工。",
        "答案要点：\n"
        "· 主机=大学，程序=学生，消息=信件；\n"
        "· 网络层：两校快递站之间的传递（可能多跳）；\n"
        "· 传输层：把快递从发送者手里取走，并交给对应接收者（进程级交付）。"))

    qs.append(Q(18, "简答题", "简单",
        "列举至少三点选择 UDP 而非 TCP 的理由，并各举一类适用应用。",
        "答案要点：\n"
        "· 无连接建立延迟；\n· 不限制发送速率（无流量/拥塞控制）；\n· 报头小、处理简单。\n"
        "适用：流媒体（容忍丢包、对延迟敏感）；DNS（请求/响应为主）。若需可靠可由应用层实现。"))

    qs.append(Q(19, "简答题", "难",
        "说明 TCP 服务器为何需要“监听套接字”和“连接套接字”两类套接字。",
        "答案要点：\n"
        "· 监听套接字：在熟知端口等待客户连接请求；\n"
        "· 收到请求后创建连接套接字，可仍用原监听端口号，但用四元组只与一个客户通信；\n"
        "· 从而一个服务器可同时服务多个客户，分用时按四元组投递到正确连接套接字。"))

    # ---- 画图 ----
    qs.append(Q(20, "画图题", "简单",
        "画出 UDP 报文段首部格式：标明各字段名称、比特宽度，并标出应用数据区。"
        "（可按 32-bit 一行绘制）",
        "答案：见参考图。字段依次为：源端口(16)、目的端口(16)、长度(16)、校验和(16)，其后为 payload。"
        "长度字段表示 UDP 报文总字节数（头+数据）。",
        answer_fig=f_udp))

    qs.append(Q(21, "画图题", "难",
        "绘制发送端多路复用与接收端多路分用的示意图：至少画出两端主机的应用进程/套接字、"
        "传输层与网络层，并用箭头标明数据汇聚与按端口交付的方向。简要标注复用/分用含义。",
        "答案：见参考图。发送端：多进程→传输层汇聚（复用）→网络层；接收端：网络层→传输层按端口分发到对应套接字（分用）。",
        answer_fig=f_mux))

    qs.append(Q(22, "画图题", "难",
        "对比绘制：\n(1) UDP 分用（多个客户发往同一服务器端口）；\n"
        "(2) TCP 分用（两个客户同时访问同一 Web 服务器端口 80）。\n"
        "指出二者套接字标识方式的关键差异。",
        "答案：见参考图。\n"
        "差异：UDP 用二元组，同目的端口共享一套接字；TCP 用四元组，同服务器端口可对应多个连接套接字。",
        answer_fig=f_demux))

    # ---- 计算 ----
    qs.append(Q(23, "计算题", "难",
        "按课件方法：将数据视为 16-bit 整数序列，累加时最高位进位回卷到低 16 位，最后按位取反得到 checksum。\n"
        "设两个 16-bit 数为：1110010101010101 与 1111001100110011。\n"
        "请写出（示意）求和回卷过程，并给出校验和字段应填入的 16-bit 结果（取反后）。\n"
        "另问：若接收方把伪首部+UDP头（含该 checksum）+数据全部按同样规则求和，无错时应得到什么特征结果？",
        "答案要点：\n"
        "· 两数相加，进位回卷后得到 sum，checksum = ~sum（按位取反）。参考图示过程。\n"
        "· 接收方含 checksum 一起求和，无错时结果为 0xFFFF。\n"
        "· 注意：真实 UDP 还需计入伪首部与头字段；本题聚焦算法步骤。",
        answer_fig=f_chk))

    # ---- 论述 ----
    qs.append(Q(24, "论述题", "难",
        "论述：为何说“UDP = 网络层 + 多路复用与分用”？并从服务承诺、报文边界、套接字模型、校验和可选性四个角度，"
        "系统比较 UDP 与 TCP，说明应用应如何选型。",
        "评分要点/参考答案：\n"
        "1. 含义：网络层只做主机—主机尽力交付；UDP 在其上增加端口机制完成进程—进程交付，并可选检错，不再额外做可靠/流控/拥塞控制。\n"
        "2. 服务承诺：二者都受 best-effort 制约；TCP 通过确认重传等提供可靠按序字节流；UDP 不保证可靠与顺序。\n"
        "3. 报文边界：UDP 保留消息边界；TCP 字节流可能粘包/拆分。\n"
        "4. 套接字：UDP 二元组、一 socket 多客户；TCP 监听+连接、四元组分用。\n"
        "5. 校验和：UDP 可选；TCP 校验和为协议机制一部分（本讲重点在 UDP）。\n"
        "6. 选型：延迟敏感/可丢包→UDP；可靠字节流会话→TCP；UDP 上可靠需应用自建。"))

    qs.append(Q(25, "论述题", "难",
        "结合校验和漏检例子与“链路层已大量检错”的事实，论述传输层仍保留 checksum 的工程理由；"
        "并说明若 UDP 关闭校验和，风险主要在哪里。",
        "参考答案：\n"
        "· 漏检存在，但概率低；链路层已处理多数介质错误，传输层错误更多来自主机软硬件故障，仍需端到端轻量检错。\n"
        "· checksum 开销小，性价比高。\n"
        "· 关闭校验和：端到端无法发现部分损坏；依赖下层或应用；在跨不可信/异构路径或主机故障场景风险上升。"
        "伪首部机制也无法发挥作用。\n"
        "· 实践中许多实现默认开启；安全设备还可能过滤 UDP。"))

    return qs


def build_test(figs):
    qs = build_questions(figs)
    path = OUT_DIR / "测试题_含答案.pdf"
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
    )
    story = []
    story.append(Paragraph("计算机网络 · 测试题（含答案详解）", S["title"]))
    story.append(Paragraph("第三讲（1）传输层基本概念、UDP", S["title"]))
    n_simple = sum(1 for q in qs if q["level"] == "简单")
    n_hard = sum(1 for q in qs if q["level"] == "难")
    types = {}
    for q in qs:
        types[q["typ"]] = types.get(q["typ"], 0) + 1
    type_str = "、".join(f"{k}{v}题" for k, v in types.items())
    story.append(Paragraph(
        f"共 {len(qs)} 题｜简单 {n_simple} · 难 {n_hard}｜题型：{type_str}",
        S["meta"]))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#c05621")))

    # Part A questions only
    story.append(Paragraph("第一部分　试题", S["h1"]))
    for q in qs:
        story.append(Paragraph(
            f"第{q['qid']}题　【{q['typ']}·{q['level']}】", S["tag"]))
        for para in q["stem"].split("\n"):
            story.append(Paragraph(para.replace(" ", "　") if False else para, S["q"]))
        story.append(Spacer(1, 4))

    story.append(PageBreak())
    story.append(Paragraph("第二部分　答案与详解", S["h1"]))
    for q in qs:
        block = []
        block.append(Paragraph(
            f"第{q['qid']}题　【{q['typ']}·{q['level']}】", S["tag"]))
        for para in q["answer"].split("\n"):
            block.append(Paragraph(para, S["ans"]))
        if q.get("answer_fig"):
            fp = q["answer_fig"]
            # scale roughly
            block.append(Spacer(1, 4))
            block.append(Image(str(fp), width=14.5 * cm, height=6.0 * cm if "header" not in str(fp) else 5.2 * cm))
            block.append(Paragraph("（参考作图）", S["caption"]))
        block.append(Spacer(1, 6))
        block.append(HRFlowable(width="100%", thickness=0.4, color=HexColor("#cbd5e0")))
        story.append(KeepTogether(block))

    story.append(Spacer(1, 8))
    story.append(Paragraph(f"试题总量：{len(qs)}｜简单 {n_simple}｜难 {n_hard}", S["meta"]))

    doc.build(story)
    print(f"Test PDF: {path} | questions={len(qs)} simple={n_simple} hard={n_hard}")
    return path, len(qs), n_simple, n_hard, types


def main():
    print("Generating figures...")
    figs = (
        fig_multiplexing(),
        fig_udp_header(),
        fig_udp_vs_tcp_demux(),
        fig_checksum_example(),
        fig_layer_interface(),
    )
    print("Building knowledge checklist...")
    kpath, kcount = build_knowledge()
    print("Building test paper...")
    tpath, tcount, ns, nh, types = build_test(figs)
    # also copy extract into out dir
    src = Path(r"C:\Users\pyh\Desktop\tmp\ppt07_content.txt")
    if src.exists():
        (OUT_DIR / "ppt_extract.txt").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        shared = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_extracted_texts")
        shared.mkdir(exist_ok=True)
        (shared / "07_第三讲_传输层基本概念与UDP.txt").write_text(
            src.read_text(encoding="utf-8"), encoding="utf-8")
    print("=" * 60)
    print("DONE")
    print("知识清单:", kpath)
    print("条目数:", kcount)
    print("测试题:", tpath)
    print("题量:", tcount, "简单", ns, "难", nh)
    print("题型:", types)


if __name__ == "__main__":
    main()
