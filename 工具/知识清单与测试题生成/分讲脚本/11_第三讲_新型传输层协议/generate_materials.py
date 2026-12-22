# -*- coding: utf-8 -*-
"""第11份：新型传输层协议（DCCP / MPTCP / QUIC）知识清单与测试题 PDF 生成。"""
from __future__ import annotations

import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from reportlab.lib.colors import HexColor, black, white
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

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\11_第三讲_新型传输层协议"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------- 中文字体 ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if not FONT_PATH:
    raise SystemExit("未找到中文字体 msyh/simhei/simsun")

pdfmetrics.registerFont(TTFont("CN", FONT_PATH, subfontIndex=0))
try:
    pdfmetrics.registerFont(TTFont("CN-Bold", FONT_PATH, subfontIndex=0))
except Exception:
    pass

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

PRIMARY = HexColor("#1a365d")
ACCENT = HexColor("#2b6cb0")
LIGHT = HexColor("#ebf8ff")
SOFT = HexColor("#f7fafc")
GREEN = HexColor("#276749")
ORANGE = HexColor("#c05621")


def styles():
    base = getSampleStyleSheet()
    s = {
        "title": ParagraphStyle(
            "title", parent=base["Title"], fontName="CN", fontSize=20,
            textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=8, leading=26,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", parent=base["Normal"], fontName="CN", fontSize=11,
            textColor=HexColor("#4a5568"), alignment=TA_CENTER, spaceAfter=16, leading=16,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="CN", fontSize=14,
            textColor=PRIMARY, spaceBefore=14, spaceAfter=8, leading=20,
            borderPadding=3,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="CN", fontSize=12,
            textColor=ACCENT, spaceBefore=10, spaceAfter=5, leading=17,
        ),
        "h3": ParagraphStyle(
            "h3", parent=base["Heading3"], fontName="CN", fontSize=10.5,
            textColor=HexColor("#2d3748"), spaceBefore=6, spaceAfter=3, leading=15,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="CN", fontSize=9.5,
            leading=14, alignment=TA_JUSTIFY, spaceAfter=3, textColor=black,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName="CN", fontSize=9.5,
            leading=14, leftIndent=12, spaceAfter=2,
        ),
        "small": ParagraphStyle(
            "small", parent=base["Normal"], fontName="CN", fontSize=8.5,
            leading=12, textColor=HexColor("#4a5568"),
        ),
        "q": ParagraphStyle(
            "q", parent=base["Normal"], fontName="CN", fontSize=10,
            leading=15, spaceBefore=6, spaceAfter=3, textColor=PRIMARY,
        ),
        "opt": ParagraphStyle(
            "opt", parent=base["Normal"], fontName="CN", fontSize=9.5,
            leading=13, leftIndent=14, spaceAfter=1,
        ),
        "ans": ParagraphStyle(
            "ans", parent=base["Normal"], fontName="CN", fontSize=9.5,
            leading=14, textColor=GREEN, spaceBefore=2, spaceAfter=2,
        ),
        "explain": ParagraphStyle(
            "explain", parent=base["Normal"], fontName="CN", fontSize=9,
            leading=13, textColor=HexColor("#2d3748"), leftIndent=6, spaceAfter=4,
        ),
        "tag": ParagraphStyle(
            "tag", parent=base["Normal"], fontName="CN", fontSize=8,
            textColor=ORANGE, spaceAfter=2,
        ),
        "footer": ParagraphStyle(
            "footer", parent=base["Normal"], fontName="CN", fontSize=8,
            textColor=HexColor("#718096"), alignment=TA_CENTER,
        ),
    }
    return s


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, A4[1] - 1.2 * cm, A4[0] - 2 * cm, A4[1] - 1.2 * cm)
    canvas.setFont("CN", 8)
    canvas.setFillColor(HexColor("#718096"))
    canvas.drawString(2 * cm, A4[1] - 1.0 * cm, "计算机网络 · 第三讲 · 新型传输层协议")
    canvas.drawRightString(A4[0] - 2 * cm, A4[1] - 1.0 * cm, f"第 {doc.page} 页")
    canvas.line(2 * cm, 1.2 * cm, A4[0] - 2 * cm, 1.2 * cm)
    canvas.restoreState()


def p(text, style):
    return Paragraph(text.replace("\n", "<br/>"), style)


def bullets(items, st):
    flow = []
    for it in items:
        flow.append(Paragraph("• " + it, st["bullet"]))
    return flow


# ===================== 图 =====================

def save_fig(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_dccp_lifecycle():
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.6))
    stages = [
        ("(a) 连接建立", [
            ("Client", "Server", "Request"),
            ("Server", "Client", "Response"),
            ("Client", "Server", "ACK"),
        ], ["CLOSED→REQUEST→OPEN", "LISTEN→RESPOND→OPEN"]),
        ("(b) 数据传输", [
            ("Client", "Server", "Data / DataAck"),
            ("Server", "Client", "ACK / DataAck"),
        ], ["OPEN", "OPEN"]),
        ("(c) 连接终止", [
            ("Server", "Client", "CloseReq"),
            ("Client", "Server", "Close"),
            ("Server", "Client", "Reset"),
        ], ["OPEN→CLOSEREQ→CLOSED", "OPEN→CLOSING→TIMEWAIT"]),
    ]
    for ax, (title, msgs, notes) in zip(axes, stages):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.plot([2, 2], [1, 9], color="#2b6cb0", lw=2)
        ax.plot([8, 8], [1, 9], color="#c05621", lw=2)
        ax.text(2, 9.4, "Client", ha="center", fontsize=9)
        ax.text(8, 9.4, "Server", ha="center", fontsize=9)
        n = len(msgs)
        for i, (a, b, lab) in enumerate(msgs):
            y = 8 - i * (5.5 / max(n, 1))
            x0, x1 = (2, 8) if a == "Client" else (8, 2)
            ax.annotate("", xy=(x1, y), xytext=(x0, y),
                        arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.4))
            ax.text(5, y + 0.25, lab, ha="center", fontsize=8, color="#1a365d")
        ax.text(5, 0.4, " / ".join(notes), ha="center", fontsize=7, color="#4a5568")
    fig.suptitle("DCCP 交互流程（连接建立 / 数据传输 / 连接终止）", fontsize=12, y=1.02)
    return save_fig(fig, "dccp_lifecycle.png")


