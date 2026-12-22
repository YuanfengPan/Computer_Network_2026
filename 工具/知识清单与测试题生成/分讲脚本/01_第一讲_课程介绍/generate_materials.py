# -*- coding: utf-8 -*-
"""第一讲 课程介绍 — 知识清单 + 测试题 PDF 生成脚本"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, ListFlowable, ListItem, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\01_第一讲_课程介绍"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

pdfmetrics.registerFont(TTFont("MSYH", FONT_REG, subfontIndex=0))
pdfmetrics.registerFont(TTFont("MSYHBD", FONT_BOLD, subfontIndex=0))

# matplotlib 中文字体
_mpl_font = font_manager.FontProperties(fname=FONT_REG)
plt.rcParams["font.family"] = _mpl_font.get_name()
plt.rcParams["axes.unicode_minus"] = False
font_manager.fontManager.addfont(FONT_REG)

PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm

C_PRIMARY = HexColor("#1a365d")
C_ACCENT = HexColor("#2b6cb0")
C_LIGHT = HexColor("#ebf8ff")
C_WARN = HexColor("#c53030")
C_OK = HexColor("#276749")
C_GRAY = HexColor("#4a5568")
C_LINE = HexColor("#cbd5e0")


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="CNTitle", fontName="MSYHBD", fontSize=20, leading=28,
        alignment=TA_CENTER, textColor=C_PRIMARY, spaceAfter=12
    ))
    styles.add(ParagraphStyle(
        name="CNSubtitle", fontName="MSYH", fontSize=11, leading=16,
        alignment=TA_CENTER, textColor=C_GRAY, spaceAfter=18
    ))
    styles.add(ParagraphStyle(
        name="CNH1", fontName="MSYHBD", fontSize=14, leading=22,
        textColor=C_PRIMARY, spaceBefore=14, spaceAfter=8,
        borderPadding=3
    ))
    styles.add(ParagraphStyle(
        name="CNH2", fontName="MSYHBD", fontSize=12, leading=18,
        textColor=C_ACCENT, spaceBefore=10, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name="CNH3", fontName="MSYHBD", fontSize=10.5, leading=16,
        textColor=HexColor("#2d3748"), spaceBefore=6, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNBody", fontName="MSYH", fontSize=9.5, leading=15,
        textColor=black, alignment=TA_JUSTIFY, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name="CNBullet", fontName="MSYH", fontSize=9.5, leading=15,
        textColor=black, leftIndent=12, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNTerm", fontName="MSYHBD", fontSize=9.5, leading=15,
        textColor=C_PRIMARY, spaceBefore=4, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNSmall", fontName="MSYH", fontSize=8.5, leading=13,
        textColor=C_GRAY
    ))
    styles.add(ParagraphStyle(
        name="CNQ", fontName="MSYH", fontSize=10, leading=16,
        textColor=black, spaceBefore=6, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNOpt", fontName="MSYH", fontSize=9.5, leading=14.5,
        textColor=black, leftIndent=16, spaceAfter=1
    ))
    styles.add(ParagraphStyle(
        name="CNAns", fontName="MSYH", fontSize=9.5, leading=15,
        textColor=C_OK, spaceBefore=2, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNExplain", fontName="MSYH", fontSize=9, leading=14,
        textColor=HexColor("#2d3748"), leftIndent=8, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        name="CNRubric", fontName="MSYH", fontSize=9, leading=14,
        textColor=C_ACCENT, leftIndent=8, spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name="CNCenter", fontName="MSYH", fontSize=9.5, leading=14,
        alignment=TA_CENTER, textColor=C_GRAY
    ))
    styles.add(ParagraphStyle(
        name="CNSectionBanner", fontName="MSYHBD", fontSize=13, leading=20,
        alignment=TA_CENTER, textColor=white, spaceBefore=8, spaceAfter=8
    ))
    return styles


STYLES = make_styles()


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(C_LINE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, PAGE_H - 1.2 * cm, PAGE_W - MARGIN, PAGE_H - 1.2 * cm)
    canvas.line(MARGIN, 1.2 * cm, PAGE_W - MARGIN, 1.2 * cm)
    canvas.setFont("MSYH", 8)
    canvas.setFillColor(C_GRAY)
    canvas.drawString(MARGIN, PAGE_H - 0.9 * cm, "计算机网络 · 第一讲 课程介绍 · 学习材料")
    canvas.drawRightString(PAGE_W - MARGIN, 0.7 * cm, f"第 {doc.page} 页")
    canvas.restoreState()


def p(text, style="CNBody"):
    return Paragraph(text.replace("\n", "<br/>"), STYLES[style])


def bullet(text):
    return Paragraph("• " + text, STYLES["CNBullet"])


def hline():
    return HRFlowable(width="100%", thickness=0.6, color=C_LINE, spaceBefore=4, spaceAfter=6)


# ===================== 画图题配图 =====================

def fig_to_image(fig, width=14 * cm, height=None):
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    if height is None:
        return Image(buf, width=width, height=width * 0.55)
    return Image(buf, width=width, height=height)


def draw_network_graph():
    """通信网络 = 结点 + 链路，抽象为图"""
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("通信网络抽象：结点(Node) + 链路(Link) → 图(Graph)",
                 fontproperties=_mpl_font, fontsize=11, pad=8)

    nodes = {
        "A": (1.5, 4.5), "B": (5, 5.2), "C": (8.5, 4.2),
        "D": (2.2, 1.8), "E": (5.5, 2.2), "F": (8.2, 1.5),
    }
    edges = [("A", "B"), ("B", "C"), ("A", "D"), ("B", "E"),
             ("C", "F"), ("D", "E"), ("E", "F"), ("A", "E")]
    for u, v in edges:
        x1, y1 = nodes[u]
        x2, y2 = nodes[v]
        ax.plot([x1, x2], [y1, y2], color="#2b6cb0", lw=2, zorder=1)
    for name, (x, y) in nodes.items():
        circ = Circle((x, y), 0.38, facecolor="#ebf8ff", edgecolor="#1a365d", lw=2, zorder=2)
        ax.add_patch(circ)
        ax.text(x, y, name, ha="center", va="center", fontsize=11,
                fontweight="bold", color="#1a365d", zorder=3)
    ax.text(5, 0.35, "内容沿链路在结点间传递（计算机网络中内容为 0/1 比特）",
            ha="center", fontsize=9, fontproperties=_mpl_font, color="#4a5568")
    return fig_to_image(fig, width=15 * cm, height=8.5 * cm)


def draw_internet_hierarchy():
    """Internet 组成：网络的网络"""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("Internet：网络的网络（以 IP 为基础）",
                 fontproperties=_mpl_font, fontsize=11, pad=6)

    boxes = [
        (3.5, 5.5, 5, 1.0, "国家/全球 ISP", "#2b6cb0"),
        (0.3, 3.5, 3.2, 0.9, "地区 ISP", "#3182ce"),
        (4.4, 3.5, 3.2, 0.9, "地区 ISP", "#3182ce"),
        (8.5, 3.5, 3.2, 0.9, "内容提供商/DC", "#3182ce"),
        (0.2, 1.3, 2.4, 0.85, "家庭网", "#63b3ed"),
        (2.9, 1.3, 2.4, 0.85, "企业/校园网", "#63b3ed"),
        (5.6, 1.3, 2.4, 0.85, "移动网络", "#63b3ed"),
        (8.3, 1.3, 3.4, 0.85, "数据中心网络", "#63b3ed"),
    ]
    for x, y, w, h, label, color in boxes:
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.15",
                              facecolor=color, edgecolor="#1a365d", lw=1.2, alpha=0.9)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=9, color="white", fontproperties=_mpl_font, fontweight="bold")

    # 连接线
    for x in [1.9, 6.0, 10.1]:
        ax.plot([6.0, x], [5.5, 4.4], color="#1a365d", lw=1.2)
    for sx, tx in [(1.9, 1.4), (1.9, 4.1), (6.0, 6.8), (10.1, 10.0)]:
        ax.plot([sx, tx], [3.5, 2.15], color="#4a5568", lw=1.0, ls="--")

    ax.text(6, 0.35, "路由器将各网络互连 → 覆盖全球的 Internet（大写 I）",
            ha="center", fontsize=9, fontproperties=_mpl_font, color="#4a5568")
    return fig_to_image(fig, width=15.5 * cm, height=9 * cm)


def draw_arpanet_timeline():
    """ARPANET/Internet 发展时间线"""
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    ax.set_xlim(1955, 2030)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("互联网发展关键时间线", fontproperties=_mpl_font, fontsize=11, pad=6)
    ax.axhline(2, color="#2b6cb0", lw=2.5, xmin=0.05, xmax=0.95)

    events = [
        (1958, "ARPA成立", 3.2),
        (1969, "ARPANET\n四节点", 0.6),
        (1983, "采用\nTCP/IP", 3.2),
        (1990, "ARPANET\n退役", 0.6),
        (1993, "Mosaic\n浏览器", 3.2),
        (1995, "完全\n商业化", 0.6),
        (2007, "3G+\niPhone", 3.2),
        (2019, "5G\n商用", 0.6),
    ]
    for year, label, y in events:
        ax.plot(year, 2, "o", color="#c53030" if year in (1969, 1983) else "#2b6cb0",
                markersize=9, zorder=3)
        ax.plot([year, year], [2, y], color="#a0aec0", lw=1)
        ax.text(year, y + (0.25 if y > 2 else -0.35), f"{year}\n{label}",
                ha="center", va="bottom" if y > 2 else "top",
                fontsize=7.5, fontproperties=_mpl_font, color="#1a365d")
    ax.text(1969, 2.15, "★诞生说①", fontsize=7, color="#c53030",
            fontproperties=_mpl_font, ha="center")
    ax.text(1983, 2.15, "★诞生说②", fontsize=7, color="#c53030",
            fontproperties=_mpl_font, ha="center")
    return fig_to_image(fig, width=16 * cm, height=7.5 * cm)


def draw_protocol_stack_compare():
    """基于 TCP vs 基于 QUIC 的传输架构对比（示意）"""
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("传输架构对比示意：TCP 栈 vs QUIC 栈", fontproperties=_mpl_font, fontsize=11)

    def stack(x, layers, title, colors):
        ax.text(x + 1.5, 5.5, title, ha="center", fontsize=10,
                fontproperties=_mpl_font, fontweight="bold", color="#1a365d")
        y = 0.5
        for layer, c in zip(layers, colors):
            h = 0.85
            rect = FancyBboxPatch((x, y), 3.0, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                  facecolor=c, edgecolor="#1a365d", lw=1.2)
            ax.add_patch(rect)
            ax.text(x + 1.5, y + h / 2, layer, ha="center", va="center",
                    fontsize=9, fontproperties=_mpl_font, color="white", fontweight="bold")
            y += h + 0.12

    stack(0.8,
          ["应用 (HTTP/…)", "TLS", "TCP", "IP", "链路/物理"],
          "传统：基于 TCP",
          ["#2b6cb0", "#3182ce", "#4299e1", "#63b3ed", "#90cdf4"])
    stack(5.8,
          ["应用 (HTTP/3)", "QUIC(=加密传输)", "UDP", "IP", "链路/物理"],
          "新型：基于 QUIC",
          ["#276749", "#38a169", "#48bb78", "#68d391", "#9ae6b4"])
    ax.annotate("", xy=(5.5, 3), xytext=(4.1, 3),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=2))
    ax.text(4.8, 3.35, "演进", ha="center", fontsize=8,
            fontproperties=_mpl_font, color="#c53030")
    return fig_to_image(fig, width=15.5 * cm, height=8.2 * cm)


def draw_iso_ietf_structure():
    """标准化组织结构示意"""
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("互联网标准化相关组织关系（示意）", fontproperties=_mpl_font, fontsize=11)

    def box(x, y, w, h, text, color):
        r = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.12",
                           facecolor=color, edgecolor="#1a365d", lw=1.2)
        ax.add_patch(r)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=8.5, fontproperties=_mpl_font, color="white", fontweight="bold")

    box(3.0, 5.8, 4.0, 0.8, "ISOC 互联网协会", "#1a365d")
    box(3.0, 4.5, 4.0, 0.8, "IAB 互联网体系结构委员会", "#2b6cb0")
    box(0.5, 2.6, 4.0, 1.1, "IRSG / IRTF\n研究任务组(RG)\n只出研究报告", "#805ad5")
    box(5.5, 2.6, 4.0, 1.1, "IESG / IETF\n工程任务组(WG)\n制定协议标准", "#276749")
    box(0.8, 0.6, 3.5, 0.9, "ISO：OSI七层模型", "#c05621")
    box(5.5, 0.6, 4.0, 0.9, "ITU / IEEE / W3C / WiFi联盟", "#c05621")

    ax.plot([5, 5], [5.8, 5.3], color="#4a5568", lw=1.5)
    ax.plot([2.5, 7.5], [4.5, 4.5], color="#4a5568", lw=1.2)
    ax.plot([2.5, 2.5], [4.5, 3.7], color="#4a5568", lw=1.2)
    ax.plot([7.5, 7.5], [4.5, 3.7], color="#4a5568", lw=1.2)
    return fig_to_image(fig, width=15.5 * cm, height=9 * cm)


def draw_gray_failure():
    """Gray Failure 概念图"""
    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("故障可见性谱系：Gray Failure 的位置", fontproperties=_mpl_font, fontsize=11)

    continuum = [
        (0.5, "All Good\n一切正常", "#48bb78"),
        (3.0, "Masked Failure\n被掩盖的故障", "#ecc94b"),
        (5.5, "Gray Failure\n间歇/性能下降", "#ed8936"),
        (8.0, "Detected Failure\n明显不可用", "#e53e3e"),
    ]
    ax.annotate("", xy=(9.5, 2), xytext=(0.3, 2),
                arrowprops=dict(arrowstyle="->", color="#2d3748", lw=2))
    ax.text(5, 2.55, "故障可观测性 / 严重度 →", ha="center",
            fontsize=9, fontproperties=_mpl_font, color="#4a5568")
    for x, label, c in continuum:
        circ = Circle((x + 0.6, 1.5), 0.55, facecolor=c, edgecolor="#1a365d", lw=1.5, alpha=0.9)
        ax.add_patch(circ)
        ax.text(x + 0.6, 0.45, label, ha="center", va="top",
                fontsize=8, fontproperties=_mpl_font, color="#1a365d")
    ax.text(5, 3.4, "Gray Failure：难复现、难检测，是云规模系统管理的阿喀琉斯之踵",
            ha="center", fontsize=8.5, fontproperties=_mpl_font, color="#c53030")
    return fig_to_image(fig, width=15 * cm, height=7.2 * cm)


# ===================== 知识清单 =====================

KNOWLEDGE_ITEMS = []  # 统计条目


def add_item(story, text, style="CNBullet"):
    KNOWLEDGE_ITEMS.append(text)
    story.append(p(text, style))


def build_knowledge_pdf():
    path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm
    )
    story = []
    KNOWLEDGE_ITEMS.clear()

    story.append(p("计算机网络 · 第一讲", "CNSubtitle"))
    story.append(p("知识清单（课程介绍）", "CNTitle"))
    story.append(p("依据课件《第一讲_(1) 课程介绍》整理 · 供复习自查", "CNSubtitle"))
    story.append(hline())

    # ---- 模块0 课程组织 ----
    story.append(p("一、课程组织与学习要求", "CNH1"))
    story.append(p("1.1 课程目标", "CNH2"))
    for t in [
        "掌握计算机网络的基本概念。",
        "掌握以 TCP/IP 为核心的 Internet 各层协议的基本工作原理。",
        "掌握计算机网络的一些基本设计方法。",
        "通过网络实验，掌握协议的基本实现技术。",
        "为后续专题学习与研究奠定基础。",
    ]:
        add_item(story, t)

    story.append(p("1.2 主教材与参考书", "CNH2"))
    for t in [
        "【主教材】《计算机网络：自顶向下方法》（第7版），Kurose / Ross（陈鸣译）。",
        "【参考】Tanenbaum《计算机网络》第5版；Peterson / Davie《计算机网络：系统方法》第5版。",
        "【深入】Stevens《UNIX网络编程》《TCP/IP详解》《UNIX环境高级编程》；GNU libc 手册。",
        "讲义主要整合自 Kurose 官方讲义（课程对应第7版）与多方材料。",
    ]:
        add_item(story, t)

    story.append(p("1.3 考核与 Lab", "CNH2"))
    for t in [
        "成绩构成：平时 60%（4 次编程 Lab，每次 15%）+ 期末闭卷 40%。",
        "期末题型侧重：名词解释、辨析与简答、计算与证明；约 8–10 道大题。",
        "Lab 必须用 C/C++；每个 Lab 约 1000 行以内；以 DDL 前最后一次提交、平台评测为准。",
        "超时罚分：每超出 DDL 1 小时，扣除实际得分的 1%。",
        "Lab0 不计分，用于熟悉环境；勿面向测试样例编程，应设计完整程序架构。",
        "AI：允许 vibe coding，但需附完整 session 记录；严禁抄袭（改名亦算）；抄袭双方当次 0 分。",
    ]:
        add_item(story, t)

    story.append(p("1.4 答疑与课堂要求", "CNH2"))
    for t in [
        "答疑优先级：Piazza > 微信群 > 私信助教；须实名；不回应树洞。",
        "课堂不点名，但到课者勿干扰教学秩序；课程从零讲解，非“王者局”。",
    ]:
        add_item(story, t)

    # ---- 模块1 基本概念 ----
    story.append(p("二、通信网络与计算机网络基本概念", "CNH1"))
    story.append(p("2.1 核心定义", "CNH2"))
    for t in [
        "网络(Network) = 结点(Node) + 链路(Link)，可抽象为图(Graph)。",
        "通信网络：通过链路在结点间进行内容传递（历史：烽火台、驿站、电报、电话等）。",
        "计算机网络：结点为计算设备（PC、服务器、手机、路由器、交换机、智能设备等）。",
        "计算机网络链路：网线、光纤、无线媒介等。",
        "传输对象：由 0/1 比特构成的数字信息。",
    ]:
        add_item(story, t)

    story.append(p("2.2 与传统网络的区别维度", "CNH2"))
    for t in [
        "提供的服务：主体、功能、接口、内容。",
        "服务质量(QoS 视角)：丢失率、带宽、时延、稳定性。",
    ]:
        add_item(story, t)

    story.append(p("2.3 常见部署形态", "CNH2"))
    for t in [
        "家庭网络、企业网/校园网、移动网络、地区 ISP、国家或全球 ISP、内容提供商与数据中心网络。",
    ]:
        add_item(story, t)

    # ---- 模块2 历史 ----
    story.append(p("三、计算机网络发展历史", "CNH1"))
    story.append(p("3.1 阶段划分", "CNH2"))
    for t in [
        "60 年代：早期网络技术；1969 年 ARPANET 诞生。",
        "70 年代：网络互联技术，连接各小网络。",
        "80 年代：TCP/IP 成为标准（1983 年 ARPANET 采用 TCP/IP）。",
        "90 年代：WWW，爆炸式增长；1995 年互联网完全商业化。",
        "21 世纪：移动互联网、数据中心网络、AI 网络。",
    ]:
        add_item(story, t)

    story.append(p("3.2 ARPANET 关键节点", "CNH2"))
    for t in [
        "1957 苏联卫星 → 1958 美国成立 ARPA（后 DARPA）。",
        "1969.8 ARPANET：采用分组交换；首批四节点 UCLA / SRI / UCSB / Utah。",
        "早期三大标志相关：Paul Baran 的分布式架构 + 分组交换思想；早期架构；终端系统设计草案。",
        "1983 采用 TCP/IP；1990 退役并移交 NSF；1995 NSF 网络退役、完全商业化。",
        "互联网诞生两种说法：①1969 ARPANET 诞生；②1983 采用 TCP/IP。",
    ]:
        add_item(story, t)

    story.append(p("3.3 关键人物与荣誉（课件提及）", "CNH2"))
    for t in [
        "Robert Kahn、Vinton Cerf：TCP/IP，2004 图灵奖。",
        "Tim Berners-Lee：WWW 与浏览器，2016 图灵奖。",
        "Robert Metcalfe：以太网，2022 图灵奖。",
    ]:
        add_item(story, t)

    story.append(p("3.4 90 年代以来分期与特征", "CNH2"))
    for t in [
        "Web 1.0（约 1993–1999）：浏览器、门户、电商；ISDN ~64Kbps；下载/静态内容为主。",
        "Web 2.0（约 2000–2007）：博客、社交、视频；DSL/LAN ~10Mbps；用户产生数据、动态内容。",
        "移动互联（~2018）：导航、网购、互联网+；光纤入户+4G ~100Mbps。",
        "智能互联：万物互联；5G+ 一体化网络；网络成为 AI 重要基础设施（约 2014 起）。",
        "1993 Mosaic；1994 W3C；2000 泡沫但 Google 等崛起；2007 3G+iPhone、安卓收购。",
        "新技术爆发仍以 TCP/IP 为根基。",
    ]:
        add_item(story, t)

    story.append(p("3.5 其他国家早期方案（对比启示）", "CNH2"))
    for t in [
        "苏联：Kitov「红书」计划；Glushkov OGAS（经济控制论、分层结点、超前设想）—未成。",
        "各国曾有多种技术竞争（如英国 NPL、法国 CYCLADES）；美国最终以 TCP/IP + WWW 胜出。",
        "启示：重大战略需求 + 理论与原型并举 + 政府持续支持；成长靠简单实用路线、示范网、开放协作（IETF/RFC）、持续试错演进。",
    ]:
        add_item(story, t)

    story.append(p("3.6 Internet 与 internet", "CNH2"))
    for t in [
        "Internet（互联网/因特网）：专有名词；遵循 TCP/IP；路由器互连、覆盖全球的特定互连网。",
        "internet（互连网）：通用名词；泛指多个网络互连而成；协议不限于 TCP/IP。",
        "共同点：都是「网络的网络」。",
    ]:
        add_item(story, t)

    story.append(p("3.7 中国互联网要点", "CNH2"))
    for t in [
        "1987：首个电子邮件节点，北京→德国（「越过长城，走向世界」）。",
        "1994：64K 专线全功能接入互联网。",
        "宽带中国三阶段：全面提速(2013)、推广普及(2014–2015)、优化升级(2016–2020)；拨号→双绞线→光纤入户。",
        "牌照：2009 年 3G；2013 年 4G；2019 年 5G（含广电）。",
        "五大网络：CHINANET、UNINET、CMNET、CERNET、CSTNET。",
        "规模印象（课件数据）：国际出口带宽、4G/5G 基站、IPv4/IPv6、.CN 域名、APP 数量、网民规模等。",
    ]:
        add_item(story, t)

    # ---- 模块3 问题 ----
    story.append(p("四、当前计算机网络存在的问题", "CNH1"))
    story.append(p("4.1 总览", "CNH2"))
    for t in [
        "现有网络无预先完整蓝图；初衷偏军用；未预计用户/数据/应用规模。",
        "主要问题：安全与隐私、性能瓶颈、管理困难、政策法规与伦理道德。",
    ]:
        add_item(story, t)

    story.append(p("4.2 安全相关术语", "CNH2"))
    for t in [
        "早期假设：「一组相互信任的用户连接到一个透明的网络」——未充分考虑安全性。",
        "网络空间(Cyberspace)：陆海空天之后的第五大战略空间。",
        "病毒(Virus)：需某种用户交互才能传播（如打开带毒附件）。",
        "蠕虫(Worm)：无需用户明显交互即可运行与传播（扫描漏洞主机）。",
        "WannaCry：蠕虫式勒索；EternalBlue（永恒之蓝）用于传播；加密文件勒索比特币。",
        "DoS/DDoS：用虚假流量占资源，使合法用户无法获得服务（课件 AWS 案例）。",
        "拖库 / 洗库 / 撞库：盗取数据 → 变现 → 用泄露账号密码尝试登录其他站点。",
        "后门：绕过安全控制获取访问权；网络监听：截获传输信息（棱镜门讨论背景）。",
    ]:
        add_item(story, t)

    story.append(p("4.3 性能与需求", "CNH2"))
    for t in [
        "尼尔森定律：网络连接速度约每年增长 50%（低于摩尔定律）。",
        "安迪-比尔定律：硬件进步被软件/应用需求吃掉（What Andy gives, Bill takes away）。",
        "海量数据场景下，有时「卡车运硬盘」比因特网传更快（AWS Snowmobile：一次可达约 100PB）。",
    ]:
        add_item(story, t)

    story.append(p("4.4 网络管理难点", "CNH2"))
    for t in [
        "设备数量庞大、功能复杂；故障难复现与测试。",
        "Gray Failure：间歇性/随机丢失、性能下降等「灰色故障」；相对 Detected Failure / Masked Failure / All Good。",
        "现有工具：日志海量「大海捞针」；信息过底层，需人工拼接分析。",
    ]:
        add_item(story, t)

    story.append(p("4.5 社会与治理", "CNH2"))
    for t in [
        "身份与信任问题（「在互联网上没有人知道你是一条狗」）。",
        "平台治理、隐私法规（如欧盟 GDPR）成为重要议题。",
    ]:
        add_item(story, t)

    # ---- 模块4 发展 ----
    story.append(p("五、当今计算机网络的发展", "CNH1"))
    story.append(p("5.1 总体判断", "CNH2"))
    for t in [
        "计算机网络仍处于初级阶段；网络性能是永恒追求。",
        "中国现状概括：上层应用强、底层通信技术强、中间网络体系结构相对薄弱。",
    ]:
        add_item(story, t)

    story.append(p("5.2 未来网络计划印象", "CNH2"))
    for t in [
        "美国 NSF 未来网络计划；业界新型网络技术投资。",
        "DARPA Pronto：网络可编程、面向 5G、网络即分布式计算、自动化验证、闭环控制、开放测试环境。",
        "中国：973「未来互联网体系结构」、重点研发「宽带通信和新型网络」等。",
    ]:
        add_item(story, t)

    story.append(p("5.3 新型网络场景", "CNH2"))
    for t in [
        "移动互联网：无线信道更不可靠；固定→移动。",
        "数据中心网络：大规模（数十万服务器）、低时延关乎收益。",
        "主机/虚拟机/容器网络；卫星网络；AI 智算网络（通信墙、跨数据中心）。",
    ]:
        add_item(story, t)

    story.append(p("5.4 热点技术四象限", "CNH2"))
    for t in [
        "新型硬件：可编程交换机（网内计算）、智能网卡（计算卸载）、RDMA 等；网络从「黑盒管道」到可卸载计算。",
        "新型协议：需求与硬件推动协议变革（课件对比基于 TCP 与基于 QUIC 的传输架构）。",
        "新型软件：如 DPDK（用户态直接操作网卡）、DPU；旧假设「内存访问 >> 网络 I/O」需重审。",
        "网络数据分析：目标——历史可追溯、现状可感知、未来可预测；控制面/数据面协同与智能化。",
    ]:
        add_item(story, t)

    # ---- 模块5 标准与学术 ----
    story.append(p("六、标准化组织与学术会议", "CNH1"))
    story.append(p("6.1 国际组织", "CNH2"))
    for t in [
        "ISO：OSI 七层参考模型。",
        "ITU：政府间电信机构。",
        "ISOC → IAB；其下 IRTF（RG，出研究报告）与 IETF（WG，制定协议标准）；IRSG/IESG 为指导小组。",
        "另有 IEEE、WiFi 联盟、W3C 等。",
    ]:
        add_item(story, t)

    story.append(p("6.2 中国：CCSA", "CNH2"))
    for t in [
        "中国通信标准化协会 CCSA（2002 年成立）；下设多个 TC（互联网与应用、无线、安全、物联网等）。",
    ]:
        add_item(story, t)

    story.append(p("6.3 重要学术会议", "CNH2"))
    for t in [
        "ACM SIGCOMM：网络领域最顶级会议（接收量极少）。",
        "USENIX NSDI：网络系统；影响力近年与 SIGCOMM 接近。",
        "IEEE INFOCOM：规模大，覆盖面广。",
        "ACM MobiCom：无线网络顶尖会议。",
    ]:
        add_item(story, t)

    # ---- 易混点 & 记忆 ----
    story.append(p("七、易混点对照", "CNH1"))
    data = [
        [p("<b>概念 A</b>", "CNSmall"), p("<b>概念 B</b>", "CNSmall"), p("<b>辨析要点</b>", "CNSmall")],
        [p("Internet", "CNBody"), p("internet", "CNBody"),
         p("专指全球 TCP/IP 互连网 vs 泛指互连网络", "CNBody")],
        [p("病毒 Virus", "CNBody"), p("蠕虫 Worm", "CNBody"),
         p("需用户交互传播 vs 可自主扫描传播", "CNBody")],
        [p("通信网络", "CNBody"), p("计算机网络", "CNBody"),
         p("广义内容传递 vs 数字比特+计算设备结点", "CNBody")],
        [p("IETF", "CNBody"), p("IRTF", "CNBody"),
         p("工程标准(WG) vs 研究报告(RG)", "CNBody")],
        [p("拖库", "CNBody"), p("撞库", "CNBody"),
         p("盗走某站数据 vs 拿泄露凭证试其他站", "CNBody")],
        [p("Detected Failure", "CNBody"), p("Gray Failure", "CNBody"),
         p("明显不可用 vs 间歇/降质难检测", "CNBody")],
        [p("1969 诞生说", "CNBody"), p("1983 诞生说", "CNBody"),
         p("ARPANET 建网 vs 全面采用 TCP/IP", "CNBody")],
    ]
    t = Table(data, colWidths=[3.2 * cm, 3.2 * cm, 9.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C_PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("BACKGROUND", (0, 1), (-1, -1), C_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.4, C_LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, C_LIGHT]),
    ]))
    story.append(t)
    for row in data[1:]:
        KNOWLEDGE_ITEMS.append("易混点")

    story.append(p("八、记忆要点速记", "CNH1"))
    for t in [
        "一图抽象：网络 = 结点 + 链路；Internet = 网络的网络（IP）。",
        "两条诞生说：1969 / 1983；两条定律印象：尼尔森（带宽年增~50%）、安迪-比尔（需求吃掉硬件红利）。",
        "安全三件套对比：病毒 / 蠕虫 / 勒索+漏洞利用；攻击印象：DDoS；账号：拖洗撞。",
        "管理关键词：Gray Failure；发展关键词：可编程、卸载、QUIC、数据分析可追溯可感知可预测。",
        "标准分工：IETF 定标准，IRTF 做研究；顶会：SIGCOMM / NSDI / INFOCOM / MobiCom。",
        "本讲阅读：教材 1.7；补充 Brief History of the Internet。",
    ]:
        add_item(story, t)

    story.append(Spacer(1, 8))
    story.append(hline())
    story.append(p(f"本清单整理条目约 {len(KNOWLEDGE_ITEMS)} 条（含易混对照项）。复习时建议：先盖住释义自述，再对照课件时间线与组织结构图。", "CNSmall"))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, len(KNOWLEDGE_ITEMS)


# ===================== 测试题 =====================

def build_quiz_pdf():
    path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.6 * cm, bottomMargin=1.6 * cm
    )
    story = []
    stats = {"单选": 0, "多选": 0, "判断": 0, "填空": 0, "简答": 0, "计算": 0, "画图": 0, "论述": 0}

    story.append(p("计算机网络 · 第一讲", "CNSubtitle"))
    story.append(p("测试题（含答案与解析）", "CNTitle"))
    story.append(p("题目在前 · 答案与解析在后 · 紧扣《课程介绍》课件", "CNSubtitle"))
    story.append(hline())

    # ========== 题目部分 ==========
    story.append(p("【第一部分】试  题", "CNH1"))

    # --- 单选 ---
    story.append(p("一、单项选择题（每题 2 分，共 16 分）", "CNH2"))
    singles = [
        ("本课程主教材是：",
         ["A. Tanenbaum《计算机网络》第5版",
          "B. Kurose/Ross《计算机网络：自顶向下方法》第7版",
          "C. Stevens《TCP/IP详解》",
          "D. Peterson/Davie《计算机网络：系统方法》"],
         "中"),
        ("平时成绩中，编程 Lab 共占总评的：",
         ["A. 40%", "B. 50%", "C. 60%", "D. 70%"], "易"),
        ("ARPANET 最初四个节点不包括：",
         ["A. UCLA", "B. MIT", "C. SRI", "D. Utah"], "中"),
        ("关于 Internet 与 internet，正确的是：",
         ["A. 二者完全等价，大小写无区别",
          "B. Internet 特指全球 TCP/IP 互连网；internet 泛指互连网络",
          "C. internet 必须使用 TCP/IP，Internet 可用任意协议",
          "D. Internet 是通用名词，internet 是专用名词"], "易"),
        ("下列哪一项最符合蠕虫（Worm）的特征？",
         ["A. 必须打开邮件附件才会传播",
          "B. 无需用户明显交互即可运行并扫描漏洞主机传播",
          "C. 只能通过 U 盘拷贝传播",
          "D. 等同于后门程序"], "中"),
        ("尼尔森定律大致描述的是：",
         ["A. CPU 晶体管数量约每 18–24 个月翻倍",
          "B. 网络连接速度每年约增长 50%",
          "C. 软件需求永远不变",
          "D. 存储价格每年下降 50%"], "中"),
        ("在 ISOC/IAB 体系中，实际制定互联网协议标准的主要是：",
         ["A. IRTF", "B. IETF", "C. ISO 全部工作", "D. 仅 W3C"], "易"),
        ("我国通过 64K 专线实现与互联网全功能连接大约在：",
         ["A. 1987 年", "B. 1994 年", "C. 2009 年", "D. 2019 年"], "中"),
    ]
    for i, (q, opts, diff) in enumerate(singles, 1):
        stats["单选"] += 1
        story.append(p(f"{i}. （{diff}）{q}", "CNQ"))
        for o in opts:
            story.append(p(o, "CNOpt"))

    # --- 多选 ---
    story.append(p("二、多项选择题（每题 3 分，共 15 分；少选/错选不得分）", "CNH2"))
    multis = [
        ("课程目标包括以下哪些？",
         ["A. 掌握基本概念", "B. 掌握 TCP/IP 为核心的各层协议原理",
          "C. 通过实验掌握协议实现技术", "D. 要求课上必须点名签到"], "易"),
        ("计算机网络区别于传统通信网络时，课件提到的服务质量相关指标包括：",
         ["A. 丢失率", "B. 带宽", "C. 时延", "D. 稳定性"], "易"),
        ("下列属于课件所述「当前网络主要问题」的有：",
         ["A. 安全漏洞与隐私泄露", "B. 性能瓶颈",
          "C. 管理困难", "D. 政策法规与伦理道德"], "易"),
        ("关于 Lab 与 AI 使用规定，正确的有：",
         ["A. 必须用 C/C++ 实现",
          "B. 允许 vibe coding 但需提交完整 AI session 记录",
          "C. 修改他人代码的变量名后提交不算抄袭",
          "D. 抄袭提供方与抄袭方当次作业均可 0 分"], "中"),
        ("下列会议/组织对应关系正确的有：",
         ["A. ACM SIGCOMM — 网络顶会",
          "B. ACM MobiCom — 无线网络领域重要会议",
          "C. IRTF — 以制定强制国标为唯一职责",
          "D. CCSA — 中国通信标准化协会"], "难"),
    ]
    for i, (q, opts, diff) in enumerate(multis, 1):
        stats["多选"] += 1
        story.append(p(f"{i}. （{diff}）{q}", "CNQ"))
        for o in opts:
            story.append(p(o, "CNOpt"))

    # --- 判断 ---
    story.append(p("三、判断题（每题 2 分，共 12 分；正确打 √，错误打 × 并在草稿改正）", "CNH2"))
    judges = [
        ("网络可以抽象为图，其中结点与链路分别对应图的顶点与边。", "易"),
        ("1995 年 NSF 网络退役后，互联网进入完全商业化阶段。", "易"),
        ("苏联 OGAS 计划最终建成并长期运行，成为与 Internet 并行的全球网络。", "中"),
        ("Gray Failure 指网站完全无法访问这类「一眼能看出」的故障。", "中"),
        ("IETF 工作组制定协议标准；IRTF 研究组通常只出研究报告、不制定协议标准。", "中"),
        ("DDL 后每超时 1 小时扣除该 Lab「满分」的 1%（与实际得分无关）。", "难"),
    ]
    for i, (q, diff) in enumerate(judges, 1):
        stats["判断"] += 1
        story.append(p(f"{i}. （{diff}）{q}　　（  ）", "CNQ"))

    # --- 填空 ---
    story.append(p("四、填空题（每空 2 分，共 16 分）", "CNH2"))
    fills = [
        ("计算机网络的传输对象是由 ______ 构成的数字信息。", "易"),
        ("ARPANET 创新地采用了 ______ 交换技术（相对电路交换的电话网思路）。", "易"),
        ("Internet 也称为因特网，由多个网络组成，常被称为「______ 的网络」。", "易"),
        ("病毒传播通常需要某种形式的 ______；蠕虫则往往无需用户明显交互。", "中"),
        ("WannaCry 利用 NSA 泄露的漏洞利用工具 ______（永恒之蓝）进行传播。", "中"),
        ("拒绝服务攻击通过制造大量 ______ 占用资源，使合法用户无法获得服务。", "中"),
        ("我国五大网络包括电信 CHINANET、联通 UNINET、移动 CMNET、教育网 ______ 与科技网 CSTNET。", "中"),
        ("网络数据分析的目标被概括为：历史可追溯、现状可感知、未来可 ______。", "难"),
    ]
    for i, (q, diff) in enumerate(fills, 1):
        stats["填空"] += 1
        story.append(p(f"{i}. （{diff}）{q}", "CNQ"))

    # --- 简答 ---
    story.append(p("五、简答题（每题 6 分，共 18 分）", "CNH2"))
    shorts = [
        ("用课件观点说明：什么是通信网络？计算机网络在结点、链路、传输对象上有何具体化？", "中"),
        ("简述互联网诞生的两种说法，并各举一位与 TCP/IP 或 WWW 相关的关键人物。", "中"),
        ("解释「拖库—洗库—撞库」链条，并说明为何「不同网站使用同一密码」风险更高。", "难"),
    ]
    for i, (q, diff) in enumerate(shorts, 1):
        stats["简答"] += 1
        story.append(p(f"{i}. （{diff}）{q}", "CNQ"))
        story.append(Spacer(1, 28))

    # --- 计算 ---
    story.append(p("六、计算题（每题 8 分，共 16 分）", "CNH2"))
    calcs = [
        ("某同学 Lab 实测得分 90 分，但超过 DDL 共 10 小时才提交最终版。按课件「每超出 DDL 1 小时扣除实际得分 1%」的规则，其该次 Lab 计入成绩约为多少分？（写出算式）", "中"),
        ("按尼尔森定律「网络连接速度每年增长约 50%」粗算：若某地宽带基线为 100 Mbps，在增长率不变的理想假设下，约几年后速度可达到约 760 Mbps 量级？（提示：1.5^n ≈ 7.6，可估算 n；需写出思路）", "难"),
    ]
    for i, (q, diff) in enumerate(calcs, 1):
        stats["计算"] += 1
        story.append(p(f"{i}. （{diff}）{q}", "CNQ"))
        story.append(Spacer(1, 36))

    # --- 画图 ---
    story.append(p("七、画图题（每题 10 分，共 20 分）", "CNH2"))
    story.append(p(
        "1. （中）请画出「通信网络抽象为图」的示意图：至少包含 5 个结点与若干链路，并标注何为 Node、何为 Link；用一句话说明在计算机网络中沿链路传递的是什么。",
        "CNQ"))
    story.append(p("【作答区】请在下方空白处作图：", "CNSmall"))
    story.append(Spacer(1, 90))

    story.append(p(
        "2. （难）结合课件，绘制 Internet「网络的网络」层次示意（可包含：全球/国家 ISP、地区 ISP、家庭/企业/校园/移动、内容提供商或数据中心等），并标明互连关系。",
        "CNQ"))
    story.append(p("【作答区】请在下方空白处作图：", "CNSmall"))
    story.append(Spacer(1, 100))
    stats["画图"] += 2

    # --- 论述 ---
    story.append(p("八、论述题（每题 12 分，共 24 分）", "CNH2"))
    essays = [
        ("（难）有人说：「互联网是事先精密设计的完美蓝图产物。」请结合课件中关于互联网诞生与成长的论述，批判或修正这一说法，并总结对工程创新的启示（不少于要点式论述）。", "难"),
        ("（难）从「安全、性能、管理、治理」四个角度，综述当前计算机网络面临的主要挑战，并各举课件中的一例技术或社会现象加以说明；最后用 2–3 句话谈谈「网络可编程 / 网内计算 / 数据分析」为何可能成为应对思路。", "难"),
    ]
    for i, (q, diff) in enumerate(essays, 1):
        stats["论述"] += 1
        story.append(p(f"{i}. {q}", "CNQ"))
        story.append(Spacer(1, 70))

    story.append(PageBreak())

    # ========== 答案部分 ==========
    story.append(p("【第二部分】答案与详细解析", "CNH1"))
    story.append(p("以下解析均回溯本讲课件考点；答题时请先独立完成第一部分。", "CNSmall"))
    story.append(hline())

    story.append(p("一、单选题答案", "CNH2"))
    single_ans = [
        ("B", "主教材为 Kurose/Ross《自顶向下方法》第7版；A/C/D 为参考或深入阅读。"),
        ("C", "平时 60% = 4 次 Lab×15%；期末闭卷 40%。"),
        ("B", "四节点为 UCLA、SRI、UCSB、Utah；MIT 不在最初四节点中。"),
        ("B", "Internet 专指全球 TCP/IP 互连网；internet 泛指互连；协议方面 Internet 用 TCP/IP，internet 还可用其他协议。"),
        ("B", "蠕虫可自主传播；A 更像病毒常见传播方式；后门是绕过安全控制的另一概念。"),
        ("B", "尼尔森定律：连接速度年增约 50%，且低于摩尔定律增速印象。"),
        ("B", "IETF（经 IESG）实际制定协议标准；IRTF 侧重研究、出报告。"),
        ("B", "1987 首封邮件节点；1994 全功能接入；2009/2019 与 3G/5G 牌照相关。"),
    ]
    for i, (a, exp) in enumerate(single_ans, 1):
        story.append(p(f"{i}. 答案：{a}", "CNAns"))
        story.append(p(f"解析：{exp}", "CNExplain"))

    story.append(p("二、多选题答案", "CNH2"))
    multi_ans = [
        ("ABC", "D 错误：课堂明确不点名。目标四条均围绕概念、TCP/IP 原理、设计方法、实验与研究基础。"),
        ("ABCD", "课件在「区别于传统网络」中列出丢失率、带宽、时延、稳定性。"),
        ("ABCD", "课件「当前网络的主要问题」四条全部列出。"),
        ("ABD", "C 错误：改函数/变量名仍属抄袭；A/B/D 符合 Lab 与 AI 政策表。"),
        ("ABD", "C 错误：IRTF 主要出研究报告而非「制定强制国标」；SIGCOMM/MobiCom/CCSA 对应正确。"),
    ]
    for i, (a, exp) in enumerate(multi_ans, 1):
        story.append(p(f"{i}. 答案：{a}", "CNAns"))
        story.append(p(f"解析：{exp}", "CNExplain"))

    story.append(p("三、判断题答案", "CNH2"))
    judge_ans = [
        ("√", "课件：网络 = 结点 + 链路，可抽象为图。"),
        ("√", "1995 年 NSF 网络退役，互联网完全商业化。"),
        ("×", "OGAS 随 Glushkov 去世、苏联解体等未能建成全球运行网络；对比突出 Internet 演进路径。"),
        ("×", "网站无法访问属于 Detected Failure；Gray Failure 指间歇性丢失、性能下降等灰色故障。"),
        ("√", "课件结构图：IRTF 只出研究报告；IETF 实际制定协议标准。"),
        ("×", "扣除的是「实际得分」的 1%/小时，不是按满分扣。"),
    ]
    for i, (a, exp) in enumerate(judge_ans, 1):
        story.append(p(f"{i}. 答案：{a}", "CNAns"))
        story.append(p(f"解析：{exp}", "CNExplain"))

    story.append(p("四、填空题答案", "CNH2"))
    fill_ans = [
        ("0/1 比特（或比特）", "计算机网络传输数字信息，对象是比特流。"),
        ("分组（packet）", "相对电话网电路交换，ARPANET 采用分组交换。"),
        ("网络", "「网络的网络」是 Internet 经典表述。"),
        ("用户交互", "病毒 vs 蠕虫的核心对比点。"),
        ("EternalBlue / 永恒之蓝", "WannaCry = 蠕虫传播部分 + 勒索加密部分。"),
        ("虚假流量（或恶意/垃圾流量）", "DoS/DDoS 占用带宽或服务资源。"),
        ("CERNET", "五大网络名称需记忆。"),
        ("预测", "「历史可追溯、现状可感知、未来可预测」。"),
    ]
    for i, (a, exp) in enumerate(fill_ans, 1):
        story.append(p(f"{i}. 答案：{a}", "CNAns"))
        story.append(p(f"解析：{exp}", "CNExplain"))

    story.append(p("五、简答题答案要点", "CNH2"))
    story.append(p("1. 参考答案：", "CNAns"))
    story.append(p(
        "通信网络：通过链路在结点间传递内容的网络，可抽象为图。计算机网络中：结点具体化为各类计算设备（主机、路由器、交换机、智能设备等）；链路为网线/光纤/无线媒介等；传输对象为 0/1 比特构成的数字信息。还可从服务主体/功能/接口/内容以及丢失率、带宽、时延、稳定性等 QoS 角度对比传统网络。",
        "CNExplain"))
    story.append(p("评分要点：定义2分；结点/链路/比特各点到位4分。", "CNRubric"))

    story.append(p("2. 参考答案：", "CNAns"))
    story.append(p(
        "说法①：1969 年 ARPANET 诞生；说法②：1983 年 ARPANET 采用 TCP/IP。人物例：Kahn/Cerf 与 TCP/IP（2004 图灵奖）；Berners-Lee 与 WWW（2016 图灵奖）；亦可提 Metcalfe 与以太网。",
        "CNExplain"))
    story.append(p("评分要点：两种说法各2分；人物与贡献匹配2分。", "CNRubric"))

    story.append(p("3. 参考答案：", "CNAns"))
    story.append(p(
        "拖库：盗走某站点用户资料；洗库：对黑产数据清洗变现；撞库：拿泄露的账号密码去其他网站碰运气登录。若多站同密，一处泄露即可导致「撞库」连锁失陷，故需独特强密码与安全习惯。",
        "CNExplain"))
    story.append(p("评分要点：三术语各1.5分；风险论述1.5分。", "CNRubric"))

    story.append(p("六、计算题答案", "CNH2"))
    story.append(p("1. 算式与结果：", "CNAns"))
    story.append(p(
        "超时 10 小时 → 扣除实际得分的 10%。计入成绩 = 90 × (1 − 10%) = 90 × 0.9 = 81 分。考点：罚的是实际得分百分比，而非满分。",
        "CNExplain"))
    story.append(p("评分：公式正确4分；计算正确3分；说明「实际得分」1分。", "CNRubric"))

    story.append(p("2. 思路与估算：", "CNAns"))
    story.append(p(
        "每年 ×1.5，求最小正整数 n 使 100 × 1.5^n ≥ 760，即 1.5^n ≥ 7.6。尝试：1.5^4=5.0625；1.5^5=7.59375 ≈ 7.6。故约 n≈5 年，速度约 100×7.59375≈759 Mbps，达到约 760 Mbps 量级。注意：这是定律粗算，非精确工程预测。",
        "CNExplain"))
    story.append(p("评分：列出不等式/递推3分；估算 n=5 合理4分；说明假设局限1分。", "CNRubric"))

    story.append(PageBreak())
    story.append(p("七、画图题参考图与评分", "CNH2"))

    story.append(p("1. 参考作图（结点+链路抽象为图）：", "CNAns"))
    story.append(draw_network_graph())
    story.append(p(
        "文字要点：圆点=Node（结点），连线=Link（链路）；计算机网络中传递 0/1 比特数字信息。",
        "CNExplain"))
    story.append(p("评分：结构正确4分；标注 Node/Link 3分；比特说明2分；清晰美观1分。", "CNRubric"))

    story.append(Spacer(1, 6))
    story.append(p("2. 参考作图（Internet 网络的网络）：", "CNAns"))
    story.append(draw_internet_hierarchy())
    story.append(p(
        "文字要点：上层 ISP 汇聚，下层接入家庭/企业/移动等，旁路或上层连接内容提供商与数据中心；整体由路由器互连、以 IP 为基础。",
        "CNExplain"))
    story.append(p("评分：层次≥3 层 4分；实体命名合理3分；互连关系2分；IP/网络的网络点题1分。", "CNRubric"))

    story.append(Spacer(1, 8))
    story.append(p("【补充示意图·供复习】发展时间线 / 协议栈对比 / 标准组织 / Gray Failure", "CNH3"))
    story.append(draw_arpanet_timeline())
    story.append(Spacer(1, 4))
    story.append(draw_protocol_stack_compare())
    story.append(Spacer(1, 4))
    story.append(draw_iso_ietf_structure())
    story.append(Spacer(1, 4))
    story.append(draw_gray_failure())

    story.append(p("八、论述题评分要点与示范提纲", "CNH2"))
    story.append(p("1. 示范提纲：", "CNAns"))
    story.append(p(
        "①否定「事先完美蓝图」：课件强调无事先蓝图，靠千万科学家工程师试错演进。②诞生：战略需求（冷战/卫星冲击）、分组交换理论与原型、政府持续支持。③成长：TCP/IP 简单实用、科教示范网、IETF/RFC 开放协作。④启示：重大问题驱动、理论与系统并举、开放标准、容忍演进。",
        "CNExplain"))
    story.append(p(
        "评分要点（12分）：批判「完美蓝图」2分；诞生要素≥2点 3分；成长要素≥2点 3分；工程启示2分；表述条理2分。",
        "CNRubric"))

    story.append(p("2. 示范提纲：", "CNAns"))
    story.append(p(
        "安全：早期信任假设失效；病毒/蠕虫/WannaCry、DDoS、拖洗撞、后门与监听。性能：需求爆炸 vs 尼尔森增速；Snowmobile 极端案例。管理：规模与复杂性、Gray Failure、日志大海捞针。治理：平台权力、隐私法规（GDPR）、社会伦理。展望：可编程交换机/智能网卡做网内计算与卸载；QUIC 等协议演进；数据分析使网络可追溯/可感知/可预测，支撑自动化运维与闭环控制。",
        "CNExplain"))
    story.append(p(
        "评分要点（12分）：四角度各2分（共8）；每角例子到位；技术展望2分；综合表述2分。",
        "CNRubric"))

    story.append(Spacer(1, 10))
    story.append(hline())
    total = sum(stats.values())
    story.append(p(
        f"题量统计：单选{stats['单选']} · 多选{stats['多选']} · 判断{stats['判断']} · 填空{stats['填空']} · "
        f"简答{stats['简答']} · 计算{stats['计算']} · 画图{stats['画图']} · 论述{stats['论述']}　合计 {total} 题。",
        "CNCenter"))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, stats, total


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    kpath, kcount = build_knowledge_pdf()
    print("KNOWLEDGE_PDF", kpath)
    print("KNOWLEDGE_ITEMS", kcount)
    qpath, stats, total = build_quiz_pdf()
    print("QUIZ_PDF", qpath)
    print("STATS", stats)
    print("TOTAL", total)


if __name__ == "__main__":
    main()
