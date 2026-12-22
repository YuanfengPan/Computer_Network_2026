# -*- coding: utf-8 -*-
"""Generate Socket编程 Tutorial knowledge checklist + exam PDFs."""
from __future__ import annotations

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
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

OUT_DIR = Path(__file__).resolve().parent
FIG_DIR = OUT_DIR / "_figs"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ---------- fonts ----------
FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\msyh.ttc", "MSYH", 0),
    (r"C:\Windows\Fonts\simhei.ttf", "SimHei", None),
    (r"C:\Windows\Fonts\simsun.ttc", "SimSun", 0),
]


def register_fonts():
    font_name = None
    font_path = None
    for path, name, subfont in FONT_CANDIDATES:
        if not os.path.exists(path):
            continue
        try:
            if path.lower().endswith(".ttc"):
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=subfont or 0))
            else:
                pdfmetrics.registerFont(TTFont(name, path))
            font_name = name
            font_path = path
            break
        except Exception as e:
            print("font fail", path, e)
            continue
    if not font_name:
        raise RuntimeError("No Chinese font found")
    # matplotlib
    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "SimHei",
        "SimSun",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False
    if font_path:
        from matplotlib import font_manager

        font_manager.fontManager.addfont(font_path)
        prop = font_manager.FontProperties(fname=font_path)
        plt.rcParams["font.family"] = prop.get_name()
    return font_name


FONT = register_fonts()


def styles():
    base = getSampleStyleSheet()
    s = {}
    s["title"] = ParagraphStyle(
        "CNTitle",
        parent=base["Title"],
        fontName=FONT,
        fontSize=18,
        leading=24,
        alignment=TA_CENTER,
        spaceAfter=12,
    )
    s["h1"] = ParagraphStyle(
        "CNH1",
        parent=base["Heading1"],
        fontName=FONT,
        fontSize=14,
        leading=20,
        spaceBefore=14,
        spaceAfter=8,
        textColor=colors.HexColor("#1a365d"),
    )
    s["h2"] = ParagraphStyle(
        "CNH2",
        parent=base["Heading2"],
        fontName=FONT,
        fontSize=12,
        leading=16,
        spaceBefore=10,
        spaceAfter=6,
        textColor=colors.HexColor("#2c5282"),
    )
    s["body"] = ParagraphStyle(
        "CNBody",
        parent=base["Normal"],
        fontName=FONT,
        fontSize=10,
        leading=15,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    )
    s["item"] = ParagraphStyle(
        "CNItem",
        parent=base["Normal"],
        fontName=FONT,
        fontSize=10,
        leading=14,
        leftIndent=12,
        spaceAfter=2,
    )
    s["code"] = ParagraphStyle(
        "CNCode",
        parent=base["Code"],
        fontName=FONT,
        fontSize=8.5,
        leading=12,
        backColor=colors.HexColor("#f7fafc"),
        borderPadding=4,
        leftIndent=6,
        rightIndent=6,
        spaceBefore=4,
        spaceAfter=6,
    )
    s["q"] = ParagraphStyle(
        "CNQ",
        parent=base["Normal"],
        fontName=FONT,
        fontSize=10.5,
        leading=15,
        spaceBefore=8,
        spaceAfter=4,
    )
    s["ans"] = ParagraphStyle(
        "CNAns",
        parent=base["Normal"],
        fontName=FONT,
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#276749"),
        spaceAfter=4,
        leftIndent=6,
    )
    s["meta"] = ParagraphStyle(
        "CNMeta",
        parent=base["Normal"],
        fontName=FONT,
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#4a5568"),
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    s["note"] = ParagraphStyle(
        "CNNote",
        parent=base["Normal"],
        fontName=FONT,
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#744210"),
        spaceAfter=4,
    )
    return s


S = styles()
PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8)
    canvas.setFillColor(colors.HexColor("#718096"))
    canvas.drawString(MARGIN, 1.2 * cm, "计算机网络 · Socket编程Tutorial")
    canvas.drawRightString(PAGE_W - MARGIN, 1.2 * cm, f"第 {doc.page} 页")
    canvas.setStrokeColor(colors.HexColor("#cbd5e0"))
    canvas.line(MARGIN, 1.5 * cm, PAGE_W - MARGIN, 1.5 * cm)
    canvas.restoreState()


def p(text, style="body"):
    return Paragraph(text.replace("\n", "<br/>"), S[style])


def bullet_list(items, style="item"):
    flow = []
    for it in items:
        flow.append(Paragraph(f"• {it}", S[style]))
    return flow


# ===================== diagrams =====================

def save_fig(name):
    path = FIG_DIR / name
    plt.tight_layout()
    # Use explicit PNG via temporary buffer-safe save; avoid corrupt empty files
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(
        str(path),
        dpi=160,
        bbox_inches="tight",
        facecolor="white",
        format="png",
    )
    plt.close()
    # Validate PNG magic
    magic = path.read_bytes()[:8]
    if magic[:4] != b"\x89PNG":
        raise RuntimeError(f"Invalid PNG written: {path} magic={magic!r}")
    return str(path)


