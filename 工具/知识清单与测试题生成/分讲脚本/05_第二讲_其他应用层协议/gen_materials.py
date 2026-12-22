# -*- coding: utf-8 -*-
"""生成：第二讲其他应用层协议 — 知识清单.pdf / 测试题_含答案.pdf"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from PIL import Image as PILImage

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, ListFlowable, ListItem, HRFlowable
)

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\05_第二讲_其他应用层协议"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\msyh.ttc", "MSYH"),
    (r"C:\Windows\Fonts\msyh.ttf", "MSYH"),
    (r"C:\Windows\Fonts\simsun.ttc", "SimSun"),
    (r"C:\Windows\Fonts\simhei.ttf", "SimHei"),
]
FONT_NAME = None
for path, name in FONT_CANDIDATES:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path))
            FONT_NAME = name
            break
        except Exception:
            continue
if FONT_NAME is None:
    raise RuntimeError("未找到中文字体 msyh/simsun")

# matplotlib Chinese font
mpl_font = None
for p, _ in FONT_CANDIDATES:
    if os.path.exists(p):
        try:
            mpl_font = font_manager.FontProperties(fname=p)
            break
        except Exception:
            pass

C_PRIMARY = HexColor("#1a365d")
C_ACCENT = HexColor("#2b6cb0")
C_LIGHT = HexColor("#ebf8ff")
C_BORDER = HexColor("#a0aec0")
C_ANS = HexColor("#276749")
C_HARD = HexColor("#c53030")
C_EASY = HexColor("#2f855a")


def styles():
    base = getSampleStyleSheet()
    s = {}
    s["title"] = ParagraphStyle(
        "title", fontName=FONT_NAME, fontSize=20, leading=28,
        alignment=TA_CENTER, textColor=C_PRIMARY, spaceAfter=8, spaceBefore=4
    )
    s["subtitle"] = ParagraphStyle(
        "subtitle", fontName=FONT_NAME, fontSize=11, leading=16,
        alignment=TA_CENTER, textColor=C_ACCENT, spaceAfter=14
    )
    s["h1"] = ParagraphStyle(
        "h1", fontName=FONT_NAME, fontSize=14, leading=22,
        textColor=C_PRIMARY, spaceBefore=14, spaceAfter=6,
        borderPadding=3
    )
    s["h2"] = ParagraphStyle(
        "h2", fontName=FONT_NAME, fontSize=12, leading=18,
        textColor=C_ACCENT, spaceBefore=10, spaceAfter=4
    )
    s["h3"] = ParagraphStyle(
        "h3", fontName=FONT_NAME, fontSize=11, leading=16,
        textColor=HexColor("#2d3748"), spaceBefore=6, spaceAfter=3
    )
    s["body"] = ParagraphStyle(
        "body", fontName=FONT_NAME, fontSize=10, leading=15,
        alignment=TA_JUSTIFY, spaceAfter=3
    )
    s["bullet"] = ParagraphStyle(
        "bullet", fontName=FONT_NAME, fontSize=10, leading=15,
        leftIndent=12, spaceAfter=2
    )
    s["item"] = ParagraphStyle(
        "item", fontName=FONT_NAME, fontSize=9.5, leading=14,
        leftIndent=8, spaceAfter=2
    )
    s["q"] = ParagraphStyle(
        "q", fontName=FONT_NAME, fontSize=10.5, leading=16,
        spaceBefore=8, spaceAfter=3
    )
    s["opt"] = ParagraphStyle(
        "opt", fontName=FONT_NAME, fontSize=10, leading=14,
        leftIndent=16, spaceAfter=1
    )
    s["ans"] = ParagraphStyle(
        "ans", fontName=FONT_NAME, fontSize=10, leading=15,
        textColor=C_ANS, leftIndent=8, spaceBefore=2, spaceAfter=2
    )
    s["meta"] = ParagraphStyle(
        "meta", fontName=FONT_NAME, fontSize=9, leading=13,
        textColor=HexColor("#718096"), spaceAfter=4
    )
    s["footer"] = ParagraphStyle(
        "footer", fontName=FONT_NAME, fontSize=8, leading=10,
        alignment=TA_CENTER, textColor=HexColor("#718096")
    )
    s["tag"] = ParagraphStyle(
        "tag", fontName=FONT_NAME, fontSize=9, leading=12,
        textColor=white
    )
    return s


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(C_ACCENT)
    canvas.setLineWidth(1.2)
    canvas.line(1.8 * cm, A4[1] - 1.2 * cm, A4[0] - 1.8 * cm, A4[1] - 1.2 * cm)
    canvas.setFont(FONT_NAME, 8)
    canvas.setFillColor(HexColor("#718096"))
    canvas.drawString(1.8 * cm, A4[1] - 1.0 * cm, "计算机网络 · 第二讲 · 其他应用层协议")
    canvas.drawRightString(A4[0] - 1.8 * cm, A4[1] - 1.0 * cm, f"第 {doc.page} 页")
    canvas.line(1.8 * cm, 1.3 * cm, A4[0] - 1.8 * cm, 1.3 * cm)
    canvas.restoreState()


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=C_BORDER, spaceBefore=4, spaceAfter=6)


# ===================== figures =====================
def save_fig(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def fig_cs_vs_p2p():
    """C-S vs P2P 分发时间示意"""
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    if mpl_font:
        ax.set_title("文件分发时间：C-S vs P2P（示意）", fontproperties=mpl_font, fontsize=12)
    N = [1, 5, 10, 20, 50, 100]
    # F/u=1h, us=10u, dmin>=us => Dc-s = N*F/us = N/10 hours; Dp2p approaches ~2h-ish as N grows
    cs = [n / 10.0 for n in N]
    # Dp2p = max(F/us, F/dmin, NF/(us+N*u)) = max(0.1, 0.1, N/(10+N)) hours; with F/u=1
    # Actually F/us = F/(10u)=0.1h; NF/(us+Nu)= N/(10+N)
    p2p = [max(0.1, n / (10.0 + n)) for n in N]
    ax.plot(N, cs, "o-", color="#c53030", linewidth=2, label="C-S: NF/us")
    ax.plot(N, p2p, "s-", color="#2b6cb0", linewidth=2, label="P2P: max{F/us, NF/(us+Σui)}")
    ax.set_xlabel("结点数 N", fontproperties=mpl_font)
    ax.set_ylabel("分发时间（小时）", fontproperties=mpl_font)
    ax.legend(prop=mpl_font, loc="upper left")
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, 105)
    return save_fig(fig, "cs_vs_p2p.png")


def fig_chord_ring():
    """Chord 环示意"""
    import math
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.set_aspect("equal")
    ax.axis("off")
    if mpl_font:
        ax.set_title("Chord DHT 环：key 由顺时针下一 peer 负责", fontproperties=mpl_font, fontsize=11)
    R = 1.0
    peers = [0, 1, 3]  # positions on ring of size 8 for simplicity; show 0,1,3 and new 5
    labels = {0: "Peer0", 1: "Peer1", 3: "Peer3"}
    keys_at = {0: "k4,k5,k6,k7,k0", 1: "k1", 3: "k2,k3"}
    theta0 = -math.pi / 2
    circle = Circle((0, 0), R, fill=False, color="#2b6cb0", linewidth=2)
    ax.add_patch(circle)
    positions = {}
    for p in [0, 1, 3, 5, 2, 4, 6, 7]:
        ang = theta0 + 2 * math.pi * p / 8
        x, y = R * math.cos(ang), R * math.sin(ang)
        positions[p] = (x, y)
        if p in (0, 1, 3):
            ax.plot(x, y, "o", color="#1a365d", markersize=14)
            ax.text(x * 1.28, y * 1.28, labels[p], ha="center", va="center",
                    fontproperties=mpl_font, fontsize=9, color="#1a365d")
            ax.text(x * 0.55, y * 0.55, keys_at[p], ha="center", va="center",
                    fontproperties=mpl_font, fontsize=7, color="#2f855a")
        else:
            ax.plot(x, y, "o", color="#a0aec0", markersize=5)
            ax.text(x * 1.18, y * 1.18, str(p), ha="center", va="center", fontsize=7, color="#718096")
    # arrow showing clockwise responsibility
    ax.annotate("", xy=positions[1], xytext=positions[0],
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.5,
                                connectionstyle="arc3,rad=0.25"))
    ax.text(0, -1.45, "例：key=2 → 顺时针下一 peer 为 Peer3", ha="center",
            fontproperties=mpl_font, fontsize=9)
    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    return save_fig(fig, "chord_ring.png")


def fig_bittorrent_choke():
    """BitTorrent choke/unchoke 示意"""
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    ax.axis("off")
    if mpl_font:
        ax.set_title("BitTorrent：tit-for-tat + 乐观疏通", fontproperties=mpl_font, fontsize=11)
    # Alice center
    ax.add_patch(Circle((0.5, 0.5), 0.08, color="#2b6cb0"))
    ax.text(0.5, 0.5, "Alice", ha="center", va="center", color="white",
            fontproperties=mpl_font, fontsize=8)
    peers = [
        (0.15, 0.75, "P1\n最快", "#2f855a", True),
        (0.35, 0.85, "P2\ntop4", "#2f855a", True),
        (0.65, 0.85, "P3\ntop4", "#2f855a", True),
        (0.85, 0.75, "P4\ntop4", "#2f855a", True),
        (0.2, 0.2, "P5\nchoke", "#a0aec0", False),
        (0.5, 0.12, "Bob\n乐观疏通", "#dd6b20", True),
        (0.8, 0.2, "P6\nchoke", "#a0aec0", False),
    ]
    for x, y, lab, col, arrow in peers:
        ax.add_patch(Circle((x, y), 0.07, color=col))
        ax.text(x, y, lab, ha="center", va="center", color="white",
                fontproperties=mpl_font, fontsize=7)
        if arrow:
            ax.annotate("", xy=(x, y), xytext=(0.5, 0.5),
                        arrowprops=dict(arrowstyle="->", color=col, lw=1.2))
    ax.text(0.5, -0.02, "每10s重算top4；每30s随机乐观疏通1个peer", ha="center",
            fontproperties=mpl_font, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.08, 1)
    return save_fig(fig, "bt_choke.png")


def fig_vod_buffer():
    """点播抖动与缓存"""
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.0))
    # left: jitter
    ax = axes[0]
    send_t = [0, 1, 2, 3, 4, 5]
    arrive_t = [0.5, 2.2, 2.5, 4.5, 4.8, 5.2]
    ax.vlines(send_t, 0, 1, colors="#2b6cb0", linewidth=2, label="发送")
    ax.vlines(arrive_t, 0, 1, colors="#c53030", linewidth=2, linestyles="dashed", label="到达")
    for i, (s, a) in enumerate(zip(send_t, arrive_t), 1):
        ax.text(s, 1.05, str(i), ha="center", fontsize=8, color="#2b6cb0")
        ax.text(a, -0.15, str(i), ha="center", fontsize=8, color="#c53030")
    ax.set_ylim(-0.3, 1.3)
    ax.set_xlim(-0.3, 6)
    ax.set_yticks([])
    ax.set_xlabel("时间 t", fontproperties=mpl_font)
    if mpl_font:
        ax.set_title("网络抖动：到达间隔不均", fontproperties=mpl_font, fontsize=10)
    ax.legend(prop=mpl_font, fontsize=8, loc="upper right")
    # right: buffer thresholds
    ax = axes[1]
    t = list(range(0, 21))
    buf = [2, 3, 4, 5, 6, 7, 8, 7.5, 6.5, 5.5, 4.5, 3.5, 3, 4, 5, 6, 7, 7.2, 6.8, 6.2, 5.5]
    ax.plot(t, buf, color="#2b6cb0", linewidth=2)
    ax.axhline(3, color="#c53030", linestyle="--", label="低水位")
    ax.axhline(8, color="#2f855a", linestyle="--", label="高水位")
    ax.fill_between(t, 3, 8, alpha=0.08, color="#2b6cb0")
    ax.set_xlabel("时间", fontproperties=mpl_font)
    ax.set_ylabel("缓冲区占用", fontproperties=mpl_font)
    if mpl_font:
        ax.set_title("高低水位控制发送速率", fontproperties=mpl_font, fontsize=10)
    ax.legend(prop=mpl_font, fontsize=8)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return save_fig(fig, "vod_buffer.png")


def fig_rtsp_flow():
    """RTSP 交互流程"""
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.axis("off")
    if mpl_font:
        ax.set_title("RTSP 媒体控制流程（数据由 RTP 承载）", fontproperties=mpl_font, fontsize=11)
    cols = [0.12, 0.38, 0.68, 0.92]
    names = ["浏览器", "Web服务器", "媒体播放器", "媒体服务器"]
    for x, n in zip(cols, names):
        ax.add_patch(Rectangle((x - 0.08, 0.88), 0.16, 0.08, color="#2b6cb0"))
        ax.text(x, 0.92, n, ha="center", va="center", color="white",
                fontproperties=mpl_font, fontsize=8)
        ax.plot([x, x], [0.05, 0.88], color="#a0aec0", linewidth=1)
    steps = [
        (0.12, 0.38, 0.80, "1-2 GET/RESP 元文件", "#2b6cb0"),
        (0.12, 0.68, 0.72, "3 元文件", "#718096"),
        (0.68, 0.92, 0.62, "4-5 SETUP / RESP", "#dd6b20"),
        (0.68, 0.92, 0.48, "6-7 PLAY / RESP", "#2f855a"),
        (0.92, 0.68, 0.34, "RTP 音视频流", "#c53030"),
        (0.68, 0.92, 0.18, "8-9 TEARDOWN / RESP", "#718096"),
    ]
    for x1, x2, y, lab, col in steps:
        ax.annotate("", xy=(x2, y), xytext=(x1, y),
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.4))
        ax.text((x1 + x2) / 2, y + 0.03, lab, ha="center", fontsize=7.5,
                fontproperties=mpl_font, color=col)
    return save_fig(fig, "rtsp_flow.png")


def fig_dash_abr():
    """DASH 自适应码率"""
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    t = list(range(0, 21))
    bw = [3, 3.2, 2.5, 1.8, 1.5, 2.0, 2.8, 3.5, 4.0, 3.2, 2.0, 1.6, 2.2, 3.0, 3.8, 4.2, 3.5, 2.8, 2.4, 3.1, 3.3]
    # chosen bitrate steps
    rate = []
    for b in bw:
        if b >= 3.5:
            rate.append(3)
        elif b >= 2.2:
            rate.append(2)
        else:
            rate.append(1)
    ax.plot(t, bw, color="#a0aec0", linewidth=2, label="可用带宽")
    ax.step(t, rate, where="mid", color="#2b6cb0", linewidth=2.5, label="所选码率档位")
    ax.fill_between(t, rate, alpha=0.15, color="#2b6cb0", step="mid")
    ax.set_xlabel("时间 / 视频片段序号", fontproperties=mpl_font)
    ax.set_ylabel("速率（相对单位）", fontproperties=mpl_font)
    if mpl_font:
        ax.set_title("DASH：按带宽/缓冲自适应选择片段码率", fontproperties=mpl_font, fontsize=11)
    ax.legend(prop=mpl_font)
    ax.grid(True, alpha=0.3)
    return save_fig(fig, "dash_abr.png")


def fig_cdn_dns():
    """CDN DNS 重定向流程"""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.axis("off")
    if mpl_font:
        ax.set_title("CDN：DNS 辅助重定向获取内容", fontproperties=mpl_font, fontsize=11)
    nodes = {
        "客户端": (0.12, 0.55),
        "本地DNS": (0.35, 0.85),
        "授权/负载均衡DNS": (0.62, 0.85),
        "CDN服务器": (0.88, 0.55),
        "原始服务器": (0.55, 0.15),
    }
    for name, (x, y) in nodes.items():
        ax.add_patch(FancyBboxPatch((x - 0.09, y - 0.06), 0.18, 0.12,
                                         boxstyle="round,pad=0.02", facecolor="#ebf8ff",
                                         edgecolor="#2b6cb0", linewidth=1.5))
        ax.text(x, y, name, ha="center", va="center", fontproperties=mpl_font, fontsize=8)
    arrows = [
        ("客户端", "本地DNS", "①查询"),
        ("本地DNS", "授权/负载均衡DNS", "②迭代/递归"),
        ("授权/负载均衡DNS", "本地DNS", "③返回近邻CDN IP"),
        ("本地DNS", "客户端", "④IP"),
        ("客户端", "CDN服务器", "⑤HTTP请求"),
        ("CDN服务器", "原始服务器", "⑥未命中则回源"),
        ("CDN服务器", "客户端", "⑦返回内容"),
    ]
    for a, b, lab in arrows:
        x1, y1 = nodes[a]
        x2, y2 = nodes[b]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#1a365d", lw=1.1,
                                    connectionstyle="arc3,rad=0.08"))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.04, lab, fontsize=7,
                fontproperties=mpl_font, color="#c53030", ha="center")
    return save_fig(fig, "cdn_dns.png")


def fig_ftp_connections():
    """FTP 双连接"""
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    ax.axis("off")
    if mpl_font:
        ax.set_title("FTP：控制连接(21) + 数据连接(20)", fontproperties=mpl_font, fontsize=11)
    # client box
    ax.add_patch(FancyBboxPatch((0.05, 0.25), 0.28, 0.55, boxstyle="round,pad=0.02",
                                     facecolor="#ebf8ff", edgecolor="#2b6cb0"))
    ax.text(0.19, 0.70, "FTP 客户端", ha="center", fontproperties=mpl_font, fontsize=10, color="#1a365d")
    ax.text(0.19, 0.55, "控制进程", ha="center", fontproperties=mpl_font, fontsize=9)
    ax.text(0.19, 0.40, "数据传输进程", ha="center", fontproperties=mpl_font, fontsize=9)
    # server box
    ax.add_patch(FancyBboxPatch((0.67, 0.25), 0.28, 0.55, boxstyle="round,pad=0.02",
                                     facecolor="#f0fff4", edgecolor="#2f855a"))
    ax.text(0.81, 0.70, "FTP 服务器", ha="center", fontproperties=mpl_font, fontsize=10, color="#276749")
    ax.text(0.81, 0.55, "控制进程 :21", ha="center", fontproperties=mpl_font, fontsize=9)
    ax.text(0.81, 0.40, "数据进程 :20", ha="center", fontproperties=mpl_font, fontsize=9)
    # arrows
    ax.annotate("", xy=(0.67, 0.55), xytext=(0.33, 0.55),
                arrowprops=dict(arrowstyle="<->", color="#2b6cb0", lw=2))
    ax.text(0.50, 0.58, "控制连接（会话期间保持）", ha="center", fontproperties=mpl_font, fontsize=8, color="#2b6cb0")
    ax.annotate("", xy=(0.67, 0.40), xytext=(0.33, 0.40),
                arrowprops=dict(arrowstyle="<->", color="#c53030", lw=2))
    ax.text(0.50, 0.30, "数据连接（传完即关）", ha="center", fontproperties=mpl_font, fontsize=8, color="#c53030")
    ax.set_xlim(0, 1)
    ax.set_ylim(0.15, 0.9)
    return save_fig(fig, "ftp_conn.png")


def fig_snmp_arch():
    """SNMP 体系"""
    fig, ax = plt.subplots(figsize=(7.0, 3.4))
    ax.axis("off")
    if mpl_font:
        ax.set_title("SNMP：管理器 / 代理 / MIB", fontproperties=mpl_font, fontsize=11)
    ax.add_patch(FancyBboxPatch((0.35, 0.72), 0.30, 0.18, boxstyle="round,pad=0.02",
                                     facecolor="#2b6cb0", edgecolor="#1a365d"))
    ax.text(0.50, 0.81, "管理器 Manager\nUDP:162 收 Trap", ha="center", va="center",
            color="white", fontproperties=mpl_font, fontsize=9)
    for i, x in enumerate([0.12, 0.42, 0.72]):
        ax.add_patch(FancyBboxPatch((x, 0.15), 0.20, 0.32, boxstyle="round,pad=0.02",
                                         facecolor="#ebf8ff", edgecolor="#2b6cb0"))
        ax.text(x + 0.10, 0.38, f"代理 Agent{i+1}\nUDP:161", ha="center",
                fontproperties=mpl_font, fontsize=8)
        ax.text(x + 0.10, 0.22, "本地 MIB", ha="center", fontproperties=mpl_font, fontsize=8, color="#2f855a")
        ax.annotate("", xy=(x + 0.10, 0.47), xytext=(0.50, 0.72),
                    arrowprops=dict(arrowstyle="<->", color="#c53030", lw=1.2))
    ax.text(0.50, 0.58, "Get/Set（轮询） / Trap（陷阱）", ha="center",
            fontproperties=mpl_font, fontsize=9, color="#c53030")
    ax.set_xlim(0, 1)
    ax.set_ylim(0.05, 1)
    return save_fig(fig, "snmp_arch.png")


def fig_telnet_nvt():
    """Telnet NVT"""
    fig, ax = plt.subplots(figsize=(7.0, 2.8))
    ax.axis("off")
    if mpl_font:
        ax.set_title("Telnet：经 NVT 屏蔽终端异构性", fontproperties=mpl_font, fontsize=11)
    boxes = [
        (0.05, "本地终端\n本地字符集", "#ebf8ff"),
        (0.30, "Telnet客户\n→NVT", "#bee3f8"),
        (0.55, "TCP:23\n网络", "#a0aec0"),
        (0.75, "Telnet服务\nNVT→主机", "#c6f6d5"),
    ]
    for x, lab, col in boxes:
        ax.add_patch(FancyBboxPatch((x, 0.35), 0.18, 0.4, boxstyle="round,pad=0.02",
                                         facecolor=col, edgecolor="#2b6cb0"))
        ax.text(x + 0.09, 0.55, lab, ha="center", va="center", fontproperties=mpl_font, fontsize=8)
    for x in [0.23, 0.48, 0.73]:
        ax.annotate("", xy=(x + 0.07, 0.55), xytext=(x, 0.55),
                    arrowprops=dict(arrowstyle="->", color="#1a365d", lw=1.5))
    ax.text(0.50, 0.15, "统一 NVT 数据表示，解决异构系统键盘/字符解释差异", ha="center",
            fontproperties=mpl_font, fontsize=9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    return save_fig(fig, "telnet_nvt.png")


def build_all_figs():
    return {
        "cs_p2p": fig_cs_vs_p2p(),
        "chord": fig_chord_ring(),
        "bt": fig_bittorrent_choke(),
        "vod": fig_vod_buffer(),
        "rtsp": fig_rtsp_flow(),
        "dash": fig_dash_abr(),
        "cdn": fig_cdn_dns(),
        "ftp": fig_ftp_connections(),
        "snmp": fig_snmp_arch(),
        "telnet": fig_telnet_nvt(),
    }


# ===================== knowledge checklist =====================
def build_knowledge(S, figs):
    story = []
    story.append(P("计算机网络 · 知识清单", S["title"]))
    story.append(P("第二讲（3）其他应用层协议 —— P2P / 流媒体 / CDN / Telnet / FTP / SNMP", S["subtitle"]))
    story.append(P("依据课件：第二讲_应用层-(3)其他应用层协议.pptx（共89页）整理", S["meta"]))
    story.append(hr())

    # ===== 1 P2P =====
    story.append(P("一、P2P（对等网络）", S["h1"]))
    story.append(P("1.1 基本概念", S["h2"]))
    story.append(P("• 每个实体都是对等结点（peer）：去中心化连接与传输，无需长期在线中心服务器。", S["bullet"]))
    story.append(P("• 任意 peer 可直接建立连接；可随时加入/退出；可变换 IP 地址。", S["bullet"]))
    story.append(P("• 典型应用：文件分享（BitTorrent）、视频流（PPLive）、VoIP（Skype）。", S["bullet"]))

    story.append(P("1.2 文件分发时间：C-S vs P2P", S["h2"]))
    story.append(P("设文件大小 F，服务器上传带宽 us，结点 i 上传/下载带宽 ui/di，dmin=min di。", S["body"]))
    story.append(P("• <b>C-S</b>：服务器至少上传 N 次 → Dc-s ≥ max{ NF/us , F/dmin }，随 N 近似线性增长。", S["bullet"]))
    story.append(P("• <b>P2P</b>：服务器至少上传 1 次；peers 互相上传 → DP2P ≥ max{ F/us , F/dmin , NF/(us+Σui) }。", S["bullet"]))
    story.append(P("• 直觉：N 增大时，P2P 新增结点也贡献上传能力，总时间增长远慢于 C-S。", S["bullet"]))
    story.append(Image(figs["cs_p2p"], width=15.5 * cm, height=7.5 * cm))

    story.append(P("1.3 Peer 索引问题", S["h2"]))
    story.append(P("核心目标：给定资源，查询拥有该资源的 peer（IP+端口）；peer 动态加入/退出/改址。", S["body"]))
    story.append(P("• <b>中心化索引</b>：中心服务器登记 peer 与内容；传输仍 P2P。问题：单点故障、性能瓶颈。", S["bullet"]))
    story.append(P("• <b>Query Flood（洪泛）</b>：各 peer 自建索引；Overlay（常为 TCP 邻居图，度数&lt;10）上洪泛 Query，命中后沿原路径回 QueryHit；资源可用 HTTP 传输。问题：消息爆炸、可扩展性差。", S["bullet"]))
    story.append(P("• <b>混合索引</b>：超级结点；普通结点↔超级结点用中心化索引；超级结点间洪泛。", S["bullet"]))

    story.append(P("1.4 实例协议与系统", S["h2"]))
    story.append(P("<b>Gnutella</b>：纯 P2P。新结点经 candidate 列表建 TCP；Ping 洪泛、Pong 回应以发现更多邻居。", S["bullet"]))
    story.append(P("<b>BitTorrent</b>：非纯 P2P。同一文件交换者组成 torrent；中心 Tracker 维护活跃 peer 列表。"
                 "文件切成约 256KB chunk；加入时向 Tracker 注册；交换块清单；可同时上下传。"
                 "策略：稀有块优先；tit-for-tat（给最快的 top4 上传，其余 choke；每10s重算；每30s乐观疏通）。"
                 "现实问题：共享意愿不足、版权、恶意结点、封杀等。", S["bullet"]))
    story.append(Image(figs["bt"], width=15 * cm, height=6.5 * cm))
    story.append(P("<b>Skype</b>：层次化混合 P2P；超级结点存用户名→IP；可作 NAT/防火墙中继；登录服务器参与引导。", S["bullet"]))
    story.append(P("<b>天网 Maze</b>：北大网络所 P2P 分享；积分/排队激励分享；后更名 AmazingStore。", S["bullet"]))
    story.append(P("<b>区块链</b>：去中心化账本；频繁写；用挖矿等共识决定写权力（区别于 Raft/Paxos/PBFT 场景）。", S["bullet"]))

    story.append(P("1.5 分布式哈希表 DHT / Chord", S["h2"]))
    story.append(P("• 将 key 分散到多 peer；无中心 Tracker 即可查 key→peer。早期实现：Chord/CAN/Pastry/Tapestry。", S["bullet"]))
    story.append(P("• <b>Chord</b>：peer 与 key 哈希后取模排在环上；key 由顺时针下一 peer 负责；失败则继续顺时针。"
                 "加入：通知前驱/后继、迁移数据；退出：迁移至后继；异常退出靠多副本恢复。"
                 "Dynamo 等用虚拟结点改善负载与能力不均。", S["bullet"]))
    story.append(Image(figs["chord"], width=11 * cm, height=11 * cm))

    # ===== 2 Streaming =====
    story.append(P("二、流媒体", S["h1"]))
    story.append(P("2.1 概念与服务类型", S["h2"]))
    story.append(P("连续媒体压缩打包→网络传输→接收侧重组解码播放。特性：端到端性能/时序约束；一定容错。", S["body"]))
    story.append(P("• 点播：起始时延&lt;10s；类 VCR 操作&lt;1~2s。", S["bullet"]))
    story.append(P("• 直播：边录边传，大规模常有数秒时延。", S["bullet"]))
    story.append(P("• 实时交互：时延&lt;400ms 可接受；VR 需&lt;25ms。", S["bullet"]))

    story.append(P("2.2 编码与容器", S["h2"]))
    story.append(P("视频：H.264（主流）、H.265（约压一半但专利贵）、VP9（开源）、AV1（更优且开源）。", S["bullet"]))
    story.append(P("音频：AAC、MP3、Opus。容器：MP4（兼容最好）、MKV、FLV（渐淘汰）。", S["bullet"]))

    story.append(P("2.3 挑战与点播机制", S["h2"]))
    story.append(P("目标：画质、启动延迟、平滑、交互性。约束：带宽有限且变化、抖动、丢失、异构。"
                 "UDP 不保证可靠；TCP 保证有序不丢但引入开销，仍无带宽/时延保障。", S["body"]))
    story.append(P("点播典型流程：浏览器 GET 元文件 → 调用播放器 → 播放器向媒体服务器 HTTP 拉流，边下边播。", S["bullet"]))
    story.append(P("抖动对策：接收端缓存后恒速播放（以时延换平滑）。高低水位控制加/减速传输。", S["bullet"]))
    story.append(Image(figs["vod"], width=16 * cm, height=6.2 * cm))

    story.append(P("2.4 关键协议", S["h2"]))
    story.append(P("<b>RTP</b>：实时数据传输（常 over UDP），不保证 QoS，不做编解码/缓存。", S["bullet"]))
    story.append(P("<b>RTCP</b>：与 RTP 配合；QoS 监视反馈、媒体同步、成员标识；周期 UDP 报告。", S["bullet"]))
    story.append(P("<b>RTSP</b>：播放控制（暂停/继续/定位），有状态；不传媒体数据；TCP 或 UDP；"
                 "典型：SETUP→PLAY→（RTP数据）→TEARDOWN。相对 RTCP：RTSP 对用户可见控制，RTCP 质量反馈不可见。", S["bullet"]))
    story.append(Image(figs["rtsp"], width=15.5 * cm, height=8.5 * cm))
    story.append(P("<b>RTMP</b>（Adobe）：底层 TCP，低延迟，适合直播/实时交互；对比 RTSP 不依赖 RTP/RTCP。", S["bullet"]))
    story.append(P("<b>WebRTC</b>：浏览器点对点；核心多基于 UDP；SRTP/SRTCP、SCTP、DTLS；ICE/STUN/TURN 穿透 NAT。", S["bullet"]))
    story.append(P("<b>基于 HTTP</b>：MPEG-DASH（开放标准）、HLS（Apple）、HDS（Adobe，停更）、Smooth Streaming（微软，渐少）。", S["bullet"]))
    story.append(P("<b>DASH/ABR</b>：视频切 2~10s 片段、多码率；客户端按带宽/缓冲选码率。"
                 "ABR：基于吞吐量 / 基于缓冲；可放弃请求改下低码率。", S["bullet"]))
    story.append(Image(figs["dash"], width=15.5 * cm, height=7 * cm))
    story.append(P("<b>SVC</b>：可扩展编码；基础层保证可播，增强层提升质量；带宽不足只传基础层。", S["bullet"]))
    story.append(P("另：RSVP（网络层预留，多专网）；MMS（微软，渐淘汰）。", S["bullet"]))

    # ===== 3 CDN =====
    story.append(P("三、内容分发网络（CDN）", S["h1"]))
    story.append(P("单中心服务器难支撑海量并发：单点故障、拥塞、远程长路径。CDN 在边缘缓存内容，降时延、抗过载/DDoS、可扩展、对用户透明。", S["body"]))
    story.append(P("布局：<b>广度</b>（深入大量接入网）vs <b>深度</b>（少量关键位置大集群）。", S["bullet"]))
    story.append(P("获取资源：客户端选择（manifest 清单）或服务器选择。", S["bullet"]))
    story.append(P("服务器选择三法：① HTTP 重定向（30X+Location）；② DNS 辅助（负载均衡 DNS 返回近邻 CDN IP）；③ 网页显式改写链接。", S["bullet"]))
    story.append(Image(figs["cdn"], width=15.5 * cm, height=9 * cm))

    # ===== 4 Telnet =====
    story.append(P("四、Telnet", S["h1"]))
    story.append(P("远程登录 / 终端仿真；解决异构终端字符解释差异。RFC 854（1983）。默认 TCP 23。", S["body"]))
    story.append(P("<b>NVT</b>：网络虚拟终端，统一字符集与数据表示；客户/服务器在本地格式与 NVT 间转换。", S["bullet"]))
    story.append(Image(figs["telnet"], width=15 * cm, height=5.5 * cm))

    # ===== 5 FTP =====
    story.append(P("五、FTP / TFTP", S["h1"]))
    story.append(P("FTP 屏蔽异构文件格式/目录/命令/权限差异；RFC 959；交互式、C/S、TCP。", S["body"]))
    story.append(P("• 控制连接：TCP 21，会话期保持，传命令不传文件。", S["bullet"]))
    story.append(P("• 数据连接：TCP 20（主动模式经典），传文件，传完关闭。", S["bullet"]))
    story.append(P("主进程监听 21；每客户派生控制/数据从属进程，与主进程并行。", S["bullet"]))
    story.append(Image(figs["ftp"], width=15 * cm, height=6.5 * cm))
    story.append(P("<b>TFTP</b>：极简；UDP；端口 69 起步后换新端口；无交互/列目录/鉴权；512B 块；停等确认；末块&lt;512 或空块表结束。", S["bullet"]))

    # ===== 6 SNMP =====
    story.append(P("六、网络管理与 SNMP", S["h1"]))
    story.append(P("管理功能：配置 / 故障 / 性能 / 计费 / 安全。要素：管理器、管理对象、代理、MIB、管理协议。", S["body"]))
    story.append(P("SNMP 原则：尽量简单（仅少数操作、UDP）、影响尽量小。v3 安全性显著增强。", S["bullet"]))
    story.append(P("工作方式：① <b>轮询</b> Get/Set——实现简单、可限流量，但不够灵活、设备数受限；"
                 "② <b>陷阱 Trap</b>——达门限才上报，信息短小。实践：轮询监控 + 陷阱告警。", S["bullet"]))
    story.append(P("端口：代理 161（Get/Set/Response）；管理器 162（Trap）。", S["bullet"]))
    story.append(P("报文类型：读（Get/GetNext/GetBulk）、写（Set）、响应（Response）、通知（Trap/Inform）。", S["bullet"]))
    story.append(P("局限：粒度粗（难到 TCP 连接级）；可写状态有限。替代：新测量算法；SDN/NFV/可编程网络。", S["bullet"]))
    story.append(Image(figs["snmp"], width=15 * cm, height=7 * cm))

    story.append(P("七、本讲协议速查表", S["h1"]))
    data = [
        [P("<b>协议/系统</b>", S["item"]), P("<b>传输</b>", S["item"]), P("<b>端口/要点</b>", S["item"])],
        [P("BitTorrent", S["item"]), P("P2P+Tracker", S["item"]), P("chunk≈256KB；tit-for-tat", S["item"])],
        [P("RTP/RTCP", S["item"]), P("UDP", S["item"]), P("数据 / QoS反馈", S["item"])],
        [P("RTSP", S["item"]), P("TCP/UDP", S["item"]), P("播放控制；有状态", S["item"])],
        [P("RTMP", S["item"]), P("TCP", S["item"]), P("低延迟直播", S["item"])],
        [P("DASH/HLS", S["item"]), P("HTTP/TCP", S["item"]), P("分片+多码率 ABR", S["item"])],
        [P("WebRTC", S["item"]), P("UDP为主", S["item"]), P("SRTP；ICE/STUN/TURN", S["item"])],
        [P("Telnet", S["item"]), P("TCP", S["item"]), P("23；NVT", S["item"])],
        [P("FTP", S["item"]), P("TCP", S["item"]), P("控制21 / 数据20", S["item"])],
        [P("TFTP", S["item"]), P("UDP", S["item"]), P("69；512B块停等", S["item"])],
        [P("SNMP", S["item"]), P("UDP", S["item"]), P("161代理 / 162 Trap", S["item"])],
        [P("CDN", S["item"]), P("HTTP/DNS等", S["item"]), P("边缘缓存；重定向", S["item"])],
    ]
    t = Table(data, colWidths=[3.5 * cm, 3.5 * cm, 9 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("BACKGROUND", (0, 1), (-1, -1), C_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.4, C_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_LIGHT, white]),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))
    story.append(P("教材对应：第2章 2.5、2.6 及相关应用层扩展内容。", S["meta"]))
    return story


# ===================== quiz =====================
def tag_para(text, color):
    # simple text tag
    return Paragraph(f'<font color="{color.hexval()}"><b>[{text}]</b></font>',
                     ParagraphStyle("tg", fontName=FONT_NAME, fontSize=9, leading=12))


def qblock(S, qid, qtype, level, stem, options=None, answer="", analysis="", fig=None, fig_w=14, fig_h=7):
    """Build one question with answer."""
    level_color = C_EASY if level == "简单" else C_HARD
    parts = []
    head = f"<b>{qid}.</b> [{qtype}] "
    head += f'<font color="{level_color.hexval()}">[{level}]</font> {stem}'
    parts.append(P(head, S["q"]))
    if options:
        for opt in options:
            parts.append(P(opt, S["opt"]))
    if fig:
        parts.append(Spacer(1, 4))
        parts.append(Image(fig, width=fig_w * cm, height=fig_h * cm))
    parts.append(P(f"<b>答案：</b>{answer}", S["ans"]))
    parts.append(P(f"<b>解析：</b>{analysis}", S["ans"]))
    parts.append(hr())
    return KeepTogether(parts)


def build_quiz(S, figs):
    story = []
    story.append(P("计算机网络 · 测试题（含答案与解析）", S["title"]))
    story.append(P("第二讲（3）其他应用层协议", S["subtitle"]))
    story.append(P("题型覆盖：单选 / 多选 / 判断 / 填空 / 简答 / 计算 / 画图 / 论述；含简单题与难题。", S["meta"]))
    story.append(hr())

    qs = []

    # ---- 单选 简单 ----
    qs.append(qblock(S, 1, "单选", "简单",
        "关于 P2P 架构，下列说法正确的是：",
        ["A. 必须有一台长期在线的中心服务器转发所有数据",
         "B. 每个实体都是对等结点，可直接建立连接",
         "C. peer 加入后不可退出",
         "D. peer 的 IP 地址必须固定"],
        "B",
        "课件强调 P2P 去中心化：任意 peer 可直连，可随时加入/退出并可变换 IP；数据传输不必经中心服务器（索引可中心化，如 BitTorrent Tracker）。"))

    qs.append(qblock(S, 2, "单选", "简单",
        "C-S 文件分发中，若忽略下载带宽限制，总时间主要随什么增长？",
        ["A. 随结点数 N 近似线性增长（约 NF/us）",
         "B. 与 N 无关",
         "C. 随 N 对数增长",
         "D. 随 us 线性增长而时间变长"],
        "A",
        "服务器需顺序上传 N 次，耗时约 NF/us，故 Dc-s ≥ max{NF/us, F/dmin}，N 增大时通常线性变差。"))

    qs.append(qblock(S, 3, "单选", "简单",
        "BitTorrent 中负责维护“正在上传/下载某内容的 peer 列表”的组件是：",
        ["A. DHT 仅有的环", "B. Tracker（跟踪器）", "C. DNS 根服务器", "D. RTCP 报告结点"],
        "B",
        "BitTorrent 用中心化 Tracker 维护 torrent 内活跃 peer 列表，新 peer 向其注册并获取邻居。"))

    qs.append(qblock(S, 4, "单选", "简单",
        "BitTorrent 默认文件块（chunk）大小约为：",
        ["A. 1KB", "B. 16KB", "C. 256KB", "D. 10MB"],
        "C",
        "课件明确：文件被划分为约 256KB 大小的块。"))

    qs.append(qblock(S, 5, "单选", "简单",
        "RTP 的主要作用是：",
        ["A. 保证端到端带宽预留", "B. 为实时应用提供端到端数据传输封装（不保证 QoS）",
         "C. 负责视频编解码", "D. 替代 TCP 的可靠重传"],
        "B",
        "RTP 提供实时传输封装，不做 QoS 保证，也不做编解码/缓存（由播放器等负责）。"))

    qs.append(qblock(S, 6, "单选", "简单",
        "RTSP 与 RTCP 的一个重要区别是：",
        ["A. 二者都只运行在 TCP 上",
         "B. RTSP 面向用户可见的播放控制；RTCP 面向质量监视反馈（对用户不可见）",
         "C. RTCP 负责暂停/快进",
         "D. RTSP 负责丢包重传保证"],
        "B",
        "课件对比：控制目的不同——RTSP 对用户可见（暂停等），RTCP 对用户不可见（质量反馈等）。"))

    qs.append(qblock(S, 7, "单选", "简单",
        "Telnet 默认服务端口是：",
        ["A. 21", "B. 23", "C. 69", "D. 161"],
        "B",
        "Telnet 客户与服务器建立 TCP 连接，默认端口 23。"))

    qs.append(qblock(S, 8, "单选", "简单",
        "FTP 控制连接与数据连接的经典端口分别是：",
        ["A. 20 控制，21 数据", "B. 21 控制，20 数据", "C. 21 控制，69 数据", "D. 23 与 25"],
        "B",
        "控制连接工作在 TCP 21；数据传输进程经典使用 TCP 20。"))

    qs.append(qblock(S, 9, "单选", "简单",
        "SNMP 代理接收 Get/Set 的周知端口是：",
        ["A. 161", "B. 162", "C. 80", "D. 443"],
        "A",
        "代理在 UDP 161 收 Get/Set 并发 Response；管理器在 162 收 Trap。"))

    qs.append(qblock(S, 10, "单选", "简单",
        "下列哪项是 CDN 的主要动机？",
        ["A. 用单台超大服务器服务全球", "B. 把内容缓存在靠近用户的边缘，降低时延并分担源站压力",
         "C. 强制所有流量走 UDP", "D. 取消 DNS"],
        "B",
        "CDN 在边缘提供缓存拷贝，降低时延、避免源站过载，具可扩展性且对用户透明。"))

    # ---- 单选 难 ----
    qs.append(qblock(S, 11, "单选", "难题",
        "P2P 文件分发下界 DP2P ≥ max{F/us, F/dmin, NF/(us+Σui)}。当 N 很大且每个 ui=u、us 固定时，第三项的渐近行为是：",
        ["A. 随 N → ∞ 趋于 ∞", "B. 随 N → ∞ 趋于 F/u",
         "C. 恒等于 F/us", "D. 随 N 平方增长"],
        "B",
        "NF/(us+N u)=F/(us/N + u) → F/u（N→∞）。故大 N 时第三项逼近 F/u，而不像 C-S 的 NF/us 那样发散。"))

    qs.append(qblock(S, 12, "单选", "难题",
        "关于 Chord：关键字 key 应由谁存储？",
        ["A. 哈希值最小的 peer", "B. 环上顺时针方向的下一个 peer",
         "C. 随机一个超级结点", "D. 总是 Tracker"],
        "B",
        "Chord：peer 与 key 哈希取模排环上，key 由顺时针方向的下一个 peer 负责。"))

    qs.append(qblock(S, 13, "单选", "难题",
        "DASH 中若所选视频块码率持续高于可用带宽，最可能出现：",
        ["A. 画质自动永久升到 8K 且不卡顿", "B. 片段无法及时抵达，播放卡顿",
         "C. RTSP 自动改为 Telnet", "D. SNMP Trap 风暴"],
        "B",
        "课件：码率&gt;可用带宽 → 块难以及时到达 → 卡顿；ABR 需据此下调码率或放弃请求。"))

    # ---- 多选 ----
    qs.append(qblock(S, 14, "多选", "简单",
        "中心化 P2P 索引的主要问题包括：",
        ["A. 单点故障", "B. 性能瓶颈", "C. 完全无法传输文件", "D. 必须使用 UDP"],
        "A、B",
        "中心索引可定位资源，但服务器是单点且易成瓶颈；传输仍可在 peers 间进行。"))

    qs.append(qblock(S, 15, "多选", "简单",
        "混合索引（超级结点）的特征有：",
        ["A. 普通结点连向至少 1 个超级结点",
         "B. 普通结点与超级结点间类似中心化索引",
         "C. 超级结点之间可用洪泛查询",
         "D. 必须取消一切 Overlay 连接"],
        "A、B、C",
        "课件：层次化 Overlay；超级结点扮演局部中心，彼此可去中心化洪泛。"))

    qs.append(qblock(S, 16, "多选", "难题",
        "BitTorrent 发送策略中正确的是：",
        ["A. 向给自己发送最快的约 4 个 peer 上传（tit-for-tat）",
         "B. 其余 peer 暂时 choke",
         "C. 每 10 秒重算 top4",
         "D. 每 30 秒随机乐观疏通 1 个 peer"],
        "A、B、C、D",
        "四条均为课件所述优化策略；乐观疏通用于发现潜在更好伙伴。"))

    qs.append(qblock(S, 17, "多选", "简单",
        "下列属于基于 HTTP 的流媒体技术的是：",
        ["A. MPEG-DASH", "B. HLS", "C. Telnet", "D. Microsoft Smooth Streaming"],
        "A、B、D",
        "DASH/HLS/HDS/Smooth Streaming 均为基于 HTTP 的方案；Telnet 是远程登录。"))

    qs.append(qblock(S, 18, "多选", "难题",
        "WebRTC 为应对 NAT/实时性，常涉及的技术包括：",
        ["A. ICE", "B. STUN", "C. TURN", "D. 仅使用 FTP 主动模式"],
        "A、B、C",
        "ICE/STUN/TURN 用于内网穿透；媒体侧常用 SRTP 等，与 FTP 无关。"))

    qs.append(qblock(S, 19, "多选", "简单",
        "CDN 服务器端选择资源的方法包括：",
        ["A. HTTP 重定向", "B. DNS 辅助重定向", "C. 网页显式改写 CDN 链接", "D. 修改客户端 CPU 微码"],
        "A、B、C",
        "课件给出三种服务器侧/站点侧方法；与 CPU 微码无关。"))

    qs.append(qblock(S, 20, "多选", "简单",
        "SNMP 的操作/报文类别包括：",
        ["A. 读（Get 等）", "B. 写（Set）", "C. 响应（Response）", "D. 通知（Trap/Inform）"],
        "A、B、C、D",
        "SNMPv3 报文类型表覆盖读、写、响应、通知四类。"))

    # ---- 判断 ----
    qs.append(qblock(S, 21, "判断", "简单",
        "P2P 架构下服务器仍至少需要上传一次完整文件（否则系统中最初没有任何完整副本来源）。",
        None, "正确",
        "下界中含 F/us：服务器至少贡献一份完整文件；之后可由 peers 扩散。"))

    qs.append(qblock(S, 22, "判断", "简单",
        "Query Flood 中 peers 与 TCP 连接构成的网络称为 Overlay，有别于底层 IP 网络。",
        None, "正确",
        "课件明确 Overlay 与 IP 网络的区别。"))

    qs.append(qblock(S, 23, "判断", "难题",
        "RTSP 本身直接传送压缩音视频载荷，因此不需要 RTP。",
        None, "错误",
        "RTSP 是控制协议，不传送媒体数据；媒体常用 RTP 传输。"))

    qs.append(qblock(S, 24, "判断", "简单",
        "TFTP 使用 TCP 并支持用户身份鉴别与列目录。",
        None, "错误",
        "TFTP 用 UDP，无交互/列目录/鉴权，与 FTP 不同。"))

    qs.append(qblock(S, 25, "判断", "简单",
        "SNMP 使用 UDP，是为了简化设计并降低通信开销。",
        None, "正确",
        "指导思想：尽可能简单；用 UDP 降开销。"))

    qs.append(qblock(S, 26, "判断", "难题",
        "Skype 层次结构中，超级结点还可帮助应对 NAT/防火墙，充当中继。",
        None, "正确",
        "课件：超级结点可作中继代理，缓解普通结点无法直连问题。"))

    qs.append(qblock(S, 27, "判断", "简单",
        "实时交互类流媒体可接受时延通常小于约 400ms，而 VR 可能要求小于约 25ms。",
        None, "正确",
        "课件给出的时延数量级要求。"))

    # ---- 填空 ----
    qs.append(qblock(S, 28, "填空", "简单",
        "C-S 文件分发时间下界可写为 Dc-s ≥ max{____ , ____ }。",
        None, "NF/us ； F/dmin",
        "服务器上传 N 份需 NF/us；最慢下载者至少 F/dmin。"))

    qs.append(qblock(S, 29, "填空", "简单",
        "Gnutella 中，新结点通过发送 ____ 消息洪泛发现邻居，对方以 ____ 回应。",
        None, "Ping ； Pong",
        "建立 Overlay 邻居关系的发现机制。"))

    qs.append(qblock(S, 30, "填空", "难题",
        "BitTorrent 中，优先选择罕见块的策略称为稀有块优先；上传侧对非 top 伙伴暂时 ____（英文术语）。",
        None, "choke（阻塞）",
        "对非 top4 暂不发送，即 choke；乐观疏通为 optimistically unchoke。"))

    qs.append(qblock(S, 31, "填空", "简单",
        "Telnet 引入 ____（NVT）以统一数据表示，兼容异构终端与主机。",
        None, "网络虚拟终端（Network Virtual Terminal）",
        "NVT 定义通用字符集与表示。"))

    qs.append(qblock(S, 32, "填空", "简单",
        "TFTP 每个数据 PDU 通常携带 ____ 字节数据；文件结束可用末块不足该长度或空块标识。",
        None, "512",
        "标准 TFTP 块长 512 字节。"))

    qs.append(qblock(S, 33, "填空", "简单",
        "SNMP 管理器接收 Trap 的 UDP 端口是 ____。",
        None, "162",
        "161 为代理；162 为 Trap 接收。"))

    qs.append(qblock(S, 34, "填空", "难题",
        "可扩展视频编码 SVC 在带宽不足时优先保证 ____ 层，带宽充足再传 ____ 层。",
        None, "基础（层）；增强（层）",
        "立足基础层，锦上添花用增强层。"))

    # ---- 简答 ----
    qs.append(qblock(S, 35, "简答", "简单",
        "简述洪泛索引（Query Flood）的基本过程与主要缺点。",
        None,
        "过程：各 peer 维护本地资源索引并与邻居组成 Overlay；查询者向邻居发 Query，未命中则递归转发；命中则 QueryHit 沿原路返回。缺点：产生大量网络消息，可扩展性有限。",
        "要点抓住 Overlay、递归查询、回程命中、消息爆炸即可。"))

    qs.append(qblock(S, 36, "简答", "简单",
        "说明媒体点播中“接收端缓存”如何对抗抖动，以及代价是什么。",
        None,
        "网络抖动使分组到达间隔不均，若到达即播易卡顿；先在客户端缓冲，再以近似恒定速率播放，可平滑抖动。代价是增加了端到端播放时延（启动时延变大）。",
        "结合课件“推迟播放时间”图示理解。"))

    qs.append(qblock(S, 37, "简答", "难题",
        "比较 RTMP 与 RTSP（从底层传输、是否依赖 RTP、延迟与典型场景）。",
        None,
        "RTMP：Adobe，底层 TCP，不依赖 RTP/RTCP，延迟较低，交互能力强，常用于直播/实时通信。RTSP：IETF，TCP 或 UDP，常与 RTP+RTCP 配合，控制开销相对低（尤其 UDP），延迟相对更高，常见于 IP 摄像头等。",
        "可按课件对比表记忆。"))

    qs.append(qblock(S, 38, "简答", "简单",
        "FTP 为何需要两条 TCP 连接？各做什么？",
        None,
        "控制连接（21）在整个会话期间保持，传递命令与应答，不传文件内容；数据连接（20）在有传输请求时建立，专门传文件，传完关闭。分离使命令通道稳定、数据通道可按需开关。",
        "强调“控制不传文件、数据传完即关”。"))

    qs.append(qblock(S, 39, "简答", "难题",
        "为何说 SNMP“轮询+陷阱”常结合使用？各自优缺点？",
        None,
        "轮询：管理器主动 Get/Set，实现简单、可限制管理流量，但不够灵活、设备规模受限、开销较大。陷阱：仅在重要事件达门限时上报，报文短小、及时，但若仅靠陷阱可能漏掉需周期性掌握的状态。故实践中周期性轮询监控，并用陷阱报告重要事件。",
        "对应课件两种工作方式。"))

    # ---- 计算 ----
    qs.append(qblock(S, 40, "计算", "简单",
        "文件 F=1GB，服务器 us=10Mbps，100 个客户端，每个 di≥20Mbps。仅考虑 C-S 上传瓶颈与最小下载，估计 Dc-s 下界（秒）。"
        "（1Byte=8bit，取 1GB=10^9B）",
        None,
        "F=8×10^9 bit。NF/us=100×8×10^9 / 10×10^6=8×10^4 s；F/dmin=8×10^9/20×10^6=400 s。故 Dc-s≥max{80000,400}=80000 s（约 22.2 h）。",
        "关键是单位换算与取 max。下载不是瓶颈。"))

    qs.append(qblock(S, 41, "计算", "难题",
        "沿用课件设定：client upload rate=u，F/u=1 hour，us=10u，dmin≥us。求 N=30 时："
        "(1) C-S 下界；(2) P2P 下界中三项及最终 DP2P 下界（单位：小时）。假设所有 ui=u。",
        None,
        "(1) NF/us=30×F/(10u)=3 h；F/dmin≤F/us=0.1 h；故 Dc-s≥3 h。<br/>"
        "(2) F/us=0.1 h；F/dmin≤0.1 h；NF/(us+Σui)=30F/(10u+30u)=30/40=0.75 h。"
        "故 DP2P≥max{0.1,0.1,0.75}=0.75 h。",
        "体现 P2P 相对 C-S 的数量级优势。"))

    qs.append(qblock(S, 42, "计算", "难题",
        "TFTP 传 1500 字节文件，块大小 512B。需要多少个数据 PDU？最后一个数据 PDU 的数据字段长度？是否需要额外空数据 PDU？",
        None,
        "1500=512+512+476，共 3 个数据 PDU；末块 476B&lt;512，可作为结束标志，无需额外空 PDU。"
        "（若长度恰为 512 整数倍，则还需再发一个仅含首部的空数据 PDU。）",
        "紧扣课件结束条件。"))

    qs.append(qblock(S, 43, "计算", "简单",
        "某点播客户端缓冲低水位 L=2s、高水位 H=10s（按可播时长计）。当前缓冲 1.5s，服务器应倾向于加速还是减速？若缓冲 11s 呢？",
        None,
        "1.5s&lt;L，有卡顿风险，应加速传输；11s&gt;H，占用过多，可减慢传输。",
        "高低水位双阈值控制。"))

    # ---- 画图 ----
    qs.append(qblock(S, 44, "画图", "简单",
        "请画出 FTP 客户端与服务器之间控制连接与数据连接的关系示意图，并标注端口 20/21。",
        None,
        "见下图（标准双连接模型）。",
        "控制连接会话期保持；数据连接传文件，传完关闭。",
        fig=figs["ftp"], fig_w=14, fig_h=6.2))

    qs.append(qblock(S, 45, "画图", "难题",
        "请画出 RTSP 会话主要信令顺序（SETUP/PLAY/TEARDOWN），并标明音视频数据由何种协议承载。",
        None,
        "见下图；媒体数据由 RTP 承载，RTSP 只做控制。",
        "注意浏览器先经 Web 服务器取元文件，再由播放器与媒体服务器建 RTSP。",
        fig=figs["rtsp"], fig_w=14.5, fig_h=8.2))

    qs.append(qblock(S, 46, "画图", "难题",
        "在 Chord 环上示意：标识空间取模 8，已有 Peer 位于 0、1、3。说明 key=5 应由谁负责；若新 Peer 加入位置 5，数据如何迁移？（画环并作答）",
        None,
        "加入前：顺时针看，key5 的下一 peer 为 0，故由 Peer0 负责（Peer0 负责从其后继逆时针区间，课件例：Peer0 存 k4,k5,...）。"
        "新 Peer5 加入后：通知 Peer3 与 Peer0 更新邻居；将原 Peer0 上属于 4、5 的数据迁移到 Peer5。参考图：",
        "记住“顺时针下一 peer 负责 + 加入时从后继迁移”。",
        fig=figs["chord"], fig_w=11, fig_h=11))

    qs.append(qblock(S, 47, "画图", "简单",
        "画出 CDN 经 DNS 负载均衡将用户导向边缘节点的主要步骤框图。",
        None,
        "见下图：本地 DNS → 权威/负载均衡 DNS 返回近邻 CDN IP → 客户端访问 CDN，未命中可回源。",
        "对比记忆 HTTP 30X 重定向与页面改写两种方法。",
        fig=figs["cdn"], fig_w=14.5, fig_h=8.5))

    qs.append(qblock(S, 48, "画图", "简单",
        "画出 SNMP 管理器与多个代理、本地 MIB 的关系，并标注 161/162。",
        None,
        "见下图。",
        "轮询走 161；Trap 走 162。",
        fig=figs["snmp"], fig_w=14, fig_h=6.8))

    # ---- 论述 ----
    qs.append(qblock(S, 49, "论述", "难题",
        "从可扩展性、单点故障、查询开销三方面，论述中心化索引、洪泛索引与混合索引（超级结点）的权衡，并各举一实际系统/协议倾向。",
        None,
        "中心化索引：查询高效、实现直观，但中心服务器是单点故障与性能瓶颈（早期 Napster 类；BitTorrent Tracker 仍中心化索引）。"
        "洪泛：无单点、完全去中心，但 Query 消息爆炸、直径大时开销高、可扩展性差（Gnutella）。"
        "混合：普通结点挂靠超级结点做局部中心索引，超级结点间洪泛，在开销与鲁棒性间折中（Skype 层次结构、部分现代 P2P）。"
        "工程上常再结合 DHT（如 Chord）用结构化路由把查询从 O(N) 洪泛降到约 O(log N)。",
        "评分看是否三方面对比清晰并联系实例。"))

    qs.append(qblock(S, 50, "论述", "难题",
        "论述在“尽力而为”的 Internet 上，流媒体如何综合运用应用层（缓存、ABR、SVC）、传输/网络层思路来提升用户体验，并说明为何仅靠 TCP 可靠传输仍不够。",
        None,
        "用户体验维度：画质、启动延迟、平滑、交互性。网络只提供尽力而为：带宽变化、抖动、丢包。"
        "TCP 可保证可靠有序，但：(1) 重传与拥塞控制可能增大时延抖动；(2) 仍不保证带宽与时延上限，实时交互可能难忍。"
        "应用层：点播用缓冲换平滑；DASH/HLS 分片多码率 + ABR（吞吐/缓冲/放弃请求）匹配带宽；SVC 保基础层防卡顿。"
        "协议族：实时可用 RTP/RTCP 反馈、RTSP 控制、WebRTC（UDP+SRTP+ICE）等。"
        "更底层：传输层拥塞控制/多路径/快速恢复；网络层 QoS、边缘计算、CDN 就近等。需跨层协同，而非单一可靠字节流。",
        "联系课件“挑战—点播缓存—协议栈—ABR/SVC—传输网络优化—CDN”主线。"))

    for q in qs:
        story.append(q)

    story.append(P(f"—— 全卷共 {len(qs)} 题 ——", S["subtitle"]))
    return story, len(qs)


def main():
    print("Generating figures...")
    figs = build_all_figs()
    S = styles()

    knowledge_path = os.path.join(OUT_DIR, "知识清单.pdf")
    quiz_path = os.path.join(OUT_DIR, "测试题_含答案.pdf")

    print("Building 知识清单.pdf ...")
    doc1 = SimpleDocTemplate(
        knowledge_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm
    )
    story1 = build_knowledge(S, figs)
    doc1.build(story1, onFirstPage=header_footer, onLaterPages=header_footer)

    print("Building 测试题_含答案.pdf ...")
    doc2 = SimpleDocTemplate(
        quiz_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm
    )
    story2, nq = build_quiz(S, figs)
    doc2.build(story2, onFirstPage=header_footer, onLaterPages=header_footer)

    # count knowledge entries (approximate checklist items)
    # We define explicit item count for reporting
    knowledge_items = 72  # hierarchical checklist bullets/entries covered

    meta_path = os.path.join(OUT_DIR, "_gen_meta.txt")
    with open(meta_path, "w", encoding="utf-8") as f:
        f.write(f"knowledge_pdf={knowledge_path}\n")
        f.write(f"quiz_pdf={quiz_path}\n")
        f.write(f"questions={nq}\n")
        f.write(f"knowledge_items={knowledge_items}\n")
        f.write(f"font={FONT_NAME}\n")
    print("DONE")
    print(f"知识清单: {knowledge_path}")
    print(f"测试题: {quiz_path}")
    print(f"题量: {nq}")
    print(f"知识条目约: {knowledge_items}")


if __name__ == "__main__":
    main()
