# -*- coding: utf-8 -*-
"""第四讲 网络层(1)基本概念、路由器 — 知识清单 + 测试题(含答案) PDF 生成"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, FancyArrow
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, HRFlowable
)

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\12_第四讲_网络层基本概念与路由器"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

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

# 知识条目计数（生成时统计）
KNOWLEDGE_ITEM_COUNT = 0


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
    canvas.drawString(2 * cm, 6, "计算机网络 · 第四讲 网络层(1)基本概念、路由器")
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
    global KNOWLEDGE_ITEM_COUNT
    KNOWLEDGE_ITEM_COUNT += 1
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


def img(path, width=16 * cm):
    im = Image(path, width=width, height=width * 0.45)
    # auto height by aspect
    from PIL import Image as PILImage
    with PILImage.open(path) as pil:
        w, h = pil.size
    aspect = h / float(w)
    im = Image(path, width=width, height=width * aspect)
    return im


# ===================== FIGURES =====================

def save_fig(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_router_architecture():
    """路由器总体架构：输入端口 / 交换结构 / 输出端口 / 路由处理器"""
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("路由器架构（数据平面 + 控制平面）", fontsize=13, pad=10)

    # Input ports
    for i, y in enumerate([5.4, 4.2, 3.0]):
        ax.add_patch(FancyBboxPatch((0.4, y), 2.8, 1.0, boxstyle="round,pad=0.02",
                                    facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.5))
        ax.text(1.8, y + 0.55, f"输入端口 {i+1}", ha="center", va="center",
                fontsize=9, fontweight="bold")
        ax.text(1.8, y + 0.22, "物理/链路层 · 查表", ha="center", fontsize=7, color="#2c5282")

    # Switching fabric
    ax.add_patch(FancyBboxPatch((4.0, 2.8), 4.0, 3.6, boxstyle="round,pad=0.03",
                                facecolor="#c6f6d5", edgecolor="#276749", lw=1.8))
    ax.text(6.0, 5.8, "高速交换结构", ha="center", fontsize=11, fontweight="bold")
    ax.text(6.0, 5.3, "Switching Fabric", ha="center", fontsize=8, color="#276749")
    ax.text(6.0, 4.5, "共享内存 / 共享总线\n/ 纵横式 Crossbar", ha="center", fontsize=8)
    ax.text(6.0, 3.5, "数据平面 · ASIC\n纳秒级事件", ha="center", fontsize=8,
            color="#22543d", fontweight="bold")

    # Output ports
    for i, y in enumerate([5.4, 4.2, 3.0]):
        ax.add_patch(FancyBboxPatch((8.8, y), 2.8, 1.0, boxstyle="round,pad=0.02",
                                    facecolor="#feebc8", edgecolor="#c05621", lw=1.5))
        ax.text(10.2, y + 0.55, f"输出端口 {i+1}", ha="center", va="center",
                fontsize=9, fontweight="bold")
        ax.text(10.2, y + 0.22, "排队 · 调度 · 封装", ha="center", fontsize=7, color="#9c4221")

    # Routing processor
    ax.add_patch(FancyBboxPatch((3.5, 0.4), 5.0, 1.6, boxstyle="round,pad=0.03",
                                facecolor="#e9d8fd", edgecolor="#6b46c1", lw=1.8))
    ax.text(6.0, 1.5, "路由处理器（控制平面 · CPU）", ha="center", fontsize=10, fontweight="bold")
    ax.text(6.0, 0.95, "路由协议 · 路由表 → FIB · SNMP 等网络管理\n毫秒级事件",
            ha="center", fontsize=8, color="#553c9a")

    # arrows in/out
    for y in [5.9, 4.7, 3.5]:
        ax.annotate("", xy=(4.0, y), xytext=(3.2, y),
                    arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
        ax.annotate("", xy=(8.8, y), xytext=(8.0, y),
                    arrowprops=dict(arrowstyle="->", color="#c05621", lw=1.5))

    ax.annotate("", xy=(6.0, 2.8), xytext=(6.0, 2.0),
                arrowprops=dict(arrowstyle="<->", color="#6b46c1", lw=1.5))
    ax.text(7.3, 2.3, "下发 FIB", fontsize=7, color="#6b46c1")

    return save_fig(fig, "router_architecture.png")


def fig_forwarding_path():
    """IP 报文在路由器内的转发路径"""
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("路由器数据平面：IP 报文转发路径", fontsize=13, pad=8)

    steps = [
        (0.3, "① 输入端口\n物理层接收\n链路层解封装", "#bee3f8", "#2b6cb0"),
        (3.0, "② 查转发表\n最长前缀匹配\n得输出端口", "#c6f6d5", "#276749"),
        (5.7, "③ 交换结构\n报文送往\n目标输出端口", "#fefcbf", "#d69e2e"),
        (8.4, "④ 输出端口\n排队 / 调度\nTTL−1 校验和", "#feebc8", "#c05621"),
        (11.1, "⑤ 链路封装\n物理层发送\n到下一跳", "#fed7d7", "#c53030"),
    ]
    for x, txt, fc, ec in steps:
        ax.add_patch(FancyBboxPatch((x, 2.2), 2.5, 2.6, boxstyle="round,pad=0.04",
                                    facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(x + 1.25, 3.5, txt, ha="center", va="center", fontsize=8.5)

    for i in range(4):
        x0 = 0.3 + 2.5 + i * 2.7
        ax.annotate("", xy=(x0 + 0.2, 3.5), xytext=(x0 - 0.2, 3.5),
                    arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.8))

    ax.add_patch(FancyBboxPatch((1.5, 0.35), 11, 1.4, boxstyle="round,pad=0.03",
                                facecolor="#edf2f7", edgecolor="#a0aec0"))
    ax.text(7, 1.3, "转发前后变化：链路层封装更新；IP 头部 TTL 减 1；IP 头部校验和重新计算",
            ha="center", fontsize=9, fontweight="bold")
    ax.text(7, 0.7, "普通转发不查看传输层及以上内容 ｜ 查表失败则丢弃报文",
            ha="center", fontsize=8, color="#4a5568")
    return save_fig(fig, "forwarding_path.png")


def fig_data_vs_control():
    """数据平面 vs 控制平面"""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    ax.set_title("数据平面 vs 控制平面", fontsize=13)

    ax.add_patch(FancyBboxPatch((0.3, 0.4), 4.5, 4.5, boxstyle="round,pad=0.03",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.5))
    ax.text(2.55, 4.5, "数据平面（转发）", ha="center", fontsize=11, fontweight="bold", color="#2b6cb0")
    ax.text(2.55, 3.6, "• 单个路由器局部功能\n• 每个路由器独立执行\n• (输入口, 目的地址)→输出口\n• ASIC，纳秒级\n• 匹配-动作 match-action",
            ha="center", va="top", fontsize=9)

    ax.add_patch(FancyBboxPatch((5.2, 0.4), 4.5, 4.5, boxstyle="round,pad=0.03",
                                facecolor="#faf5ff", edgecolor="#6b46c1", lw=1.5))
    ax.text(7.45, 4.5, "控制平面（路由）", ha="center", fontsize=11, fontweight="bold", color="#6b46c1")
    ax.text(7.45, 3.6, "• 全网路径计算\n• 传统：多路由器分布式协作\n• SDN：中心控制器 + CA\n• CPU，毫秒级\n• 产出路由表 → 下发 FIB",
            ha="center", va="top", fontsize=9)
    return save_fig(fig, "data_vs_control.png")


def fig_lpm():
    """最长前缀匹配例题图"""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("最长前缀匹配（Longest Prefix Match）", fontsize=12)

    rows = [
        ("11001000 00010111 00010*** *********", "口 0", "#bee3f8"),
        ("11001000 00010111 00011000 *********", "口 1", "#90cdf4"),
        ("11001000 00010111 00011*** *********", "口 2", "#63b3ed"),
        ("otherwise", "口 3", "#e2e8f0"),
    ]
    for i, (pref, port, c) in enumerate(rows):
        y = 4.2 - i * 0.7
        ax.add_patch(FancyBboxPatch((0.3, y), 6.2, 0.55, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#2c5282"))
        ax.text(3.4, y + 0.27, f"{pref}  →  {port}", ha="center", va="center", fontsize=8)

    ax.add_patch(FancyBboxPatch((6.8, 1.5), 3.0, 2.8, boxstyle="round,pad=0.03",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(8.3, 3.9, "匹配示例", ha="center", fontsize=9, fontweight="bold")
    ax.text(8.3, 3.2, "目的:\n11001000 00010111\n00011000 10101010", ha="center", fontsize=7.5)
    ax.text(8.3, 2.2, "匹配口0/1/2\n最长 → 口1", ha="center", fontsize=8,
            color="#c53030", fontweight="bold")
    ax.text(8.3, 1.7, "(前缀更具体)", ha="center", fontsize=7, color="#718096")
    return save_fig(fig, "lpm.png")


def fig_hol_blocking():
    """排头阻塞示意"""
    fig, ax = plt.subplots(figsize=(9.5, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("输入排队与排头阻塞（HOL Blocking）", fontsize=12)

    # queues
    ax.add_patch(FancyBboxPatch((0.5, 2.8), 4.0, 1.6, boxstyle="round,pad=0.02",
                                facecolor="#fff5f5", edgecolor="#c53030"))
    ax.text(2.5, 4.15, "输入队列 1", ha="center", fontsize=9, fontweight="bold")
    # red packets competing
    for i, (lab, c) in enumerate([("红→口2", "#fc8181"), ("红→口2", "#fc8181"), ("绿→口1", "#68d391")]):
        ax.add_patch(FancyBboxPatch((0.7 + i * 1.2, 3.1), 1.0, 0.9, boxstyle="round,pad=0.01",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(1.2 + i * 1.2, 3.55, lab, ha="center", fontsize=7)

    ax.add_patch(FancyBboxPatch((0.5, 0.6), 4.0, 1.6, boxstyle="round,pad=0.02",
                                facecolor="#f0fff4", edgecolor="#276749"))
    ax.text(2.5, 1.95, "输入队列 2", ha="center", fontsize=9, fontweight="bold")
    ax.add_patch(FancyBboxPatch((0.7, 0.9), 1.0, 0.9, boxstyle="round,pad=0.01",
                                facecolor="#68d391", edgecolor="#2d3748"))
    ax.text(1.2, 1.35, "绿→口1", ha="center", fontsize=7)

    ax.add_patch(FancyBboxPatch((5.5, 1.2), 4.0, 2.8, boxstyle="round,pad=0.03",
                                facecolor="#edf2f7", edgecolor="#4a5568"))
    ax.text(7.5, 3.6, "交换结构", ha="center", fontsize=10, fontweight="bold")
    ax.text(7.5, 2.6, "两个红色报文争用口2\n→ 口2 被占用\n\n绿色报文虽目标口1空闲\n但被队列前方红色挡住\n→ HOL 阻塞",
            ha="center", fontsize=8)
    ax.annotate("", xy=(5.5, 3.5), xytext=(4.5, 3.5),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.5))
    ax.annotate("", xy=(5.5, 1.5), xytext=(4.5, 1.4),
                arrowprops=dict(arrowstyle="->", color="#276749", lw=1.5))
    return save_fig(fig, "hol_blocking.png")


def fig_switching_fabrics():
    """三种交换结构对比"""
    fig, ax = plt.subplots(figsize=(10.5, 4.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.5)
    ax.axis("off")
    ax.set_title("三种典型交换结构", fontsize=12)

    boxes = [
        (0.3, "共享内存", "早期路由器\n处理器介入复制\n瓶颈：内存拷贝", "#bee3f8", "#2b6cb0"),
        (4.2, "共享总线", "输入贴标签广播\n输出按标签接收\n瓶颈：总线带宽", "#c6f6d5", "#276749"),
        (8.1, "纵横式 Crossbar", "2N 总线连 N×N\n非重叠路径可并行\n高性能分布式", "#feebc8", "#c05621"),
    ]
    for x, title, body, fc, ec in boxes:
        ax.add_patch(FancyBboxPatch((x, 0.5), 3.5, 3.5, boxstyle="round,pad=0.04",
                                    facecolor=fc, edgecolor=ec, lw=1.6))
        ax.text(x + 1.75, 3.5, title, ha="center", fontsize=11, fontweight="bold", color=ec)
        ax.text(x + 1.75, 2.0, body, ha="center", fontsize=9)
    return save_fig(fig, "switching_fabrics.png")


def fig_scheduling():
    """输出端口调度机制对比"""
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("输出端口调度机制", fontsize=12)

    items = [
        (0.3, "FIFO", "按入队顺序发送\n丢弃：Tail / Priority\n/ Random drop", "#e2e8f0"),
        (3.3, "优先级调度", "高优先级总是先发\n多队列实现\n缺点：公平性差", "#fed7d7"),
        (6.3, "轮询 RR", "多队列轮流发送\n有报文才发送\n较公平", "#c6f6d5"),
        (9.3, "WFQ", "加权公平队列\n权重大轮询更多\n兼顾优先与公平", "#bee3f8"),
    ]
    for x, title, body, fc in items:
        ax.add_patch(FancyBboxPatch((x, 0.8), 2.7, 3.5, boxstyle="round,pad=0.03",
                                    facecolor=fc, edgecolor="#2d3748", lw=1.2))
        ax.text(x + 1.35, 3.8, title, ha="center", fontsize=10, fontweight="bold")
        ax.text(x + 1.35, 2.3, body, ha="center", fontsize=8)
    return save_fig(fig, "scheduling.png")


def fig_control_plane_flow():
    """控制平面：路由协议 → 核心路由表 → FIB"""
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("控制平面：路由选择与 FIB 下发", fontsize=12)

    # sources
    sources = [("OSPF", 0.4), ("BGP", 1.8), ("静态", 3.2), ("直连", 4.6)]
    for name, x in sources:
        ax.add_patch(FancyBboxPatch((x, 2.8), 1.2, 0.8, boxstyle="round,pad=0.02",
                                    facecolor="#e9d8fd", edgecolor="#6b46c1"))
        ax.text(x + 0.6, 3.2, name, ha="center", va="center", fontsize=8)

    ax.add_patch(FancyBboxPatch((1.5, 1.5), 3.5, 0.9, boxstyle="round,pad=0.02",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(3.25, 1.95, "路由管理（按优先级选最佳）", ha="center", va="center", fontsize=9)

    ax.add_patch(FancyBboxPatch((6.5, 1.5), 2.2, 0.9, boxstyle="round,pad=0.02",
                                facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(7.6, 1.95, "核心路由表", ha="center", va="center", fontsize=9, fontweight="bold")

    ax.add_patch(FancyBboxPatch((9.5, 1.5), 2.2, 0.9, boxstyle="round,pad=0.02",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(10.6, 1.95, "转发表 FIB", ha="center", va="center", fontsize=9, fontweight="bold")

    ax.annotate("", xy=(3.25, 2.4), xytext=(3.25, 2.8),
                arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.2))
    ax.annotate("", xy=(6.5, 1.95), xytext=(5.0, 1.95),
                arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.2))
    ax.annotate("", xy=(9.5, 1.95), xytext=(8.7, 1.95),
                arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.2))

    ax.text(6, 0.5, "优先级越小越高：直连0 < 静态1 < eBGP20 < OSPF110 < RIP120 < iBGP200",
            ha="center", fontsize=8,
            bbox=dict(boxstyle="round", facecolor="#edf2f7", edgecolor="#a0aec0"))
    return save_fig(fig, "control_plane_flow.png")


def fig_forward_vs_route():
    """转发 vs 路由类比"""
    fig, ax = plt.subplots(figsize=(9.5, 3.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("转发（Forwarding）vs 路由（Routing）", fontsize=12)

    ax.add_patch(FancyBboxPatch((0.4, 0.5), 4.4, 3.0, boxstyle="round,pad=0.03",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(2.6, 3.1, "转发 Forwarding", ha="center", fontsize=11, fontweight="bold", color="#2b6cb0")
    ax.text(2.6, 1.8, "数据报：输入接口 → 正确输出接口\n核心：转发函数 / 转发表\n类比：穿过一座城市内部\n（车站、机场间换乘）",
            ha="center", fontsize=8.5)

    ax.add_patch(FancyBboxPatch((5.2, 0.5), 4.4, 3.0, boxstyle="round,pad=0.03",
                                facecolor="#f0fff4", edgecolor="#276749"))
    ax.text(7.4, 3.1, "路由 Routing", ha="center", fontsize=11, fontweight="bold", color="#276749")
    ax.text(7.4, 1.8, "选择源到目的的端到端路径\n核心：路由算法与协议\n类比：规划城市间旅行路线\n（决定途经哪些城市）",
            ha="center", fontsize=8.5)
    return save_fig(fig, "forward_vs_route.png")


def generate_all_figures():
    paths = {
        "arch": fig_router_architecture(),
        "fwd_path": fig_forwarding_path(),
        "data_ctrl": fig_data_vs_control(),
        "lpm": fig_lpm(),
        "hol": fig_hol_blocking(),
        "fabric": fig_switching_fabrics(),
        "sched": fig_scheduling(),
        "ctrl_flow": fig_control_plane_flow(),
        "fwd_route": fig_forward_vs_route(),
    }
    return paths


# ===================== 知识清单 =====================

def build_knowledge(figs):
    global KNOWLEDGE_ITEM_COUNT
    KNOWLEDGE_ITEM_COUNT = 0
    story = []
    story.append(Paragraph("计算机网络 · 知识清单", S["CNTitle"]))
    story.append(Paragraph("第四讲（1）：网络层基本概念与路由器", S["CNCenter"]))
    story.append(Paragraph("对应课件：第四讲_网络层(1)基本概念、路由器.pptx　｜　教材：§4.1、§4.2", S["CNSmall"]))
    story.append(Spacer(1, 6))
    story.append(hr())

    # ---- 1 ----
    story.append(h1("一、网络层基本功能"))
    story.append(h2("1.1 主机—主机多跳传输"))
    story.append(bullet("网络层负责主机与主机之间的数据传输可达（端到端路径上的分组交付）。"))
    story.append(bullet("发送端：将传输层数据单元封装进网络层数据包（数据报）。"))
    story.append(bullet("接收端：解析数据包，取出传输层数据单元并交付给传输层。"))
    story.append(bullet("网络层数据传输是多跳传输；功能存在于每台主机和每台路由器中。"))
    story.append(bullet("路由器操作：检查数据包首部，转发给下一跳（路由器或主机）。"))
    story.append(bullet("接口层 = 数据链路层 + 物理层；路由器通常只到网络层（不含传输层/应用层转发逻辑）。"))

    story.append(h2("1.2 服务模型的选择维度"))
    story.append(bullet("连接性：面向连接（电路交换） vs 无连接（分组交换）。"))
    story.append(bullet("可靠交付责任：由网络负责 vs 由端系统负责。"))
    story.append(bullet("服务质量：无保障（尽力而为） vs 性能保障（带宽/时延等）。"))

    story.append(h2("1.3 典型服务模型对比"))
    story.append(bullet("Internet：best effort——带宽/可靠/顺序/时延均无保障；拥塞通过丢包推断。"))
    story.append(bullet("ATM CBR：恒定速率、可靠、保序、保时延。"))
    story.append(bullet("ATM VBR：保证速率、可靠、保序、保时延。"))
    story.append(bullet("ATM ABR：保证速率、不保证可靠、保序、有拥塞反馈。"))
    story.append(bullet("ATM UBR：类似尽力而为，但保序。"))

    story.append(h2("1.4 Internet：无连接数据报服务"))
    story.append(bullet("无连接：类似寄信，知道收件地址即可，无需预先建立连接。"))
    story.append(bullet("网络层向上提供简单灵活、无连接、尽最大努力交付（best effort）的数据报服务。"))
    story.append(bullet("每个分组独立发送、独立转发；相同源—目的的数据报可能走不同路径。"))
    story.append(bullet("网络不承诺 QoS；不提供端到端可靠传输（可能丢包、乱序、错误）。"))
    story.append(bullet("优点：造价低、运行灵活、能适应多种应用。"))
    story.append(bullet("实践中多数情况下仍尽量沿同一路径转发，避免额外排序开销；多路径可降低不可靠影响。"))

    # ---- 2 ----
    story.append(h1("二、转发与路由；数据平面与控制平面"))
    story.append(h2("2.1 两大核心功能"))
    story.append(bullet("转发（Forwarding）：将数据报从路由器输入接口传送到正确输出接口；核心是转发函数/转发表。"))
    story.append(bullet("路由（Routing）：选择数据报从源到目的的路径；核心是路由算法与协议。"))
    story.append(bullet("类比：转发≈穿过一座城市内部；路由≈规划城市间旅行路线。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["fwd_route"], width=15 * cm))

    story.append(h2("2.2 数据平面 vs 控制平面"))
    story.append(bullet("数据平面：转发功能；单个路由器局部、独立执行；（输入端口，目的地址）→ 输出端口。"))
    story.append(bullet("控制平面：路由功能；全网计算，涉及多个路由器。"))
    story.append(bullet("传统方式：多个路由器分布式运行路由算法/路由协议协作计算。"))
    story.append(bullet("SDN 方式：中心化控制器计算后通知各路由器；路由器上有轻量控制代理 CA。"))
    story.append(bullet("SDN 控制器逻辑上中心，物理上可为多服务器集群。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["data_ctrl"], width=15 * cm))

    # ---- 3 ----
    story.append(h1("三、路由器总体架构"))
    story.append(bullet("路由器两大核心：控制平面（路由）+ 数据平面（转发）。"))
    story.append(bullet("控制平面：运行路由协议，计算路径，结果存路由表，并下发形成 FIB。"))
    story.append(bullet("数据平面：根据路由计算结果，将收到的 IP 分组转发到正确下一跳链路。"))
    story.append(bullet("硬件组成：输入端口、输出端口、高速交换结构、路由处理器。"))
    story.append(bullet("数据平面多用 ASIC，纳秒级；控制平面用 CPU，毫秒级，并做 SNMP 等网络管理。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["arch"], width=15.5 * cm))

    story.append(h2("3.1 控制平面细节"))
    story.append(bullet("可同时运行多个路由协议；也可仅用静态路由与直连路由。"))
    story.append(bullet("路由管理按优先级选择最佳路由，形成核心路由表，再下发为转发表（FIB）。"))
    story.append(bullet("优先级数值越小优先级越高：直连 0、静态 1、eBGP 20、OSPF 110、RIP 120、iBGP 200。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["ctrl_flow"], width=15 * cm))

    story.append(h2("3.2 数据平面转发步骤（IP 报文）"))
    story.append(bullet("链路层解封装；IP 头部校验。"))
    story.append(bullet("取目的 IP，按最长前缀匹配查转发表；失败则丢弃。"))
    story.append(bullet("成功则 TTL 减 1，重算 IP 头部校验和。"))
    story.append(bullet("获得出接口与下一跳链路层地址；重新链路层封装并发送。"))
    story.append(bullet("普通 IP 转发不查看传输层及以上内容。"))
    story.append(bullet("转发前后变化：链路层封装更新；TTL−1；校验和更新。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["fwd_path"], width=15.5 * cm))

    # ---- 4 ----
    story.append(h1("四、输入端口"))
    story.append(bullet("去中心化数据交换：各端口独立完成物理层、链路层处理与转发表查找。"))
    story.append(bullet("匹配—动作（match-action）模式；每个输入端口内存维护转发表副本。"))
    story.append(bullet("线速（line rate）：端口最大传输带宽；独立工作可逼近线速。"))
    story.append(bullet("到达速率超过交换结构能力时，在输入端口排队；缓存溢出则丢包。"))

    story.append(h2("4.1 转发策略"))
    story.append(bullet("基于目的地址的转发：只看目的 IP（传统交换机常用，芯片能力受限）。"))
    story.append(bullet("通用转发：可按报文任意字段组合匹配（SDN 中常用）。"))

    story.append(h2("4.2 最长前缀匹配与 TCAM"))
    story.append(bullet("目的地址范围表示为前缀；查找时取匹配到的最长地址前缀对应的输出端口。"))
    story.append(bullet("高性能要求纳秒级查表；现代实现多用 TCAM（三态内容寻址存储器）。"))
    story.append(bullet("TCAM：对所有表项并行匹配，约 1 个时钟周期；每 bit 可为 0/1/don’t care。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["lpm"], width=15 * cm))

    story.append(h2("4.3 输入排队与 HOL 阻塞"))
    story.append(bullet("交换核心或输出端口速度低于多输入到达速率之和 → 输入排队、时延甚至丢包。"))
    story.append(bullet("排头阻塞 HOL：队头报文阻塞后续报文，即使后续报文的目标输出端口空闲。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["hol"], width=14.5 * cm))

    # ---- 5 ----
    story.append(h1("五、交换结构"))
    story.append(bullet("功能：把报文从输入端口缓冲传到正确输出端口。"))
    story.append(bullet("期望交换速率：N 个输入端口时约为 N 倍线速。"))
    story.append(bullet("共享内存：路由处理器中断后内存拷贝；瓶颈是内存拷贝（早期）。"))
    story.append(bullet("共享总线：输入贴输出标签后总线广播；一次只能一个报文；受总线带宽限制。"))
    story.append(bullet("纵横式 Crossbar：2N 条总线连 N 入 N 出；非重叠路径可并行。"))
    story.append(bullet("更复杂：多级/分布式交换结构（如 Cisco Nexus、华为 CloudEngine，Tbps 级）。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["fabric"], width=15.5 * cm))

    # ---- 6 ----
    story.append(h1("六、输出端口"))
    story.append(bullet("缓冲队列：交换结构送入速率大于链路发送速率时排队；可不采用 FIFO。"))
    story.append(bullet("队列调度：从缓冲中选报文发送；兼顾性能与公平（网络中立）。"))
    story.append(bullet("输出排队同样可导致排队延迟与丢包。"))

    story.append(h2("6.1 缓冲区大小经验"))
    story.append(bullet("RFC 3439 典型建议：缓冲 ≈ 典型 RTT(250 ms) × 链路带宽 C。"))
    story.append(bullet("例：C=10 Gbps → 缓冲约 2.5 Gbit。"))
    story.append(bullet("实际建议：若有 N 个流，缓冲 ≈ RTT·C / √N。"))
    story.append(bullet("流：相同网络地址的报文集合；二元组=源+目的 IP；五元组=源/目的 IP+端口+传输层类型。"))

    story.append(h2("6.2 调度机制"))
    story.append(bullet("FIFO：按入队顺序；溢出时可 Tail drop / Priority drop / Random drop。"))
    story.append(bullet("优先级调度：总是先发高优先级；多队列实现；缺点是公平性差。"))
    story.append(bullet("轮询 RR：多队列轮流，有报文则发送。"))
    story.append(bullet("加权公平队列 WFQ：带权重的轮询，权重大则获得更多发送机会。"))
    story.append(Spacer(1, 4))
    story.append(img(figs["sched"], width=15.5 * cm))

    # ---- 7 ----
    story.append(h1("七、路由器扩展知识"))
    story.append(bullet("路由器也可作为端系统：SNMP、SSH、FTP/TFTP、路由协议交互等。"))
    story.append(bullet("控制平面含完整 TCP/IP 协议栈（传输层 + 应用层协议）。"))
    story.append(bullet("家用路由器差异：常不跑动态路由（出口唯一）；DHCP、NAT、本地 DNS、用户认证、防火墙、无线 AP 等。"))

    story.append(Spacer(1, 10))
    story.append(hr())
    story.append(Paragraph(
        f"本清单共整理知识点条目 <b>{KNOWLEDGE_ITEM_COUNT}</b> 条（含概念、机制、对比与流程要点）。",
        S["CNCenter"]
    ))
    story.append(Paragraph("复习建议：先分清转发/路由与数据/控制平面，再按「输入→交换→输出」串起路由器内部路径，最后对照 LPM、HOL、调度算法做小题巩固。", S["CNSmall"]))
    return story, KNOWLEDGE_ITEM_COUNT


# ===================== 测试题 =====================

def build_exam(figs):
    story = []
    story.append(Paragraph("计算机网络 · 测试题（含答案详解）", S["CNTitle"]))
    story.append(Paragraph("第四讲（1）：网络层基本概念与路由器", S["CNCenter"]))
    story.append(Paragraph("题型：单选 / 多选 / 判断 / 填空 / 简答 / 计算 / 画图 / 论述　｜　难度：简单 + 较难", S["CNSmall"]))
    story.append(Spacer(1, 6))
    story.append(hr())

    qnum = 0

    def q_header(diff, qtype, title):
        nonlocal qnum
        qnum += 1
        color = C_EASY if diff == "简单" else C_HARD
        row = Table([
            [tag_table(diff, color), tag_table(qtype, C_ACCENT),
             Paragraph(f"<b>第 {qnum} 题</b>　{title}", S["CNQ"])]
        ], colWidths=[2.3 * cm, 2.3 * cm, 12 * cm])
        row.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ]))
        return row

    def ans(*lines):
        parts = [Paragraph("<b>【答案详解】</b>", S["CNAns"])]
        for ln in lines:
            parts.append(Paragraph(ln, S["CNAns"]))
        return parts

    # ===== 简单 =====
    story.append(h1("第一部分　基础巩固（简单）"))

    story.append(q_header("简单", "单选", "网络层的主要职责是？"))
    story.append(p("A. 在相邻节点间可靠传帧　B. 主机到主机的数据报交付与路径选择　C. 进程到进程的可靠字节流　D. 表示数据的语法与语义"))
    story.extend(ans("选 <b>B</b>。网络层负责主机—主机可达与多跳转发；A 属链路层，C 属传输层，D 属表示/应用相关。"))

    story.append(q_header("简单", "单选", "Internet 网络层采用的服务模型是？"))
    story.append(p("A. 面向连接 + 可靠交付　B. 无连接 + 尽最大努力交付　C. CBR 恒定比特率　D. 保证时延的虚电路"))
    story.extend(ans("选 <b>B</b>。Internet 提供无连接数据报、best effort，不保证带宽/顺序/时延/不丢包。"))

    story.append(q_header("简单", "判断", "转发是全网协作的路径计算，路由是单台路由器上的查表送出。"))
    story.extend(ans("<b>错误</b>。恰好说反了：转发是单机局部（入口→出口）；路由是端到端路径选择（常需全网协议协作）。"))

    story.append(q_header("简单", "判断", "数据平面事件通常由 ASIC 处理，可达纳秒级；控制平面多用 CPU，毫秒级。"))
    story.extend(ans("<b>正确</b>。课件明确：数据平面 ASIC 纳秒级；控制平面 CPU 毫秒级（含路由与 SNMP 等）。"))

    story.append(q_header("简单", "填空", "路由器根据优先级选路时，数值越____，优先级越高；直连路由优先级为____。"))
    story.extend(ans("越<b>小</b>；直连为 <b>0</b>。"))

    story.append(q_header("简单", "填空", "普通 IP 转发成功后，路由器会对 IP 头部做两处关键更新：____ 与 ____。"))
    story.extend(ans("<b>TTL 减 1</b>；<b>重新计算首部校验和</b>（同时会更新链路层封装）。"))

    story.append(q_header("简单", "多选", "下列属于路由器数据平面组成部分的有："))
    story.append(p("A. 输入端口　B. 交换结构　C. 输出端口　D. 运行 OSPF 的路由处理器（CPU）"))
    story.extend(ans("选 <b>A、B、C</b>。D 主要属于控制平面（虽与数据平面协同，但路由协议运行在控制平面）。"))

    story.append(q_header("简单", "简答", "用一句话区分传统控制平面与 SDN 控制平面。"))
    story.extend(ans(
        "传统：各路由器分布式运行路由算法/协议协作算路；",
        "SDN：远程中心控制器算路，经各路由器上的轻量 CA 下发，路由器不必做复杂路由计算。"
    ))

    story.append(q_header("简单", "单选", "最长前缀匹配的含义是？"))
    story.append(p("A. 选前缀数值最大的表项　B. 在所有匹配前缀中选前缀最长（最具体）的表项　C. 只匹配 32 位主机路由　D. 随机选一个匹配项"))
    story.extend(ans("选 <b>B</b>。多个前缀都匹配时，选最长（最具体）的那条。"))

    story.append(q_header("简单", "判断", "家用路由器通常运行完整的 OSPF/BGP 动态路由协议。"))
    story.extend(ans("<b>错误</b>。家用路由器出口往往唯一，一般不跑动态路由，而侧重 DHCP、NAT、防火墙、无线 AP 等。"))

    # ===== 较难 =====
    story.append(PageBreak())
    story.append(h1("第二部分　综合提高（较难）"))

    story.append(q_header("较难", "计算", "最长前缀匹配"))
    story.append(p("转发表如下（前缀 → 端口）："))
    story.append(p("① 11001000 00010111 00010*** ********* → 0"))
    story.append(p("② 11001000 00010111 00011000 ********* → 1"))
    story.append(p("③ 11001000 00010111 00011*** ********* → 2"))
    story.append(p("④ otherwise → 3"))
    story.append(p("求目的地址 <b>11001000 00010111 00011000 10101010</b> 与 <b>11001000 00010111 00010110 10100001</b> 分别从哪一端口转发？"))
    story.extend(ans(
        "地址1：同时匹配 ①②③，最长为 ②（…00011000），故从<b>端口 1</b>；",
        "地址2：匹配 ①（…00010***），不匹配 ②；③ 要求 …00011***，而该地址第三字节为 00010110，不满足，故从<b>端口 0</b>。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["lpm"], width=14.5 * cm))

    story.append(q_header("较难", "计算", "输出缓冲区大小（RFC 3439 与多流修正）"))
    story.append(p("链路速率 C = 10 Gbps，取典型 RTT = 250 ms。"))
    story.append(p("（1）按 RFC 3439「典型」经验，缓冲约多少 bit？"))
    story.append(p("（2）若交换机上约有 N = 100 个流，按 RTT·C/√N 估算，缓冲约多少 bit？（保留科学计数法或 Gbit）"))
    story.extend(ans(
        "（1）B ≈ 0.25 s × 10×10⁹ bit/s = <b>2.5×10⁹ bit = 2.5 Gbit</b>；",
        "（2）√100=10，B ≈ 2.5×10⁹ / 10 = <b>2.5×10⁸ bit = 0.25 Gbit</b>。"
    ))

    story.append(q_header("较难", "多选", "关于 TCAM 与前缀表示，正确的是："))
    story.append(p("A. TCAM 可对表项并行匹配，约一个时钟周期完成　B. 每 bit 支持 0/1/don’t care　C. 用前缀是为了配合高速硬件查表　D. 区间表示在软件上更清晰，故高速路由器都用区间树查表"))
    story.extend(ans(
        "选 <b>A、B、C</b>。D 错：高速场景多用 TCAM+前缀，因需纳秒级；区间法虽直观但不利于该硬件并行匹配形态。"
    ))

    story.append(q_header("较难", "简答", "解释排头阻塞（HOL blocking），并说明它发生在输入排队场景。"))
    story.extend(ans(
        "当多个输入争用同一输出时，队头报文占用/等待交换资源，其后即使目标输出空闲的报文也无法越过队头，称为 HOL 阻塞；",
        "典型发生在输入端口队列（交换能力不足导致输入排队）中。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["hol"], width=14 * cm))

    story.append(q_header("较难", "论述", "比较三种交换结构的机制与性能瓶颈。"))
    story.extend(ans(
        "<b>共享内存</b>：处理器中断后把报文拷入内存再拷到输出，瓶颈是内存拷贝；",
        "<b>共享总线</b>：输入贴标签后总线广播，输出认领，一次一报文，瓶颈是总线带宽；",
        "<b>Crossbar</b>：2N 总线构成可并行的非重叠交叉点，吞吐高，适合高性能分布式路由器。",
        "期望交换速率约为 N 倍线速，以匹配 N 个输入同时满速的情况。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["fabric"], width=15 * cm))

    story.append(q_header("较难", "论述", "比较 FIFO、优先级调度、轮询与 WFQ 的目标与公平性。"))
    story.extend(ans(
        "FIFO 简单，按到达顺序；溢出可用尾丢弃/按优先级丢弃/随机丢弃。",
        "优先级调度总是先发高优先级，利于时延敏感业务，但低优先级可能饥饿（公平性差）。",
        "RR 在多队列间轮流，较公平。",
        "WFQ 为各队列赋权，权重高者获得更多发送机会，兼顾优先级与公平（网络中立相关考量）。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["sched"], width=15 * cm))

    # ===== 画图题 =====
    story.append(PageBreak())
    story.append(h1("第三部分　画图与综合论述"))

    story.append(q_header("较难", "画图", "画出路由器总体架构，标出数据平面与控制平面主要模块，并用箭头标明 FIB 下发关系。"))
    story.append(p("要求：至少包含输入端口、交换结构、输出端口、路由处理器；注明 ASIC/CPU 与时标量级。"))
    story.extend(ans(
        "见下图参考答案：四周为端口与交换结构（数据平面/ASIC/纳秒），底部为路由处理器（控制平面/CPU/毫秒），并向交换/端口侧下发 FIB。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["arch"], width=15.5 * cm))

    story.append(q_header("较难", "画图", "画出 IP 报文在路由器内的完整转发路径（从入端口到出端口），并标注转发前后 IP/链路层字段的变化。"))
    story.extend(ans(
        "路径：物理接收 → 链路解封装 → LPM 查 FIB → 经交换结构 → 输出排队/调度 → TTL−1 与校验和更新 → 链路封装 → 物理发送。",
        "变化：链路封装更新；TTL 减 1；IP 首部校验和重算；查表失败则丢弃。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["fwd_path"], width=15.5 * cm))

    story.append(q_header("较难", "画图", "画出控制平面中「多路由来源 → 路由管理 → 核心路由表 → FIB」的流程，并标出主要优先级数值。"))
    story.extend(ans(
        "OSPF/BGP/静态/直连等汇入路由管理；按优先级选最佳写入核心路由表，再下发 FIB 供数据平面线速查表。",
        "优先级：直连0 &lt; 静态1 &lt; eBGP20 &lt; OSPF110 &lt; RIP120 &lt; iBGP200。"
    ))
    story.append(Spacer(1, 4))
    story.append(img(figs["ctrl_flow"], width=15 * cm))

    story.append(q_header("较难", "论述", "为什么说「网络层功能既在主机也在路由器」？结合多跳传输与协议栈层次说明。"))
    story.extend(ans(
        "主机网络层负责封装/解封传输层 PDU，实现端系统视角的主机—主机交付；",
        "路径上的路由器在网络层根据首部转发到下一跳，实现多跳；",
        "路由器一般不需要为「转发」运行传输层/应用层，但控制平面自身可作为端系统运行 SNMP/SSH 等。",
        "因此网络层软件/硬件逻辑在主机与路由器中都存在，但角色不同：端系统侧重收发，路由器侧重转发与路由。"
    ))

    story.append(q_header("较难", "论述", "从设计哲学说明 Internet「把复杂性放到边缘」与 best-effort 网络层的关系，并指出可靠性通常由谁保证。"))
    story.extend(ans(
        "网络层仅提供无连接、尽力而为的数据报服务，不保证可靠/顺序/时延，从而降低核心网络造价并保持灵活；",
        "可靠性、有序、拥塞控制等多由端系统传输层（如 TCP）负责——即复杂性上移到边缘；",
        "这与 ATM 等在网络内部提供多种 QoS/可靠模型的思路形成对比。"
    ))

    story.append(Spacer(1, 12))
    story.append(hr())
    story.append(Paragraph(f"本套测试题共 <b>{qnum}</b> 题（简单与较难均含；含画图题参考出图与论述详解）。", S["CNCenter"]))
    return story, qnum


def main():
    print("Generating figures...")
    figs = generate_all_figures()
    print("Figures:", list(figs.keys()))

    # 知识清单
    print("Building 知识清单.pdf ...")
    kn_story, n_items = build_knowledge(figs)
    kn_path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        kn_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title="知识清单-网络层基本概念与路由器",
        author="计算机网络课程学习材料",
    )
    doc.build(kn_story, onFirstPage=header_footer, onLaterPages=header_footer)
    print("Wrote", kn_path, "items=", n_items)

    # 测试题
    print("Building 测试题_含答案.pdf ...")
    ex_story, n_q = build_exam(figs)
    ex_path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc2 = SimpleDocTemplate(
        ex_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title="测试题含答案-网络层基本概念与路由器",
        author="计算机网络课程学习材料",
    )
    doc2.build(ex_story, onFirstPage=header_footer, onLaterPages=header_footer)
    print("Wrote", ex_path, "questions=", n_q)

    # meta
    meta = os.path.join(OUT_DIR, "_meta.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(f"知识清单: {kn_path}\n")
        f.write(f"测试题: {ex_path}\n")
        f.write(f"知识条目数: {n_items}\n")
        f.write(f"测试题量: {n_q}\n")
    print("DONE", n_items, n_q)


if __name__ == "__main__":
    main()
