# -*- coding: utf-8 -*-
"""生成 09_第三讲_连接管理流量与拥塞控制：知识清单.pdf / 测试题_含答案.pdf"""
from __future__ import annotations

import io
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from reportlab.lib import colors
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

OUT_DIR = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\09_第三讲_连接管理流量与拥塞控制")
FIG_DIR = OUT_DIR / "_figs"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyh.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if not FONT_PATH:
    raise SystemExit("未找到中文字体")

FONT_NAME = "CNFont"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH, subfontIndex=0))
# matplotlib Chinese
try:
    font_manager.fontManager.addfont(FONT_PATH)
    prop = font_manager.FontProperties(fname=FONT_PATH)
    plt.rcParams["font.family"] = prop.get_name()
except Exception:
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False


def styles():
    base = getSampleStyleSheet()
    s = {
        "title": ParagraphStyle(
            "CNTitle", parent=base["Title"], fontName=FONT_NAME, fontSize=18, leading=24, alignment=TA_CENTER, spaceAfter=12
        ),
        "h1": ParagraphStyle(
            "CNH1", parent=base["Heading1"], fontName=FONT_NAME, fontSize=14, leading=20, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor("#1a365d")
        ),
        "h2": ParagraphStyle(
            "CNH2", parent=base["Heading2"], fontName=FONT_NAME, fontSize=12, leading=17, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#2c5282")
        ),
        "h3": ParagraphStyle(
            "CNH3", parent=base["Heading3"], fontName=FONT_NAME, fontSize=11, leading=15, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2d3748")
        ),
        "body": ParagraphStyle(
            "CNBody", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=15, alignment=TA_JUSTIFY, spaceAfter=4
        ),
        "item": ParagraphStyle(
            "CNItem", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14.5, leftIndent=12, spaceAfter=2
        ),
        "bullet": ParagraphStyle(
            "CNBullet", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14.5, leftIndent=18, bulletIndent=6, spaceAfter=2
        ),
        "q": ParagraphStyle(
            "CNQ", parent=base["Normal"], fontName=FONT_NAME, fontSize=10.5, leading=15.5, spaceBefore=6, spaceAfter=3
        ),
        "opt": ParagraphStyle(
            "CNOpt", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14, leftIndent=16, spaceAfter=1
        ),
        "ans": ParagraphStyle(
            "CNAns", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14.5, spaceAfter=3, textColor=colors.HexColor("#1a202c")
        ),
        "meta": ParagraphStyle(
            "CNMeta", parent=base["Normal"], fontName=FONT_NAME, fontSize=9, leading=12, textColor=colors.HexColor("#4a5568"), alignment=TA_CENTER
        ),
        "note": ParagraphStyle(
            "CNNote", parent=base["Normal"], fontName=FONT_NAME, fontSize=9, leading=13, textColor=colors.HexColor("#744210"), leftIndent=8, spaceAfter=4
        ),
        "caption": ParagraphStyle(
            "CNCap", parent=base["Normal"], fontName=FONT_NAME, fontSize=9, leading=12, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8, textColor=colors.HexColor("#4a5568")
        ),
    }
    return s


def img_flow(path: Path, width=16 * cm):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:
        w, h = im.size
    height = width * h / w
    return Image(str(path), width=width, height=height)


# ===================== FIGURES =====================

