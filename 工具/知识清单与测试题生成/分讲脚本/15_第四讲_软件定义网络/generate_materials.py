# -*- coding: utf-8 -*-
"""第四讲 网络层(4)软件定义网络 — 知识清单 + 测试题(含答案) PDF"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, HRFlowable,
)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Rectangle

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\15_第四讲_软件定义网络"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

FONT = "MSYH"
FONT_BOLD = "MSYHBD"
for path, name in [
    (r"C:\Windows\Fonts\msyh.ttc", FONT),
    (r"C:\Windows\Fonts\msyhbd.ttc", FONT_BOLD),
]:
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))
        except Exception:
            pdfmetrics.registerFont(TTFont(name, path))
if FONT_BOLD not in pdfmetrics.getRegisteredFontNames():
    FONT_BOLD = FONT

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

C_PRIMARY = HexColor("#1a365d")
C_ACCENT = HexColor("#2b6cb0")
C_EASY = HexColor("#276749")
C_HARD = HexColor("#c53030")
C_ANS = HexColor("#744210")
PAGE_W, PAGE_H = A4


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CNTitle", fontName=FONT_BOLD, fontSize=18, leading=24,
                               alignment=TA_CENTER, textColor=C_PRIMARY, spaceAfter=12))
    styles.add(ParagraphStyle(name="CNSub", fontName=FONT, fontSize=11, leading=16,
                              alignment=TA_CENTER, textColor=HexColor("#4a5568"), spaceAfter=10))
    styles.add(ParagraphStyle(name="CNH1", fontName=FONT_BOLD, fontSize=14, leading=20,
                              textColor=C_PRIMARY, spaceBefore=14, spaceAfter=8))
    styles.add(ParagraphStyle(name="CNH2", fontName=FONT_BOLD, fontSize=12, leading=17,
                              textColor=C_ACCENT, spaceBefore=10, spaceAfter=6))
    styles.add(ParagraphStyle(name="CNH3", fontName=FONT_BOLD, fontSize=11, leading=15,
                              textColor=HexColor("#2d3748"), spaceBefore=8, spaceAfter=4))
    styles.add(ParagraphStyle(name="CNBody", fontName=FONT, fontSize=10, leading=15,
                              alignment=TA_JUSTIFY, spaceAfter=4))
    styles.add(ParagraphStyle(name="CNBullet", fontName=FONT, fontSize=10, leading=14.5,
                              leftIndent=12, spaceAfter=2))
    styles.add(ParagraphStyle(name="CNItem", fontName=FONT, fontSize=10, leading=14.5,
                              leftIndent=6, spaceAfter=3))
    styles.add(ParagraphStyle(name="CNSmall", fontName=FONT, fontSize=9, leading=13,
                              textColor=HexColor("#4a5568")))
    styles.add(ParagraphStyle(name="CNQ", fontName=FONT, fontSize=10.5, leading=15.5,
                              spaceBefore=6, spaceAfter=4))
    styles.add(ParagraphStyle(name="CNAns", fontName=FONT, fontSize=10, leading=14.5,
                              textColor=C_ANS, spaceAfter=3, leftIndent=6))
    styles.add(ParagraphStyle(name="CNTag", fontName=FONT_BOLD, fontSize=9, leading=12,
                              textColor=white))
    styles.add(ParagraphStyle(name="CNCenter", fontName=FONT, fontSize=10, leading=14,
                              alignment=TA_CENTER))
    return styles


S = make_styles()


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(C_PRIMARY)
    canvas.rect(0, PAGE_H - 12, PAGE_W, 12, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#e2e8f0"))
    canvas.rect(0, 0, PAGE_W, 18, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#4a5568"))
    canvas.setFont(FONT, 8)
    canvas.drawString(2 * cm, 6, "计算机网络 · 第四讲 网络层(4)软件定义网络")
    canvas.drawRightString(PAGE_W - 2 * cm, 6, f"第 {doc.page} 页")
    canvas.restoreState()


def p(text, style="CNBody"):
    return Paragraph(str(text).replace("\n", "<br/>"), S[style])


def h1(t):
    return Paragraph(t, S["CNH1"])


def h2(t):
    return Paragraph(t, S["CNH2"])


def h3(t):
    return Paragraph(t, S["CNH3"])


def bullet(t):
    return Paragraph("• " + t, S["CNBullet"])


def item(num, t):
    return Paragraph(f"<b>{num}.</b> {t}", S["CNItem"])


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=HexColor("#cbd5e0"),
                      spaceBefore=4, spaceAfter=8)


def tag(label, color):
    t = Table([[Paragraph(label, S["CNTag"])]], colWidths=[2.2 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def save_fig(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def img(path, width=16 * cm):
    return Image(path, width=width, height=width * 0.55, kind="proportional")


# ===================== FIGURES =====================

def fig_traditional_vs_sdn():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax in axes:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis("off")

    ax = axes[0]
    ax.set_title("传统网络层", fontsize=12, fontweight="bold", color="#1a365d")
    for i, x in enumerate([1.5, 4, 6.5, 8.5]):
        ax.add_patch(FancyBboxPatch((x - 0.7, 2.5), 1.4, 4.5, boxstyle="round,pad=0.02",
                                    facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.2))
        ax.add_patch(FancyBboxPatch((x - 0.55, 5.5), 1.1, 1.1, boxstyle="round,pad=0.02",
                                    facecolor="#fed7d7", edgecolor="#c53030"))
        ax.text(x, 6.05, "控制\n平面", ha="center", va="center", fontsize=7)
        ax.add_patch(FancyBboxPatch((x - 0.55, 3.0), 1.1, 1.8, boxstyle="round,pad=0.02",
                                    facecolor="#c6f6d5", edgecolor="#276749"))
        ax.text(x, 3.9, f"数据\n平面\nR{i+1}", ha="center", va="center", fontsize=7)
    ax.annotate("", xy=(7.8, 6.0), xytext=(2.2, 6.0),
                arrowprops=dict(arrowstyle="<->", color="#c53030", lw=1.2))
    ax.text(5, 7.2, "分布式路由协议协作\n（每台设备自带复杂控制）", ha="center", fontsize=8, color="#c53030")
    ax.text(5, 1.2, "紧耦合：硬件+OS+应用封闭", ha="center", fontsize=8,
            bbox=dict(boxstyle="round", facecolor="#fff5f5", edgecolor="#fc8181"))

    ax = axes[1]
    ax.set_title("软件定义网络 SDN", fontsize=12, fontweight="bold", color="#1a365d")
    ax.add_patch(FancyBboxPatch((2.5, 7.2), 5, 1.8, boxstyle="round,pad=0.03",
                                facecolor="#fed7d7", edgecolor="#c53030", lw=1.5))
    ax.text(5, 8.3, "远程控制器（逻辑中心）\nRemote Controller", ha="center", va="center",
            fontsize=9, fontweight="bold")
    for i, x in enumerate([1.5, 4, 6.5, 8.5]):
        ax.add_patch(FancyBboxPatch((x - 0.7, 1.8), 1.4, 3.2, boxstyle="round,pad=0.02",
                                    facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.2))
        ax.add_patch(FancyBboxPatch((x - 0.55, 3.8), 1.1, 0.85, boxstyle="round,pad=0.02",
                                    facecolor="#fefcbf", edgecolor="#d69e2e"))
        ax.text(x, 4.2, "CA", ha="center", va="center", fontsize=8, fontweight="bold")
        ax.add_patch(FancyBboxPatch((x - 0.55, 2.1), 1.1, 1.3, boxstyle="round,pad=0.02",
                                    facecolor="#c6f6d5", edgecolor="#276749"))
        ax.text(x, 2.75, f"数据\n平面", ha="center", va="center", fontsize=7)
        ax.annotate("", xy=(x, 5.0), xytext=(x, 7.15),
                    arrowprops=dict(arrowstyle="<->", color="#744210", lw=1.0))
    ax.text(5, 0.7, "控制/数据分离；CA 轻量交互，计算在中心", ha="center", fontsize=8,
            bbox=dict(boxstyle="round", facecolor="#f0fff4", edgecolor="#68d391"))
    fig.tight_layout()
    return save_fig(fig, "trad_vs_sdn.png")


def fig_sdn_architecture():
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("SDN 三层架构与南北向接口", fontsize=13, fontweight="bold", pad=8)

    # apps
    apps = [("routing", 1.2), ("access control", 4.5), ("load balance", 7.8)]
    for name, x in apps:
        ax.add_patch(FancyBboxPatch((x, 8.0), 2.8, 1.2, boxstyle="round,pad=0.03",
                                    facecolor="#e9d8fd", edgecolor="#6b46c1", lw=1.2))
        ax.text(x + 1.4, 8.6, name, ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(6, 9.5, "网络控制应用（可第三方开发）", ha="center", fontsize=9, color="#553c9a")

    # northbound
    ax.annotate("", xy=(6, 6.9), xytext=(6, 7.9),
                arrowprops=dict(arrowstyle="<->", color="#6b46c1", lw=1.8))
    ax.text(8.6, 7.35, "北向接口 Northbound API\n（如 RESTful / Intent）",
            ha="left", va="center", fontsize=8, color="#6b46c1")

    # controller
    ax.add_patch(FancyBboxPatch((1.5, 4.6), 9, 2.2, boxstyle="round,pad=0.03",
                                facecolor="#fed7d7", edgecolor="#c53030", lw=1.5))
    ax.text(6, 6.2, "SDN Controller（网络操作系统）", ha="center", fontsize=11, fontweight="bold")
    ax.text(6, 5.4, "维护全网状态 · 分布式可扩展/容错 · 与交换机解耦厂商",
            ha="center", fontsize=8)

    # southbound
    ax.annotate("", xy=(6, 3.3), xytext=(6, 4.5),
                arrowprops=dict(arrowstyle="<->", color="#2b6cb0", lw=1.8))
    ax.text(8.6, 3.9, "南向接口 Southbound API\n（如 OpenFlow / SNMP）",
            ha="left", va="center", fontsize=8, color="#2b6cb0")

    # switches
    for i, x in enumerate([1.5, 4.0, 6.5, 9.0]):
        ax.add_patch(FancyBboxPatch((x, 1.2), 2.0, 1.9, boxstyle="round,pad=0.02",
                                    facecolor="#c6f6d5", edgecolor="#276749", lw=1.2))
        ax.text(x + 1.0, 2.5, f"SDN\n交换机 s{i+1}", ha="center", va="center", fontsize=8)
        ax.text(x + 1.0, 1.55, "流表", ha="center", fontsize=7, color="#276749")
    ax.text(6, 0.5, "数据平面：简单高性能 · 匹配-动作 · 流表由控制器安装",
            ha="center", fontsize=8, color="#276749")
    return save_fig(fig, "sdn_arch.png")


def fig_openflow_entry():
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("OpenFlow 流表项四元组结构", fontsize=13, fontweight="bold")

    boxes = [
        (0.3, "模式 Match\n（报文头匹配字段）", "#bee3f8",
         "SwitchPort / MAC / EthType\nVLAN / IP / Proto / TCP端口\n支持通配符 *"),
        (3.7, "优先级 Priority\n（多匹配时定序）", "#fefcbf",
         "数值越大优先级越高\n决定选用哪条表项"),
        (7.1, "动作 Actions\n（匹配后操作）", "#c6f6d5",
         "转发到端口 / 丢弃\n改字段 / 封装送控制器\n送处理流水线"),
        (10.5, "计数器 Counters\n（统计）", "#fed7d7",
         "报文数、字节数\n用于监控与计费"),
    ]
    for x, title, c, detail in boxes:
        ax.add_patch(FancyBboxPatch((x, 2.8), 3.1, 2.4, boxstyle="round,pad=0.03",
                                    facecolor=c, edgecolor="#2d3748", lw=1.2))
        ax.text(x + 1.55, 4.5, title, ha="center", va="center", fontsize=9, fontweight="bold")
        ax.text(x + 1.55, 3.4, detail, ha="center", va="center", fontsize=7.5)

    ax.add_patch(FancyBboxPatch((1.5, 0.4), 11, 1.8, boxstyle="round,pad=0.03",
                                facecolor="#edf2f7", edgecolor="#a0aec0"))
    ax.text(7, 1.7, "示例规则（* 为通配符）", ha="center", fontsize=9, fontweight="bold")
    ax.text(7, 0.95,
            "src=1.2.*.*, dest=3.4.5.* → drop\n"
            "src=*.*.*.*, dest=3.4.*.* → forward(2)　　src=10.1.2.3, dest=*.*.*.* → send to controller",
            ha="center", va="center", fontsize=8)
    return save_fig(fig, "of_entry.png")


def fig_traffic_engineering():
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("流量工程难点示意（课件例图抽象）", fontsize=12, fontweight="bold")

    # topology u-v-w-z / u-x-y-z style
    pos = {"u": (1.5, 4), "v": (3.5, 6), "w": (5.5, 6), "z": (8.5, 4),
           "x": (3.5, 2), "y": (5.5, 2)}
    edges = [("u", "v", "2"), ("v", "w", "2"), ("w", "z", "1"),
             ("u", "x", "1"), ("x", "y", "3"), ("y", "z", "1"),
             ("v", "x", "3"), ("w", "y", "5"), ("u", "w", "5"), ("x", "z", "2")]
    for a, b, c in edges:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]],
                color="#a0aec0", lw=1.5, zorder=1)
        mx = (pos[a][0] + pos[b][0]) / 2
        my = (pos[a][1] + pos[b][1]) / 2
        ax.text(mx, my + 0.25, c, fontsize=7, color="#4a5568", ha="center")
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.35, facecolor="#bee3f8", edgecolor="#2b6cb0",
                            lw=1.5, zorder=2))
        ax.text(x, y, n, ha="center", va="center", fontsize=10, fontweight="bold", zorder=3)

    ax.add_patch(FancyBboxPatch((0.3, 0.3), 9.4, 1.4, boxstyle="round,pad=0.03",
                                facecolor="#fffaf0", edgecolor="#dd6b20"))
    ax.text(5, 1.25, "传统最短路缺陷（课件三点）", ha="center", fontsize=9, fontweight="bold")
    ax.text(5, 0.65,
            "① 难指定异源路径（u→z 走 uvwz，x→z 走 xwyz）　"
            "② 难做多路径分流　③ 难按流区分对待（非仅目的地址）",
            ha="center", fontsize=7.5)
    return save_fig(fig, "te_problem.png")


def fig_openflow_topo():
    fig, ax = plt.subplots(figsize=(10, 5.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title("OpenFlow 路径指定示例：h5/h6 → h3/h4 经 S3→S1→S2",
                 fontsize=12, fontweight="bold")

    # controller
    ax.add_patch(FancyBboxPatch((4.5, 7.6), 3, 0.9, boxstyle="round,pad=0.02",
                                facecolor="#fed7d7", edgecolor="#c53030"))
    ax.text(6, 8.05, "controller", ha="center", va="center", fontsize=9, fontweight="bold")

    # switches
    sw = {"s1": (6, 5.2), "s2": (9.5, 5.2), "s3": (2.5, 5.2)}
    for name, (x, y) in sw.items():
        ax.add_patch(FancyBboxPatch((x - 0.9, y - 0.55), 1.8, 1.1, boxstyle="round,pad=0.02",
                                    facecolor="#c6f6d5", edgecolor="#276749", lw=1.5))
        ax.text(x, y, name, ha="center", va="center", fontsize=11, fontweight="bold")
        ax.annotate("", xy=(x, y + 0.6), xytext=(6, 7.55),
                    arrowprops=dict(arrowstyle="-", color="#a0aec0", lw=0.8, ls="--"))

    # links between switches
    ax.plot([3.4, 5.1], [5.2, 5.2], color="#2b6cb0", lw=2)
    ax.plot([6.9, 8.6], [5.2, 5.2], color="#2b6cb0", lw=2)
    ax.text(4.25, 5.55, "port", fontsize=7, color="#2b6cb0")

    # hosts
    hosts = [
        ("h1\n10.1.0.1", 4.5, 2.2, "s1"),
        ("h2\n10.1.0.2", 7.5, 2.2, "s1"),
        ("h3\n10.2.0.3", 8.5, 7.0, "s2"),
        ("h4\n10.2.0.4", 10.5, 7.0, "s2"),
        ("h5\n10.3.0.5", 1.2, 7.0, "s3"),
        ("h6\n10.3.0.6", 1.2, 3.2, "s3"),
    ]
    for label, x, y, _ in hosts:
        ax.add_patch(Circle((x, y), 0.55, facecolor="#bee3f8", edgecolor="#2b6cb0", lw=1.2))
        ax.text(x, y, label, ha="center", va="center", fontsize=7)

    # sample flow tables
    ax.add_patch(FancyBboxPatch((0.2, 0.3), 3.6, 2.0, boxstyle="round,pad=0.02",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(2.0, 2.0, "s3 流表（示意）", ha="center", fontsize=8, fontweight="bold")
    ax.text(2.0, 1.2, "IP Src=10.3.*.*\nIP Dst=10.2.*.*\n→ forward(到s1端口)",
            ha="center", va="center", fontsize=7)

    ax.add_patch(FancyBboxPatch((4.2, 0.3), 3.6, 2.0, boxstyle="round,pad=0.02",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(6.0, 2.0, "s1 流表（示意）", ha="center", fontsize=8, fontweight="bold")
    ax.text(6.0, 1.2, "ingress + IP Src/Dst\n→ forward(到s2端口)",
            ha="center", va="center", fontsize=7)

    ax.add_patch(FancyBboxPatch((8.2, 0.3), 3.6, 2.0, boxstyle="round,pad=0.02",
                                facecolor="#fefcbf", edgecolor="#d69e2e"))
    ax.text(10.0, 2.0, "s2 流表（示意）", ha="center", fontsize=8, fontweight="bold")
    ax.text(10.0, 1.2, "Dst=10.2.0.3 → fwd端口\nDst=10.2.0.4 → fwd端口",
            ha="center", va="center", fontsize=7)

    ax.text(6, 3.5, "指定路径 S3→S1→S2：传统 OSPF 无法按源网段如此约束",
            ha="center", fontsize=8, color="#c53030",
            bbox=dict(boxstyle="round", facecolor="#fff5f5", edgecolor="#fc8181"))
    return save_fig(fig, "of_topo.png")


def fig_failure_recovery():
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.set_title("链路故障后的 SDN 控制闭环（课件 6 步）", fontsize=12, fontweight="bold")

    steps = [
        (1, "交换机 S1 链路故障\n→ 端口状态消息上报控制器", "#fed7d7"),
        (2, "控制器更新数据库中的\n链路状态信息", "#fbb6ce"),
        (3, "Dijkstra 等路由应用\n因监听链路状态被回调", "#e9d8fd"),
        (4, "应用读取拓扑/链路数据\n重新计算新路径", "#bee3f8"),
        (5, "新路径写入流表数据库\n生成新流表项", "#c6f6d5"),
        (6, "OpenFlow「修改状态」\n安装流表到相关交换机", "#fefcbf"),
    ]
    for i, (n, txt, c) in enumerate(steps):
        row, col = divmod(i, 3)
        x = 0.5 + col * 4.0
        y = 7.5 - row * 3.5
        ax.add_patch(FancyBboxPatch((x, y), 3.5, 2.6, boxstyle="round,pad=0.03",
                                    facecolor=c, edgecolor="#2d3748", lw=1.2))
        ax.add_patch(Circle((x + 0.45, y + 2.1), 0.28, facecolor="#1a365d", edgecolor="none"))
        ax.text(x + 0.45, y + 2.1, str(n), ha="center", va="center", color="white",
                fontsize=10, fontweight="bold")
        ax.text(x + 1.9, y + 1.2, txt, ha="center", va="center", fontsize=8.5)
        if i < 5:
            if col < 2:
                ax.annotate("", xy=(x + 3.7, y + 1.3), xytext=(x + 3.55, y + 1.3),
                            arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.5))
            else:
                # wrap to next row visually
                pass
    ax.text(6, 0.6, "南向：端口状态 / 修改状态（OpenFlow）　北向：应用监听与回调　核心：集中状态库",
            ha="center", fontsize=8, color="#4a5568")
    return save_fig(fig, "failure_recovery.png")


def fig_controller_compare():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("控制器实例对比：OpenDaylight vs ONOS", fontsize=12, fontweight="bold")

    ax.add_patch(FancyBboxPatch((0.3, 0.5), 5.5, 5.0, boxstyle="round,pad=0.03",
                                facecolor="#ebf8ff", edgecolor="#2b6cb0", lw=1.5))
    ax.text(3.05, 5.1, "OpenDaylight (ODL)", ha="center", fontsize=11, fontweight="bold")
    ax.text(3.05, 3.0,
            "• REST API + 南向 OpenFlow/SNMP/OVSDB\n"
            "• Basic Network Service Functions\n"
            "  topology/switch/host/stats/forwarding\n"
            "• Service Abstraction Layer (SAL)\n"
            "• 应用可集成在控制器内部，也可外部",
            ha="center", va="center", fontsize=8.5)

    ax.add_patch(FancyBboxPatch((6.2, 0.5), 5.5, 5.0, boxstyle="round,pad=0.03",
                                facecolor="#f0fff4", edgecolor="#276749", lw=1.5))
    ax.text(8.95, 5.1, "ONOS", ha="center", fontsize=11, fontweight="bold")
    ax.text(8.95, 3.0,
            "• 应用独立在控制器外部\n"
            "• Intent 框架：声明「要什么」\n"
            "  由框架自动完成「怎么做」\n"
            "• 分布式核心：可靠性/故障恢复\n"
            "• 南向 OpenFlow/Netconf/OVSDB",
            ha="center", va="center", fontsize=8.5)
    return save_fig(fig, "controller_cmp.png")


def fig_p4_pipeline():
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title("P4：协议无关可编程流水线（相对 OpenFlow）", fontsize=12, fontweight="bold")
    boxes = [
        (0.4, "Programmable\nParser", "声明可识别的\n首部及顺序", "#bee3f8"),
        (4.1, "Match-Action\nPipeline", "定义表与精确\n处理算法", "#c6f6d5"),
        (7.8, "Programmable\nDeparser", "声明线缆上\n输出报文形态", "#fefcbf"),
    ]
    for x, title, detail, c in boxes:
        ax.add_patch(FancyBboxPatch((x, 1.0), 3.2, 2.4, boxstyle="round,pad=0.03",
                                    facecolor=c, edgecolor="#2d3748", lw=1.2))
        ax.text(x + 1.6, 2.7, title, ha="center", fontsize=9, fontweight="bold")
        ax.text(x + 1.6, 1.7, detail, ha="center", fontsize=8)
    for x in [3.6, 7.3]:
        ax.annotate("", xy=(x + 0.4, 2.2), xytext=(x, 2.2),
                    arrowprops=dict(arrowstyle="->", color="#2d3748", lw=1.5))
    ax.text(6, 0.35, "突破 OpenFlow：匹配字段/动作固定、缺有状态处理（如按时间窗口限流）",
            ha="center", fontsize=8, color="#c53030")
    return save_fig(fig, "p4_pipeline.png")


# ===================== KNOWLEDGE CHECKLIST =====================

# Counted knowledge items (item() entries)
KNOWLEDGE_ITEMS = []


def add_items(story, start_num, texts):
    """Append numbered items; return next number."""
    n = start_num
    for t in texts:
        story.append(item(n, t))
        KNOWLEDGE_ITEMS.append(t)
        n += 1
    return n


def build_knowledge_pdf():
    path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    story = []
    story.append(p("计算机网络 · 知识清单", "CNTitle"))
    story.append(p("第四讲　网络层（4）软件定义网络 SDN", "CNSub"))
    story.append(p("依据课件《第四讲_网络层(4)软件定义网络》整理，供复习与自测。", "CNSmall"))
    story.append(hr())

    n = 1
    story.append(h1("一、SDN 思想与动机"))
    story.append(h2("1.1 传统网络层回顾"))
    n = add_items(story, n, [
        "传统 Internet 网络层：每个路由器运行路由算法模块，协作完成主机—主机路径计算；控制平面与数据平面同机耦合。",
        "数据平面依据报文头部信息查表转发；控制平面负责路由计算并维护转发表。",
        "传统网络层除路由器外，还包含防火墙、NAT、负载均衡等大量专用设备。",
    ])
    story.append(h2("1.2 传统网络的缺陷"))
    n = add_items(story, n, [
        "数据平面缺陷：硬件、操作系统与网络应用紧耦合，形成封闭系统；厂商间不兼容，难以统一配置与管理。",
        "传统网络不可编程，难以实现高效、按需的数据传输；（1）固定硬件功能（2）专有接口（3）专有处理器/OS/应用。",
        "控制平面—路由计算缺陷：邻居接力传播消息效率低；DV 收敛慢甚至无穷计数；LS 链路信息传播慢；设备规模增长，划 AS/区域无法根本解决。",
        "流量工程目标：根据流量预测规划传输路径，提高带宽利用率、避免拥塞；常需线性规划/网络流算法。",
        "基于最短路的路由对单路由器局部最优，未必全局最优；多条最短路重叠处易拥塞。",
        "流量工程问题1：指定异源不同路径（如 u→z 走 uvwz，x→z 走 xwyz）—调链路代价不总可行，新方法需更多流量矩阵且分布式难实现。",
        "流量工程问题2：将同一对端流量分流到多条路径（如 u→z 走 uvwz 与 uxyz）—传统最短路算不出。",
        "流量工程问题3：按流（如颜色/业务）区别对待—仅基于目的地址转发的传统方式无法区分。",
    ])
    story.append(h2("1.3 SDN 技术要点与优势"))
    n = add_items(story, n, [
        "SDN 核心要点：① 基于流表（flow table）的通用转发（如 OpenFlow）；② 控制平面与数据平面分离；③ 中心化控制平面；④ 应用程序可编程开发。",
        "SDN 中每个路由器维护轻量 control agent（CA）与远程控制器交互，无需本地复杂路由计算。",
        "控制器是逻辑中心，物理上可由多台服务器组成集群。",
        "数据平面优势：开放接口，允许对网络设备“编程”。",
        "控制平面优势：全局视角；加快链路状态传播/路由收敛；支持全局更优流量工程；减少单点配置错误；网络编程更容易。",
        "类比 PC 演化：从封闭专用软硬件到开放接口+通用 OS，创新加速。",
    ])
    story.append(h2("1.4 历史、现状与概念边界"))
    n = add_items(story, n, [
        "2006–2007 斯坦福 Ethane：中心控制器做网络安全控制与校园网流量管理；2008 OpenFlow；2014 P4。",
        "SDN 更像思想/理念而非单一技术；狭义 SDN≈OpenFlow；广义 SDN=控制与转发分离且数据平面可编程的技术。",
        "数据平面代表技术：OpenFlow、P4、Open vSwitch；控制平面：OpenDaylight、OpenStack、网络功能虚拟化等。",
        "挑战：高校/ONF 市场与工程影响力相对弱；牵涉传统厂商利益。",
    ])

    story.append(h1("二、SDN 数据平面"))
    story.append(h2("2.1 流表与通用转发"))
    n = add_items(story, n, [
        "SDN 交换机：简单、高性能；流表架构=「流量匹配—动作」；实现通用数据平面处理。",
        "流表由控制器计算并安装；通过开放协议（如 OpenFlow）与控制器交互；可多厂商混用。",
        "流表项通常含：头部（匹配）、计数器（统计）、动作（匹配后执行）；流表形式可任意扩展。",
        "Flow：由报文头部若干字段定义；字段值相同的报文组成一条 flow。",
    ])
    story.append(h2("2.2 OpenFlow"))
    n = add_items(story, n, [
        "OpenFlow 是目前最流行的流表结构定义，也是最早的主流 SDN 技术。",
        "OpenFlow 流表项四部分：模式（匹配值）、动作、优先级、计数器（报文数/字节数）。",
        "典型动作：转发到端口、封装送控制器、丢弃、送处理流水线、修改字段。",
        "匹配字段覆盖链路层（端口/MAC/EthType/VLAN）、网络层（IP/协议）、传输层（TCP 端口）等，支持通配符 *。",
        "「匹配—动作」可统一实现：最长前缀路由器、MAC 交换机、防火墙、NAT 等 → 网络功能虚拟化思想。",
        "配置例：目的 IP=51.6.0.8 → 端口6；TCP dport=22 → drop（禁 ssh）；目的 MAC → 端口3（二层转发）。",
        "路径指定例：h5/h6→h3/h4 强制 S3→S1→S2，OSPF 做不到这种按源/流约束。",
    ])
    story.append(h2("2.3 Open vSwitch 与 P4"))
    n = add_items(story, n, [
        "Open vSwitch：支持 OpenFlow 的软件交换机；易迭代；云计算/虚拟化场景常见；转发在内核态，与控制器交互在用户态。",
        "OpenFlow 局限：匹配字段与动作固定；不支持有状态处理（如某 IP 短时过多流量则限速）。",
        "P4（Programming Protocol-Independent Packet Processors）：更一般的网络编程；含可编程 Parser、Match-Action Pipeline、Deparser；支持运算与内存访问。",
    ])

    story.append(PageBreak())
    story.append(h1("三、SDN 控制平面"))
    story.append(h2("3.1 控制器架构"))
    n = add_items(story, n, [
        "控制器=网络操作系统：维护全网状态；南向与交换机交互；北向为上层应用提供接口。",
        "控制器内部典型模块：分布式数据库（全网状态）、通信模块（与交换机）、接口模块（网络抽象）。",
        "状态示例：链路状态、交换机/主机信息、统计、流表；南向协议如 OpenFlow、SNMP；北向如 network graph、intent、RESTful API。",
        "上层应用例：routing、access control、load balance。",
    ])
    story.append(h2("3.2 OpenFlow 协议消息"))
    n = add_items(story, n, [
        "OpenFlow 用 TCP 传消息，可选加密；消息分两类：控制器→交换机、交换机→控制器。",
        "控制器→交换机：读状态、配置、修改状态（增删改流表项）、Packet-out（经交换机某口注入流量）。",
        "交换机→控制器：流删除（控制器触发或存活超时）、端口状态（状态/统计上报）、Packet-in（常用于匹配失败报文）。",
    ])
    story.append(h2("3.3 故障恢复闭环（整体例子）"))
    n = add_items(story, n, [
        "① 交换机链路故障 → 端口状态消息通知控制器；② 控制器更新链路状态库。",
        "③ 已注册监听的路由应用被回调；④ 应用读拓扑/链路数据，重算路径（如 Dijkstra）。",
        "⑤ 新路径与流表库交互生成新表项；⑥ 控制器用「修改状态」把流表安装到相关交换机。",
    ])
    story.append(h2("3.4 控制器实例与挑战"))
    n = add_items(story, n, [
        "OpenDaylight：REST API；南向 OpenFlow/SNMP/OVSDB 等；含 topology/switch/host/stats/forwarding 等基础服务；SAL 互联内部应用、外部应用与组件；应用可内嵌或外置。",
        "ONOS：应用独立外置；Intent 框架（声明意图，框架自动实现）；分布式核心强调可靠性与故障恢复；南向 OpenFlow/Netconf/OVSDB。",
        "控制器挑战：更强性能/可靠性/安全性；超低时延；跨 AS、跨 ISP 的管理控制。",
        "实践案例：Google B4 — 全球数据中心流量工程（ACM SIGCOMM 2013）。",
    ])

    story.append(h1("四、关系对比与易混点"))
    n = add_items(story, n, [
        "传统 vs SDN：分布式每跳控制 ↔ 逻辑中心控制；专有封闭 ↔ 开放可编程；最短路局部观 ↔ 全局流量工程。",
        "南向 vs 北向：南向连交换机（OpenFlow 等）；北向连应用（REST/Intent 等）。",
        "狭义 SDN vs 广义 SDN：OpenFlow 中心 ↔ 一切控转分离+可编程转发。",
        "OpenFlow vs P4：固定匹配/动作 ↔ 协议无关可编程流水线；无状态局限 ↔ 可有状态处理。",
        "ODL vs ONOS：应用可内嵌+SAL ↔ 应用外置+Intent+分布式核心。",
        "CA vs 完整路由进程：CA 只负责交互，复杂计算上移到控制器。",
        "流表匹配失败常见处理：Packet-in 上送控制器，由控制器决策后再下发规则或 Packet-out。",
        "NFV 与 SDN：OpenFlow 匹配—动作统一设备功能，体现「开放设备上实现多种网络功能」的 NFV 思路。",
    ])

    story.append(h1("五、记忆要点（考前速记）"))
    n = add_items(story, n, [
        "四要点口诀：流表转发、控数分离、中心控制、应用可编程。",
        "OpenFlow 表项：模式·动作·优先级·计数器。",
        "故障六步：端口上报→更库→回调应用→重算路径→生成流表→修改状态安装。",
        "教材锚点：4.4、5.5；延伸：The road to SDN；P4 论文（SIGCOMM CCR 2014）。",
    ])

    # diagrams in checklist
    story.append(h1("六、核心结构图（复习用）"))
    story.append(h2("6.1 传统 vs SDN"))
    story.append(img(fig_traditional_vs_sdn(), 16 * cm))
    story.append(Spacer(1, 6))
    story.append(h2("6.2 SDN 架构"))
    story.append(img(fig_sdn_architecture(), 15.5 * cm))
    story.append(PageBreak())
    story.append(h2("6.3 OpenFlow 流表项"))
    story.append(img(fig_openflow_entry(), 16 * cm))
    story.append(Spacer(1, 8))
    story.append(h2("6.4 流量工程动机拓扑"))
    story.append(img(fig_traffic_engineering(), 15 * cm))
    story.append(Spacer(1, 8))
    story.append(h2("6.5 故障恢复闭环"))
    story.append(img(fig_failure_recovery(), 16 * cm))

    story.append(Spacer(1, 12))
    story.append(p(f"本清单共整理知识点条目：<b>{len(KNOWLEDGE_ITEMS)}</b> 条。", "CNCenter"))
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, len(KNOWLEDGE_ITEMS)


# ===================== QUIZ =====================

def qblock(story, tag_flowable, title):
    story.append(KeepTogether([
        Table([[tag_flowable, Paragraph(title, S["CNQ"])]],
              colWidths=[2.4 * cm, 14.5 * cm]),
        Spacer(1, 2),
    ]))


def build_quiz_pdf():
    path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    story = []
    stats = {"单选": 0, "多选": 0, "判断": 0, "填空": 0, "简答": 0, "画图": 0, "论述": 0}

    # pre-generate figures used in answers
    f_arch = fig_sdn_architecture()
    f_of = fig_openflow_entry()
    f_topo = fig_openflow_topo()
    f_fail = fig_failure_recovery()
    f_cmp = fig_controller_compare()
    f_p4 = fig_p4_pipeline()
    f_tvs = fig_traditional_vs_sdn()

    story.append(p("计算机网络 · 测试题（含答案与详解）", "CNTitle"))
    story.append(p("第四讲　网络层（4）软件定义网络 SDN", "CNSub"))
    story.append(p("题目前半部分供自测；后半部分为答案与解析。简单题/难题均有标注。画图题答案含嵌入图。", "CNSmall"))
    story.append(hr())

    # -------- PART 1 QUESTIONS --------
    story.append(h1("第一部分　试题"))

    story.append(h2("一、单项选择题"))
    qs_single = [
        ("易", "传统网络设备数据平面的主要问题是：",
         ["A. 只有软件没有硬件", "B. 硬件、OS、应用紧耦合且专有封闭",
          "C. 完全不能转发数据报", "D. 必须使用 IPv6"], "B"),
        ("易", "SDN 中负责与远程控制器交互、但本身不做复杂计算的组件通常称为：",
         ["A. BGP Speaker", "B. control agent（CA）", "C. ARP Cache", "D. NAT 表"], "B"),
        ("易", "OpenFlow 南向通信通常基于：",
         ["A. 纯 UDP 广播", "B. HTTP/3", "C. TCP（可选加密）", "D. SMTP"], "C"),
        ("中", "下列哪一项不属于 OpenFlow 流表项的四个组成部分？",
         ["A. 模式（匹配）", "B. 动作", "C. 链路状态 LSA", "D. 优先级与计数器"], "C"),
        ("中", "匹配失败报文常通过哪类消息送给控制器？",
         ["A. Packet-out", "B. Packet-in", "C. LLDP", "D. ICMP Redirect"], "B"),
        ("难", "关于狭义 SDN 与广义 SDN，正确的是：",
         ["A. 狭义=一切可编程网络，广义=仅 OpenFlow",
          "B. 狭义≈OpenFlow，广义=控转分离且数据平面可编程的技术",
          "C. 二者完全等价", "D. 广义 SDN 不包含 P4"], "B"),
    ]
    for i, (diff, stem, opts, _) in enumerate(qs_single, 1):
        color = C_EASY if diff == "易" else (C_HARD if diff == "难" else C_ACCENT)
        qblock(story, tag(diff, color), f"{i}. {stem}")
        for o in opts:
            story.append(bullet(o))
        stats["单选"] += 1

    story.append(h2("二、多项选择题（至少两项正确）"))
    qs_multi = [
        ("中", "SDN 技术要点包括：",
         ["A. 基于流表的通用转发", "B. 控制与数据平面分离",
          "C. 中心化控制平面", "D. 应用可编程开发", "E. 必须废除 IP 协议"], "ABCD"),
        ("难", "OpenFlow 控制器→交换机方向的消息类型包括：",
         ["A. 读状态", "B. 配置", "C. 修改状态", "D. Packet-out", "E. Packet-in"], "ABCD"),
        ("中", "下列属于 SDN 数据平面相关技术的有：",
         ["A. OpenFlow", "B. P4", "C. Open vSwitch", "D. OSPF 洪泛本身", "E. Dijkstra 应用（属控制应用）"],
         "ABC"),
    ]
    for i, (diff, stem, opts, _) in enumerate(qs_multi, 1):
        color = C_HARD if diff == "难" else C_ACCENT
        qblock(story, tag(diff, color), f"{i}. {stem}")
        for o in opts:
            story.append(bullet(o))
        stats["多选"] += 1

    story.append(h2("三、判断题（正确打√，错误打×并改错）"))
    qs_tf = [
        ("易", "控制器在逻辑上是中心化的，因此物理上必须是单台服务器。", False),
        ("易", "SDN 交换机的流表由控制器计算并安装。", True),
        ("中", "传统基于目的地址的转发可以自然区分「红色/绿色」两组业务流而不需额外机制。", False),
        ("中", "Open vSwitch 中转发功能通常在内核态，与控制器交互在用户态。", True),
        ("难", "OpenFlow 已原生完善支持「某 IP 在时间窗口内过多流量则限速」这类有状态策略，无需 P4。", False),
        ("中", "ONOS 的 Intent 框架强调应用描述「要什么」，由框架完成「怎么做」。", True),
    ]
    for i, (diff, stem, _) in enumerate(qs_tf, 1):
        color = C_EASY if diff == "易" else (C_HARD if diff == "难" else C_ACCENT)
        qblock(story, tag(diff, color), f"{i}. {stem}")
        stats["判断"] += 1

    story.append(h2("四、填空题"))
    qs_fill = [
        ("易", "SDN 连接控制器与交换机的接口称为________接口；连接控制器与上层应用的接口称为________接口。",
         "南向（southbound）；北向（northbound）"),
        ("易", "OpenFlow 流表项四要素：________、________、________、________。",
         "模式；动作；优先级；计数器"),
        ("中", "2008 年诞生的标志性南向技术是________；2014 年提出的协议无关编程语言/模型是________。",
         "OpenFlow；P4"),
        ("中", "控制器通过________消息可经交换机某接口主动注入数据报；交换机用________把报文送给控制器。",
         "Packet-out；Packet-in"),
        ("难", "Google ________ 是用于全球数据中心流量工程的实际 SDN 系统（SIGCOMM 2013）。",
         "B4"),
    ]
    for i, (diff, stem, _) in enumerate(qs_fill, 1):
        color = C_EASY if diff == "易" else (C_HARD if diff == "难" else C_ACCENT)
        qblock(story, tag(diff, color), f"{i}. {stem}")
        stats["填空"] += 1

    story.append(h2("五、简答题"))
    qs_short = [
        ("中", "简述传统网络控制平面在「路由计算」上的三点主要缺陷。"),
        ("中", "解释 Flow 的定义，并说明流表项中计数器的作用。"),
        ("难", "用课件观点说明：为何「匹配—动作」模型能统一路由器、交换机、防火墙与 NAT。"),
        ("中", "对比 OpenDaylight 与 ONOS 在「应用部署位置」与「抽象层次」上的差异。"),
    ]
    for i, (diff, stem) in enumerate(qs_short, 1):
        color = C_HARD if diff == "难" else C_ACCENT
        qblock(story, tag(diff, color), f"{i}. {stem}")
        story.append(Spacer(1, 28))
        stats["简答"] += 1

    story.append(PageBreak())
    story.append(h2("六、画图题"))
    qs_draw = [
        ("中", "请画出 SDN 三层架构示意图，标注：网络应用、控制器（NOS）、SDN 交换机，以及北向/南向接口。"),
        ("难", "根据课件 OpenFlow 例子：主机 h5/h6（10.3.*）访问 h3/h4（10.2.*），路径强制 S3→S1→S2。"
         "请画出拓扑（含 controller、s1/s2/s3 与主机），并为三台交换机各写出一条关键流表规则（匹配+动作）。"),
        ("难", "画出「S1 链路故障」后 SDN 控制闭环的 6 个步骤框图（端口状态→更新库→回调→重算→生成流表→安装）。"),
        ("中", "画出 OpenFlow 流表项四元组结构，并各举一类典型字段/动作/用途。"),
    ]
    for i, (diff, stem) in enumerate(qs_draw, 1):
        color = C_HARD if diff == "难" else C_ACCENT
        qblock(story, tag(diff, color), f"{i}. {stem}")
        story.append(Spacer(1, 80))
        stats["画图"] += 1

    story.append(h2("七、论述题"))
    qs_essay = [
        ("难", "从数据平面与控制平面两方面，论述 SDN 相对传统 Internet 网络层的优势；并结合流量工程的三个典型问题，说明为何中心化控制更合适。"
         "（要求：分层论述；结合课件例子；给出评分要点式结论）"),
        ("难", "论述 OpenFlow 的能力边界，并说明 P4 如何在可编程性上突破；进一步讨论控制器面临的性能、可靠性与跨域挑战。"
         "（可结合 ODL/ONOS/Google B4）"),
    ]
    for i, (diff, stem) in enumerate(qs_essay, 1):
        qblock(story, tag(diff, C_HARD), f"{i}. {stem}")
        story.append(Spacer(1, 60))
        stats["论述"] += 1

    # -------- PART 2 ANSWERS --------
    story.append(PageBreak())
    story.append(h1("第二部分　答案与详细解析"))
    story.append(p("以下解析回溯课件考点；画图题给出参考图。", "CNSmall"))
    story.append(hr())

    story.append(h2("一、单选答案"))
    single_ans = [
        ("B", "课件指出传统设备硬件/OS/应用紧耦合、专有接口，形成封闭系统。"),
        ("B", "SDN 每台设备上的 CA 负责与远程控制器交互，复杂计算上移。"),
        ("C", "OpenFlow 协议使用 TCP 传输，可选加密。"),
        ("C", "四部分是模式、动作、优先级、计数器；LSA 属于链路状态路由，不是流表字段。"),
        ("B", "Packet-in：交换机→控制器；Packet-out 相反。"),
        ("B", "狭义≈OpenFlow；广义=控转分离+数据平面可编程。"),
    ]
    for i, (ans, expl) in enumerate(single_ans, 1):
        story.append(p(f"<b>{i}. {ans}</b>　{expl}", "CNAns"))

    story.append(h2("二、多选答案"))
    multi_ans = [
        ("ABCD", "课件 SDN 四点；E 错误——SDN 不废除 IP，而是改变控制/转发架构。"),
        ("ABCD", "Packet-in 属交换机→控制器方向，故 E 不选。"),
        ("ABC", "OSPF 洪泛与 Dijkstra 应用不属于数据平面技术本身；Dijkstra 是控制应用。"),
    ]
    for i, (ans, expl) in enumerate(multi_ans, 1):
        story.append(p(f"<b>{i}. {ans}</b>　{expl}", "CNAns"))

    story.append(h2("三、判断答案"))
    tf_ans = [
        ("×", "逻辑中心 ≠ 物理单机；课件明确可由多服务器集群实现。"),
        ("√", "流表由控制器计算后写入交换机。"),
        ("×", "课件问题3：基于目的地址转发无法区分不同颜色/业务流。"),
        ("√", "Open vSwitch：内核态转发，用户态与控制器交互。"),
        ("×", "这正是 OpenFlow 局限（无状态）；P4 支持更一般有状态处理。"),
        ("√", "ONOS Intent：声明意图，框架自动实现。"),
    ]
    for i, (ans, expl) in enumerate(tf_ans, 1):
        story.append(p(f"<b>{i}. {ans}</b>　{expl}", "CNAns"))

    story.append(h2("四、填空答案"))
    fill_ans = [
        "南向（southbound）；北向（northbound）",
        "模式（匹配）；动作；优先级；计数器",
        "OpenFlow；P4",
        "Packet-out；Packet-in",
        "B4",
    ]
    for i, ans in enumerate(fill_ans, 1):
        story.append(p(f"<b>{i}.</b> {ans}", "CNAns"))

    story.append(h2("五、简答参考"))
    story.append(p("<b>1.</b> ① 邻居接力传播效率低；② DV 收敛慢/无穷计数；③ LS 链路信息传播慢；规模增大后划 AS/区域不能根本解决。", "CNAns"))
    story.append(p("<b>2.</b> Flow 由报文头若干字段定义，字段值相同的报文属同一 flow。计数器统计报文数/字节数，用于监控、运维与策略反馈。", "CNAns"))
    story.append(p("<b>3.</b> 路由器≈最长前缀匹配+转发；交换机≈目的 MAC 匹配+转发/泛洪；防火墙≈地址/端口匹配+允许/丢弃；"
                   "NAT≈地址端口匹配+改写再转发。同一 OpenFlow「匹配—动作」可表达上述规则，从而在开放设备上虚拟化多种网络功能。", "CNAns"))
    story.append(p("<b>4.</b> ODL：应用可内嵌或外置，SAL 做组件互联；ONOS：应用独立外部，Intent 提供更高层抽象，分布式核心强化可靠与恢复。", "CNAns"))

    story.append(PageBreak())
    story.append(h2("六、画图题参考答案（含图）"))

    story.append(h3("画图1　SDN 三层架构"))
    story.append(p("评分要点：三层齐全；北向/南向标注正确；控制器=NOS；交换机含流表。", "CNSmall"))
    story.append(img(f_arch, 15.5 * cm))
    story.append(Spacer(1, 6))
    story.append(img(f_tvs, 15 * cm))

    story.append(h3("画图2　OpenFlow 指定路径拓扑与流表"))
    story.append(p("评分要点：controller+s1/s2/s3+主机地址；路径 S3→S1→S2；每台交换机至少一条匹配源 10.3.*/目的 10.2.* 或更细规则。", "CNSmall"))
    story.append(img(f_topo, 16 * cm))

    story.append(PageBreak())
    story.append(h3("画图3　故障恢复六步"))
    story.append(p("评分要点：顺序正确；出现「端口状态」「修改状态」；体现北向回调与南向安装。", "CNSmall"))
    story.append(img(f_fail, 16 * cm))

    story.append(h3("画图4　OpenFlow 流表项结构"))
    story.append(img(f_of, 16 * cm))

    story.append(PageBreak())
    story.append(h2("七、论述题评分要点与参考"))

    story.append(h3("论述1　SDN 优势与流量工程"))
    story.append(p(
        "<b>【参考框架 20 分】</b><br/>"
        "（1）数据平面（5分）：控数分离、开放接口、可编程、多厂商流表设备可互通。<br/>"
        "（2）控制平面（5分）：全局视角；加快状态传播/收敛；减少分布式配置错误；编程更容易。<br/>"
        "（3）流量工程三问（8分）：异源异径、多路径分流、按流区分——最短路/仅目的地址转发不足；中心控制器可拿到流量矩阵与全局拓扑，统一算路并下发流表。<br/>"
        "（4）总结（2分）：逻辑中心+流表通用转发，使「全局优化」从分布式难事变为可控程序。",
        "CNAns"))

    story.append(h3("论述2　OpenFlow 边界、P4 与控制器挑战"))
    story.append(p(
        "<b>【参考框架 20 分】</b><br/>"
        "（1）OpenFlow 能力（4分）：标准化匹配—动作，可模拟路由/交换/防火墙/NAT。<br/>"
        "（2）边界（4分）：匹配字段与动作固定；缺原生有状态处理（如时间窗口限流）。<br/>"
        "（3）P4（5分）：可编程 Parser/Pipeline/Deparser，协议无关，支持运算与内存，突破固定字段。<br/>"
        "（4）控制器挑战与实例（7分）：性能/可靠/安全、超低时延、跨 AS/ISP；ODL 的 SAL 与可内嵌应用；"
        "ONOS 的 Intent 与分布式核心；Google B4 展示数据中心流量工程落地。",
        "CNAns"))
    story.append(Spacer(1, 8))
    story.append(img(f_p4, 15.5 * cm))
    story.append(Spacer(1, 6))
    story.append(img(f_cmp, 15.5 * cm))

    story.append(Spacer(1, 14))
    total_q = sum(stats.values())
    story.append(hr())
    story.append(p(
        f"题量统计：单选 {stats['单选']} · 多选 {stats['多选']} · 判断 {stats['判断']} · "
        f"填空 {stats['填空']} · 简答 {stats['简答']} · 画图 {stats['画图']} · 论述 {stats['论述']}　"
        f"合计 <b>{total_q}</b> 题。",
        "CNCenter"))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return path, stats, total_q


def main():
    print("Generating knowledge checklist...")
    kpath, kcount = build_knowledge_pdf()
    print(f"  -> {kpath}  items={kcount}")
    print("Generating quiz PDF...")
    qpath, stats, total = build_quiz_pdf()
    print(f"  -> {qpath}  total={total}  {stats}")
    # write a tiny report for parent agent
    report = os.path.join(OUT_DIR, "_report.txt")
    with open(report, "w", encoding="utf-8") as f:
        f.write(f"知识清单: {kpath}\n")
        f.write(f"条目数: {kcount}\n")
        f.write(f"测试题: {qpath}\n")
        f.write(f"总题量: {total}\n")
        f.write(f"分题型: {stats}\n")
    print("Done.")


if __name__ == "__main__":
    main()
