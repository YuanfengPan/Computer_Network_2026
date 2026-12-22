# -*- coding: utf-8 -*-
"""生成「新型拥塞控制」知识清单.pdf 与 测试题_含答案.pdf"""
import os
import math
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, Arc
import numpy as np

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white, Color
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, ListFlowable, ListItem, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\10_第三讲_新型拥塞控制"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------- 中文字体 ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]
FONT_PATH = None
for p in FONT_CANDIDATES:
    if os.path.exists(p):
        FONT_PATH = p
        break
if FONT_PATH is None:
    raise RuntimeError("未找到中文字体")

pdfmetrics.registerFont(TTFont("CN", FONT_PATH, subfontIndex=0))
try:
    pdfmetrics.registerFont(TTFont("CN-Bold", FONT_PATH, subfontIndex=0))
except Exception:
    pass

# matplotlib 中文
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.sans-serif"] = [font_manager.FontProperties(fname=FONT_PATH).get_name()]
plt.rcParams["axes.unicode_minus"] = False

# ---------- 颜色 ----------
C_PRIMARY = HexColor("#1a5276")
C_ACCENT = HexColor("#2874a6")
C_LIGHT = HexColor("#d4e6f1")
C_SOFT = HexColor("#f4f6f7")
C_WARN = HexColor("#922b21")
C_OK = HexColor("#196f3d")

PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CNTitle", fontName="CN", fontSize=20, leading=28,
        alignment=TA_CENTER, textColor=C_PRIMARY, spaceAfter=12, spaceBefore=6
    ))
    styles.add(ParagraphStyle(
        name="CNH1", fontName="CN", fontSize=14, leading=20,
        textColor=C_PRIMARY, spaceBefore=14, spaceAfter=6,
        borderPadding=3
    ))
    styles.add(ParagraphStyle(
        name="CNH2", fontName="CN", fontSize=12, leading=17,
        textColor=C_ACCENT, spaceBefore=10, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNH3", fontName="CN", fontSize=11, leading=15,
        textColor=HexColor("#1c2833"), spaceBefore=8, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="CNBody", fontName="CN", fontSize=10, leading=15,
        alignment=TA_JUSTIFY, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="CNBullet", fontName="CN", fontSize=10, leading=14.5,
        leftIndent=12, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNSmall", fontName="CN", fontSize=9, leading=13,
        textColor=HexColor("#566573")
    ))
    styles.add(ParagraphStyle(
        name="CNQ", fontName="CN", fontSize=10.5, leading=15.5,
        spaceBefore=8, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNOpt", fontName="CN", fontSize=10, leading=14,
        leftIndent=18, spaceAfter=1
    ))
    styles.add(ParagraphStyle(
        name="CNAns", fontName="CN", fontSize=10, leading=14.5,
        textColor=C_OK, spaceBefore=2, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNExplain", fontName="CN", fontSize=9.5, leading=14,
        textColor=HexColor("#2c3e50"), leftIndent=6, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNCenter", fontName="CN", fontSize=10, leading=14,
        alignment=TA_CENTER
    ))
    styles.add(ParagraphStyle(
        name="CNCoverSub", fontName="CN", fontSize=12, leading=18,
        alignment=TA_CENTER, textColor=HexColor("#5d6d7e")
    ))
    return styles


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(C_PRIMARY)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, PAGE_H - 1.2 * cm, PAGE_W - MARGIN, PAGE_H - 1.2 * cm)
    canvas.setFont("CN", 8)
    canvas.setFillColor(HexColor("#7f8c8d"))
    canvas.drawString(MARGIN, PAGE_H - 1.0 * cm, "计算机网络 · 第三讲 · 新型拥塞控制")
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 1.0 * cm, "2026秋")
    canvas.line(MARGIN, 1.2 * cm, PAGE_W - MARGIN, 1.2 * cm)
    canvas.drawCentredString(PAGE_W / 2, 0.7 * cm, f"— {doc.page} —")
    canvas.restoreState()


def p(styles, text, style="CNBody"):
    return Paragraph(text.replace("\n", "<br/>"), styles[style])


def hr():
    return HRFlowable(width="100%", thickness=0.8, color=C_LIGHT, spaceBefore=4, spaceAfter=6)


