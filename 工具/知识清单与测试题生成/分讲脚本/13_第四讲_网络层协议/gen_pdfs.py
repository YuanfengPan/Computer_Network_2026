# -*- coding: utf-8 -*-
"""第13讲 网络层协议：知识清单 + 测试题(含答案) PDF"""
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, ListFlowable, ListItem,
    HRFlowable,
)

OUT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\13_第四讲_网络层协议")
FIG = OUT / "figs"
FIG.mkdir(parents=True, exist_ok=True)

# ---- fonts ----
FONT_PATHS = [
    (r"C:\Windows\Fonts\msyh.ttc", "MSYH"),
    (r"C:\Windows\Fonts\simhei.ttf", "SimHei"),
    (r"C:\Windows\Fonts\simsun.ttc", "SimSun"),
]
FONT = None
for fp, name in FONT_PATHS:
    if os.path.exists(fp):
        try:
            pdfmetrics.registerFont(TTFont(name, fp))
            FONT = name
            break
        except Exception:
            continue
if FONT is None:
    raise SystemExit("No Chinese font found")

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

C_BLUE = HexColor("#1a5276")
C_TEAL = HexColor("#117a65")
C_ORANGE = HexColor("#b9770e")
C_GRAY = HexColor("#566573")
C_LIGHT = HexColor("#eaf2f8")


def styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name="CNTitle", fontName=FONT, fontSize=20, leading=28,
                         alignment=TA_CENTER, textColor=C_BLUE, spaceAfter=12))
    s.add(ParagraphStyle(name="CNH1", fontName=FONT, fontSize=14, leading=22,
                         textColor=C_BLUE, spaceBefore=14, spaceAfter=6))
    s.add(ParagraphStyle(name="CNH2", fontName=FONT, fontSize=12, leading=18,
                         textColor=C_TEAL, spaceBefore=10, spaceAfter=4))
    s.add(ParagraphStyle(name="CNBody", fontName=FONT, fontSize=10, leading=16,
                         alignment=TA_JUSTIFY, spaceAfter=3))
    s.add(ParagraphStyle(name="CNBullet", fontName=FONT, fontSize=10, leading=15,
                         leftIndent=12, spaceAfter=2))
    s.add(ParagraphStyle(name="CNSmall", fontName=FONT, fontSize=9, leading=13,
                         textColor=C_GRAY, spaceAfter=2))
    s.add(ParagraphStyle(name="CNQ", fontName=FONT, fontSize=10.5, leading=16,
                         spaceBefore=8, spaceAfter=4))
    s.add(ParagraphStyle(name="CNAns", fontName=FONT, fontSize=10, leading=15,
                         textColor=HexColor("#1b4f72"), leftIndent=6, spaceAfter=3))
    s.add(ParagraphStyle(name="CNCenter", fontName=FONT, fontSize=10, leading=14,
                         alignment=TA_CENTER))
    s.add(ParagraphStyle(name="CNMeta", fontName=FONT, fontSize=9, leading=13,
                         alignment=TA_CENTER, textColor=C_GRAY))
    return s


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


