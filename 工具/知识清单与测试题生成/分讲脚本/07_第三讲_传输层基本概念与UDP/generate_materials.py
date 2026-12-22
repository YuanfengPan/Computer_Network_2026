# -*- coding: utf-8 -*-
"""第三讲 传输层基本概念与UDP — 知识清单 + 测试题(含答案) PDF 生成"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, ListFlowable, ListItem, HRFlowable,
)

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\07_第三讲_传输层基本概念与UDP"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------- 字体 ----------
FONT = "MSYH"
FONT_BOLD = "MSYH"
for name, path in [
    ("MSYH", r"C:\Windows\Fonts\msyh.ttc"),
    ("MSYH", r"C:\Windows\Fonts\msyh.ttf"),
    ("SIMSUN", r"C:\Windows\Fonts\simsun.ttc"),
]:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))
            FONT = name
            FONT_BOLD = name
            break
        except Exception:
            continue
else:
    raise RuntimeError("未找到中文字体 msyh/simsun")

# matplotlib 中文
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm

# ---------- 样式 ----------
def make_styles():
    ss = getSampleStyleSheet()
    styles = {
        "title": ParagraphStyle(
            "title", fontName=FONT, fontSize=18, leading=26,
            alignment=TA_CENTER, spaceAfter=8, textColor=HexColor("#1a365d"),
        ),
        "subtitle": ParagraphStyle(
            "subtitle", fontName=FONT, fontSize=11, leading=16,
            alignment=TA_CENTER, spaceAfter=14, textColor=HexColor("#4a5568"),
        ),
        "h1": ParagraphStyle(
            "h1", fontName=FONT, fontSize=14, leading=22,
            spaceBefore=14, spaceAfter=6, textColor=HexColor("#1a365d"),
            borderPadding=3,
        ),
        "h2": ParagraphStyle(
            "h2", fontName=FONT, fontSize=12, leading=18,
            spaceBefore=10, spaceAfter=4, textColor=HexColor("#2c5282"),
        ),
        "h3": ParagraphStyle(
            "h3", fontName=FONT, fontSize=10.5, leading=15,
            spaceBefore=6, spaceAfter=3, textColor=HexColor("#2d3748"),
        ),
        "body": ParagraphStyle(
            "body", fontName=FONT, fontSize=9.5, leading=15,
            alignment=TA_JUSTIFY, spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName=FONT, fontSize=9.5, leading=14.5,
            leftIndent=12, spaceAfter=2,
        ),
        "item": ParagraphStyle(
            "item", fontName=FONT, fontSize=9.5, leading=14.5,
            leftIndent=6, spaceAfter=2,
        ),
        "note": ParagraphStyle(
            "note", fontName=FONT, fontSize=9, leading=13,
            textColor=HexColor("#744210"), leftIndent=8, spaceAfter=3,
            backColor=HexColor("#fefcbf"),
        ),
        "q": ParagraphStyle(
            "q", fontName=FONT, fontSize=10, leading=15, spaceBefore=6, spaceAfter=3,
        ),
        "opt": ParagraphStyle(
            "opt", fontName=FONT, fontSize=9.5, leading=14, leftIndent=16, spaceAfter=1,
        ),
        "ans": ParagraphStyle(
            "ans", fontName=FONT, fontSize=9.5, leading=14.5,
            textColor=HexColor("#22543d"), spaceAfter=2,
        ),
        "explain": ParagraphStyle(
            "explain", fontName=FONT, fontSize=9, leading=14,
            textColor=HexColor("#2d3748"), leftIndent=8, spaceAfter=4,
        ),
        "footer": ParagraphStyle(
            "footer", fontName=FONT, fontSize=8, leading=10,
            alignment=TA_CENTER, textColor=HexColor("#718096"),
        ),
        "tag": ParagraphStyle(
            "tag", fontName=FONT, fontSize=8.5, leading=12,
            textColor=HexColor("#718096"), spaceAfter=2,
        ),
    }
    return styles


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=HexColor("#cbd5e0"), spaceBefore=4, spaceAfter=8)


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8)
    canvas.setFillColor(HexColor("#718096"))
    canvas.drawCentredString(PAGE_W / 2, 1.0 * cm, f"— {doc.page} —")
    canvas.restoreState()


# ===================== 图 =====================
def fig_multiplexing():
    """多路复用与分用示意图"""
    path = os.path.join(FIG_DIR, "multiplexing.png")
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("传输层多路复用（发送端）与分用（接收端）", fontsize=12, pad=8)

    def host_box(x, label, procs):
        ax.add_patch(FancyBboxPatch((x, 0.4), 3.2, 4.2, boxstyle="round,pad=0.05",
                                    facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.5))
        ax.text(x + 1.6, 4.35, label, ha="center", va="center", fontsize=10, fontweight="bold")
        colors = ["#fc8181", "#68d391", "#f6ad55", "#b794f4"]
        for i, (name, port) in enumerate(procs):
            y = 3.4 - i * 0.85
            ax.add_patch(FancyBboxPatch((x + 0.25, y), 1.3, 0.55, boxstyle="round,pad=0.02",
                                        facecolor=colors[i % 4], edgecolor="#2d3748", lw=0.8))
            ax.text(x + 0.9, y + 0.28, name, ha="center", va="center", fontsize=8)
            ax.add_patch(FancyBboxPatch((x + 1.7, y + 0.05), 1.2, 0.45, boxstyle="round,pad=0.02",
                                        facecolor="#fff", edgecolor="#4a5568", lw=0.8))
            ax.text(x + 2.3, y + 0.28, f"sock:{port}", ha="center", va="center", fontsize=7)

    host_box(0.3, "发送主机", [("P1", "5775"), ("P2", "9157")])
    host_box(6.5, "接收主机", [("P3", "6428"), ("P4", "…")])

    # transport / network layers
    ax.add_patch(Rectangle((0.5, 1.0), 2.8, 0.55, facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(1.9, 1.28, "传输层：复用", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((6.7, 1.0), 2.8, 0.55, facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(8.1, 1.28, "传输层：分用", ha="center", va="center", fontsize=8)

    ax.annotate("", xy=(6.5, 2.6), xytext=(3.5, 2.6),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=2))
    ax.text(5, 2.95, "网络层交付分组\n(段中含端口号)", ha="center", fontsize=8, color="#2c5282")
    ax.text(5, 0.55, "复用：多进程→网络层  |  分用：按目的端口→正确套接字", ha="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_udp_header():
    """UDP 首部格式图"""
    path = os.path.join(FIG_DIR, "udp_header.png")
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("UDP 报文段格式（共 8 字节首部）", fontsize=12, pad=6)

    # bit scale
    for i in range(0, 33, 8):
        ax.text(i, 3.9, str(i), ha="center", fontsize=7, color="#718096")
    ax.plot([0, 32], [3.7, 3.7], color="#a0aec0", lw=0.5)

    rows = [
        (2.5, [("源端口号 (16 bit)", 0, 16, "#90cdf4"), ("目的端口号 (16 bit)", 16, 16, "#9ae6b4")]),
        (1.4, [("长度 length (16 bit)", 0, 16, "#fbd38d"), ("校验和 checksum (16 bit)", 16, 16, "#fbb6ce")]),
        (0.3, [("应用数据（payload / message）", 0, 32, "#e2e8f0")]),
    ]
    for y, cells in rows:
        for label, x0, w, color in cells:
            ax.add_patch(Rectangle((x0, y), w, 0.95, facecolor=color, edgecolor="#2d3748", lw=1.2))
            ax.text(x0 + w / 2, y + 0.48, label, ha="center", va="center", fontsize=9)

    ax.text(16, -0.15, "32 bits 一行", ha="center", fontsize=8, color="#4a5568")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_udp_vs_tcp_socket():
    """UDP/TCP 套接字标识对比"""
    path = os.path.join(FIG_DIR, "udp_tcp_socket.png")
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.8))

    # UDP
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("UDP：二元组标识", fontsize=11)
    ax.add_patch(FancyBboxPatch((1, 3.5), 8, 4, boxstyle="round,pad=0.08",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.5))
    ax.text(5, 7, "一个 UDP 套接字", ha="center", fontsize=10, fontweight="bold")
    ax.text(5, 5.8, "标识：〈IP地址, 端口号〉", ha="center", fontsize=9)
    ax.text(5, 4.6, "服务所有客户\n分用只看目的端口", ha="center", fontsize=8, color="#2d3748")
    ax.annotate("客户A", xy=(2, 3.5), xytext=(1, 1.5),
                arrowprops=dict(arrowstyle="->", color="#c53030"), fontsize=8, ha="center")
    ax.annotate("客户B", xy=(5, 3.5), xytext=(5, 1.5),
                arrowprops=dict(arrowstyle="->", color="#c53030"), fontsize=8, ha="center")
    ax.annotate("客户C", xy=(8, 3.5), xytext=(9, 1.5),
                arrowprops=dict(arrowstyle="->", color="#c53030"), fontsize=8, ha="center")

    # TCP
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("TCP：四元组标识连接套接字", fontsize=11)
    ax.add_patch(FancyBboxPatch((2.5, 7.2), 5, 1.5, boxstyle="round,pad=0.05",
                                facecolor="#fefcbf", edgecolor="#975a16", lw=1.2))
    ax.text(5, 8.0, "监听套接字\n熟知端口 (如80)", ha="center", va="center", fontsize=8)
    for i, (lab, c) in enumerate([("连接套接字↔客户A", "#c6f6d5"),
                                   ("连接套接字↔客户B", "#bee3f8"),
                                   ("连接套接字↔客户C", "#fbb6ce")]):
        y = 5.2 - i * 1.7
        ax.add_patch(FancyBboxPatch((1.5, y), 7, 1.3, boxstyle="round,pad=0.05",
                                    facecolor=c, edgecolor="#2d3748", lw=1))
        ax.text(5, y + 0.65, lab + "\n〈源IP,目的IP,源端口,目的端口〉",
                ha="center", va="center", fontsize=7.5)

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_checksum_example():
    """校验和 wraparound 举例图"""
    path = os.path.join(FIG_DIR, "checksum.png")
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.set_title("UDP 校验和计算示意（16-bit 相加 + 回卷 + 取反）", fontsize=11)

    lines = [
        (4.2, "1110011001100110", "加数 1"),
        (3.4, "1101010101010101", "加数 2"),
        (2.4, "1101110111011011", "和（含进位回卷后）示例"),
        (1.4, "0010001000100100", "校验和 = 按位取反"),
    ]
    ax.text(0.3, 4.8, "步骤：划分16-bit → 累加(溢出回卷到低位) → 取反写入 checksum",
            fontsize=8, color="#4a5568")
    for y, bits, lab in lines:
        ax.add_patch(FancyBboxPatch((0.5, y - 0.25), 6.5, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#edf2f7", edgecolor="#4a5568"))
        ax.text(3.75, y + 0.1, bits, ha="center", va="center", fontsize=10, family="monospace")
        ax.text(7.3, y + 0.1, lab, ha="left", va="center", fontsize=8)
    ax.text(0.5, 0.4, "接收方：对报文(含checksum)再求和，结果应为全1(0xFFFF)则认为无错",
            fontsize=8, color="#22543d")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_layers_end_to_end():
    """端到端传输层位置"""
    path = os.path.join(FIG_DIR, "e2e_transport.png")
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("传输层：逻辑上的端到端进程通信", fontsize=12)

    layers = ["应用层", "传输层", "网络层", "链路层", "物理层"]
    colors = ["#fbd38d", "#90cdf4", "#9ae6b4", "#d6bcfa", "#e2e8f0"]

    def stack(x0, title):
        ax.text(x0 + 1.1, 5.5, title, ha="center", fontsize=9, fontweight="bold")
        for i, (lab, c) in enumerate(zip(layers, colors)):
            y = 4.3 - i * 0.85
            ax.add_patch(FancyBboxPatch((x0, y), 2.2, 0.75, boxstyle="round,pad=0.02",
                                        facecolor=c, edgecolor="#2d3748", lw=1))
            ax.text(x0 + 1.1, y + 0.38, lab, ha="center", va="center", fontsize=8)

    stack(0.5, "主机 A")
    # middle routers - network and below
    for j, x0 in enumerate([4.0, 6.5]):
        ax.text(x0 + 1.0, 5.5, f"路由器{j+1}", ha="center", fontsize=8)
        for i, (lab, c) in enumerate(zip(layers[2:], colors[2:])):
            y = 4.3 - (i + 2) * 0.85
            ax.add_patch(FancyBboxPatch((x0, y), 2.0, 0.75, boxstyle="round,pad=0.02",
                                        facecolor=c, edgecolor="#2d3748", lw=0.8))
            ax.text(x0 + 1.0, y + 0.38, lab, ha="center", va="center", fontsize=7)
    stack(9.3, "主机 B")

    ax.annotate("", xy=(9.3, 4.65), xytext=(2.7, 4.65),
                arrowprops=dict(arrowstyle="-|>", color="#c53030", lw=2.2))
    ax.annotate("", xy=(2.7, 4.35), xytext=(9.3, 4.35),
                arrowprops=dict(arrowstyle="-|>", color="#c53030", lw=2.2))
    ax.text(6, 5.05, "逻辑端到端传输（传输层）", ha="center", fontsize=9, color="#c53030")

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ===================== 知识清单内容 =====================
# 条目统计用
KNOWLEDGE_ITEMS = []


def ki(section, text):
    KNOWLEDGE_ITEMS.append((section, text))
    return text


def build_knowledge(styles):
    story = []
    story.append(Paragraph("计算机网络 · 知识清单", styles["title"]))
    story.append(Paragraph("第三讲（1）：传输层基本概念、UDP", styles["subtitle"]))
    story.append(Paragraph(
        "依据课件《第三讲_传输层(1)基本概念、UDP》整理 · 可用于考前复习", styles["tag"]
    ))
    story.append(hr())

    # ---- 一 ----
    story.append(Paragraph("一、传输层基本概念", styles["h1"]))
    story.append(hr())

    story.append(Paragraph("1.1 传输层的位置与接口", styles["h2"]))
    for t in [
        "传输层位于应用层与网络层之间：基于网络层服务，向不同主机上的应用程序提供通信服务。",
        "网络视角：屏蔽应用复杂性——因特网设计原则是网络不必为每种应用定制。",
        "应用视角：屏蔽底层网络复杂性——提供进程间通信抽象，使不同终端上的应用进程仿佛直接相连。",
        "逻辑上端到端：仅端主机有完整五层；中间路由器通常只处理网络层及以下。",
    ]:
        story.append(Paragraph("• " + ki("1.1", t), styles["bullet"]))

    story.append(Paragraph("1.2 与应用层的接口：套接字（socket）", styles["h2"]))
    for t in [
        "“门”的类比：发送进程把门外交付报文；运输设施送到对端门口；接收进程开门取走。",
        "在 TCP/IP 中，这扇门称为套接字（socket），是应用层与传输层的接口，也是应用程序与网络之间的 API。",
        "应用开发者控制套接字之上；操作系统控制套接字之下的传输/网络等协议栈。",
    ]:
        story.append(Paragraph("• " + ki("1.2", t), styles["bullet"]))

    story.append(Paragraph("1.3 与网络层的接口（快递类比）", styles["h2"]))
    for t in [
        "网络层：提供两台主机之间的通信接口，可能经多跳链路传输。",
        "传输层：主机上一对应用程序之间通信；调用网络层接口并做必要增强。",
        "类比：主机=大学，程序=学生，消息=信件；网络层=两校快递站之间传递；传输层=把快递从发送者取走并交给对应接收者。",
    ]:
        story.append(Paragraph("• " + ki("1.3", t), styles["bullet"]))

    story.append(Paragraph("1.4 网络层尽力而为 vs 传输层能做什么", styles["h2"]))
    for t in [
        "Internet 网络层提供“尽力而为”（best-effort）：尽最大努力交付分组，但不提供承诺。",
        "不保证：交付成功、按序、数据完整、延迟、带宽等。",
        "传输层有所为：可通过差错恢复、重排序等提供可靠、按序交付。",
        "传输层有所不为：无法提供延迟保证、带宽保证等（需其它机制/上层或特殊网络）。",
    ]:
        story.append(Paragraph("• " + ki("1.4", t), styles["bullet"]))

    story.append(Paragraph("1.5 UDP 与 TCP 概览", styles["h2"]))
    story.append(Paragraph(ki("1.5", "传统 Internet 提供两种传输层协议供应用选择："), styles["body"]))
    story.append(Paragraph("• " + ki("1.5", "UDP：最低限度封装——主机-主机交付 → 进程-进程交付；单位是数据报（应用需处理报文边界）；可做报文检错。"), styles["bullet"]))
    story.append(Paragraph("• " + ki("1.5", "TCP：最低限度 + 增强——字节流（无报文边界感知）；可靠传输、流量控制、拥塞控制。"), styles["bullet"]))

    # ---- 二 ----
    story.append(Paragraph("二、端口号、复用与分用", styles["h1"]))
    story.append(hr())

    story.append(Paragraph("2.1 端口号与套接字标识", styles["h2"]))
    for t in [
        "端口号是套接字标识的一部分：每个套接字在本地关联一个端口号；端口号为 16 比特。",
        "熟知端口（well-known）：0～1023，由公共域协议使用（如 HTTP 80、SSH 22）；由 IANA 等机构管理分配。",
        "报文段中有源端口号、目的端口号两个字段。",
        "自动分配：创建套接字不指定端口，由 OS 分配——客户端常用。",
        "指定端口：创建时绑定端口；实现公共域协议的服务器应使用保留端口——服务器常用。",
    ]:
        story.append(Paragraph("• " + ki("2.1", t), styles["bullet"]))

    story.append(Paragraph("2.2 多路复用与分用", styles["h2"]))
    for t in [
        "（发送端）复用 multiplexing：传输层从多个套接字收集数据，交给网络层发送。",
        "（接收端）分用 demultiplexing：传输层将网络层收到的数据交付给正确的套接字。",
        "UDP/TCP 都基于多路复用与分用实现进程-进程数据交付。",
        "类比：收信人需唯一地址+姓名；信封写清收信信息；快递员收集/投递。",
    ]:
        story.append(Paragraph("• " + ki("2.2", t), styles["bullet"]))

    story.append(Paragraph("2.3 UDP 分用", styles["h2"]))
    for t in [
        "UDP 套接字用 〈IP地址, 端口号〉 二元组标识。",
        "收到 UDP 段后检查目的端口号，交付到具有该端口号的套接字。",
        "〈目的IP, 目的端口〉相同的 UDP 段交付同一套接字，与源地址/源端口无关。",
        "报文中的 〈源IP, 源端口〉供接收进程用来回送响应。",
    ]:
        story.append(Paragraph("• " + ki("2.3", t), styles["bullet"]))

    story.append(Paragraph("2.4 TCP 分用与两类套接字", styles["h2"]))
    for t in [
        "TCP 服务器为同时服务多客户使用两类套接字：监听套接字 + 连接套接字。",
        "监听套接字：等待连接请求，具有众所周知端口号。",
        "连接套接字：接受连接后创建，仍使用原监听端口号；每个连接套接字只与一个客户通信。",
        "连接套接字用 〈源IP, 目的IP, 源端口, 目的端口〉 四元组标识并分用。",
        "只接收匹配该四元组的报文段（源=客户、目的=服务器监听端口侧）。",
    ]:
        story.append(Paragraph("• " + ki("2.4", t), styles["bullet"]))

    story.append(Paragraph("2.5 传输粒度与报文边界；UDP/TCP 套接字对比", styles["h2"]))
    for t in [
        "UDP：以报文为单位传输，应用可感知报文边界；每次 recv 一个报文；对每个报文独立发送。",
        "TCP：字节流传输，应用感知不到报文边界；可能划分/合并；每次 recv 若干字节。",
        "UDP：一个套接字服务所有客户；TCP：一个监听套接字 + 多个连接套接字，每连接服务一客户。",
    ]:
        story.append(Paragraph("• " + ki("2.5", t), styles["bullet"]))

    # ---- 三 ----
    story.append(Paragraph("三、UDP 协议", styles["h1"]))
    story.append(hr())

    story.append(Paragraph("3.1 UDP 提供的服务", styles["h2"]))
    for t in [
        "UDP = 网络层 + 多路复用/分解 的最简单封装；主机-主机 → 进程-进程。",
        "报文完整性检查（可选）：检测并丢弃出错报文。",
        "实现要点：复用和分用（必须）；报文检错（可选）。",
        "仍不保证可靠、按序、带宽、延迟。",
    ]:
        story.append(Paragraph("• " + ki("3.1", t), styles["bullet"]))

    story.append(Paragraph("3.2 UDP 报文段结构", styles["h2"]))
    for t in [
        "报头携带协议处理信息；载荷（payload）携带上层数据。",
        "字段：源端口号、目的端口号、长度 length（报文总长度，字节）、校验和 checksum；首部共 8 字节。",
        "复用/分用靠端口号字段；检错靠长度与校验和。",
    ]:
        story.append(Paragraph("• " + ki("3.2", t), styles["bullet"]))

    story.append(Paragraph("3.3 校验和原理与计算", styles["h2"]))
    for t in [
        "发送方：把报文段看成 16-bit 整数序列，计算校验和，放入 checksum 字段。",
        "接收方：同样计算并与 checksum 比较；不等则有错，相等则认为无错（非绝对证明）。",
        "步骤：划分 16-bit → 累加；若 16 位溢出（最高位进位），将进位回卷加到低 16 位 → 最终结果取反。",
        "计算 UDP 校验和时包含：伪头 + UDP 头 + 数据；计算时 checksum 字段填 0。",
        "伪头取自 IP 头：源/目的 IP、UDP 协议号、UDP 报文段总长度——避免因 IP 地址错误等造成误投递。",
        "校验和可选；不计算则字段填 0。",
        "接收方对 UDP 报文（含校验和）及伪头求和，若为 0xFFFF 认为无错。",
    ]:
        story.append(Paragraph("• " + ki("3.3", t), styles["bullet"]))

    story.append(Paragraph("3.4 检错局限与为何仍用 checksum", styles["h2"]))
    for t in [
        "checksum 仍可能检不出错（如两整数在同一 bit 位同时 0↔1 翻转）。",
        "此时需由应用层发现、处理错误。",
        "传输层出错概率很小：链路层已处理大部分传输错误；传输层错误多来自主机软硬件故障。",
        "计算开销小，故仍广泛使用。",
    ]:
        story.append(Paragraph("• " + ki("3.4", t), styles["bullet"]))

    story.append(Paragraph("3.5 UDP 缓冲区", styles["h2"]))
    for t in [
        "常见实现（如 Linux）：无发送缓冲区、有接收缓冲区。",
        "发送：应用数据加 UDP 头后直接交网络层；长消息分片/缓冲依赖网络层、链路层。",
        "接收：每 socket 一缓冲区，可存来自不同发送方的报文；下次 recv 可能来自另一发送方——故可感知报文边界。",
    ]:
        story.append(Paragraph("• " + ki("3.5", t), styles["bullet"]))

    story.append(Paragraph("3.6 为什么需要 UDP？适用场景", styles["h2"]))
    for t in [
        "可尽快发送：无连接建立延迟；不限制发送速率（无拥塞/流量控制）；报头开销小；协议处理简单。",
        "适合：容忍丢包但对延迟敏感（如流媒体）；单次请求/响应为主（如 DNS）。",
        "若需基于 UDP 的可靠传输：由应用层自行实现可靠性。",
        "注意：部分防火墙可能仅放行少数 UDP（如 DNS），其余丢弃。",
    ]:
        story.append(Paragraph("• " + ki("3.6", t), styles["bullet"]))

    # ---- 四 易混 ----
    story.append(Paragraph("四、易混点对照", styles["h1"]))
    story.append(hr())
    rows = [
        [Paragraph("<b>对照项</b>", styles["body"]),
         Paragraph("<b>要点</b>", styles["body"])],
        [Paragraph("网络层 vs 传输层", styles["body"]),
         Paragraph(ki("4", "网络层：主机↔主机；传输层：进程↔进程（经套接字）"), styles["body"])],
        [Paragraph("UDP 标识 vs TCP 连接标识", styles["body"]),
         Paragraph(ki("4", "UDP：二元组〈IP,端口〉；TCP 连接套接字：四元组"), styles["body"])],
        [Paragraph("UDP 分用看什么", styles["body"]),
         Paragraph(ki("4", "主要看目的端口；源信息用于回信，不分用到不同 socket"), styles["body"])],
        [Paragraph("报文边界", styles["body"]),
         Paragraph(ki("4", "UDP 保留边界；TCP 字节流无边界"), styles["body"])],
        [Paragraph("传输层能否保证时延/带宽", styles["body"]),
         Paragraph(ki("4", "不能（Internet 尽力而为之上的传输层亦无法承诺）"), styles["body"])],
        [Paragraph("校验和=0", styles["body"]),
         Paragraph(ki("4", "表示未使用校验和（可选）"), styles["body"])],
        [Paragraph("伪头作用", styles["body"]),
         Paragraph(ki("4", "把 IP 地址等纳入校验，减少误投递"), styles["body"])],
    ]
    t = Table(rows, colWidths=[4.2 * cm, 12.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#2c5282")),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, -1), FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#a0aec0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 1), (-1, -1), HexColor("#f7fafc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#f7fafc"), HexColor("#edf2f7")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)

    story.append(Spacer(1, 8))
    story.append(Paragraph("五、小结（课件）", styles["h1"]))
    story.append(hr())
    for t in [
        "传输层服务：进程–进程传输；实体：套接字；协议：UDP 与 TCP。",
        "实现：通过多路复用与分用实现进程–进程传输。",
        "UDP：网络层 + 多路复用与分用；校验和可选。",
        "建议阅读：教材 3.1，3.2，3.3。",
    ]:
        story.append(Paragraph("• " + ki("5", t), styles["bullet"]))

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        f"【统计】本知识清单共整理要点条目约 {len(KNOWLEDGE_ITEMS)} 条。", styles["note"]
    ))
    return story


# ===================== 测试题 =====================
def img(path, width=16 * cm):
    return Image(path, width=width, height=width * 0.45 if "header" in path else width * 0.52)


def build_exam(styles):
    story = []
    story.append(Paragraph("计算机网络 · 测试题（含答案与详解）", styles["title"]))
    story.append(Paragraph("第三讲（1）：传输层基本概念、UDP", styles["subtitle"]))
    story.append(Paragraph(
        "说明：前半为试题，后半为答案与解析；含简单题与难题；画图题答案附示意图。", styles["tag"]
    ))
    story.append(hr())

    # ========== 试题部分 ==========
    story.append(Paragraph("【第一部分】试  题", styles["h1"]))
    story.append(hr())

    # 一、单选
    story.append(Paragraph("一、单项选择题（每题 2 分，共 16 分）", styles["h2"]))
    mcq = [
        ("1.【简单】传输层向应用程序提供的是下列哪一种抽象？",
         ["A. 主机到主机的分组交换", "B. 进程到进程的通信", "C. 比特在链路上的可靠传输", "D. 全局唯一的域名解析"],
         "简单"),
        ("2.【简单】在 TCP/IP 中，应用层与传输层之间的接口通常称为：",
         ["A. 网关", "B. 套接字（socket）", "C. 交换机端口", "D. ARP 缓存"],
         "简单"),
        ("3.【简单】熟知端口号的范围是：",
         ["A. 0～255", "B. 0～1023", "C. 1024～49151", "D. 49152～65535"],
         "简单"),
        ("4.【简单】下列哪一项是 UDP 相对 TCP 的典型优势？",
         ["A. 可靠按序交付", "B. 无连接、开销小、发送快", "C. 拥塞控制更强", "D. 保证带宽"],
         "简单"),
        ("5.【较难】关于 Internet 网络层“尽力而为”服务，下列说法正确的是：",
         ["A. 保证分组按序到达", "B. 保证延迟上界", "C. 不保证交付成功、按序、完整、延迟与带宽", "D. 保证带宽但不管延迟"],
         "较难"),
        ("6.【较难】UDP 分用时，决定将报文交付到哪个套接字的关键信息主要是：",
         ["A. 仅源端口号", "B. 目的端口号（配合本地套接字绑定）", "C. 仅源 IP 地址", "D. TCP 四元组"],
         "较难"),
        ("7.【较难】计算 UDP 校验和时，checksum 字段应：",
         ["A. 填入任意非零值", "B. 填 0 再计算", "C. 填 0xFFFF 再计算", "D. 不参与，可忽略伪头"],
         "较难"),
        ("8.【较难】下列关于传输层能力的叙述，正确的是：",
         ["A. 传输层可通过重传等提供可靠交付，也能保证端到端延迟", "B. 传输层无法提供可靠交付",
          "C. 传输层可增强可靠性/按序，但无法保证延迟与带宽", "D. 传输层可保证带宽但不能检错"],
         "较难"),
    ]
    for q, opts, _ in mcq:
        story.append(Paragraph(q, styles["q"]))
        for o in opts:
            story.append(Paragraph(o, styles["opt"]))

    # 二、多选
    story.append(Paragraph("二、多项选择题（每题 3 分，共 9 分；少选/错选不得分）", styles["h2"]))
    multi = [
        ("9.【简单】UDP 报文首部字段包括：",
         ["A. 源端口号", "B. 目的端口号", "C. 序列号", "D. 长度与校验和"]),
        ("10.【较难】下列哪些是课件中提到的需要 UDP 的原因或特点？",
         ["A. 无建立连接的延迟", "B. 不进行拥塞控制与流量控制从而不限制发送速率",
          "C. 报头开销小、协议处理简单", "D. 由传输层保证丢包重传"]),
        ("11.【较难】关于 TCP 服务器套接字，正确的有：",
         ["A. 监听套接字使用众所周知端口等待连接", "B. 连接套接字用四元组标识",
          "C. 一个 UDP 式二元组即可区分所有 TCP 连接", "D. 每个连接套接字通常只与一个客户通信"]),
    ]
    for q, opts in multi:
        story.append(Paragraph(q, styles["q"]))
        for o in opts:
            story.append(Paragraph(o, styles["opt"]))

    # 三、判断
    story.append(Paragraph("三、判断题（每题 2 分，共 10 分；正确打√，错误打×并改错）", styles["h2"]))
    tf = [
        "12.【简单】套接字是应用程序与操作系统协议栈之间的 API 接口之一。",
        "13.【简单】UDP 以字节流方式传输，应用层无法感知报文边界。",
        "14.【较难】〈目的IP, 目的端口〉相同的 UDP 报文段，即使源端口不同，也会交付给同一 UDP 套接字。",
        "15.【较难】UDP 校验和是强制必须使用的，字段不能为 0。",
        "16.【较难】传输层发生错误概率通常很高，因为链路层几乎不做检错。",
    ]
    for t in tf:
        story.append(Paragraph(t, styles["q"]))

    # 四、填空
    story.append(Paragraph("四、填空题（每空 2 分，共 16 分）", styles["h2"]))
    fills = [
        "17.【简单】端口号长度为 ____ 比特。",
        "18.【简单】HTTP 常用端口号为 ____；SSH 常用端口号为 ____。",
        "19.【简单】（发送端）从多个套接字收集数据交给网络层称为 ____；（接收端）交付到正确套接字称为 ____。",
        "20.【较难】UDP 套接字用 ____ 元组标识；TCP 连接套接字用 ____ 元组标识。",
        "21.【较难】计算 UDP 校验和时要包括 ____、UDP 头和数据三部分。",
        "22.【较难】接收方对含校验和的 UDP 报文及伪头求和，若结果为 ____，认为没有错误。",
    ]
    for t in fills:
        story.append(Paragraph(t, styles["q"]))

    # 五、简答
    story.append(Paragraph("五、简答题（共 15 分）", styles["h2"]))
    story.append(Paragraph(
        "23.【简单】（5 分）用“门/快递”类比，简述套接字、传输层、网络层各自扮演的角色。", styles["q"]
    ))
    story.append(Paragraph(
        "24.【较难】（5 分）比较 UDP 与 TCP 在“报文边界”和“服务器如何服务多客户”两方面的差异。", styles["q"]
    ))
    story.append(Paragraph(
        "25.【较难】（5 分）简述 UDP 校验和计算的主要步骤，并说明伪头的作用。", styles["q"]
    ))

    # 六、计算
    story.append(Paragraph("六、计算题（8 分）", styles["h2"]))
    story.append(Paragraph(
        "26.【较难】设两个 16-bit 整数（用二进制表示）：<br/>"
        "A = 0110011001100110<br/>B = 0101010101010101<br/>"
        "请按“相加 + 进位回卷到低 16 位 + 取反”的方法，写出：中间和（回卷后）、校验和（取反结果）。"
        "（可用十六进制作答，需写出关键步骤。）",
        styles["q"]
    ))

    # 七、画图
    story.append(Paragraph("七、画图题（共 16 分）", styles["h2"]))
    story.append(Paragraph(
        "27.【简单】（8 分）画出 UDP 报文段首部格式示意图：标明各字段名称、比特宽度，并标出 32-bit 行划分。"
        "（可在下方空白作答）",
        styles["q"]
    ))
    story.append(Spacer(1, 3.5 * cm))
    story.append(Paragraph(
        "28.【较难】（8 分）画出“多路复用/分用”示意图：至少包含两端主机、两个以上应用进程/套接字、"
        "传输层复用与分用、以及端口号在分用中的作用示意。",
        styles["q"]
    ))
    story.append(Spacer(1, 4 * cm))

    # 八、论述
    story.append(Paragraph("八、论述题（10 分）", styles["h2"]))
    story.append(Paragraph(
        "29.【难】结合课件，论述：为什么 Internet 传输层无法提供延迟/带宽保证？在此背景下，"
        "为什么仍然需要 UDP？请从网络层服务模型、传输层“有所为有所不为”、UDP 适用应用三类角度展开，"
        "并各举一例。",
        styles["q"]
    ))
    story.append(Spacer(1, 2 * cm))

    story.append(Paragraph(
        "—— 试题结束，以下为答案与详解 ——", styles["subtitle"]
    ))
    story.append(PageBreak())

    # ========== 答案部分 ==========
    story.append(Paragraph("【第二部分】答 案 与 详 解", styles["h1"]))
    story.append(hr())

    story.append(Paragraph("一、单项选择题答案", styles["h2"]))
    answers_mcq = [
        ("1", "B", "传输层提供进程到进程通信抽象；主机到主机是网络层。"),
        ("2", "B", "课件明确：应用层与传输层接口为 socket，也是应用与网络的 API。"),
        ("3", "B", "熟知端口 0～1023，如 HTTP 80、SSH 22。"),
        ("4", "B", "UDP 最低限度服务：无连接、开销小、可尽快发送；可靠/拥塞控制是 TCP 的。"),
        ("5", "C", "尽力而为：不保证交付成功、按序、完整、延迟、带宽。"),
        ("6", "B", "UDP 分用检查目的端口号；〈目的IP,目的端口〉相同则进同一套接字。"),
        ("7", "B", "计算时 checksum 字段填 0；且要包含伪头。"),
        ("8", "C", "传输层可做可靠/按序等增强，但无法保证延迟与带宽。"),
    ]
    for num, ans, exp in answers_mcq:
        story.append(Paragraph(f"{num}. 答案：{ans}", styles["ans"]))
        story.append(Paragraph(f"解析：{exp}", styles["explain"]))

    story.append(Paragraph("二、多项选择题答案", styles["h2"]))
    for num, ans, exp in [
        ("9", "ABD", "UDP 首部：源/目的端口、长度、校验和；无序列号（序列号是 TCP 的）。"),
        ("10", "ABC", "课件：无连接延迟、不限速（无拥塞/流量控制）、开销小处理简单；可靠重传不是 UDP 传输层保证。"),
        ("11", "ABD", "监听套接字+连接套接字；连接用四元组；每连接通常一客户。C 错误。"),
    ]:
        story.append(Paragraph(f"{num}. 答案：{ans}", styles["ans"]))
        story.append(Paragraph(f"解析：{exp}", styles["explain"]))

    story.append(Paragraph("三、判断题答案", styles["h2"]))
    for num, ans, exp in [
        ("12", "√", "socket 是应用与传输层/网络 API 接口。"),
        ("13", "×", "说反了：UDP 以报文为单位，可感知边界；TCP 才是字节流、无边界。"),
        ("14", "√", "UDP 分用与源地址/源端口无关，相同目的则进同一套接字。"),
        ("15", "×", "校验和可选；不计算则填 0。"),
        ("16", "×", "课件：传输层错误概率很小；链路层通常已检错/纠错大部分错误。"),
    ]:
        story.append(Paragraph(f"{num}. 答案：{ans}", styles["ans"]))
        story.append(Paragraph(f"解析：{exp}", styles["explain"]))

    story.append(Paragraph("四、填空题答案", styles["h2"]))
    for num, ans, exp in [
        ("17", "16", "端口号 16 bit。"),
        ("18", "80；22", "课件举例 HTTP 80、SSH 22。"),
        ("19", "复用（multiplexing）；分用（demultiplexing）", "发送复用、接收分用。"),
        ("20", "二；四", "UDP〈IP,端口〉；TCP 连接〈源IP,目的IP,源端口,目的端口〉。"),
        ("21", "伪头（伪首部）", "伪头+UDP头+数据。"),
        ("22", "0xFFFF（全 1）", "接收方求和得 0xFFFF 认为无错。"),
    ]:
        story.append(Paragraph(f"{num}. 答案：{ans}", styles["ans"]))
        story.append(Paragraph(f"解析：{exp}", styles["explain"]))

    story.append(Paragraph("五、简答题参考答案", styles["h2"]))
    story.append(Paragraph("23. 参考要点：", styles["ans"]))
    story.append(Paragraph(
        "• 套接字≈“门”：应用推报文出门/开门取报文，是应用与传输层 API。<br/>"
        "• 传输层≈把快递从发送学生取走并交给对应接收学生（进程级交付）。<br/>"
        "• 网络层≈两校快递站之间的多跳传递（主机级交付）。",
        styles["explain"]
    ))
    story.append(Paragraph("24. 参考要点：", styles["ans"]))
    story.append(Paragraph(
        "• 边界：UDP 报文独立、recv 一个报文、可感知边界；TCP 字节流，可能拆合，recv 若干字节、无边界。<br/>"
        "• 多客户：UDP 一个套接字服务所有客户；TCP 监听套接字 + 多个连接套接字，每连接服务一客户，用四元组分用。",
        styles["explain"]
    ))
    story.append(Paragraph("25. 参考要点：", styles["ans"]))
    story.append(Paragraph(
        "• 步骤：数据按 16-bit 划分 → 累加，溢出回卷加到低 16 位 → 取反写入 checksum；计算时该字段先填 0。<br/>"
        "• 伪头：源/目的 IP、协议号、UDP 长度等，防止 IP 地址错误等导致误投递。",
        styles["explain"]
    ))

    story.append(Paragraph("六、计算题参考答案", styles["h2"]))
    story.append(Paragraph("26. 解题步骤：", styles["ans"]))
    # 实际计算
    a = 0b0110011001100110
    b = 0b0101010101010101
    s = a + b
    carry = s >> 16
    wrapped = (s & 0xFFFF) + carry
    checksum = (~wrapped) & 0xFFFF
    story.append(Paragraph(
        f"A = 0x{a:04X}，B = 0x{b:04X}。<br/>"
        f"A+B = 0x{s:X}；若有高于 16 位的进位则回卷："
        f"低 16 位 0x{s & 0xFFFF:04X} + 进位 {carry} → 回卷和 = 0x{wrapped:04X}。<br/>"
        f"校验和 = 按位取反 = 0x{checksum:04X}。<br/>"
        "评分要点：写出相加、回卷、取反三步即可得分；进制一致即可。",
        styles["explain"]
    ))
    story.append(Image(fig_checksum_example(), width=15 * cm, height=6.2 * cm))

    story.append(Paragraph("七、画图题参考图示与要点", styles["h2"]))
    story.append(Paragraph("27. UDP 首部格式（参考图）：", styles["ans"]))
    story.append(Paragraph(
        "评分要点：源端口、目的端口、length、checksum 各 16 bit；两行 32-bit；下方 payload。",
        styles["explain"]
    ))
    story.append(Image(fig_udp_header(), width=15.5 * cm, height=5.5 * cm))

    story.append(Paragraph("28. 多路复用/分用（参考图）：", styles["ans"]))
    story.append(Paragraph(
        "评分要点：多进程/套接字；发送端复用箭头；接收端按目的端口分用；标出端口号作用。",
        styles["explain"]
    ))
    story.append(Image(fig_multiplexing(), width=15.5 * cm, height=8 * cm))
    story.append(Spacer(1, 4))
    story.append(Paragraph("补充：UDP/TCP 套接字标识对比图（便于理解分用差异）", styles["explain"]))
    story.append(Image(fig_udp_vs_tcp_socket(), width=15.5 * cm, height=7 * cm))
    story.append(Paragraph("补充：端到端传输层位置", styles["explain"]))
    story.append(Image(fig_layers_end_to_end(), width=15.5 * cm, height=6.5 * cm))

    story.append(Paragraph("八、论述题评分要点", styles["h2"]))
    story.append(Paragraph("29. 参考论述结构（评分约 10 分）：", styles["ans"]))
    story.append(Paragraph(
        "（1）网络层服务模型（约 3 分）：Internet 网络层尽力而为，不保证交付/按序/完整/延迟/带宽；"
        "端到端延迟与带宽还受路径拥塞、链路容量、排队等影响，单靠传输层无法“变出”网络所没有的保证。<br/><br/>"
        "（2）传输层有所为/有所不为（约 3 分）：可做检错、可靠重传、重排序、复用分用等；"
        "但不能承诺延迟上界与带宽——这超出了尽力而为网络上传输实体的能力边界。<br/><br/>"
        "（3）为何仍需 UDP（约 3 分）：无连接延迟、不限速、开销小、实现简单；"
        "适合延迟敏感可容忍丢包（流媒体）、或短请求响应（DNS）；可靠需求可放到应用层。<br/><br/>"
        "（4）举例与条理（约 1 分）：如 DNS 用 UDP；实时音视频宁丢包不重传等待；"
        "对比 TCP 建连与拥塞控制可能增加时延。条理清晰、紧扣课件加分。",
        styles["explain"]
    ))

    story.append(Spacer(1, 10))
    story.append(hr())
    story.append(Paragraph(
        "题量统计：单选 8 + 多选 3 + 判断 5 + 填空 6 + 简答 3 + 计算 1 + 画图 2 + 论述 1 = 共 29 题。"
        "其中标注【简单】与【较难/难】均有覆盖。",
        styles["note"]
    ))
    return story


def main():
    styles = make_styles()

    # 预生成图
    print("Generating figures...")
    fig_multiplexing()
    fig_udp_header()
    fig_udp_vs_tcp_socket()
    fig_checksum_example()
    fig_layers_end_to_end()

    kn_path = os.path.join(OUT_DIR, "知识清单.pdf")
    ex_path = os.path.join(OUT_DIR, "测试题_含答案.pdf")

    print("Building 知识清单.pdf ...")
    doc = SimpleDocTemplate(
        kn_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        title="传输层基本概念与UDP-知识清单",
    )
    doc.build(build_knowledge(styles), onFirstPage=add_page_number, onLaterPages=add_page_number)

    print("Building 测试题_含答案.pdf ...")
    doc2 = SimpleDocTemplate(
        ex_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
        title="传输层基本概念与UDP-测试题含答案",
    )
    doc2.build(build_exam(styles), onFirstPage=add_page_number, onLaterPages=add_page_number)

    # 统计
    n_items = len(KNOWLEDGE_ITEMS)
    stats = {
        "knowledge_items": n_items,
        "questions": 29,
        "by_type": {
            "单选": 8, "多选": 3, "判断": 5, "填空": 6,
            "简答": 3, "计算": 1, "画图": 2, "论述": 1,
        },
        "kn_path": kn_path,
        "ex_path": ex_path,
        "kn_size": os.path.getsize(kn_path),
        "ex_size": os.path.getsize(ex_path),
    }
    import json
    with open(os.path.join(OUT_DIR, "_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print("DONE")


if __name__ == "__main__":
    main()