def fig_client_server_model():
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("客户-服务器模型与 Socket 接口位置", fontsize=12, pad=8)

    def box(x, y, w, h, text, fc):
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                facecolor=fc, edgecolor="#2d3748", lw=1.2
            )
        )
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)

    box(0.4, 2.8, 3.2, 1.6, "客户端进程\n(应用层)", "#bee3f8")
    box(6.4, 2.8, 3.2, 1.6, "服务器进程\n(应用层)", "#c6f6d5")
    box(0.4, 0.6, 3.2, 1.4, "操作系统\n传输/网络/链路", "#e2e8f0")
    box(6.4, 0.6, 3.2, 1.4, "操作系统\n传输/网络/链路", "#e2e8f0")
    # sockets
    ax.plot([2.0, 2.0], [2.8, 2.0], color="#c53030", lw=3)
    ax.plot([8.0, 8.0], [2.8, 2.0], color="#c53030", lw=3)
    ax.text(2.25, 2.35, "socket", color="#c53030", fontsize=9, fontweight="bold")
    ax.text(8.25, 2.35, "socket", color="#c53030", fontsize=9, fontweight="bold")
    ax.annotate(
        "", xy=(6.4, 1.3), xytext=(3.6, 1.3),
        arrowprops=dict(arrowstyle="<->", color="#2b6cb0", lw=1.8),
    )
    ax.text(5, 1.55, "Internet", ha="center", fontsize=10, color="#2b6cb0")
    ax.text(
        5, 0.35,
        "应用通过 Socket API 收发数据；内核完成协议处理与报文传输",
        ha="center", fontsize=8, color="#4a5568",
    )
    return save_fig("cs_model.png")


