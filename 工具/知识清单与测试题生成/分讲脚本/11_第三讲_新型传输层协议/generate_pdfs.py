# -*- coding: utf-8 -*-
"""第11讲：新型传输层协议 — 知识清单 + 测试题(含答案) PDF生成"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, ListFlowable, ListItem, HRFlowable,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\11_第三讲_新型传输层协议"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
]
FONT_PATH = None
for p in FONT_CANDIDATES:
    if os.path.exists(p):
        FONT_PATH = p
        break
if FONT_PATH is None:
    raise SystemExit("No Chinese font found")

pdfmetrics.registerFont(TTFont("CN", FONT_PATH, subfontIndex=0))
try:
    pdfmetrics.registerFont(TTFont("CNB", FONT_PATH, subfontIndex=1 if FONT_PATH.endswith(".ttc") else 0))
except Exception:
    pdfmetrics.registerFont(TTFont("CNB", FONT_PATH, subfontIndex=0))

# matplotlib Chinese
fp = font_manager.FontProperties(fname=FONT_PATH)
plt.rcParams["font.family"] = fp.get_name()
plt.rcParams["axes.unicode_minus"] = False
# force fontproperties usage via default
matplotlib.rcParams["font.sans-serif"] = [fp.get_name(), "Microsoft YaHei", "SimHei", "SimSun"]

C_PRIMARY = HexColor("#1a365d")
C_ACCENT = HexColor("#2b6cb0")
C_LIGHT = HexColor("#ebf8ff")
C_WARN = HexColor("#c53030")
C_OK = HexColor("#276749")
C_GRAY = HexColor("#4a5568")


def styles():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle(name="TitleCN", fontName="CNB", fontSize=18, leading=24,
                          textColor=C_PRIMARY, alignment=TA_CENTER, spaceAfter=12))
    ss.add(ParagraphStyle(name="H1CN", fontName="CNB", fontSize=14, leading=20,
                          textColor=C_PRIMARY, spaceBefore=14, spaceAfter=6))
    ss.add(ParagraphStyle(name="H2CN", fontName="CNB", fontSize=12, leading=17,
                          textColor=C_ACCENT, spaceBefore=10, spaceAfter=4))
    ss.add(ParagraphStyle(name="H3CN", fontName="CNB", fontSize=11, leading=15,
                          textColor=C_GRAY, spaceBefore=6, spaceAfter=3))
    ss.add(ParagraphStyle(name="BodyCN", fontName="CN", fontSize=10, leading=15,
                          textColor=black, alignment=TA_JUSTIFY, spaceAfter=3))
    ss.add(ParagraphStyle(name="BulletCN", fontName="CN", fontSize=10, leading=14,
                          leftIndent=12, spaceAfter=2))
    ss.add(ParagraphStyle(name="SmallCN", fontName="CN", fontSize=9, leading=12,
                          textColor=C_GRAY))
    ss.add(ParagraphStyle(name="QCN", fontName="CN", fontSize=10.5, leading=15,
                          spaceBefore=8, spaceAfter=3))
    ss.add(ParagraphStyle(name="AnsCN", fontName="CN", fontSize=10, leading=14,
                          textColor=C_OK, leftIndent=6, spaceAfter=2))
    ss.add(ParagraphStyle(name="ExplainCN", fontName="CN", fontSize=9.5, leading=13.5,
                          textColor=C_GRAY, leftIndent=6, spaceAfter=4))
    ss.add(ParagraphStyle(name="CenterCN", fontName="CN", fontSize=10, leading=14,
                          alignment=TA_CENTER))
    ss.add(ParagraphStyle(name="MetaCN", fontName="CN", fontSize=9, leading=12,
                          textColor=C_GRAY, alignment=TA_CENTER, spaceAfter=8))
    return ss


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def bullet(text, st):
    return P("• " + text, st["BulletCN"])


def save_fig(fig, name, dpi=140):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ===================== FIGURES =====================
def fig_dccp_states():
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=9)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=8)

    # (a) connection setup
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("(a) 连接建立", fontproperties=fp)
    ax.text(1.5, 9.2, "Client", fontproperties=fp, ha="center")
    ax.text(8.5, 9.2, "Server", fontproperties=fp, ha="center")
    ax.plot([1.5, 1.5], [1, 8.8], "k-", lw=1)
    ax.plot([8.5, 8.5], [1, 8.8], "k-", lw=1)
    steps = [
        (7.5, "CLOSED→REQUEST", "CLOSED→LISTEN", None),
        (6.0, "", "", ("Request", 1.8, 8.2)),
        (4.5, "OPEN", "RESPOND→OPEN", ("Response", 8.2, 1.8)),
        (3.0, "", "", ("ACK", 1.8, 8.2)),
        (1.5, "OPEN", "OPEN", None),
    ]
    y = 7.2
    ax.annotate("", xy=(8.2, y), xytext=(1.8, y),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.text(5, y + 0.35, "Request", fontproperties=fp_s, ha="center", color="#2b6cb0")
    y = 5.2
    ax.annotate("", xy=(1.8, y), xytext=(8.2, y),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.5))
    ax.text(5, y + 0.35, "Response", fontproperties=fp_s, ha="center", color="#c53030")
    y = 3.2
    ax.annotate("", xy=(8.2, y), xytext=(1.8, y),
                arrowprops=dict(arrowstyle="->", color="#276749", lw=1.5))
    ax.text(5, y + 0.35, "ACK", fontproperties=fp_s, ha="center", color="#276749")
    ax.text(1.5, 8.2, "REQUEST", fontproperties=fp_s, ha="center", fontsize=7)
    ax.text(8.5, 8.2, "LISTEN", fontproperties=fp_s, ha="center", fontsize=7)
    ax.text(1.5, 2.0, "OPEN", fontproperties=fp_s, ha="center")
    ax.text(8.5, 2.0, "OPEN", fontproperties=fp_s, ha="center")

    # (b) data
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("(b) 数据传输", fontproperties=fp)
    ax.text(1.5, 9.2, "Client", fontproperties=fp, ha="center")
    ax.text(8.5, 9.2, "Server", fontproperties=fp, ha="center")
    ax.plot([1.5, 1.5], [1, 8.8], "k-", lw=1)
    ax.plot([8.5, 8.5], [1, 8.8], "k-", lw=1)
    for y, lab, color, forward in [
        (7.0, "Data", "#2b6cb0", True),
        (5.2, "ACK", "#c53030", False),
        (3.4, "DataAck", "#805ad5", True),
    ]:
        if forward:
            ax.annotate("", xy=(8.2, y), xytext=(1.8, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        else:
            ax.annotate("", xy=(1.8, y), xytext=(8.2, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
        ax.text(5, y + 0.35, lab, fontproperties=fp_s, ha="center", color=color)

    # (c) close
    ax = axes[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("(c) 连接终止(仅Server发起CloseReq)", fontproperties=fp)
    ax.text(1.5, 9.2, "Client", fontproperties=fp, ha="center")
    ax.text(8.5, 9.2, "Server", fontproperties=fp, ha="center")
    ax.plot([1.5, 1.5], [1, 8.8], "k-", lw=1)
    ax.plot([8.5, 8.5], [1, 8.8], "k-", lw=1)
    y = 7.0
    ax.annotate("", xy=(1.8, y), xytext=(8.2, y),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.5))
    ax.text(5, y + 0.35, "CloseReq", fontproperties=fp_s, ha="center", color="#c53030")
    y = 5.0
    ax.annotate("", xy=(8.2, y), xytext=(1.8, y),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.text(5, y + 0.35, "Close", fontproperties=fp_s, ha="center", color="#2b6cb0")
    y = 3.0
    ax.annotate("", xy=(1.8, y), xytext=(8.2, y),
                arrowprops=dict(arrowstyle="->", color="#276749", lw=1.5))
    ax.text(5, y + 0.35, "Reset", fontproperties=fp_s, ha="center", color="#276749")
    ax.text(1.5, 1.5, "CLOSED\n(TIMEWAIT)", fontproperties=fp_s, ha="center")
    ax.text(8.5, 1.5, "CLOSED", fontproperties=fp_s, ha="center")
    return save_fig(fig, "dccp_states.png")


def fig_mptcp_arch():
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=10)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("MPTCP 在协议栈中的位置", fontproperties=fp)

    layers_l = [
        (6.5, "应用层 (Socket抽象：单条连接)", "#bee3f8"),
        (5.2, "MPTCP（调度/路径管理/拥塞控制）", "#90cdf4"),
        (3.6, "TCP 子流1\nA1↔B1", "#c6f6d5"),
        (3.6, "TCP 子流2\nA2↔B2", "#c6f6d5"),
        (2.0, "IP / 链路层（多接口）", "#e2e8f0"),
    ]
    ax.add_patch(FancyBboxPatch((1, 6.3), 10, 1.1, boxstyle="round,pad=0.05",
                                facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.5))
    ax.text(6, 6.85, "应用层 Socket（对应用透明：单连接抽象）", fontproperties=fp, ha="center")

    ax.add_patch(FancyBboxPatch((1, 4.9), 10, 1.1, boxstyle="round,pad=0.05",
                                facecolor="#90cdf4", edgecolor="#2b6cb0", lw=1.5))
    ax.text(6, 5.45, "MPTCP（位于 Socket 与 TCP 之间）", fontproperties=fp, ha="center")

    ax.add_patch(FancyBboxPatch((1, 3.2), 4.5, 1.4, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749", lw=1.5))
    ax.text(3.25, 3.9, "TCP 子流1\n路径 A1↔B1", fontproperties=fp_s, ha="center")

    ax.add_patch(FancyBboxPatch((6.5, 3.2), 4.5, 1.4, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749", lw=1.5))
    ax.text(8.75, 3.9, "TCP 子流2\n路径 A2↔B2", fontproperties=fp_s, ha="center")

    ax.add_patch(FancyBboxPatch((1, 1.5), 10, 1.2, boxstyle="round,pad=0.05",
                                facecolor="#e2e8f0", edgecolor="#4a5568", lw=1.5))
    ax.text(6, 2.1, "网络层/链路层：多网络接口（Wi-Fi / 蜂窝 / 有线…）", fontproperties=fp, ha="center")

    ax.annotate("", xy=(3.25, 3.2), xytext=(3.25, 4.9),
                arrowprops=dict(arrowstyle="<->", color="#2b6cb0"))
    ax.annotate("", xy=(8.75, 3.2), xytext=(8.75, 4.9),
                arrowprops=dict(arrowstyle="<->", color="#2b6cb0"))
    return save_fig(fig, "mptcp_arch.png")


def fig_mptcp_join():
    fig, ax = plt.subplots(figsize=(9, 5.2))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=9)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=7.5)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ax.set_title("MPTCP：初始化连接 + 附加子流", fontproperties=fp)
    ax.text(2, 11.3, "主机A\n(A1,A2)", fontproperties=fp, ha="center")
    ax.text(12, 11.3, "主机B\n(B1,B2)", fontproperties=fp, ha="center")
    ax.plot([2, 2], [0.8, 10.8], "k-", lw=1.2)
    ax.plot([12, 12], [0.8, 10.8], "k-", lw=1.2)

    msgs = [
        (10.2, "SYN + MP_CAPABLE", True, "#2b6cb0"),
        (9.0, "SYN/ACK + MP_CAPABLE(Key-B)", False, "#c53030"),
        (7.8, "ACK + MP_CAPABLE(Key-A, Key-B)", True, "#276749"),
        (6.2, "—— 初始化完成 (A1→B1) ——", None, "#718096"),
        (5.0, "SYN + MP_JOIN(Token-B, R-A, A2-ID)", True, "#2b6cb0"),
        (3.8, "SYN/ACK + MP_JOIN(HMAC-B, R-B, B2-ID)", False, "#c53030"),
        (2.6, "ACK + MP_JOIN(HMAC-A)", True, "#276749"),
        (1.4, "ACK  （子流 A2→B2 建立完毕）", False, "#805ad5"),
    ]
    for y, lab, fwd, color in msgs:
        if fwd is None:
            ax.text(7, y, lab, fontproperties=fp_s, ha="center", color=color)
            continue
        if fwd:
            ax.annotate("", xy=(11.7, y), xytext=(2.3, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.4))
        else:
            ax.annotate("", xy=(2.3, y), xytext=(11.7, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.4))
        ax.text(7, y + 0.28, lab, fontproperties=fp_s, ha="center", color=color)
    return save_fig(fig, "mptcp_join.png")


def fig_quic_stack():
    fig, ax = plt.subplots(figsize=(9, 3.8))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=10)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=9)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("传统栈 vs QUIC 栈", fontproperties=fp)

    # left TCP
    ax.text(3, 6.5, "基于 TCP", fontproperties=fp, ha="center", color="#2b6cb0")
    for i, (lab, c) in enumerate([
        ("应用 / HTTP/2", "#bee3f8"),
        ("TLS", "#90cdf4"),
        ("TCP", "#63b3ed"),
        ("IP", "#e2e8f0"),
    ]):
        y = 5.2 - i * 1.15
        ax.add_patch(FancyBboxPatch((0.8, y), 4.4, 1.0, boxstyle="round,pad=0.04",
                                    facecolor=c, edgecolor="#2b6cb0", lw=1.2))
        ax.text(3, y + 0.45, lab, fontproperties=fp_s, ha="center")

    # right QUIC
    ax.text(9, 6.5, "基于 QUIC", fontproperties=fp, ha="center", color="#276749")
    for i, (lab, c) in enumerate([
        ("应用 / HTTP over QUIC", "#c6f6d5"),
        ("QUIC（用户态，含加密/多流）", "#9ae6b4"),
        ("UDP", "#68d391"),
        ("IP", "#e2e8f0"),
    ]):
        y = 5.2 - i * 1.15
        ax.add_patch(FancyBboxPatch((6.8, y), 4.4, 1.0, boxstyle="round,pad=0.04",
                                    facecolor=c, edgecolor="#276749", lw=1.2))
        ax.text(9, y + 0.45, lab, fontproperties=fp_s, ha="center")
    return save_fig(fig, "quic_stack.png")


def fig_quic_handshake():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=9)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=7.5)
    titles = ["TCP+TLS：3 RTT", "初步优化：2 RTT", "QUIC：1 RTT"]
    colors = ["#c53030", "#dd6b20", "#276749"]
    for ax, title, color, n in zip(axes, titles, colors, [3, 2, 1]):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")
        ax.set_title(title, fontproperties=fp, color=color)
        ax.text(1.5, 9.3, "Client", fontproperties=fp_s, ha="center")
        ax.text(8.5, 9.3, "Server", fontproperties=fp_s, ha="center")
        ax.plot([1.5, 1.5], [1, 9], "k-", lw=1)
        ax.plot([8.5, 8.5], [1, 9], "k-", lw=1)
        if n == 3:
            msgs = [(8, "TCP SYN", True), (6.8, "SYN/ACK", False), (5.6, "ACK", True),
                    (4.2, "TLS ClientHello", True), (3.0, "TLS ServerHello+Cert", False),
                    (1.8, "Finished → 加密数据", True)]
        elif n == 2:
            msgs = [(7.5, "建连+加密请求", True), (5.5, "密钥xx", False),
                    (3.5, "密钥yy", True), (1.8, "加密数据", True)]
        else:
            msgs = [(7.0, "你好，加密通话", True),
                    (4.5, "密钥xx", False),
                    (2.2, "密钥yy + 加密数据", True)]
        for y, lab, fwd in msgs:
            col = "#2b6cb0" if fwd else "#c53030"
            if fwd:
                ax.annotate("", xy=(8.2, y), xytext=(1.8, y),
                            arrowprops=dict(arrowstyle="->", color=col, lw=1.3))
            else:
                ax.annotate("", xy=(1.8, y), xytext=(8.2, y),
                            arrowprops=dict(arrowstyle="->", color=col, lw=1.3))
            ax.text(5, y + 0.28, lab, fontproperties=fp_s, ha="center", color=col)
    return save_fig(fig, "quic_handshake.png")


def fig_quic_hol():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=10)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=8)

    # TCP HOL
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("TCP 多流复用：队头阻塞", fontproperties=fp, color="#c53030")
    ax.add_patch(Rectangle((0.5, 2.5), 9, 1.8, fill=False, lw=1.5, edgecolor="#2b6cb0"))
    ax.text(5, 5.2, "同一 TCP 连接有序交付", fontproperties=fp_s, ha="center")
    packs = [("红1", "#fc8181"), ("绿1", "#68d391"), ("红2×", "#e53e3e"),
             ("蓝1", "#63b3ed"), ("绿2", "#68d391")]
    x = 0.8
    for lab, c in packs:
        ax.add_patch(FancyBboxPatch((x, 2.8), 1.5, 1.2, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="black", lw=0.8))
        ax.text(x + 0.75, 3.4, lab, fontproperties=fp_s, ha="center", fontsize=8)
        x += 1.7
    ax.annotate("红2丢失 → 后续绿/蓝也等待", xy=(4.5, 2.4), xytext=(5, 1.0),
                fontproperties=fp_s, ha="center",
                arrowprops=dict(arrowstyle="->", color="#c53030"))

    # QUIC
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("QUIC：无队头阻塞多流", fontproperties=fp, color="#276749")
    streams = [
        (4.5, "红流", "#fc8181", ["红1", "红2×", "红3"]),
        (2.8, "绿流", "#68d391", ["绿1", "绿2", "绿3"]),
        (1.1, "蓝流", "#63b3ed", ["蓝1", "蓝2", "蓝3"]),
    ]
    for y, name, c, packs in streams:
        ax.text(0.3, y + 0.25, name, fontproperties=fp_s, color=c)
        for i, p in enumerate(packs):
            face = "#feb2b2" if "×" in p else c
            ax.add_patch(FancyBboxPatch((1.8 + i * 2.2, y), 1.8, 0.9, boxstyle="round,pad=0.02",
                                        facecolor=face, edgecolor="black", lw=0.7))
            ax.text(2.7 + i * 2.2, y + 0.4, p, fontproperties=fp_s, ha="center")
    ax.text(5, 0.3, "红流丢包不影响绿/蓝流交付（流内有序，流间独立）",
            fontproperties=fp_s, ha="center", color="#276749")
    return save_fig(fig, "quic_hol.png")


def fig_quic_pktnum():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=10)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=8)

    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("TCP：重传歧义", fontproperties=fp, color="#c53030")
    ax.text(5, 4.2, "原包 Seq=100 与重传包 Seq=100 相同", fontproperties=fp_s, ha="center")
    ax.annotate("", xy=(8, 3.2), xytext=(2, 3.2),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(5, 3.45, "Seq=100 (首次)", fontproperties=fp_s, ha="center")
    ax.annotate("", xy=(8, 2.0), xytext=(2, 2.0),
                arrowprops=dict(arrowstyle="->", color="#c53030", ls="--"))
    ax.text(5, 2.25, "Seq=100 (重传)", fontproperties=fp_s, ha="center", color="#c53030")
    ax.text(5, 0.8, "ACK=101 → 不知对应哪一次 → RTT 不准", fontproperties=fp_s,
            ha="center", color="#c53030")

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("QUIC：Packet Number 单调递增", fontproperties=fp, color="#276749")
    ax.text(5, 4.2, "重传也使用新的 Packet Number", fontproperties=fp_s, ha="center")
    ax.annotate("", xy=(8, 3.2), xytext=(2, 3.2),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(5, 3.45, "PN=5 (首次)", fontproperties=fp_s, ha="center")
    ax.annotate("", xy=(8, 2.0), xytext=(2, 2.0),
                arrowprops=dict(arrowstyle="->", color="#276749"))
    ax.text(5, 2.25, "PN=8 (重传同一数据)", fontproperties=fp_s, ha="center", color="#276749")
    ax.text(5, 0.8, "ACK 无歧义；Offset 管交付顺序；RTT 更精确", fontproperties=fp_s,
            ha="center", color="#276749")
    return save_fig(fig, "quic_pktnum.png")


def fig_quic_migration():
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=10)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=8)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("QUIC 连接迁移：Connection ID", fontproperties=fp)

    ax.add_patch(FancyBboxPatch((0.5, 3.5), 3.2, 1.8, boxstyle="round,pad=0.05",
                                facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(2.1, 4.7, "手机客户端", fontproperties=fp, ha="center")
    ax.text(2.1, 4.1, "Wi-Fi\n1.2.3.4", fontproperties=fp_s, ha="center")

    ax.add_patch(FancyBboxPatch((0.5, 0.6), 3.2, 1.8, boxstyle="round,pad=0.05",
                                facecolor="#fefcbf", edgecolor="#dd6b20"))
    ax.text(2.1, 1.8, "切换后", fontproperties=fp, ha="center")
    ax.text(2.1, 1.2, "4G\n5.6.7.8", fontproperties=fp_s, ha="center")

    ax.add_patch(FancyBboxPatch((8.5, 2.0), 3.2, 2.2, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(10.1, 3.5, "服务器", fontproperties=fp, ha="center")
    ax.text(10.1, 2.7, "识别\nConnection ID", fontproperties=fp_s, ha="center")

    ax.annotate("", xy=(8.5, 3.5), xytext=(3.7, 4.2),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.annotate("", xy=(8.5, 2.5), xytext=(3.7, 1.5),
                arrowprops=dict(arrowstyle="->", color="#dd6b20", lw=1.5))
    ax.text(6, 4.6, "TCP：四元组变 → 断连", fontproperties=fp_s, ha="center", color="#c53030")
    ax.text(6, 1.0, "QUIC：CID 不变 → 快速恢复", fontproperties=fp_s, ha="center", color="#276749")
    return save_fig(fig, "quic_migration.png")


def fig_compare_three():
    fig, ax = plt.subplots(figsize=(9.5, 3.5))
    fp = font_manager.FontProperties(fname=FONT_PATH, size=10)
    fp_s = font_manager.FontProperties(fname=FONT_PATH, size=8)
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.set_title("三种新型传输层协议对比概览", fontproperties=fp)
    boxes = [
        (0.4, "DCCP", "UDP+拥塞控制\n不可靠数据报流\n模块化CCID\n无流量控制", "#fed7d7"),
        (4.2, "MPTCP", "多路径TCP\n带宽聚合/可靠\n子流+选项扩展\n对应用/网络透明", "#c6f6d5"),
        (8.0, "QUIC", "UDP上用户态\n1RTT/多流/加密\n无HOL/连接迁移\nHTTP/3基础", "#bee3f8"),
    ]
    for x, title, body, c in boxes:
        ax.add_patch(FancyBboxPatch((x, 0.5), 3.4, 3.8, boxstyle="round,pad=0.08",
                                    facecolor=c, edgecolor="#2d3748", lw=1.3))
        ax.text(x + 1.7, 3.7, title, fontproperties=fp, ha="center", fontweight="bold")
        ax.text(x + 1.7, 2.0, body, fontproperties=fp_s, ha="center", va="center")
    return save_fig(fig, "compare_three.png")


# ===================== PDF: 知识清单 =====================
KNOWLEDGE_ITEMS = []  # count entries


def add_item(story, st, title, bullets):
    global KNOWLEDGE_ITEMS
    KNOWLEDGE_ITEMS += 1
    story.append(P(f"{KNOWLEDGE_ITEMS}. {title}", st["H3CN"]))
    for b in bullets:
        story.append(bullet(b, st))


def build_knowledge():
    global KNOWLEDGE_ITEMS
    KNOWLEDGE_ITEMS = 0
    st = styles()
    path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.6 * cm, rightMargin=1.6 * cm,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
    )
    story = []
    story.append(P("计算机网络 · 知识清单", st["TitleCN"]))
    story.append(P("第三讲（5）：新型传输层协议 — DCCP / MPTCP / QUIC", st["CenterCN"]))
    story.append(P("依据课件《第三讲_传输层(5)新型传输层协议》整理 · 供复习", st["MetaCN"]))
    story.append(HRFlowable(width="100%", thickness=1, color=C_ACCENT, spaceAfter=8))

    # overview fig
    f0 = fig_compare_three()
    story.append(Image(f0, width=16 * cm, height=5.8 * cm))
    story.append(Spacer(1, 6))

    story.append(P("一、总览与学习目标", st["H1CN"]))
    add_item(story, st, "本讲三条主线", [
        "DCCP：给 UDP 增加拥塞控制（不可靠数据报流服务）。",
        "MPTCP：多路径 TCP，带宽聚合与可靠性提升，对应用透明。",
        "QUIC：基于 UDP 的用户态传输，融合 TCP/TLS/部分 HTTP 特性，HTTP/3 基础。",
    ])
    add_item(story, st, "为何需要新型传输层协议", [
        "UDP 适合延迟敏感应用，但无拥塞控制，对 TCP 不友好、损害公平性。",
        "传统 TCP 仅单路径，无法充分利用多网卡/多接入；内核实现难以及时演进。",
        "TCP+TLS 握手时延大、多流复用存在队头阻塞、IP/端口变化需重建连接。",
    ])

    story.append(P("二、DCCP（Datagram Congestion Control Protocol）", st["H1CN"]))
    add_item(story, st, "UDP 的问题与 DCCP 定位", [
        "视频会议、在线游戏等容忍少量丢包但对延迟敏感 → 常用 UDP。",
        "UDP 无拥塞控制：拥塞时不降速，占满 TCP 让出的带宽，不公平。",
        "DCCP = UDP + 拥塞控制：增加 ACK、包序列号、面向连接等手段。",
    ])
    add_item(story, st, "服务模型", [
        "提供不可靠数据报流服务：报文可丢失、可乱序；无流量控制。",
        "模块化拥塞控制：应用按需选择机制；面向连接（全双工=两个半连接）。",
        "同一方向的 Data 与 ACK 可合并为 DataAck。",
    ])
    add_item(story, st, "报文类型（按阶段）", [
        "连接初始化：Request、Response。",
        "数据传输：Ack、Data、DataAck。",
        "连接终止：CloseReq（服务器）、Close、Reset。",
        "重新同步：Sync、SyncAck（突发丢包或半开连接后恢复同步）。",
    ])
    f1 = fig_dccp_states()
    story.append(Image(f1, width=16.5 * cm, height=5.0 * cm))
    story.append(P("图：DCCP 连接建立 / 数据传输 / 连接终止交互（据课件整理）", st["SmallCN"]))

    add_item(story, st, "报文格式要点", [
        "DCCP 位于传输层；报文含 Generic Header、Additional Fields、Options、Application Payload。",
        "关键字段：源/目的端口、Data Offset、CCVal、CsCov、Checksum、Type、Sequence Number。",
        "X=1 使用常规（长）序号；X=0 使用短序号。",
    ])
    add_item(story, st, "拥塞控制 CCID", [
        "每个半连接可选用不同拥塞控制；由 1 字节 CCID 标识，建连时协商。",
        "RFC 定义 CCID2（TCP-like）与 CCID3（TFRC），其余保留。",
        "CCID2：发送窗口；ACK 可含一段时间内序号（支持 SACK）；丢包/ECN→窗口减半；正常 ACK→线性增长。",
        "CCID3：接收方算丢包率报告发送方；按公式算发送速率发包，调节更平滑。",
    ])
    add_item(story, st, "可靠传输？", [
        "SeqNum 与 ACK 主要用于拥塞控制，不要求可靠传输。",
        "接收方 ACK 可不含序列号（如 CCID3 只反馈丢包率）；发送方发现丢包无义务重传。",
    ])

    story.append(P("三、MPTCP（Multipath TCP）", st["H1CN"]))
    add_item(story, st, "传统 TCP 不足与 MPTCP 思路", [
        "传统 TCP 仅单路径（一个接口）；移动网/数据中心设备常有多接口。",
        "MPTCP：将单一数据流切分为若干 TCP 子流，多路径并行传输。",
    ])
    add_item(story, st, "两大优势", [
        "多径带宽聚合：聚合多路径可用带宽，提高吞吐。",
        "提升可靠性：单路径恶化或中断时，连接可不中断。",
    ])
    f2 = fig_mptcp_arch()
    story.append(Image(f2, width=15 * cm, height=7.2 * cm))
    story.append(P("图：MPTCP 位于 Socket 与 TCP 之间", st["SmallCN"]))

    add_item(story, st, "体系结构位置与透明性", [
        "位于套接字与 TCP 之间；对应用提供单连接抽象（应用透明）。",
        "兼容并扩展 TCP：基本头不变，定义新选项 → 对网络层也透明。",
        "连接=一个或多个子流集合；路径=四元组〈本地IP,本地端口,远程IP,远程端口〉；子流=单路径上的 TCP 流。",
    ])
    add_item(story, st, "连接管理选项", [
        "MP_CAPABLE：建立 MPTCP 连接；MP_JOIN：附加新子流。",
        "ADD_ADDR：新增可用路径；REMOVE_ADDR：删除路径；MP_FASTCLOSE：关闭所有子流。",
    ])
    add_item(story, st, "初始化流程（A1→B1）", [
        "A 发 SYN+MP_CAPABLE，询问 B 是否支持。",
        "B 回 SYN/ACK+MP_CAPABLE(Key-B)；A 再 ACK+MP_CAPABLE(Key-A, Key-B)。",
        "与三次握手相似，额外交换密钥用于身份认证与后续子流建立。",
    ])
    f3 = fig_mptcp_join()
    story.append(Image(f3, width=15.5 * cm, height=8.8 * cm))
    story.append(P("图：MPTCP 初始化与 MP_JOIN 附加子流", st["SmallCN"]))

    add_item(story, st, "附加子流（A2→B2）", [
        "A 用 Key-B 生成 Token-B，SYN+MP_JOIN(Token-B, R-A, A2-ID)。",
        "B 回 SYN/ACK+MP_JOIN(HMAC-B, R-B, B2-ID)；双方校验 HMAC 后完成。",
    ])
    add_item(story, st, "路径管理与关闭", [
        "隐式新增路径：MP_JOIN；显式新增：ADD_ADDR（可仅登记路径不立刻起子流），ECHO 区分请求/响应。",
        "删除：REMOVE_ADDR(地址ID)；关单子流同常规 TCP；关全部：MP_FASTCLOSE(+对端密钥)，对端 ACK/RST。",
    ])
    add_item(story, st, "数据调度", [
        "多路径延迟不同易乱序，乱序包占接收缓存，影响实时性与吞吐。",
        "调度依据拥塞窗口与路径延迟按比例分配，尽力按序到达、降低乱序危害。",
    ])
    add_item(story, st, "拥塞控制三目标与公平性", [
        "提升吞吐：总吞吐不低于最优单路径 TCP。",
        "公平性：同瓶颈处多子流不能过度侵占单路径 TCP（重点）。",
        "均衡拥塞：流量尽量迁到较好路径。",
        "公平实现：限制各子流窗口增长速度总和 ≤ 单路径 TCP 增速 → 总吞吐与单 TCP 相当。",
        "例：两子流与一 TCP 共享瓶颈 → MPTCP 两子流合计约 1/2，而非各 1/3 合计 2/3。",
    ])
    add_item(story, st, "应用现状（课件列举）", [
        "Linux 内核支持（课件记 v0.95）；iOS 设备 Wi-Fi 主路径、蜂窝备用并可切换。",
        "三星 Galaxy S6/S6 Edge（韩国 KT）、Citrix Netscaler、F5 BIG-IP、Tessares 等支持。",
    ])

    story.append(P("四、QUIC", st["H1CN"]))
    add_item(story, st, "TCP 存在的问题（动机）", [
        "实现在内核：应用难以修改；OS 更新跟不上应用节奏。",
        "TCP+TLS 串行握手约 3 RTT；低时延与加密流量趋势强烈。",
        "多流复用时 TCP 全局有序 → 一包丢失阻塞所有流（队头阻塞）。",
    ])
    f4 = fig_quic_stack()
    story.append(Image(f4, width=15.5 * cm, height=6.5 * cm))
    story.append(P("图：基于 TCP 与基于 QUIC 的传输架构对比", st["SmallCN"]))

    add_item(story, st, "QUIC 定位与架构", [
        "底层基于 UDP；用户态实现；替代 TCP、TLS 与部分 HTTP 功能。",
        "HTTP over QUIC；拥塞控制模块化，可方便使用 CUBIC 等算法。",
        "IANA 建议使用 UDP 443 端口；QUIC 包为 UDP 载荷；包格式含 Flags、Connection ID、包号等（课件简化，实际 20+ 种 frame）。",
    ])
    f5 = fig_quic_handshake()
    story.append(Image(f5, width=16.5 * cm, height=5.4 * cm))
    story.append(P("图：建连时延 — 3RTT / 2RTT / QUIC 1RTT", st["SmallCN"]))

    add_item(story, st, "连接建立时延", [
        "传统 TCP 建连与 TLS 串行 ≈ 3 RTT 后才可传加密数据。",
        "初步优化可将传输建连与加密并行 ≈ 2 RTT。",
        "QUIC：传输与加密同时进行，首段数据可随密钥发送 ≈ 1 RTT（0-RTT 等为进一步优化，课件强调 1RTT）。",
    ])
    add_item(story, st, "多数据流与无队头阻塞", [
        "TCP：1 连接 = 1 对双向字节流；QUIC：一连接多 streams，一报文可含多 stream 数据。",
        "独立多流复用：某流丢包不影响其他流交付。",
        "TCP 保证连接级有序；QUIC 仅流内有序（部分有序），减少不必要等待；单流占用接收缓冲有上限。",
    ])
    f6 = fig_quic_hol()
    story.append(Image(f6, width=16.5 * cm, height=6.2 * cm))
    story.append(P("图：TCP 队头阻塞 vs QUIC 无队头阻塞多流", st["SmallCN"]))

    add_item(story, st, "Packet Number / Offset / RTT", [
        "确认接收与向上交付分离：Packet Number 用于 ACK；Offset 判断重复与顺序。",
        "Connection ID 标识连接；Packet Number 单调递增（含重传），消除 TCP 重传歧义，RTT 更准。",
        "接收端反馈收包到发 ACK 的延迟，便于精确测 RTT。",
    ])
    f7 = fig_quic_pktnum()
    story.append(Image(f7, width=16.5 * cm, height=5.2 * cm))
    story.append(P("图：TCP 重传歧义 vs QUIC 单调包号", st["SmallCN"]))

    add_item(story, st, "连接迁移", [
        "手机 Wi-Fi↔4G 导致 IP 变化：TCP 四元组变化需重建；应用需处理。",
        "QUIC 用 Connection ID 识别连接，IP/端口变仍可快速恢复；由传输层管理切换。",
    ])
    f8 = fig_quic_migration()
    story.append(Image(f8, width=15 * cm, height=6.2 * cm))
    story.append(P("图：QUIC Connection ID 支持连接迁移", st["SmallCN"]))

    add_item(story, st, "易部署与演进", [
        "整包加密：隐私保护，中间盒难识别/篡改 header。",
        "用户态与 OS 解耦，可与应用一同迭代；可自定义拥塞控制接口。",
        "版本协商：多版本并存时协商，且不引入额外时延。",
    ])
    add_item(story, st, "发展状态（课件时间线）", [
        "2012 Google 设计；2013 Chromium 测试；2014 作 HTTPS 底层部署。",
        "2016 IETF QUIC WG；2017 约 7% 互联网数据；2018 HTTP/3 弃 TCP 改 QUIC。",
        "2020 Facebook >75% 流量、华为 hQUIC 等；2022 HTTP/3（QUIC for HTTP）发布。",
        "推进中：更通用 TLS、不可靠扩展、可路由 CID、截止时间感知扩展等。",
    ])

    story.append(P("五、易混对比速记", st["H1CN"]))
    add_item(story, st, "DCCP vs UDP vs TCP", [
        "相对 UDP：有连接、有序号/ACK、有可选拥塞控制。",
        "相对 TCP：仍不可靠、无流量控制；Seq/ACK 主要为拥塞服务。",
    ])
    add_item(story, st, "MPTCP vs QUIC 多路径/多流", [
        "MPTCP：多条 TCP 子流/多接口路径；扩展 TCP 选项。",
        "QUIC：单 UDP“连接”内多 stream；用户态+加密；解决 HOL 与迁移。",
    ])
    add_item(story, st, "队头阻塞本质", [
        "根因是连接级严格有序 + 多逻辑流复用同一有序通道。",
        "QUIC 用流内有序、流间独立打破该耦合。",
    ])

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_GRAY))
    story.append(P(f"本清单知识点条目共计：{KNOWLEDGE_ITEMS} 条（含概念/机制/对比/现状）。", st["MetaCN"]))

    doc.build(story)
    return path, KNOWLEDGE_ITEMS


# ===================== PDF: 测试题 =====================
def build_exam():
    st = styles()
    return _build_exam_impl(st)


def _build_exam_impl(st):
    path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.6 * cm, rightMargin=1.6 * cm,
        topMargin=1.5 * cm, bottomMargin=1.5 * cm,
    )
    story = []
    qn = [0]

    def ask(text):
        qn[0] += 1
        story.append(P("【第%d题】%s" % (qn[0], text), st["QCN"]))
        return qn[0]

    def ans(text):
        story.append(P("<b>答案：</b>" + text, st["AnsCN"]))

    def exp(text):
        story.append(P("<b>详解：</b>" + text, st["ExplainCN"]))

    def opts(*lines):
        for L in lines:
            story.append(P(L, st["BulletCN"]))

    story.append(P("计算机网络 · 测试题（含答案与详解）", st["TitleCN"]))
    story.append(P("第三讲（5）：新型传输层协议 — DCCP / MPTCP / QUIC", st["CenterCN"]))
    story.append(P("题型含单选、多选、判断、填空、简答、画图、论述；难度简单→难；画图题答案附图。", st["MetaCN"]))
    story.append(HRFlowable(width="100%", thickness=1, color=C_ACCENT, spaceAfter=6))

    story.append(P("一、单项选择题（简单）", st["H1CN"]))

    ask("DCCP 最贴切的一句话描述是？")
    opts("A. 可靠的、有流量控制的字节流协议",
         "B. UDP + 拥塞控制，提供不可靠数据报流",
         "C. 多路径 TCP 的用户态实现",
         "D. 仅用于 HTTP/3 的应用层协议")
    ans("B")
    exp("课件明确 DCCP=UDP+拥塞控制，不可靠数据报流，无流量控制。")

    ask("DCCP 中标识拥塞控制机制的字段/标识是？")
    opts("A. CWND", "B. CCID", "C. SACK", "D. ECN")
    ans("B")
    exp("1 字节 CCID，建连协商；RFC 定义 CCID2 与 CCID3。")

    ask("MPTCP 在协议栈中的位置是？")
    opts("A. 应用层之上", "B. 套接字与 TCP 之间", "C. IP 与链路层之间", "D. 仅存在于路由器")
    ans("B")
    exp("对应用透明提供单连接抽象；扩展 TCP 选项，对网络层也透明。")

    ask("建立 MPTCP 连接时，用于询问对端是否支持并交换密钥的选项是？")
    opts("A. MP_JOIN", "B. ADD_ADDR", "C. MP_CAPABLE", "D. MP_FASTCLOSE")
    ans("C")

    ask("IANA 建议 QUIC 使用的 UDP 端口是？")
    opts("A. 80", "B. 53", "C. 443", "D. 8080")
    ans("C")

    ask("QUIC 解决 TCP 重传歧义的关键设计是？")
    opts("A. 重传使用相同序号", "B. Packet Number 单调递增（重传也换新号）",
         "C. 取消 ACK", "D. 仅使用累计确认")
    ans("B")

    story.append(P("二、多项选择题（中等）", st["H1CN"]))

    ask("下列关于 DCCP 的说法正确的有？")
    opts("A. 面向连接，全双工由两个半连接组成",
         "B. Data 与 ACK 可合并为 DataAck",
         "C. 必须提供可靠重传",
         "D. 两个半连接可选择不同 CCID",
         "E. CCID3 调节发送速率通常比 CCID2 更平滑")
    ans("A、B、D、E")
    exp("C 错：Seq/ACK 主要为拥塞控制，发送方无义务重传。")

    ask("MPTCP 拥塞控制设计目标包括？")
    opts("A. 总吞吐不低于最优单路径 TCP",
         "B. 同瓶颈处不过度侵占单路径 TCP（公平性）",
         "C. 尽可能把流量迁到较好路径（均衡拥塞）",
         "D. 强制每条子流窗口独立按 Reno 加倍增长且互不限制",
         "E. 保证应用层看到多条独立 Socket")
    ans("A、B、C")
    exp("公平性通过限制各子流窗口增速总和实现；应用仍看单连接抽象。")

    ask("QUIC 相对传统 TCP+TLS+HTTP 栈的特点包括？")
    opts("A. 用户态实现，便于与应用一起迭代",
         "B. 底层基于 UDP",
         "C. 整包加密，中间设备难篡改",
         "D. 必须在内核中与 TCP 合并实现",
         "E. 支持 Connection ID 连接迁移")
    ans("A、B、C、E")

    story.append(P("三、判断题", st["H1CN"]))

    ask("UDP 没有拥塞控制，在拥塞时既不感知也不降速，因此可能损害与 TCP 的公平性。（ ）")
    ans("正确")
    exp("这是引入 DCCP 的直接动机之一。")

    ask("DCCP 的 SeqNum 与 ACK 保证了与 TCP 同等的可靠按序交付。（ ）")
    ans("错误")
    exp("主要用于拥塞控制，不要求可靠传输。")

    ask("MPTCP 修改了 TCP 基本首部格式，因此中间盒必须全部升级才能转发。（ ）")
    ans("错误")
    exp("基本头不变，只加新选项，对网络层透明。")

    ask("QUIC 中某个 stream 丢包会阻塞同一连接上所有其他 stream 的交付。（ ）")
    ans("错误")
    exp("QUIC 流间独立，仅流内有序，避免 TCP 式队头阻塞。")

    ask("手机从 Wi-Fi 切到 4G 导致 IP 变化时，TCP 通常需重建连接，而 QUIC 可凭 Connection ID 恢复。（ ）")
    ans("正确")

    story.append(P("四、填空题", st["H1CN"]))

    ask("DCCP RFC 中定义的两个 CCID 分别是：CCID2 = ________；CCID3 = ________。")
    ans("TCP-like Congestion Control；TCP-Friendly Rate Control (TFRC)")

    ask("MPTCP 中，路径用四元组 ________ 表示；在单个路径上运行的 TCP 流称为 ________。")
    ans("〈本地IP，本地端口，远程IP，远程端口〉；子流")

    ask("附加新子流到已有 MPTCP 连接使用选项 ________；显式仅新增路径使用 ________。")
    ans("MP_JOIN；ADD_ADDR")

    ask("传统 TCP+TLS 串行握手约需 ________ 个 RTT；课件所述 QUIC 可将建连优化到约 ________ 个 RTT。")
    ans("3；1")

    ask("QUIC 中，________ 用于 ACK 确认收包；________ 用于判断某 stream 内数据重复与顺序。")
    ans("Packet Number；Offset")

    ask("2018 年 IETF 宣布 HTTP/3 将弃用 ________，改用 ________ 实现。")
    ans("TCP；QUIC")

    story.append(P("五、简答题", st["H1CN"]))

    ask("简述为何“给 UDP 增加拥塞控制”是必要的。")
    ans("见详解。")
    exp("延迟敏感应用宜用 UDP，但 UDP 无拥塞控制，拥塞时不降速，既损自身也可能占满 TCP 让出的带宽，破坏公平。DCCP 在保留数据报语义的同时引入 ACK/序号/连接与模块化拥塞控制。")

    ask("说明 MPTCP 对应用层与对网络层“透明”分别指什么。")
    ans("见详解。")
    exp("对应用：Socket 仍表现为单连接抽象，无需改应用逻辑。对网络：TCP 基本头不变、仅新选项，中间网络设备可按普通 TCP 转发。")

    ask("用课件中的瓶颈例子说明 MPTCP 公平性目标。")
    ans("两子流与一常规 TCP 共享瓶颈时，两子流合计约占 1/2，而非合计 2/3。")
    exp("通过限制各子流窗口增长速度总和不超过单路径 TCP 增速，使 MPTCP 总吞吐与单 TCP 相当。")

    ask("解释 QUIC 如何把“确认接收”与“向上层交付”分离。")
    ans("Packet Number 负责 ACK；Offset 负责流内顺序/去重交付。")
    exp("因一包可含多 stream 的 frame，TCP 式单一 seq 对 frame 意义不大，故分离二者，并令 PN 单调递增消除重传歧义。")

    story.append(PageBreak())
    story.append(P("六、画图题（答案附图）", st["H1CN"]))

    ask("根据课件，画出 DCCP 连接建立的三次报文交互（Request / Response / ACK），并标注两端主要状态变化。")
    ans("见下图（连接建立部分）。")
    exp("Client: CLOSED→REQUEST→OPEN；Server: CLOSED/LISTEN→RESPOND→OPEN。")
    story.append(Image(fig_dccp_states(), width=16.5 * cm, height=5.0 * cm))

    ask("画出 MPTCP“初始化一条连接后再 MP_JOIN 附加子流”的时序（需出现 MP_CAPABLE 与 MP_JOIN 关键字段）。")
    ans("见下图。")
    exp("先 A1↔B1 三次握手带 MP_CAPABLE 换密钥；再 A2↔B2 用 Token/HMAC 完成 MP_JOIN。")
    story.append(Image(fig_mptcp_join(), width=15.5 * cm, height=8.8 * cm))

    ask("对比画出：TCP 多流复用队头阻塞 与 QUIC 多 stream 无队头阻塞（可用红/绿/蓝三流示意，标明丢包影响范围）。")
    ans("见下图。")
    exp("TCP 连接级有序导致一包丢失阻塞后续所有流；QUIC 仅阻塞相关流。")
    story.append(Image(fig_quic_hol(), width=16.5 * cm, height=6.2 * cm))

    ask("画出 TCP+TLS 约 3RTT、优化 2RTT、QUIC 1RTT 的建连对比示意图，并简要标注为何能减少 RTT。")
    ans("见下图。")
    exp("TCP 与 TLS 串行→3RTT；并行优化→2RTT；QUIC 传输+加密同时且数据可随密钥发送→1RTT。")
    story.append(Image(fig_quic_handshake(), width=16.5 * cm, height=5.4 * cm))

    ask("画出手机 Wi-Fi→4G 切换时，TCP 断连与 QUIC 凭 Connection ID 迁移的对比示意图。")
    ans("见下图。")
    exp("TCP 依赖四元组；QUIC 用 CID 标识连接，IP/端口变化仍可识别并恢复。")
    story.append(Image(fig_quic_migration(), width=15 * cm, height=6.2 * cm))

    ask("画出“基于 TCP 的传输架构”与“基于 QUIC 的传输架构”协议栈分层对比图。")
    ans("见下图。")
    exp("左：HTTP/2 — TLS — TCP — IP；右：HTTP over QUIC — QUIC — UDP — IP。")
    story.append(Image(fig_quic_stack(), width=15.5 * cm, height=6.5 * cm))

    story.append(PageBreak())
    story.append(P("七、论述 / 综合分析题（较难）", st["H1CN"]))

    ask("从服务模型、可靠性、拥塞控制、部署位置四个维度，比较 DCCP、MPTCP、QUIC，并说明各自最适合解决的核心痛点。")
    ans("见详解（可结合对比图）。")
    story.append(Image(fig_compare_three(), width=16 * cm, height=5.8 * cm))
    exp("DCCP：不可靠数据报+模块化拥塞，痛点=UDP 无拥塞/不公平。MPTCP：可靠字节流的多路径扩展，痛点=单路径带宽与中断。QUIC：用户态 UDP 上融合安全与多流，痛点=握手时延、HOL、内核僵化、迁移。部署上 DCCP/MPTCP 偏内核协议演进，QUIC 偏用户态快速迭代。")

    ask("为什么说“理论上 TCP 也能多流复用，但仍有队头阻塞”？QUIC 的“部分有序”如何从原理上缓解？有何代价/限制？")
    ans("见详解。")
    exp("TCP 必须维护连接字节流有序，丢包使后续字节不能交付，复用其上的逻辑流被连带阻塞。QUIC 只保证 stream 内有序、流间独立，故他流可继续交付。代价：应用需按流语义设计；单流对接收缓冲占用受限，避免某流占满缓冲影响整体。")

    ask("论述 MPTCP 数据调度为何必须考虑路径延迟与拥塞窗口；若只按带宽比例盲目分流，可能出现什么问题？")
    ans("见详解。")
    exp("路径 RTT/损耗不同会导致发送顺序与到达顺序严重偏离，接收端为重排占用缓存，既增时延又可能反压吞吐。按 cwnd 与延迟调度是为了尽量按序到达、降低乱序危害。盲目按名义带宽分流易在慢路径堆积空洞，拖累整条 MPTCP 连接。")

    ask("结合课件，分析 QUIC“整包加密 + 用户态实现 + 版本协商”如何共同促进部署与演进；中间盒生态可能带来什么影响？")
    ans("见详解。")
    exp("加密减少中间篡改与协议僵化（ossification）；用户态使拥塞控制等可随应用发布；版本协商支持快速演进且不额外加 RTT。影响：依赖深度解析 TCP 的中间盒对 QUIC 可见性下降，部分网络功能需上移端侧或用新协作机制；同时也保护隐私。")

    ask("（综合设计）某移动短视频 App 需要：低时延、多对象并行加载、频繁网络切换、可快速迭代拥塞控制。应优先考虑 TCP、MPTCP 还是 QUIC？请给出理由与可能的组合方案。")
    ans("优先 QUIC（HTTP/3）；必要时边缘/终端再用多径能力增强。")
    exp("低时延→1RTT/0RTT 方向；多对象→多 stream 无 HOL；切换→CID 迁移；迭代→用户态模块化拥塞控制。MPTCP 擅长多接口聚合但难解 HOL/内核演进/加密一体。实践上：QUIC 承载应用；系统层若有 MPTCP/多径，可作为底层连通性增强，但课件主推 QUIC 解决应用传输痛点。")

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_GRAY))
    story.append(P("本题卷共 %d 题。建议先独立作答再对照详解与附图。" % qn[0], st["MetaCN"]))

    doc.build(story)
    return path, qn[0]


def main():
    print("Generating figures and PDFs...")
    kpath, kcount = build_knowledge()
    print("Knowledge:", kpath, "items=", kcount)
    epath, qcount = build_exam()
    print("Exam:", epath, "questions=", qcount)
    # write meta
    with open(os.path.join(OUT_DIR, "_meta.txt"), "w", encoding="utf-8") as f:
        f.write("知识清单条目: %d\n测试题题量: %d\n" % (kcount, qcount))
        f.write(kpath + "\n" + epath + "\n")
    print("DONE")


if __name__ == "__main__":
    main()