def fig_three_way_handshake():
    path = FIG_DIR / "handshake3.png"
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("TCP 三次握手时序图", fontsize=13, pad=8)
    ax.text(1.5, 9.5, "客户端", ha="center", fontsize=11, fontweight="bold")
    ax.text(8.5, 9.5, "服务器", ha="center", fontsize=11, fontweight="bold")
    ax.plot([1.5, 1.5], [1.2, 9.0], color="#2b6cb0", lw=2)
    ax.plot([8.5, 8.5], [1.2, 9.0], color="#c05621", lw=2)
    # states
    states_c = [(8.6, "CLOSED"), (7.0, "SYN_SENT"), (3.6, "ESTABLISHED")]
    states_s = [(8.6, "LISTEN"), (5.4, "SYN_RCVD"), (3.6, "ESTABLISHED")]
    for y, t in states_c:
        ax.text(0.35, y, t, fontsize=8, color="#2b6cb0", va="center")
    for y, t in states_s:
        ax.text(8.85, y, t, fontsize=8, color="#c05621", va="center")
    # arrows
    def arrow(y, label, left_to_right=True):
        if left_to_right:
            ax.annotate("", xy=(8.4, y), xytext=(1.6, y),
                        arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.6))
            ax.text(5, y + 0.25, label, ha="center", fontsize=9)
        else:
            ax.annotate("", xy=(1.6, y), xytext=(8.4, y),
                        arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.6))
            ax.text(5, y + 0.25, label, ha="center", fontsize=9)

    arrow(7.5, "① SYN=1, ACK=0, seq=x", True)
    arrow(5.8, "② SYN=1, ACK=1, seq=y, ack=x+1", False)
    arrow(4.1, "③ SYN=0, ACK=1, ack=y+1 （可带数据）", True)
    ax.text(5, 2.2, "双方交换起始序号并相互确认在线 → 连接建立", ha="center", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#ebf8ff", edgecolor="#90cdf4"))
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_four_way_teardown():
    path = FIG_DIR / "teardown4.png"
    fig, ax = plt.subplots(figsize=(8.2, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.set_title("TCP 四次挥手时序图（主动关闭方可合并 FIN+ACK）", fontsize=12, pad=8)
    ax.text(1.5, 10.4, "主动关闭方", ha="center", fontsize=11, fontweight="bold")
    ax.text(8.5, 10.4, "被动关闭方", ha="center", fontsize=11, fontweight="bold")
    ax.plot([1.5, 1.5], [0.8, 9.9], color="#2b6cb0", lw=2)
    ax.plot([8.5, 8.5], [0.8, 9.9], color="#c05621", lw=2)

    def arrow(y, label, l2r=True):
        if l2r:
            ax.annotate("", xy=(8.4, y), xytext=(1.6, y),
                        arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.6))
        else:
            ax.annotate("", xy=(1.6, y), xytext=(8.4, y),
                        arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.6))
        ax.text(5, y + 0.28, label, ha="center", fontsize=9)

    arrow(9.0, "① FIN=1, seq=u", True)
    ax.text(0.2, 8.3, "FIN_WAIT_1", fontsize=7.5, color="#2b6cb0")
    ax.text(8.9, 8.3, "CLOSE_WAIT", fontsize=7.5, color="#c05621")
    arrow(7.5, "② ACK=1, ack=u+1", False)
    ax.text(0.2, 6.8, "FIN_WAIT_2", fontsize=7.5, color="#2b6cb0")
    arrow(6.0, "③ FIN=1, seq=v （可与②合并）", False)
    ax.text(0.2, 5.3, "TIME_WAIT", fontsize=7.5, color="#2b6cb0")
    ax.text(8.9, 5.3, "LAST_ACK", fontsize=7.5, color="#c05621")
    arrow(4.5, "④ ACK=1, ack=v+1", True)
    ax.text(8.9, 3.7, "CLOSED", fontsize=7.5, color="#c05621")
    ax.annotate("", xy=(1.5, 2.2), xytext=(1.5, 4.2),
                arrowprops=dict(arrowstyle="<->", color="#805ad5", lw=1.4))
    ax.text(2.4, 3.2, "2MSL 等待\n防最后ACK丢失", fontsize=8, color="#805ad5")
    ax.text(0.2, 1.5, "CLOSED", fontsize=7.5, color="#2b6cb0")
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_cwnd_reno():
    """TCP Reno: SS → CA → 3dupACK → FR → CA → timeout → SS"""
    path = FIG_DIR / "cwnd_reno.png"
    # Build stepwise points in MSS units vs RTT index
    # Start: cwnd=1, ssthresh=8
    xs, ys = [], []
    t = 0
    cwnd = 1.0
    ssthresh = 8.0
    phase_marks = []

    def add_rtt(c):
        nonlocal t
        xs.append(t)
        ys.append(c)
        t += 1

    add_rtt(cwnd)
    # Slow start until ssthresh
    while cwnd < ssthresh:
        cwnd = min(cwnd * 2, ssthresh)
        add_rtt(cwnd)
    phase_marks.append((t - 0.5, "慢启动→拥塞避免", cwnd + 0.8))
    # Congestion avoidance linear to 14
    while cwnd < 14:
        cwnd += 1
        add_rtt(cwnd)
    # 3 dup ACK at W=14
    W = cwnd
    ssthresh = W / 2
    cwnd = ssthresh + 3  # FR entry
    add_rtt(cwnd)
    phase_marks.append((t - 0.5, "3×DupACK\n快速恢复", cwnd + 1.2))
    # FR: inflate a bit then new ACK -> CA at ssthresh
    for _ in range(2):
        cwnd += 1
        add_rtt(cwnd)
    cwnd = ssthresh
    add_rtt(cwnd)
    phase_marks.append((t - 0.5, "新ACK\n进入CA", cwnd + 0.8))
    # CA again to 12
    while cwnd < 12:
        cwnd += 1
        add_rtt(cwnd)
    # Timeout
    ssthresh = cwnd / 2
    cwnd = 1
    add_rtt(cwnd)
    phase_marks.append((t - 0.5, "超时\n慢启动", cwnd + 1.5))
    # SS again to ssthresh
    while cwnd < ssthresh:
        cwnd = min(cwnd * 2, ssthresh)
        add_rtt(cwnd)
    while cwnd < ssthresh + 3:
        cwnd += 1
        add_rtt(cwnd)

    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(xs, ys, "-o", color="#2b6cb0", lw=2, markersize=4)
    # ssthresh lines approx
    ax.axhline(8, color="#ed8936", ls="--", lw=1, alpha=0.7, label="初始 ssthresh≈8")
    ax.axhline(7, color="#9f7aea", ls=":", lw=1, alpha=0.6, label="3dup后 ssthresh=W/2")
    for x, lab, y in phase_marks:
        ax.annotate(lab, xy=(x, y if y < 16 else 15), fontsize=8,
                    ha="center", color="#744210",
                    bbox=dict(boxstyle="round,pad=0.2", fc="#fefcbf", ec="#d69e2e", alpha=0.9))
    ax.set_xlabel("时间（RTT 序号）")
    ax.set_ylabel("cwnd（MSS）")
    ax.set_title("TCP Reno 拥塞窗口 cwnd 变化示意（慢启动 / 拥塞避免 / 快速恢复 / 超时）")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)
    ax.set_ylim(0, 18)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_cwnd_tahoe_vs_reno():
    path = FIG_DIR / "tahoe_reno.png"

    def grow_to_loss():
        xs, ys = [], []
        t, c, thr = 0, 1.0, 8.0
        xs.append(t)
        ys.append(c)
        while c < thr:
            c *= 2
            t += 1
            xs.append(t)
            ys.append(c)
        while c < 16:
            c += 1
            t += 1
            xs.append(t)
            ys.append(c)
        return xs, ys, t, c

    def tahoe():
        xs, ys, t, c = grow_to_loss()
        thr = 8.0
        c = 1.0
        t += 1
        xs.append(t)
        ys.append(c)
        while c < thr:
            c *= 2
            t += 1
            xs.append(t)
            ys.append(min(c, thr))
        c = thr
        while c < 12:
            c += 1
            t += 1
            xs.append(t)
            ys.append(c)
        return xs, ys

    def reno():
        xs, ys, t, c = grow_to_loss()
        thr = 8.0
        c = thr + 3
        t += 1
        xs.append(t)
        ys.append(c)
        c += 1
        t += 1
        xs.append(t)
        ys.append(c)
        c = thr
        t += 1
        xs.append(t)
        ys.append(c)
        while c < 14:
            c += 1
            t += 1
            xs.append(t)
            ys.append(c)
        return xs, ys

    xt, yt = tahoe()
    xr, yr = reno()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    axes[0].plot(xt, yt, "-o", color="#c53030", markersize=3.5, lw=1.8)
    axes[0].set_title("TCP Tahoe（丢包一律慢启动）")
    axes[0].set_xlabel("RTT")
    axes[0].set_ylabel("cwnd (MSS)")
    loss_t = xt[yt.index(16)]
    axes[0].axvline(loss_t, color="gray", ls="--", alpha=0.5)
    axes[0].text(loss_t + 0.2, 15, "丢包", fontsize=8)
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(xr, yr, "-o", color="#2b6cb0", markersize=3.5, lw=1.8)
    axes[1].set_title("TCP Reno（3×DupACK→快速恢复）")
    axes[1].set_xlabel("RTT")
    loss_idx = yr.index(16)
    axes[1].axvline(xr[loss_idx], color="gray", ls="--", alpha=0.5)
    axes[1].text(xr[loss_idx] + 0.2, 15, "3×DupACK", fontsize=8)
    axes[1].grid(True, alpha=0.3)
    fig.suptitle("Tahoe 与 Reno 在丢包后的 cwnd 对比", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path

def fig_aimd_fairness():
    path = FIG_DIR / "aimd_fair.png"
    fig, ax = plt.subplots(figsize=(5.5, 5.2))
    R = 10
    # fairness line x=y, efficiency x+y=R
    ax.plot([0, R], [0, R], "--", color="#38a169", label="公平线 x=y")
    ax.plot([0, R], [R, 0], "-", color="#e53e3e", label="效率线 x+y=R")
    # AIMD trajectory from (2,7)
    pts = [(2, 7)]
    x, y = 2.0, 7.0
    for _ in range(6):
        # AI until hit efficiency
        while x + y < R - 0.05:
            x += 0.4
            y += 0.4
            pts.append((x, y))
        # MD
        x *= 0.5
        y *= 0.5
        pts.append((x, y))
    xs, ys = zip(*pts)
    ax.plot(xs, ys, "-o", color="#2b6cb0", markersize=4, lw=1.5, label="AIMD 轨迹")
    ax.scatter([R / 2], [R / 2], s=80, c="#d69e2e", zorder=5, label="公平最优点")
    ax.set_xlim(0, R)
    ax.set_ylim(0, R)
    ax.set_xlabel("连接1 吞吐量")
    ax.set_ylabel("连接2 吞吐量")
    ax.set_title("AIMD 公平性（两连接共享带宽 R）")
    ax.legend(fontsize=8, loc="upper right")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_flow_window():
    path = FIG_DIR / "flow_window.png"
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("流量控制：接收窗口与发送约束", fontsize=12)
    # buffer bar
    ax.broken_barh([(1, 6)], (1.5, 1.2), facecolors="#fc8181", edgecolors="#c53030")
    ax.broken_barh([(7, 8)], (1.5, 1.2), facecolors="#68d391", edgecolors="#276749")
    ax.broken_barh([(15, 3)], (1.5, 1.2), facecolors="#a0aec0", edgecolors="#4a5568")
    ax.text(4, 2.1, "已收未读\n占用", ha="center", va="center", fontsize=9)
    ax.text(11, 2.1, "RcvWindow\n可用空间", ha="center", va="center", fontsize=9)
    ax.text(16.5, 2.1, "空闲", ha="center", va="center", fontsize=9)
    ax.text(10, 0.6, "RcvWindow = RcvBuffer − (LastByteRcvd − LastByteRead)\n约束：LastByteSent − LastByteAcked ≤ min(RcvWindow, cwnd)",
            ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


# ===================== KNOWLEDGE PDF =====================

KNOWLEDGE_ITEMS = []  # count


def add_item(story, S, text):
    KNOWLEDGE_ITEMS.append(text)
    story.append(Paragraph(f"• {text}", S["bullet"]))


def build_knowledge():
    S = styles()
    story = []
    story.append(Paragraph("计算机网络 · 知识清单", S["title"]))
    story.append(Paragraph("第三讲（3）：TCP 连接管理、流量控制与拥塞控制", S["meta"]))
    story.append(Paragraph("依据课件：第三讲_传输层(3)连接管理、流量与拥塞控制.pptx（共69页）", S["meta"]))
    story.append(Spacer(1, 8))

    # 0 overview
    story.append(Paragraph("〇、总览与回顾", S["h1"]))
    add_item(story, S, "TCP 服务模型：点到点、全双工、可靠有序字节流（不保留报文边界）。")
    add_item(story, S, "所需机制：连接建立、可靠传输、流量控制、拥塞控制。")
    add_item(story, S, "本讲结构：TCP 报文格式 → 连接管理 → 流量控制 → 拥塞控制（Reno）。")

    story.append(Paragraph("一、TCP 报文格式与序号", S["h1"]))
    story.append(Paragraph("1.1 首部关键字段", S["h2"]))
    add_item(story, S, "源/目的端口、序号、确认号、首部长度、标志位（SYN/ACK/FIN/RST 等）、接收窗口、校验和、紧急指针、选项。")
    add_item(story, S, "发送序号：本段数据载荷第一个字节在字节流中的序号。")
    add_item(story, S, "确认序号：期望接收的下一个字节序号（累积确认）。")
    story.append(Paragraph("1.2 重要选项", S["h2"]))
    add_item(story, S, "MSS：段中最大数据字节数；建连时协商，以太网常见 1460。")
    add_item(story, S, "窗口比例因子 window scale：实际窗口 = window size × 2^scale。")
    add_item(story, S, "SACK：选择确认，指出缺失字节区间（相对纯累积确认的改进）。")
    story.append(Paragraph("1.3 序号举例（课件）", S["h2"]))
    add_item(story, S, "A→B 发字符‘C’：seq=42，ack=79；B 回送‘C’：seq=79，ack=43；A 再发纯 ACK：ack=80。")

    story.append(Paragraph("二、TCP 连接管理", S["h1"]))
    story.append(Paragraph("2.1 建连目标", S["h2"]))
    add_item(story, S, "双方同意建立连接；初始化参数（起始序号、MSS 等）。")
    story.append(Paragraph("2.2 两次握手为何不足", S["h2"]))
    add_item(story, S, "不可靠网络存在延迟变化、重传、乱序；两次握手无法让服务器确认“客户端仍在线”。")
    add_item(story, S, "失败根因：客户端确认服务器在线，但服务器未确认客户端也在线（旧 SYN 迟到等）。")
    story.append(Paragraph("2.3 三次握手", S["h2"]))
    add_item(story, S, "① 客户发 SYN（SYN=1,ACK=0,seq=x），无数据。")
    add_item(story, S, "② 服务器发 SYNACK（SYN=ACK=1,seq=y,ack=x+1），分配缓存/变量。")
    add_item(story, S, "③ 客户发 ACK（SYN=0,ACK=1,ack=y+1），可带数据；客户端分配资源。")
    add_item(story, S, "状态：客户 CLOSED→SYN_SENT→ESTAB；服务器 LISTEN→SYN_RCVD→ESTAB。")
    story.append(img_flow(fig_three_way_handshake(), 15.5 * cm))
    story.append(Paragraph("图：三次握手时序（学习材料生成）", S["caption"]))
    story.append(Paragraph("2.4 起始序号（ISN）选择", S["h2"]))
    add_item(story, S, "不能固定从 0：新旧连接序号可能重叠，旧重传被误收。")
    add_item(story, S, "不能简单随机且差值小：仍可能重叠。")
    add_item(story, S, "早期：基于时钟计数器最低 32 位（ΔT≈4μs）保证单调；现代：密码学哈希/序号池随机抽取。")
    story.append(Paragraph("2.5 四次挥手关闭连接", S["h2"]))
    add_item(story, S, "任一方可主动关闭；FIN=1；FIN 需确认；发 FIN 后不能再发数据，仍可收数据与回 ACK。")
    add_item(story, S, "四次：两端各自发 FIN 并各自确认；优化：FIN 与 ACK 可合并。")
    add_item(story, S, "主动方 TIME_WAIT（约 2MSL）：防止最后 ACK 丢失。")
    add_item(story, S, "异常：丢包重传；对端下线则重试若干次后放弃或等待重建（依 OS）。")
    story.append(img_flow(fig_four_way_teardown(), 15.5 * cm))
    story.append(Paragraph("图：四次挥手时序", S["caption"]))
    story.append(Paragraph("2.6 安全相关", S["h2"]))
    add_item(story, S, "SYN 洪泛：伪造源 IP 大量 SYN 不完成第三次握手，半连接表耗尽；SYN 超时典型 30–120s。")
    add_item(story, S, "FIN 扫描：无服务→ACK+RST；有服务（RFC）→无响应；部分实现（如早期 Microsoft）总返回 RST。")
    add_item(story, S, "SYN 扫描：有服务→SYNACK；无服务→RST；无响应→可能防火墙丢弃外网 SYN。")

    story.append(Paragraph("三、TCP 流量控制", S["h1"]))
    story.append(Paragraph("3.1 动机", S["h2"]))
    add_item(story, S, "接收缓存：应用未及时读走则可能溢出；发送方调节速率避免溢出。")
    add_item(story, S, "UDP 不保证交付、溢出即丢，故无流量控制；GBN/SR 理想假设立即交付上层，与 TCP 不同。")
    story.append(Paragraph("3.2 接收窗口", S["h2"]))
    add_item(story, S, "RcvWindow = RcvBuffer − (LastByteRcvd − LastByteRead)。")
    add_item(story, S, "发送约束：LastByteSent − LastByteAcked ≤ RcvWindow；窗口为 0 必须停发。")
    story.append(img_flow(fig_flow_window(), 15 * cm))
    story.append(Paragraph("图：接收窗口示意", S["caption"]))
    story.append(Paragraph("3.3 零窗口与探测", S["h2"]))
    add_item(story, S, "触发发送条件：应用调用 / 超时重传 / 收到数据回 ACK；停发后接收方难自发通告。")
    add_item(story, S, "零窗口探测：坚持定时器超时后发探测段（序号为上一数据段最后字节序号）；仍为零则重启定时器。")
    story.append(Paragraph("3.4 糊涂窗口综合症（SWS）", S["h2"]))
    add_item(story, S, "发送快、消费慢 → 微小窗口通告 + 极短报文，浪费带宽。")
    add_item(story, S, "接收方 Clark：显著增大（≥ min(½缓存, MSS)）才通告非零；可结合推迟 ACK（≤500ms，至少每隔一段正常确认）。")
    add_item(story, S, "发送方 Nagle：首段立即发；有未确认则缓存；达 MSS 且窗口够或全部确认后再发。优：自适应；缺：增延迟，与延迟确认叠加更差。")
    story.append(Paragraph("3.5 小结", S["h2"]))
    add_item(story, S, "接收端显式通告窗口 + 显著增加才更新；发送端受 RcvWindow 限制并用 Nagle 定发送时机。")

    story.append(Paragraph("四、TCP 拥塞控制", S["h1"]))
    story.append(Paragraph("4.1 概念对比", S["h2"]))
    add_item(story, S, "拥塞：短时过多分组 → 延迟升、吞吐降甚至趋 0；措施是减少进入网络的分组。")
    add_item(story, S, "流量控制防接收端溢出；拥塞控制防网络过载。")
    add_item(story, S, "后果：丢包、延迟、重传与无用转发浪费资源，“进得多、出得少”。")
    story.append(Paragraph("4.2 两类方法", S["h2"]))
    add_item(story, S, "网络内部：显式反馈（拥塞指示比特、速率指示、ECN 等）。")
    add_item(story, S, "端到端：无网络反馈，凭丢包/延迟推断；传统 TCP 采用此法。")
    story.append(Paragraph("4.3 感知与限速", S["h2"]))
    add_item(story, S, "感知：超时 或 3 个重复 ACK 视为丢包事件。")
    add_item(story, S, "限速：LastByteSent−LastByteAcked ≤ cwnd；同时仍 ≤ RcvWindow。")
    story.append(Paragraph("4.4 AIMD 与三阶段", S["h2"]))
    add_item(story, S, "乘性减：丢包后 cwnd 减半（≥1MSS）；加性增：每 RTT +1MSS → 锯齿。")
    add_item(story, S, "实际由慢启动、拥塞避免、快速恢复近似实现 AIMD。")
    add_item(story, S, "慢启动：cwnd=1MSS 起，每 ACK +1MSS（约每 RTT 加倍），至丢包或达 ssthresh。")
    add_item(story, S, "拥塞避免：cwnd≥ssthresh 时线性增，每 ACK 增 MSS×(MSS/cwnd)（约每 RTT +1MSS）。")
    add_item(story, S, "超时 vs 3×DupACK：超时更严重→cwnd=1MSS 慢启动；3×DupACK 说明网络尚有一定能力→快速恢复。")
    story.append(Paragraph("4.5 Tahoe 与 Reno", S["h2"]))
    add_item(story, S, "Tahoe：慢启动+拥塞避免+3×DupACK 判丢；不区分超时与 3×DupACK，一律慢启动。")
    add_item(story, S, "Reno：增加快速恢复。3×DupACK：ssthresh=cwnd/2，cwnd=ssthresh+3，进 FR；新 ACK 后 cwnd=ssthresh 进 CA；超时：ssthresh=cwnd/2，cwnd=1MSS，慢启动。")
    add_item(story, S, "FR：继续收重复 ACK → cwnd+1MSS；收新 ACK → 降至 ssthresh 进 CA；超时同前。")
    story.append(img_flow(fig_cwnd_reno(), 16 * cm))
    story.append(Paragraph("图：TCP Reno 的 cwnd 变化示意", S["caption"]))
    story.append(img_flow(fig_cwnd_tahoe_vs_reno(), 16 * cm))
    story.append(Paragraph("图：Tahoe 与 Reno 丢包后对比", S["caption"]))
    story.append(Paragraph("4.6 发送端事件表（Reno 要点）", S["h2"]))
    add_item(story, S, "SS 收新 ACK：cwnd+=MSS，超过 ssthresh 转 CA。")
    add_item(story, S, "CA 收新 ACK：cwnd+=MSS×(MSS/cwnd)。")
    add_item(story, S, "SS/CA 遇 3×DupACK：ssthresh=cwnd/2，cwnd=ssthresh+3，进 FR。")
    add_item(story, S, "SS/CA 超时：ssthresh=cwnd/2，cwnd=1MSS，进 SS。")
    story.append(Paragraph("4.7 吞吐与公平性", S["h2"]))
    add_item(story, S, "忽略慢启动，丢包时吞吐≈W/RTT，减半后≈W/(2RTT)，平均≈0.75 W/RTT。")
    add_item(story, S, "公平目标：K 条 TCP 共享瓶颈 R，各得约 R/K；AIMD 趋向公平线与效率线交点。")
    add_item(story, S, "RTT/MSS 不同或应用多开并行连接会破坏应用间公平（例：11 条可得约 0.55R）。")
    story.append(img_flow(fig_aimd_fairness(), 11 * cm))
    story.append(Paragraph("图：AIMD 公平性示意", S["caption"]))
    story.append(Paragraph("4.8 思考", S["h2"]))
    add_item(story, S, "TCP 功能更全≠处处优于 UDP；需考虑如何避免 UDP 压制 TCP。")

    story.append(Paragraph("五、易混点与记忆要点", S["h1"]))
    add_item(story, S, "三次握手防旧 SYN；四次挥手因全双工各自关闭；TIME_WAIT 保最后 ACK。")
    add_item(story, S, "RcvWindow 管对端缓存；cwnd 管网络；发送取二者较小约束。")
    add_item(story, S, "慢启动其实“相对早期无控”更慢，但对新连接是指数探测。")
    add_item(story, S, "3×DupACK ≠ 超时严重程度；Reno 用快速恢复区分处理。")
    add_item(story, S, "阅读教材：3.5、3.6、3.7。")

    story.append(Spacer(1, 12))
    story.append(Paragraph(f"【统计】本知识清单条目数：{len(KNOWLEDGE_ITEMS)}", S["note"]))

    out = OUT_DIR / "知识清单.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title="知识清单-连接管理流量与拥塞控制",
    )
    doc.build(story)
    return out, len(KNOWLEDGE_ITEMS)


# ===================== QUIZ PDF =====================

def build_quiz():
    S = styles()
    # generate figs used in answers
    f_hs = fig_three_way_handshake()
    f_td = fig_four_way_teardown()
    f_cw = fig_cwnd_reno()
    f_tr = fig_cwnd_tahoe_vs_reno()
    f_aimd = fig_aimd_fairness()

    story = []
    story.append(Paragraph("计算机网络 · 测试题（含答案详解）", S["title"]))
    story.append(Paragraph("第三讲（3）：连接管理、流量控制与拥塞控制", S["meta"]))
    story.append(Paragraph("题目在前 · 答案详解在后 · 画图题答案含插图", S["meta"]))
    story.append(Spacer(1, 10))

    # ----- QUESTIONS -----
    story.append(Paragraph("第一部分　试题", S["h1"]))

    story.append(Paragraph("一、单项选择题（每题 2 分，共 10 题）", S["h2"]))
    mcq = [
        ("【易】TCP 三次握手中，服务器在收到 SYN 后发送的报文通常称为：",
         ["A. FIN", "B. SYNACK", "C. RST", "D. 纯数据段"]),
        ("【易】流量控制的主要目标是：",
         ["A. 防止网络路由器过载", "B. 防止接收端缓存溢出", "C. 提高公平性", "D. 减小 RTT"]),
        ("【易】拥塞控制中，发送方限制未确认数据量的变量是：",
         ["A. RcvWindow", "B. MSS", "C. cwnd", "D. ssthresh 仅此即可"]),
        ("【中】慢启动阶段，每收到一个新 ACK，cwnd 通常增加：",
         ["A. 1 字节", "B. 1 个 MSS", "C. cwnd/2", "D. RTT 毫秒数"]),
        ("【中】TCP Reno 收到 3 个重复 ACK 后，进入：",
         ["A. 立即 CLOSED", "B. 快速恢复", "C. 仅 TIME_WAIT", "D. 零窗口探测"]),
        ("【中】零窗口探测依赖的定时器是：",
         ["A. 重传定时器", "B. 坚持定时器（Persistent Timer）", "C. 2MSL 定时器", "D. keepalive 必选"]),
        ("【难】下列关于起始序号的说法正确的是：",
         ["A. 必须从 0 开始", "B. 随意随机即可，无需考虑重叠", "C. 须避免新旧连接序号重叠", "D. 只能由服务器指定"]),
        ("【难】超时与 3×DupACK 相比：",
         ["A. 严重程度相同，处理必须相同", "B. 超时通常反映更严重拥塞", "C. 3×DupACK 必须把 cwnd 置 1", "D. 超时进入快速恢复"]),
        ("【难】平均吞吐近似 0.75W/RTT 的前提侧重：",
         ["A. 只统计慢启动", "B. 忽略慢启动、近似 AIMD 锯齿", "C. 仅 UDP", "D. 必须有 ECN"]),
        ("【难】SYN 洪泛攻击的关键问题是服务器：",
         ["A. 不为 SYN 分配任何状态", "B. 为半连接分配资源并长时间等待 ACK", "C. 立即进入 TIME_WAIT", "D. 关闭所有端口"]),
    ]
    for i, (q, opts) in enumerate(mcq, 1):
        story.append(Paragraph(f"{i}. {q}", S["q"]))
        for o in opts:
            story.append(Paragraph(o, S["opt"]))

    story.append(Paragraph("二、多项选择题（每题 3 分，共 4 题；少选/错选不得分）", S["h2"]))
    mq = [
        ("【中】下列属于重要 TCP 选项的有：",
         ["A. MSS", "B. window scale", "C. SACK", "D. ARP 硬件类型"]),
        ("【中】关闭连接时正确的描述有：",
         ["A. FIN 需要被确认", "B. 发出 FIN 后仍可发送新数据载荷", "C. FIN 与 ACK 可以合并", "D. 可出现四次挥手"]),
        ("【难】可减轻糊涂窗口综合症的手段包括：",
         ["A. Clark 策略", "B. Nagle 算法", "C. 接收方推迟 ACK（受限）", "D. 取消一切窗口通告"]),
        ("【难】关于 TCP Reno 正确的有：",
         ["A. 超时：cwnd=1MSS 并慢启动", "B. 3×DupACK：可进快速恢复", "C. FR 中新 ACK 后常回到拥塞避免", "D. Tahoe 比 Reno 多了快速恢复"]),
    ]
    for i, (q, opts) in enumerate(mq, 1):
        story.append(Paragraph(f"{i}. {q}", S["q"]))
        for o in opts:
            story.append(Paragraph(o, S["opt"]))

    story.append(Paragraph("三、判断题（每题 1 分，共 8 题；正确打√，错误打×并改错要点）", S["h2"]))
    tf = [
        "【易】TCP 是全双工的点到点字节流服务。",
        "【易】确认号表示“已经正确收到的最后一个字节”的序号。",
        "【中】两次握手在不可靠网络中总是足够建立可靠连接。",
        "【中】RcvWindow=0 时发送方必须停止发送（可用探测除外）。",
        "【中】慢启动阶段 cwnd 随 RTT 近似指数增长。",
        "【难】TCP Tahoe 在 3×DupACK 时进入快速恢复。",
        "【难】AIMD 有助于多连接共享瓶颈时趋向公平。",
        "【难】应用建立多条并行 TCP 一定保证应用间带宽公平。",
    ]
    for i, t in enumerate(tf, 1):
        story.append(Paragraph(f"{i}. {t}", S["q"]))

    story.append(Paragraph("四、填空题（每空 1 分，共 10 空）", S["h2"]))
    fill = [
        "1. 实际接收窗口大小 = window size × 2^____。",
        "2. RcvWindow = RcvBuffer − (LastByteRcvd − ____)。",
        "3. 发送方还需满足 LastByteSent−LastByteAcked ≤ ____（拥塞窗口）。",
        "4. 当 cwnd < ssthresh 时处于____阶段；当 cwnd ≥ ssthresh 时处于____阶段。",
        "5. Reno 遇 3×DupACK：ssthresh = cwnd/2，cwnd = ____ + 3。",
        "6. 主动关闭方在发送最后 ACK 后进入____状态，等待约 2MSL。",
        "7. 忽略慢启动时，长期 TCP 平均吞吐近似 ____ × W/RTT。",
        "8. 拥塞避免中每收到一个 ACK，cwnd 约增加 MSS×(MSS/____)。",
        "9. SYN 扫描若收到 RST，通常表明目标端口____（有/无）服务监听。",
    ]
    for t in fill:
        story.append(Paragraph(t, S["q"]))

    story.append(Paragraph("五、简答题（每题 6 分，共 4 题）", S["h2"]))
    sa = [
        "1. 【易】简述三次握手每一步的标志位与序号/确认号作用。",
        "2. 【中】为何需要零窗口探测？坚持定时器如何工作？",
        "3. 【中】比较流量控制与拥塞控制的目标与主要机制。",
        "4. 【难】说明超时与 3 个重复 ACK 所反映的网络状况差异，以及 Reno 的不同处理。",
    ]
    for t in sa:
        story.append(Paragraph(t, S["q"]))

    story.append(Paragraph("六、计算题（每题 8 分，共 2 题）", S["h2"]))
    story.append(Paragraph(
        "1. 【中】设 MSS=1460B，某时刻 cwnd=14600B 且处于拥塞避免。连续收到 10 个新 ACK（假定期间无丢包、窗口允许）。"
        "请估算 cwnd 大约增加多少字节？并写出每 ACK 的增量公式。", S["q"]))
    story.append(Paragraph(
        "2. 【难】忽略慢启动。某连接丢包时拥塞窗口为 W（字节），RTT 恒定。求锯齿 AIMD 下平均吞吐量表达式（单位：字节/秒），并说明 W/RTT 与 W/(2RTT) 的含义。", S["q"]))

    story.append(Paragraph("七、画图题（每题 10 分，共 3 题）【答题纸请画图；评分看关键标注】", S["h2"]))
    story.append(Paragraph(
        "1. 【核心】画出 TCP 三次握手时序图：标明客户端/服务器、SYN/SYNACK/ACK、seq/ack 示意，并标注主要状态（LISTEN、SYN_SENT、SYN_RCVD、ESTABLISHED）。", S["q"]))
    story.append(Paragraph(
        "2. 【核心】画出 TCP 四次挥手时序图：标明 FIN/ACK 四步（可注明 FIN+ACK 合并）、TIME_WAIT 与 2MSL 的含义。", S["q"]))
    story.append(Paragraph(
        "3. 【核心】设初始 cwnd=1MSS，ssthresh=8MSS。经历：慢启动→拥塞避免至 cwnd=14 时发生 3×DupACK（Reno）→快速恢复→回到拥塞避免→之后超时。"
        "请画出 cwnd 随 RTT 变化的曲线，并标注各阶段与 ssthresh 变化要点。", S["q"]))

    story.append(Paragraph("八、论述题（每题 12 分，共 2 题）", S["h2"]))
    story.append(Paragraph(
        "1. 【难】论述“为什么需要三次握手而不是两次”，并结合旧 SYN、序号初始化说明三次握手如何避免两次握手失败情形。"
        "评分要点：问题场景、失败根因、三次握手对应机制、ISN 相关一点即可。", S["q"]))
    story.append(Paragraph(
        "2. 【难】从 AIMD 出发论述 TCP 公平性：两连接同参数共享瓶颈时如何趋向公平；并分析 RTT 不同或多并行连接破坏公平的情况。"
        "评分要点：效率线/公平线、加性增与乘性减几何直觉、反例各至少一。", S["q"]))

    story.append(PageBreak())
    # ----- ANSWERS -----
    story.append(Paragraph("第二部分　答案与详解", S["h1"]))

    story.append(Paragraph("一、单选答案", S["h2"]))
    mcq_ans = [
        ("B", "服务器回复 SYN+ACK，课件称 SYNACK，并给出己方起始序号、确认客户序号。"),
        ("B", "流量控制防止接收缓存溢出；拥塞控制才针对网络。"),
        ("C", "cwnd 限制已发送未确认数据；同时也受 RcvWindow 约束。"),
        ("B", "慢启动：每 ACK +1MSS，约等于每 RTT 加倍。"),
        ("B", "Reno 对 3×DupACK 进入快速恢复；超时才回到慢启动。"),
        ("B", "课件：收到零窗口后启动坚持定时器，超时发零窗口探测。"),
        ("C", "核心是避免新旧连接序号重叠；从 0 或不当随机都有风险。"),
        ("B", "超时说明传输能力很差；3×DupACK 说明仍有一定传输能力。"),
        ("B", "课件推导忽略慢启动，取峰 W/RTT 与谷 W/2RTT 平均得 0.75W/RTT。"),
        ("B", "半连接占用资源且 SYN 超时很长，导致无法服务正常客户。"),
    ]
    for i, (a, exp) in enumerate(mcq_ans, 1):
        story.append(Paragraph(f"{i}. 答案：{a}。解析：{exp}", S["ans"]))

    story.append(Paragraph("二、多选答案", S["h2"]))
    story.append(Paragraph("1. ABC。D 属 ARP，非 TCP 选项。MSS/scale/SACK 均为课件所列重要选项。", S["ans"]))
    story.append(Paragraph("2. ACD。发 FIN 后不能再发送数据（仍可 ACK）；FIN 需确认；可合并；标准为四次挥手。", S["ans"]))
    story.append(Paragraph("3. ABC。Clark、Nagle、推迟 ACK 均为对策；取消窗口通告会使流量控制失效。", S["ans"]))
    story.append(Paragraph("4. ABC。D 错：是 Reno 在 Tahoe 基础上增加快速恢复，不是 Tahoe 更多。", S["ans"]))

    story.append(Paragraph("三、判断答案", S["h2"]))
    tf_ans = [
        "√。课件 TCP 概述：点到点、全双工、可靠有序字节流。",
        "×。确认号是期望接收的下一个字节序号，不是“已收最后字节”本身。",
        "×。不可靠网络下两次握手会失败（如旧 SYN）；需要三次。",
        "√。窗口为 0 必须停发；之后用零窗口探测恢复。",
        "√。慢启动指数增大（每 ACK +MSS ≈ 每 RTT 加倍）。",
        "×。Tahoe 不区分，一律慢启动；快速恢复是 Reno 增加的。",
        "√。课件强调公平性来自 AIMD。",
        "×。多并行连接可使该应用占更多带宽，破坏应用间公平。",
    ]
    for i, a in enumerate(tf_ans, 1):
        story.append(Paragraph(f"{i}. {a}", S["ans"]))

    story.append(Paragraph("四、填空答案", S["h2"]))
    story.append(Paragraph(
        "1. window scale（窗口比例因子）　2. LastByteRead　3. cwnd　"
        "4. 慢启动；拥塞避免　5. ssthresh（或 cwnd/2）　6. TIME_WAIT　"
        "7. 0.75　8. cwnd　9. 无", S["ans"]))
    story.append(Paragraph("解析：均直接对应课件公式与 Reno/扫描定义。第5空填 Threshold/ssthresh 均可，指减半后的阈值。", S["note"]))

    story.append(Paragraph("五、简答参考", S["h2"]))
    story.append(Paragraph(
        "1. ①客户 SYN=1,ACK=0,seq=x；②服务器 SYN=ACK=1,seq=y,ack=x+1 并分配资源；"
        "③客户 ACK，ack=y+1，可带数据。作用：双方同意建连并交换起始序号。", S["ans"]))
    story.append(Paragraph(
        "2. 发送方因零窗口停发后，接收方缺少“收到数据→回 ACK”触发，可能无法主动通告非零窗口。"
        "故发送方用坚持定时器周期发探测段，接收方在响应中通告当前窗口。", S["ans"]))
    story.append(Paragraph(
        "3. 流量控制：不超过接收端处理/缓存能力，机制为 RcvWindow 通告。"
        "拥塞控制：不超过网络能力，机制为端到端推断丢包并调节 cwnd（慢启动/CA/FR 等）。", S["ans"]))
    story.append(Paragraph(
        "4. 超时：网络很差→ssthresh=cwnd/2，cwnd=1MSS，慢启动。"
        "3×DupACK：仍有一定能力→进快速恢复（cwnd=ssthresh+3），新 ACK 后以 ssthresh 进 CA。", S["ans"]))

    story.append(Paragraph("六、计算详解", S["h2"]))
    story.append(Paragraph(
        "1. 公式：每 ACK 增量 Δ = MSS×(MSS/cwnd)。初始 cwnd=14600，MSS=1460，故 MSS/cwnd=0.1，"
        "每 ACK 约增 146 字节。10 个 ACK 约增 1460 字节（约 1MSS）。"
        "注：严格说 cwnd 逐渐变大，增量略减，课件以“约一个 MSS”为理解目标。", S["ans"]))
    story.append(Paragraph(
        "2. 丢包时吞吐 ≈ W/RTT；乘性减后 ≈ W/(2RTT)；长期平均 ≈ (W/RTT + W/(2RTT))/2 = 0.75 W/RTT。", S["ans"]))

    story.append(Paragraph("七、画图题参考图（评分看关键标注是否齐全）", S["h2"]))
    story.append(Paragraph("1. 三次握手参考图：", S["ans"]))
    story.append(img_flow(f_hs, 15.5 * cm))
    story.append(Paragraph("要点：三步报文、seq/ack、状态迁移、第三次可带数据。", S["note"]))

    story.append(Paragraph("2. 四次挥手参考图：", S["ans"]))
    story.append(img_flow(f_td, 15.5 * cm))
    story.append(Paragraph("要点：两端各自 FIN+各自 ACK；可合并；TIME_WAIT/2MSL 防最后 ACK 丢失。", S["note"]))

    story.append(Paragraph("3. Reno cwnd 变化参考图：", S["ans"]))
    story.append(img_flow(f_cw, 16 * cm))
    story.append(Paragraph("补充对比（Tahoe vs Reno）：", S["ans"]))
    story.append(img_flow(f_tr, 16 * cm))
    story.append(Paragraph(
        "要点：SS 指数→CA 线性；3×DupACK 后 FR（不是直接降到 1）；超时才回到 1MSS 慢启动；标注 ssthresh。", S["note"]))

    story.append(Paragraph("八、论述评分要点与参考", S["h2"]))
    story.append(Paragraph(
        "1. 参考：不可靠网络有延迟/重传/乱序；两次握手下服务器可能因旧 SYN 建连而客户不知情；"
        "失败根因是单向确认在线。三次握手让双方都确认对方到达与序号；ISN 选择避免新旧连接序号重叠。"
        "（建议结构：场景→缺陷→三次如何补上→序号一句）", S["ans"]))
    story.append(Paragraph(
        "2. 参考：效率线 x+y=R，公平线 x=y；AI 沿斜率 1 靠近，MD 射向原点，反复逼近交点。"
        "RTT/MSS 不同则增速不同；多开并行 TCP 使单应用多占份额（课件 11 条→0.55R）。", S["ans"]))
    story.append(img_flow(f_aimd, 10 * cm))
    story.append(Paragraph("图：AIMD 公平性辅助示意", S["caption"]))

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "【题量统计】单选10 + 多选4 + 判断8 + 填空题9题(10空) + 简答4 + 计算2 + 画图3 + 论述2 = 42 题（填空按题计为9，若按空为10）。",
        S["note"]))

    out = OUT_DIR / "测试题_含答案.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title="测试题含答案-连接管理流量与拥塞控制",
    )
    doc.build(story)
    stats = {
        "单选": 10, "多选": 4, "判断": 8, "填空题": 9, "填空空数": 10,
        "简答": 4, "计算": 2, "画图": 3, "论述": 2,
        "合计题数": 10 + 4 + 8 + 9 + 4 + 2 + 3 + 2,
    }
    return out, stats


def main():
    print("Generating knowledge PDF...")
    kpath, kcount = build_knowledge()
    print("Generating quiz PDF...")
    qpath, stats = build_quiz()
    print("OK")
    print("KNOWLEDGE:", kpath)
    print("K_ITEMS:", kcount)
    print("QUIZ:", qpath)
    print("STATS:", stats)
    # write stats sidecar
    (OUT_DIR / "_stats.txt").write_text(
        f"知识清单: {kpath}\n条目数: {kcount}\n测试题: {qpath}\n题量: {stats}\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