def fig_mptcp_architecture():
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    boxes = [
        (1.5, 5.0, 7, 0.7, "应用程序（套接字抽象：一条逻辑连接）", "#ebf8ff"),
        (1.5, 3.9, 7, 0.7, "MPTCP 层（调度 / 路径管理 / 多路径拥塞控制）", "#bee3f8"),
        (1.2, 2.5, 3.2, 0.9, "TCP 子流1\n路径 A1↔B1", "#c6f6d5"),
        (5.6, 2.5, 3.2, 0.9, "TCP 子流2\n路径 A2↔B2", "#c6f6d5"),
        (1.5, 1.1, 7, 0.7, "网络层 IP（对 MPTCP 透明；TCP 基本头不变，用选项扩展）", "#faf5ff"),
    ]
    for x, y, w, h, t, c in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03",
                                    facecolor=c, edgecolor="#2b6cb0", lw=1.2))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(2.8, 3.4), xytext=(4, 3.9),
                arrowprops=dict(arrowstyle="->", color="#718096"))
    ax.annotate("", xy=(7.2, 3.4), xytext=(6, 3.9),
                arrowprops=dict(arrowstyle="->", color="#718096"))
    ax.set_title("MPTCP 在协议栈中的位置", fontsize=12, pad=8)
    return save_fig(fig, "mptcp_arch.png")


def fig_mptcp_join():
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.plot([2.5, 2.5], [1, 10], color="#2b6cb0", lw=2)
    ax.plot([9.5, 9.5], [1, 10], color="#c05621", lw=2)
    ax.text(2.5, 10.4, "主机A\n(A1,A2)", ha="center", fontsize=9)
    ax.text(9.5, 10.4, "主机B\n(B1,B2)", ha="center", fontsize=9)
    steps = [
        (9.2, "SYN+MP_CAPABLE", True),
        (8.0, "SYN/ACK+MP_CAPABLE(Key-B)", False),
        (6.8, "ACK+MP_CAPABLE(Key-A,Key-B)", True),
        (5.4, "SYN+MP_JOIN(Token-B,R-A,A2-ID)", True),
        (4.2, "SYN/ACK+MP_JOIN(HMAC-B,R-B,B2-ID)", False),
        (3.0, "ACK+MP_JOIN(HMAC-A)", True),
        (1.8, "ACK", False),
    ]
    for y, lab, left in steps:
        x0, x1 = (2.5, 9.5) if left else (9.5, 2.5)
        ax.annotate("", xy=(x1, y), xytext=(x0, y),
                    arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.3))
        ax.text(6, y + 0.25, lab, ha="center", fontsize=8, color="#1a365d")
    ax.text(6, 0.5, "先 MP_CAPABLE 初始化主连接，再 MP_JOIN 附加子流",
            ha="center", fontsize=9, color="#276749")
    ax.set_title("MPTCP 连接初始化与附加子流", fontsize=12)
    return save_fig(fig, "mptcp_join.png")


def fig_quic_stack():
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # TCP stack
    tcp = [
        (0.5, 4.6, "应用：浏览器 / 短视频"),
        (0.5, 3.5, "HTTP/2"),
        (0.5, 2.4, "TLS"),
        (0.5, 1.3, "TCP"),
        (0.5, 0.2, "IP"),
    ]
    quic = [
        (6.8, 4.6, "应用：浏览器 / 短视频"),
        (6.8, 3.5, "HTTP over QUIC (HTTP/3)"),
        (6.8, 2.0, "QUIC（用户态，含加密与多流）"),
        (6.8, 0.8, "UDP"),
        (6.8, 0.0, "IP"),
    ]
    ax.text(2.7, 5.5, "基于 TCP 的传输架构", ha="center", fontsize=10, fontweight="bold")
    ax.text(9.0, 5.5, "基于 QUIC 的传输架构", ha="center", fontsize=10, fontweight="bold")
    for x, y, t in tcp:
        h = 0.85 if "应用" not in t else 0.7
        ax.add_patch(FancyBboxPatch((x, y), 4.4, 0.85, boxstyle="round,pad=0.02",
                                    facecolor="#fed7d7", edgecolor="#c53030"))
        ax.text(x + 2.2, y + 0.42, t, ha="center", va="center", fontsize=8.5)
    for x, y, t in quic:
        ax.add_patch(FancyBboxPatch((x, y), 4.6, 0.85 if y > 0.1 else 0.7,
                                    boxstyle="round,pad=0.02",
                                    facecolor="#c6f6d5", edgecolor="#276749"))
        ax.text(x + 2.3, y + 0.4, t, ha="center", va="center", fontsize=8.5)
    ax.annotate("QUIC 替代 TCP+TLS+部分HTTP", xy=(6.7, 2.5), xytext=(5.2, 3.0),
                fontsize=8, color="#2b6cb0",
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    return save_fig(fig, "quic_stack.png")


def fig_quic_handshake():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    cases = [
        ("传统 TCP+TLS：3 RTT", [
            ("C→S", "TCP SYN"),
            ("S→C", "SYN/ACK"),
            ("C→S", "ACK + TLS ClientHello"),
            ("S→C", "TLS ServerHello/Cert"),
            ("C→S", "TLS Finished"),
            ("C→S", "加密数据"),
        ], "3 RTT 后才可传数据"),
        ("初步优化 QUIC：2 RTT", [
            ("C→S", "建连+加密请求"),
            ("S→C", "密钥 xx"),
            ("C→S", "密钥 yy"),
            ("C→S", "加密数据"),
        ], "2 RTT"),
        ("QUIC 1-RTT：数据随密钥", [
            ("C→S", "建连+加密请求"),
            ("S→C", "密钥 xx"),
            ("C→S", "密钥 yy + 加密数据"),
        ], "1 RTT 即可发送数据"),
    ]
    for ax, (title, steps, note) in zip(axes, cases):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 12)
        ax.axis("off")
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.plot([2, 2], [1, 11], color="#2b6cb0", lw=1.8)
        ax.plot([8, 8], [1, 11], color="#c05621", lw=1.8)
        ax.text(2, 11.4, "Client", ha="center", fontsize=8)
        ax.text(8, 11.4, "Server", ha="center", fontsize=8)
        for i, (d, lab) in enumerate(steps):
            y = 10 - i * 1.5
            left = d.startswith("C")
            x0, x1 = (2, 8) if left else (8, 2)
            ax.annotate("", xy=(x1, y), xytext=(x0, y),
                        arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.2))
            ax.text(5, y + 0.2, lab, ha="center", fontsize=7.5)
        ax.text(5, 0.3, note, ha="center", fontsize=8, color="#276749")
    fig.suptitle("QUIC 连接建立时延优化（对比 TCP+TLS）", fontsize=12, y=1.02)
    return save_fig(fig, "quic_handshake.png")