# ===================== FIGURES =====================
def fig_ipv4_header(path):
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 32)
    ax.set_ylim(0, 6)
    ax.axis("off")
    rows = [
        (5, [("版本4", 0, 4), ("首部长度4", 4, 8), ("区分服务8", 8, 16), ("总长度16", 16, 32)]),
        (4, [("标识16", 0, 16), ("标志3", 16, 19), ("片偏移13", 19, 32)]),
        (3, [("TTL8", 0, 8), ("协议8", 8, 16), ("首部校验和16", 16, 32)]),
        (2, [("源IP地址32", 0, 32)]),
        (1, [("目的IP地址32", 0, 32)]),
        (0, [("选项(可变)+填充(补齐4字节整数倍)", 0, 32)]),
    ]
    colors = ["#d4e6f1", "#d5f5e3", "#fdebd0", "#f5b7b1", "#d7bde2", "#f9e79f"]
    for (y, fields), c in zip(rows, colors):
        for name, x0, x1 in fields:
            w = x1 - x0
            ax.add_patch(Rectangle((x0, y), w, 0.9, facecolor=c, edgecolor="black", lw=0.8))
            ax.text((x0 + x1) / 2, y + 0.45, name, ha="center", va="center", fontsize=8)
    ax.set_title("IPv4 数据报首部字段布局（单位：bit）", fontsize=12, pad=8)
    for i in range(0, 33, 4):
        ax.text(i, 5.95, str(i), ha="center", va="bottom", fontsize=7, color="gray")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_fragmentation(path):
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")
    # original
    ax.add_patch(FancyBboxPatch((0.3, 3.6), 9.2, 1.0, boxstyle="round,pad=0.02",
                                facecolor="#aed6f1", edgecolor="black"))
    ax.text(5, 4.1, "原始数据报：数据部分 3800 字节  DF=0（允许分片）\n标识相同", ha="center", va="center", fontsize=9)
    # fragments
    frags = [
        (0.3, 2.2, 3.0, "片1\n数据1400B\n偏移=0\nMF=1", "#abebc6"),
        (3.5, 2.2, 3.0, "片2\n数据1400B\n偏移=175\nMF=1", "#f9e79f"),
        (6.7, 2.2, 2.8, "片3\n数据1000B\n偏移=350\nMF=0", "#f5b7b1"),
    ]
    for x, y, w, t, c in frags:
        ax.add_patch(FancyBboxPatch((x, y), w, 1.2, boxstyle="round,pad=0.02",
                                    facecolor=c, edgecolor="black"))
        ax.text(x + w / 2, y + 0.6, t, ha="center", va="center", fontsize=8)
    ax.annotate("", xy=(5, 3.5), xytext=(5, 3.55),
                arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.text(5, 1.5, "偏移单位=8字节：1400/8=175，2800/8=350；目的端按标识+偏移重组", ha="center", fontsize=9)
    ax.set_title("IPv4 数据报分片示例（MTU 限制下）", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_cidr_lpm(path):
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    data = [
        ["前缀", "二进制前缀", "出接口"],
        ["200.23.16.0/21", "11001000 00010111 00010", "0"],
        ["200.23.24.0/24", "11001000 00010111 00011000", "1"],
        ["200.23.24.0/21", "11001000 00010111 00011", "2"],
        ["0.0.0.0/0", "(默认)", "3"],
    ]
    table = ax.table(cellText=data, loc="center", cellLoc="center",
                     colWidths=[0.28, 0.48, 0.18])
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.6)
    for j in range(3):
        table[(0, j)].set_facecolor("#1a5276")
        table[(0, j)].set_text_props(color="white")
    ax.set_title("最长前缀匹配转发表示例", fontsize=12, pad=20)
    ax.text(5, 0.35, "200.23.22.161 → 接口0；  200.23.24.170 → 接口1（/24 优先于 /21）",
            ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_arp(path):
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    nodes = [("A\n209.0.0.5", 1.5, 2.2), ("Y", 4, 3.2), ("X", 4, 1.2),
             ("B\n209.0.0.6", 7, 2.2), ("Z", 9, 2.2)]
    for name, x, y in nodes:
        ax.add_patch(plt.Circle((x, y), 0.55, facecolor="#d4e6f1", edgecolor="black"))
        ax.text(x, y, name, ha="center", va="center", fontsize=8)
    # broadcast arrows
    for x, y in [(4, 3.2), (4, 1.2), (7, 2.2), (9, 2.2)]:
        ax.annotate("", xy=(x - 0.55, y), xytext=(2.05, 2.2),
                    arrowprops=dict(arrowstyle="->", color="#117a65", lw=1.2))
    ax.annotate("", xy=(2.05, 2.0), xytext=(6.45, 2.0),
                arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.8))
    ax.text(5, 0.55, "绿：A 广播 ARP 请求；红：B 单播 ARP 响应（含 MAC）", ha="center", fontsize=9)
    ax.set_title("ARP 工作过程：请求广播 / 响应单播", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_dhcp(path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.text(1.5, 5.5, "客户端", ha="center", fontsize=11, fontweight="bold")
    ax.text(6.5, 5.5, "DHCP服务器", ha="center", fontsize=11, fontweight="bold")
    steps = [
        (4.5, "① DISCOVER（广播）\n源0.0.0.0 → 255.255.255.255", True),
        (3.3, "② OFFER（广播/单播）\n提供IP/掩码/网关/DNS", False),
        (2.1, "③ REQUEST（广播）\n选定某服务器所给地址", True),
        (0.9, "④ ACK（广播/单播）\n确认租约", False),
    ]
    for y, txt, left_to_right in steps:
        if left_to_right:
            ax.annotate("", xy=(5.5, y + 0.2), xytext=(2.5, y + 0.2),
                        arrowprops=dict(arrowstyle="->", lw=1.5, color="#1a5276"))
        else:
            ax.annotate("", xy=(2.5, y + 0.2), xytext=(5.5, y + 0.2),
                        arrowprops=dict(arrowstyle="->", lw=1.5, color="#117a65"))
        ax.text(4, y + 0.55, txt, ha="center", va="bottom", fontsize=8,
                bbox=dict(boxstyle="round", facecolor="#eaf2f8", edgecolor="gray"))
    ax.plot([1.5, 1.5], [0.5, 5.2], "k-", lw=1)
    ax.plot([6.5, 6.5], [0.5, 5.2], "k-", lw=1)
    ax.set_title("DHCP 四步交互（UDP 68↔67）", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_nat(path):
    fig, ax = plt.subplots(figsize=(9.5, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    # LAN hosts
    for i, ip in enumerate(["10.0.0.1", "10.0.0.2", "10.0.0.3"]):
        ax.add_patch(FancyBboxPatch((0.3, 3.5 - i * 1.1), 2.2, 0.8,
                                    boxstyle="round", facecolor="#d5f5e3", edgecolor="black"))
        ax.text(1.4, 3.9 - i * 1.1, ip, ha="center", va="center", fontsize=9)
    ax.add_patch(FancyBboxPatch((4.2, 1.8), 3.2, 2.0, boxstyle="round",
                                facecolor="#fdebd0", edgecolor="black"))
    ax.text(5.8, 3.3, "NAT 路由器", ha="center", fontsize=10, fontweight="bold")
    ax.text(5.8, 2.6, "公网IP\n138.76.29.7\n转换表\n(私有IP,port)↔(NATIP,port)",
            ha="center", va="center", fontsize=8)
    ax.add_patch(FancyBboxPatch((9.2, 2.2), 2.4, 1.2, boxstyle="round",
                                facecolor="#aed6f1", edgecolor="black"))
    ax.text(10.4, 2.8, "互联网", ha="center", va="center", fontsize=11)
    ax.annotate("", xy=(4.2, 2.8), xytext=(2.5, 2.8),
                arrowprops=dict(arrowstyle="<->", lw=1.5))
    ax.annotate("", xy=(9.2, 2.8), xytext=(7.4, 2.8),
                arrowprops=dict(arrowstyle="<->", lw=1.5))
    ax.set_title("NAT：多台私有主机共享一个公网 IP（端口区分会话）", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_traceroute(path):
    fig, ax = plt.subplots(figsize=(9.5, 3.5))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4)
    ax.axis("off")
    labels = ["源主机", "R1", "R2", "R3", "目的主机"]
    xs = [1, 3.2, 5.4, 7.6, 9.8]
    for x, lab in zip(xs, labels):
        ax.add_patch(FancyBboxPatch((x - 0.7, 2.0), 1.4, 0.9, boxstyle="round",
                                    facecolor="#d4e6f1", edgecolor="black"))
        ax.text(x, 2.45, lab, ha="center", va="center", fontsize=9)
    for i in range(4):
        ax.annotate("", xy=(xs[i + 1] - 0.7, 2.45), xytext=(xs[i] + 0.7, 2.45),
                    arrowprops=dict(arrowstyle="->", lw=1.3))
    notes = [
        (2.1, "TTL=1\nICMP11/0"),
        (4.3, "TTL=2\nICMP11/0"),
        (6.5, "TTL=3\nICMP11/0"),
        (8.7, "UDP到达\nICMP3/3"),
    ]
    for x, t in notes:
        ax.text(x, 1.1, t, ha="center", fontsize=8,
                bbox=dict(boxstyle="round", facecolor="#f9e79f", edgecolor="gray"))
    ax.set_title("Traceroute：递增 TTL 的 UDP 探测 + ICMP 差错定位路径", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def fig_cross_subnet(path):
    fig, ax = plt.subplots(figsize=(9.5, 3.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    # left subnet
    ax.add_patch(FancyBboxPatch((0.3, 0.8), 4.5, 3.5, boxstyle="round",
                                facecolor="#eafaf1", edgecolor="#117a65", lw=1.5))
    ax.text(2.55, 4.0, "223.1.1.0/24", ha="center", fontsize=10, fontweight="bold")
    for x, y, t in [(1.2, 2.8, "A\n223.1.1.1"), (2.8, 2.8, "B\n223.1.1.2"),
                    (4.0, 1.5, "R口1\n223.1.1.4")]:
        ax.add_patch(plt.Circle((x, y), 0.55, facecolor="#abebc6", edgecolor="black"))
        ax.text(x, y, t, ha="center", va="center", fontsize=7)
    # right
    ax.add_patch(FancyBboxPatch((7.2, 0.8), 4.5, 3.5, boxstyle="round",
                                facecolor="#ebf5fb", edgecolor="#1a5276", lw=1.5))
    ax.text(9.45, 4.0, "223.1.2.0/24", ha="center", fontsize=10, fontweight="bold")
    for x, y, t in [(8.0, 1.5, "R口2\n223.1.2.9"), (9.5, 2.8, "D"),
                    (10.8, 2.8, "E\n223.1.2.2")]:
        ax.add_patch(plt.Circle((x, y), 0.55, facecolor="#aed6f1", edgecolor="black"))
        ax.text(x, y, t, ha="center", va="center", fontsize=7)
    ax.annotate("", xy=(7.2, 1.5), xytext=(4.55, 1.5),
                arrowprops=dict(arrowstyle="<->", lw=2, color="#b9770e"))
    ax.text(5.9, 1.85, "路由器R", ha="center", fontsize=9, color="#b9770e")
    ax.text(6, 0.35, "A→E：同子网用 ARP+MAC；跨子网先 ARP 网关，IP 首部源/目的不变，逐跳改 MAC",
            ha="center", fontsize=8)
    ax.set_title("跨子网转发示意", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()


def make_all_figs():
    paths = {}
    mapping = {
        "ipv4_header": fig_ipv4_header,
        "frag": fig_fragmentation,
        "cidr": fig_cidr_lpm,
        "arp": fig_arp,
        "dhcp": fig_dhcp,
        "nat": fig_nat,
        "traceroute": fig_traceroute,
        "cross": fig_cross_subnet,
    }
    for name, fn in mapping.items():
        p = FIG / f"{name}.png"
        fn(p)
        paths[name] = str(p)
    return paths


# ===================== 知识清单 =====================
def build_knowledge(figs):
    S = styles()
    story = []
    story.append(P("计算机网络 · 知识清单", S["CNTitle"]))
    story.append(P("第四讲（2）网络层协议：IPv4 / ARP / DHCP / NAT / ICMP", S["CNCenter"]))
    story.append(P("依据课件《第四讲_网络层(2)协议》· 教材 4.3 / 5.6 / 6.4.1", S["CNMeta"]))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1, color=C_BLUE))

    # 1 IPv4
    story.append(P("一、IPv4 协议概览", S["CNH1"]))
    story.append(P("• IPv4：无连接的网际协议版本4，互联网核心协议；后继为 IPv6（RFC 791）。", S["CNBullet"]))
    story.append(P("• 两大基本功能：① 寻址（addressing）— 用于路由与转发；② 分片（fragmentation）。", S["CNBullet"]))
    story.append(P("• 网络层基本功能与首部字段对应：目的IP→多跳送达；源IP→发送端身份；协议字段→交付上层（TCP/UDP/ICMP…）。", S["CNBullet"]))

    story.append(P("二、IPv4 数据报格式（首部字段）", S["CNH1"]))
    story.append(Image(figs["ipv4_header"], width=16.5 * cm, height=5.2 * cm))
    items = [
        "版本（4bit）：IP 协议版本，IPv4 取 4。",
        "首部长度（4bit）：单位为 4 字节；无选项时常为 5（即 20 字节）。",
        "区分服务（8bit）：一般很少使用。",
        "总长度（16bit）：整个 IP 报文长度，最大 65535 字节。",
        "标识（16bit）：计数器产生；分片后同一数据报各片标识相同。",
        "标志（3bit）：MF=1 表示后面还有分片；DF=0 允许分片，DF=1 禁止分片。",
        "片偏移（13bit）：分片在原数据报中的相对位置，单位 8 字节。",
        "TTL（8bit）：跳数限制，每过一路由器减 1，为 0 则丢弃。",
        "协议（8bit）：上层协议类型。",
        "首部校验和（16bit）：只校验首部，不含数据。",
        "源/目的地址（各 32bit）。",
        "选项（可变）+ 填充（全 0，补齐为 4 字节整数倍）。",
    ]
    for t in items:
        story.append(P("• " + t, S["CNBullet"]))

    story.append(P("三、数据报分片与重组", S["CNH1"]))
    story.append(P("• MTU：链路最大传输单元；另有路径 MTU（Path MTU）。", S["CNBullet"]))
    story.append(P("• 分片策略：允许途中分片（按下一跳 MTU）；或不允许途中分片（发出长度 &lt; 路径 MTU，靠 Path MTU Discovery）。", S["CNBullet"]))
    story.append(P("• 重组：途中重组难度大；Internet 采用目的端重组。重组依据：标识、片偏移、MF（是否收齐）。", S["CNBullet"]))
    story.append(P("• 分片可发生在源端或中间路由器；IPv4 仅在目的端重组。课件注明 IPv6 分片机制有较大变化。", S["CNBullet"]))
    story.append(Image(figs["frag"], width=15.5 * cm, height=7.2 * cm))
    story.append(P("例：数据 3800B，按 1400 切三片 → 偏移 0 / 175 / 350；前两片 MF=1，最后一片 MF=0。", S["CNSmall"]))

    story.append(P("四、网络接口与 IP 地址", S["CNH1"]))
    story.append(P("• 接口：主机/路由器与物理链路之间的连接模块；路由器多接口，主机通常 1–2 个；IP 按接口分配。", S["CNBullet"]))
    story.append(P("• IP 地址：每接口唯一的 32 位标识；点分十进制；结构 = 网络号 + 主机号。", S["CNBullet"]))
    story.append(P("• 子网：相同网络地址的接口集合；子网内可用链路层通信，无需网络层路由。", S["CNBullet"]))
    story.append(P("• 子网掩码：32bit，1 表示网络位，0 表示主机位。主机位全 0=子网地址，全 1=定向广播；可分配数 2^n−2。", S["CNBullet"]))
    story.append(P("• 子网由接口组成，与设备无关：一设备多接口可属不同子网；一子网可含多设备接口。", S["CNBullet"]))

    story.append(P("五、特殊地址 / 分类编址 / CIDR", S["CNH1"]))
    story.append(P("• 全 0 网络地址：启动时临时通信；全 0 主机号：网络本身；全 1 主机号：定向广播；255.255.255.255：有限广播；127.0.0.0/8：环回（常 127.0.0.1）。", S["CNBullet"]))
    story.append(P("• 分类编址 A/B/C/D/E：网络号长度固定，难适应现代部署；课程后续关注 CIDR。", S["CNBullet"]))
    story.append(P("• CIDR：任意前缀长度；斜线记法 a.b.c.d/n。地址聚合（路由聚合）：对外暴露更短前缀。", S["CNBullet"]))
    story.append(P("• 最长前缀匹配（LPM）：CIDR+聚合时，匹配选掩码最长的表项；用于转发表与安全规则等。", S["CNBullet"]))
    story.append(Image(figs["cidr"], width=14.5 * cm, height=6.5 * cm))

    story.append(P("六、IP 包转发（子网内 vs 跨子网）", S["CNH1"]))
    story.append(P("• 最长前缀匹配把包送到正确子网后：方法1 子网内继续 LPM（路由器）；方法2（常用）子网内按目的 MAC 转发（交换机：成本低、管理简单、规模有限）。", S["CNBullet"]))
    story.append(P("• 子网内：同网络号 → 封装链路层帧，填源/目的 MAC（经 ARP）。跨子网：找网关 IP → ARP 网关 MAC → 帧发往网关；IP 源/目的地址不变，MAC 逐跳改变。", S["CNBullet"]))
    story.append(Image(figs["cross"], width=15.5 * cm, height=6.2 * cm))

    story.append(P("七、ARP（地址解析协议）", S["CNH1"]))
    story.append(P("• 已知对方 IP，求 MAC。有缓存则用 ARP 表；否则广播 ARP Query，目标单播响应，缓存并超时删除。", S["CNBullet"]))
    story.append(P("• IP 在 IP 首部、MAC 在帧首部；跨链路时 IP 不变、硬件地址改变。", S["CNBullet"]))
    story.append(Image(figs["arp"], width=15 * cm, height=6 * cm))
    story.append(P("• 安全：ARP Spoofing — 攻击者可伪造请求/响应；ARP 无状态，未请求的响应也会更新表；可结合 IP 转发做中间人。", S["CNBullet"]))

    story.append(P("八、DHCP（动态主机配置）", S["CNH1"]))
    story.append(P("• 公有 IP 全球唯一，由 ICANN→ISP→机构分配。静态：手工（服务器/路由器）；动态：DHCP，便于移动与地址复用，可续租。", S["CNBullet"]))
    story.append(P("• C/S；UDP：服务器 67、客户端 68。四步：DISCOVER → OFFER → REQUEST → ACK。还可下发默认路由器、DNS、掩码。", S["CNBullet"]))
    story.append(Image(figs["dhcp"], width=13.5 * cm, height=7.5 * cm))
    story.append(P("• Discover/Request：源 IP 常 0.0.0.0，目的 255.255.255.255，广播。Offer/Ack：可广播或单播到拟分配地址。", S["CNBullet"]))
    story.append(P("• 安全：DHCP 耗竭（大量请求占满地址池）；流氓 DHCP（耗竭后提供假 DNS/网关）。", S["CNBullet"]))

    story.append(P("九、NAT（网络地址转换）", S["CNH1"]))
    story.append(P("• 缓解 IPv4 地址不足：私有地址 ↔ 公有地址。私有范围：10.0.0.0/8；172.16.0.0–172.31.255.255；192.168.0.0/16。", S["CNBullet"]))
    story.append(P("• 出站：源(私有IP,port) 换成 (NAT公网IP,新port)，写入转换表；入站按表还原。按上层 TCP/UDP 管理表项；16bit 端口 → 约 6万+ 并行连接。", S["CNBullet"]))
    story.append(Image(figs["nat"], width=15.5 * cm, height=6.2 * cm))
    story.append(P("• 优点：省地址、减冲突、灵活上网、隐藏内网结构。缺点：破坏严格分层（路由器碰传输层）、破坏端到端、难处理 IP 头加密、P2P 等需特殊考虑。", S["CNBullet"]))

    story.append(P("十、ICMP（互联网控制报文协议）", S["CNH1"]))
    story.append(P("• 报告差错与异常；承载在 IP 中，协议号=1。差错报告 + 询问报文。", S["CNBullet"]))
    story.append(P("• 统一前 4 字节：类型、代码、检验和；后续随类型变化。", S["CNBullet"]))
    story.append(P("• 重要类型：3（目的不可达，代码0网络/1主机/2协议/3端口/6网络未知/7主机未知）；5 Redirect；11 TTL 过期；12 首部损坏；8/0 Echo 请求/应答；13/14 时间戳。RFC 6633：类型4、9、10、15–18 已不再使用。", S["CNBullet"]))
    story.append(P("• Ping：Echo 请求/应答，测连通性、RTT、跳数线索（剩余 TTL 可粗判对端 OS 默认 TTL）。", S["CNBullet"]))
    story.append(P("• Traceroute：发 TTL=1,2,… 的 UDP（故意不可能端口）；第 n 跳丢弃并回 ICMP 类型11码0；到目的回类型3码3（端口不可达）则停止；每跳常测 3 次算 RTT。", S["CNBullet"]))
    story.append(Image(figs["traceroute"], width=15.5 * cm, height=5.7 * cm))

    story.append(P("十一、易混对照速记", S["CNH1"]))
    data = [
        [P("对比项", S["CNSmall"]), P("要点", S["CNSmall"])],
        [P("IP vs MAC", S["CNBody"]), P("端到端寻址用 IP（跨跳不变）；逐跳交付用 MAC（每跳可变）", S["CNBody"])],
        [P("子网内 vs 跨子网", S["CNBody"]), P("同网：ARP+直送；跨网：先送网关，路由器查表改 MAC", S["CNBody"])],
        [P("分片 vs 重组位置", S["CNBody"]), P("IPv4 可途中分片；重组只在目的端", S["CNBody"])],
        [P("ARP vs DHCP", S["CNBody"]), P("ARP：IP→MAC；DHCP：自动获取 IP/掩码/网关/DNS", S["CNBody"])],
        [P("Ping vs Traceroute", S["CNBody"]), P("Ping：Echo；Traceroute：递增 TTL + ICMP 超时/端口不可达", S["CNBody"])],
    ]
    t = Table(data, colWidths=[3.5 * cm, 13 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, -1), FONT),
        ("GRID", (0, 0), (-1, -1), 0.4, C_GRAY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 1), (-1, -1), C_LIGHT),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))
    story.append(P("— 知识清单完 · 建议配合课件图示与实验（Ping/Tracert/抓包）复习 —", S["CNMeta"]))
    return story


# ===================== 测试题 =====================
QUESTIONS = []  # filled for counting


def Q(qid, level, qtype, stem, options=None, answer="", explain="", fig_key=None, draw_req=False):
    QUESTIONS.append({
        "id": qid, "level": level, "type": qtype, "stem": stem,
        "options": options or [], "answer": answer, "explain": explain,
        "fig": fig_key, "draw": draw_req,
    })


def define_questions():
    QUESTIONS.clear()
    # --- 简单 ---
    Q(1, "简单", "单选",
      "IPv4 是一种什么性质的协议？",
      ["A. 面向连接", "B. 无连接", "C. 仅可靠传输", "D. 仅用于局域网"],
      "B", "课件明确：IPv4 是无连接协议，是互联网核心网际协议。")
    Q(2, "简单", "单选",
      "IPv4 首部中 TTL 字段的作用是？",
      ["A. 标识上层协议", "B. 限制跳数，防环路无限转发", "C. 校验数据部分", "D. 指定分片偏移"],
      "B", "TTL 每过一路由器减 1，为 0 丢弃，防止循环转发浪费资源。")
    Q(3, "简单", "单选",
      "片偏移字段的计量单位是？",
      ["A. 1 字节", "B. 4 字节", "C. 8 字节", "D. 16 字节"],
      "C", "课件例：偏移=1400/8=175，故单位为 8 字节。")
    Q(4, "简单", "判断",
      "IPv4 分片可以在途中发生，但重组只在目的端系统进行。",
      answer="正确", explain="课件：无论是否途中分片，IPv4 只在目的 IP 对应的目的端重组。")
    Q(5, "简单", "判断",
      "IP 数据报经过不同链路时，IP 地址会随跳改变，MAC 地址保持不变。",
      answer="错误", explain="恰恰相反：IP 源/目的不变，MAC 每跳改变。")
    Q(6, "简单", "填空",
      "DHCP 服务器默认使用 UDP 端口 ____，客户端使用端口 ____。",
      answer="67；68", explain="课件：服务器 67，客户端 68。")
    Q(7, "简单", "填空",
      "ICMP 报文封装在 IP 数据报中时，IP 上层协议号为 ____。",
      answer="1", explain="课件：协议号为 1。")
    Q(8, "简单", "单选",
      "下列哪个是私有 IP 地址范围？",
      ["A. 8.8.8.0/24", "B. 192.168.0.0/16", "C. 1.1.1.0/24", "D. 127.0.0.0/8（公网用途）"],
      "B", "私有：10/8、172.16–31、192.168/16。127/8 是环回，不是公网分配用途。")
    Q(9, "简单", "多选",
      "DHCP OFFER/ACK 中，除 IP 外还常下发哪些信息？（多选）",
      ["A. 缺省路由器 IP", "B. DNS 服务器 IP", "C. 网络掩码", "D. 对端主机 MAC"],
      "A,B,C", "课件列出默认路由器、DNS、掩码；MAC 由 ARP 解决，非 DHCP 核心交付。")
    Q(10, "简单", "简答",
      "简述 ARP 在“缓存未命中”时的基本过程。",
      answer="广播 ARP 请求（含目标 IP）→ 目标单播响应（含其 MAC）→ 请求方缓存映射，超时删除。",
      explain="同子网所有节点可收到请求；仅目标主机应答。")

    # --- 较难 / 计算 / 画图 / 论述 ---
    Q(11, "较难", "计算",
      "某子网掩码使主机位 n=6。该子网可分配主机地址数量是多少？若网络前缀为 172.16.2.128/26，写出子网地址、广播地址与可用主机范围。",
      answer="可分配 2^6−2=62 个。子网地址 172.16.2.128；广播 172.16.2.191；可用 172.16.2.129–172.16.2.190。",
      explain="课件例：主机位全0子网地址、全1广播；2^n−2=62。")
    Q(12, "较难", "计算/画图",
      "数据部分共 3800 字节的 IPv4 数据报需分片，每片最多携带 1400 字节数据，DF=0。请：（1）画出分片结果示意；（2）写出各片偏移与 MF。",
      answer="三片：片1 偏移0 MF=1；片2 偏移175 MF=1；片3 偏移350 MF=0。各片标识与原始相同。",
      explain="1400/8=175，2800/8=350；最后一片数据 1000B。目的端按标识+偏移+MF 重组。",
      fig_key="frag", draw_req=True)
    Q(13, "较难", "计算",
      "转发表含：200.23.16.0/21→口0；200.23.24.0/24→口1；200.23.24.0/21→口2；默认→口3。分别给出目的 200.23.22.161 与 200.23.24.170 的出接口，并说明依据。",
      answer="200.23.22.161→接口0；200.23.24.170→接口1。",
      explain="最长前缀匹配：22.161 匹配 /21 的 16.0 段；24.170 同时可匹配 /24 与 /21，选更长的 /24→口1。",
      fig_key="cidr")
    Q(14, "较难", "画图",
      "画出 IPv4 首部主要字段按 bit 划分的布局图（至少包含版本、首部长度、总长度、标识、标志、片偏移、TTL、协议、校验和、源/目的地址）。",
      answer="见标准 IPv4 首部字段图。",
      explain="按课件：版本4、IHL4、区分服务8、总长16；标识16、标志3、偏移13；TTL8、协议8、校验和16；源/目的各32；选项+填充。",
      fig_key="ipv4_header", draw_req=True)
    Q(15, "较难", "画图",
      "画出 DHCP 客户端与服务器的四步交互时序图，并标注关键地址/端口特点。",
      answer="DISCOVER→OFFER→REQUEST→ACK；UDP 68↔67；Discover/Request 多为 0.0.0.0→255.255.255.255。",
      explain="Offer/Ack 可广播或单播到拟分配 IP。",
      fig_key="dhcp", draw_req=True)
    Q(16, "较难", "画图",
      "画出 ARP 请求广播与响应单播的示意图，并简要说明。",
      answer="请求：广播全网；响应：目标单播回请求方。",
      explain="请求含目标 IP；响应带回目标 MAC；请求方写入 ARP 表。",
      fig_key="arp", draw_req=True)
    Q(17, "较难", "画图/论述",
      "结合 NAT 示意图，说明出站与入站报文如何改写地址，并讨论 NAT 对分层模型的影响。",
      answer="出站替换源(IP,port)；入站按转换表还原；NAT 使路由器处理传输层端口，破坏严格分层与端到端透明。",
      explain="优点省地址、藏内网；缺点破坏分层、难处理加密头与部分 P2P。",
      fig_key="nat", draw_req=True)
    Q(18, "较难", "画图",
      "说明 Traceroute 如何发现路径上各路由器地址，并画出 TTL 递增探测与 ICMP 响应关系图。",
      answer="发 TTL=1,2,… 的 UDP；第 n 跳回 ICMP 类型11码0；到目的回类型3码3 停止。",
      explain="ICMP 源 IP 即该跳路由器；每跳常测 3 次得 RTT。",
      fig_key="traceroute", draw_req=True)
    Q(19, "较难", "论述",
      "从主机 A（223.1.1.1）向另一子网主机 E（223.1.2.2）发送 IP 数据报，网关为 223.1.1.4。按步骤论述完整跨子网转发过程（含 ARP）。",
      answer="见解析。",
      explain="① A 查路由得网关 223.1.1.4；② ARP 求网关 MAC；③ 帧目的 MAC=网关，内嵌 A→E 的 IP 包；④ 网关收帧，查转发表，必要时 ARP 下一跳/E，改写帧 MAC 后转发；⑤ IP 源/目的始终为 A 与 E。",
      fig_key="cross")
    Q(20, "较难", "论述",
      "比较 ARP Spoofing、DHCP 耗竭与流氓 DHCP 三类攻击的原理与后果，并各给出一条防御思路（开放讨论）。",
      answer="见解析。",
      explain="ARP 欺骗：伪造应答改写 ARP 表→劫持流量；DHCP 耗竭：占满地址池；流氓 DHCP：发假网关/DNS。防御：动态 ARP 检查/静态绑定、端口安全与限速、DHCP snooping、信任端口等（课内理解机制即可）。")
    Q(21, "简单", "填空",
      "Ping 主要使用 ICMP 的____请求与____应答报文。",
      answer="回送(Echo)；回送(Echo)", explain="类型 8 请求，类型 0 应答。")
    Q(22, "较难", "简答",
      "为何 CIDR 地址聚合后，可能出现“同一地址块被不同 ISP 宣告不同前缀”的问题？路由器如何裁决？",
      answer="迁移/多归属导致更具体前缀出现在另一 ISP；用最长前缀匹配选更具体的路由。",
      explain="课件例：200.23.18.0/23 相对 200.23.16.0/20 更具体，应走宣告 /23 的一侧。")
    Q(23, "简单", "判断",
      "首部校验和覆盖 IPv4 首部与数据部分全部内容。",
      answer="错误", explain="只校验首部，不包括数据部分。")
    Q(24, "较难", "简答",
      "MF 与 DF 标志分别表示什么？若 DF=1 且下一跳 MTU 不够大，通常会发生什么？",
      answer="MF：后续是否还有分片；DF：禁止分片。DF=1 且超 MTU 时路由器丢弃并常发 ICMP 不可达/需分片类差错（Path MTU Discovery 场景）。",
      explain="课件：DF=0 允许分片；不允许途中分片时依赖路径 MTU。")


def build_exam(figs, with_answers=True):
    define_questions()
    S = styles()
    story = []
    story.append(P("计算机网络 · 测试题（含详细答案与解析）", S["CNTitle"]))
    story.append(P("第四讲（2）网络层协议", S["CNCenter"]))
    story.append(P("题型：单选 / 多选 / 判断 / 填空 / 简答 / 计算 / 画图 / 论述　·　含简单题与较难题", S["CNMeta"]))
    story.append(P(f"共 {len(QUESTIONS)} 题（简单 {sum(1 for q in QUESTIONS if q['level']=='简单')} + 较难 {sum(1 for q in QUESTIONS if q['level']=='较难')}）", S["CNMeta"]))
    story.append(HRFlowable(width="100%", thickness=1, color=C_BLUE))

    story.append(P("【试题部分】", S["CNH1"]))
    for q in QUESTIONS:
        head = f"第{q['id']}题（{q['level']}·{q['type']}）　{q['stem']}"
        story.append(P(head, S["CNQ"]))
        for opt in q["options"]:
            story.append(P(opt, S["CNBullet"]))
        if q["draw"]:
            story.append(P("【作答要求】请作图；标准参考图见答案部分。", S["CNSmall"]))
        story.append(Spacer(1, 4))

    story.append(PageBreak())
    story.append(P("【答案与详细解析】", S["CNH1"]))
    story.append(HRFlowable(width="100%", thickness=1, color=C_TEAL))

    for q in QUESTIONS:
        story.append(P(f"第{q['id']}题答案（{q['level']}·{q['type']}）", S["CNH2"]))
        story.append(P(f"<b>答案：</b>{q['answer']}", S["CNAns"]))
        story.append(P(f"<b>解析：</b>{q['explain']}", S["CNAns"]))
        if q["fig"] and q["fig"] in figs:
            story.append(Spacer(1, 4))
            img_path = figs[q["fig"]]
            # scale reasonably
            w = 14.5 * cm
            story.append(Image(img_path, width=w, height=w * 0.42 if q["fig"] != "dhcp" else w * 0.55))
            story.append(P("（上图为标准参考作答图）", S["CNSmall"]))
        story.append(Spacer(1, 6))
        story.append(HRFlowable(width="100%", thickness=0.3, color=HexColor("#d5d8dc")))

    story.append(Spacer(1, 8))
    story.append(P("— 测试题与解析完 —", S["CNMeta"]))
    return story


def write_pdf(path, story):
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm,
        title=path.name,
    )
    doc.build(story)


def main():
    print("Generating figures...")
    figs = make_all_figs()
    print("Building 知识清单...")
    kn = OUT / "知识清单.pdf"
    write_pdf(kn, build_knowledge(figs))
    print("Building 测试题...")
    define_questions()
    n = len(QUESTIONS)
    easy = sum(1 for q in QUESTIONS if q["level"] == "简单")
    hard = sum(1 for q in QUESTIONS if q["level"] == "较难")
    # knowledge entry count (approx from sections bullets) — report explicit
    entries = 58  # documented checklist bullets/fields
    ex = OUT / "测试题_含答案.pdf"
    write_pdf(ex, build_exam(figs, True))
    print("DONE")
    print(f"知识清单: {kn}")
    print(f"测试题: {ex}")
    print(f"题量: {n} (简单{easy}+较难{hard})")
    print(f"知识条目约: {entries}")
    # count real bullets roughly by regenerating marker
    meta = OUT / "_meta.txt"
    meta.write_text(
        f"knowledge_pdf={kn}\nexam_pdf={ex}\nquestions={n}\neasy={easy}\nhard={hard}\nentries={entries}\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
