# -*- coding: utf-8 -*-
"""生成第9讲：连接管理、流量与拥塞控制 — 知识清单.pdf / 测试题_含答案.pdf"""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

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
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if not FONT_PATH:
    raise SystemExit("未找到中文字体")

FONT_NAME = "CNFont"
pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH, subfontIndex=0))

# matplotlib Chinese
try:
    font_manager.fontManager.addfont(FONT_PATH)
except Exception:
    pass
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def styles():
    base = getSampleStyleSheet()
    s = {
        "title": ParagraphStyle(
            "t", parent=base["Title"], fontName=FONT_NAME, fontSize=18, leading=24,
            alignment=TA_CENTER, spaceAfter=12,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName=FONT_NAME, fontSize=14, leading=20,
            spaceBefore=14, spaceAfter=8, textColor=colors.HexColor("#1a365d"),
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName=FONT_NAME, fontSize=12, leading=17,
            spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#2c5282"),
        ),
        "h3": ParagraphStyle(
            "h3", parent=base["Heading3"], fontName=FONT_NAME, fontSize=11, leading=15,
            spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2d3748"),
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=15,
            alignment=TA_JUSTIFY, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14,
            leftIndent=12, spaceAfter=2,
        ),
        "item": ParagraphStyle(
            "item", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14,
            leftIndent=8, spaceAfter=3,
        ),
        "q": ParagraphStyle(
            "q", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=15,
            spaceBefore=6, spaceAfter=3,
        ),
        "opt": ParagraphStyle(
            "opt", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=14,
            leftIndent=18, spaceAfter=1,
        ),
        "ans": ParagraphStyle(
            "ans", parent=base["Normal"], fontName=FONT_NAME, fontSize=10, leading=15,
            spaceBefore=4, spaceAfter=2, textColor=colors.HexColor("#1a202c"),
        ),
        "meta": ParagraphStyle(
            "meta", parent=base["Normal"], fontName=FONT_NAME, fontSize=9, leading=13,
            textColor=colors.HexColor("#4a5568"), alignment=TA_CENTER, spaceAfter=8,
        ),
        "tag": ParagraphStyle(
            "tag", parent=base["Normal"], fontName=FONT_NAME, fontSize=9, leading=12,
            textColor=colors.HexColor("#c05621"), spaceAfter=2,
        ),
        "sep": ParagraphStyle(
            "sep", parent=base["Normal"], fontName=FONT_NAME, fontSize=11, leading=16,
            alignment=TA_CENTER, spaceBefore=10, spaceAfter=10,
            textColor=colors.HexColor("#744210"),
        ),
    }
    return s


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def bullets(items, st):
    return [P(f"• {it}", st["bullet"]) for it in items]