def fig_head_of_line():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
    # TCP HOL
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("TCP 多流复用：队头阻塞", fontsize=11, color="#c53030")
    colors = ["#fc8181", "#68d391", "#63b3ed"]
    labels = ["流A", "流B", "流C"]
    xs = [1.5, 3.5, 5.5, 7.5]
    # packet sequence with loss on A
    seq = [(0, "A1"), (1, "B1"), (2, "A2✗"), (0, "C1")]
    for i, (ci, lab) in enumerate(seq):
        x = xs[i]
        face = "#feb2b2" if "✗" in lab else colors[ci]
        ax.add_patch(Rectangle((x, 3.2), 1.6, 1.2, facecolor=face, edgecolor="black"))
        ax.text(x + 0.8, 3.8, lab.replace("✗", ""), ha="center", va="center", fontsize=9)
        if "✗" in lab:
            ax.text(x + 0.8, 2.7, "丢失", ha="center", color="#c53030", fontsize=9)
    ax.text(5, 1.2, "后续流B/C 也必须等待 A2 重传后才能交付",
            ha="center", fontsize=9, color="#c53030")
    ax.text(5, 5.3, "同一 TCP 连接字节流（全局有序）", ha="center", fontsize=9)

    # QUIC
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("QUIC：无队头阻塞的多流复用", fontsize=11, color="#276749")
    for i, (name, y, c) in enumerate([("流A", 4.2, "#fc8181"), ("流B", 2.8, "#68d391"), ("流C", 1.4, "#63b3ed")]):
        ax.add_patch(Rectangle((1.2, y), 1.5, 0.9, facecolor=c, edgecolor="black"))
        ax.text(1.95, y + 0.45, f"{name}-1", ha="center", va="center", fontsize=8)
        ax.add_patch(Rectangle((3.5, y), 1.5, 0.9,
                               facecolor="#feb2b2" if i == 0 else c, edgecolor="black"))
        ax.text(4.25, y + 0.45, f"{name}-2", ha="center", va="center", fontsize=8)
        if i == 0:
            ax.text(4.25, y - 0.35, "丢失仅影响流A", ha="center", color="#c53030", fontsize=8)
        else:
            ax.text(6.5, y + 0.45, "可继续交付 ✓", ha="left", color="#276749", fontsize=8)
    ax.text(5, 0.4, "流内有序（部分有序），流间独立", ha="center", fontsize=9, color="#276749")
    return save_fig(fig, "hol_blocking.png")