# ===================== 图：知识清单用 =====================
def fig_reno_underutil():
    path = os.path.join(FIG_DIR, "reno_underutil.png")
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    t = np.linspace(0, 10, 500)
    # sawtooth Reno
    Wmax = 16
    period = 4
    cwnd = []
    for ti in t:
        phase = ti % period
        # after cut: Wmax/2 then linear to Wmax
        w = Wmax / 2 + (Wmax / 2) * (phase / period)
        cwnd.append(w)
    cwnd = np.array(cwnd)
    ax.fill_between(t, cwnd, Wmax, alpha=0.35, color="#f5b041", label="未充分利用带宽")
    ax.plot(t, cwnd, color="#1a5276", lw=2, label="TCP Reno cwnd")
    ax.axhline(Wmax, color="#922b21", ls="--", lw=1.2, label=r"$W_{max}$")
    ax.axhline(Wmax / 2, color="#2874a6", ls=":", lw=1, label=r"$W_{max}/2$")
    ax.set_xlabel("时间")
    ax.set_ylabel("拥塞窗口")
    ax.set_title("Reno 线性探测：大 BDP 下带宽浪费")
    ax.legend(loc="lower right", fontsize=8)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, Wmax * 1.15)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_bic_vs_cubic():
    path = os.path.join(FIG_DIR, "bic_cubic.png")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
    # BIC-like stepwise
    t = np.linspace(0, 8, 400)
    Wmax = 20
    Wmin = 10
    bic = []
    w = Wmin
    for ti in t:
        mid = (Wmin + Wmax) / 2
        target = mid
        if abs(w - Wmax) < 0.5:
            # max probing
            w = w + 0.08 * (1 + (w - Wmax))
        else:
            w = w + min(2.0, max(0.3, (target - w) * 0.35))
            if w > mid:
                Wmin = w
        bic.append(min(w, 28))
    axes[0].plot(t, bic, color="#1a5276", lw=2)
    axes[0].axhline(Wmax, color="#922b21", ls="--", lw=1)
    axes[0].set_title("TCP-BIC（折半逼近）")
    axes[0].set_xlabel("时间")
    axes[0].set_ylabel("cwnd")
    axes[0].grid(True, alpha=0.3)

    # CUBIC: W(t) = C(t-K)^3 + Wmax
    C = 0.4
    K = (Wmax / C) ** (1 / 3)  # so that at t=0 after loss roughly near Wmax/2 ...
    # after loss start from ~Wmax*0.7
    t2 = np.linspace(0, 8, 400)
    # set K so W(0)=Wmax*beta
    beta = 0.7
    K = ((Wmax * (1 - beta)) / C) ** (1.0 / 3.0)
    cubic = C * (t2 - K) ** 3 + Wmax
    axes[1].plot(t2, cubic, color="#196f3d", lw=2)
    axes[1].axhline(Wmax, color="#922b21", ls="--", lw=1, label=r"$W_{max}$")
    axes[1].axvline(K, color="#7f8c8d", ls=":", lw=1)
    axes[1].annotate("凹→逼近", xy=(K * 0.45, cubic[int(0.45 * len(t2) / 8 * 8)]), fontsize=8)
    axes[1].annotate("凸→探测", xy=(K * 1.2, Wmax + 2), fontsize=8)
    axes[1].set_title("TCP-CUBIC（三次函数）")
    axes[1].set_xlabel(r"距上次丢包时间 $t$")
    axes[1].set_ylabel("cwnd")
    axes[1].legend(fontsize=8)
    axes[1].grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_bbr_pipeline():
    path = os.path.join(FIG_DIR, "bbr_pipeline.png")
    fig, ax = plt.subplots(figsize=(6.8, 3.0))
    # pipe + buffer
    ax.add_patch(Rectangle((0.5, 1.2), 5.5, 0.9, fill=True, color="#d4e6f1", ec="#1a5276", lw=1.5))
    ax.text(3.25, 1.65, "网络管道（BDP = BtlBw × RTprop）", ha="center", va="center", fontsize=10)
    ax.add_patch(Rectangle((6.2, 1.0), 1.8, 1.4, fill=True, color="#f5b041", ec="#922b21", lw=1.5, alpha=0.7))
    ax.text(7.1, 1.7, "瓶颈\n缓冲区", ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(0.3, 1.65), xytext=(-0.3, 1.65),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=2))
    ax.text(-0.5, 2.2, "发送端", fontsize=9, ha="center")
    ax.annotate("", xy=(8.5, 1.65), xytext=(8.1, 1.65),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=2))
    ax.text(8.7, 2.2, "接收端", fontsize=9, ha="center")

    # markers
    ax.plot([5.5], [0.7], "o", color="#196f3d")
    ax.text(5.5, 0.35, "≈BDP：开始排队", ha="center", fontsize=8, color="#196f3d")
    ax.plot([8.0], [0.7], "o", color="#922b21")
    ax.text(8.0, 0.35, "BDP+Buffer：开始丢包", ha="center", fontsize=8, color="#922b21")

    ax.text(4.0, 2.7, "传统TCP目标：BDP+Buf（填满缓冲才认拥塞）", fontsize=9, color="#922b21", ha="center")
    ax.text(4.0, 3.05, "BBR目标：BDP（同吞吐、更低时延、更少丢包）", fontsize=9, color="#196f3d", ha="center")
    ax.set_xlim(-1.2, 9.5)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    ax.set_title("瓶颈带宽、排队与丢包的关系", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_bbr_statemachine():
    path = os.path.join(FIG_DIR, "bbr_fsm.png")
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    nodes = {
        "STARTUP": (1.5, 3.2),
        "DRAIN": (5.5, 3.2),
        "PROBE_BW": (5.5, 1.0),
        "PROBE_RTT": (1.5, 1.0),
    }
    colors = {
        "STARTUP": "#5dade2",
        "DRAIN": "#58d68d",
        "PROBE_BW": "#f5b041",
        "PROBE_RTT": "#af7ac5",
    }
    for name, (x, y) in nodes.items():
        ax.add_patch(FancyBboxPatch((x - 0.95, y - 0.35), 1.9, 0.7,
                                    boxstyle="round,pad=0.05", facecolor=colors[name],
                                    edgecolor="#1a5276", lw=1.5, alpha=0.85))
        ax.text(x, y, name, ha="center", va="center", fontsize=10, fontweight="bold")

    def arr(a, b, text, rad=0.0, color="#2c3e50"):
        ax.annotate("", xy=nodes[b], xytext=nodes[a],
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.5,
                                    connectionstyle=f"arc3,rad={rad}"))
        mx = (nodes[a][0] + nodes[b][0]) / 2
        my = (nodes[a][1] + nodes[b][1]) / 2
        if rad != 0:
            my += rad * 0.8
            mx += rad * 0.3
        ax.text(mx, my + 0.15, text, ha="center", fontsize=7.5, color=color)

    arr("STARTUP", "DRAIN", "带宽连续3次增长≤25%", 0.0)
    arr("DRAIN", "PROBE_BW", "Inflight ≤ BDP", 0.0)
    arr("PROBE_BW", "PROBE_RTT", "RTT 10s 未更新", -0.25)
    arr("PROBE_RTT", "PROBE_BW", "200ms 后（稳定态）", 0.25)
    ax.text(3.5, 3.85, "BBR 状态机", ha="center", fontsize=12, color="#1a5276")
    ax.text(3.5, 0.25, "PROBE_BW：探测带宽；PROBE_RTT：cwnd=4 测最小RTT", ha="center", fontsize=8)
    ax.set_xlim(0, 7.2)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_dctcp_queue():
    path = os.path.join(FIG_DIR, "dctcp_queue.png")
    fig, ax = plt.subplots(figsize=(6.5, 3.2))
    t = np.linspace(0, 40, 400)
    # TCP oscillating high
    tcp = 45 + 18 * np.sin(0.6 * t) + 5 * np.sin(1.7 * t)
    # DCTCP low stable around K
    K = 20
    dctcp = K + 3 * np.sin(0.35 * t) + 1.2 * np.sin(1.1 * t)
    ax.plot(t, tcp, color="#922b21", lw=1.8, label="传统 TCP 队列")
    ax.plot(t, dctcp, color="#196f3d", lw=2, label="DCTCP 队列")
    ax.axhline(K, color="#2874a6", ls="--", lw=1.2, label=f"标记阈值 K={K}KB")
    ax.set_xlabel("时间")
    ax.set_ylabel("交换机队列长度 (KB)")
    ax.set_title("DCTCP vs TCP：队列长度对比（示意）")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_ylim(0, 80)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_timeline():
    path = os.path.join(FIG_DIR, "timeline.png")
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    events = [
        (1988, "Tahoe"),
        (1990, "Reno"),
        (1995, "NewReno\nVegas"),
        (1996, "SACK"),
        (2001, "Westwood"),
        (2004, "BIC"),
        (2008, "CUBIC"),
        (2010, "DCTCP\nIW=10"),
        (2016, "BBR"),
    ]
    ys = [1.0, 1.55] * 5
    ax.hlines(1.2, 1986, 2018, colors="#1a5276", lw=2)
    for i, (year, name) in enumerate(events):
        y = 1.55 if i % 2 == 0 else 0.85
        ax.plot(year, 1.2, "o", color="#2874a6", ms=7)
        ax.vlines(year, 1.2, y, colors="#85929e", lw=1)
        ax.text(year, y + (0.18 if y > 1.2 else -0.22), f"{year}\n{name}",
                ha="center", va="bottom" if y > 1.2 else "top", fontsize=7.5)
    ax.set_xlim(1985, 2019)
    ax.set_ylim(0.2, 2.1)
    ax.axis("off")
    ax.set_title("拥塞控制算法演进时间线（课件总结）", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ===================== 测试题答案图 =====================
def fig_ans_newreno():
    """NewReno Partial ACK 时序示意"""
    path = os.path.join(FIG_DIR, "ans_newreno.png")
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.text(2.0, 9.5, "发送端", ha="center", fontsize=11, color="#1a5276")
    ax.text(8.0, 9.5, "接收端", ha="center", fontsize=11, color="#1a5276")
    ax.plot([2, 2], [0.5, 9.2], color="#85929e", lw=1)
    ax.plot([8, 8], [0.5, 9.2], color="#85929e", lw=1)

    # lost packets note
    ax.text(5, 8.8, "已发 data[0]..data[12]；丢失 data[1]、data[4]", ha="center", fontsize=8, color="#922b21")

    # retransmit data[1]
    ax.annotate("", xy=(8, 7.8), xytext=(2, 8.4),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.5))
    ax.text(5, 8.25, "重传 data[1]", ha="center", fontsize=8)

    # partial ACK ack[3]
    ax.annotate("", xy=(2, 6.8), xytext=(8, 7.4),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.5))
    ax.text(5, 7.2, "Partial ACK = ack[3]", ha="center", fontsize=8, color="#196f3d")
    ax.text(5, 6.5, "说明 data[1] 已收，但仍有空洞 → 继续 Fast Recovery", ha="center", fontsize=7.5)

    # retransmit data[4]
    ax.annotate("", xy=(8, 5.6), xytext=(2, 6.2),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.5))
    ax.text(5, 6.05, "继续重传 data[4]", ha="center", fontsize=8)

    # full ACK
    ax.annotate("", xy=(2, 4.4), xytext=(8, 5.0),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.5))
    ax.text(5, 4.85, "累计 ACK 覆盖重传前数据 → 退出 Fast Recovery", ha="center", fontsize=8)

    # Reno contrast box
    ax.add_patch(FancyBboxPatch((0.4, 1.0), 9.2, 2.6, boxstyle="round,pad=0.05",
                                facecolor="#fef9e7", edgecolor="#f5b041", lw=1.2))
    ax.text(5, 3.2, "对比 Reno：收到 ack[3] 会立刻离开快速恢复进入拥塞避免", ha="center", fontsize=8, color="#922b21")
    ax.text(5, 2.6, "cwnd 更新（课件例）：先减 partial ACK 确认量，再视情况 +1 MSS", ha="center", fontsize=8)
    ax.text(5, 2.0, "例：16−3=13，再 +1 → cwnd=14，故可发 data[17] 不可发 data[18]", ha="center", fontsize=8)
    ax.text(5, 1.4, "局限：每个 RTT 通常只能发现并重传 1 个丢包（SACK 可一次通知多个）", ha="center", fontsize=8)
    ax.set_title("画图题参考：TCP NewReno Partial ACK 处理", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_ans_cubic_curve():
    path = os.path.join(FIG_DIR, "ans_cubic.png")
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    C, Wmax, beta = 0.4, 20.0, 0.7
    K = ((Wmax * (1 - beta)) / C) ** (1 / 3)
    t = np.linspace(0, 2.2 * K, 400)
    W = C * (t - K) ** 3 + Wmax
    ax.plot(t, W, color="#196f3d", lw=2.5, label=r"$W(t)=C(t-K)^3+W_{max}$")
    ax.axhline(Wmax, color="#922b21", ls="--", label=r"$W_{max}$")
    ax.axvline(K, color="#7f8c8d", ls=":", label=r"$t=K$（平台点）")
    ax.fill_between(t[t <= K], W[t <= K], Wmax, alpha=0.2, color="#5dade2", label="Steady（凹）")
    ax.fill_between(t[t >= K], Wmax, W[t >= K], alpha=0.2, color="#f5b041", label="Max Probing（凸）")
    ax.set_xlabel("距上次丢包的时间 t（与 RTT 无关）")
    ax.set_ylabel("拥塞窗口")
    ax.set_title("CUBIC 窗口增长曲线（答案图）")
    ax.legend(fontsize=8, loc="upper left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_ans_bbr_fsm():
    return fig_bbr_statemachine()  # reuse; copy alias


def fig_ans_dctcp_arch():
    path = os.path.join(FIG_DIR, "ans_dctcp.png")
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    boxes = [
        (1.2, 3.0, "发送端\n每RTT更新窗口\ncwnd ← cwnd(1-α/2)"),
        (5.0, 3.0, "交换机\n队列>K → ECN标记"),
        (8.5, 3.0, "接收端\nECN出现/消失\n立即ACK，否则延迟ACK"),
    ]
    for x, y, txt in boxes:
        ax.add_patch(FancyBboxPatch((x - 1.3, y - 0.9), 2.6, 1.8, boxstyle="round,pad=0.08",
                                    facecolor="#d4e6f1", edgecolor="#1a5276", lw=1.5))
        ax.text(x, y, txt, ha="center", va="center", fontsize=8)

    ax.annotate("", xy=(3.6, 3.2), xytext=(2.5, 3.2),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#1a5276"))
    ax.annotate("", xy=(7.1, 3.2), xytext=(6.3, 3.2),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#1a5276"))
    ax.annotate("", xy=(2.5, 2.5), xytext=(7.2, 2.5),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#196f3d",
                                connectionstyle="arc3,rad=-0.35"))
    ax.text(5, 1.5, "ACK / ECN 反馈", ha="center", fontsize=8, color="#196f3d")

    ax.add_patch(FancyBboxPatch((0.5, 0.3), 9.0, 0.9, boxstyle="round,pad=0.05",
                                facecolor="#eafaf1", edgecolor="#196f3d", lw=1))
    ax.text(5, 0.75, "α 由 ECN 标记比例估计：拥塞轻则少减窗，拥塞重则多减窗（传统TCP相当于α=1）",
            ha="center", fontsize=8)
    ax.set_title("DCTCP：交换机 + 接收端 + 发送端协作", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_ans_sack():
    path = os.path.join(FIG_DIR, "ans_sack.png")
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    # sequence blocks
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 5)
    ax.axis("off")
    # received continuous 0-100, hole, 200-300, hole, 400-500
    segs = [
        (1, 4, "#58d68d", "已收\n[0,100)"),
        (5, 2, "#f5b7b1", "空洞\n丢失"),
        (7.5, 4, "#58d68d", "SACK块1\n[200,300)"),
        (12, 2, "#f5b7b1", "空洞"),
        (14.5, 4, "#58d68d", "SACK块2\n[400,500)"),
    ]
    for x, w, c, t in segs:
        ax.add_patch(Rectangle((x, 2.2), w, 1.4, facecolor=c, edgecolor="#1a5276", lw=1.2))
        ax.text(x + w / 2, 2.9, t, ha="center", va="center", fontsize=8)
    ax.text(10, 4.3, "接收端缓冲：用 ACK 累计确认前缀 + SACK 报告不连续块", ha="center", fontsize=10)
    ax.add_patch(FancyBboxPatch((1, 0.4), 17.5, 1.3, boxstyle="round,pad=0.05",
                                facecolor="#fef9e7", edgecolor="#f5b041"))
    ax.text(10, 1.05, "Option: Kind=5；Left/Right Edge 左闭右开；TCP Option≤40B → 最多约4组SACK块",
            ha="center", fontsize=8)
    ax.set_title("SACK 选择确认：一次性通知多个丢包空洞", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_ans_incast():
    path = os.path.join(FIG_DIR, "ans_incast.png")
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # workers
    for i, y in enumerate([4.8, 3.5, 2.2]):
        ax.add_patch(FancyBboxPatch((0.5, y - 0.35), 2.0, 0.7, boxstyle="round,pad=0.04",
                                    facecolor="#d4e6f1", edgecolor="#1a5276"))
        ax.text(1.5, y, f"Worker {i+1}", ha="center", va="center", fontsize=9)
        ax.annotate("", xy=(4.2, 3.5), xytext=(2.6, y),
                    arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.3))
    ax.add_patch(FancyBboxPatch((4.2, 2.9), 2.2, 1.2, boxstyle="round,pad=0.05",
                                facecolor="#f5b041", edgecolor="#922b21", lw=1.5))
    ax.text(5.3, 3.5, "交换机\n缓冲满", ha="center", va="center", fontsize=9)
    ax.add_patch(FancyBboxPatch((7.5, 3.1), 2.0, 0.8, boxstyle="round,pad=0.04",
                                facecolor="#d5f5e3", edgecolor="#196f3d"))
    ax.text(8.5, 3.5, "Aggregator", ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(7.5, 3.5), xytext=(6.5, 3.5),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.5))
    ax.text(5, 1.3, "Incast：短时间大量流汇聚同一出口 → 缓冲溢出 → 丢包重传", ha="center", fontsize=9, color="#922b21")
    ax.text(5, 0.7, "即便单流包很小，高并发也会触发", ha="center", fontsize=8)
    ax.set_title("数据中心 Incast 问题示意（答案图）", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def generate_all_figs():
    paths = {
        "reno": fig_reno_underutil(),
        "bic_cubic": fig_bic_vs_cubic(),
        "bbr_pipe": fig_bbr_pipeline(),
        "bbr_fsm": fig_bbr_statemachine(),
        "dctcp_q": fig_dctcp_queue(),
        "timeline": fig_timeline(),
        "ans_newreno": fig_ans_newreno(),
        "ans_cubic": fig_ans_cubic_curve(),
        "ans_sack": fig_ans_sack(),
        "ans_dctcp": fig_ans_dctcp_arch(),
        "ans_incast": fig_ans_incast(),
    }
    # alias
    paths["ans_bbr"] = paths["bbr_fsm"]
    return paths


# ===================== 知识清单 =====================
def build_knowledge_pdf(styles, figs):
    out = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="新型拥塞控制-知识清单",
        author="计算机网络学习材料"
    )
    story = []
    story.append(Spacer(1, 1.5 * cm))
    story.append(p(styles, "计算机网络 · 知识清单", "CNTitle"))
    story.append(p(styles, "第三讲（4）：新型拥塞控制", "CNTitle"))
    story.append(Spacer(1, 0.4 * cm))
    story.append(p(styles, "覆盖：慢启动优化 · NewReno/SACK · BIC/CUBIC · Vegas/Westwood · BBR · DCTCP", "CNCoverSub"))
    story.append(Spacer(1, 0.3 * cm))
    story.append(p(styles, "依据课件：第三讲_传输层(4)新型拥塞控制.pptx（55页）", "CNCenter"))
    story.append(PageBreak())

    # 统计条目
    entry_count = 0

    def h1(t):
        nonlocal entry_count
        story.append(p(styles, t, "CNH1"))
        story.append(hr())

    def h2(t):
        story.append(p(styles, t, "CNH2"))

    def bullet(t):
        nonlocal entry_count
        entry_count += 1
        story.append(p(styles, f"• {t}", "CNBullet"))

    def note(t):
        story.append(p(styles, t, "CNSmall"))

    # ---- 1 ----
    h1("一、总览：拥塞控制的两个核心要素")
    bullet("要素1——端系统能观察到什么：如何检测拥塞（丢包、时延、显式标记 ECN、ACK 到达速率等）。")
    bullet("要素2——端系统可以改变什么：主要是发送速率/拥塞窗口；拥塞时降速，拥塞消失后再逐步加速。")
    bullet("慢启动只占 TCP 很小一部分；多数新型技术聚焦拥塞避免与快速恢复的改进。")
    bullet("经典基线：Tahoe（慢启动+拥塞避免+3 重复 ACK 判丢）→ Reno（+快速恢复，RFC 5681）。")
    bullet("Reno 思想：无丢包时慢增窗（SS 指数 / CA 线性）；超时→cwnd=1MSS 并慢启动；3-dupACK→快速恢复。")

    h2("1.1 本讲目录（算法地图）")
    for item in [
        "慢启动优化（初始窗口 IW）",
        "TCP NewReno、SACK",
        "TCP BIC → TCP CUBIC",
        "TCP Vegas、TCP Westwood",
        "TCP BBR",
        "DCTCP（数据中心）",
    ]:
        bullet(item)

    story.append(Spacer(1, 0.2 * cm))
    story.append(Image(figs["timeline"], width=16 * cm, height=6.2 * cm))
    note("图：课件总结中的算法演进时间线。")

    # ---- 2 ----
    h1("二、慢启动优化：初始拥塞窗口")
    bullet("优化目标：CWND 初始化，缩短“爬升到可用带宽”的时间。")
    bullet("Tahoe 建议：CWND = 1 MSS。")
    bullet("Linux 2.6（RFC 3390）：初始窗口与 MSS 相关（按报文大小分级提高）。")
    bullet("Linux 3.0（RFC 6928）：CWND = 10 MSS（Google 等推动，SIGCOMM CCR’10）。")
    bullet("记忆点：IW 从 1→约按 MSS 规则→10，是短流完成时间与突发之间的工程折中。")

    # ---- 3 ----
    h1("三、TCP NewReno：多丢包下的快速恢复")
    bullet("规范：RFC 6582（NewReno Modification to TCP’s Fast Recovery）。")
    bullet("问题背景：一次拥塞可能丢多个包；Reno 快速恢复对多丢包处理不足。")
    bullet("进入条件：收到 3 个重复 ACK → 进入 Fast Recovery，重传最老未确认段。")
    bullet("若仅丢一个包：新 ACK 会确认重传前全部数据 → 可退出快速恢复。")
    bullet("Partial ACK：新 ACK 只前进一部分，未确认重传前全部数据 → 推断仍有其他丢包。")
    bullet("NewReno 行为：收到 Partial ACK 后继续留在 Fast Recovery，重传下一未确认段，直到不再出现 Partial ACK。")
    bullet("局限：每个 RTT 通常只能判定并重传 1 个丢包。")
    bullet("课件例要点：ssthresh=6；进入恢复时 cwnd≈W/2+3；Partial ACK 时先减确认字节再可能 +1 MSS，从而决定还能发多少新数据（如可发 data[17] 不可发 data[18]）。")

    # ---- 4 ----
    h1("四、SACK：选择确认")
    bullet("目的：一次性向发送方通知多个丢包/空洞，加速恢复（RFC 6675 等）。")
    bullet("位置：TCP 首部 Option 字段；握手时通过 Option 协商是否支持 SACK。")
    bullet("格式：Kind=5，Length，随后若干 (Left Edge, Right Edge) 块。")
    bullet("语义：Left=已收不连续块首字节序号；Right=该块末字节序号+1（左闭右开）。")
    bullet("发送方结合累计 ACK 与 SACK 块，定位 ACK 与最大 SACK 之间的空洞并选择性重传。")
    bullet("容量：TCP Option 总长 ≤40 字节，序号各 4 字节 → 一个 ACK 段最多约 4 组 SACK 信息。")

    # ---- 5 ----
    h1("五、经典 Reno 在高 BDP 下的问题与 BIC")
    h2("5.1 Reno 线性探测的带宽浪费")
    bullet("核心问题：如何在探测满载窗口时更快接近可用带宽。")
    bullet("Reno 拥塞避免：每 RTT 约 +1 MSS；当带宽时延积 BDP 很大时，从 Wmax/2 爬回 Wmax 过慢。")
    bullet("阴影区=信道未满载时间；长肥管道（LFN）上尤为严重。")
    story.append(Image(figs["reno"], width=14 * cm, height=7.2 * cm))

    h2("5.2 TCP-BIC：把找 cwnd 看成二分搜索")
    bullet("论文：Binary Increase Congestion Control，INFOCOM’04；Linux 在 CUBIC 前的默认算法。")
    bullet("本质：众多算法都在“搜索合适 cwnd”；BIC 用二分思想加速搜索。")
    bullet("丢包时窗口为 W1 → 设 Wmax=W1（真实满载应在其下）。")
    bullet("乘性减到 W2 后成功收到重传 ACK → 设 Wmin=W2（真实值应在其上）。")
    bullet("ACK 驱动：每 RTT 无丢包则把窗口推向 (Wmin+Wmax)/2，并上调 Wmin，逼近 Wmax。")
    bullet("增量钳制：inc 限制在 [Smin, Smax]，再按 cwnd += inc*MSS/cwnd（每 ACK 更新）。")
    bullet("超过 Wmax 仍无丢包：采用与逼近路径对称的探测（先慢后快地找新的更大 Wmax）。")
    bullet("优点：比 Reno 线性快得多；缺点：RTT 短的流更快占满 → RTT 公平性差；延迟 ACK/ACK 丢失使实现复杂。")

    # ---- 6 ----
    h1("六、TCP CUBIC")
    bullet("论文：CUBIC: A New TCP-friendly High-speed TCP Variant（SIGOPS’08）。")
    bullet("部署：Linux 2.6.18+ 取代 BIC；也是 Windows 10 / macOS / Android 等默认算法之一。")
    bullet("核心：窗口增长主要取决于距上次丢包的时间 t，从而基本独立于 RTT → 改善 RTT 公平性。")
    bullet("形式：用三次函数拟合/连续化 BIC 曲线，故名 CUBIC。")
    bullet("两阶段：Steady State（凹函数逼近上次丢包时的 Wmax）；Max Probing（凸函数探测新满载）。")
    bullet("效果：多数时间 cwnd 停留在 Wmax 附近，带宽利用率高；C 越大，到达 Wmax 越快。")
    bullet("区间宽度由时间参数决定，不再依赖 ACK 时钟节奏。")
    story.append(Image(figs["bic_cubic"], width=16 * cm, height=6.6 * cm))

    # ---- 7 ----
    h1("七、基于时延/带宽估计：Vegas 与 Westwood")
    h2("7.1 TCP Vegas")
    bullet("论文：JSAC’95；用 RTT 引导拥塞避免，而非主要依赖丢包。")
    bullet("估实际吞吐；与期望吞吐差距不大则线性增窗，差距明显则线性减窗。")
    bullet("重传改进：若测得 RTT 已大于 Timeout，可提前重传。")
    bullet("未大规模替代 Reno/CUBIC，但在轻量级/研究场景仍受关注。")

    h2("7.2 TCP Westwood")
    bullet("论文：MOBICOM 2001；面向无线链路。")
    bullet("持续根据 ACK 到达速率做带宽估计；拥塞时用估计带宽设置 cwnd/ssthresh。")
    bullet("动机：无线随机丢包≠拥塞，直接减半可能过度降速。")

    # ---- 8 ----
    h1("八、TCP BBR")
    h2("8.1 瓶颈模型")
    bullet("BtlBw：瓶颈链路带宽，决定端到端最大投递率。")
    bullet("RTprop：端到端往返传播时延（管道时延）。")
    bullet("BDP = BtlBw × RTprop：管道装满时网络中的在途数据量。")
    bullet("数据量≈BDP 开始在瓶颈排队（RTT 变大）；≈BDP+BufferSize 开始丢包。")
    bullet("传统 loss-based TCP 往往把“缓冲打满到丢包”当作满载信号，目标接近 BDP+Buf。")
    bullet("BBR 目标：以 BDP 为最优工作点 → 同吞吐、更低时延、更小丢包风险。")
    story.append(Image(figs["bbr_pipe"], width=15 * cm, height=6.6 * cm))

    h2("8.2 测量困境与近似")
    bullet("Max BW 与 min RTT 不能同时测准：测满带宽要填满瓶颈（排队→RTT 大）；测最小 RTT 要队列空（cwnd 小）。")
    bullet("近似：用过去约 10s 的 min RTT 与 max delivery rate 分别近似 RTprop 与 BtlBw，估 BDP。")
    bullet("论文：BBR: Congestion-Based Congestion Control（2016）；Linux 4.9 已实现。")

    h2("8.3 状态机")
    bullet("STARTUP：类慢启动指数提速；若连续三次投递率几乎不增（≤约25%），认为达 BtlBw（可能已略超量）。")
    bullet("DRAIN：指数降速（STARTUP 逆过程），排空多发数据，直到 Inflight≤BDP。")
    bullet("PROBE_BW：稳态；某 RTT 提速探测 max BW，若 RTT 升则降速排空，随后约 6 个 RTT 用新估计带宽发送。")
    bullet("PROBE_RTT：约每 10s 且 RTT 未刷新则进入；约 200ms（约 2% 时间）将 cwnd 置 4，测 RTprop；之后快速提速补偿。")
    story.append(Image(figs["bbr_fsm"], width=15 * cm, height=9 * cm))

    h2("8.4 演进与争议")
    bullet("2016 V1；2017 ICNP 等指出对 loss-based 流的“霸凌”：探测占用缓冲、攫取带宽。")
    bullet("2019 V2：更温和探测、声称更友好；后续 IMC 等仍报告共存不公平。")
    bullet("现象：BBR 与 Reno/CUBIC 共享时，loss-based 退让后 BBR 继续占空出带宽。")

    # ---- 9 ----
    h1("九、DCTCP：数据中心 TCP")
    h2("9.1 数据中心流量与痛点")
    bullet("90%+ 流量基于 TCP；短流时延敏感（约 50KB–1MB），长流吞吐敏感（约 1MB–50MB）。")
    bullet("Partition/Aggregate：Aggregator 分任务，Workers 几乎同时回传 → 高突发。")
    bullet("另有大量微突发：时间 <1s、大小 <2KB。")
    bullet("Incast：短时间大量流汇聚交换机同一出口，缓冲满→丢包；高并发时小包也会触发。")
    bullet("Queue Buildup：长短流同端口，长流占缓冲 → 短流时延/丢包恶化。")
    bullet("Buffer Pressure：多端口共享缓冲，他端口长流也会挤占短流所需缓冲。")
    bullet("需求：容忍高突发 + 低时延 + 高吞吐 → 必须把队列维持在较低水平。")

    h2("9.2 DCTCP 机制")
    bullet("论文：SIGCOMM 2010；RFC 8257；Linux 3.18.11+。")
    bullet("精细减窗：cwnd ← cwnd × (1 − α/2)；α∈[0,1] 反映近期拥塞程度；传统 TCP 相当于 α≡1（猛砍）。")
    bullet("拥塞信号：ECN。交换机队列瞬时长度 >K 时标记报文。")
    bullet("接收端：ECN 标记出现或消失时立即 ACK，否则可 Delayed ACK。")
    bullet("发送端：每 RTT 依据标记比例更新 α 与窗口；改动很小（课件称约 30 行量级）+ 交换机配置 K。")
    bullet("效果：队列稳定在低水平（示意对比中 TCP 队列高且振荡）；利于突发、低时延、平滑吞吐。")
    story.append(Image(figs["dctcp_q"], width=14.5 * cm, height=7.2 * cm))

    # ---- 10 ----
    h1("十、算法对比速查（易混点）")
    data = [
        [p(styles, "算法", "CNSmall"), p(styles, "拥塞信号", "CNSmall"),
         p(styles, "窗口策略要点", "CNSmall"), p(styles, "典型场景/备注", "CNSmall")],
        [p(styles, "Reno", "CNSmall"), p(styles, "丢包/dupACK", "CNSmall"),
         p(styles, "CA 每RTT+1；快恢", "CNSmall"), p(styles, "高BDP利用率差", "CNSmall")],
        [p(styles, "NewReno", "CNSmall"), p(styles, "丢包+Partial ACK", "CNSmall"),
         p(styles, "多丢包仍留在快恢", "CNSmall"), p(styles, "每RTT约修1丢包", "CNSmall")],
        [p(styles, "SACK", "CNSmall"), p(styles, "选择确认空洞", "CNSmall"),
         p(styles, "精确重传", "CNSmall"), p(styles, "Option≤4块", "CNSmall")],
        [p(styles, "BIC", "CNSmall"), p(styles, "丢包", "CNSmall"),
         p(styles, "二分逼近Wmax", "CNSmall"), p(styles, "RTT公平性差", "CNSmall")],
        [p(styles, "CUBIC", "CNSmall"), p(styles, "丢包+时间t", "CNSmall"),
         p(styles, "三次函数、RTT无关", "CNSmall"), p(styles, "主流默认", "CNSmall")],
        [p(styles, "Vegas", "CNSmall"), p(styles, "RTT/吞吐差", "CNSmall"),
         p(styles, "线性增减", "CNSmall"), p(styles, "部署少", "CNSmall")],
        [p(styles, "Westwood", "CNSmall"), p(styles, "ACK速率估带宽", "CNSmall"),
         p(styles, "按带宽设阈", "CNSmall"), p(styles, "无线", "CNSmall")],
        [p(styles, "BBR", "CNSmall"), p(styles, "BtlBw+RTprop", "CNSmall"),
         p(styles, "工作在BDP", "CNSmall"), p(styles, "与loss-based公平争议", "CNSmall")],
        [p(styles, "DCTCP", "CNSmall"), p(styles, "ECN标记比例α", "CNSmall"),
         p(styles, "减窗(1-α/2)", "CNSmall"), p(styles, "数据中心", "CNSmall")],
    ]
    t = Table(data, colWidths=[2.2 * cm, 3.2 * cm, 4.5 * cm, 4.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("BACKGROUND", (0, 1), (-1, -1), C_SOFT),
        ("GRID", (0, 0), (-1, -1), 0.4, C_ACCENT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_SOFT, white]),
    ]))
    story.append(t)
    entry_count += 9  # table rows as entries

    h2("记忆口诀")
    bullet("NewReno 盯 Partial；SACK 报空洞；BIC 二分；CUBIC 看时间；Vegas 看时延；Westwood 估带宽；BBR 守 BDP；DCTCP 看 ECN 比例。")

    story.append(Spacer(1, 0.6 * cm))
    story.append(p(styles, f"【本清单整理条目约 {entry_count} 条（含对比表行）】", "CNSmall"))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return out, entry_count