# ========== figures ==========
def fig_three_way_handshake(path: Path):
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("TCP 三次握手时序图", fontsize=13, pad=8)
    ax.plot([2, 2], [1, 9], color="#2b6cb0", lw=1.5)
    ax.plot([8, 8], [1, 9], color="#c05621", lw=1.5)
    ax.text(2, 9.4, "客户端", ha="center", fontsize=11, fontweight="bold")
    ax.text(8, 9.4, "服务器", ha="center", fontsize=11, fontweight="bold")
    ax.text(2, 0.55, "CLOSED→SYN_SENT→ESTAB", ha="center", fontsize=8, color="#2b6cb0")
    ax.text(8, 0.55, "LISTEN→SYN_RCVD→ESTAB", ha="center", fontsize=8, color="#c05621")

    # arrows
    def arr(y, label, color="#2d3748"):
        ax.annotate("", xy=(7.85, y), xytext=(2.15, y),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.6))
        ax.text(5, y + 0.28, label, ha="center", fontsize=9, color=color)

    def arr_back(y, label, color="#2d3748"):
        ax.annotate("", xy=(2.15, y), xytext=(7.85, y),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.6))
        ax.text(5, y + 0.28, label, ha="center", fontsize=9, color=color)

    ax.text(1.2, 8.2, "CLOSED", fontsize=8, color="#718096")
    ax.text(8.2, 8.2, "LISTEN", fontsize=8, color="#718096")
    arr(7.4, "① SYN=1, ACK=0, seq=x", "#2b6cb0")
    ax.text(1.0, 6.85, "SYN_SENT", fontsize=8, color="#2b6cb0")
    ax.text(8.2, 6.85, "SYN_RCVD\n(分配缓存/变量)", fontsize=8, color="#c05621")
    arr_back(5.9, "② SYN=1, ACK=1, seq=y, ack=x+1", "#c05621")
    ax.text(0.7, 5.0, "分配缓存/变量", fontsize=8, color="#2b6cb0")
    arr(4.4, "③ SYN=0, ACK=1, ack=y+1\n（可携带数据）", "#2b6cb0")
    ax.text(1.2, 3.2, "ESTABLISHED", fontsize=9, color="#276749", fontweight="bold")
    ax.text(8.2, 3.2, "ESTABLISHED", fontsize=9, color="#276749", fontweight="bold")
    ax.text(5, 1.6, "双方同意建连 + 交换起始序号/MSS等参数", ha="center", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#ebf8ff", edgecolor="#90cdf4"))
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_four_way_teardown(path: Path):
    fig, ax = plt.subplots(figsize=(8.2, 5.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.set_title("TCP 四次挥手（连接释放）时序图", fontsize=13, pad=8)
    ax.plot([2, 2], [1.2, 10], color="#2b6cb0", lw=1.5)
    ax.plot([8, 8], [1.2, 10], color="#c05621", lw=1.5)
    ax.text(2, 10.35, "主动关闭端", ha="center", fontsize=11, fontweight="bold")
    ax.text(8, 10.35, "被动关闭端", ha="center", fontsize=11, fontweight="bold")

    steps = [
        (8.6, "→", "① FIN=1, seq=u", "FIN_WAIT_1", "CLOSE_WAIT"),
        (7.1, "←", "② ACK=1, ack=u+1", "FIN_WAIT_2", "CLOSE_WAIT\n(可继续发数据)"),
        (5.4, "←", "③ FIN=1, seq=w, ack=u+1\n（可与②合并）", "TIME_WAIT", "LAST_ACK"),
        (3.7, "→", "④ ACK=1, ack=w+1", "TIME_WAIT\n等待2MSL防末ACK丢失", "CLOSED"),
    ]
    for y, direction, label, ls, rs in steps:
        if direction == "→":
            ax.annotate("", xy=(7.85, y), xytext=(2.15, y),
                        arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.6))
        else:
            ax.annotate("", xy=(2.15, y), xytext=(7.85, y),
                        arrowprops=dict(arrowstyle="->", color="#c05621", lw=1.6))
        ax.text(5, y + 0.35, label, ha="center", fontsize=9)
        ax.text(1.05, y - 0.15, ls, ha="center", fontsize=7.5, color="#2b6cb0")
        ax.text(8.95, y - 0.15, rs, ha="center", fontsize=7.5, color="#c05621")

    ax.text(2, 1.55, "CLOSED", ha="center", fontsize=9, color="#276749", fontweight="bold")
    ax.text(5, 1.55, "两端各自发FIN并确认对方FIN；发FIN后不可再发数据，但仍可收数据/回ACK",
            ha="center", fontsize=8,
            bbox=dict(boxstyle="round", facecolor="#fffaf0", edgecolor="#f6ad55"))
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_cwnd_reno(path: Path):
    """典型 TCP Reno：慢启动 → 拥塞避免 → 3dupACK快速恢复 → 超时回慢启动"""
    # RTT index, cwnd in MSS
    xs = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
    # start: ss from 1, ssthresh=8, then CA; at RTT=10 3dupACK: ssth=cwnd/2=6, enter FR briefly then CA from 6
    # then timeout at 14 -> cwnd=1
    ys = [1, 2, 4, 8, 9, 10, 11, 12, 13, 14, 7, 8, 9, 10, 1, 2, 4]
    # annotate events
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.plot(xs, ys, "o-", color="#2b6cb0", lw=2, markersize=5)
    ax.axhline(8, color="#ed8936", ls="--", lw=1, label="初始 ssthresh=8 MSS")
    ax.axvline(3.5, color="#9ae6b4", ls=":", lw=1)
    ax.axvline(9.5, color="#fc8181", ls=":", lw=1)
    ax.axvline(13.5, color="#a0aec0", ls=":", lw=1)
    ax.fill_between([0, 3.5], 0, 16, alpha=0.08, color="#48bb78", label="慢启动(SS)")
    ax.fill_between([3.5, 9.5], 0, 16, alpha=0.08, color="#4299e1", label="拥塞避免(CA)")
    ax.fill_between([9.5, 13.5], 0, 16, alpha=0.08, color="#ed8936", label="快速恢复→CA")
    ax.fill_between([13.5, 16], 0, 16, alpha=0.08, color="#e53e3e", label="超时后慢启动")
    ax.annotate("cwnd≥ssthresh\n进入CA", xy=(3, 8), xytext=(0.8, 12),
                fontsize=8, arrowprops=dict(arrowstyle="->", color="#276749"))
    ax.annotate("3个重复ACK\nssthresh=cwnd/2\ncwnd≈ssth+3→FR", xy=(10, 7), xytext=(6.2, 14),
                fontsize=8, arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.annotate("超时\ncwnd=1MSS\n重新慢启动", xy=(14, 1), xytext=(12.2, 6.5),
                fontsize=8, arrowprops=dict(arrowstyle="->", color="#e53e3e"))
    ax.set_xlabel("时间（RTT）")
    ax.set_ylabel("cwnd（MSS）")
    ax.set_title("TCP Reno 拥塞窗口 cwnd 变化示意")
    ax.set_ylim(0, 16)
    ax.set_xlim(0, 16)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_cwnd_tahoe_vs_reno(path: Path):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.0), sharey=True)
    # Tahoe: 3dupACK also go to SS
    xt = list(range(0, 12))
    yt = [1, 2, 4, 8, 9, 10, 11, 1, 2, 4, 8, 9]  # loss at 6->restart
    xr = list(range(0, 12))
    yr = [1, 2, 4, 8, 9, 10, 11, 6.5, 7, 8, 9, 10]  # 3dup at 6 -> FR/halve
    for ax, x, y, title, color in [
        (axes[0], xt, yt, "TCP Tahoe（无快速恢复）", "#e53e3e"),
        (axes[1], xr, yr, "TCP Reno（有快速恢复）", "#2b6cb0"),
    ]:
        ax.plot(x, y, "o-", color=color, lw=2, markersize=4)
        ax.axvline(6, color="#a0aec0", ls="--")
        ax.annotate("3个重复ACK", xy=(6, y[6]), xytext=(3.2, max(y) * 0.85),
                    fontsize=8, arrowprops=dict(arrowstyle="->", color="#718096"))
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("RTT")
        ax.set_ylabel("cwnd (MSS)")
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 13)
    fig.suptitle("丢包（3个重复ACK）时 Tahoe 与 Reno 的 cwnd 对比", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_flow_window(path: Path):
    fig, ax = plt.subplots(figsize=(8.0, 3.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("TCP 流量控制：接收窗口示意", fontsize=12)
    # buffer bar
    ax.add_patch(Rectangle((1, 2.2), 10, 1.2, fill=False, edgecolor="#2d3748", lw=1.5))
    ax.add_patch(Rectangle((1, 2.2), 4.0, 1.2, facecolor="#feb2b2", edgecolor="none"))  # occupied
    ax.add_patch(Rectangle((5, 2.2), 6.0, 1.2, facecolor="#c6f6d5", edgecolor="none"))  # free
    ax.text(3, 2.8, "已占用\nLastByteRcvd−LastByteRead", ha="center", va="center", fontsize=8)
    ax.text(8, 2.8, "RcvWindow（通告给发送方）", ha="center", va="center", fontsize=9)
    ax.text(6, 1.5, "RcvWindow = RcvBuffer − (LastByteRcvd − LastByteRead)",
            ha="center", fontsize=9,
            bbox=dict(boxstyle="round", facecolor="#ebf8ff", edgecolor="#90cdf4"))
    ax.text(6, 0.7, "发送方约束：LastByteSent − LastByteAcked ≤ min(cwnd, RcvWindow)",
            ha="center", fontsize=9)
    ax.text(1, 3.7, "接收缓存 RcvBuffer", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def fig_aimd_fairness(path: Path):
    fig, ax = plt.subplots(figsize=(5.5, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    # efficiency line x+y=10
    ax.plot([0, 10], [10, 0], "k--", lw=1.2, label="满带宽 x+y=R")
    ax.plot([0, 10], [0, 10], color="#48bb78", lw=1.2, label="公平线 x=y")
    # AIMD path: start unequal, AI parallel to y=x slope1? AI both increase -> slope 1
    # path points
    pts = [(2, 6), (3.5, 7.5), (1.75, 3.75), (3.25, 5.25), (1.625, 2.625), (3.5, 4.5),
           (5, 6), (2.5, 3), (4.5, 5), (5, 5)]
    xs, ys = zip(*pts)
    ax.plot(xs, ys, "-o", color="#2b6cb0", lw=2, markersize=4)
    ax.annotate("AIMD 趋向公平点", xy=(5, 5), xytext=(6.2, 3.2),
                fontsize=9, arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.scatter([5], [5], s=80, c="#e53e3e", zorder=5)
    ax.set_xlabel("连接1 吞吐量")
    ax.set_ylabel("连接2 吞吐量")
    ax.set_title("AIMD 公平性示意（两条连接）")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def make_all_figs():
    paths = {
        "handshake": FIG_DIR / "handshake.png",
        "teardown": FIG_DIR / "teardown.png",
        "cwnd_reno": FIG_DIR / "cwnd_reno.png",
        "tahoe_reno": FIG_DIR / "tahoe_reno.png",
        "flow": FIG_DIR / "flow.png",
        "aimd": FIG_DIR / "aimd.png",
    }
    fig_three_way_handshake(paths["handshake"])
    fig_four_way_teardown(paths["teardown"])
    fig_cwnd_reno(paths["cwnd_reno"])
    fig_cwnd_tahoe_vs_reno(paths["tahoe_reno"])
    fig_flow_window(paths["flow"])
    fig_aimd_fairness(paths["aimd"])
    return paths


# ========== knowledge checklist ==========
# Count leaf items for reporting
KNOWLEDGE_ITEMS = []


def add_items(story, st, section_items):
    """section_items: list of str; also accumulate count"""
    for it in section_items:
        KNOWLEDGE_ITEMS.append(it)
        story.append(P(f"□ {it}", st["item"]))


def build_knowledge(figs):
    st = styles()
    story = []
    story.append(P("计算机网络 · 知识清单", st["title"]))
    story.append(P("第三讲（3）：连接管理、流量控制与拥塞控制", st["meta"]))
    story.append(P("依据课件：第三讲_传输层(3)连接管理、流量与拥塞控制.pptx（黄群，2026秋）", st["meta"]))

    # 0 overview
    story.append(P("〇、本讲定位与回顾", st["h1"]))
    story.append(P("TCP 服务模型与所需机制", st["h2"]))
    add_items(story, st, [
        "TCP：一对进程之间的理想字节流管道；点到点、全双工、可靠有序字节流（不保留报文边界）",
        "建连：双方为本次通信建立状态（套接字、缓存、变量等）",
        "可靠传输：流水线发送、检错、丢失重传",
        "流量控制：发送方不使接收方缓存溢出",
        "拥塞控制：发送方不造成网络拥塞",
        "本讲目录：TCP报文格式 → 连接管理 → 流量控制 → 拥塞控制",
    ])

    story.append(P("一、TCP 报文格式与关键字段", st["h1"]))
    story.append(P("1.1 报文段结构要点", st["h2"]))
    add_items(story, st, [
        "TCP 头长度以 4 字节为单位；可含选项字段",
        "发送序号：数据载荷中第一个字节在字节流中的序号",
        "确认序号：期望接收的下一个字节的序号（累积确认语义）",
        "例：A 发‘C’(seq=42, ack=79) → B 回‘C’(seq=79, ack=43) → A 纯ACK(ack=80)",
    ])
    story.append(P("1.2 重要 TCP 选项", st["h2"]))
    add_items(story, st, [
        "MSS（最大段长度）：段中可携带的最大数据字节数；建连时双方声明，常为 1460（以太网相关）",
        "窗口比例因子（window scale）：实际接收窗口 = window size × 2^window scale",
        "SACK（选择确认）：改进累积确认，允许指出缺失字节区间",
    ])

    story.append(P("二、TCP 连接管理", st["h1"]))
    story.append(P("2.1 建连要达成什么", st["h2"]))
    add_items(story, st, [
        "双方都同意建立连接（知晓对方想建连）",
        "初始化连接参数（起始序号、MSS 等）",
    ])
    story.append(P("2.2 为何不能两次握手", st["h2"]))
    add_items(story, st, [
        "不可靠网络：延迟变化大、重传、乱序，两次握手可能失败",
        "失败根因：客户端确认了“服务器在线”，但服务器未确认“客户端也在线”",
        "旧的延迟 SYN 可能让服务器误建连并等待不存在的客户端",
    ])
    story.append(P("2.3 三次握手", st["h2"]))
    add_items(story, st, [
        "① 客户发 SYN（SYN=1,ACK=0），给出客户起始序号 x，无数据；状态 SYN_SENT",
        "② 服务器发 SYNACK（SYN=ACK=1），起始序号 y，ack=x+1；分配缓存与变量；状态 SYN_RCVD",
        "③ 客户发 ACK（SYN=0,ACK=1），ack=y+1；客户分配缓存与变量；可携带数据；双方 ESTABLISHED",
        "状态机：客户 CLOSED→SYN_SENT→ESTAB；服务器 LISTEN→SYN_RCVD→ESTAB",
        "第三次握手使服务器也能确认客户端在线，避免两次握手失败情形",
    ])
    story.append(Image(str(figs["handshake"]), width=15.5 * cm, height=9.8 * cm))
    story.append(P("图：三次握手时序（复习用）", st["meta"]))

    story.append(P("2.4 起始序号（ISN）选择", st["h2"]))
    add_items(story, st, [
        "不能总从 0 开始：同一对套接字上新旧连接序号可能重叠，旧重传会被误收",
        "纯随机也不够：若新旧 ISN 相差不大仍可能重叠",
        "原则：必须避免新旧连接序号重叠",
        "早期：基于时钟的计数器，ΔT≈4μs，取最低 32 位；序号单调增长、回绕时间长",
        "问题：带宽受限、序号可预测可被攻击",
        "现代 OS：密码学哈希、序号池随机抽取",
    ])

    story.append(P("2.5 四次挥手关闭连接", st["h2"]))
    add_items(story, st, [
        "任一方可主动关闭；FIN bit=1；FIN 需被确认",
        "发 FIN 后不能再发数据，但仍可收数据并回 ACK",
        "收到对方 FIN 后知对方不再发数据，己方发完后可安全关闭",
        "四次：两端各自发 FIN，并各自确认对方 FIN；FIN 与 ACK 可合并优化",
        "主动关闭端 TIME_WAIT：等待一段时间，防止最后 ACK 丢失",
        "异常：任一步丢包则重传；对端下线则重试若干次后放弃或等待重建（依 OS）",
    ])
    story.append(Image(str(figs["teardown"]), width=15.5 * cm, height=10.5 * cm))
    story.append(P("图：四次挥手时序（复习用）", st["meta"]))

    story.append(P("2.6 安全相关", st["h2"]))
    add_items(story, st, [
        "SYN 洪泛：伪造源 IP 大量 SYN 不回 ACK；服务器半连接表耗尽（SYN 超时常见 30–120s）",
        "FIN 扫描：发 FIN；ACK+RST→无监听；无响应→有监听（RFC 973）；部分系统（如微软）总回 ACK+RST",
        "SYN 扫描：收 SYNACK→有服务；RST→无服务；无响应→可能防火墙丢弃外网 SYN",
    ])

    story.append(P("三、TCP 流量控制", st["h1"]))
    story.append(P("3.1 动机与对比", st["h2"]))
    add_items(story, st, [
        "接收缓存：TCP 放入数据，应用读取；未及时读完可能导致溢出丢数据",
        "流量控制：调节发送速率，避免接收端缓存溢出",
        "UDP 不保证交付、溢出即丢且不负责，故无流量控制",
        "GBN/SR 教材模型假设按序正确到达即交付上层；TCP 现实中数据可能滞留等待应用读",
    ])
    story.append(P("3.2 接收窗口机制", st["h2"]))
    add_items(story, st, [
        "RcvWindow = RcvBuffer − (LastByteRcvd − LastByteRead)",
        "接收方在报头通告 RcvWindow；发送方：LastByteSent−LastByteAcked ≤ RcvWindow",
        "通告窗口为 0 时，发送方必须停止发送",
    ])
    story.append(Image(str(figs["flow"]), width=15 * cm, height=6.8 * cm))

    story.append(P("3.3 零窗口与非零通告", st["h2"]))
    add_items(story, st, [
        "触发 TCP 传输三条件：应用调用 / 超时重传 / 收到数据反馈 ACK；零窗口后接收方常只剩第三种",
        "死锁风险：发送方停发 → 接收方无数据可触发通告",
        "解决：零窗口探测；坚持定时器（Persistent Timer）超时后发探测段",
        "探测序号：上一段最后一个字节的序号；仍为零则重启坚持定时器",
    ])
    story.append(P("3.4 糊涂窗口综合症与对策", st["h2"]))
    add_items(story, st, [
        "现象：发得快、消费慢 → 微小窗口通告 + 很小数据段，浪费带宽",
        "Clark 接收方策略：零窗口后仅当窗口显著增大才通告（≥ min(缓存一半, MSS)）",
        "可结合推迟确认（最多 500ms，且至少每隔一个段正常确认）",
        "Nagle 发送方策略：新连接可先发小段；有未确认数据则缓存；达 MSS 或收齐确认后再发",
        "Nagle 优点：适应延迟/MSS/发送速度组合；常规不降吞吐；缺点：增延迟（尤其叠加延迟 ACK）",
    ])
    story.append(P("3.5 流量控制小结", st["h2"]))
    add_items(story, st, [
        "接收端：显式窗口通告；零窗口后显著增大才更新；小时可推迟 ACK",
        "发送端：用接收窗口限制未确认字节；用 Nagle 决定发送时机",
    ])

    story.append(P("四、TCP 拥塞控制", st["h1"]))
    story.append(P("4.1 拥塞概念与对比", st["h2"]))
    add_items(story, st, [
        "起因：短时大量分组超出网络处理能力；表现：延迟↑、吞吐↓甚至趋 0",
        "后果：丢包、延迟大；资源浪费在重传与最终丢弃的转发上；负载重而吞吐低",
        "流量控制 vs 拥塞控制：分别不超接收端 / 不超网络处理能力",
        "网络内控制：显式反馈（拥塞比特、速率指示；ATM/X.25；TCP 可有 ECN）",
        "端到端控制：由丢包/延迟推断；传统 TCP 采用",
    ])
    story.append(P("4.2 三大问题与基本机制", st["h2"]))
    add_items(story, st, [
        "感知拥塞：重传定时器超时；或收到 3 个重复 ACK",
        "限速：拥塞窗口 cwnd；LastByteSent−LastByteAcked ≤ cwnd（且 ≤ RcvWindow）",
        "调节策略总体：AIMD——加性增、乘性减；cwnd 呈锯齿状",
        "乘性减：丢包后 cwnd 减半（≥1 MSS）；加性增：无丢包每 RTT +1 MSS",
    ])
    story.append(P("4.3 慢启动 / 拥塞避免 / 快速恢复", st["h2"]))
    add_items(story, st, [
        "慢启动：新建连接 cwnd=1MSS；每收一 ACK，cwnd+=MSS（约每 RTT 加倍）；指数增长",
        "“慢”相对：比无拥塞控制时按接收窗口猛发更慢",
        "拥塞避免：cwnd≥ssthresh 后线性增；每 ACK：cwnd += MSS×(MSS/cwnd)≈每 RTT +1MSS",
        "超时：网络很差 → ssthresh=cwnd/2，cwnd=1MSS，重回慢启动",
        "3 个重复 ACK：仍有一定传输能力 → Reno 进快速恢复",
        "Reno 快速恢复：ssthresh=cwnd/2；cwnd=ssthresh+3；重复 ACK 再 +1MSS；新 ACK 则 cwnd=ssthresh 进 CA",
        "Tahoe：不区分 3dupACK 与超时，都回慢启动；Reno(RFC5681) 增加快速恢复",
    ])
    story.append(Image(str(figs["cwnd_reno"]), width=16 * cm, height=9 * cm))
    story.append(P("图：TCP Reno cwnd 变化示意", st["meta"]))
    story.append(Image(str(figs["tahoe_reno"]), width=16 * cm, height=7 * cm))
    story.append(P("图：Tahoe vs Reno（3 个重复 ACK）", st["meta"]))

    story.append(P("4.4 发送端事件动作表（课件）", st["h2"]))
    add_items(story, st, [
        "SS+新ACK：cwnd+=MSS；若 cwnd>ssthresh → CA",
        "CA+新ACK：cwnd+=MSS×(MSS/cwnd)",
        "SS/CA+3 重复ACK：ssthresh=cwnd/2，cwnd=ssthresh+3，进 Fast Recovery",
        "SS/CA+超时：ssthresh=cwnd/2，cwnd=1MSS，进 Slow Start",
        "收到单个重复ACK：计数，不改 cwnd/ssthresh",
    ])

    story.append(P("4.5 吞吐量与公平性", st["h2"]))
    add_items(story, st, [
        "忽略慢启动，近似 AIMD：丢包时吞吐 W/RTT，减半后 W/(2RTT)，平均约 0.75 W/RTT",
        "公平目标：K 条 TCP 共享带宽 R，各约 R/K；AIMD 促成公平",
        "两条连接：加性增沿斜率1移动，乘性减指向原点，趋向公平点",
        "不同 RTT/MSS、或应用开多条并行 TCP，可能破坏应用间公平（例：11 条可得约 0.55R）",
    ])
    story.append(Image(str(figs["aimd"]), width=11 * cm, height=10.5 * cm))
    story.append(P("图：AIMD 公平性", st["meta"]))

    story.append(P("4.6 思考题（课件）", st["h2"]))
    add_items(story, st, [
        "TCP 有可靠/流量/拥塞控制，UDP 都没有——能否说 TCP 服务一定优于 UDP？",
        "如何阻止 UDP 流量压制 TCP 流量？",
    ])

    story.append(P("五、易混点与记忆要点", st["h1"]))
    add_items(story, st, [
        "三次握手防“半开/陈旧SYN”；四次挥手因全双工两端独立关闭",
        "流量控制看 RcvWindow；拥塞控制看 cwnd；实际发送窗口取二者较小",
        "超时 ≠ 3dupACK：严重程度不同，Reno 处理不同",
        "慢启动是指数，拥塞避免是线性；分界靠 ssthresh",
        "Nagle 与延迟确认叠加可能显著增加交互时延",
        "阅读建议：教材 3.5、3.6、3.7",
    ])

    story.append(Spacer(1, 8))
    story.append(P(f"本清单条目合计：{len(KNOWLEDGE_ITEMS)} 条（含核心概念、机制、对比与易混点）", st["meta"]))
    return story


# ========== tests ==========
def build_tests(figs):
    st = styles()
    story = []
    story.append(P("计算机网络 · 测试题（含答案与详解）", st["title"]))
    story.append(P("第三讲（3）：连接管理、流量控制与拥塞控制", st["meta"]))
    story.append(P("说明：含简单题与难题；题型含单选/多选/判断/填空/简答/计算/画图/论述。先题目后答案。", st["meta"]))

    # ---- QUESTIONS ----
    story.append(P("【第一部分：试题】", st["h1"]))

    story.append(P("一、单项选择题（每题 2 分，共 10 题）", st["h2"]))
    mcq = [
        ("【简单】TCP 三次握手中，服务器在收到 SYN 后回复的报文通常称为：",
         ["A. FINACK", "B. SYNACK", "C. RST", "D. PSHACK"], "简单"),
        ("【简单】发送方进行流量控制时，未确认数据量应不超过：",
         ["A. 仅 cwnd", "B. 仅 RTT", "C. 接收方通告的 RcvWindow", "D. 仅 MSS"], "简单"),
        ("【简单】TCP Reno 在超时后通常将 cwnd 置为：",
         ["A. cwnd/2", "B. ssthresh", "C. 1 MSS", "D. RcvWindow"], "简单"),
        ("【简单】下列哪项属于端到端拥塞控制的典型依据？",
         ["A. 路由器直接下发发送速率", "B. 丢包与延迟（超时/3个重复ACK）",
          "C. ARP 表大小", "D. DNS TTL"], "简单"),
        ("【难】两次握手建立连接失败的根本原因更接近：",
         ["A. 无法交换 MSS", "B. 客户端确认服务器在线，但服务器未确认客户端在线",
          "C. 无法设置窗口比例因子", "D. 无法使用 SACK"], "难"),
        ("【难】关于起始序号选择，课件结论是：",
         ["A. 必须从 0 开始以便调试", "B. 完全随机即可保证永不重叠",
          "C. 必须避免新旧连接序号重叠", "D. 只需保证奇偶不同"], "难"),
        ("【难】Clark 策略中，“窗口显著增加”通常指达到：",
         ["A. 任意 1 字节", "B. 缓存一半或一个 MSS（取较小）",
          "C. 整个 RcvBuffer", "D. 2 个 cwnd"], "难"),
        ("【难】TCP Tahoe 与 Reno 的主要差别在于 Reno 增加了：",
         ["A. 慢启动", "B. 拥塞避免", "C. 用 3 个重复 ACK 判丢包", "D. 快速恢复"], "难"),
        ("【难】快速恢复中，若继续收到同一序号的重复 ACK，cwnd 通常：",
         ["A. 置 1 MSS", "B. 每次增加 1 MSS", "C. 减半", "D. 不变"], "难"),
        ("【难】忽略慢启动时，长期 TCP 连接平均吞吐近似为：",
         ["A. W/RTT", "B. W/(2RTT)", "C. 0.75 W/RTT", "D. 2W/RTT"], "难"),
    ]
    for i, (q, opts, tag) in enumerate(mcq, 1):
        story.append(P(f"{i}. {q}", st["q"]))
        for o in opts:
            story.append(P(o, st["opt"]))

    story.append(P("二、多项选择题（每题 3 分，共 4 题；少选/错选不得分）", st["h2"]))
    mq = [
        ("【简单】TCP 建连需要确定的事项包括：",
         ["A. 双方同意建立连接", "B. 初始化序号、MSS 等参数",
          "C. 必须先交换全部应用数据", "D. 必须关闭原有 UDP 套接字"]),
        ("【难】下列关于 SYN 洪泛的叙述正确的是：",
         ["A. 攻击者常伪造源 IP 发大量 SYN 却不完成三次握手",
          "B. 服务器为半连接分配资源，超时可达数十秒量级",
          "C. 其本质是耗尽服务器半连接相关资源",
          "D. 属于应用层 HTTP 缓存投毒"]),
        ("【难】发送方限制未确认数据量时，需要同时考虑：",
         ["A. cwnd（拥塞控制）", "B. RcvWindow（流量控制）",
          "C. 以太网最小帧长强制等于 MSS", "D. DNS 递归查询次数"]),
        ("【难】下列哪些情形可能破坏“应用之间”的带宽公平？",
         ["A. 各连接 RTT/MSS 差异很大", "B. 某应用并行建立大量 TCP 连接",
          "C. 两条参数相同的 TCP 长期按 AIMD 竞争", "D. 仅存在一条 TCP 独占链路"]),
    ]
    for i, (q, opts) in enumerate(mq, 1):
        story.append(P(f"{i}. {q}", st["q"]))
        for o in opts:
            story.append(P(o, st["opt"]))

    story.append(P("三、判断题（每题 2 分，共 8 题；正确√错误×）", st["h2"]))
    tf = [
        "【简单】TCP 是全双工、点到点的可靠有序字节流服务。",
        "【简单】UDP 也必须实现与 TCP 相同的接收窗口流量控制。",
        "【简单】发 FIN 之后，该端仍可发送新的应用数据。",
        "【难】确认序号表示“已经正确收到的最后一个字节的序号”。",
        "【难】收到 3 个重复 ACK 与超时反映的拥塞严重程度相同，故 Reno 处理完全相同。",
        "【难】慢启动阶段 cwnd 的增长相对“无拥塞控制按接收窗口发送”更慢。",
        "【难】Nagle 算法在有未确认数据时会把后续小数据先缓存。",
        "【难】TIME_WAIT 的一个重要作用是防范最后的 ACK 丢失带来的异常。",
    ]
    for i, t in enumerate(tf, 1):
        story.append(P(f"{i}. {t}", st["q"]))

    story.append(P("四、填空题（每空 2 分，共 8 空）", st["h2"]))
    fill = [
        "【简单】实际接收窗口大小 = window size × 2^（________）。",
        "【简单】RcvWindow = RcvBuffer − (LastByteRcvd − ________)。",
        "【难】拥塞避免中，每收到一个 ACK，近似 cwnd = cwnd + MSS×(________)。",
        "【难】区分慢启动与拥塞避免的阈值变量是 ________。",
        "【难】Reno 在 3 个重复 ACK 时：ssthresh = cwnd/2，并将 cwnd 设为 ________。",
        "【难】发送方收到零窗口通告后，可启动 ________ 定时器以发送零窗口探测。",
        "【难】AIMD 中，A 表示 ________，MD 表示 ________。（两空）",
    ]
    for i, t in enumerate(fill, 1):
        story.append(P(f"{i}. {t}", st["q"]))

    story.append(P("五、简答题（每题 6–8 分）", st["h2"]))
    short = [
        "【简单】简述三次握手每一步的标志位与主要作用。",
        "【简单】为什么 UDP 通常不需要流量控制？",
        "【难】解释“零窗口通告”可能导致的死锁，以及零窗口探测如何打破死锁。",
        "【难】对比超时与 3 个重复 ACK：二者对网络状态的含义及 Reno 的不同处理。",
    ]
    for i, t in enumerate(short, 1):
        story.append(P(f"{i}. {t}", st["q"]))
        story.append(Spacer(1, 18))

    story.append(P("六、计算题（每题 8–10 分）", st["h2"]))
    calc = [
        ("【难】设 MSS=1460B。某时刻 cwnd=14600B，且处于拥塞避免。求：收到 1 个新 ACK 后 cwnd 约增加多少字节？"
         "约收到多少个 ACK 后 cwnd 大约增加 1 个 MSS？"),
        ("【难】某长期 TCP 连接在拥塞避免阶段，丢包瞬间拥塞窗口为 W（字节），RTT 近似恒定。"
         "按课件近似，平均吞吐量如何用 W 与 RTT 表示？若 W=60KB，RTT=40ms，估算平均吞吐（KB/s）。"),
        ("【难】Reno：丢包前 cwnd=20MSS，因 3 个重复 ACK 进入快速恢复。求新的 ssthresh 与进入快速恢复时的 cwnd（MSS）。"
         "若随后是超时而非 3dupACK，cwnd 与 ssthresh 又分别是多少？"),
    ]
    for i, t in enumerate(calc, 1):
        story.append(P(f"{i}. {t}", st["q"]))
        story.append(Spacer(1, 22))

    story.append(P("七、画图题（每题 10–12 分）", st["h2"]))
    story.append(P(
        "1. 【难】画出 TCP 三次握手时序图：标注 SYN/SYNACK/ACK、序号关系（seq=x,y 与 ack=x+1,y+1）及两端主要状态变迁。",
        st["q"]))
    story.append(Spacer(1, 28))
    story.append(P(
        "2. 【难】画出 TCP 四次挥手时序图：标出两次 FIN 与两次 ACK，说明 TIME_WAIT 的目的，并注明 FIN+ACK 可合并。",
        st["q"]))
    story.append(Spacer(1, 28))
    story.append(P(
        "3. 【难】画出 TCP Reno 的 cwnd–时间示意曲线：覆盖慢启动、拥塞避免、3 个重复 ACK（快速恢复）、以及一次超时回到慢启动；标出 ssthresh。",
        st["q"]))
    story.append(Spacer(1, 28))
    story.append(P(
        "4. 【难】在同一坐标系中对比：出现 3 个重复 ACK 时，Tahoe 与 Reno 的 cwnd 变化差异（可用两幅并排图）。",
        st["q"]))
    story.append(Spacer(1, 20))

    story.append(P("八、论述题（每题 12–15 分）", st["h2"]))
    essay = [
        "【难】从“不可靠网络中的陈旧报文/半开连接”角度，论述为何 TCP 采用三次握手而非两次握手；并结合起始序号选择说明如何降低新旧连接混淆。",
        "【难】系统论述 TCP 流量控制与拥塞控制的目标差异、限速变量（RcvWindow vs cwnd）、以及发送方如何综合二者。并说明糊涂窗口综合症的成因与收/发两端对策。",
        "【难】论述 AIMD 如何促进共享瓶颈链路的 TCP 公平性；并分析 RTT/MSS 差异与并行多连接为何会使“应用间公平”失效。最后简要回应：能否说 TCP 一定优于 UDP？",
    ]
    for i, t in enumerate(essay, 1):
        story.append(P(f"{i}. {t}", st["q"]))
        story.append(Spacer(1, 26))

    # ---- ANSWERS ----
    story.append(PageBreak())
    story.append(P("【第二部分：答案与详细解析】", st["h1"]))
    story.append(P("—— 以下为参考答案；画图题给出标准图 ——", st["sep"]))

    story.append(P("一、单选答案", st["h2"]))
    mcq_ans = [
        ("B", "服务器回复 SYNACK（SYN=ACK=1），分配缓存并确认客户 ISN。"),
        ("C", "流量控制直接约束是 RcvWindow；综合发送时还要看 cwnd，但本题问流量控制。"),
        ("C", "超时：ssthresh=cwnd/2，cwnd=1MSS，重新慢启动。"),
        ("B", "传统 TCP 端到端：由超时或 3 个重复 ACK 感知拥塞。"),
        ("B", "课件明确：失败根因是服务器未确认客户端也在线。"),
        ("C", "核心是避免新旧连接序号重叠；从 0 或纯随机都不够。"),
        ("B", "Clark：达到缓存一半或一个 MSS（取较小）才通告。"),
        ("D", "Reno 在 Tahoe 基础上增加快速恢复。"),
        ("B", "快速恢复中继续收到该重复 ACK：cwnd 每次 +1MSS，便于继续发新数据。"),
        ("C", "平均吞吐 ≈ 0.75 W/RTT。"),
    ]
    for i, (a, exp) in enumerate(mcq_ans, 1):
        story.append(P(f"{i}. 答案：{a}。解析：{exp}", st["ans"]))

    story.append(P("二、多选答案", st["h2"]))
    story.append(P("1. AB。建连要双方同意并初始化参数；不必先传完应用数据，也与关闭 UDP 无关。", st["ans"]))
    story.append(P("2. ABC。SYN 洪泛耗尽半连接资源；D 明显不符。", st["ans"]))
    story.append(P("3. AB。有效窗口受 cwnd 与 RcvWindow 共同限制。", st["ans"]))
    story.append(P("4. AB。参数差异与并行多连接破坏应用间公平；C 反而是 AIMD 公平场景；D 无竞争。", st["ans"]))

    story.append(P("三、判断答案", st["h2"]))
    tf_ans = [
        ("√", "课件 TCP 服务模型。"),
        ("×", "UDP 不保证交付，溢出即丢，无需流量控制。"),
        ("×", "发 FIN 后不能再发数据，但仍可收并 ACK。"),
        ("×", "确认号是期望的下一个字节序号，不是“最后已收字节号”。"),
        ("×", "严重程度不同；Reno 对 3dupACK 走快速恢复，对超时回慢启动。"),
        ("√", "相对无拥塞控制按接收窗口猛发，“慢启动”更慢。"),
        ("√", "Nagle：有未确认数据则缓存后续数据。"),
        ("√", "TIME_WAIT 等待以防最后 ACK 丢失。"),
    ]
    for i, (a, exp) in enumerate(tf_ans, 1):
        story.append(P(f"{i}. {a}。{exp}", st["ans"]))

    story.append(P("四、填空答案", st["h2"]))
    fills_a = [
        "window scale（窗口比例因子）",
        "LastByteRead",
        "MSS/cwnd",
        "ssthresh（慢启动阈值）",
        "ssthresh+3（或 cwnd/2+3）",
        "坚持（Persistent）",
        "加性增；乘性减",
    ]
    for i, a in enumerate(fills_a, 1):
        story.append(P(f"{i}. {a}", st["ans"]))

    story.append(P("五、简答参考", st["h2"]))
    story.append(P(
        "1. ①客户 SYN(seq=x)；②服务器 SYNACK(seq=y,ack=x+1) 并分配资源；③客户 ACK(ack=y+1) 并可带数据。"
        "作用：双向确认在线并交换 ISN/参数。", st["ans"]))
    story.append(P(
        "2. UDP 将报文放入接收缓存供应用一次读完；应用慢则溢出丢失且 UDP 不负责，故无流量控制。", st["ans"]))
    story.append(P(
        "3. 窗口为 0 时发送方停发；接收方增大窗口后若无入站数据，可能无法触发通告→死锁。"
        "发送方用坚持定时器发零窗口探测，迫使接收方回带窗口通告。", st["ans"]))
    story.append(P(
        "4. 超时：网络很差→ssthresh=cwnd/2，cwnd=1，慢启动；3dupACK：仍有通路→快速恢复（减半+3 等），"
        "收到新 ACK 后再进拥塞避免。", st["ans"]))

    story.append(P("六、计算参考", st["h2"]))
    story.append(P(
        "1. 增量 = MSS×(MSS/cwnd)=1460×(1460/14600)=146 字节。约 10 个 ACK 后累计约增加 1MSS"
        "（因为 14600/1460=10）。", st["ans"]))
    story.append(P(
        "2. 平均吞吐 ≈ 0.75 W/RTT。W=60KB，RTT=0.04s → 0.75×60/0.04 = 1125 KB/s。", st["ans"]))
    story.append(P(
        "3. 3dupACK：ssthresh=10MSS，cwnd=13MSS（10+3）。超时：ssthresh=10MSS，cwnd=1MSS。", st["ans"]))

    story.append(P("七、画图题参考图", st["h2"]))
    story.append(P("1. 三次握手标准图：", st["ans"]))
    story.append(Image(str(figs["handshake"]), width=15.5 * cm, height=9.8 * cm))
    story.append(P(
        "采分点：三条报文方向与标志；seq/ack 关系；状态 SYN_SENT/SYN_RCVD/ESTAB；服务器在②分配资源。",
        st["ans"]))

    story.append(P("2. 四次挥手标准图：", st["ans"]))
    story.append(Image(str(figs["teardown"]), width=15.5 * cm, height=10.5 * cm))
    story.append(P(
        "采分点：两次 FIN+两次 ACK；FIN 后不再发数据；TIME_WAIT 防末 ACK 丢失；可合并 FIN+ACK。",
        st["ans"]))

    story.append(P("3. Reno cwnd 变化标准图：", st["ans"]))
    story.append(Image(str(figs["cwnd_reno"]), width=16 * cm, height=9 * cm))
    story.append(P(
        "采分点：SS 指数、CA 线性、3dupACK 后进入 FR/减半、超时回 cwnd=1；标 ssthresh。",
        st["ans"]))

    story.append(P("4. Tahoe vs Reno 对比图：", st["ans"]))
    story.append(Image(str(figs["tahoe_reno"]), width=16 * cm, height=7 * cm))
    story.append(P(
        "采分点：同样在 3dupACK 处，Tahoe 回到慢启动（骤降到 1），Reno 减半后快速恢复/CA。",
        st["ans"]))

    story.append(P("八、论述题评分要点", st["h2"]))
    story.append(P(
        "1. （12–15分）要点：不可靠网络存在延迟/重传/乱序；两次握手服务器可能因陈旧 SYN 进入半开；"
        "第三次 ACK 让服务器确认客户在线；ISN 不能简单从 0/随意，需防新旧连接序号重叠"
        "（时钟法/现代密码学随机）。结构清楚、联系例子加分。", st["ans"]))
    story.append(P(
        "2. （12–15分）要点：流量控制→接收能力（RcvWindow）；拥塞控制→网络能力（cwnd）；"
        "发送约束取 min；糊涂窗口：微小窗口+小段；Clark + 推迟 ACK；Nagle 聚合发送及利弊。", st["ans"]))
    story.append(P(
        "3. （12–15分）要点：AIMD 加性增沿公平方向、乘性减按比例收缩→趋近公平点；"
        "RTT/MSS 不同、并行多连接破坏应用公平；TCP 与 UDP 服务目标不同，并非绝对优劣；"
        "抑制 UDP 压制需队列管理/限速等（开放讨论）。", st["ans"]))
    story.append(Image(str(figs["aimd"]), width=10 * cm, height=9.5 * cm))
    story.append(P("附图：AIMD 公平性示意（论述题可引用）", st["meta"]))

    # stats note
    story.append(Spacer(1, 10))
    story.append(P(
        "题量统计：单选10 + 多选4 + 判断8 + 填空7题(8空) + 简答4 + 计算3 + 画图4 + 论述3 = 共 43 题。",
        st["meta"]))
    return story


def write_pdf(path: Path, story):
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.6 * cm,
        bottomMargin=1.6 * cm,
        title=path.stem,
    )
    doc.build(story)


def main():
    print("Generating figures...")
    figs = make_all_figs()
    print("Building knowledge checklist...")
    global KNOWLEDGE_ITEMS
    KNOWLEDGE_ITEMS = []
    kn = build_knowledge(figs)
    kn_path = OUT_DIR / "知识清单.pdf"
    write_pdf(kn_path, kn)
    print(f"Wrote {kn_path} items={len(KNOWLEDGE_ITEMS)}")

    print("Building tests...")
    ts = build_tests(figs)
    ts_path = OUT_DIR / "测试题_含答案.pdf"
    write_pdf(ts_path, ts)
    print(f"Wrote {ts_path}")

    # summary file
    summary = OUT_DIR / "_summary.txt"
    summary.write_text(
        "\n".join([
            f"知识清单: {kn_path}",
            f"测试题: {ts_path}",
            f"知识清单条目数: {len(KNOWLEDGE_ITEMS)}",
            "题量: 单选10 多选4 判断8 填空7(8空) 简答4 计算3 画图4 论述3 合计43题",
            f"图: {list(figs.values())}",
        ]),
        encoding="utf-8",
    )
    print(summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