def fig_udp_flow():
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12)
    ax.axis("off")
    ax.set_title("基于 UDP 的套接字通信流程", fontsize=12)

    ax.text(2.2, 11.4, "客户端", ha="center", fontsize=11, fontweight="bold")
    ax.text(7.8, 11.4, "服务端", ha="center", fontsize=11, fontweight="bold")
    ax.plot([2.2, 2.2], [0.6, 11], color="#a0aec0", lw=1)
    ax.plot([7.8, 7.8], [0.6, 11], color="#a0aec0", lw=1)

    steps_c = [
        (10.2, "socket()"),
        (8.6, "sendto(request)"),
        (6.6, "recvfrom(reply)"),
        (4.2, "输出到显示器"),
        (2.0, "close()"),
    ]
    steps_s = [
        (10.2, "socket()"),
        (9.4, "bind()"),
        (8.0, "while(true)"),
        (7.0, "recvfrom()"),
        (5.8, "sendto() 回送"),
        (4.6, "继续服务下一客户"),
        (2.0, "close()"),
    ]
    for y, t in steps_c:
        ax.add_patch(FancyBboxPatch((0.6, y - 0.35), 3.2, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#ebf8ff", edgecolor="#3182ce"))
        ax.text(2.2, y, t, ha="center", va="center", fontsize=8.5)
    for y, t in steps_s:
        ax.add_patch(FancyBboxPatch((6.2, y - 0.35), 3.2, 0.7, boxstyle="round,pad=0.02",
                                    facecolor="#f0fff4", edgecolor="#38a169"))
        ax.text(7.8, y, t, ha="center", va="center", fontsize=8.5)

    ax.annotate("", xy=(7.0, 7.0), xytext=(3.0, 8.6),
                arrowprops=dict(arrowstyle="->", color="#dd6b20", lw=1.5))
    ax.text(5, 8.1, "request", color="#dd6b20", fontsize=8, ha="center")
    ax.annotate("", xy=(3.0, 6.6), xytext=(7.0, 5.8),
                arrowprops=dict(arrowstyle="->", color="#805ad5", lw=1.5))
    ax.text(5, 5.9, "reply", color="#805ad5", fontsize=8, ha="center")
    ax.text(5, 0.25, "无连接：sendto 指定目标；recvfrom 可来自不同客户端",
            ha="center", fontsize=8, color="#4a5568")
    return save_fig("udp_flow.png")


def fig_tcp_flow():
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis("off")
    ax.set_title("基于 TCP 的套接字通信流程", fontsize=12)

    ax.text(2.2, 13.4, "客户端", ha="center", fontsize=11, fontweight="bold")
    ax.text(7.8, 13.4, "服务端", ha="center", fontsize=11, fontweight="bold")
    ax.plot([2.2, 2.2], [0.5, 13], color="#a0aec0", lw=1)
    ax.plot([7.8, 7.8], [0.5, 13], color="#a0aec0", lw=1)

    client = [
        (12.4, "socket()"),
        (11.0, "connect()"),
        (9.0, "write(request)"),
        (7.0, "read(reply)"),
        (4.5, "close() → EOF"),
        (2.5, "exit"),
    ]
    server = [
        (12.4, "socket()"),
        (11.6, "bind()"),
        (10.8, "listen()"),
        (9.8, "accept() → connfd"),
        (8.4, "read / write"),
        (6.2, "close(connfd)"),
        (5.0, "while(true) 下一客户"),
        (2.5, "close(listenfd)"),
    ]
    for y, t in client:
        ax.add_patch(FancyBboxPatch((0.55, y - 0.32), 3.3, 0.64, boxstyle="round,pad=0.02",
                                    facecolor="#ebf8ff", edgecolor="#3182ce"))
        ax.text(2.2, y, t, ha="center", va="center", fontsize=8.2)
    for y, t in server:
        ax.add_patch(FancyBboxPatch((6.15, y - 0.32), 3.3, 0.64, boxstyle="round,pad=0.02",
                                    facecolor="#f0fff4", edgecolor="#38a169"))
        ax.text(7.8, y, t, ha="center", va="center", fontsize=8.2)

    ax.annotate("", xy=(6.3, 10.9), xytext=(3.7, 11.0),
                arrowprops=dict(arrowstyle="->", color="#e53e3e", lw=1.4))
    ax.text(5, 11.25, "三次握手", color="#e53e3e", fontsize=8, ha="center")
    ax.annotate("", xy=(6.3, 8.9), xytext=(3.7, 9.0),
                arrowprops=dict(arrowstyle="->", color="#dd6b20", lw=1.3))
    ax.text(5, 9.25, "数据", color="#dd6b20", fontsize=8, ha="center")
    ax.annotate("", xy=(3.7, 7.0), xytext=(6.3, 7.2),
                arrowprops=dict(arrowstyle="->", color="#805ad5", lw=1.3))
    ax.text(5, 7.4, "回音", color="#805ad5", fontsize=8, ha="center")
    ax.annotate("", xy=(6.3, 4.7), xytext=(3.7, 4.5),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1.2))
    ax.text(5, 4.95, "FIN/EOF", color="#718096", fontsize=8, ha="center")
    return save_fig("tcp_flow.png")


def fig_handshake_socket():
    """三次握手与 socket 调用时序结合图（画图题答案）."""
    fig, ax = plt.subplots(figsize=(9.0, 6.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 14)
    ax.axis("off")
    ax.set_title("三次握手与 Socket API 调用时序", fontsize=12)

    ax.text(2.0, 13.5, "客户端应用 / TCP", ha="center", fontsize=10, fontweight="bold")
    ax.text(10.0, 13.5, "服务器应用 / TCP", ha="center", fontsize=10, fontweight="bold")
    ax.plot([2, 2], [0.8, 13], color="#a0aec0")
    ax.plot([10, 10], [0.8, 13], color="#a0aec0")

    # server prep
    events = [
        (12.3, "L", "socket() → listenfd"),
        (11.6, "L", "bind(IP, port)"),
        (10.9, "L", "listen(backlog)"),
        (10.2, "L", "accept() 阻塞等待"),
        (12.3, "C", "socket() → sockfd"),
        (9.4, "C", "connect() 调用"),
        (8.6, "N", "① SYN seq=x"),
        (7.8, "N", "② SYN+ACK ack=x+1,seq=y"),
        (7.0, "N", "③ ACK ack=y+1"),
        (6.2, "C", "connect() 返回成功"),
        (6.2, "L", "accept() 返回 connfd"),
        (5.2, "C", "write / read 数据交换"),
        (5.2, "L", "read / write 数据交换"),
        (3.8, "C", "close() 发起 FIN"),
        (3.0, "N", "四次挥手 / EOF"),
        (2.2, "L", "close(connfd)"),
    ]
    for y, side, text in events:
        if side == "C":
            ax.add_patch(FancyBboxPatch((0.2, y - 0.28), 3.4, 0.56, boxstyle="round,pad=0.02",
                                        facecolor="#bee3f8", edgecolor="#2b6cb0"))
            ax.text(1.9, y, text, ha="center", va="center", fontsize=7.8)
        elif side == "L":
            ax.add_patch(FancyBboxPatch((8.4, y - 0.28), 3.4, 0.56, boxstyle="round,pad=0.02",
                                        facecolor="#c6f6d5", edgecolor="#276749"))
            ax.text(10.1, y, text, ha="center", va="center", fontsize=7.8)
        else:
            # network arrow between
            pass

    # handshake arrows
    ax.annotate("", xy=(9.5, 8.6), xytext=(2.5, 8.6),
                arrowprops=dict(arrowstyle="->", color="#e53e3e", lw=1.6))
    ax.text(6, 8.85, "① SYN", color="#e53e3e", fontsize=8, ha="center")
    ax.annotate("", xy=(2.5, 7.8), xytext=(9.5, 7.8),
                arrowprops=dict(arrowstyle="->", color="#dd6b20", lw=1.6))
    ax.text(6, 8.05, "② SYN+ACK", color="#dd6b20", fontsize=8, ha="center")
    ax.annotate("", xy=(9.5, 7.0), xytext=(2.5, 7.0),
                arrowprops=dict(arrowstyle="->", color="#38a169", lw=1.6))
    ax.text(6, 7.25, "③ ACK", color="#38a169", fontsize=8, ha="center")

    ax.text(
        6, 1.2,
        "要点：connect() 触发三次握手；accept() 在握手完成后返回新的连接套接字 connfd；\n"
        "listenfd 继续监听；多个连接共用服务器端口，靠四元组区分。",
        ha="center", fontsize=8, color="#4a5568",
    )
    return save_fig("handshake_socket.png")


def fig_listen_accept():
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("listenfd / connfd 与连接队列关系", fontsize=12)

    ax.add_patch(FancyBboxPatch((0.4, 4.6), 3.2, 1.6, boxstyle="round,pad=0.05",
                                facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(2.0, 5.4, "listenfd\n(绑定端口 P)\nlisten(backlog)", ha="center", va="center", fontsize=9)

    ax.add_patch(FancyBboxPatch((4.5, 4.2), 3.5, 2.4, boxstyle="round,pad=0.05",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(6.25, 6.2, "已完成连接队列", ha="center", fontsize=9, fontweight="bold")
    for i, y in enumerate([5.5, 4.85, 4.35]):
        ax.add_patch(Rectangle((4.8, y - 0.22), 2.9, 0.44, facecolor="#fffaf0", edgecolor="#dd6b20"))
        ax.text(6.25, y, f"已握手客户{i+1}", ha="center", va="center", fontsize=8)

    ax.add_patch(FancyBboxPatch((9.0, 4.6), 2.6, 1.6, boxstyle="round,pad=0.05",
                                facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(10.3, 5.4, "accept()\n→ connfd", ha="center", va="center", fontsize=9)

    ax.annotate("", xy=(4.5, 5.4), xytext=(3.6, 5.4),
                arrowprops=dict(arrowstyle="->", color="#718096", lw=1.4))
    ax.annotate("", xy=(9.0, 5.4), xytext=(8.0, 5.4),
                arrowprops=dict(arrowstyle="->", color="#38a169", lw=1.4))

    ax.text(
        6, 2.8,
        "每个 connfd 对应一条连接；多个连接可共用服务器端口 P\n"
        "内核用四元组 (源IP,源端口,目的IP,目的端口) 区分\n"
        "关闭 listenfd 不影响已建立的 connfd",
        ha="center", fontsize=9, color="#2d3748",
    )
    ax.text(6, 1.2, "客户端 connect() ——三次握手——→ 入队 ——accept——→ 应用读写",
            ha="center", fontsize=8.5, color="#4a5568")
    return save_fig("listen_accept.png")


def fig_sockaddr():
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("sockaddr 与 sockaddr_in 关系", fontsize=12)

    # sockaddr
    ax.add_patch(Rectangle((0.5, 3.8), 2.2, 1.2, facecolor="#fed7d7", edgecolor="#c53030"))
    ax.text(1.6, 4.4, "sa_family\n2B", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((2.7, 3.8), 6.5, 1.2, facecolor="#feebc8", edgecolor="#c05621"))
    ax.text(5.95, 4.4, "sa_data[14]  （通用二进制）", ha="center", va="center", fontsize=9)
    ax.text(5, 5.3, "struct sockaddr（API 统一接口 / “父类”）", ha="center", fontsize=9, fontweight="bold")

    # sockaddr_in
    ax.add_patch(Rectangle((0.5, 1.0), 2.2, 1.4, facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(1.6, 1.7, "sin_family\nAF_INET", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((2.7, 1.0), 2.0, 1.4, facecolor="#bee3f8", edgecolor="#2b6cb0"))
    ax.text(3.7, 1.7, "sin_port\n网络序", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((4.7, 1.0), 3.2, 1.4, facecolor="#e9d8fd", edgecolor="#6b46c1"))
    ax.text(6.3, 1.7, "sin_addr\n32位IP", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((7.9, 1.0), 3.0, 1.4, facecolor="#e2e8f0", edgecolor="#4a5568"))
    ax.text(9.4, 1.7, "sin_zero[8]\n填充", ha="center", va="center", fontsize=8)
    ax.text(5.5, 2.7, "struct sockaddr_in（用户初始化 / “子类”）", ha="center", fontsize=9, fontweight="bold")

    ax.annotate("", xy=(5, 3.7), xytext=(5, 2.55),
                arrowprops=dict(arrowstyle="<->", color="#2d3748", lw=1.3))
    ax.text(7.2, 3.2, "强制类型转换后传入 Socket API", fontsize=8, color="#4a5568")
    return save_fig("sockaddr.png")


FIGS = {}


def generate_all_figs():
    """Generate diagrams and re-encode via Pillow for reportlab compatibility."""
    from PIL import Image as PILImage

    # clear old figs
    for old in FIG_DIR.glob("*.png"):
        try:
            old.unlink()
        except OSError:
            pass

    raw = {
        "cs": fig_client_server_model(),
        "udp": fig_udp_flow(),
        "tcp": fig_tcp_flow(),
        "hs": fig_handshake_socket(),
        "la": fig_listen_accept(),
        "sa": fig_sockaddr(),
    }
    for key, path in raw.items():
        p = Path(path)
        im = PILImage.open(p).convert("RGB")
        safe = p.with_name(p.stem + "_safe.png")
        im.save(safe, format="PNG", optimize=True)
        im.close()
        # replace original with safe copy
        p.unlink(missing_ok=True)
        safe.rename(p)
        FIGS[key] = str(p)
    return FIGS


def img(path, width=16.5 * cm):
    return Image(path, width=width, height=width * 0.55)


def img_auto(path, width=16.5 * cm, aspect=0.62):
    return Image(path, width=width, height=width * aspect)


# ===================== knowledge checklist =====================

KNOWLEDGE_SECTIONS = [
    (
        "一、总体目标与客户-服务器模型",
        [
            "网络应用通常由客户程序与服务器程序组成，可运行在不同端系统上并通过网络通信。",
            "P2P 架构中每个程序兼具客户端与服务器端功能。",
            "Socket（套接字）是程序调用网络发送/接收数据的接口；应用控制应用层逻辑，操作系统控制传输层及以下。",
            "样例：回音（echo）服务——客户读键盘→发送；服务器回送；客户显示。",
        ],
        "cs",
        0.48,
    ),
    (
        "二、Socket API 概览",
        [
            "Socket API 于 1981 年在 BSD UNIX 4.1 引入，成为因特网程序标准接口。",
            "应用需显式创建、使用、释放套接字；采用客户-服务器模式：客户主动发起，服务器被动等待。",
            "两类传输服务：不可靠数据报（UDP）；可靠字节流（TCP）。",
            "Linux 中套接字描述符与文件描述符兼容，可用 read/write 收发。",
            "仅有 read/write 不够：还需设置通信类型、本机 IP、端口、对端地址等。",
        ],
        None,
        None,
    ),
    (
        "三、进程标识与地址结构",
        [
            "进程标识 = 主机地址（IP）+ 端口号（port）；端口区分同主机上不同进程。",
            "struct sockaddr：通用地址结构（“虚父类”），sa_family + sa_data[14]；API 统一使用它。",
            "struct sockaddr_in：IPv4 专用——sin_family=AF_INET，sin_port（网络字节序），sin_addr（32位），sin_zero[8]。",
            "用户用 sockaddr_in 初始化，调用 API 时强制转换为 sockaddr*。",
            "常用辅助：bzero/memset 清零；htonl/htons 主机序→网络序；inet_pton 文本IP→二进制。",
        ],
        "sa",
        0.42,
    ),
    (
        "四、核心 API：socket / bind / close",
        [
            "socket(domain, type, protocol)：创建本地套接字，返回 fd；domain 常用 AF_INET；type：SOCK_STREAM(TCP) / SOCK_DGRAM(UDP)；protocol 通常 0。",
            "bind(fd, sa, len)：将本地地址（IP+端口）与 fd 绑定；通常服务器调用；客户可不 bind，由 OS 在约 1024～50000 分配临时端口。",
            "close(fd)：TCP 时发送关闭连接消息并释放资源；UDP 时释放描述符相关内核资源。",
        ],
        None,
        None,
    ),
    (
        "五、UDP 套接字编程",
        [
            "无连接：设置完 fd 后可直接用 sendto/recvfrom，无需 connect/listen/accept。",
            "sendto(fd, buf, n, flags, to, tolen)：在参数中指定目标地址；不保证对端在听。",
            "recvfrom(fd, buf, n, flags, from, fromlen)：接收数据并可选返回发送方地址。",
            "返回值是实际收/发字节数，可能小于请求长度，需循环处理。",
            "服务端典型流程：socket → bind → 循环(recvfrom → sendto) → close。",
            "客户端典型流程：socket →（可选不 bind）→ 循环(sendto → recvfrom) → close；sendto 可自动分配本地端口（getsockname 可查）。",
            "样例代码需注意：课件 Warning——未检查 sendto/recvfrom 返回值。",
        ],
        "udp",
        0.58,
    ),
    (
        "六、TCP 套接字编程",
        [
            "面向连接：可想象为一对套接字之间的封闭管道，字节不丢失且保序。",
            "服务器维护：1 个监听套接字 listenfd + 多个连接套接字 connfd（每连接一个）。",
            "connect(fd, servaddr, len)：客户向服务器发起连接（触发三次握手）。",
            "listen(fd, backlog)：主动套接字变被动，进入监听；backlog 为队列长度。",
            "accept(listenfd, cliaddr, len)：从已完成连接队列取出一个客户，返回临时 connfd；通信结束后 close(connfd)。",
            "并发模式：每 connfd 一进程/线程，主进程继续 accept；循环模式：同一进程串行处理。",
            "典型流程：服务器 socket→bind→listen→循环(accept→读写→close connfd)；客户 socket→connect→读写→close。",
            "read/write 返回值可能小于期望，必须按实际字节数处理（课件 Warning）。",
        ],
        "tcp",
        0.68,
    ),
    (
        "七、bind / listen / accept 对比要点",
        [
            "bind：声明占用某端口（如 HTTP 的 80），绑定到监听描述符。",
            "listen：在已绑定端口上监听连接请求，请求进入队列。",
            "accept：从队列取连接；若接受则分配新 fd（connfd）；多连接各自有 fd，但共用服务器端口。",
            "系统用四元组（源IP、源端口、目的IP、目的端口）区分连接。",
            "提前关闭 listenfd 不影响已建立连接。",
        ],
        "la",
        0.52,
    ),
    (
        "八、读写接口对比与进阶方向",
        [
            "read/write：与文件操作统一接口。",
            "send/recv：面向网络，增加 flags 控制参数。",
            "sendto/recvfrom：UDP 常用；UDP 也可用 read/write 或 send/recv，但需额外指定对端（如先 connect）。",
            "进阶：阻塞/非阻塞；I/O 多路复用（select/poll/epoll）；多线程（pthread）并行处理连接。",
            "推荐阅读：教材 §2.7；Linux man pages；《UNIX 网络编程》。",
        ],
        None,
        None,
    ),
]


API_TABLE = [
    ["API", "主要用途", "典型调用方"],
    ["socket()", "创建套接字，返回 fd", "客户 / 服务器"],
    ["bind()", "绑定本地 IP+端口", "主要服务器"],
    ["listen()", "TCP 进入监听，设 backlog", "TCP 服务器"],
    ["accept()", "取出已连接客户，返回 connfd", "TCP 服务器"],
    ["connect()", "发起 TCP 连接（三次握手）", "TCP 客户"],
    ["sendto()/recvfrom()", "UDP 指定地址收发", "UDP 双方"],
    ["read()/write()\nsend()/recv()", "已关联连接/对端后收发", "TCP（或已 connect 的 UDP）"],
    ["close()", "关闭套接字 / 连接", "双方"],
]


def build_knowledge():
    story = []
    story.append(p("计算机网络 · Socket编程Tutorial", "title"))
    story.append(p("知识清单（对照课件 Turorial_1(a)_Socket编程）", "meta"))
    story.append(
        p(
            "覆盖：客户-服务器与 Socket 位置、Socket API、地址结构、UDP/TCP 流程、"
            "listenfd/connfd、读写接口对比与进阶方向。建议配合回音服务样例代码复习。",
            "note",
        )
    )

    entry_count = 0
    for title, items, fig_key, aspect in KNOWLEDGE_SECTIONS:
        story.append(p(title, "h1"))
        for it in items:
            story.append(p(f"• {it}", "item"))
            entry_count += 1
        if fig_key:
            story.append(Spacer(1, 4))
            story.append(img_auto(FIGS[fig_key], width=16.2 * cm, aspect=aspect or 0.55))
            story.append(Spacer(1, 4))

    story.append(p("九、Socket API 速查表", "h1"))
    data = []
    for row in API_TABLE:
        data.append([Paragraph(c.replace("\n", "<br/>"), S["item"]) for c in row])
    t = Table(data, colWidths=[4.2 * cm, 8.0 * cm, 3.8 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c5282")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), FONT),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#a0aec0")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f7fafc")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    story.append(t)
    entry_count += len(API_TABLE) - 1

    story.append(p("十、UDP 回音服务端关键代码骨架（课件）", "h1"))
    story.append(
        p(
            "sockfd = socket(AF_INET, SOCK_DGRAM, 0); → 填写 servaddr(INADDR_ANY, SERV_PORT); "
            "→ bind; → for(;;){ n=recvfrom(...); sendto(..., n, ...); }",
            "code",
        )
    )
    story.append(p("十一、TCP 回音服务端关键代码骨架（课件）", "h1"))
    story.append(
        p(
            "listenfd = socket(AF_INET, SOCK_STREAM, 0); → bind; → listen(LISTENQ); "
            "→ for(;;){ connfd=accept(...); str_echo(connfd); }  "
            "其中 str_echo：while((n=read)>0) write; 注意 EINTR 重试。",
            "code",
        )
    )
    entry_count += 2

    # checklist self-check
    story.append(p("十二、自检清单（掌握打勾）", "h1"))
    checks = [
        "能画出客户/服务器与 socket 在协议栈中的位置",
        "能说明进程标识为何必须是 IP+端口",
        "能解释 sockaddr 与 sockaddr_in 的“父子”关系及强制转换原因",
        "能默写 UDP 与 TCP 各自的 API 调用顺序",
        "能说明 connect / listen / accept 各自作用及与三次握手的关系",
        "能解释 listenfd 与 connfd 区别、为何多连接可共用服务器端口",
        "知道 read/write/sendto 返回值可能小于请求长度的处理方式",
        "能指出课件样例代码中缺少返回值检查的风险",
    ]
    for c in checks:
        story.append(p(f"☐ {c}", "item"))
        entry_count += 1

    out = OUT_DIR / "知识清单.pdf"
    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=1.6 * cm,
        bottomMargin=2.0 * cm,
        title="Socket编程-知识清单",
        author="计算机网络学习材料",
    )
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return out, entry_count


# ===================== exam =====================

def build_exam():
    story = []
    story.append(p("计算机网络 · Socket编程Tutorial", "title"))
    story.append(p("测试题（含答案与详解）", "meta"))
    story.append(
        p(
            "题型：单选 / 多选 / 判断 / 填空 / 代码填空与改错 / 简答 / 论述 / 画图。"
            "简单题与难题均有；画图题答案含嵌入图。建议先独立作答再对照详解。",
            "note",
        )
    )

    qn = 0

    def qtitle(text, level="简单"):
        nonlocal qn
        qn += 1
        return p(f"第{qn}题 【{level}】{text}", "q")

    # ---- 单选 ----
    story.append(p("第一部分 选择题", "h1"))

    story.append(qtitle("关于 Socket API，下列说法正确的是：", "简单"))
    story.append(p("A. 应用通过 Socket 直接操作物理层网卡驱动<br/>"
                   "B. Socket 是应用调用网络收发数据的接口，传输层及以下由 OS 控制<br/>"
                   "C. 只有服务器需要创建套接字<br/>"
                   "D. Socket 只能用于 TCP", "item"))
    story.append(p("【答案】B<br/>【详解】课件强调 socket 是进程间网络通信接口；应用控制应用层，OS 控制传输及以下。双方都要 socket()；可走 TCP 或 UDP。", "ans"))

    story.append(qtitle("创建 IPv4 TCP 套接字的正确调用是：", "简单"))
    story.append(p("A. socket(AF_INET, SOCK_DGRAM, 0)<br/>"
                   "B. socket(AF_INET, SOCK_STREAM, 0)<br/>"
                   "C. socket(AF_UNIX, SOCK_STREAM, 0)<br/>"
                   "D. socket(AF_INET6, SOCK_RAW, 0)", "item"))
    story.append(p("【答案】B<br/>【详解】AF_INET 表示 IPv4；SOCK_STREAM 表示 TCP 字节流；protocol 通常为 0。", "ans"))

    story.append(qtitle("关于 bind()，正确的是：", "简单"))
    story.append(p("A. 只有客户端必须调用 bind<br/>"
                   "B. 服务器通常 bind 本地 IP+端口；客户可不 bind，由 OS 分配临时端口<br/>"
                   "C. bind 用于建立 TCP 连接<br/>"
                   "D. bind 返回新的连接套接字描述符", "item"))
    story.append(p("【答案】B<br/>【详解】bind 绑定本地地址；TCP 连接由 connect/accept 完成；accept 才返回 connfd。", "ans"))

    story.append(qtitle("下列哪一组最符合典型 TCP 服务器启动顺序？", "中等"))
    story.append(p("A. socket → listen → bind → accept<br/>"
                   "B. socket → bind → listen → accept<br/>"
                   "C. socket → connect → bind → listen<br/>"
                   "D. bind → socket → accept → listen", "item"))
    story.append(p("【答案】B<br/>【详解】必须先创建 fd，再 bind 端口，再 listen，最后循环 accept。", "ans"))

    story.append(qtitle("（多选）关于 listenfd 与 connfd，正确的有：", "较难"))
    story.append(p("A. listenfd 用于监听，通常一个<br/>"
                   "B. 每个已接受连接对应一个 connfd<br/>"
                   "C. 多个 connfd 必须使用不同的服务器端口号<br/>"
                   "D. 关闭 listenfd 后，已建立的 connfd 上连接立即全部失效<br/>"
                   "E. 内核可用四元组区分共用服务器端口的多条连接", "item"))
    story.append(p("【答案】A、B、E<br/>【详解】多连接共用服务器端口，靠四元组区分；课件明确：提前关闭监听描述符不影响已建立连接。故 C、D 错。", "ans"))

    story.append(qtitle("UDP 服务端用同一个 sockfd 为多客户服务，主要因为：", "中等"))
    story.append(p("A. UDP 自动多线程<br/>"
                   "B. 无连接，recvfrom 可得不同来源地址，sendto 按地址回送即可<br/>"
                   "C. accept 会为每个客户创建新 fd<br/>"
                   "D. bind 会绑定所有客户端地址", "item"))
    story.append(p("【答案】B<br/>【详解】课件 UDP 流程：recvfrom 消息可来自不同客户端；sendto 一次服务后继续循环。", "ans"))

    # ---- 判断 ----
    story.append(p("第二部分 判断题（正确打√，错误打×并改正）", "h1"))

    story.append(qtitle("同一主机上可以用“仅主机 IP 地址”唯一标识一个进程。", "简单"))
    story.append(p("【答案】×<br/>【详解】同主机可能有许多进程，必须用 IP + 端口号标识。", "ans"))

    story.append(qtitle("struct sockaddr_in 可看作 sockaddr 的“子类”，调用 API 时通常强制转换为 sockaddr*。", "简单"))
    story.append(p("【答案】√<br/>【详解】用户结构化填写 sockaddr_in，OS/API 统一用 sockaddr 处理多种地址族。", "ans"))

    story.append(qtitle("TCP 的 connect() 成功返回时，三次握手一定已经完成。", "中等"))
    story.append(p("【答案】√<br/>【详解】connect 会触发并等待握手完成（成功时）；随后服务器端 accept 才能取到该连接。", "ans"))

    story.append(qtitle("对 TCP 套接字调用 close()，仅释放本地描述符，不会向对端发送关闭相关报文。", "中等"))
    story.append(p("【答案】×<br/>【详解】课件：TCP 的 close 会引起向远程发送关闭连接的消息；UDP 的 close 主要释放内核资源。", "ans"))

    # ---- 填空 ----
    story.append(p("第三部分 填空题", "h1"))

    story.append(qtitle("进程标识由 ______ 与 ______ 共同组成。", "简单"))
    story.append(p("【答案】主机地址（IP）；端口号（port number）", "ans"))

    story.append(qtitle("socket() 中 type 取 ______ 表示 TCP，取 ______ 表示 UDP。", "简单"))
    story.append(p("【答案】SOCK_STREAM；SOCK_DGRAM", "ans"))

    story.append(qtitle("TCP 服务器中，______ 套接字等待连接；______ 套接字用于与某个客户交换数据。", "简单"))
    story.append(p("【答案】监听（listenfd）；连接/临时（connfd）", "ans"))

    story.append(qtitle("listen() 的 backlog 参数含义是 ______。", "中等"))
    story.append(p("【答案】监听队列（已完成/待接受连接队列）的最大长度", "ans"))

    story.append(qtitle("课件指出客户程序通常不调用 bind()，操作系统会在大约 ______ 到 ______ 之间分配端口号。", "中等"))
    story.append(p("【答案】1024；50000（课件原文区间）", "ans"))

    # ---- 代码填空 / 改错 ----
    story.append(p("第四部分 代码填空与改错", "h1"))

    story.append(qtitle("补全 UDP 回音服务器关键步骤（每空一词或一调用）：", "中等"))
    story.append(
        p(
            "sockfd = ______(AF_INET, SOCK_DGRAM, 0);<br/>"
            "servaddr.sin_addr.s_addr = htonl(______);<br/>"
            "servaddr.sin_port = htons(SERV_PORT);<br/>"
            "______(sockfd, (struct sockaddr*)&amp;servaddr, sizeof(servaddr));<br/>"
            "for(;;){ n = ______(...); sendto(sockfd, mesg, n, 0, ...); }",
            "code",
        )
    )
    story.append(
        p(
            "【答案】socket；INADDR_ANY；bind；recvfrom<br/>"
            "【详解】INADDR_ANY 表示接受任意本机网卡地址上的报文；UDP 服务器必须 bind 知名端口以便客户找到。",
            "ans",
        )
    )

    story.append(qtitle("指出下列 TCP 客户端片段中的错误（至少两处）并改正：", "较难"))
    story.append(
        p(
            "sockfd = socket(AF_INET, SOCK_STREAM, 0);<br/>"
            "servaddr.sin_family = AF_INET;<br/>"
            "servaddr.sin_port = SERV_PORT;  /* 未转换字节序 */<br/>"
            "inet_pton(AF_INET, argv[1], &amp;servaddr.sin_addr);<br/>"
            "listen(sockfd, 5);  /* ??? */<br/>"
            "connect(sockfd, (struct sockaddr*)&amp;servaddr, sizeof(servaddr));<br/>"
            "write(sockfd, buf, strlen(buf));",
            "code",
        )
    )
    story.append(
        p(
            "【答案要点】① sin_port 应使用 htons(SERV_PORT)；② 客户端不应 listen，应直接 connect；"
            "③ 建议 bzero/memset 清零 servaddr；④ 生产代码应检查 socket/connect/write 返回值。<br/>"
            "【详解】listen 是服务器把套接字变为被动监听；客户主动方用 connect 发起握手。",
            "ans",
        )
    )

    story.append(qtitle("课件 TCP 服务端 accept 后得到 connfd。下列说法与代码意图相符的填空：connfd 是______描述符；它______（分配/不分配）新的服务器端口。", "较难"))
    story.append(
        p(
            "【答案】临时/连接；不分配<br/>"
            "【详解】课件注释：只是分配新的描述符，但不分配端口；仍使用监听时的服务器端口，靠四元组区分连接。",
            "ans",
        )
    )

    # ---- 简答 ----
    story.append(p("第五部分 简答题", "h1"))

    story.append(qtitle("比较 read/write、send/recv、sendto/recvfrom 的适用场景。", "中等"))
    story.append(
        p(
            "【答案】read/write：与文件统一的基本读写接口，常用于已连接 TCP（或已关联对端的套接字）。"
            "send/recv：面向网络，增加 flags。"
            "sendto/recvfrom：UDP 常用，发送/接收时携带对端地址；UDP 也可用 read/write/send/recv，但需额外指定目标/来源（如先 connect）。",
            "ans",
        )
    )

    story.append(qtitle("为什么服务器可以用“一个端口 + 多个 connfd”同时服务多个 TCP 客户？", "较难"))
    story.append(
        p(
            "【答案】每个连接由四元组唯一标识。多客户源 IP/源端口不同，即使目的端口同为服务器端口，内核也能把报文分派到不同 connfd。"
            "accept 为每条已建立连接返回独立 fd，应用按 fd 读写即可。",
            "ans",
        )
    )

    story.append(qtitle("说明回音服务中，客户 read 返回 0 通常意味着什么？服务端 str_echo 为何要处理 EINTR？", "较难"))
    story.append(
        p(
            "【答案】TCP 上 read 返回 0 表示对端关闭连接（EOF）。课件客户端若读到 0 会报 server terminated prematurely。"
            "EINTR 表示被信号中断的慢系统调用，属于可恢复错误，应重试 read，避免误判为致命失败。",
            "ans",
        )
    )

    # ---- 论述 ----
    story.append(p("第六部分 论述题", "h1"))

    story.append(qtitle("从“无连接 vs 面向连接”论述 UDP 与 TCP Socket 编程在调用序列、可靠性与服务器结构上的差异，并各举回音服务为例。", "难"))
    story.append(
        p(
            "【答案要点】<br/>"
            "1) 调用序列：UDP 为 socket→(bind)→sendto/recvfrom→close；TCP 服务器为 socket→bind→listen→accept→read/write→close(connfd)，"
            "客户为 socket→connect→read/write→close。<br/>"
            "2) 可靠性：UDP 不保证送达/顺序；TCP 提供可靠字节流（不丢、保序），像管道。<br/>"
            "3) 服务器结构：UDP 常单 fd 循环服务多客户；TCP 需区分 listenfd 与每客户 connfd，可用循环或并发（多进程/线程）模型。<br/>"
            "4) 回音示例：UDP 收多少回多少且需带地址；TCP 在已连接 fd 上读写，客户关闭后服务端读到 0 结束本次服务。",
            "ans",
        )
    )

    story.append(qtitle("结合课件“进阶方向”，论述为何高并发 TCP 服务器往往需要 I/O 多路复用或多线程，仅用阻塞 accept+单连接读写循环有何局限？", "难"))
    story.append(
        p(
            "【答案要点】阻塞循环模式一次只好好处理一个 connfd 时，其他客户连接虽可能已在队列中，但得不到及时服务；"
            "若在单线程里对某连接阻塞 read，会饿死其他连接。"
            "I/O 多路复用（select/poll/epoll）可在一个线程监控多 fd 就绪事件；多线程/多进程可为每连接并行处理。"
            "二者常结合：主线程 accept + 事件循环，或线程池处理就绪连接。还需考虑非阻塞、惊群、资源上限等工程问题。",
            "ans",
        )
    )

    # ---- 画图 ----
    story.append(PageBreak())
    story.append(p("第七部分 画图题（答案含图）", "h1"))

    story.append(qtitle("画出 UDP 回音服务的客户端与服务器交互流程图，标注 socket/bind/sendto/recvfrom/close。", "中等"))
    story.append(p("【作答要求】分左右两侧；标出 request/reply 方向；注明服务端 while 循环可服务多客户。", "note"))
    story.append(p("【参考答案图】", "ans"))
    story.append(img_auto(FIGS["udp"], width=16.2 * cm, aspect=0.58))

    story.append(Spacer(1, 8))
    story.append(qtitle("画出 TCP 客户-服务器套接字调用流程，并标出数据与 EOF 的传递。", "中等"))
    story.append(p("【参考答案图】", "ans"))
    story.append(img_auto(FIGS["tcp"], width=16.2 * cm, aspect=0.68))

    story.append(PageBreak())
    story.append(qtitle("（综合难）将 TCP 三次握手与 Socket API 调用画在同一张时序图上：标明 connect、listen、accept 与 SYN/SYN+ACK/ACK 的先后关系，并说明 accept 返回的是什么。", "难"))
    story.append(
        p(
            "【文字要点】服务器先 socket/bind/listen 并阻塞于 accept；客户 socket 后调用 connect；"
            "connect 触发①SYN②SYN+ACK③ACK；握手完成后 connect 返回，accept 返回 connfd（连接套接字），随后双方读写；"
            "close 触发连接终止，对端 read 可能得 0（EOF）。",
            "ans",
        )
    )
    story.append(p("【参考答案图】", "ans"))
    story.append(img_auto(FIGS["hs"], width=16.5 * cm, aspect=0.72))

    story.append(Spacer(1, 8))
    story.append(qtitle("画出 listenfd、连接队列与 accept→connfd 的关系示意图，并用一两句话解释“多连接共用服务器端口”。", "较难"))
    story.append(
        p(
            "【文字要点】bind+listen 的 listenfd 对应端口 P；握手完成的连接进入队列；accept 取出并返回 connfd；"
            "多连接共用目的端口 P，由四元组区分。",
            "ans",
        )
    )
    story.append(img_auto(FIGS["la"], width=16.2 * cm, aspect=0.52))

    out = OUT_DIR / "测试题_含答案.pdf"
    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=1.6 * cm,
        bottomMargin=2.0 * cm,
        title="Socket编程-测试题含答案",
        author="计算机网络学习材料",
    )
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return out, qn


def main():
    generate_all_figs()
    print("figs ok", list(FIGS.keys()))
    k_path, entries = build_knowledge()
    e_path, questions = build_exam()
    # stats file for parent agent
    stats = OUT_DIR / "_stats.txt"
    stats.write_text(
        f"knowledge={k_path}\n"
        f"exam={e_path}\n"
        f"entries={entries}\n"
        f"questions={questions}\n"
        f"font={FONT}\n",
        encoding="utf-8",
    )
    print("KNOWLEDGE", k_path, "entries", entries)
    print("EXAM", e_path, "questions", questions)
    print("FONT", FONT)


if __name__ == "__main__":
    main()
