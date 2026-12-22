# -*- coding: utf-8 -*-
"""第四讲 网络层(2)协议 — 知识清单 + 测试题(含答案) PDF 生成"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, ListFlowable, ListItem, HRFlowable
)

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\13_第四讲_网络层协议"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------- fonts ----------
FONT = "MSYH"
FONT_BOLD = "MSYHBD"
for path, name in [
    (r"C:\Windows\Fonts\msyh.ttc", FONT),
    (r"C:\Windows\Fonts\msyhbd.ttc", FONT_BOLD),
]:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))
        except Exception:
            pdfmetrics.registerFont(TTFont(name, path))
if FONT_BOLD not in pdfmetrics.getRegisteredFontNames():
    FONT_BOLD = FONT

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

# ---------- colors ----------
C_PRIMARY = HexColor("#1a365d")
C_ACCENT = HexColor("#2b6cb0")
C_LIGHT = HexColor("#ebf8ff")
C_EASY = HexColor("#276749")
C_HARD = HexColor("#c53030")
C_ANS = HexColor("#744210")
C_BG = HexColor("#f7fafc")

PAGE_W, PAGE_H = A4


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CNTitle", fontName=FONT_BOLD, fontSize=18, leading=24,
        alignment=TA_CENTER, textColor=C_PRIMARY, spaceAfter=12
    ))
    styles.add(ParagraphStyle(
        name="CNH1", fontName=FONT_BOLD, fontSize=14, leading=20,
        textColor=C_PRIMARY, spaceBefore=14, spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name="CNH2", fontName=FONT_BOLD, fontSize=12, leading=17,
        textColor=C_ACCENT, spaceBefore=10, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="CNH3", fontName=FONT_BOLD, fontSize=11, leading=15,
        textColor=HexColor("#2d3748"), spaceBefore=8, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNBody", fontName=FONT, fontSize=10, leading=15,
        alignment=TA_JUSTIFY, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNBullet", fontName=FONT, fontSize=10, leading=14.5,
        leftIndent=12, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNItem", fontName=FONT, fontSize=10, leading=14.5,
        leftIndent=6, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="CNSmall", fontName=FONT, fontSize=9, leading=13,
        textColor=HexColor("#4a5568")
    ))
    styles.add(ParagraphStyle(
        name="CNQ", fontName=FONT, fontSize=10.5, leading=15.5,
        spaceBefore=6, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNAns", fontName=FONT, fontSize=10, leading=14.5,
        textColor=C_ANS, spaceAfter=3, leftIndent=6
    ))
    styles.add(ParagraphStyle(
        name="CNTag", fontName=FONT_BOLD, fontSize=9, leading=12,
        textColor=white
    ))
    styles.add(ParagraphStyle(
        name="CNCenter", fontName=FONT, fontSize=10, leading=14,
        alignment=TA_CENTER
    ))
    styles.add(ParagraphStyle(
        name="CNFooter", fontName=FONT, fontSize=8, leading=10,
        textColor=HexColor("#718096"), alignment=TA_CENTER
    ))
    return styles


S = make_styles()


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(C_PRIMARY)
    canvas.rect(0, PAGE_H - 12, PAGE_W, 12, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#e2e8f0"))
    canvas.rect(0, 0, PAGE_W, 18, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#4a5568"))
    canvas.setFont(FONT, 8)
    canvas.drawString(2 * cm, 6, "计算机网络 · 第四讲 网络层(2)协议")
    canvas.drawRightString(PAGE_W - 2 * cm, 6, f"第 {doc.page} 页")
    canvas.restoreState()


def p(text, style="CNBody"):
    return Paragraph(text.replace("\n", "<br/>"), S[style])


def h1(t):
    return Paragraph(t, S["CNH1"])


def h2(t):
    return Paragraph(t, S["CNH2"])


def h3(t):
    return Paragraph(t, S["CNH3"])


def bullet(t):
    return Paragraph("• " + t, S["CNBullet"])


def item(num, t):
    return Paragraph(f"<b>{num}.</b> {t}", S["CNItem"])


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=HexColor("#cbd5e0"), spaceBefore=4, spaceAfter=8)


def tag_table(tag, color):
    t = Table([[Paragraph(tag, S["CNTag"])]], colWidths=[2.2 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("ROUNDEDCORNERS", [3, 3, 3, 3]),
    ]))
    return t


# ===================== FIGURES =====================

def save_fig(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_ipv4_header():
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("IPv4 数据报首部格式（共至少 20 字节）", fontsize=13, pad=8)

    rows = [
        # (y, fields as (bits, label, color))
        (5, [(4, "版本\n4", "#bee3f8"), (4, "首部长度\nIHL", "#90cdf4"),
             (8, "区分服务\nTOS/DS", "#63b3ed"), (16, "总长度\n16 bit", "#4299e1")]),
        (4, [(16, "标识 Identification\n16 bit", "#c6f6d5"),
             (3, "标志\nDF/MF", "#9ae6b4"), (13, "片偏移\n13 bit", "#68d391")]),
        (3, [(8, "TTL\n8", "#fefcbf"), (8, "协议\n8", "#faf089"),
             (16, "首部校验和\n16 bit", "#f6e05e")]),
        (2, [(32, "源 IP 地址  (32 bit)", "#fed7d7")]),
        (1, [(32, "目的 IP 地址  (32 bit)", "#feb2b2")]),
        (0, [(32, "选项（可变） + 填充（补齐 4 字节整数倍）", "#e2e8f0")]),
    ]
    for y, fields in rows:
        x = 0
        for bits, label, color in fields:
            w = bits
            rect = FancyBboxPatch((x, y), w, 0.92, boxstyle="square,pad=0",
                                  facecolor=color, edgecolor="#2d3748", linewidth=0.8)
            ax.add_patch(rect)
            ax.text(x + w / 2, y + 0.46, label, ha="center", va="center",
                    fontsize=7.5, color="#1a202c")
            x += w
    # bit scale
    for i in range(0, 33, 8):
        ax.text(i, 6.05, str(i), ha="center", fontsize=7, color="#718096")
    ax.text(16, -0.55, "比特 0 ←————————————————————————————→ 31",
            ha="center", fontsize=8, color="#4a5568")
    return save_fig(fig, "ipv4_header.png")


def fig_fragmentation():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("数据报分片示例（数据 3800 字节，每片数据 ≤1400）", fontsize=12)

    # original
    ax.add_patch(FancyBboxPatch((0.3, 3.6), 9.4, 1.0, boxstyle="round,pad=0.02",
                                facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(5, 4.1, "原始数据报：首部 + 数据 3800 字节　DF=0　同一标识 ID",
            ha="center", va="center", fontsize=9)

    frags = [
        (0.3, "片1", "数据 0–1399\n偏移=0\nMF=1", "#c6f6d5"),
        (3.5, "片2", "数据 1400–2799\n偏移=175\nMF=1", "#9ae6b4"),
        (6.7, "片3", "数据 2800–3799\n偏移=350\nMF=0", "#68d391"),
    ]
    for x, title, info, c in frags:
        ax.add_patch(FancyBboxPatch((x, 1.2), 2.8, 1.8, boxstyle="round,pad=0.03",
                                    facecolor=c, edgecolor="#276749"))
        ax.text(x + 1.4, 2.6, title, ha="center", fontsize=10, fontweight="bold")
        ax.text(x + 1.4, 1.9, info, ha="center", va="center", fontsize=8)
        ax.annotate("", xy=(x + 1.4, 3.05), xytext=(5, 3.55),
                    arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1))

    ax.text(5, 0.5,
            "偏移单位=8 字节：1400/8=175，2800/8=350　|　仅在目的端重组　|　片共享同一标识",
            ha="center", fontsize=8, color="#2d3748",
            bbox=dict(boxstyle="round", facecolor="#edf2f7", edgecolor="#a0aec0"))
    return save_fig(fig, "fragmentation.png")


def fig_cidr_lpm():
    fig, ax = plt.subplots(figsize=(9, 3.5))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.set_title("最长前缀匹配（Longest Prefix Match）示意", fontsize=12)

    rows = [
        ("200.23.16.0/21", "出接口 0", "#bee3f8"),
        ("200.23.24.0/24", "出接口 1（更具体）", "#90cdf4"),
        ("200.23.24.0/21", "出接口 2", "#63b3ed"),
        ("0.0.0.0/0", "出接口 3（默认）", "#e2e8f0"),
    ]
    for i, (pref, iface, c) in enumerate(rows):
        y = 3.2 - i * 0.7
        ax.add_patch(FancyBboxPatch((0.5, y), 5.5, 0.55, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#2c5282"))
        ax.text(3.25, y + 0.27, f"{pref}  →  {iface}", ha="center", va="center", fontsize=9)

    ax.add_patch(FancyBboxPatch((6.3, 1.8), 3.4, 1.6, boxstyle="round,pad=0.03",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(8, 3.05, "示例", ha="center", fontsize=9, fontweight="bold")
    ax.text(8, 2.5, "200.23.22.161 → 口0\n(/21 匹配)", ha="center", fontsize=8)
    ax.text(8, 1.95, "200.23.24.170 → 口1\n(/24 最长匹配)", ha="center", fontsize=8)
    return save_fig(fig, "cidr_lpm.png")


def fig_arp():
    fig, ax = plt.subplots(figsize=(9.5, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("ARP 地址解析过程", fontsize=12)

    hosts = [("A\n209.0.0.5", 1.5), ("X", 3.5), ("Y", 5.5), ("B\n209.0.0.6", 7.5), ("Z", 9.0)]
    for name, x in hosts:
        ax.add_patch(plt.Circle((x, 3.8), 0.45, facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(x, 3.8, name, ha="center", va="center", fontsize=7.5)

    # broadcast arrows
    ax.annotate("", xy=(7.5, 3.2), xytext=(1.5, 3.2),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.5,
                                connectionstyle="arc3,rad=-0.15"))
    ax.text(4.5, 2.55, "① ARP 请求（广播）：谁是 209.0.0.6？\n源MAC=A，目标MAC=FF:FF:FF:FF:FF:FF",
            ha="center", fontsize=8, color="#c53030")

    ax.annotate("", xy=(1.5, 2.0), xytext=(7.5, 2.0),
                arrowprops=dict(arrowstyle="->", color="#276749", lw=1.5))
    ax.text(4.5, 1.5, "② ARP 响应（单播）：我是 209.0.0.6，MAC=08-00-2B-00-EE-0A",
            ha="center", fontsize=8, color="#276749")

    ax.text(5, 0.5, "A 将映射写入 ARP 表缓存，超时后删除；ARP 无状态 → 存在 ARP Spoofing 风险",
            ha="center", fontsize=8,
            bbox=dict(boxstyle="round", facecolor="#fff5f5", edgecolor="#fc8181"))
    return save_fig(fig, "arp.png")


def fig_dhcp():
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("DHCP 四步交互（UDP 68 <-> 67）", fontsize=12)

    ax.add_patch(FancyBboxPatch((0.5, 0.5), 1.8, 5.0, boxstyle="round,pad=0.02",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(1.4, 5.2, "客户端\n:68", ha="center", fontsize=9, fontweight="bold")
    ax.add_patch(FancyBboxPatch((5.7, 0.5), 1.8, 5.0, boxstyle="round,pad=0.02",
                                facecolor="#f0fff4", edgecolor="#276749"))
    ax.text(6.6, 5.2, "服务器\n:67", ha="center", fontsize=9, fontweight="bold")

    steps = [
        (4.3, "① DISCOVER（广播）\n源IP 0.0.0.0 → 255.255.255.255", "#c53030", True),
        (3.2, "② OFFER（广播/单播）\n提供候选 IP + 掩码/网关/DNS", "#2b6cb0", False),
        (2.1, "③ REQUEST（广播）\n选定某服务器提供的地址", "#c53030", True),
        (1.0, "④ ACK（广播/单播）\n确认租约，配置生效", "#2b6cb0", False),
    ]
    for y, txt, color, left_to_right in steps:
        if left_to_right:
            ax.annotate("", xy=(5.6, y + 0.25), xytext=(2.4, y + 0.25),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        else:
            ax.annotate("", xy=(2.4, y + 0.25), xytext=(5.6, y + 0.25),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        ax.text(4, y + 0.55, txt, ha="center", fontsize=7.5, color=color)
    return save_fig(fig, "dhcp.png")


def fig_nat():
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("NAT 地址/端口转换示意", fontsize=12)

    # LAN
    ax.add_patch(FancyBboxPatch((0.3, 0.8), 3.5, 3.5, boxstyle="round,pad=0.03",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(2.05, 4.0, "本地网络 10.0.0.0/24", ha="center", fontsize=9, fontweight="bold")
    for i, ip in enumerate(["10.0.0.1", "10.0.0.2", "10.0.0.3"]):
        ax.add_patch(plt.Circle((1.0 + i * 1.1, 2.5), 0.35, facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(1.0 + i * 1.1, 2.5, ip.split(".")[-1], ha="center", va="center", fontsize=8)
        ax.text(1.0 + i * 1.1, 1.9, ip, ha="center", fontsize=6.5)

    # NAT box
    ax.add_patch(FancyBboxPatch((4.3, 1.5), 3.4, 2.2, boxstyle="round,pad=0.03",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(6.0, 3.4, "NAT 路由器", ha="center", fontsize=9, fontweight="bold")
    ax.text(6.0, 2.7, "公网 IP: 138.76.29.7", ha="center", fontsize=8)
    ax.text(6.0, 2.1, "转换表:\n(10.0.0.1,3345)<->(138.76.29.7,5001)",
            ha="center", fontsize=7)

    # Internet
    ax.add_patch(FancyBboxPatch((8.3, 1.5), 3.3, 2.2, boxstyle="round,pad=0.03",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(9.95, 2.8, "Internet\n看到统一源地址\n138.76.29.7 + 新端口",
            ha="center", va="center", fontsize=8)

    ax.annotate("", xy=(4.3, 2.6), xytext=(3.8, 2.6),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.2))
    ax.annotate("", xy=(8.3, 2.6), xytext=(7.7, 2.6),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.2))
    ax.text(6, 0.4, "出站：替换源 IP/端口；入站：按表还原目的 IP/端口　|　一公网地址可支持 60000+ 并发",
            ha="center", fontsize=7.5, color="#4a5568")
    return save_fig(fig, "nat.png")


def fig_traceroute():
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("Traceroute / Tracert 原理（TTL 递增 + ICMP）", fontsize=12)

    nodes = [("源主机", 1.0), ("R1", 3.2), ("R2", 5.4), ("R3", 7.6), ("目的", 9.8)]
    for name, x in nodes:
        ax.add_patch(FancyBboxPatch((x - 0.55, 2.3), 1.1, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(x, 2.65, name, ha="center", va="center", fontsize=8)
    for i in range(len(nodes) - 1):
        ax.annotate("", xy=(nodes[i + 1][1] - 0.55, 2.65),
                    xytext=(nodes[i][1] + 0.55, 2.65),
                    arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.2))

    probes = [
        (1.0, 3.2, "探1 TTL=1", "ICMP 11/0\nTTL 过期"),
        (1.0, 5.4, "探2 TTL=2", "ICMP 11/0"),
        (1.0, 9.8, "探n 到达", "ICMP 3/3\n端口不可达"),
    ]
    ax.text(1.0, 1.5, "发送 UDP 探测\n(不可能端口)", ha="center", fontsize=7, color="#c53030")
    ax.annotate("", xy=(3.2, 2.2), xytext=(1.5, 1.7),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1))
    ax.text(3.2, 1.2, "R1 丢弃并回\nICMP Type11 Code0", ha="center", fontsize=7, color="#276749")
    ax.text(9.8, 1.2, "目的回\nICMP 端口不可达\n→ 停止", ha="center", fontsize=7, color="#744210")
    ax.text(5.5, 0.35, "对每一跳通常发 3 次探测以测 RTT；路径上路由器地址 = ICMP 报文源 IP",
            ha="center", fontsize=7.5, color="#4a5568")
    return save_fig(fig, "traceroute.png")


def fig_cross_subnet():
    fig, ax = plt.subplots(figsize=(9.5, 3.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.5)
    ax.axis("off")
    ax.set_title("跨子网转发：A → 网关 R → E（IP 不变，MAC 逐跳变）", fontsize=11)

    # subnet1
    ax.add_patch(FancyBboxPatch((0.3, 1.0), 4.0, 2.8, boxstyle="round,pad=0.03",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(2.3, 3.5, "223.1.1.0/24", ha="center", fontsize=8, fontweight="bold")
    for (name, ip, x) in [("A", "223.1.1.1", 1.0), ("B", "223.1.1.2", 2.3)]:
        ax.add_patch(plt.Circle((x, 2.3), 0.35, facecolor="#bee3f8", edgecolor="#2b6cb0"))
        ax.text(x, 2.3, name, ha="center", va="center", fontsize=8)
        ax.text(x, 1.7, ip, ha="center", fontsize=6.5)

    ax.add_patch(FancyBboxPatch((3.3, 1.8), 0.9, 1.2, boxstyle="round,pad=0.02",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(3.75, 2.4, "R\n网关", ha="center", va="center", fontsize=7)

    # subnet2
    ax.add_patch(FancyBboxPatch((5.5, 1.0), 4.0, 2.8, boxstyle="round,pad=0.03",
                                facecolor="#f0fff4", edgecolor="#276749"))
    ax.text(7.5, 3.5, "223.1.2.0/24", ha="center", fontsize=8, fontweight="bold")
    ax.add_patch(plt.Circle((7.5, 2.3), 0.35, facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(7.5, 2.3, "E", ha="center", va="center", fontsize=8)
    ax.text(7.5, 1.7, "223.1.2.2", ha="center", fontsize=6.5)

    ax.annotate("", xy=(5.5, 2.4), xytext=(4.2, 2.4),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.5))
    ax.text(5, 0.45, "① A 用 ARP 得 R 的 MAC → 帧目的=R　② R 查表，再 ARP 得 E 的 MAC 转发　③ IP 源/目的全程不变",
            ha="center", fontsize=7.5)
    return save_fig(fig, "cross_subnet.png")


def fig_subnet_example():
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.set_title("子网示例：主机位 n=6 → 可用主机 2^6 - 2 = 62", fontsize=11)

    ax.add_patch(FancyBboxPatch((0.5, 0.8), 9, 1.6, boxstyle="round,pad=0.02",
                                facecolor="#edf2f7", edgecolor="#4a5568"))
    # bar for network / host
    ax.add_patch(Rectangle((1, 1.5), 5.5, 0.6, facecolor="#4299e1", edgecolor="black"))
    ax.add_patch(Rectangle((6.5, 1.5), 2.5, 0.6, facecolor="#f6e05e", edgecolor="black"))
    ax.text(3.75, 1.8, "网络前缀 /26", ha="center", va="center", fontsize=9, color="white")
    ax.text(7.75, 1.8, "主机位 6 bit", ha="center", va="center", fontsize=9)

    ax.text(5, 0.4, "子网地址=主机位全0（如 172.16.2.128）　广播=主机位全1（如 172.16.2.191）\n可分配：.129 ~ .190",
            ha="center", fontsize=8)
    return save_fig(fig, "subnet_ex.png")


# ===================== KNOWLEDGE PDF =====================

def build_knowledge():
    path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.5 * cm
    )
    story = []
    entry_count = [0]

    def entry(title, bullets):
        entry_count[0] += 1
        story.append(Paragraph(f"<b>【{entry_count[0]:02d}】{title}</b>", S["CNH3"]))
        for b in bullets:
            story.append(bullet(b))
        story.append(Spacer(1, 3))

    story.append(Paragraph("计算机网络 · 知识清单", S["CNTitle"]))
    story.append(Paragraph("第四讲　网络层（2）协议 — IPv4 / ARP / DHCP / NAT / ICMP", S["CNCenter"]))
    story.append(Paragraph("依据课件：第四讲_网络层(2)协议.pptx　|　教材：4.3，5.6，6.4.1", S["CNSmall"]))
    story.append(hr())

    # ---- 1 IPv4 ----
    story.append(h1("一、IPv4 协议概览"))
    entry("IPv4 定位与两大基本功能", [
        "IPv4（Internet Protocol version 4）是无连接的网际协议，是互联网核心，其后继为 IPv6。",
        "两大基本功能：① <b>寻址（addressing）</b>——支撑路由与转发；② <b>分片（fragmentation）</b>——适配不同链路 MTU。",
        "规范：RFC 791。",
    ])
    entry("网络层基本功能 ↔ 首部字段对应", [
        "多跳送达目的端 → <b>目的 IP 地址</b>；标明发送端 → <b>源 IP 地址</b>。",
        "提交上层协议（TCP/UDP/ICMP…）→ <b>协议</b>字段。",
        "解决 MTU 限制 → <b>标识、标志、片偏移</b>；防环 → <b>TTL</b>；防首部错误 → <b>首部校验和</b>。",
    ])

    story.append(h1("二、IPv4 数据报格式"))
    entry("首部固定字段（前 20 字节）", [
        "<b>版本</b> 4 bit：协议版本（IPv4=4）。",
        "<b>首部长度 IHL</b> 4 bit：以 4 字节为单位；无选项时 IHL=5 → 20 字节。",
        "<b>区分服务</b> 8 bit：一般少用（TOS/DSCP）。",
        "<b>总长度</b> 16 bit：整报最大 2¹⁶−1=65535 字节。",
        "<b>标识</b> 16 bit：同源数据报计数；分片后各片共享同一标识以便重组。",
        "<b>标志</b> 3 bit：有效位含 <b>DF</b>（禁止分片，0=允许）与 <b>MF</b>（1=后面还有片，0=最后一片）。",
        "<b>片偏移</b> 13 bit：本片数据相对原始数据起始位置，单位为 <b>8 字节</b>。",
        "<b>TTL</b> 8 bit：跳数限制，每过一路由器减 1，到 0 丢弃。",
        "<b>协议</b> 8 bit：上层协议号（如 TCP=6，UDP=17，ICMP=1）。",
        "<b>首部校验和</b> 16 bit：仅校验首部，不含数据。",
        "<b>源/目的地址</b> 各 32 bit。",
        "<b>选项</b>可变长（安全、路由、时间戳等）+ <b>填充</b>使首部长度为 4 字节整数倍。",
    ])
    story.append(p("IPv4 首部字段结构图："))
    story.append(Image(fig_ipv4_header(), width=16.5 * cm, height=6.2 * cm))
    entry_count[0] += 1
    story.append(Paragraph(f"<b>【{entry_count[0]:02d}】IPv4 首部字段示意图（上图）</b>", S["CNH3"]))
    story.append(bullet("复习时对照各字段位宽与含义；注意片偏移以 8 字节为单位、校验和只覆盖首部。"))

    story.append(h1("三、数据报分片与重组"))
    entry("MTU 与分片策略", [
        "<b>链路 MTU</b>：单段链路最大传输单元；<b>路径 MTU</b>：整条路径上最小链路 MTU。",
        "允许途中分片：按下一跳 MTU 分片；不允许途中分片：发出长度 ≤ 路径 MTU（依赖路径 MTU 发现）。",
        "重组：途中重组极难；Internet 采用 <b>目的端重组</b>。",
        "重组所需：原始编号（标识）、片偏移、是否收齐（MF 与长度信息）。",
    ])
    entry("分片位置与 IPv4/IPv6 差异要点", [
        "分片可发生在源端或中间路由器。",
        "无论是否途中分片，IPv4 只在目的端系统重组。",
        "IPv6 分片机制有较大变化（课件提示，本讲以 IPv4 为主）。",
    ])
    story.append(Image(fig_fragmentation(), width=16.5 * cm, height=6.8 * cm))
    entry_count[0] += 1
    story.append(Paragraph(f"<b>【{entry_count[0]:02d}】分片数值示例（课件：3800 字节数据）</b>", S["CNH3"]))
    for b in [
        "片1：字节 0–1399，偏移=0/8=0，MF=1；片2：1400–2799，偏移=175，MF=1；片3：2800–3799，偏移=350，MF=0。",
        "各片与原始报文共享同一 IP 标识；DF=0 表示允许分片。",
    ]:
        story.append(bullet(b))

    story.append(h1("四、IP 地址、子网与 CIDR"))
    entry("网络接口与地址分配", [
        "接口（interface）：主机/路由器与物理链路之间的模块；路由器多接口，主机通常 1–2 个。",
        "<b>IP 地址按接口分配</b>（非“按设备”唯一一个）。",
        "接口间通过链路层技术互联。",
    ])
    entry("IP 地址结构与表示", [
        "每接口唯一 32 位标识；书写用 <b>点分十进制</b>（每段 0–255）。",
        "结构：<b>网络号（网络前缀）+ 主机号</b>。",
        "网络号相同的连续地址空间称为前缀；同网络地址的接口构成 <b>子网</b>。",
        "子网内可用链路层通信，无需网络层路由。",
    ])
    entry("子网掩码与可分配地址", [
        "子网掩码 32 bit：1=网络位，0=主机位，与 IP 一一对应。",
        "主机位全 0 → 子网/网络地址；全 1 → 定向广播地址；可分配主机数 = 2ⁿ−2（n=主机位数）。",
        "例：主机位 n=6 → 62 个可用主机地址。",
        "子网由接口组成，与设备边界无关：一设备多接口可属不同子网；一子网接口可来自不同设备。",
    ])
    story.append(Image(fig_subnet_example(), width=14 * cm, height=4.5 * cm))
    entry("特殊 IP 地址", [
        "全 0 网络地址：启动时临时通信（主机地址）。",
        "全 0 主机地址：指网络本身（网络号）。",
        "全 1 主机地址：子网定向广播。",
        "255.255.255.255：本地有限广播（无需知道本地网络号）。",
        "127.0.0.0/8：回环，测试本机协议栈（常用 127.0.0.1）；浪费约 1700 万地址。",
    ])
    entry("分类编址 vs CIDR", [
        "分类编址：A/B/C/D/E，网络号长度固定，难适应现代部署；课程后续聚焦无类。",
        "<b>CIDR</b>：网络前缀任意长度；斜线记法 a.b.c.d/n（n=前缀位数）。",
    ])
    entry("地址聚合 / 路由聚合", [
        "CIDR 子网可再分子网；对外可只通告一个较大前缀（聚合）。",
        "迁移时可不改自身地址，只改路由规则。",
        "聚合后可能出现多条匹配 → 需 <b>最长前缀匹配</b>。",
    ])
    story.append(Image(fig_cidr_lpm(), width=15 * cm, height=5.5 * cm))
    entry_count[0] += 1
    story.append(Paragraph(f"<b>【{entry_count[0]:02d}】最长前缀匹配</b>", S["CNH3"]))
    for b in [
        "目的 IP 与多个前缀匹配时，选掩码最长（最具体）的表项。",
        "用于转发表匹配，也用于安全规则等。",
        "课件例：200.23.22.161 → /21 → 接口0；200.23.24.170 → /24 优于 /21 → 接口1。",
    ]:
        story.append(bullet(b))

    story.append(h1("五、IP 包转发（子网内 / 跨子网）"))
    entry("子网内 vs 跨子网", [
        "最长前缀匹配把包送到正确子网后，子网内常用方法：按目的 <b>MAC</b> 由链路层交换机转发（成本低、管理简单、规模有限）。",
        "也可在子网内继续对主机做最长前缀匹配（网络层路由器），但不常用。",
        "同子网：封装帧时填本端与对端 MAC；跨子网：发往默认网关，由路由器按目的 IP 转发。",
    ])
    entry("IP 与 MAC 的关系", [
        "IP 在 IP 首部，MAC 在帧首部；跨多跳时 <b>IP 源/目的不变，MAC 逐跳改变</b>。",
        "转发决策在网络层看 IP；在链路上实际投递看 MAC。",
    ])
    story.append(Image(fig_cross_subnet(), width=15.5 * cm, height=5.8 * cm))
    entry_count[0] += 1
    story.append(Paragraph(f"<b>【{entry_count[0]:02d}】跨子网完整过程（A→R→E）</b>", S["CNH3"]))
    for b in [
        "A 查路由表得网关 R 的 IP；ARP 得 R 的 MAC；帧目的=R，内嵌 A→E 的 IP 包。",
        "R 收帧后查转发表，必要时再 ARP，改写帧 MAC 后转发；IP 地址字段不变。",
    ]:
        story.append(bullet(b))

    story.append(h1("六、ARP 地址解析协议"))
    entry("ARP 作用与流程", [
        "已知同网段目标 IP，求其 MAC；先查本地 ARP 缓存。",
        "未命中则广播 ARP 请求；目标单播 ARP 响应；请求方可缓存映射，超时删除。",
        "局域网上所有节点都能收到 ARP 请求广播。",
    ])
    story.append(Image(fig_arp(), width=15.5 * cm, height=6.2 * cm))
    entry("ARP 安全：Spoofing", [
        "攻击者可伪造任意源 IP/MAC 发送 ARP 请求或响应。",
        "ARP <b>无状态</b>：即使未发过请求，收到响应也会更新 ARP 表 → 流量被劫持。",
        "攻击者可再开启转发，形成中间人。",
    ])

    story.append(h1("七、DHCP 动态主机配置"))
    entry("地址如何获得", [
        "公有地址全球唯一，由 ICANN → ISP → 机构逐级分配。",
        "静态：手工配置（路由器、服务器）；动态：DHCP 等，便于移动与地址复用，可续租。",
    ])
    entry("DHCP 架构", [
        "C/S 模式；基于 UDP；服务器端口 <b>67</b>，客户端端口 <b>68</b>。",
        "除 IP 外常下发：默认网关、DNS、子网掩码。",
    ])
    entry("四步交互与报文地址特征", [
        "DISCOVER → OFFER → REQUEST → ACK。",
        "Discover/Request：源 MAC=主机，目的 MAC=全 FF；源 IP=0.0.0.0，目的=255.255.255.255（广播）。",
        "Offer/Ack：源为服务器或中继；目的可为广播或准备分配的 IP（单播）。",
    ])
    story.append(Image(fig_dhcp(), width=14 * cm, height=7.2 * cm))
    entry("DHCP 安全问题", [
        "<b>耗竭攻击</b>：短时间大量请求占尽地址池 → 合法主机无法获址。",
        "<b>流氓 DHCP</b>：常在耗竭后出现，下发假 DNS/网关，劫持流量。",
    ])

    story.append(h1("八、NAT 网络地址转换"))
    entry("动机与私有地址", [
        "缓解 IPv4 地址不足：私有地址 ↔ 公有地址转换。",
        "私有网段：10.0.0.0/8；172.16.0.0–172.31.255.255；192.168.0.0/16。",
        "（课件笔误 172.31.255.555 应按标准为 255。）",
    ])
    entry("工作机制", [
        "出站：源（私有 IP, port）→（NAT 公网 IP, 新 port），写入转换表。",
        "入站：按表把（NAT IP, 新 port）还原为（私有 IP, port）。",
        "本地多主机对外可呈现同一公网 IP，靠不同端口区分。",
        "按上层协议（TCP/UDP）管理表项；16 bit 端口 → 单 WAN 地址约 60000+ 并发连接。",
    ])
    story.append(Image(fig_nat(), width=16 * cm, height=5.8 * cm))
    entry("NAT 优缺点", [
        "优点：省合法地址、减冲突、灵活上网、隐藏内网结构。",
        "缺点：破坏严格分层（路由器碰传输层端口）、破坏端到端模型；难处理 IP 首部加密；P2P 等需专门考虑 NAT 穿越。",
    ])

    story.append(h1("九、ICMP、Ping 与 Traceroute"))
    entry("ICMP 定位", [
        "互联网控制报文协议：报告差错与异常；主机/路由器网络层信息通信。",
        "封装在 IP 中，上层协议号 = <b>1</b>。",
        "两大类：差错报告报文；询问报文（如 Echo 请求/应答）。",
        "公共头部前 4 字节：类型、代码、检验和；后续随类型变化。",
    ])
    entry("常见类型/代码（课件表）", [
        "类型3：目的不可达（码0网络/1主机/2协议/3端口/6网络未知/7主机未知）。",
        "类型5 码0：重定向；类型11 码0：TTL 过期；类型12 码0：IP 首部损坏。",
        "类型8/0：Echo 请求/应答（Ping）；13/14：时间戳请求/应答。",
        "RFC 6633：类型 4、9、10、15–18 等已不再使用。",
    ])
    entry("Ping", [
        "测连通性；用 ICMP Echo 请求/应答；可观察往返时延、剩余 TTL（推断大致跳数/OS 默认 TTL）。",
    ])
    entry("Traceroute / Tracert", [
        "发一系列 UDP（故意用不可能端口），TTL=1,2,3…",
        "第 n 跳路由器因 TTL 到期丢弃，回 ICMP 类型11 码0；其源 IP 即该路由器地址。",
        "到达目的后因端口不可达回 ICMP 类型3 码3 → 停止。",
        "通常每跳探测 3 次以测 RTT。",
    ])
    story.append(Image(fig_traceroute(), width=16 * cm, height=5.5 * cm))

    story.append(h1("十、本讲知识结构速记"))
    entry_count[0] += 1
    story.append(Paragraph(f"<b>【{entry_count[0]:02d}】复习主线</b>", S["CNH3"]))
    for b in [
        "IPv4 首部字段 → 分片/重组 → 地址与 CIDR/最长前缀 → 子网内 MAC 转发 + 跨子网经网关。",
        "ARP 解析同网段 MAC；DHCP 动态配置；NAT 私网复用公网；ICMP 支撑 Ping/Tracert 诊断。",
        "安全点：ARP Spoofing；DHCP 耗竭与流氓服务器。",
    ]:
        story.append(bullet(b))

    story.append(Spacer(1, 12))
    story.append(hr())
    story.append(Paragraph(
        f"本知识清单共 <b>{entry_count[0]}</b> 个知识条目（含图示条目）。紧扣课件目录：IPv4 协议格式与分片、IP 地址、ARP、DHCP、NAT、ICMP。",
        S["CNBody"]
    ))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, entry_count[0]


# ===================== TEST PDF =====================

QUESTIONS = []  # filled below for counting


def q_block(story, qid, level, qtype, stem, options=None, extra=None):
    color = C_EASY if level == "简单" else C_HARD
    head = Table([
        [tag_table(level, color),
         Paragraph(f"<b>第 {qid} 题</b>　[{qtype}]", S["CNQ"])]
    ], colWidths=[2.4 * cm, 14 * cm])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    block = [head, Paragraph(stem, S["CNQ"])]
    if options:
        for o in options:
            block.append(Paragraph(o, S["CNBullet"]))
    if extra:
        block.extend(extra)
    block.append(Spacer(1, 6))
    story.append(KeepTogether(block))


def ans_block(story, qid, level, answer, analysis, images=None):
    color = C_EASY if level == "简单" else C_HARD
    story.append(tag_table(f"答案 {qid}", C_ANS))
    story.append(Spacer(1, 3))
    story.append(Paragraph(f"<b>【答案】</b>{answer}", S["CNAns"]))
    story.append(Paragraph(f"<b>【解析】</b>{analysis}", S["CNAns"]))
    if images:
        for im, w, h in images:
            story.append(Spacer(1, 4))
            story.append(Image(im, width=w, height=h))
    story.append(Spacer(1, 8))
    story.append(hr())


def build_test():
    path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.5 * cm
    )
    story = []

    # pre-generate answer figures
    f_hdr = fig_ipv4_header()
    f_frag = fig_fragmentation()
    f_arp = fig_arp()
    f_dhcp = fig_dhcp()
    f_nat = fig_nat()
    f_tr = fig_traceroute()
    f_cross = fig_cross_subnet()
    f_lpm = fig_cidr_lpm()
    f_sub = fig_subnet_example()

    story.append(Paragraph("计算机网络 · 测试题（含答案与详解）", S["CNTitle"]))
    story.append(Paragraph("第四讲　网络层（2）协议", S["CNCenter"]))
    story.append(Paragraph(
        "题型：单选 / 多选 / 判断 / 填空 / 计算 / 画图 / 简答 / 论述　|　难度：简单 + 困难",
        S["CNSmall"]
    ))
    story.append(hr())
    story.append(h1("第一部分　试题"))

    # ===== Q1 =====
    q_block(story, 1, "简单", "单选题",
            "IPv4 协议的两大基本功能是：",
            ["A. 拥塞控制与流量控制", "B. 寻址与分片", "C. 加密与认证", "D. 三次握手与四次挥手"])
    # ===== Q2 =====
    q_block(story, 2, "简单", "单选题",
            "IPv4 首部中“片偏移”字段的单位是：",
            ["A. 1 字节", "B. 4 字节", "C. 8 字节", "D. 16 字节"])
    # ===== Q3 =====
    q_block(story, 3, "简单", "判断题",
            "IPv4 首部校验和覆盖首部与数据部分。　　（　　）")
    # ===== Q4 =====
    q_block(story, 4, "简单", "单选题",
            "IP 数据报在 Internet 中分片后，重组发生在：",
            ["A. 每一跳路由器", "B. 路径中 MTU 最小的路由器", "C. 目的端系统", "D. 默认网关"])
    # ===== Q5 =====
    q_block(story, 5, "简单", "填空题",
            "点分十进制 IP 地址由网络号与______组成；CIDR 斜线记法中“/24”表示网络前缀占______位。")
    # ===== Q6 =====
    q_block(story, 6, "简单", "单选题",
            "地址 255.255.255.255 的用途是：",
            ["A. 回环测试", "B. 定向广播", "C. 本地有限广播", "D. 表示网络本身"])
    # ===== Q7 =====
    q_block(story, 7, "简单", "判断题",
            "子网由主机/路由器整机划分，同一设备的所有接口必须属于同一子网。　　（　　）")
    # ===== Q8 =====
    q_block(story, 8, "简单", "单选题",
            "ARP 请求在局域网上的传输形式通常是：",
            ["A. 单播", "B. 组播", "C. 广播", "D. 任播"])
    # ===== Q9 =====
    q_block(story, 9, "简单", "填空题",
            "DHCP 基于 UDP，服务器端口为______，客户端端口为______。")
    # ===== Q10 =====
    q_block(story, 10, "简单", "单选题",
            "ICMP 封装在 IP 数据报中时，IP 首部“协议”字段值为：",
            ["A. 1", "B. 6", "C. 17", "D. 89"])
    # ===== Q11 =====
    q_block(story, 11, "简单", "多选题",
            "下列属于私有 IP 地址范围的有：",
            ["A. 10.0.0.0—10.255.255.255", "B. 172.16.0.0—172.31.255.255",
             "C. 192.168.0.0—192.168.255.255", "D. 127.0.0.0—127.255.255.255"])
    # ===== Q12 =====
    q_block(story, 12, "简单", "判断题",
            "跨多跳转发时，IP 数据报中的源/目的 IP 地址通常保持不变，而帧中的 MAC 地址逐跳改变。　　（　　）")

    story.append(h2("困难题"))

    # ===== Q13 =====
    q_block(story, 13, "困难", "计算题",
            "某原始 IPv4 数据报数据部分共 3800 字节，沿途需按每片数据最多 1400 字节分片，DF=0。"
            "请给出 3 个分片各自的：数据字节范围、片偏移、MF 值，并说明各片标识字段的关系。")
    # ===== Q14 =====
    q_block(story, 14, "困难", "计算题",
            "某子网掩码使主机位为 6 bit。求：(1) 可分配主机数；(2) 若子网地址为 172.16.2.128，"
            "广播地址与可分配主机地址范围。")
    # ===== Q15 =====
    q_block(story, 15, "困难", "计算/分析题",
            "转发表含：200.23.16.0/21→口0；200.23.24.0/24→口1；200.23.24.0/21→口2；默认→口3。"
            "分别给出目的地址 200.23.22.161 与 200.23.24.170 的出接口，并简述理由。")
    # ===== Q16 =====
    q_block(story, 16, "困难", "画图题",
            "请画出 IPv4 数据报首部主要字段的布局图（标明关键字段名称与大致位宽），"
            "并标注与分片相关的三个字段。")
    # ===== Q17 =====
    q_block(story, 17, "困难", "画图题",
            "主机 A（209.0.0.5）欲获知同网段主机 B（209.0.0.6）的 MAC。"
            "请画出 ARP 请求与响应的交互示意图，并标注广播/单播。")
    # ===== Q18 =====
    q_block(story, 18, "困难", "画图题",
            "画出 DHCP 四步交互时序（DISCOVER/OFFER/REQUEST/ACK），注明客户端与服务器 UDP 端口。")
    # ===== Q19 =====
    q_block(story, 19, "困难", "画图/流程题",
            "画图说明 NAT 出站与入站如何改写地址/端口，并写出转换表表项的一般形式。")
    # ===== Q20 =====
    q_block(story, 20, "困难", "画图/原理题",
            "用图说明 Traceroute 如何通过递增 TTL 与 ICMP 报文发现路径上各路由器，并写明停止条件。")
    # ===== Q21 =====
    q_block(story, 21, "困难", "综合流程题",
            "主机 A 与主机 E 分属 223.1.1.0/24 与 223.1.2.0/24，经路由器 R 相连。"
            "叙述 A 向 E 发送 IP 包的完整步骤（含 ARP 与 MAC 变化）。可附图。")
    # ===== Q22 =====
    q_block(story, 22, "困难", "简答题",
            "比较子网内转发与跨子网转发在“依据的地址类型、所用设备/协议”上的差异。")
    # ===== Q23 =====
    q_block(story, 23, "困难", "论述题",
            "论述 NAT 的主要优点与对网络体系结构的负面影响，并说明为何 P2P 应用需要额外考虑 NAT。")
    # ===== Q24 =====
    q_block(story, 24, "困难", "论述题",
            "结合 ARP Spoofing 与 DHCP 耗竭/流氓 DHCP，论述链路本地配置平面的安全隐患及为何“无状态/广播”会放大风险。")
    # ===== Q25 =====
    q_block(story, 25, "困难", "综合分析题",
            "说明：为何 CIDR 地址聚合之后必须配合最长前缀匹配？若只用“任意匹配一条”会导致什么问题？"
            "请结合课件中 Organization 从 Fly-By-Night-ISP 迁到 ISPs-R-Us 且通告 200.23.18.0/23 的场景分析。")

    n_questions = 25
    story.append(PageBreak())
    story.append(h1("第二部分　答案与详细解析"))
    story.append(Paragraph("画图题均给出参考图；请对照步骤理解，勿死记坐标。", S["CNSmall"]))
    story.append(hr())

    ans_block(story, 1, "简单", "B",
              "课件明确：IPv4 执行寻址（用于路由转发）与分片两大基本功能。A 属传输层，C 属安全，D 属 TCP 连接管理。")
    ans_block(story, 2, "简单", "C",
              "片偏移以 8 字节为基本单位。例如数据起始于字节 1400 时，偏移=1400/8=175。")
    ans_block(story, 3, "简单", "错误",
              "首部校验和只对 IP 首部计算，不包括数据部分，以便只检查转发相关字段。")
    ans_block(story, 4, "简单", "C",
              "途中重组实施难度大；Internet 采用目的端重组。分片可在源或中间路由器发生，但重组在目的端。")
    ans_block(story, 5, "简单", "主机号（主机地址）；24",
              "IP=网络号+主机号。CIDR /n 中 n 为网络前缀比特数，/24 即前 24 位为网络前缀。")
    ans_block(story, 6, "简单", "C",
              "255.255.255.255 为本地有限广播，无需知道本地网络地址。定向广播是“主机位全 1”且指定网络号；127/8 为回环。")
    ans_block(story, 7, "简单", "错误",
              "子网由接口组成，与整机无关；同一设备的不同接口可以属于不同子网。")
    ans_block(story, 8, "简单", "C",
              "ARP 请求在局域网广播，使所有节点收到；目标主机再单播响应。")
    ans_block(story, 9, "简单", "67；68",
              "DHCP 服务器监听 67，客户端使用 68。")
    ans_block(story, 10, "简单", "A",
              "ICMP 的 IP 上层协议号为 1；TCP=6，UDP=17。")
    ans_block(story, 11, "简单", "A、B、C",
              "A/B/C 为 RFC1918 私有地址。D 的 127/8 是回环，不是私有地址范畴（虽不可公网路由）。")
    ans_block(story, 12, "简单", "正确",
              "网络层端到端语义由 IP 地址体现；链路层逐跳投递依赖不断变化的 MAC。")

    ans_block(story, 13, "困难",
              "三片数据范围/偏移/MF 见下；各片标识相同。",
              "数据 3800 字节，按 1400 切分："
              "片1：0–1399，偏移=0，MF=1；"
              "片2：1400–2799，偏移=175，MF=1；"
              "片3：2800–3799，偏移=350，MF=0。"
              "偏移=字节偏移/8。DF=0 允许分片。原始与分片共享同一标识字段以便目的端重组。"
              "参考图如下。",
              images=[(f_frag, 16 * cm, 6.5 * cm)])

    ans_block(story, 14, "困难",
              "(1) 62；(2) 广播 172.16.2.191；可分配 .129–.190",
              "主机位 n=6 → 可分配 2⁶−2=62。"
              "主机位全 0 为子网地址 172.16.2.128；全 1 为广播 172.16.2.191；"
              "中间地址 .129 至 .190 可分配给主机。参考示意图：",
              images=[(f_sub, 14 * cm, 4.5 * cm)])

    ans_block(story, 15, "困难",
              "200.23.22.161 → 口0；200.23.24.170 → 口1",
              "22.161 匹配 /21 的 200.23.16.0/21（前缀 200.23.16–23），不匹配 /24 的 24.0/24，故口0。"
              "24.170 同时可能匹配 24.0/24 与 24.0/21，最长前缀为 /24，故口1。"
              "这正是聚合后必须 LPM 的原因。",
              images=[(f_lpm, 15 * cm, 5.5 * cm)])

    ans_block(story, 16, "困难",
              "见参考图（标注标识/标志/片偏移）",
              "首部至少 20 字节：版本、IHL、区分服务、总长度、标识、标志(DF/MF)、片偏移、TTL、协议、"
              "首部校验和、源地址、目的地址、选项与填充。与分片直接相关：标识、标志、片偏移。",
              images=[(f_hdr, 16 * cm, 6 * cm)])

    ans_block(story, 17, "困难",
              "请求广播、响应单播，见图",
              "A 缓存未命中则广播 ARP 请求（“谁是 209.0.0.6”）；B 单播回应自己的 MAC；"
              "A 写入 ARP 表。注意 ARP 无状态导致欺骗风险。",
              images=[(f_arp, 15.5 * cm, 6 * cm)])

    ans_block(story, 18, "困难",
              "四步：Discover→Offer→Request→Ack；端口 68↔67",
              "客户端:68，服务器:67。Discover/Request 多为全网广播（源 IP 常为 0.0.0.0）；"
              "Offer/Ack 可为广播或单播。DHCP 还可下发掩码、网关、DNS。",
              images=[(f_dhcp, 14 * cm, 7 * cm)])

    ans_block(story, 19, "困难",
              "出站替换源 IP/端口；入站按表还原；表项 (私有IP,port)↔(公网IP,新port)",
              "本地主机共用 NAT 公网地址（如 138.76.29.7），靠不同新端口区分会话。"
              "TCP/UDP 16 bit 端口使单公网地址可支撑约 60000+ 并发。",
              images=[(f_nat, 16 * cm, 5.8 * cm)])

    ans_block(story, 20, "困难",
              "TTL=1,2,… 探测；ICMP 11/0 得中间路由；ICMP 3/3 停止",
              "源发送目的端口“不可能”的 UDP，TTL 递增。第 n 跳路由器 TTL 减为 0 后丢弃并回"
              "类型11码0，其源 IP 即该跳地址。到达目的后因端口不可达回类型3码3，源停止。"
              "每跳常测 3 次以估 RTT。",
              images=[(f_tr, 16 * cm, 5.5 * cm)])

    ans_block(story, 21, "困难",
              "经默认网关 R，两跳 ARP，IP 不变 MAC 变",
              "① A 发现 E 非本网，查表得网关 R；② ARP 解析 R 的 MAC，帧目的=R，IP 目的仍为 E；"
              "③ R 收包查转发表；④ R ARP 得 E 的 MAC 并转发。全程 IP 源/目的不变。",
              images=[(f_cross, 15.5 * cm, 5.8 * cm)])

    ans_block(story, 22, "困难",
              "同网：目的 MAC + 交换机/ARP；跨网：目的 IP + 路由器/网关",
              "子网内：网络号相同，封装对端 MAC，链路层交换机按 MAC 转发，ARP 提供 IP↔MAC。"
              "跨子网：发往网关，路由器按目的 IP（最长前缀）选路，每跳改写帧 MAC。")

    ans_block(story, 23, "困难",
              "省地址/隐藏拓扑 vs 破坏分层与端到端；P2P 需穿越",
              "优点：节省公网地址、减少冲突、灵活接入、隐藏内网结构。"
              "负面影响：路由器需查看/改写传输层端口，违反严格分层与端到端模型；"
              "IP 首部加密难处理；双向主动连接（P2P）受阻，需 NAT 穿越、中继或打洞等机制。")

    ans_block(story, 24, "困难",
              "广播+无状态使伪造响应可污染缓存；耗竭后易接流氓服务",
              "ARP 无状态：未请求也可被响应更新 → Spoofing 劫持。"
              "DHCP 广播申请易被伪造大量请求耗尽地址池，随后流氓 DHCP 下发假网关/DNS，"
              "从配置平面劫持解析与默认路由。二者都依赖本地广播信任模型，缺乏强认证。")

    ans_block(story, 25, "困难",
              "聚合产生多前缀重叠，必须选最具体者；否则流量可能误送旧 ISP",
              "聚合后同一目的可能匹配大前缀（如 200.23.16.0/20）与更具体前缀（200.23.18.0/23）。"
              "若随机选匹配项，迁出组织的流量仍可能被送往 Fly-By-Night-ISP 的聚合路由；"
              "最长前缀匹配保证更具体通告优先生效，路由迁移才正确。")

    story.append(Spacer(1, 8))
    story.append(Paragraph(
        f"本卷共 <b>{n_questions}</b> 题：简单题 12 道（1–12），困难题 13 道（13–25）；"
        f"含画图题多道，答案中已嵌入参考图。",
        S["CNBody"]
    ))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, n_questions


def main():
    print("Generating knowledge PDF...")
    kpath, kcnt = build_knowledge()
    print(f"  -> {kpath}  entries={kcnt}")
    print("Generating test PDF...")
    tpath, qcnt = build_test()
    print(f"  -> {tpath}  questions={qcnt}")
    meta = os.path.join(OUT_DIR, "_meta.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(f"knowledge={kpath}\nentries={kcnt}\ntest={tpath}\nquestions={qcnt}\n")
    print("DONE")


if __name__ == "__main__":
    main()