def fig_quic_packet():
    fig, ax = plt.subplots(figsize=(9.5, 2.8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 4)
    ax.axis("off")
    parts = [
        (0.3, 2.8, 2.2, "UDP 头", "#bee3f8"),
        (2.6, 2.8, 1.6, "Flags", "#faf089"),
        (4.3, 2.8, 2.4, "Connection ID", "#9ae6b4"),
        (6.8, 2.8, 2.0, "Packet No.", "#fbd38d"),
        (8.9, 2.8, 1.5, "……", "#e2e8f0"),
        (10.5, 2.8, 3.0, "QUIC 数据(Frames)", "#c6f6d5"),
    ]
    for x, y, w, t, c in parts:
        ax.add_patch(FancyBboxPatch((x, y), w, 0.9, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="#2d3748"))
        ax.text(x + w / 2, y + 0.45, t, ha="center", va="center", fontsize=9)
    ax.text(7, 1.6, "QUIC 包作为 UDP 载荷；IANA 建议使用 UDP 443 端口",
            ha="center", fontsize=10)
    ax.text(7, 0.7, "Packet Number 单调递增（含重传）；Offset 用于流内排序与去重",
            ha="center", fontsize=9, color="#2b6cb0")
    ax.set_title("QUIC 包格式（概念简化）", fontsize=12)
    return save_fig(fig, "quic_packet.png")


def fig_connection_migration():
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.5, 2.2), 2.8, 2.2, boxstyle="round,pad=0.05",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(1.9, 3.8, "手机客户端", ha="center", fontsize=10, fontweight="bold")
    ax.text(1.9, 3.1, "Wi-Fi\n1.2.3.4", ha="center", fontsize=9)
    ax.text(1.9, 2.4, "→ 4G\n5.6.7.8", ha="center", fontsize=9, color="#c05621")

    ax.add_patch(FancyBboxPatch((8.5, 2.5), 3, 1.6, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(10, 3.3, "服务器", ha="center", fontsize=10, fontweight="bold")
    ax.text(10, 2.8, "识别 Connection ID", ha="center", fontsize=9)

    ax.annotate("", xy=(8.4, 3.3), xytext=(3.4, 3.3),
                arrowprops=dict(arrowstyle="<->", color="#2b6cb0", lw=2))
    ax.text(5.9, 3.7, "同一 Connection ID", ha="center", fontsize=10, color="#276749")
    ax.text(5.9, 1.4, "TCP：四元组变化 → 断连重建\nQUIC：Connection ID 不变 → 连接迁移，无需应用干预",
            ha="center", fontsize=9)
    ax.set_title("IP/端口切换：TCP 断连 vs QUIC 连接迁移", fontsize=12)
    return save_fig(fig, "conn_migration.png")


def fig_mptcp_fairness():
    fig, ax = plt.subplots(figsize=(7.5, 3.5))
    ax.bar(["常规 TCP", "MPTCP\n(理想公平)", "若按子流数\n独占(不公平)"],
           [0.5, 0.5, 2 / 3],
           color=["#63b3ed", "#68d391", "#fc8181"], edgecolor="#2d3748")
    ax.set_ylabel("瓶颈带宽占比")
    ax.set_ylim(0, 1)
    ax.set_title("瓶颈共享：MPTCP 公平性目标")
    for i, v in enumerate([0.5, 0.5, 2 / 3]):
        ax.text(i, v + 0.03, f"{v:.2f}", ha="center", fontsize=10)
    ax.text(1, -0.22, "两子流总份额应≈单路径TCP，而非 2/3",
            ha="center", fontsize=9, transform=ax.get_xaxis_transform())
    return save_fig(fig, "mptcp_fairness.png")


# ===================== 知识条目 =====================

KNOWLEDGE_ENTRIES = []  # filled when building; count tracked


def add_entry(story, st, title, body_lines, entry_counter):
    entry_counter[0] += 1
    story.append(p(f"{entry_counter[0]}. {title}", st["h3"]))
    for line in body_lines:
        story.append(p("• " + line, st["bullet"]))
    return entry_counter[0]


def build_knowledge_pdf():
    st = styles()
    path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
    )
    story = []
    cnt = [0]

    story.append(p("计算机网络 · 知识清单", st["title"]))
    story.append(p("第三讲（5）：新型传输层协议 — DCCP / MPTCP / QUIC", st["subtitle"]))
    story.append(p(
        "依据课件《传输层（5）：新型传输层协议》整理，便于复习与自测。",
        st["small"],
    ))
    story.append(Spacer(1, 6))

    # ---- DCCP ----
    story.append(p("一、DCCP：UDP + 拥塞控制", st["h1"]))
    add_entry(story, st, "UDP 的问题与动机", [
        "视频会议、在线游戏等延迟敏感、可容忍少量丢包的应用常选 UDP。",
        "UDP 无拥塞控制：拥塞时不降速，损害应用性能，且对 TCP 不友好（抢占 TCP 让出的带宽）。",
        "解决思路：给 UDP 增加拥塞控制 → DCCP。",
    ], cnt)
    add_entry(story, st, "DCCP 本质与服务特性", [
        "DCCP = UDP + 拥塞控制：增加 ACK、包序列号、面向连接等手段。",
        "提供不可靠数据报流服务：报文可丢失、乱序；无流量控制。",
        "模块化拥塞控制：应用按需选择机制；位于传输层。",
    ], cnt)
    add_entry(story, st, "连接模型与报文类型", [
        "面向连接；全双工由两个方向半连接组成；同向 Data 与 ACK 可合并为 DataAck。",
        "建连：Request / Response / Ack；数据：Data / DataAck / Ack；终止：CloseReq / Close / Reset；同步：Sync / SyncAck。",
        "状态：Client CLOSED→REQUEST→OPEN；Server LISTEN→RESPOND→OPEN；终止可经 CLOSEREQ/CLOSING/TIMEWAIT。",
    ], cnt)
    img = fig_dccp_lifecycle()
    story.append(Image(img, width=16.5 * cm, height=5.8 * cm))
    story.append(Spacer(1, 4))

    add_entry(story, st, "报文格式要点", [
        "报文含 Generic Header、Additional Fields、Options、Application Payload。",
        "关键字段：Source/Dest Port、Data Offset、CCVal、CsCov、Checksum、Type、Sequence Number。",
        "X=1 用常规（长短）序号；X=0 用短序号。",
    ], cnt)
    add_entry(story, st, "拥塞控制 CCID", [
        "半连接可选用不同拥塞控制；用 1 字节 CCID 标识，建连时协商。",
        "CCID2：TCP-like — 发送窗口、ACK（含 SACK 信息）、丢包/ECN 窗口减半、正常 ACK 线性增。",
        "CCID3：TFRC — 接收方报丢包率，发送方按速率发包，调节更平滑。",
        "Seq/ACK 仅服务拥塞控制：不要求可靠传输；发现丢包也无重传义务。",
    ], cnt)

    # ---- MPTCP ----
    story.append(p("二、MPTCP：多路径 TCP", st["h1"]))
    add_entry(story, st, "传统 TCP 不足与 MPTCP 定义", [
        "传统 TCP 仅单路径（单接口）；多接口设备（移动网、数据中心）具备多路径物理基础。",
        "MPTCP：将单一数据流切分为若干 TCP 子流，同时多路径传输。",
        "优势：带宽聚合；单路径恶化/中断时提升可靠性。",
    ], cnt)
    add_entry(story, st, "体系位置与术语", [
        "位于套接字与 TCP 之间；对应用透明（单连接抽象）；对网络层透明（TCP 基本头不变，用新选项）。",
        "路径：一对本地/远程接口，四元组 &lt;本地IP,本地端口,远程IP,远程端口&gt;。",
        "子流：单路径上的 TCP 流；MPTCP 连接 = 一个或多个子流的集合。",
    ], cnt)
    img = fig_mptcp_architecture()
    story.append(Image(img, width=15 * cm, height=7.2 * cm))

    add_entry(story, st, "连接管理选项", [
        "MP_CAPABLE：建立 MPTCP 连接；MP_JOIN：附加新子流。",
        "ADD_ADDR / REMOVE_ADDR：显式增删路径；MP_FASTCLOSE：关闭所有子流。",
        "流程：先初始化一条类三次握手的 MPTCP 连接，再附加其它子流。",
    ], cnt)
    add_entry(story, st, "初始化与附加子流", [
        "初始化：SYN+MP_CAPABLE → SYN/ACK+MP_CAPABLE(Key-B) → ACK+MP_CAPABLE(Key-A,Key-B)，交换密钥。",
        "附加：SYN+MP_JOIN(Token-B,R-A,地址ID) → SYN/ACK+MP_JOIN(HMAC,R-B,地址ID) → ACK+MP_JOIN(HMAC) → ACK。",
        "Token 由对端 Key 生成以指定连接；HMAC 基于密钥与随机数做认证。",
    ], cnt)
    img = fig_mptcp_join()
    story.append(Image(img, width=15.5 * cm, height=8.2 * cm))

    add_entry(story, st, "路径管理与关闭", [
        "隐式新增路径：MP_JOIN；显式新增：ADD_ADDR（ECHO=0 发出 / ECHO=1 响应），可只加路径不立刻开子流。",
        "删除：REMOVE_ADDR(地址ID)；关单子流同普通 TCP；关全部：MP_FASTCLOSE(+对端密钥) → ACK/RST。",
    ], cnt)
    add_entry(story, st, "数据调度", [
        "多路径延迟/带宽差异易致乱序，接收缓存积压影响实时性与吞吐。",
        "调度依据拥塞窗口与路径延迟按比例分配，尽力按序到达，降低乱序危害。",
    ], cnt)
    add_entry(story, st, "拥塞控制三目标与公平性", [
        "吞吐：总吞吐不低于最优单路径 TCP；公平：同瓶颈不多侵占单路径 TCP；均衡：流量迁往更好路径。",
        "公平重点：两 MPTCP 子流与一常规 TCP 共享瓶颈时，MPTCP 总份额应为 1/2 而非 2/3。",
        "方法：限制各子流窗口增速之和 ≤ 单路径 TCP 窗口增速。",
    ], cnt)
    img = fig_mptcp_fairness()
    story.append(Image(img, width=12 * cm, height=5.5 * cm))
    add_entry(story, st, "应用现状（课件要点）", [
        "Linux 内核支持 MPTCP；iOS 优先 Wi-Fi、蜂窝作备用并可后台切换。",
        "三星 Galaxy S6 等、Citrix Netscaler、F5 BIG-IP、Tessares 等有部署；另有华为 Link Turbo 等讨论。",
    ], cnt)

    # ---- QUIC ----
    story.append(p("三、QUIC：UDP 之上的现代传输", st["h1"]))
    add_entry(story, st, "TCP 痛点驱动 QUIC", [
        "TCP 在内核：应用难改，OS 更新跟不上应用节奏。",
        "TLS+TCP 握手约需 3 RTT；低时延与加密流量趋势强烈。",
        "多流复用存在队头阻塞：TCP 全局有序，一流失包拖累全部。",
    ], cnt)
    add_entry(story, st, "QUIC 定位与架构", [
        "QUIC = UDP 基础 + TCP/TLS/HTTP 特性；用户态实现；底层 UDP。",
        "替代 TCP、TLS 与部分 HTTP 功能；拥塞控制模块化（可用 CUBIC 等）。",
        "栈对比：HTTP/2+TLS+TCP+IP → HTTP over QUIC + QUIC + UDP + IP。",
    ], cnt)
    img = fig_quic_stack()
    story.append(Image(img, width=16 * cm, height=6.5 * cm))

    add_entry(story, st, "连接建立时延", [
        "传统 TCP+TLS 串行约 3 RTT；优化后传输与加密并行约 2 RTT。",
        "QUIC 可将首段加密数据随密钥发送，建连可低至 1 RTT（另有 0-RTT 思想，课件强调 1RTT）。",
    ], cnt)
    img = fig_quic_handshake()
    story.append(Image(img, width=16.5 * cm, height=5.8 * cm))

    add_entry(story, st, "包格式与端口", [
        "QUIC 包作 UDP 载荷；建议 UDP 443。",
        "简化头：Flags、连接标识符、包号等；数据区含多种 Frame（课件称 20+ 种，概念简化）。",
    ], cnt)
    img = fig_quic_packet()
    story.append(Image(img, width=16 * cm, height=4.5 * cm))

    add_entry(story, st, "多数据流与无队头阻塞", [
        "TCP：1 连接 ≈ 1 对双向字节流；QUIC：一连接多 streams，一包可含多 stream 数据。",
        "独立多流复用：一流丢失不影响其它流交付；流内有序（部分有序）vs TCP 全局有序。",
        "单流占用接收缓冲受限流控约束。",
    ], cnt)
    img = fig_head_of_line()
    story.append(Image(img, width=16.5 * cm, height=5.8 * cm))

    add_entry(story, st, "Packet Number / Offset / RTT", [
        "分离「确认接收」与「向上交付」：Packet Number 用于 ACK；Offset 用于流内去重与顺序。",
        "Connection ID 标识连接；Packet Number 单调递增且每包唯一（含重传）。",
        "解决 TCP 重传歧义（重传复用同序号 → ACK 不清）；接收端反馈收包到 ACK 时延，RTT 更准。",
    ], cnt)
    add_entry(story, st, "连接迁移（IP/端口切换）", [
        "手机 Wi-Fi↔蜂窝导致 IP 变化；TCP 依四元组会断连需重建。",
        "QUIC 用 Connection ID 识别连接，地址变化可快速恢复；传输层管理切换，应用无需重复造轮子。",
    ], cnt)
    img = fig_connection_migration()
    story.append(Image(img, width=15 * cm, height=5.8 * cm))

    add_entry(story, st, "部署与演进", [
        "整包加密，防中间盒识别/篡改；用户态与 OS 解耦，可与应用同迭代；可自定义拥塞控制。",
        "多版本并存需版本协商（尽量不引入额外时延）。",
        "发展：Google 2012 设计；2013 Chromium 测试；2014 HTTPS 底层部署；2016 IETF 工作组；2017 约 7% 流量；2018 HTTP/3 弃 TCP 改 QUIC；2020 Facebook 等大规模使用；2022 HTTP/3 发布。",
    ], cnt)

    story.append(p("四、易混对比速查", st["h1"]))
    add_entry(story, st, "三者对照", [
        "DCCP：不可靠 + 可协商拥塞控制；面向半连接；不为可靠性重传。",
        "MPTCP：可靠多路径；TCP 选项扩展；关注瓶颈公平与调度乱序。",
        "QUIC：用户态 UDP；加密内建；多流无队头阻塞；连接迁移与低握手时延。",
    ], cnt)
    add_entry(story, st, "与课件总结线呼应", [
        "拥塞控制演进（Tahoe/Reno/…/BBR/DCTCP）之后，新型传输层协议主线为 DCCP、MPTCP、QUIC。",
    ], cnt)

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, cnt[0]


# ===================== 测试题 =====================

def build_quiz_pdf():
    st = styles()
    path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
    )
    story = []
    qn = 0

    def qtag(level, typ):
        return p(f"【{level} · {typ}】", st["tag"])

    def next_q(title):
        nonlocal qn
        qn += 1
        story.append(p(f"第{qn}题　{title}", st["q"]))
        return qn

    story.append(p("计算机网络 · 测试题（含答案详解）", st["title"]))
    story.append(p("第三讲（5）：新型传输层协议", st["subtitle"]))
    story.append(p(
        "题型含单选、多选、判断、填空、简答、画图、论述；难度分简单/较难。答案紧随每题，画图题嵌入示意图。",
        st["small"],
    ))
    story.append(Spacer(1, 8))

    # 1 单选 简单
    story.append(qtag("简单", "单选"))
    next_q("DCCP 的本质描述最准确的是：")
    for opt in ["A. 可靠字节流 + 强制重传", "B. UDP + 拥塞控制（不可靠数据报流）",
                "C. 多路径 TCP 子流聚合", "D. 用户态 TLS 替代协议"]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：B", st["ans"]))
    story.append(p("解析：课件定义 DCCP=UDP+拥塞控制，提供不可靠数据报流，无流量控制，Seq/ACK 服务拥塞控制而非可靠交付。", st["explain"]))

    # 2 单选
    story.append(qtag("简单", "单选"))
    next_q("DCCP 中标识拥塞控制算法的字段是：")
    for opt in ["A. CsCov", "B. CCVal", "C. CCID", "D. Data Offset"]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：C", st["ans"]))
    story.append(p("解析：1 字节 CCID 标识机制；RFC 定义 CCID2（TCP-like）与 CCID3（TFRC）。", st["explain"]))

    # 3 单选
    story.append(qtag("简单", "单选"))
    next_q("MPTCP 在协议栈中的位置是：")
    for opt in ["A. 应用层之上", "B. 套接字与 TCP 之间", "C. IP 与链路层之间", "D. 仅存在于中间盒"]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：B", st["ans"]))
    story.append(p("解析：对应用透明提供单连接抽象；通过 TCP 选项扩展，对网络层亦透明。", st["explain"]))

    # 4 单选
    story.append(qtag("简单", "单选"))
    next_q("用于把新子流附加到已有 MPTCP 连接的选项是：")
    for opt in ["A. MP_CAPABLE", "B. MP_JOIN", "C. ADD_ADDR", "D. MP_FASTCLOSE"]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：B", st["ans"]))
    story.append(p("解析：MP_CAPABLE 建主连接；MP_JOIN 附加子流；ADD_ADDR 宣布路径；MP_FASTCLOSE 关全部。", st["explain"]))

    # 5 单选
    story.append(qtag("简单", "单选"))
    next_q("IANA 建议 QUIC 使用的 UDP 端口是：")
    for opt in ["A. 80", "B. 53", "C. 443", "D. 8080"]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：C", st["ans"]))
    story.append(p("解析：课件明确建议 QUIC 使用 UDP 443。", st["explain"]))

    # 6 单选 较难
    story.append(qtag("较难", "单选"))
    next_q("关于 QUIC Packet Number，正确的是：")
    for opt in [
        "A. 重传时复用原包号，便于接收端识别",
        "B. 单调递增且含重传在内每个包号唯一，消除 ACK 歧义",
        "C. 仅在流内有效，连接级可重复",
        "D. 等同于 TCP 的 Sequence Number，兼作交付偏移",
    ]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：B", st["ans"]))
    story.append(p(
        "解析：QUIC 分离确认与交付：Packet Number 用于 ACK；Offset 用于流内顺序。重传也换新包号，避免 TCP 重传歧义影响 RTT。",
        st["explain"],
    ))

    # 7 多选
    story.append(qtag("较难", "多选"))
    next_q("下列哪些属于 IETF MPTCP 拥塞控制设计目标？")
    for opt in [
        "A. 总吞吐不低于最优单路径 TCP",
        "B. 同瓶颈处不过度侵占单路径 TCP",
        "C. 尽量把流量从拥塞路径迁到更好路径",
        "D. 强制每条子流窗口独立按 Reno 翻倍增长且互不限制",
    ]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：A、B、C", st["ans"]))
    story.append(p(
        "解析：三目标为提升吞吐、公平性、均衡拥塞。实现上限制各子流窗口增速之和不超过单路径 TCP，故 D 错误。",
        st["explain"],
    ))

    # 8 多选
    story.append(qtag("简单", "多选"))
    next_q("QUIC 相对传统 TCP+TLS 栈的特点包括：")
    for opt in [
        "A. 用户态实现，便于与应用同迭代",
        "B. 内建加密，整包加密削弱中间盒篡改",
        "C. 必须依赖内核修改才能更新拥塞控制",
        "D. 一连接多 stream，缓解队头阻塞",
    ]:
        story.append(p(opt, st["opt"]))
    story.append(p("答案：A、B、D", st["ans"]))
    story.append(p("解析：用户态与 OS 解耦，可自定义拥塞控制，故 C 错。", st["explain"]))

    # 9 判断
    story.append(qtag("简单", "判断"))
    next_q("DCCP 发现丢包后必须像 TCP 一样重传该数据报。（对/错）")
    story.append(p("答案：错", st["ans"]))
    story.append(p("解析：Seq/ACK 只为拥塞控制；发送方无可靠重传义务。", st["explain"]))

    # 10 判断
    story.append(qtag("简单", "判断"))
    next_q("MPTCP 修改了 TCP 基本首部格式，因此中间路由器必须升级才能转发。（对/错）")
    story.append(p("答案：错", st["ans"]))
    story.append(p("解析：基本头不变，仅新选项；对网络层透明。", st["explain"]))

    # 11 判断
    story.append(qtag("较难", "判断"))
    next_q("QUIC 保持整个连接上所有 stream 的全局字节有序交付。（对/错）")
    story.append(p("答案：错", st["ans"]))
    story.append(p("解析：仅流内有序（部分有序）；流间独立，一流丢包不阻塞其它流。", st["explain"]))

    # 12 填空
    story.append(qtag("简单", "填空"))
    next_q("DCCP 的 CCID2 称为 ______ 拥塞控制；CCID3 称为 ______（TFRC）。")
    story.append(p("答案：TCP-like；TCP-Friendly Rate Control（TCP 友好速率控制）", st["ans"]))
    story.append(p("解析：CCID2 类 TCP 窗口；CCID3 按丢包率算速率，调节更平滑。", st["explain"]))

    # 13 填空
    story.append(qtag("简单", "填空"))
    next_q("MPTCP 中，______ 选项用于建立连接并交换密钥；关闭所有子流使用 ______。")
    story.append(p("答案：MP_CAPABLE；MP_FASTCLOSE", st["ans"]))
    story.append(p("解析：见课件连接管理选项列表。", st["explain"]))

    # 14 填空
    story.append(qtag("较难", "填空"))
    next_q("传统 TLS+TCP 握手约需 ______ 个 RTT；课件中 QUIC 可将建连优化到 ______ RTT（数据随密钥发送）。")
    story.append(p("答案：3；1", st["ans"]))
    story.append(p("解析：串行 3RTT → 并行约 2RTT → 数据随密钥 1RTT。", st["explain"]))

    # 15 填空
    story.append(qtag("简单", "填空"))
    next_q("QUIC 用 ______ 标识连接以支持地址切换；用 ______ 确认收包；用 stream 内 ______ 判断重复与顺序。")
    story.append(p("答案：Connection ID；Packet Number；Offset", st["ans"]))
    story.append(p("解析：三者分工是 QUIC 相对 TCP Seq 语义的重要改进。", st["explain"]))

    # 16 简答
    story.append(qtag("简单", "简答"))
    next_q("为什么说纯 UDP 对 TCP「不友好」？DCCP 如何缓解？")
    story.append(p(
        "答案要点：拥塞时 UDP 不降速，TCP 因拥塞控制让出的带宽被 UDP 占用，损害公平与整体性能。"
        "DCCP 在 UDP 风格服务上加入 ACK、序号与可协商拥塞控制（CCID2/3），使流量能感知并响应拥塞。",
        st["ans"],
    ))

    # 17 简答 较难
    story.append(qtag("较难", "简答"))
    next_q("简述 MPTCP 附加子流时 Token 与 HMAC 的作用。")
    story.append(p(
        "答案要点：发起方由 Key-B 生成 Token-B，指明子流要加入哪条 MPTCP 连接；双方用此前交换的密钥与随机数计算 HMAC，"
        "在 MP_JOIN 三次/四次交互中互验，防止错误附着或未授权加入。",
        st["ans"],
    ))

    # 18 简答
    story.append(qtag("较难", "简答"))
    next_q("解释 TCP「重传歧义」及 QUIC 的解决办法，并说明对 RTT 测量的影响。")
    story.append(p(
        "答案要点：TCP 重传复用同一序号，ACK 无法区分原传/重传，RTT 样本可能错误。"
        "QUIC 每个包（含重传）使用新的单调 Packet Number，ACK 无歧义；接收端还可反馈收包到发 ACK 的时延，RTT 更精确。",
        st["ans"],
    ))

    # 19 画图
    story.append(PageBreak())
    story.append(qtag("较难", "画图"))
    next_q("画出 DCCP 连接建立、数据传输、连接终止的交互示意（标注主要报文类型）。")
    story.append(p("作答要求：分三段时序；包含 Request/Response/ACK、Data/DataAck、CloseReq/Close/Reset 等。", st["opt"]))
    story.append(p("参考答案图：", st["ans"]))
    story.append(Image(fig_dccp_lifecycle(), width=16.5 * cm, height=5.8 * cm))
    story.append(p(
        "解析：建连 Client 主动 Request；数据期双向 Data/ACK 可合并 DataAck；终止常由 Server 发 CloseReq，Client Close，Server Reset，Client 可经 TIMEWAIT。",
        st["explain"],
    ))

    # 20 画图
    story.append(qtag("较难", "画图"))
    next_q("画出 MPTCP「先 MP_CAPABLE 再 MP_JOIN」的时序，并标注 Key/Token/HMAC 出现位置。")
    story.append(p("参考答案图：", st["ans"]))
    story.append(Image(fig_mptcp_join(), width=15.5 * cm, height=8.0 * cm))
    story.append(p(
        "解析：主连接三次握手交换 Key；子流用 Token 定位连接，用 HMAC 与地址 ID 完成认证附加。",
        st["explain"],
    ))

    # 21 画图
    story.append(qtag("较难", "画图"))
    next_q("对比画出 TCP 多流复用队头阻塞与 QUIC 多 stream 无队头阻塞。")
    story.append(p("参考答案图：", st["ans"]))
    story.append(Image(fig_head_of_line(), width=16.5 * cm, height=5.8 * cm))
    story.append(p(
        "解析：TCP 全局有序 → 一包丢失阻塞连接上所有复用流；QUIC 流独立、流内有序 → 丢失只影响相关 stream。",
        st["explain"],
    ))

    # 22 画图
    story.append(qtag("简单", "画图"))
    next_q("画出基于 TCP 与基于 QUIC 的协议栈对比图。")
    story.append(p("参考答案图：", st["ans"]))
    story.append(Image(fig_quic_stack(), width=16 * cm, height=6.5 * cm))
    story.append(p("解析：QUIC 合并传输、加密与部分 HTTP 功能，落在 UDP 之上、用户态。", st["explain"]))

    # 23 画图
    story.append(qtag("较难", "画图"))
    next_q("画出传统 TCP+TLS（3RTT）、优化（2RTT）与 QUIC（1RTT）握手对比示意。")
    story.append(p("参考答案图：", st["ans"]))
    story.append(Image(fig_quic_handshake(), width=16.5 * cm, height=5.8 * cm))
    story.append(p("解析：关键差别是传输建连与加密建连是否并行，以及首包数据能否随密钥发出。", st["explain"]))

    # 24 画图
    story.append(qtag("简单", "画图"))
    next_q("示意 Wi-Fi 切换到 4G 时，QUIC 如何依靠 Connection ID 保持连接。")
    story.append(p("参考答案图：", st["ans"]))
    story.append(Image(fig_connection_migration(), width=15 * cm, height=5.8 * cm))
    story.append(p("解析：TCP 绑四元组会断；QUIC 以 Connection ID 识别，传输层完成迁移。", st["explain"]))

    # 25 论述
    story.append(PageBreak())
    story.append(qtag("较难", "论述"))
    next_q("从「服务语义、路径模型、部署位置、队头阻塞、连接迁移」五方面比较 DCCP、MPTCP、QUIC。")
    story.append(p(
        "参考答案：\n"
        "1) 服务语义：DCCP 不可靠数据报+拥塞控制；MPTCP 可靠字节流（多子流）；QUIC 可靠/多流且加密内建（另有不可靠扩展讨论）。\n"
        "2) 路径模型：DCCP/单路径；MPTCP 主动多路径子流；QUIC 单连接多 stream，并用 Connection ID 支持地址迁移（非经典多路径聚合同 MPTCP）。\n"
        "3) 部署位置：DCCP/MPTCP 偏内核协议栈；QUIC 用户态，迭代快。\n"
        "4) 队头阻塞：MPTCP 每子流仍是 TCP；应用层多对象复用同一 TCP 仍有 HOL；QUIC 流级隔离显著缓解。\n"
        "5) 连接迁移：MPTCP 可用多接口并存；QUIC 强调 IP/端口变化仍识别同一连接；DCCP 无课件所述迁移机制。",
        st["ans"],
    ))

    # 26 论述
    story.append(qtag("较难", "论述"))
    next_q("为何 MPTCP 强调「两子流共享瓶颈时总份额应为 1/2 而非 2/3」？如何实现？")
    story.append(p("参考配图：", st["ans"]))
    story.append(Image(fig_mptcp_fairness(), width=12 * cm, height=5.5 * cm))
    story.append(p(
        "参考答案：若每子流都像独立 TCP 抢带宽，两条子流会占约 2/3，对单路径 TCP 不公平。"
        "设计要求 MPTCP 聚合吞吐≈单路径 TCP 份额（示例中 1/2）。实现上限制各子流窗口增长速度之和不超过单路径 TCP 增速，"
        "并在满足吞吐与公平前提下把负载迁离更拥塞路径。",
        st["ans"],
    ))

    # 27 论述
    story.append(qtag("较难", "论述"))
    next_q("结合网页多图片传输，论述「单独 TCP 连接 / 单 TCP 多路复用 / QUIC 多 stream」三种方式的权衡。")
    story.append(p(
        "参考答案：\n"
        "• 每图一连接：无跨流 HOL，但握手与慢启动成本高，尤其小对象。\n"
        "• 单 TCP 复用：连接复用高效，但 TCP 全局有序导致一流失包拖垮整页。\n"
        "• QUIC 多 stream：单连接低开销 + 流独立交付，兼顾效率与尾延迟；再叠加 1RTT 握手与连接迁移，更适合移动与 HTTPS 场景。",
        st["ans"],
    ))

    # 28 综合
    story.append(qtag("较难", "综合简答"))
    next_q("课件总结将「拥塞控制算法演进」与「DCCP/MPTCP/QUIC」并列。请说明新型协议与拥塞控制的关系（各举一点）。")
    story.append(p(
        "答案要点：DCCP 把拥塞控制做成可插拔 CCID，服务不可靠应用；MPTCP 要在多子流上联合做公平与均衡的拥塞控制；"
        "QUIC 模块化拥塞控制（如 CUBIC）且因用户态/加密便于快速试验新算法，而不必等内核升级。",
        st["ans"],
    ))

    story.append(Spacer(1, 12))
    story.append(p(f"—— 全卷共 {qn} 题（含画图与论述）；答案均附详解 ——", st["footer"]))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, qn


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # 同步提取文本到公共目录
    extract_dir = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_extracted_texts"
    os.makedirs(extract_dir, exist_ok=True)
    src = r"C:\Users\pyh\Desktop\_pptx11_text.txt"
    dst = os.path.join(extract_dir, "11_第三讲_新型传输层协议.txt")
    if os.path.exists(src):
        with open(src, "r", encoding="utf-8") as f:
            data = f.read()
        with open(dst, "w", encoding="utf-8") as f:
            f.write(data)

    k_path, k_n = build_knowledge_pdf()
    q_path, q_n = build_quiz_pdf()
    summary = os.path.join(OUT_DIR, "_summary.txt")
    with open(summary, "w", encoding="utf-8") as f:
        f.write(f"知识清单: {k_path}\n条目数: {k_n}\n")
        f.write(f"测试题: {q_path}\n题量: {q_n}\n")
    print("KNOWLEDGE", k_path, "ENTRIES", k_n)
    print("QUIZ", q_path, "QUESTIONS", q_n)


if __name__ == "__main__":
    main()