# ===================== 测试题 =====================
def build_exam_pdf(styles, figs):
    out = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="新型拥塞控制-测试题含答案",
        author="计算机网络学习材料"
    )
    story = []
    story.append(Spacer(1, 1.2 * cm))
    story.append(p(styles, "计算机网络 · 测试题（含答案与详解）", "CNTitle"))
    story.append(p(styles, "第三讲（4）：新型拥塞控制", "CNTitle"))
    story.append(p(styles, "题型：单选 / 多选 / 判断 / 填空 / 简答 / 计算 / 画图 / 论述；含简单题与难题", "CNCoverSub"))
    story.append(Spacer(1, 0.4 * cm))
    story.append(p(styles, "建议：先独立作答再翻阅后半部分「答案与解析」。画图题请按要求作图。", "CNCenter"))
    story.append(PageBreak())

    # ---------- 题目部分 ----------
    story.append(p(styles, "第一部分　试　题", "CNH1"))
    story.append(hr())

    # 单选
    story.append(p(styles, "一、单项选择题（每题 2 分，共 10 题）", "CNH2"))
    mcqs = [
        ("下列关于拥塞控制“两个核心要素”的叙述，最准确的是：",
         ["A. 只关心路由器如何丢包", "B. 端系统观察什么 + 端系统改变什么",
          "C. 只关心慢启动阈值如何设置", "D. 只关心应用层发送多少数据"]),
        ("Linux 3.0（RFC 6928）将 TCP 初始拥塞窗口设为：",
         ["A. 1 MSS", "B. 2 MSS", "C. 4 MSS", "D. 10 MSS"]),
        ("TCP NewReno 相对 Reno 的关键改进是：",
         ["A. 取消慢启动", "B. 用三次函数增长窗口",
          "C. 用 Partial ACK 处理一次拥塞中的多个丢包并继续快速恢复", "D. 依赖 ECN 减窗"]),
        ("SACK 选项中，一个 ACK 段通常最多携带约几组 SACK 块信息？",
         ["A. 1", "B. 2", "C. 4", "D. 8"]),
        ("BIC 将寻找合适 cwnd 的过程类比为：",
         ["A. 随机游走", "B. 二分查找", "C. 最小生成树", "D. 令牌桶整形"]),
        ("CUBIC 相对 BIC 的核心改进动机不包括：",
         ["A. 降低对 RTT 的依赖以改善公平性", "B. 用三次函数连续化 BIC 曲线",
          "C. 彻底取消丢包作为拥塞信号", "D. 简化相对 BIC 的复杂实现因素"]),
        ("BBR 认为更优的工作点是：",
         ["A. BDP + 瓶颈缓冲", "B. 仅 BufferSize", "C. BDP", "D. 无限大窗口"]),
        ("BBR 的 PROBE_RTT 阶段典型做法是：",
         ["A. 把 cwnd 加倍", "B. 约 200ms 内将 cwnd 固定为约 4 个包以测最小 RTT",
          "C. 立即超时重传", "D. 关闭连接"]),
        ("DCTCP 减窗公式中 α 的含义最接近：",
         ["A. 固定为 1", "B. 反映近期 ECN 标记所体现的拥塞程度",
          "C. 等于 RTT（秒）", "D. 等于丢包个数"]),
        ("数据中心 Incast 的本质描述正确的是：",
         ["A. 路由环路", "B. 短时间大量流汇聚同一交换机端口导致缓冲溢出",
          "C. DNS 解析失败", "D. 仅由 UDP 引起"]),
    ]
    for i, (q, opts) in enumerate(mcqs, 1):
        story.append(p(styles, f"{i}. {q}", "CNQ"))
        for o in opts:
            story.append(p(styles, o, "CNOpt"))

    # 多选
    story.append(p(styles, "二、多项选择题（每题 3 分，共 4 题；少选/错选不得分）", "CNH2"))
    maqs = [
        ("下列属于本讲“新型/改进”方向的有：",
         ["A. NewReno / SACK", "B. BIC / CUBIC", "C. BBR", "D. DCTCP"]),
        ("CUBIC 的性质包括：",
         ["A. 窗口增长与距上次丢包时间相关", "B. 有助于改善 RTT 公平性",
          "C. 用三次函数刻画增长", "D. 必须依赖交换机 ECN"]),
        ("关于 BBR 测量，正确的有：",
         ["A. max BW 与 min RTT 难以同时精确测得", "B. 可用一段时间的 max delivery rate 近似 BtlBw",
          "C. STARTUP 后可能需要 DRAIN 排空", "D. BBR 从不进入探测状态"]),
        ("数据中心传输协议希望同时满足：",
         ["A. 容忍高突发", "B. 低时延", "C. 高吞吐", "D. 队列维持在较低水平"]),
    ]
    for i, (q, opts) in enumerate(maqs, 1):
        story.append(p(styles, f"{i}. {q}", "CNQ"))
        for o in opts:
            story.append(p(styles, o, "CNOpt"))

    # 判断
    story.append(p(styles, "三、判断题（每题 1 分，共 8 题；正确打√，错误打×）", "CNH2"))
    tfs = [
        "慢启动占据了现代 TCP 拥塞控制研究的绝大部分内容。",
        "Tahoe 在 3 个重复 ACK 时采用与 Reno 完全相同的快速恢复。",
        "NewReno 收到 Partial ACK 后应立即退出快速恢复。",
        "SACK 的 Left/Right Edge 表示已收到块的左闭右开区间。",
        "BIC 容易产生 RTT 不公平：短 RTT 流更快占满带宽。",
        "CUBIC 是 Linux 取代 BIC 后的默认算法，也被桌面/移动系统广泛使用。",
        "BBR 与基于丢包的算法共存时，可能出现不公平甚至被称“霸凌”。",
        "DCTCP 中传统 TCP 可理解为 α 总为 1 的极端情形。",
    ]
    for i, t in enumerate(tfs, 1):
        story.append(p(styles, f"{i}. {t}（　）", "CNQ"))

    # 填空
    story.append(p(styles, "四、填空题（每空 1 分，共 10 空）", "CNH2"))
    fills = [
        "1. BDP = ________ × ________。",
        "2. Reno 在高 BDP 下，从 Wmax/2 线性爬升导致________（填“带宽浪费/利用率不足”一类含义即可）。",
        "3. CUBIC 将 BIC 曲线用________函数拟合/连续化。",
        "4. Vegas 主要用________而不是丢包来影响拥塞窗口。",
        "5. Westwood 通过检测________的到达速率来估计带宽。",
        "6. BBR 的四个主要状态包括 STARTUP、DRAIN、________、________。",
        "7. DCTCP 在交换机队列长度超过________时进行 ECN 标记。",
        "8. TCP Option 总长度不超过________字节。",
    ]
    for t in fills:
        story.append(p(styles, t, "CNQ"))

    # 简答
    story.append(p(styles, "五、简答题（每题 6 分，共 4 题）", "CNH2"))
    shorts = [
        "简述 TCP NewReno 如何利用 Partial ACK 处理多丢包，并指出其相对 SACK 的主要局限。",
        "解释为何 CUBIC 比 BIC 具有更好的 RTT 公平性。",
        "说明为什么“最大带宽”和“最小 RTT”不能同时被准确测得，BBR 如何近似。",
        "分别用一句话说明 Incast、Queue Buildup、Buffer Pressure。",
    ]
    for i, t in enumerate(shorts, 1):
        story.append(p(styles, f"{i}. {t}", "CNQ"))
        story.append(Spacer(1, 1.6 * cm))

    # 计算
    story.append(p(styles, "六、计算题（共 2 题，12 分）", "CNH2"))
    story.append(p(styles, "1.（6 分）某链路 BtlBw=100Mbps，RTprop=40ms。求 BDP（比特与字节）。若瓶颈缓冲为 200KB，按课件模型，大约多少在途数据时开始丢包？", "CNQ"))
    story.append(Spacer(1, 1.2 * cm))
    story.append(p(styles, "2.（6 分）DCTCP：当前 cwnd=64 MSS，估计 α=0.25。按公式 cwnd←cwnd(1−α/2) 计算新窗口（MSS）。若 α=1（类传统 TCP 猛砍），新窗口又是多少？对比说明精细减窗的意义。", "CNQ"))
    story.append(Spacer(1, 1.2 * cm))

    # 画图
    story.append(p(styles, "七、画图题（共 4 题，24 分）", "CNH2"))
    story.append(p(styles, "1.（6 分）画出 TCP NewReno 在多丢包时的交互示意：标注重传、Partial ACK、继续快速恢复与退出条件；并简要对比 Reno。", "CNQ"))
    story.append(Spacer(1, 3.5 * cm))
    story.append(p(styles, "2.（6 分）画出 CUBIC 的 W(t) 曲线，标注 Wmax、t=K、凹/凸两阶段，并写明横轴含义（时间 t，非 RTT 计数）。", "CNQ"))
    story.append(Spacer(1, 3.5 * cm))
    story.append(p(styles, "3.（6 分）画出 BBR 状态机：STARTUP→DRAIN→PROBE_BW⇄PROBE_RTT，并在转移边上标注课件中的条件要点。", "CNQ"))
    story.append(Spacer(1, 3.5 * cm))
    story.append(p(styles, "4.（6 分）任选其一作图：① SACK 报告多个空洞；② DCTCP 三方协作；③ 数据中心 Incast。要求结构清楚、有文字标注。", "CNQ"))
    story.append(Spacer(1, 3.5 * cm))

    # 论述
    story.append(p(styles, "八、论述题（共 2 题，20 分）", "CNH2"))
    story.append(p(styles, "1.（10 分）从 Reno → BIC → CUBIC，论述高带宽时延积网络中窗口增长机制如何演进，并说明公平性如何被纳入设计目标。要求结构完整，结合课件概念。", "CNQ"))
    story.append(Spacer(1, 2.2 * cm))
    story.append(p(styles, "2.（10 分）比较 BBR 与 DCTCP：拥塞信号、控制目标、部署环境、与传统 TCP 的关系/争议。说明二者为何都试图避免“把缓冲打满才反应”。", "CNQ"))
    story.append(Spacer(1, 2.2 * cm))

    story.append(PageBreak())
    # ---------- 答案部分 ----------
    story.append(p(styles, "第二部分　答案与详细解析", "CNH1"))
    story.append(hr())

    story.append(p(styles, "一、单选答案", "CNH2"))
    mcq_ans = [
        ("B", "课件开篇：观察什么 + 改变什么；慢启动并非全部。"),
        ("D", "Linux 3.0 / RFC 6928：IW=10 MSS。"),
        ("C", "NewReno 针对快速恢复中多丢包与 Partial ACK。"),
        ("C", "Option≤40B，每块两个 4B 边 → 约最多 4 组。"),
        ("B", "BIC：Binary Increase，二分搜索合适 cwnd。"),
        ("C", "CUBIC 仍常以丢包更新 Wmax；改进点是时间函数与公平性，不是取消丢包信号。"),
        ("C", "BBR 目标工作点为 BDP，而非 BDP+Buf。"),
        ("B", "PROBE_RTT：约 200ms、cwnd≈4。"),
        ("B", "α 由 ECN 标记比例估计拥塞程度。"),
        ("B", "Incast=多对一短时汇聚导致缓冲溢出。"),
    ]
    for i, (a, exp) in enumerate(mcq_ans, 1):
        story.append(p(styles, f"{i}. 答案：{a}", "CNAns"))
        story.append(p(styles, f"解析：{exp}", "CNExplain"))

    story.append(p(styles, "二、多选答案", "CNH2"))
    maq_ans = [
        ("ABCD", "均为本讲目录中的改进算法/机制。"),
        ("ABC", "D 错：CUBIC 不依赖 ECN；DCTCP 才强调 ECN。"),
        ("ABC", "D 错：BBR 有 PROBE_BW / PROBE_RTT 等探测。"),
        ("ABCD", "课件明确三点需求，并指出需维持低队列。"),
    ]
    for i, (a, exp) in enumerate(maq_ans, 1):
        story.append(p(styles, f"{i}. 答案：{a}", "CNAns"))
        story.append(p(styles, f"解析：{exp}", "CNExplain"))

    story.append(p(styles, "三、判断题答案", "CNH2"))
    tf_ans = [
        ("×", "课件：慢启动只占很小部分，多数研究在拥塞避免与快速恢复。"),
        ("×", "快速恢复是 Reno 在 Tahoe 基础上增加的。"),
        ("×", "Partial ACK 时应继续留在快速恢复并重传下一丢包。"),
        ("√", "Right Edge = 最后字节序号 +1，左闭右开。"),
        ("√", "短 RTT 更快到达满载，RTT-fairness 问题。"),
        ("√", "Linux 2.6.18+ 及多系统默认。"),
        ("√", "ICNP/IMC 等讨论与 V2 争议。"),
        ("√", "传统 TCP 猛砍相当于 α=1。"),
    ]
    for i, (a, exp) in enumerate(tf_ans, 1):
        story.append(p(styles, f"{i}. {a}", "CNAns"))
        story.append(p(styles, f"解析：{exp}", "CNExplain"))

    story.append(p(styles, "四、填空题答案", "CNH2"))
    fill_ans = [
        "1. BtlBw；RTprop（瓶颈带宽 × 往返传播时延）",
        "2. 带宽浪费 / 信道未满载（阴影区）",
        "3. 三次（cubic）",
        "4. RTT（时延/吞吐差）",
        "5. ACK",
        "6. PROBE_BW；PROBE_RTT",
        "7. 阈值 K",
        "8. 40",
    ]
    for t in fill_ans:
        story.append(p(styles, t, "CNAns"))

    story.append(p(styles, "五、简答题参考答案", "CNH2"))
    story.append(p(styles, "1. 答案要点：", "CNAns"))
    story.append(p(styles, "3-dupACK 进入快恢并重传最老未确认段；若新 ACK 为 Partial ACK（未确认重传前全部数据），则推断还有丢包，继续快恢并重传下一未确认段，直到累计 ACK 覆盖重传前数据。局限：每 RTT 通常只能发现/重传约 1 个丢包；SACK 可一次报告多个空洞从而并行恢复。", "CNExplain"))
    story.append(p(styles, "2. 答案要点：", "CNAns"))
    story.append(p(styles, "BIC 窗口推进与 ACK/RTT 节奏强相关，短 RTT 流更新更频繁、更快占满。CUBIC 使 W 成为距上次丢包时间 t 的函数，增长基本独立于 RTT，从而在共享瓶颈上更公平。", "CNExplain"))
    story.append(p(styles, "3. 答案要点：", "CNAns"))
    story.append(p(styles, "测 max BW 需填满瓶颈→排队→RTT 变大；测 min RTT 需队列空→发送少。BBR 用过去约 10s 的 max delivery rate 与 min RTT 分别近似 BtlBw 与 RTprop，再得 BDP，并用状态机分时段探测。", "CNExplain"))
    story.append(p(styles, "4. 答案要点：", "CNAns"))
    story.append(p(styles, "Incast：多流短时汇聚单端口致缓冲溢出丢包。Queue Buildup：同端口长短流共存，长流占缓冲害短流。Buffer Pressure：多端口共享缓冲，他端口长流挤占短流缓冲。", "CNExplain"))

    story.append(p(styles, "六、计算题详解", "CNH2"))
    story.append(p(styles, "1. 详解：", "CNAns"))
    story.append(p(styles, "BDP = 100×10^6 bit/s × 0.040 s = 4×10^6 bit = 4 Mbit = 0.5 MB = 500 KB。"
                   "开始丢包约在 BDP + Buffer ≈ 500KB + 200KB = 700KB 在途数据（按课件：BDP 开始排队，BDP+Buf 开始丢包）。", "CNExplain"))
    story.append(p(styles, "2. 详解：", "CNAns"))
    story.append(p(styles, "α=0.25：新 cwnd = 64×(1−0.125)=64×0.875=56 MSS。"
                   "α=1：新 cwnd = 64×(1−0.5)=32 MSS。"
                   "意义：拥塞较轻时少减，避免吞吐骤降；ECN 提前提示，队列可维持更低更稳。", "CNExplain"))

    story.append(p(styles, "七、画图题参考图与说明", "CNH2"))
    story.append(p(styles, "1. NewReno Partial ACK 时序参考图：", "CNAns"))
    story.append(Image(figs["ans_newreno"], width=15.5 * cm, height=8.8 * cm))
    story.append(p(styles, "评分要点：标出多丢包、Partial ACK、继续快恢、退出条件、与 Reno 对比。", "CNExplain"))

    story.append(p(styles, "2. CUBIC 曲线参考图：", "CNAns"))
    story.append(Image(figs["ans_cubic"], width=14.5 * cm, height=8.0 * cm))
    story.append(p(styles, "评分要点：横轴为 t；标 Wmax 与 K；凹段逼近、凸段探测。", "CNExplain"))

    story.append(p(styles, "3. BBR 状态机参考图：", "CNAns"))
    story.append(Image(figs["ans_bbr"], width=15 * cm, height=9 * cm))
    story.append(p(styles, "评分要点：四状态齐全；转移条件（3次带宽停滞、Inflight≤BDP、10s、200ms）基本正确。", "CNExplain"))

    story.append(p(styles, "4. 选图参考（三选一即可，下列均给满分样例）：", "CNAns"))
    story.append(p(styles, "（1）SACK：", "CNExplain"))
    story.append(Image(figs["ans_sack"], width=15 * cm, height=6.8 * cm))
    story.append(p(styles, "（2）DCTCP 协作：", "CNExplain"))
    story.append(Image(figs["ans_dctcp"], width=15 * cm, height=8.0 * cm))
    story.append(p(styles, "（3）Incast：", "CNExplain"))
    story.append(Image(figs["ans_incast"], width=14.5 * cm, height=7.6 * cm))

    story.append(p(styles, "八、论述题评分要点", "CNH2"))
    story.append(p(styles, "1. Reno→BIC→CUBIC（建议结构）：", "CNAns"))
    story.append(p(styles, "（1）Reno：CA 线性 +1MSS/RTT，高 BDP 爬升慢、利用率低。"
                   "（2）BIC：将满载搜索视为二分，Wmin/Wmax + Smin/Smax，显著加快逼近，但 ACK/RTT 驱动导致短 RTT 不公平，实现受延迟 ACK 等影响。"
                   "（3）CUBIC：三次函数、W(t)，RTT 解耦，凹逼近+凸探测，多数时间贴近 Wmax；成为主流默认。"
                   "（4）总结：从“正确但慢”到“快速搜索”再到“快速且更公平”。评分看概念准确、逻辑层次、术语正确。", "CNExplain"))
    story.append(p(styles, "2. BBR vs DCTCP：", "CNAns"))
    story.append(p(styles, "（1）信号：BBR 估 BtlBw/RTprop；DCTCP 用 ECN 标记比例 α。"
                   "（2）目标：BBR 守 BDP；DCTCP 把队列压在 K 附近并精细减窗。"
                   "（3）环境：BBR 广域/通用路径；DCTCP 数据中心（需交换机 ECN/阈值）。"
                   "（4）与传统 TCP：二者都避免“缓冲打满才用丢包反应”；BBR 与 loss-based 共存有公平争议；DCTCP 改动小、队列更稳利突发与短流时延。"
                   "评分看对比维度是否全面、是否紧扣课件。", "CNExplain"))

    story.append(Spacer(1, 0.5 * cm))
    story.append(p(styles, "【题量统计】单选10 + 多选4 + 判断8 + 填空8题(10空) + 简答4 + 计算2 + 画图4 + 论述2 = 42 题（填空按题计8）。", "CNSmall"))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return out


def main():
    print("Generating figures...")
    figs = generate_all_figs()
    styles = make_styles()
    print("Building 知识清单.pdf ...")
    kn_path, n_entries = build_knowledge_pdf(styles, figs)
    print("Building 测试题_含答案.pdf ...")
    ex_path = build_exam_pdf(styles, figs)
    # stats file
    stats = os.path.join(OUT_DIR, "_stats.txt")
    with open(stats, "w", encoding="utf-8") as f:
        f.write(f"知识清单: {kn_path}\n")
        f.write(f"条目数: {n_entries}\n")
        f.write(f"测试题: {ex_path}\n")
        f.write("题量: 单选10, 多选4, 判断8, 填空8题(10空), 简答4, 计算2, 画图4, 论述2; 合计42题\n")
    print("DONE")
    print(f"知识清单条目: {n_entries}")
    print(f"输出: {kn_path}")
    print(f"输出: {ex_path}")


if __name__ == "__main__":
    main()
