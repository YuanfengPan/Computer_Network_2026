# -*- coding: utf-8 -*-
"""生成「可靠传输」知识清单.pdf 与 测试题_含答案.pdf"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, FancyArrow
import numpy as np

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white, Color
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\08_第三讲_可靠传输"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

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

font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.sans-serif"] = [font_manager.FontProperties(fname=FONT_PATH).get_name()]
plt.rcParams["axes.unicode_minus"] = False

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
        textColor=C_PRIMARY, spaceBefore=14, spaceAfter=6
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
    canvas.drawString(MARGIN, PAGE_H - 1.0 * cm, "计算机网络 · 第三讲 · 可靠传输")
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 1.0 * cm, "2026秋")
    canvas.line(MARGIN, 1.2 * cm, PAGE_W - MARGIN, 1.2 * cm)
    canvas.drawCentredString(PAGE_W / 2, 0.7 * cm, f"— {doc.page} —")
    canvas.restoreState()


def p(styles, text, style="CNBody"):
    return Paragraph(text.replace("\n", "<br/>"), styles[style])


def hr():
    return HRFlowable(width="100%", thickness=0.8, color=C_LIGHT, spaceBefore=4, spaceAfter=6)


# ===================== 图 =====================
def fig_channel_problems():
    path = os.path.join(FIG_DIR, "channel_problems.png")
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.8))
    titles = ["比特翻转（损坏）", "丢包（过载）", "乱序（多路径）"]
    for ax, title in zip(axes, titles):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.set_title(title, fontsize=11)
        ax.axis("off")
        ax.add_patch(FancyBboxPatch((0.3, 2.2), 2.2, 1.6, boxstyle="round,pad=0.05",
                                    facecolor="#d4e6f1", edgecolor="#1a5276"))
        ax.text(1.4, 3.0, "源", ha="center", va="center", fontsize=10)
        ax.add_patch(FancyBboxPatch((7.5, 2.2), 2.2, 1.6, boxstyle="round,pad=0.05",
                                    facecolor="#d5f5e3", edgecolor="#196f3d"))
        ax.text(8.6, 3.0, "目的", ha="center", va="center", fontsize=10)
        ax.annotate("", xy=(7.4, 3.0), xytext=(2.6, 3.0),
                    arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.5))
        ax.text(5, 4.6, "不可靠信道", ha="center", fontsize=9, color="#566573")
    axes[0].text(5, 3.6, "001010→001110", ha="center", fontsize=8, color="#922b21")
    axes[1].text(5, 3.6, "X 丢失", ha="center", fontsize=9, color="#922b21")
    axes[2].text(4.2, 3.8, "3", fontsize=8)
    axes[2].text(5.0, 2.2, "1", fontsize=8)
    axes[2].text(5.8, 3.8, "2", fontsize=8)
    fig.suptitle("不可靠信道的三类问题", fontsize=12, color="#1a5276", y=1.02)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_rdt_api():
    path = os.path.join(FIG_DIR, "rdt_api.png")
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    boxes = [
        (0.5, 3.5, 2.8, 1.8, "上层\n(应用)", "#fdebd0"),
        (4.0, 3.5, 3.5, 1.8, "可靠传输协议\n(发送方)", "#d4e6f1"),
        (8.5, 3.5, 3.0, 1.8, "不可靠信道", "#f5b7b1"),
        (4.0, 0.6, 3.5, 1.8, "可靠传输协议\n(接收方)", "#d5f5e3"),
        (0.5, 0.6, 2.8, 1.8, "上层\n(应用)", "#fdebd0"),
    ]
    for x, y, w, h, t, c in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                    facecolor=c, edgecolor="#1a5276", lw=1.2))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
    ax.annotate("rdt_send()", xy=(4.0, 4.8), xytext=(3.3, 5.5),
                arrowprops=dict(arrowstyle="->", color="#1a5276"), fontsize=8, color="#1a5276")
    ax.annotate("udt_send()", xy=(8.5, 4.5), xytext=(7.6, 5.4),
                arrowprops=dict(arrowstyle="->", color="#922b21"), fontsize=8, color="#922b21")
    ax.annotate("rdt_rcv()", xy=(7.5, 2.0), xytext=(9.5, 2.8),
                arrowprops=dict(arrowstyle="->", color="#922b21"), fontsize=8, color="#922b21")
    ax.annotate("deliver_data()", xy=(3.3, 1.5), xytext=(3.6, 2.7),
                arrowprops=dict(arrowstyle="->", color="#196f3d"), fontsize=8, color="#196f3d")
    ax.set_title("可靠传输形式化接口", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_rdt10_fsm():
    path = os.path.join(FIG_DIR, "rdt10_fsm.png")
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 2.6))
    for ax, title, state, event, action in [
        (axes[0], "发送方 rdt1.0", "Wait for call\nfrom above", "rdt_send(data)",
         "make_pkt + udt_send"),
        (axes[1], "接收方 rdt1.0", "Wait for call\nfrom below", "rdt_rcv(packet)",
         "extract + deliver_data"),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        ax.set_title(title, fontsize=11)
        ax.add_patch(Circle((5, 3), 1.6, facecolor="#d4e6f1", edgecolor="#1a5276", lw=1.5))
        ax.text(5, 3, state, ha="center", va="center", fontsize=8)
        ax.annotate("", xy=(6.4, 3.8), xytext=(8.5, 5.0),
                    arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.4",
                                    color="#922b21", lw=1.3))
        ax.text(8.2, 5.2, f"{event}\n/{action}", fontsize=7, ha="center", color="#922b21")
    fig.suptitle("乌托邦协议 rdt 1.0 状态机（单状态）", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_stop_wait():
    path = os.path.join(FIG_DIR, "stop_wait.png")
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ax.plot([2, 2], [0.5, 11.5], color="#1a5276", lw=1.5)
    ax.plot([8, 8], [0.5, 11.5], color="#196f3d", lw=1.5)
    ax.text(2, 11.8, "发送方", ha="center", fontsize=11, color="#1a5276")
    ax.text(8, 11.8, "接收方", ha="center", fontsize=11, color="#196f3d")
    # data ok
    ax.annotate("", xy=(8, 10.5), xytext=(2, 11.0),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.4))
    ax.text(5, 11.05, "数据帧", ha="center", fontsize=8)
    ax.annotate("", xy=(2, 9.2), xytext=(8, 9.7),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.4))
    ax.text(5, 9.75, "哑帧 ACK", ha="center", fontsize=8, color="#196f3d")
    ax.text(1.5, 10.0, "等待", fontsize=8, color="#922b21", rotation=90)
    # error + NAK
    ax.annotate("", xy=(8, 7.5), xytext=(2, 8.0),
                arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.4, ls="--"))
    ax.text(5, 8.05, "数据帧(出错)", ha="center", fontsize=8, color="#922b21")
    ax.annotate("", xy=(2, 6.2), xytext=(8, 6.7),
                arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.4))
    ax.text(5, 6.75, "哑帧 NAK", ha="center", fontsize=8, color="#922b21")
    ax.annotate("", xy=(8, 5.0), xytext=(2, 5.5),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.4))
    ax.text(5, 5.55, "重传数据帧", ha="center", fontsize=8)
    ax.annotate("", xy=(2, 3.7), xytext=(8, 4.2),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.4))
    ax.text(5, 4.25, "ACK", ha="center", fontsize=8, color="#196f3d")
    ax.set_title("停等式协议 (rdt 2.0) 时序示意", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_rdt30_timeout():
    path = os.path.join(FIG_DIR, "rdt30_timeout.png")
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.2))
    for ax, title, loss_y in [
        (axes[0], "(a) ACK 丢失 → 超时重传", 7.0),
        (axes[1], "(b) 过长延时 → 过早超时", 7.0),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 11)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        ax.plot([1.5, 1.5], [0.5, 10.5], color="#1a5276", lw=1.3)
        ax.plot([8.5, 8.5], [0.5, 10.5], color="#196f3d", lw=1.3)
        ax.text(1.5, 10.7, "A", ha="center", fontsize=10, color="#1a5276")
        ax.text(8.5, 10.7, "B", ha="center", fontsize=10, color="#196f3d")
        ax.annotate("", xy=(8.5, 9.2), xytext=(1.5, 9.8),
                    arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.2))
        ax.text(5, 9.7, "A1", ha="center", fontsize=8)
        ax.text(0.6, 9.0, "启动\n计时器", fontsize=7, color="#922b21")
        if "ACK" in title:
            ax.annotate("", xy=(3.5, 7.5), xytext=(8.5, 8.2),
                        arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.2))
            ax.plot(3.5, 7.5, "x", color="#922b21", markersize=12, markeredgewidth=2)
            ax.text(5.5, 8.1, "ACK 丢失", ha="center", fontsize=8, color="#922b21")
        else:
            ax.annotate("", xy=(1.5, 3.5), xytext=(8.5, 8.2),
                        arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0, ls=":"))
            ax.text(6.2, 6.5, "ACK 延迟", ha="center", fontsize=8, color="#922b21")
        ax.annotate("", xy=(8.5, 5.5), xytext=(1.5, 6.2),
                    arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.3))
        ax.text(5, 6.1, "超时重传 A1", ha="center", fontsize=8, color="#922b21")
        ax.text(8.9, 5.2, "判重", fontsize=8, color="#196f3d")
    fig.suptitle("rdt 3.0：超时重传导致重复数据 → 靠序号判重", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_utilization():
    path = os.path.join(FIG_DIR, "utilization.png")
    fig, ax = plt.subplots(figsize=(7.8, 3.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.plot([1, 1], [1, 6], color="#1a5276", lw=1.5)
    ax.plot([11, 11], [1, 6], color="#196f3d", lw=1.5)
    ax.text(1, 6.3, "发送方", ha="center", fontsize=10)
    ax.text(11, 6.3, "接收方", ha="center", fontsize=10)
    # transmit
    ax.add_patch(Rectangle((1, 5.0), 1.5, 0.5, facecolor="#2874a6", edgecolor="#1a5276"))
    ax.text(1.75, 5.25, "F/R", ha="center", va="center", fontsize=8, color="white")
    ax.annotate("", xy=(11, 4.2), xytext=(2.5, 5.0),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.2))
    ax.text(6.5, 4.9, "传播 I", ha="center", fontsize=8)
    ax.annotate("", xy=(1, 2.8), xytext=(11, 3.6),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.2))
    ax.text(6, 3.5, "ACK", ha="center", fontsize=8, color="#196f3d")
    ax.annotate("", xy=(11.5, 5.25), xytext=(11.5, 2.8),
                arrowprops=dict(arrowstyle="<->", color="#922b21", lw=1.2))
    ax.text(11.7, 4.0, "RTT=2I", fontsize=8, color="#922b21", rotation=90, va="center")
    ax.text(6, 1.5, "利用率 U = F / (F + R·RTT)    忙时 F/R，空闲约 RTT",
            ha="center", fontsize=10, color="#1a5276",
            bbox=dict(boxstyle="round", facecolor="#d4e6f1", edgecolor="#1a5276"))
    ax.set_title("停等式协议信道利用率", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_pipeline():
    path = os.path.join(FIG_DIR, "pipeline.png")
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.plot([1.5, 1.5], [0.8, 7.2], color="#1a5276", lw=1.4)
    ax.plot([10.5, 10.5], [0.8, 7.2], color="#196f3d", lw=1.4)
    ax.text(1.5, 7.5, "发送方", ha="center", fontsize=10)
    ax.text(10.5, 7.5, "接收方", ha="center", fontsize=10)
    colors = ["#2874a6", "#1abc9c", "#8e44ad"]
    for i, c in enumerate(colors):
        y = 6.2 - i * 0.9
        ax.add_patch(Rectangle((1.5, y), 1.2, 0.45, facecolor=c, edgecolor="#1a5276"))
        ax.text(2.1, y + 0.22, f"pkt{i}", ha="center", va="center", fontsize=7, color="white")
        ax.annotate("", xy=(10.5, y - 0.8), xytext=(2.7, y),
                    arrowprops=dict(arrowstyle="->", color=c, lw=1.2))
        ax.annotate("", xy=(1.5, y - 2.0 - i * 0.15), xytext=(10.5, y - 1.0),
                    arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0, alpha=0.7))
    ax.text(6, 1.2, "3-数据包流水线利用率约为停等的 3 倍（理想无差错）",
            ha="center", fontsize=9, color="#1a5276")
    ax.set_title("流水线传输：允许多个未确认数据包在途", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_sliding_window():
    path = os.path.join(FIG_DIR, "sliding_window.png")
    fig, axes = plt.subplots(2, 1, figsize=(9.0, 3.8), gridspec_kw={"hspace": 0.55})
    for ax, title, sent, win, ack in [
        (axes[0], "发送窗口（大小 N=7）", [0, 1], list(range(2, 9)), None),
        (axes[1], "接收窗口（大小 N=7）", [0, 1], list(range(2, 9)), 1),
    ]:
        ax.set_xlim(-0.5, 16)
        ax.set_ylim(0, 3)
        ax.axis("off")
        ax.set_title(title, fontsize=11, loc="left", color="#1a5276")
        seqs = list(range(0, 8)) + list(range(0, 8))
        for i, s in enumerate(seqs[:15]):
            x = i
            if i < 2:
                facecolor = "#a9cce3"
                label = "已发/已收"
            elif i < 9:
                facecolor = "#f9e79f"
                label = "窗口内"
            else:
                facecolor = "#e5e8e8"
                label = "窗外"
            ax.add_patch(Rectangle((x, 0.8), 0.9, 1.2, facecolor=facecolor,
                                   edgecolor="#1a5276", lw=1))
            ax.text(x + 0.45, 1.4, str(s), ha="center", va="center", fontsize=9)
        ax.text(0.5, 0.3, "已发送/已接收", fontsize=8, color="#2874a6")
        ax.text(4.5, 0.3, "窗口内可发/可收", fontsize=8, color="#b7950b")
        ax.text(11, 0.3, "窗外不可用", fontsize=8, color="#7f8c8d")
        ax.annotate("收到确认后上限前移 → 窗口滑动", xy=(9, 2.3), xytext=(9, 2.7),
                    fontsize=8, color="#922b21", ha="center")
    fig.suptitle("滑动窗口机制：限制未确认报文数并循环复用序号", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_gbn_timeline():
    path = os.path.join(FIG_DIR, "gbn_timeline.png")
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 16)
    ax.axis("off")
    ax.plot([2, 2], [0.5, 15.2], color="#1a5276", lw=1.4)
    ax.plot([9, 9], [0.5, 15.2], color="#196f3d", lw=1.4)
    ax.text(2, 15.5, "发送方 (N=4)", ha="center", fontsize=10, color="#1a5276")
    ax.text(9, 15.5, "接收方", ha="center", fontsize=10, color="#196f3d")
    # send 0..3
    for i in range(4):
        y = 14.5 - i * 0.7
        ax.annotate("", xy=(9, y - 0.5), xytext=(2, y),
                    arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.1))
        ax.text(5.5, y - 0.1, f"pkt{i}", ha="center", fontsize=7)
    ax.text(9.3, 13.8, "ack0", fontsize=7, color="#196f3d")
    ax.text(9.3, 13.1, "ack1", fontsize=7, color="#196f3d")
    ax.annotate("", xy=(2, 12.0), xytext=(9, 13.5),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0))
    ax.annotate("", xy=(2, 11.3), xytext=(9, 12.8),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0))
    # pkt2 lost
    ax.annotate("", xy=(5.5, 10.5), xytext=(2, 11.0),
                arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.2, ls="--"))
    ax.plot(5.5, 10.5, "x", color="#922b21", markersize=10, markeredgewidth=2)
    ax.text(5.5, 10.8, "pkt2 丢失", ha="center", fontsize=8, color="#922b21")
    ax.annotate("", xy=(9, 9.5), xytext=(2, 10.2),
                arrowprops=dict(arrowstyle="->", color="#7f8c8d", lw=1.0))
    ax.text(5.5, 10.0, "pkt3", ha="center", fontsize=7, color="#7f8c8d")
    ax.text(9.3, 9.2, "忽略, 重发 ack1", fontsize=7, color="#922b21")
    ax.annotate("", xy=(2, 8.2), xytext=(9, 9.0),
                arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.0))
    ax.text(1.2, 7.5, "超时\n回退N", fontsize=8, color="#922b21", ha="center")
    for i, n in enumerate([2, 3, 4, 5]):
        y = 7.0 - i * 0.7
        ax.annotate("", xy=(9, y - 0.4), xytext=(2, y),
                    arrowprops=dict(arrowstyle="->", color="#8e44ad", lw=1.2))
        ax.text(5.5, y - 0.05, f"重传/发送 pkt{n}", ha="center", fontsize=7, color="#8e44ad")
    ax.text(5.5, 1.2, "接收方不缓存乱序包；超时重传全部未确认包",
            ha="center", fontsize=9, color="#1a5276",
            bbox=dict(boxstyle="round", facecolor="#fdebd0", edgecolor="#922b21"))
    ax.set_title("GBN 示例：pkt2 丢失后回退重传", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_sr_timeline():
    path = os.path.join(FIG_DIR, "sr_timeline.png")
    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 16)
    ax.axis("off")
    ax.plot([2, 2], [0.5, 15.2], color="#1a5276", lw=1.4)
    ax.plot([9, 9], [0.5, 15.2], color="#196f3d", lw=1.4)
    ax.text(2, 15.5, "发送方 (N=4)", ha="center", fontsize=10, color="#1a5276")
    ax.text(9, 15.5, "接收方", ha="center", fontsize=10, color="#196f3d")
    for i in range(4):
        y = 14.5 - i * 0.7
        ax.annotate("", xy=(9, y - 0.5), xytext=(2, y),
                    arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.1))
        ax.text(5.5, y - 0.1, f"pkt{i}", ha="center", fontsize=7)
    ax.annotate("", xy=(2, 12.0), xytext=(9, 13.5),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0))
    ax.annotate("", xy=(2, 11.3), xytext=(9, 12.8),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0))
    ax.text(9.3, 13.8, "ack0", fontsize=7, color="#196f3d")
    ax.text(9.3, 13.1, "ack1", fontsize=7, color="#196f3d")
    ax.annotate("", xy=(5.5, 10.5), xytext=(2, 11.0),
                arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.2, ls="--"))
    ax.plot(5.5, 10.5, "x", color="#922b21", markersize=10, markeredgewidth=2)
    ax.text(5.5, 10.8, "pkt2 丢失", ha="center", fontsize=8, color="#922b21")
    ax.annotate("", xy=(9, 9.6), xytext=(2, 10.2),
                arrowprops=dict(arrowstyle="->", color="#7f8c8d", lw=1.0))
    ax.text(5.5, 10.0, "pkt3", ha="center", fontsize=7)
    ax.text(9.3, 9.3, "缓存 pkt3, ack3", fontsize=7, color="#196f3d")
    ax.annotate("", xy=(2, 8.5), xytext=(9, 9.2),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.0))
    ax.text(1.2, 7.6, "仅重传\npkt2", fontsize=8, color="#922b21", ha="center")
    ax.annotate("", xy=(9, 7.0), xytext=(2, 7.6),
                arrowprops=dict(arrowstyle="->", color="#8e44ad", lw=1.3))
    ax.text(5.5, 7.55, "重传 pkt2", ha="center", fontsize=8, color="#8e44ad")
    ax.text(9.3, 6.5, "交付 2,3,4,5\nack2", fontsize=7, color="#196f3d")
    ax.text(5.5, 1.3, "SR：逐包确认与缓存；超时只重传缺失包",
            ha="center", fontsize=9, color="#1a5276",
            bbox=dict(boxstyle="round", facecolor="#d5f5e3", edgecolor="#196f3d"))
    ax.set_title("SR 示例：pkt2 丢失后选择重传", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_gbn_sr_compare():
    path = os.path.join(FIG_DIR, "gbn_sr_compare.png")
    fig, ax = plt.subplots(figsize=(8.8, 3.2))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.add_patch(FancyBboxPatch((0.3, 0.5), 4.3, 5, boxstyle="round,pad=0.08",
                                facecolor="#fdebd0", edgecolor="#922b21", lw=1.5))
    ax.add_patch(FancyBboxPatch((5.4, 0.5), 4.3, 5, boxstyle="round,pad=0.08",
                                facecolor="#d5f5e3", edgecolor="#196f3d", lw=1.5))
    ax.text(2.45, 5.0, "GBN 回退N", ha="center", fontsize=12, color="#922b21", weight="bold")
    ax.text(7.55, 5.0, "SR 选择重传", ha="center", fontsize=12, color="#196f3d", weight="bold")
    gbn = "• 1个计时器(最早未确认)\n• 超时重传全部未确认\n• 累积确认\n• 接收方不缓存乱序\n• 减轻接收端负担\n• 信道/发送端负担大"
    sr = "• 每包独立计时器\n• 超时只重传该包\n• 独立确认\n• 接收方缓存乱序\n• 减少重传\n• 窗口≤序号空间一半"
    ax.text(0.55, 2.5, gbn, fontsize=9, va="center", family="sans-serif")
    ax.text(5.65, 2.5, sr, fontsize=9, va="center", family="sans-serif")
    ax.set_title("GBN 与 SR 对比要点", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_tcp_seq_ack():
    path = os.path.join(FIG_DIR, "tcp_seq_ack.png")
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.plot([2, 2], [1, 7], color="#1a5276", lw=1.4)
    ax.plot([8, 8], [1, 7], color="#196f3d", lw=1.4)
    ax.text(2, 7.3, "主机 A", ha="center", fontsize=10)
    ax.text(8, 7.3, "主机 B", ha="center", fontsize=10)
    ax.annotate("", xy=(8, 5.8), xytext=(2, 6.5),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.3))
    ax.text(5, 6.4, "Seq=42, ACK=79, data='C'", ha="center", fontsize=8)
    ax.annotate("", xy=(2, 4.0), xytext=(8, 5.0),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.3))
    ax.text(5, 4.8, "Seq=79, ACK=43, data='C'", ha="center", fontsize=8)
    ax.annotate("", xy=(8, 2.2), xytext=(2, 3.0),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.3))
    ax.text(5, 2.9, "Seq=43, ACK=80（纯确认）", ha="center", fontsize=8)
    ax.set_title("TCP 字节序号与确认序号示例", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_fast_retransmit():
    path = os.path.join(FIG_DIR, "fast_retransmit.png")
    fig, ax = plt.subplots(figsize=(8.0, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ax.plot([2, 2], [0.8, 11.2], color="#1a5276", lw=1.4)
    ax.plot([8, 8], [0.8, 11.2], color="#196f3d", lw=1.4)
    ax.text(2, 11.5, "Host A", ha="center", fontsize=10)
    ax.text(8, 11.5, "Host B", ha="center", fontsize=10)
    ax.annotate("", xy=(8, 9.8), xytext=(2, 10.5),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.2))
    ax.text(5, 10.4, "Seq=92, 8B", ha="center", fontsize=8)
    ax.annotate("", xy=(2, 8.5), xytext=(8, 9.2),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.1))
    ax.text(5, 9.1, "ACK=100", ha="center", fontsize=8)
    ax.annotate("", xy=(4.5, 7.8), xytext=(2, 8.3),
                arrowprops=dict(arrowstyle="->", color="#922b21", lw=1.2, ls="--"))
    ax.plot(4.5, 7.8, "x", color="#922b21", markersize=10, markeredgewidth=2)
    ax.text(5.5, 8.0, "Seq=100 丢失", fontsize=8, color="#922b21")
    for i, y in enumerate([7.0, 6.0, 5.0]):
        ax.annotate("", xy=(2, y - 0.5), xytext=(8, y + 0.2),
                    arrowprops=dict(arrowstyle="->", color="#e67e22", lw=1.1))
        ax.text(5, y + 0.05, f"重复 ACK=100 ({i+1})", ha="center", fontsize=7, color="#e67e22")
    ax.annotate("", xy=(8, 3.2), xytext=(2, 4.0),
                arrowprops=dict(arrowstyle="->", color="#8e44ad", lw=1.4))
    ax.text(5, 3.9, "快速重传 Seq=100", ha="center", fontsize=8, color="#8e44ad")
    ax.text(5, 1.5, "3 次重复 ACK → 定时器到期前立即重发",
            ha="center", fontsize=9, color="#1a5276",
            bbox=dict(boxstyle="round", facecolor="#f5b7b1", edgecolor="#922b21"))
    ax.set_title("TCP 快速重传", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_rdt22_fsm_ans():
    """答案用：rdt2.2 发送方简化状态机"""
    path = os.path.join(FIG_DIR, "ans_rdt22_fsm.png")
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    states = [
        (2.5, 6.0, "Wait call 0"),
        (9.0, 6.0, "Wait ACK 0"),
        (9.0, 2.0, "Wait call 1"),
        (2.5, 2.0, "Wait ACK 1"),
    ]
    for x, y, t in states:
        ax.add_patch(FancyBboxPatch((x - 1.3, y - 0.7), 2.6, 1.4, boxstyle="round,pad=0.05",
                                    facecolor="#d4e6f1", edgecolor="#1a5276", lw=1.5))
        ax.text(x, y, t, ha="center", va="center", fontsize=9)
    # transitions
    ax.annotate("rdt_send / make_pkt(0)\nudt_send", xy=(7.6, 6.2), xytext=(3.9, 6.5),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.2), fontsize=7)
    ax.annotate("ACK0 正确\n/ stop wait", xy=(9.0, 3.0), xytext=(9.8, 5.0),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.2), fontsize=7)
    ax.annotate("rdt_send / make_pkt(1)\nudt_send", xy=(3.9, 2.0), xytext=(7.6, 1.7),
                arrowprops=dict(arrowstyle="->", color="#1a5276", lw=1.2), fontsize=7)
    ax.annotate("ACK1 正确", xy=(2.5, 5.0), xytext=(1.5, 3.0),
                arrowprops=dict(arrowstyle="->", color="#196f3d", lw=1.2), fontsize=7)
    ax.annotate("corrupt 或 ACK1\n/ 重传 pkt0", xy=(10.5, 6.8), xytext=(10.5, 7.4),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.8",
                                color="#922b21", lw=1.2), fontsize=7, ha="center")
    ax.annotate("corrupt 或 ACK0\n/ 重传 pkt1", xy=(1.0, 1.2), xytext=(1.0, 0.5),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.8",
                                color="#922b21", lw=1.2), fontsize=7, ha="center")
    ax.set_title("答案图：rdt 2.2 发送方状态机（无 NAK，ACK 带序号）", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_ans_gbn_window():
    path = os.path.join(FIG_DIR, "ans_gbn_window.png")
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    # window bars
    def draw_win(y, base, filled, title):
        ax.text(0.3, y + 0.9, title, fontsize=9, color="#1a5276")
        for i in range(9):
            x = 1.5 + i * 1.0
            if base <= i < base + 4:
                if i in filled:
                    c = "#f5b041"
                else:
                    c = "#f9e79f"
            elif i < base:
                c = "#a9cce3"
            else:
                c = "#e5e8e8"
            ax.add_patch(Rectangle((x, y), 0.9, 0.9, facecolor=c, edgecolor="#1a5276"))
            ax.text(x + 0.45, y + 0.45, str(i), ha="center", va="center", fontsize=8)
    draw_win(8.0, 0, [0, 1, 2, 3], "初始：已发 0-3")
    draw_win(6.2, 2, [2, 3], "收 ack1 后：base=2")
    draw_win(4.4, 2, [2, 3, 4, 5], "超时前又发 4,5？GBN 例中超时回退")
    draw_win(2.6, 2, [2, 3, 4, 5], "超时：重传 2,3,4,5")
    ax.text(6, 1.2, "N=4；接收方期望 seq=2 时忽略乱序并重复 ack1",
            ha="center", fontsize=9, color="#922b21")
    ax.set_title("答案图：GBN 滑动窗口随 ACK/超时变化", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_ans_sr_seq_half():
    path = os.path.join(FIG_DIR, "ans_sr_seq_half.png")
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.8))
    for ax, title, note in [
        (axes[0], "(a) 正常：新 pkt0", "接收窗口已滑到新的 0"),
        (axes[1], "(b) ACK全丢+重传旧pkt0", "易被误判为新数据"),
    ]:
        ax.set_xlim(-0.5, 7)
        ax.set_ylim(0, 5)
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        for i, s in enumerate([0, 1, 2, 3, 0, 1, 2]):
            c = "#f9e79f" if i < 3 else ("#f5b7b1" if i == 4 else "#e5e8e8")
            ax.add_patch(Rectangle((i, 2.2), 0.85, 1.0, facecolor=c, edgecolor="#1a5276"))
            ax.text(i + 0.42, 2.7, str(s), ha="center", va="center", fontsize=9)
        ax.text(3.5, 1.2, note, ha="center", fontsize=8, color="#922b21")
        ax.text(3.5, 0.4, "seq∈{0,1,2,3}, 窗口=3 不安全", ha="center", fontsize=8)
    fig.suptitle("答案图：SR 窗口不得超过序号空间一半", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_tcp_hybrid():
    path = os.path.join(FIG_DIR, "tcp_hybrid.png")
    fig, ax = plt.subplots(figsize=(8.5, 3.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((3.2, 4.0), 3.6, 1.4, boxstyle="round,pad=0.05",
                                facecolor="#d4e6f1", edgecolor="#1a5276", lw=1.5))
    ax.text(5, 4.7, "TCP 可靠传输\n（GBN+SR 混合）", ha="center", va="center", fontsize=10)
    items = [
        (0.5, 1.5, "像 GBN：\n单计时器\n累积确认\n重复ACK", "#fdebd0"),
        (3.5, 1.5, "像 SR：\n缓存失序\n超时只重传\n最早未确认段", "#d5f5e3"),
        (6.5, 1.5, "TCP 增强：\n快速重传\nRTT估计/Karn\n延迟确认", "#f5b7b1"),
    ]
    for x, y, t, c in items:
        ax.add_patch(FancyBboxPatch((x, y), 2.8, 2.0, boxstyle="round,pad=0.05",
                                    facecolor=c, edgecolor="#1a5276", lw=1.2))
        ax.text(x + 1.4, y + 1.0, t, ha="center", va="center", fontsize=8)
        ax.annotate("", xy=(x + 1.4, 4.0), xytext=(x + 1.4, 3.5),
                    arrowprops=dict(arrowstyle="->", color="#1a5276"))
    ax.set_title("TCP：结合 GBN 与 SR 的优点", fontsize=12, color="#1a5276")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def generate_all_figs():
    figs = {
        "channel": fig_channel_problems(),
        "api": fig_rdt_api(),
        "rdt10": fig_rdt10_fsm(),
        "stopwait": fig_stop_wait(),
        "rdt30": fig_rdt30_timeout(),
        "util": fig_utilization(),
        "pipe": fig_pipeline(),
        "swin": fig_sliding_window(),
        "gbn": fig_gbn_timeline(),
        "sr": fig_sr_timeline(),
        "cmp": fig_gbn_sr_compare(),
        "tcpseq": fig_tcp_seq_ack(),
        "fast": fig_fast_retransmit(),
        "ans_fsm": fig_rdt22_fsm_ans(),
        "ans_gbn": fig_ans_gbn_window(),
        "ans_sr": fig_ans_sr_seq_half(),
        "hybrid": fig_tcp_hybrid(),
    }
    return figs


# ===================== 知识清单 =====================
def build_knowledge_pdf(styles, figs):
    out = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="可靠传输-知识清单", author="计算机网络学习材料"
    )
    story = []
    entry = [0]

    def bullet(text):
        entry[0] += 1
        story.append(p(styles, f"• {text}", "CNBullet"))

    def h1(t):
        story.append(p(styles, t, "CNH1"))
        story.append(hr())

    def h2(t):
        story.append(p(styles, t, "CNH2"))

    story.append(Spacer(1, 1.5 * cm))
    story.append(p(styles, "计算机网络 · 知识清单", "CNTitle"))
    story.append(p(styles, "第三讲（2）：可靠传输", "CNTitle"))
    story.append(p(styles, "依据课件：第三讲_传输层(2)可靠传输.pptx · 2026秋", "CNCoverSub"))
    story.append(Spacer(1, 0.3 * cm))
    story.append(p(styles, "覆盖：rdt1.0–3.0、停等、流水线、滑动窗口、GBN、SR、TCP可靠传输", "CNCenter"))
    story.append(PageBreak())

    # 1
    h1("一、TCP 服务与可靠传输背景")
    h2("1.1 TCP 服务模型")
    bullet("点到点、全双工；可靠、有序的字节流管道；不保留报文边界。")
    bullet("所需机制：连接建立、可靠数据传输（流水线、检错、丢失重传）、流量控制、拥塞控制。")
    h2("1.2 不可靠信道的问题")
    bullet("损坏（比特翻转）、丢失（过载）、乱序（多路径）。")
    bullet("可靠传输定义：在不可靠信道上完整、正确、有序地从源传送到目的。")
    story.append(Image(figs["channel"], width=16 * cm, height=4.8 * cm))
    h2("1.3 本讲假设与范围")
    bullet("假设：链路可丢包、可乱序、可随机出错但能校验检测。")
    bullet("不考虑：有意篡改且不可检、第三方伪造数据。")
    bullet("可靠传输不限 TCP：链路层、基于 UDP 的应用（如 TFTP）、5G、TSN、RDMA 等也需要。")

    # 2
    h1("二、形式化描述与学习方法")
    h2("2.1 四个接口")
    bullet("rdt_send()：上层调用，提交待发数据。")
    bullet("udt_send()：可靠协议调用，经不可靠信道发送。")
    bullet("rdt_rcv()：下层在数据到达时调用。")
    bullet("deliver_data()：可靠协议把数据交给上层。")
    story.append(Image(figs["api"], width=15 * cm, height=5.6 * cm))
    h2("2.2 渐进设计")
    bullet("场景1：不出错不丢包 → rdt 1.0。")
    bullet("场景2：出错但不丢包 → rdt 2.0 / 2.1 / 2.2。")
    bullet("场景3：出错且丢包 → rdt 3.0。")
    bullet("再做性能优化与乱序处理 → 流水线、GBN、SR；最后看 TCP。")
    h2("2.3 FSM 表示")
    bullet("可靠性是分布式算法：发送方与接收方各自用有限状态机描述。")
    bullet("状态转移由事件引起，并伴随动作；统一用 packet 指数据单元。")

    # 3
    h1("三、rdt 1.0：完美信道（乌托邦）")
    bullet("假设：不丢不坏、始终就绪、瞬间处理无穷数据。")
    bullet("发送：取上层数据 → 封装 → 交给下层；接收：取包 → 解封装 → 交付上层。")
    bullet("不处理流量控制与纠错；接近无确认无连接服务。")
    story.append(Image(figs["rdt10"], width=15 * cm, height=4.6 * cm))

    # 4
    h1("四、有错不丢包：ARQ 与停等（rdt 2.x）")
    h2("4.1 ARQ 三要素")
    bullet("自动重传请求 ARQ：差错检测 + 反馈 + 重传。")
    bullet("ACK：正确收到；NAK：检测到错误。")
    h2("4.2 rdt 2.0 停等式")
    bullet("发一包后停下等待 ACK/NAK；ACK/NAK 可为哑帧。")
    bullet("缺陷：ACK/NAK 本身出错时，发送方不知对方状态；直接重传会导致接收方重复数据。")
    story.append(Image(figs["stopwait"], width=13.5 * cm, height=8.0 * cm))
    h2("4.3 rdt 2.1：引入序号")
    bullet("数据包加 seq∈{0,1}；停等下 1 bit 足够区分新包与重传。")
    bullet("接收方忽略重复序号；发送/接收 FSM 状态数相对 2.0 翻倍。")
    bullet("收到重复序号包时，重发上次 ACK（因不知上次 ACK/NAK 是否到达）。")
    h2("4.4 rdt 2.2：去掉 NAK")
    bullet("ACK 携带最近成功接收的 seq；发送方比较 ACK.seq 与自身。")
    bullet("ACK 出错或 ACK.seq≠期望 → 重传；无需 NAK。")

    # 5
    h1("五、有错且丢包：rdt 3.0 超时重传")
    bullet("发送方启动计时器；超时未确认则重传该包。")
    bullet("ACK 丢失或过长延时都会造成重复交付风险 → 靠序号判重。")
    bullet("接收方 FSM 与 rdt 2.2 相同；区别仅发送方增加 timeout。")
    story.append(Image(figs["rdt30"], width=16 * cm, height=7.2 * cm))
    h2("5.1 停等效率")
    bullet("发送忙时 F/R，空闲约 RTT；利用率 U = F/(F + R·RTT)。")
    bullet("长肥网络例：F=1000b，R=1Mbps，I=270ms → U≈1/541，管道填不满。")
    bullet("加大帧可提效，但受 BER 限制：帧越大出错与重传越多。")
    story.append(Image(figs["util"], width=14 * cm, height=6.4 * cm))

    # 6
    h1("六、流水线与滑动窗口")
    h2("6.1 流水线")
    bullet("允许未确认前连续发多包；理想下 3 包流水线利用率约 3 倍停等。")
    bullet("要点：扩大序号空间；发送方缓存未确认包；处理多丢包/损坏/长延迟与乱序。")
    story.append(Image(figs["pipe"], width=14.5 * cm, height=6.8 * cm))
    h2("6.2 滑动窗口")
    bullet("限制最多 N 个未确认包；降低缓存、接收处理与带宽压力；有限 bit 表示序号。")
    bullet("发送窗口：未确认前可连发的最大报文数；接收窗口：可连续接收的最大报文数。")
    bullet("确认驱动窗口滑动；通常发送窗口大小 = 接收窗口大小；N 还受流量/拥塞控制约束。")
    story.append(Image(figs["swin"], width=16 * cm, height=6.8 * cm))
    h2("6.3 两类流水线可靠协议")
    bullet("GBN：累积确认 + 单计时器 + 超时重传全部未确认。")
    bullet("SR：独立确认 + 每包计时器 + 只重传出错/超时包。")

    # 7
    h1("七、回退 N（GBN）")
    bullet("乱序/出错：接收方丢弃且不确认；超时后发送方重传所有未确认包。")
    bullet("发送方：send_base、next_seqnum；FIFO 保存未确认包；窗口 [base, base+N)。")
    bullet("事件：可发则发；ACK(n) 推进 base 并重设计时器；超时回退重传；错误/重复 ACK 忽略。")
    bullet("接收方：只记 expectedseqnum；按序交付并 ACK；乱序则忽略并重发已收最大 seq 的 ACK。")
    bullet("优：接收端简单；缺：重传量大，信道负担重。")
    story.append(Image(figs["gbn"], width=15 * cm, height=9.5 * cm))

    # 8
    h1("八、选择重传（SR）")
    bullet("逐包独立确认；超时/出错只重传对应包。")
    bullet("发送方：窗口内发送；每包计时器；ACK(n) 标记已收，若 n==sendbase 则推进窗口。")
    bullet("接收方：窗口内收包则 ACK 并可能缓存；n==rcvbase 时连续交付并推进；对 [rcvbase−N, rcvbase−1] 仍须 ACK（防 ACK 丢失卡住发送窗口）。")
    bullet("序号复用歧义：窗口大小不能超过序号空间的一半。")
    bullet("优：少重传；缺：接收缓存 + 多计时器。")
    story.append(Image(figs["sr"], width=15 * cm, height=9.5 * cm))
    story.append(Image(figs["cmp"], width=15.5 * cm, height=5.6 * cm))

    # 9
    h1("九、TCP 可靠数据传输")
    h2("9.1 基本机制")
    bullet("在不可靠 IP 上提供可靠传输；流水线发送、检错、确认、超时重传。")
    bullet("按字节编号；ACK = 下一期望字节序号；可捎带（piggyback）。")
    bullet("乱序：协议未强制；可不缓存（简单低效）或缓存（高效复杂）。")
    story.append(Image(figs["tcpseq"], width=14 * cm, height=6.6 * cm))
    h2("9.2 高度简化的 TCP（可靠传输视角）")
    bullet("发送：单计时器对最早未确认段；超时只重传该最早段（像 SR）。")
    bullet("接收：累积确认（像 GBN）；缓存失序（像 SR）。")
    h2("9.3 发送端事件")
    bullet("应用数据到达：造段发送；若无运行中定时器则启动。")
    bullet("超时：重传最小序号未确认段并重启定时器。")
    bullet("ACK：若 y>SendBase 则推进；仍有未确认则重启定时器，否则停止。")
    h2("9.4 超时估计与 Karn")
    bullet("EstimatedRTT = (1−α)EstimatedRTT + α SampleRTT，α 典型 0.125。")
    bullet("DevRTT = (1−β)DevRTT + β|SampleRTT−EstimatedRTT|，β 典型 0.25。")
    bullet("TimeoutInterval = EstimatedRTT + 4·DevRTT。")
    bullet("确认二义性：不对重传段测 SampleRTT；Karn：重传时超时加倍补偿，成功后再用 EstimatedRTT。")
    h2("9.5 快速重传")
    bullet("仅超时恢复太慢；3 次重复 ACK → 定时器到期前立即重发对应段。")
    story.append(Image(figs["fast"], width=14 * cm, height=7.8 * cm))
    h2("9.6 接收端与延迟确认")
    bullet("期望段：可推迟确认（≤500ms）；每两段至少一次正常确认。")
    bullet("失序：立即重复当前 ACK（利于快速重传）；填补间隙：立即确认并可能更新 ACK。")
    h2("9.7 TCP 与 GBN/SR")
    bullet("混合体：单计时器+累积确认像 GBN；缓存失序+超时只重传最早段像 SR。")
    bullet("还可有 SACK（RFC2018）报告空洞，进一步减少多余重传。")
    story.append(Image(figs["hybrid"], width=15 * cm, height=6.2 * cm))

    # 10 对比表
    h1("十、对比速查")
    data = [
        [p(styles, "协议", "CNSmall"), p(styles, "信道假设", "CNSmall"),
         p(styles, "关键机制", "CNSmall"), p(styles, "要点", "CNSmall")],
        [p(styles, "rdt1.0", "CNSmall"), p(styles, "完美", "CNSmall"),
         p(styles, "直接发/收", "CNSmall"), p(styles, "乌托邦", "CNSmall")],
        [p(styles, "rdt2.0", "CNSmall"), p(styles, "出错不丢", "CNSmall"),
         p(styles, "停等+ACK/NAK", "CNSmall"), p(styles, "ACK出错麻烦", "CNSmall")],
        [p(styles, "rdt2.1", "CNSmall"), p(styles, "出错不丢", "CNSmall"),
         p(styles, "seq 0/1+ACK/NAK", "CNSmall"), p(styles, "判重", "CNSmall")],
        [p(styles, "rdt2.2", "CNSmall"), p(styles, "出错不丢", "CNSmall"),
         p(styles, "ACK带seq，无NAK", "CNSmall"), p(styles, "停等", "CNSmall")],
        [p(styles, "rdt3.0", "CNSmall"), p(styles, "出错+丢包", "CNSmall"),
         p(styles, "超时重传", "CNSmall"), p(styles, "停等利用率低", "CNSmall")],
        [p(styles, "GBN", "CNSmall"), p(styles, "流水线", "CNSmall"),
         p(styles, "累积ACK+回退", "CNSmall"), p(styles, "接收简单", "CNSmall")],
        [p(styles, "SR", "CNSmall"), p(styles, "流水线", "CNSmall"),
         p(styles, "独立ACK+选择重传", "CNSmall"), p(styles, "窗口≤序号/2", "CNSmall")],
        [p(styles, "TCP", "CNSmall"), p(styles, "IP不可靠", "CNSmall"),
         p(styles, "混合+快重传+RTT", "CNSmall"), p(styles, "字节序号", "CNSmall")],
    ]
    t = Table(data, colWidths=[2.4 * cm, 3.0 * cm, 5.0 * cm, 4.0 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("GRID", (0, 0), (-1, -1), 0.4, C_ACCENT),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_SOFT, white]),
    ]))
    story.append(t)
    entry[0] += 8
    h2("记忆口诀")
    bullet("先停等再流水；GBN 回退攒确认；SR 选重传要半窗；TCP 混两边再加快重传与 Karn。")
    story.append(Spacer(1, 0.5 * cm))
    story.append(p(styles, f"【本清单整理条目约 {entry[0]} 条（含对比表行）】", "CNSmall"))
    story.append(p(styles, "教材对应：3.4，3.5.3，3.5.4", "CNSmall"))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return out, entry[0]


# ===================== 测试题 =====================
def build_exam_pdf(styles, figs):
    out = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="可靠传输-测试题含答案", author="计算机网络学习材料"
    )
    story = []
    story.append(Spacer(1, 1.2 * cm))
    story.append(p(styles, "计算机网络 · 测试题（含答案与详解）", "CNTitle"))
    story.append(p(styles, "第三讲（2）：可靠传输", "CNTitle"))
    story.append(p(styles, "题型：单选/多选/判断/填空/简答/计算/画图/论述；含简单题与难题", "CNCoverSub"))
    story.append(Spacer(1, 0.3 * cm))
    story.append(p(styles, "建议先独立作答，再查阅后半部分答案。画图题答案已嵌入参考图。", "CNCenter"))
    story.append(PageBreak())

    story.append(p(styles, "第一部分　试　题", "CNH1"))
    story.append(hr())

    # 单选
    story.append(p(styles, "一、单项选择题（每题 2 分，共 12 题）", "CNH2"))
    mcqs = [
        ("可靠传输要解决的信道问题不包括：",
         ["A. 比特损坏", "B. 丢包", "C. 乱序", "D. 必须由应用层加密"]),
        ("ARQ 的三要素是：",
         ["A. 加密、签名、密钥", "B. 差错检测、反馈、重传",
          "C. 路由、交换、转发", "D. 慢启动、快重传、快恢复"]),
        ("停等协议下，区分新数据与重传，序号至少需要：",
         ["A. 0 bit", "B. 1 bit", "C. 8 bit", "D. 32 bit"]),
        ("rdt 2.2 相对 rdt 2.1 的主要变化是：",
         ["A. 引入超时", "B. ACK 携带序号并取消 NAK",
          "C. 改为流水线", "D. 取消校验和"]),
        ("rdt 3.0 与 rdt 2.2 对接收方而言：",
         ["A. 接收方 FSM 完全不同", "B. 接收方 FSM 基本相同，发送方增加超时",
          "C. 接收方必须缓存乱序", "D. 接收方不再发 ACK"]),
        ("停等利用率公式 U = F/(F+R·RTT) 中，F/R 表示：",
         ["A. 传播时延", "B. 帧发送时间", "C. 排队时延", "D. 处理时延"]),
        ("GBN 接收方对乱序数据包的典型处理是：",
         ["A. 缓存并单独 ACK", "B. 丢弃/忽略并重发最近按序 ACK",
          "C. 关闭连接", "D. 立刻扩大窗口"]),
        ("SR 中，窗口大小相对序号空间的安全约束是：",
         ["A. 可任意大", "B. 不超过序号空间一半",
          "C. 必须等于序号空间", "D. 必须为 1"]),
        ("TCP 确认序号的含义是：",
         ["A. 已收到的最后一字节序号", "B. 下一期望接收的字节序号",
          "C. 窗口大小", "D. 校验和"]),
        ("TCP 快速重传的触发条件通常是：",
         ["A. 1 次重复 ACK", "B. 2 次重复 ACK",
          "C. 3 次重复 ACK", "D. 必须等超时"]),
        ("（难）SR 接收方对序号落在 [rcvbase−N, rcvbase−1] 的包仍发送 ACK，主要原因是：",
         ["A. 节省带宽", "B. 防止 ACK 丢失导致发送窗口无法推进",
          "C. 实现流量整形", "D. 代替校验和"]),
        ("（难）高度简化 TCP 中，“超时只重传最早未确认段 + 缓存失序”更接近：",
         ["A. 纯 GBN", "B. 纯停等", "C. GBN 与 SR 的混合", "D. 纯 UDP"]),
    ]
    for i, (q, opts) in enumerate(mcqs, 1):
        story.append(p(styles, f"{i}. {q}", "CNQ"))
        for o in opts:
            story.append(p(styles, o, "CNOpt"))

    # 多选
    story.append(p(styles, "二、多项选择题（每题 3 分，共 4 题；少选/错选不得分）", "CNH2"))
    maqs = [
        ("下列属于流水线可靠传输要点的有：",
         ["A. 扩大序号范围", "B. 发送方缓存未确认包",
          "C. 处理多包丢失与乱序", "D. 必须取消 ACK"]),
        ("GBN 的特点包括：",
         ["A. 累积确认", "B. 通常一个计时器盯最早未确认包",
          "C. 超时重传全部未确认", "D. 接收方必须缓存所有乱序包"]),
        ("TCP 设置超时值相关正确的有：",
         ["A. 用 EWMA 估计 EstimatedRTT", "B. Timeout≈EstimatedRTT+4·DevRTT",
          "C. Karn 算法含超时加倍补偿", "D. 应对所有重传段测量 SampleRTT"]),
        ("关于滑动窗口，正确的有：",
         ["A. 限制未确认报文数", "B. 序号可循环复用",
          "C. 确认可驱动窗口滑动", "D. N 可受流量/拥塞控制影响"]),
    ]
    for i, (q, opts) in enumerate(maqs, 1):
        story.append(p(styles, f"{i}. {q}", "CNQ"))
        for o in opts:
            story.append(p(styles, o, "CNOpt"))

    # 判断
    story.append(p(styles, "三、判断题（每题 1 分，共 10 题；√/×）", "CNH2"))
    tfs = [
        "TCP 字节流服务保留应用报文边界。",
        "rdt 1.0 需要处理 ACK 丢失。",
        "停等协议中，ACK 丢失与 ACK 过长延迟都可能导致接收方看到重复数据。",
        "长肥网络上停等利用率往往很低。",
        "GBN 的优点是显著减少重传数量。",
        "SR 发送方通常为每个未确认包维护计时器。",
        "TCP ACK 可以捎带在数据段中。",
        "延迟确认没有任何副作用。",
        "对重传段测量 SampleRTT 可能因确认二义性而不准。",
        "引入 SACK 后，发送方仍只能使用累积确认、无法得知空洞。",
    ]
    for i, t in enumerate(tfs, 1):
        story.append(p(styles, f"{i}. {t}（　）", "CNQ"))

    # 填空
    story.append(p(styles, "四、填空题（每空 1 分，共 12 空）", "CNH2"))
    fills = [
        "1. 可靠传输协议发送侧把包交给信道的接口叫 ________；把数据交给上层叫 ________。",
        "2. 停等利用率 U = ________。",
        "3. rdt 2.1 中序号取值通常为 ________ 与 ________。",
        "4. GBN 发送方关键变量：________（最早未确认）与 ________（下一发送序号）。",
        "5. SR 窗口大小应 ≤ 序号空间的 ________。",
        "6. TCP 中 EstimatedRTT 的 α 典型取 ________；DevRTT 的 β 典型取 ________。",
        "7. 快速重传：收到 ________ 次重复 ACK 后立即重发。",
        "8. TCP 推迟确认上限约为 ________ ms。",
    ]
    for t in fills:
        story.append(p(styles, t, "CNQ"))

    # 简答
    story.append(p(styles, "五、简答题（每题 6 分，共 4 题）", "CNH2"))
    shorts = [
        "说明为什么停等协议在长肥网络效率极低，并指出流水线如何改善。",
        "比较 rdt 2.0 在 ACK/NAK 出错时的三种应对思路及其缺陷，并说明序号如何解决重复交付。",
        "简述 GBN 与 SR 在确认方式、计时器、乱序缓存与重传范围上的差异。",
        "解释 TCP“确认二义性”是什么，以及 Karn 算法如何处理超时估计。",
    ]
    for i, t in enumerate(shorts, 1):
        story.append(p(styles, f"{i}. {t}", "CNQ"))
        story.append(Spacer(1, 1.5 * cm))

    # 计算
    story.append(p(styles, "六、计算题（共 2 题，14 分）", "CNH2"))
    story.append(p(styles, "1.（6 分）帧长 F=8000 bit，速率 R=2 Mbps，单向传播时延 I=50 ms。"
                   "求停等协议利用率 U。若改为窗口 N=5 的理想无差错流水线（近似 U'=min(1, N·U)），估计利用率。", "CNQ"))
    story.append(Spacer(1, 1.3 * cm))
    story.append(p(styles, "2.（8 分）TCP：当前 EstimatedRTT=100ms，DevRTT=20ms。"
                   "(1) 计算 TimeoutInterval；(2) 若连续发生 2 次超时重传（Karn 补偿加倍），第二次重传使用的超时值是多少？"
                   "(3) 说明成功传输后应如何恢复。", "CNQ"))
    story.append(Spacer(1, 1.3 * cm))

    # 画图
    story.append(p(styles, "七、画图题（共 4 题，24 分）——必须作图", "CNH2"))
    story.append(p(styles, "1.（6 分）画出 rdt 2.2 发送方状态机：四个主要状态及关键转移"
                   "（发送、收到正确 ACK、收到错误/错误序号 ACK 时重传）。", "CNQ"))
    story.append(Spacer(1, 3.2 * cm))
    story.append(p(styles, "2.（6 分）画出 GBN（N=4）在 pkt2 丢失时的时序图："
                   "标注发送、ACK、忽略乱序、超时回退重传。", "CNQ"))
    story.append(Spacer(1, 3.2 * cm))
    story.append(p(styles, "3.（6 分）画出 SR（N=4）在同样 pkt2 丢失场景的时序图，并对比 GBN 重传范围。", "CNQ"))
    story.append(Spacer(1, 3.2 * cm))
    story.append(p(styles, "4.（6 分）画出滑动窗口示意（发送或接收窗口均可），标注已发送/可发送/窗外，"
                   "并说明确认如何使窗口滑动；或画 TCP 快速重传时序。", "CNQ"))
    story.append(Spacer(1, 3.2 * cm))

    # 论述
    story.append(p(styles, "八、论述题（共 2 题，20 分）", "CNH2"))
    story.append(p(styles, "1.（10 分）从 rdt1.0 → 2.x → 3.0 → 流水线(GBN/SR)，论述可靠传输机制如何"
                   "随信道假设与性能目标演进。要求层次清楚，紧扣课件概念。", "CNQ"))
    story.append(Spacer(1, 2.0 * cm))
    story.append(p(styles, "2.（10 分）论证“TCP 是 GBN 与 SR 的混合体”，并从计时器、重传、确认、"
                   "失序缓存、快速重传、SACK 等角度展开；说明其如何减少不必要重传。", "CNQ"))
    story.append(Spacer(1, 2.0 * cm))

    story.append(PageBreak())
    story.append(p(styles, "第二部分　答案与详细解析", "CNH1"))
    story.append(hr())

    story.append(p(styles, "一、单选答案", "CNH2"))
    mcq_ans = [
        ("D", "课件讨论损坏/丢失/乱序；加密属安全，非本讲可靠传输假设重点。"),
        ("B", "ARQ=检测+反馈+重传。"),
        ("B", "停等只需 1 bit 区分当前与重传。"),
        ("B", "rdt2.2：ACK 带 seq，去掉 NAK。"),
        ("B", "接收侧同 2.2；发送侧加 timer。"),
        ("B", "F/R 为帧发送时间。"),
        ("B", "GBN 不缓存乱序，重复最近按序 ACK。"),
        ("B", "防序号复用歧义，窗口≤序号空间一半。"),
        ("B", "ACK 为下一期望字节号。"),
        ("C", "3 次重复 ACK 触发快速重传。"),
        ("B", "课件强调：旧窗口段 ACK 丢失会导致发送窗口卡住。"),
        ("C", "单计时器/累积确认像 GBN，缓存失序+只重传最早段像 SR。"),
    ]
    for i, (a, exp) in enumerate(mcq_ans, 1):
        story.append(p(styles, f"{i}. 答案：{a}", "CNAns"))
        story.append(p(styles, f"解析：{exp}", "CNExplain"))

    story.append(p(styles, "二、多选答案", "CNH2"))
    maq_ans = [
        ("ABC", "D 错：流水线仍需反馈确认。"),
        ("ABC", "D 错：GBN 通常不缓存乱序。"),
        ("ABC", "D 错：重传段一般不测 SampleRTT。"),
        ("ABCD", "均为滑动窗口课件要点。"),
    ]
    for i, (a, exp) in enumerate(maq_ans, 1):
        story.append(p(styles, f"{i}. 答案：{a}", "CNAns"))
        story.append(p(styles, f"解析：{exp}", "CNExplain"))

    story.append(p(styles, "三、判断题答案", "CNH2"))
    tf_ans = [
        ("×", "TCP 不保留报文边界。"),
        ("×", "1.0 假设完美信道。"),
        ("√", "两种情形都可能产生重复，靠序号判重。"),
        ("√", "LFN 例利用率约 1/541。"),
        ("×", "GBN 缺点是重传量大。"),
        ("√", "SR 每包计时器。"),
        ("√", "piggyback。"),
        ("×", "过长延迟确认会导致多余重传与 RTT 估计不准。"),
        ("√", "确认二义性。"),
        ("×", "SACK 可报告非连续块边界。"),
    ]
    for i, (a, exp) in enumerate(tf_ans, 1):
        story.append(p(styles, f"{i}. {a}", "CNAns"))
        story.append(p(styles, f"解析：{exp}", "CNExplain"))

    story.append(p(styles, "四、填空题答案", "CNH2"))
    fill_ans = [
        "1. udt_send；deliver_data",
        "2. F/(F+R·RTT)",
        "3. 0；1",
        "4. send_base；next_seqnum",
        "5. 一半",
        "6. 0.125；0.25",
        "7. 3",
        "8. 500",
    ]
    for t in fill_ans:
        story.append(p(styles, t, "CNAns"))

    story.append(p(styles, "五、简答题参考答案", "CNH2"))
    story.append(p(styles, "1. 要点：", "CNAns"))
    story.append(p(styles, "停等每次只允许 1 个未确认帧，忙时 F/R、空闲约 RTT，U=F/(F+R·RTT)；"
                   "高带宽长时延时 F/R≪RTT，管道空。流水线允许 N 个未确认在途，理想利用率约升至 "
                   "min(1,N·U)，从而填充带宽时延积。", "CNExplain"))
    story.append(p(styles, "2. 要点：", "CNAns"))
    story.append(p(styles, "①让对方重传 ACK/NAK：通知本身可出错，可能死循环；②纠错编码：开销大；"
                   "③直接重传：接收方可能收到重复。引入 seq，接收方丢弃重复序号即可。", "CNExplain"))
    story.append(p(styles, "3. 要点：", "CNAns"))
    story.append(p(styles, "GBN：累积确认、单计时器、不缓存乱序、超时回退全部未确认。"
                   "SR：独立确认、每包计时器、缓存乱序、只重传缺失包；窗口≤序号空间一半。", "CNExplain"))
    story.append(p(styles, "4. 要点：", "CNAns"))
    story.append(p(styles, "重传段与原段同序号，ACK 无法区分确认的是哪一次发送，SampleRTT 可能失真。"
                   "Karn：忽略二义确认不测 RTT；超时则超时值加倍；成功传输后用 EstimatedRTT 重新设定。", "CNExplain"))

    story.append(p(styles, "六、计算题详解", "CNH2"))
    story.append(p(styles, "1. 详解：", "CNAns"))
    story.append(p(styles, "F/R = 8000 / (2×10^6) = 0.004 s = 4 ms；RTT=2I=100 ms。"
                   "U = 4/(4+100)=4/104≈0.0385（约 3.85%）。"
                   "N=5 时 N·U≈0.192，仍&lt;1，估计利用率约 19.2%。", "CNExplain"))
    story.append(p(styles, "2. 详解：", "CNAns"))
    story.append(p(styles, "(1) Timeout=100+4×20=180 ms。"
                   "(2) 第一次重传超时值加倍→360 ms；第二次再加倍→720 ms。"
                   "(3) 某段未经重传即被确认或应用数据触发后，用最新 EstimatedRTT（及 DevRTT）"
                   "重新计算 TimeoutInterval。", "CNExplain"))

    story.append(p(styles, "七、画图题参考图与说明", "CNH2"))
    story.append(p(styles, "1. rdt 2.2 发送方状态机参考：", "CNAns"))
    story.append(Image(figs["ans_fsm"], width=15.5 * cm, height=8.5 * cm))
    story.append(p(styles, "评分：四状态齐全；正确 ACK 推进；错误/错序号 ACK 触发重传。", "CNExplain"))

    story.append(p(styles, "2. GBN 时序参考：", "CNAns"))
    story.append(Image(figs["gbn"], width=15 * cm, height=9.5 * cm))
    story.append(p(styles, "评分：标出 pkt2 丢失、乱序忽略、重复 ACK、超时回退多包。", "CNExplain"))
    story.append(Image(figs["ans_gbn"], width=15.5 * cm, height=8.2 * cm))

    story.append(p(styles, "3. SR 时序参考：", "CNAns"))
    story.append(Image(figs["sr"], width=15 * cm, height=9.5 * cm))
    story.append(p(styles, "评分：缓存乱序、独立 ACK、仅重传 pkt2；可对比 GBN。", "CNExplain"))
    story.append(Image(figs["ans_sr"], width=15.5 * cm, height=6.4 * cm))
    story.append(p(styles, "补充：序号复用时窗口过大导致新旧包混淆，故窗口≤一半。", "CNExplain"))

    story.append(p(styles, "4. 滑动窗口 / 快速重传参考：", "CNAns"))
    story.append(Image(figs["swin"], width=15.5 * cm, height=6.6 * cm))
    story.append(Image(figs["fast"], width=14 * cm, height=7.8 * cm))
    story.append(p(styles, "任选其一画清即可；评分看标注完整性。", "CNExplain"))

    story.append(p(styles, "八、论述题评分要点", "CNH2"))
    story.append(p(styles, "1. 演进论述（建议结构）：", "CNAns"))
    story.append(p(styles, "（1）rdt1.0：完美信道，无反馈。"
                   "（2）rdt2.0：出错→ARQ 停等；ACK/NAK 自身出错引出序号（2.1）与带序号 ACK（2.2）。"
                   "（3）rdt3.0：丢包→超时重传+判重；停等利用率低。"
                   "（4）流水线+滑动窗口提升效率；按反馈/重传策略分为 GBN（简单接收、回退重传）与 "
                   "SR（少重传、要缓存与半窗约束）。"
                   "评分：假设递进清晰、机制对应正确、有性能动机。", "CNExplain"))
    story.append(p(styles, "2. TCP 混合体论述：", "CNAns"))
    story.append(p(styles, "（1）像 GBN：单计时器盯最早未确认；累积确认；失序发重复 ACK。"
                   "（2）像 SR：缓存失序；超时通常只重传最早未确认段而非整窗。"
                   "（3）增强：快速重传（3-dupACK）、RTT/DevRTT 估计、Karn 补偿、延迟确认规则；"
                   "SACK 进一步精确重传。"
                   "（4）效果：减少 ACK 丢失与过早超时造成的多余重传，兼顾实现复杂度与效率。"
                   "评分：对比维度全、紧扣课件、逻辑完整。", "CNExplain"))

    story.append(Spacer(1, 0.5 * cm))
    story.append(p(styles, "【题量统计】单选12 + 多选4 + 判断10 + 填空8题(12空) + 简答4 + 计算2 + 画图4 + 论述2 "
                           "= 46 题（填空按题计 8）。", "CNSmall"))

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
    stats = os.path.join(OUT_DIR, "_stats.txt")
    with open(stats, "w", encoding="utf-8") as f:
        f.write(f"知识清单: {kn_path}\n")
        f.write(f"条目数: {n_entries}\n")
        f.write(f"测试题: {ex_path}\n")
        f.write("题量: 单选12, 多选4, 判断10, 填空8题(12空), 简答4, 计算2, 画图4, 论述2; 合计46题\n")
    print("DONE")
    print(f"知识清单条目: {n_entries}")
    print(f"输出: {kn_path}")
    print(f"输出: {ex_path}")


if __name__ == "__main__":
    main()
