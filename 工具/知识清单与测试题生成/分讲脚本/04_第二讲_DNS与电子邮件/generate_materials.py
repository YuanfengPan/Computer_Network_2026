# -*- coding: utf-8 -*-
"""第二讲 DNS与电子邮件：知识清单 + 测试题(含答案)"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Image, HRFlowable,
)

OUT = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\04_第二讲_DNS与电子邮件"
FIG = os.path.join(OUT, "_figures")
os.makedirs(FIG, exist_ok=True)

FONT = "MSYH"
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
pdfmetrics.registerFont(TTFont(FONT, FONT_PATH, subfontIndex=0))
FP = font_manager.FontProperties(fname=FONT_PATH)
plt.rcParams["axes.unicode_minus"] = False


def S():
    base = getSampleStyleSheet()

    def st(name, parent, **kw):
        return ParagraphStyle(name, parent=base[parent], fontName=FONT, **kw)

    return {
        "title": st("t", "Title", fontSize=17, leading=24, alignment=TA_CENTER,
                    spaceAfter=10, textColor=colors.HexColor("#1a365d")),
        "h1": st("h1", "Heading1", fontSize=13, leading=20, spaceBefore=12, spaceAfter=6,
                 textColor=colors.HexColor("#1a365d")),
        "h2": st("h2", "Heading2", fontSize=11.5, leading=17, spaceBefore=8, spaceAfter=4,
                 textColor=colors.HexColor("#2c5282")),
        "body": st("b", "Normal", fontSize=10, leading=15, alignment=TA_JUSTIFY, spaceAfter=3),
        "item": st("i", "Normal", fontSize=10, leading=15, leftIndent=10, spaceAfter=2),
        "sub": st("s", "Normal", fontSize=9.5, leading=14, leftIndent=26, spaceAfter=1,
                  textColor=colors.HexColor("#2d3748")),
        "meta": st("m", "Normal", fontSize=9, leading=12, alignment=TA_CENTER,
                   textColor=colors.HexColor("#4a5568"), spaceAfter=6),
        "q": st("q", "Normal", fontSize=10.5, leading=15, spaceBefore=7, spaceAfter=3),
        "opt": st("o", "Normal", fontSize=10, leading=14, leftIndent=16, spaceAfter=1),
        "ans": st("a", "Normal", fontSize=10, leading=14, leftIndent=4, spaceBefore=2,
                  textColor=colors.HexColor("#276749")),
        "exp": st("e", "Normal", fontSize=9.5, leading=14, leftIndent=4, spaceAfter=5,
                  textColor=colors.HexColor("#2c5282")),
        "tip": st("tip", "Normal", fontSize=9, leading=12, textColor=colors.HexColor("#718096")),
    }


def P(t, st):
    return Paragraph(str(t).replace("\n", "<br/>"), st)


def hr():
    return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cbd5e0"),
                      spaceBefore=3, spaceAfter=6)


def footer(c, doc):
    c.saveState()
    c.setFont(FONT, 8)
    c.setFillColor(colors.grey)
    c.drawCentredString(A4[0] / 2, 12 * mm, f"— {doc.page} —")
    c.restoreState()


def save_fig(fig, name, w=6.5, h=3.4):
    path = os.path.join(FIG, name)
    fig.set_size_inches(w, h)
    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def img(path, width=15.5 * cm):
    with PILImage.open(path) as im:
        w, h = im.size
    return Image(path, width=width, height=width * h / w)


def _box(ax, x, y, w, h, text, fc, fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                facecolor=fc, edgecolor="#2d3748", lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, fontproperties=FP, ha="center", va="center", fontsize=fs)


# ---------- figures ----------
def fig_dns_tree():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("域名层次树状结构（域树）", fontproperties=FP, fontsize=12)
    # root
    _box(ax, 5.0, 7.0, 2.0, 0.7, "树根 .", "#fed7d7", 9)
    # TLD
    tlds = [("com", 0.8), ("edu", 3.5), ("cn", 6.2), ("org", 9.0)]
    for name, x in tlds:
        _box(ax, x, 5.4, 2.0, 0.7, f"顶级 {name}", "#feebc8", 8)
        ax.plot([6.0, x + 1.0], [7.0, 6.1], color="#4a5568", lw=1)
    # 2nd
    secs = [("ibm", 0.5), ("pku", 3.2), ("edu.cn", 6.0), ("pbs", 8.8)]
    for name, x in secs:
        _box(ax, x, 3.6, 2.2, 0.7, f"二级 {name}", "#c6f6d5", 8)
        ax.plot([x + 1.1, x + 1.1], [5.4, 4.3], color="#4a5568", lw=1)
    # 3rd/4th
    _box(ax, 3.0, 1.8, 2.6, 0.7, "三级 www / cs", "#bee3f8", 8)
    ax.plot([4.3, 4.3], [3.6, 2.5], color="#4a5568", lw=1)
    _box(ax, 5.8, 0.5, 2.8, 0.7, "四级 mail.cs...", "#e9d8fd", 8)
    ax.plot([4.3, 7.2], [1.8, 1.2], color="#4a5568", lw=1)
    ax.text(6, 7.85, "… .三级.二级.顶级  总长≤255，分量≤63", fontproperties=FP,
            fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "dns_tree.png", 7.0, 4.2)


def fig_dns_servers():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("名字服务器层次（通常前3层）", fontproperties=FP, fontsize=12)
    _box(ax, 4.2, 6.6, 3.6, 0.9, "根名字服务器\n(a~m.root-servers.net)", "#fed7d7", 8)
    _box(ax, 0.8, 4.4, 3.2, 0.9, "顶级域名服务器\n.com / .edu / .cn", "#feebc8", 8)
    _box(ax, 4.4, 4.4, 3.2, 0.9, "顶级域名服务器\n.org / .net …", "#feebc8", 8)
    _box(ax, 8.0, 4.4, 3.2, 0.9, "顶级域名服务器\n…", "#feebc8", 8)
    ax.plot([6.0, 2.4], [6.6, 5.3], "#4a5568", lw=1)
    ax.plot([6.0, 6.0], [6.6, 5.3], "#4a5568", lw=1)
    ax.plot([6.0, 9.6], [6.6, 5.3], "#4a5568", lw=1)
    _box(ax, 1.5, 2.2, 3.6, 0.9, "二级/权威服务器\nabc.com / y.abc.com", "#c6f6d5", 8)
    _box(ax, 7.0, 2.2, 3.6, 0.9, "二级/权威服务器\npku.edu.cn …", "#c6f6d5", 8)
    ax.plot([2.4, 3.3], [4.4, 3.1], "#4a5568", lw=1)
    ax.plot([6.0, 8.8], [4.4, 3.1], "#4a5568", lw=1)
    _box(ax, 3.5, 0.4, 5.0, 0.85, "本地域名服务器（递归服务器）\n不属于上述3层结构", "#bee3f8", 8)
    ax.annotate("", xy=(6.0, 1.25), xytext=(6.0, 2.2),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.2))
    return save_fig(fig, "dns_servers.png", 7.0, 4.4)


def fig_recursive():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("递归查询：服务器替请求者继续查询", fontproperties=FP, fontsize=11)
    nodes = [
        (1.0, 3.2, "主机/\n应用", "#bee3f8"),
        (4.0, 3.2, "本地DNS", "#c6f6d5"),
        (7.0, 5.2, "上层DNS\nA", "#feebc8"),
        (7.0, 1.2, "上层DNS\nB", "#feebc8"),
    ]
    for x, y, t, fc in nodes:
        _box(ax, x, y, 2.0, 1.1, t, fc, 8)
    # arrows with numbers
    steps = [
        ((3.0, 3.7), (4.0, 3.7), "①请求", True),
        ((6.0, 4.0), (7.0, 5.2), "②", True),
        ((7.0, 5.2), (7.0, 2.3), "③④继续", True),
        ((7.0, 5.7), (6.0, 4.2), "⑤结果回传", False),
        ((4.0, 3.5), (3.0, 3.5), "⑥应答", False),
    ]
    ax.annotate("", xy=(4.0, 3.85), xytext=(3.0, 3.85),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(3.5, 4.15, "①", fontproperties=FP, fontsize=8, ha="center")
    ax.annotate("", xy=(7.0, 5.5), xytext=(6.0, 4.2),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(6.2, 5.0, "②", fontproperties=FP, fontsize=8)
    ax.annotate("", xy=(8.0, 2.3), xytext=(8.0, 5.2),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(8.25, 3.7, "③④", fontproperties=FP, fontsize=8)
    ax.annotate("", xy=(6.0, 4.0), xytext=(7.0, 5.3),
                arrowprops=dict(arrowstyle="->", color="#38a169"))
    ax.text(7.0, 4.55, "⑤", fontproperties=FP, fontsize=8)
    ax.annotate("", xy=(3.0, 3.5), xytext=(4.0, 3.5),
                arrowprops=dict(arrowstyle="->", color="#38a169"))
    ax.text(3.5, 3.15, "⑥", fontproperties=FP, fontsize=8)
    ax.text(5.5, 0.35, "特点：请求者无需额外操作；多用于主机↔本地DNS",
            fontproperties=FP, fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "recursive.png", 6.8, 3.8)


def fig_iterative():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("迭代查询：返回下一跳，由请求者继续查", fontproperties=FP, fontsize=11)
    _box(ax, 0.4, 2.8, 2.0, 1.2, "本地\nDNS", "#c6f6d5", 8)
    _box(ax, 3.5, 5.2, 2.0, 1.0, "根服务器", "#fed7d7", 8)
    _box(ax, 6.5, 5.2, 2.2, 1.0, "顶级DNS\n.com", "#feebc8", 8)
    _box(ax, 9.5, 5.2, 2.2, 1.0, "权威DNS\nabc.com", "#bee3f8", 8)
    # local asks root
    ax.annotate("", xy=(4.5, 5.2), xytext=(2.0, 4.0),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(2.8, 4.7, "①问根", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(2.2, 4.0), xytext=(4.5, 5.2),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(3.5, 4.35, "②指TLD", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(7.5, 5.2), xytext=(2.4, 3.9),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(4.5, 3.4, "③问TLD", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(2.4, 3.6), xytext=(7.5, 5.2),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(5.8, 3.9, "④指权威", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(10.5, 5.2), xytext=(2.4, 3.4),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(6.5, 2.6, "⑤问权威", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(2.4, 3.2), xytext=(10.5, 5.2),
                arrowprops=dict(arrowstyle="->", color="#38a169"))
    ax.text(7.2, 2.2, "⑥返回IP", fontproperties=FP, fontsize=7)
    ax.text(6, 0.4, "特点：通常本地DNS之上对根/TLD/权威采用迭代",
            fontproperties=FP, fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "iterative.png", 7.0, 3.9)


def fig_resolve_combo():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("实际解析：主机递归 + 本地向上迭代（查 y.abc.com）", fontproperties=FP, fontsize=11)
    _box(ax, 0.3, 3.2, 1.8, 1.0, "主机", "#bee3f8", 8)
    _box(ax, 2.8, 3.2, 2.2, 1.0, "本地DNS", "#c6f6d5", 8)
    _box(ax, 6.0, 6.2, 2.2, 0.9, "根服务器", "#fed7d7", 8)
    _box(ax, 9.0, 6.2, 2.4, 0.9, "TLD dns.com", "#feebc8", 8)
    _box(ax, 9.0, 3.2, 2.8, 1.0, "权威 dns.abc.com", "#e9d8fd", 8)
    # recursive
    ax.annotate("", xy=(2.8, 3.85), xytext=(2.1, 3.85),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.text(2.4, 4.2, "①递归", fontproperties=FP, fontsize=7, ha="center", color="#2b6cb0")
    ax.annotate("", xy=(2.1, 3.5), xytext=(2.8, 3.5),
                arrowprops=dict(arrowstyle="->", color="#38a169", lw=1.5))
    ax.text(2.4, 3.05, "⑩应答", fontproperties=FP, fontsize=7, ha="center", color="#38a169")
    # iterative chain
    ax.annotate("", xy=(7.0, 6.2), xytext=(4.0, 4.2),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(5.0, 5.4, "②", fontproperties=FP, fontsize=8)
    ax.annotate("", xy=(4.2, 4.2), xytext=(7.0, 6.2),
                arrowprops=dict(arrowstyle="->", color="#718096"))
    ax.text(6.0, 4.9, "③指.com", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(9.0, 6.4), xytext=(5.0, 4.2),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(7.3, 5.5, "④", fontproperties=FP, fontsize=8)
    ax.annotate("", xy=(5.0, 4.0), xytext=(9.0, 6.2),
                arrowprops=dict(arrowstyle="->", color="#718096"))
    ax.text(7.8, 4.6, "⑤指权威", fontproperties=FP, fontsize=7)
    ax.annotate("", xy=(9.0, 4.2), xytext=(5.0, 3.7),
                arrowprops=dict(arrowstyle="->", color="#c05621"))
    ax.text(6.8, 3.5, "⑥⑦", fontproperties=FP, fontsize=8)
    ax.annotate("", xy=(5.0, 3.5), xytext=(9.0, 3.7),
                arrowprops=dict(arrowstyle="->", color="#38a169"))
    ax.text(7.5, 3.0, "⑧⑨结果", fontproperties=FP, fontsize=7)
    ax.text(6.5, 0.6, "主机↔本地：递归；本地↔根/TLD/权威：迭代",
            fontproperties=FP, fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "resolve_combo.png", 7.2, 4.2)


def fig_dns_msg():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("DNS报文结构（UDP/53）", fontproperties=FP, fontsize=12)
    rows = [
        (6.8, "基础结构（首部）", "事务ID | Flags | Questions | Answer RRs | Authority RRs | Additional RRs", "#fed7d7"),
        (5.4, "问题部分 Queries", "QNAME | 查询类型(type) | 查询类(class=IN)", "#feebc8"),
        (4.0, "回答区域 Answers", "资源记录 RR", "#c6f6d5"),
        (2.6, "权威区域 Authority", "权威名字服务器 RR", "#bee3f8"),
        (1.2, "附加区域 Additional", "附加信息 RR（如权威服务器IP）", "#e9d8fd"),
    ]
    for y, title, detail, fc in rows:
        ax.add_patch(plt.Rectangle((0.5, y), 11.0, 1.15, facecolor=fc, edgecolor="#2d3748", lw=1))
        ax.text(0.8, y + 0.75, title, fontproperties=FP, fontsize=9, fontweight="bold")
        ax.text(0.8, y + 0.3, detail, fontproperties=FP, fontsize=7.5, color="#2d3748")
    ax.text(6, 0.35, "请求与响应结构基本相同；资源记录仅响应中出现",
            fontproperties=FP, fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "dns_msg.png", 7.0, 4.0)


def fig_zone():
    fig, axes = plt.subplots(1, 2)
    for ax, title, zones in [
        (axes[0], "(a) 区 = 域", [("区=域\nabc.com", 3.5, 3.5, 3.2, 3.0)]),
        (axes[1], "(b) 区 < 域", [
            ("区 abc.com", 1.5, 3.8, 2.8, 2.6),
            ("区 y.abc.com", 5.2, 3.8, 2.8, 2.6),
        ]),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis("off")
        ax.set_title(title, fontproperties=FP, fontsize=11)
        ax.add_patch(plt.Rectangle((0.8, 1.5), 8.4, 5.5, fill=False, edgecolor="#2b6cb0", lw=1.5, ls="--"))
        ax.text(5, 7.2, "域 abc.com", fontproperties=FP, ha="center", fontsize=9, color="#2b6cb0")
        for text, x, y, w, h in zones:
            _box(ax, x, y, w, h, text, "#c6f6d5", 8)
        ax.text(5, 0.6, "管辖以“区”为单位；区≤域", fontproperties=FP, ha="center", fontsize=8)
    return save_fig(fig, "zone.png", 7.2, 3.6)


def fig_email_arch():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("电子邮件体系结构：Alice → Bob", fontproperties=FP, fontsize=12)
    _box(ax, 0.3, 2.2, 2.0, 1.4, "Alice\n用户代理", "#bee3f8", 8)
    _box(ax, 3.0, 2.0, 2.6, 1.8, "Alice邮件服务器\n队列+SMTP", "#c6f6d5", 8)
    _box(ax, 7.0, 2.0, 2.6, 1.8, "Bob邮件服务器\n邮箱", "#feebc8", 8)
    _box(ax, 11.0, 2.2, 2.4, 1.4, "Bob\n用户代理", "#e9d8fd", 8)
    ax.annotate("", xy=(3.0, 3.2), xytext=(2.3, 3.0),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.3))
    ax.text(2.5, 3.55, "①②提交", fontproperties=FP, fontsize=7, ha="center")
    ax.annotate("", xy=(7.0, 3.0), xytext=(5.6, 3.0),
                arrowprops=dict(arrowstyle="->", color="#c05621", lw=1.5))
    ax.text(6.3, 3.4, "SMTP\n③④⑤", fontproperties=FP, fontsize=7, ha="center")
    ax.annotate("", xy=(11.0, 3.0), xytext=(9.6, 3.0),
                arrowprops=dict(arrowstyle="->", color="#38a169", lw=1.3))
    ax.text(10.3, 3.5, "⑥ POP3/\nIMAP/Web", fontproperties=FP, fontsize=7, ha="center")
    ax.text(6.3, 1.3, "推：SMTP（服务器间/UA→服务器）", fontproperties=FP, fontsize=8, ha="center")
    ax.text(10.3, 1.3, "拉：访问协议", fontproperties=FP, fontsize=8, ha="center", color="#276749")
    ax.text(7, 0.4, "协议：SMTP(推) + POP3/IMAP/Webmail(拉)", fontproperties=FP,
            fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "email_arch.png", 7.4, 3.5)


def fig_smtp_session():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.invert_yaxis()
    ax.axis("off")
    ax.set_title("SMTP会话三阶段示例", fontproperties=FP, fontsize=11)
    ax.plot([2, 2], [0.5, 10.2], "k-", lw=1.1)
    ax.plot([8, 8], [0.5, 10.2], "k-", lw=1.1)
    ax.text(2, 0.25, "客户端 C", fontproperties=FP, ha="center", fontsize=9)
    ax.text(8, 0.25, "服务器 S", fontproperties=FP, ha="center", fontsize=9)
    steps = [
        (1.0, "220 ready", False),
        (1.9, "HELO crepes.fr", True),
        (2.8, "250 Hello...", False),
        (3.7, "MAIL FROM:<alice@...>", True),
        (4.6, "250 Sender ok", False),
        (5.5, "RCPT TO:<bob@...>", True),
        (6.4, "250 Recipient ok", False),
        (7.3, "DATA ... 正文 ... .", True),
        (8.2, "250 Message accepted", False),
        (9.1, "QUIT", True),
        (10.0, "221 closing", False),
    ]
    for y, lab, l2r in steps:
        if l2r:
            ax.annotate("", xy=(8, y), xytext=(2, y),
                        arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
        else:
            ax.annotate("", xy=(2, y), xytext=(8, y),
                        arrowprops=dict(arrowstyle="->", color="#c05621"))
        ax.text(5, y - 0.28, lab, fontproperties=FP, ha="center", fontsize=7.5)
    ax.text(5, 10.7, "阶段：连接建立 → 邮件传送 → 连接关闭；TCP/25；7位ASCII",
            fontproperties=FP, ha="center", fontsize=7.5, color="#4a5568")
    return save_fig(fig, "smtp_session.png", 6.6, 5.0)


def fig_pop_imap():
    fig, axes = plt.subplots(1, 2)
    # POP3
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("POP3（端口110）三阶段", fontproperties=FP, fontsize=10)
    phases = [
        (6.2, "1 认证 Authorization", "USER / PASS\n+OK / -ERR", "#feebc8"),
        (3.8, "2 事务 Transactions", "LIST / RETR / DELE", "#c6f6d5"),
        (1.4, "3 更新 Update", "QUIT 后真正删除", "#bee3f8"),
    ]
    for y, t, d, fc in phases:
        _box(ax, 1.2, y, 7.6, 1.8, f"{t}\n{d}", fc, 8)
    # IMAP
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("IMAP（端口143）要点", fontproperties=FP, fontsize=10)
    points = [
        "邮件主要留在服务器",
        "多终端同步读写",
        "文件夹/已读状态",
        "不强制下载取走",
        "适合随时随地访问",
    ]
    for i, p in enumerate(points):
        _box(ax, 1.0, 6.4 - i * 1.3, 8.0, 1.0, p, "#e9d8fd", 9)
    return save_fig(fig, "pop_imap.png", 7.2, 3.8)


def fig_webmail():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5)
    ax.axis("off")
    ax.set_title("Webmail：浏览器经HTTP访问邮箱", fontproperties=FP, fontsize=11)
    _box(ax, 0.5, 1.8, 2.4, 1.4, "浏览器\n(=用户代理)", "#bee3f8", 8)
    _box(ax, 4.0, 1.6, 2.8, 1.8, "Web邮件服务器\nHTTP", "#c6f6d5", 8)
    _box(ax, 8.2, 1.6, 3.0, 1.8, "对端邮件服务器\nSMTP中继", "#feebc8", 8)
    ax.annotate("", xy=(4.0, 2.85), xytext=(2.9, 2.85),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.2))
    ax.annotate("", xy=(2.9, 2.45), xytext=(4.0, 2.45),
                arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.2))
    ax.text(3.45, 3.2, "HTTP", fontproperties=FP, fontsize=8, ha="center")
    ax.annotate("", xy=(8.2, 2.5), xytext=(6.8, 2.5),
                arrowprops=dict(arrowstyle="->", color="#c05621", lw=1.4))
    ax.text(7.5, 2.95, "SMTP", fontproperties=FP, fontsize=8, ha="center")
    ax.text(6, 0.6, "用户与远程邮箱用HTTP；服务器间仍可用SMTP",
            fontproperties=FP, fontsize=8, ha="center", color="#4a5568")
    return save_fig(fig, "webmail.png", 6.8, 3.0)


def make_figs():
    return {
        "dns_tree": fig_dns_tree(),
        "dns_servers": fig_dns_servers(),
        "recursive": fig_recursive(),
        "iterative": fig_iterative(),
        "resolve_combo": fig_resolve_combo(),
        "dns_msg": fig_dns_msg(),
        "zone": fig_zone(),
        "email_arch": fig_email_arch(),
        "smtp_session": fig_smtp_session(),
        "pop_imap": fig_pop_imap(),
        "webmail": fig_webmail(),
    }


# ---------- 知识清单 ----------
def build_knowledge(figs):
    st = S()
    story = []
    n = [0]

    def item(t):
        n[0] += 1
        story.append(P(f"□ [{n[0]:02d}] {t}", st["item"]))

    def sub(*ts):
        for t in ts:
            story.append(P(f"· {t}", st["sub"]))

    story.append(P("计算机网络 · 第二讲", st["meta"]))
    story.append(P("知识清单：DNS与电子邮件", st["title"]))
    story.append(P("依据课件：第二讲_应用层-(2)DNS、电子邮件.pptx（70页）· 字体msyh", st["meta"]))
    story.append(hr())

    # ===== DNS =====
    story.append(P("一、域名系统DNS概述", st["h1"]))
    story.append(P("1.1 为何需要DNS", st["h2"]))
    item("主机识别可用IP（IPv4 32位 / IPv6 128位）或主机名（域名字符串）。")
    item("DNS维护域名↔IP映射：既可正向解析，也可反向解析。")
    item("DNS提供与网络层相关的功能，但以应用层技术在网络边缘实现。")
    item("一台主机可有多个名字（别名）；其中一个为规范名(canonical name)。")
    item("同一域名可映射多IP，实现延迟优化与负载均衡。")
    item("历史：ARPANET用hosts.txt集中分发；规模扩大后1987年RFC1034/1035引入层次分布式DNS。")
    item("操作系统hosts文件至今仍可用，且优先级高于DNS。")
    item("中心化不可行：海量映射、万亿级查询、延迟敏感；需去中心化组织。")

    story.append(P("1.2 域名层次结构", st["h2"]))
    item("逻辑上是分布式数据库；物理上由若干域名服务器(Name Server)完成查询。")
    item("Internet域名采用层次树状结构（域树）；分量用“.”分隔，总长≤255，每分量≤63。")
    item("合法域名至少含一个点；读作dot/point。结构：… .三级.二级.顶级。")
    story.append(img(figs["dns_tree"]))
    story.append(P("图：域名层次树", st["tip"]))
    item("顶级域名TLD三类：国家/地区nTLD(ccTLD，如.cn/.uk)、基础设施.arpa、通用gTLD。")
    sub(".com企业；.net网络机构；.org非营利；.edu/.gov/.mil（美国专用）；.int国际组织等")
    sub("New gTLD已达1200+；可注册多语种顶级域（.中国/.公司/.网络等）")
    item("中国.cn下二级域名：类别域名(.edu.cn/.gov.cn/.com.cn/.ac.cn等)、行政区域名34个、无类别域名。")
    item("管理机构：ICANN；ccTLD二级由各国确定；.edu.cn三级由CERNET负责，其它多由CNNIC负责。")

    story.append(P("二、域名服务器", st["h1"]))
    item("域名服务器保存域树数据及相邻服务器信息，缺信息时知道向谁询问；解析对用户透明。")
    item("层次：根 → 顶级TLD → 二级/权威；本地/递归服务器不属于该三层结构。")
    story.append(img(figs["dns_servers"]))
    story.append(P("图：名字服务器层次", st["tip"]))
    item("根服务器：知全部TLD的域名与IP；通常不直接给出最终主机IP。")
    item("IPv4根共13套 a~m.root-servers.net；改数据在a上再同步；可有大量镜像。")
    item("顶级域名服务器：管理该TLD下二级域；应答可能是最终结果或下一跳二级服务器IP。")
    item("二级/权威：主机在此注册；按管辖区(zone)划分；服务以区为单位而非域。")
    item("区≤域，不可大于域；区可=域或进一步划小（如y.abc.com单独成区）。")
    story.append(img(figs["zone"]))
    story.append(P("图：区与域的划分", st["tip"]))
    item("本地DNS（递归服务器）由ISP等提供，靠近用户；实际路径上递归层可能有多层。")

    story.append(P("三、域名解析与DNS协议", st["h1"]))
    story.append(P("3.1 递归与迭代", st["h2"]))
    item("应用把域名放入DNS请求发给本地DNS；结果以应答返回；可能需向上查询。")
    item("递归：不知答案时，被查服务器替请求者继续查；请求者无额外操作。主机→本地多用递归。")
    item("迭代：不知答案时返回下一跳，由请求者继续发起查询；本地之上通常用迭代。")
    story.append(img(figs["recursive"]))
    story.append(P("图：递归查询", st["tip"]))
    story.append(img(figs["iterative"]))
    story.append(P("图：迭代查询", st["tip"]))
    item("实际：本地内部可多层递归；到最上一层后对根/TLD/权威逐步迭代。")
    story.append(img(figs["resolve_combo"]))
    story.append(P("图：递归+迭代组合解析", st["tip"]))
    item("RD/RA标志影响递归或迭代：RD=1且服务器支持→递归(RA=1)；否则常迭代。")

    story.append(P("3.2 DNS报文", st["h2"]))
    item("DNS报文分：基础结构(首部)、问题、资源记录；类型为query/reply，结构基本相同。")
    item("传输：UDP，端口53。")
    story.append(img(figs["dns_msg"]))
    story.append(P("图：DNS报文结构", st["tip"]))
    item("首部：事务ID、Flags、Questions、Answer/Authority/Additional RRs计数。")
    item("Flags要点：QR(0查询/1响应)；Opcode；AA权威；TC截断(>512字节)；RD期望递归；RA可用递归；Rcode差错。")
    sub("Rcode常用：0 NoError；1 FormErr；2 ServFail；3 NXDomain；4 NotImp；5 Refused")
    item("问题部分：QNAME、查询类型、查询类(通常IN=1)。")
    item("资源记录RR仅在响应出现；三段：Answers / Authority / Additional；格式含NAME、TYPE、class、TTL、RDLENGTH、RDATA。")
    item("常见TYPE：A(IPv4)、AAAA(IPv6)、CNAME(别名→规范名)、NS(权威服务器)、MX(邮件服务器)、SOA、TXT、PTR(反向)。")
    item("RR抽象：(name, ttl, class, type, value)。")

    story.append(P("3.3 缓存与安全", st["h2"]))
    item("广泛使用缓存：域名→IP映射；也可缓存TLD服务器信息，减轻根负荷、降查询量。")
    item("主机也可缓存；每项有TTL/计时器，典型约48小时；超时需重新查询。")
    item("脆弱性：早期少考虑安全；多UDP明文；RR无认证加密→隐私泄露与篡改威胁。")
    item("DNSSEC：用私钥签名RR，解析器用公钥验证真实性与完整性；失败则可能被假冒/篡改。")

    # ===== Email =====
    story.append(P("四、电子邮件服务", st["h1"]))
    story.append(P("4.1 体系结构", st["h2"]))
    item("用户代理UA：编辑/发送/接收/管理邮件与地址簿（Outlook、App、Web客户端等）。")
    item("传输代理/邮件服务器：中继邮件、保存邮箱、维护输出队列；邮箱标识即邮件地址。")
    item("核心协议：SMTP、POP3、IMAP；也可Webmail。")
    story.append(img(figs["email_arch"]))
    story.append(P("图：Alice发信给Bob的完整路径", st["tip"]))
    item("流程：UA→本方服务器队列→SMTP到对方服务器入邮箱→对方用POP3/IMAP/Web取信。")

    story.append(P("4.2 邮件格式", st["h2"]))
    item("SMTP定义传输；邮件本身有格式：首部(header)+空行+主体(body)。")
    item("首部必须含From:与To:，可有Subject:等；RFC5322（前身RFC822）定义基本ASCII邮件。")
    item("MIME：多用途扩展，支持多媒体与二进制；增加体结构与非ASCII编码规则及Content-*头。")

    story.append(P("4.3 SMTP", st["h2"]))
    item("SMTP用TCP可靠传递，端口25；逻辑上可直接投递；三阶段：连接建立、邮件传送、连接关闭。")
    item("命令/响应：命令为ASCII；响应=状态码+短语；邮件须为7位ASCII。")
    item("典型命令：HELO、MAIL FROM、RCPT TO、DATA、QUIT等；RCPT可多个收件人。")
    story.append(img(figs["smtp_session"]))
    story.append(P("图：SMTP会话示例", st["tip"]))
    item("不足：缺认证、ASCII而非二进制、明文；扩展SMTP可补认证/编码/安全等。")

    story.append(P("4.4 最终交付：POP3 / IMAP / Webmail", st["h2"]))
    item("SMTP是推协议，不能用于UA从服务器拉邮件；故需访问协议。")
    item("POP3(RFC1939)：TCP/110；三阶段认证→事务→更新；命令USER/PASS/LIST/RETR/DELE/QUIT等。")
    item("IMAP：TCP/143；邮件主要留服务器，支持多地访问、文件夹与已读状态等。")
    story.append(img(figs["pop_imap"]))
    story.append(P("图：POP3阶段与IMAP特点", st["tip"]))
    item("Webmail：浏览器作UA，用户↔邮箱走HTTP；服务器间仍可用SMTP。")
    story.append(img(figs["webmail"]))
    story.append(P("图：Webmail示意", st["tip"]))

    story.append(hr())
    story.append(P(f"共 {n[0]} 条自查条目。阅读建议：教材2.3、2.4。", st["meta"]))
    return story, n[0]


# ---------- 测试题 ----------
def build_exam(figs):
    st = S()
    story = []
    qn = [0]

    def q(kind, text):
        qn[0] += 1
        story.append(P(f"<b>第{qn[0]}题【{kind}】</b> {text}", st["q"]))

    def opts(*ls):
        for x in ls:
            story.append(P(x, st["opt"]))

    def ans(a, e):
        story.append(P(f"<b>答案：</b>{a}", st["ans"]))
        story.append(P(f"<b>详解：</b>{e}", st["exp"]))

    story.append(P("计算机网络 · 第二讲", st["meta"]))
    story.append(P("测试题（含答案与详解）：DNS与电子邮件", st["title"]))
    story.append(P("题型：单选/多选/判断/填空/简答/计算/画图/论述 · 简单+难 · msyh", st["meta"]))
    story.append(hr())

    # 一、单选
    story.append(P("一、单项选择题", st["h1"]))
    q("单选·易", "DNS通常使用的传输层协议与端口是？")
    opts("A. TCP，80", "B. UDP，53", "C. TCP，25", "D. UDP，110")
    ans("B", "课件：DNS采用UDP，端口53。HTTP/80、SMTP/25、POP3/110为其他常见组合。")

    q("单选·易", "关于hosts文件，正确的是？")
    opts("A. 已完全废弃", "B. 优先级低于DNS", "C. 优先级高于DNS", "D. 只能在Linux使用")
    ans("C", "课件：Hosts文件至今仍在操作系统中使用，优先级高于DNS。")

    q("单选·中", "Internet域名结构中，各分量总长度与单分量上限约为？")
    opts("A. 63；15", "B. 255；63", "C. 128；32", "D. 512；255")
    ans("B", "课件：总长不超过255字符，各分量≤63字符。")

    q("单选·中", "名字服务器管辖范围的正确说法是？")
    opts("A. 以域为单位，区可大于域", "B. 以区为单位，区≤域",
         "C. 只能以主机为单位", "D. 区必须严格等于域")
    ans("B", "课件：以区为单位；区可小于或等于域，不可能大于域。")

    q("单选·中", "主机向本地DNS查询通常采用？本地之上对根服务器通常采用？")
    opts("A. 迭代；递归", "B. 递归；迭代", "C. 都递归", "D. 都迭代")
    ans("B", "课件：主机→本地一般递归；本地向上一般优先迭代。")

    q("单选·难", "DNS标志字段中，TC=1表示？")
    opts("A. 权威应答", "B. 期望递归", "C. 响应超过512字节被截断", "D. 域名不存在")
    ans("C", "TC(Truncated)=1表示响应已超过512字节并截断。AA是权威；RD期望递归；NXDomain是Rcode=3。")

    q("单选·难", "资源记录类型MX的value是？")
    opts("A. IPv4地址", "B. IPv6地址", "C. SMTP邮件服务器名称", "D. 规范主机名别名")
    ans("C", "课件：type=MX时value为关联的SMTP邮件服务器名称。A→IPv4；AAAA→IPv6；CNAME→规范名。")

    q("单选·易", "SMTP默认端口与传输层协议？")
    opts("A. 110/UDP", "B. 25/TCP", "C. 143/UDP", "D. 53/TCP")
    ans("B", "SMTP利用TCP，端口25。")

    q("单选·中", "为何UA不能用SMTP从邮箱取信？")
    opts("A. SMTP太慢", "B. SMTP是推协议，取信是拉操作",
         "C. SMTP只能传二进制", "D. SMTP没有命令")
    ans("B", "课件：取邮件是拉操作，SMTP是推协议且需推送目标在线，故需POP3/IMAP/Webmail。")

    q("单选·难", "关于RD与RA组合，哪项会执行递归查询？")
    opts("A. RD=0且服务器支持递归", "B. RD=1且服务器支持递归",
         "C. RD=1且服务器不支持递归", "D. RD=0且服务器不支持")
    ans("B", "课件表：仅RD=1且支持时做递归并返回RA=1；其余情况为迭代。")

    # 二、多选
    story.append(P("二、多项选择题", st["h1"]))
    q("多选·易", "顶级域名TLD一般包括？")
    opts("A. 国家/地区顶级域ccTLD", "B. 基础设施域.arpa", "C. 通用顶级域gTLD", "D. MAC地址域")
    ans("A、B、C", "课件明确三类；无MAC地址域。")

    q("多选·中", "属于DNS资源记录类型的有？")
    opts("A. A / AAAA", "B. CNAME / NS", "C. MX / PTR", "D. SYN / ACK")
    ans("A、B、C", "SYN/ACK是TCP标志，不是DNS RR类型。")

    q("多选·中", "电子邮件系统主要组成包括？")
    opts("A. 用户代理", "B. 邮件服务器/传输代理", "C. SMTP/POP3/IMAP等协议", "D. 根名字服务器专属模块")
    ans("A、B、C", "根服务器属于DNS基础设施，不是邮件系统必要组成。")

    q("多选·难", "关于DNS缓存，正确的有？")
    opts("A. 可缓存域名→IP", "B. 可缓存TLD服务器信息以跳过根查询",
         "C. TTL越大越准确、越小开销越少", "D. 主机也可缓存域名信息")
    ans("A、B、D", "课件：增大TTL减开销，减小TTL提准确性，C说反了。")

    q("多选·中", "POP3最小命令集包含？")
    opts("A. USER / PASS", "B. LIST / RETR / DELE", "C. QUIT / STAT", "D. HELO / DATA")
    ans("A、B、C", "HELO/DATA属SMTP。")

    # 三、判断
    story.append(P("三、判断题", st["h1"]))
    q("判断·易", "DNS虽然服务网络层命名，但以应用层方式实现。")
    ans("√", "课件原句：提供与网络层有关的功能，但以应用层技术实现。")

    q("判断·易", "根服务器共有且仅有13台物理机器。")
    ans("×", "是13套（a~m），每套可有大量镜像服务器。")

    q("判断·中", "本地域名服务器属于DNS层次结构的第4层标准组成。")
    ans("×", "课件：通常所说DNS层次只含前3层；本地服务器不属于该结构。")

    q("判断·中", "迭代查询中，被查询服务器会替请求者一路查到底再返回最终IP。")
    ans("×", "那是递归；迭代只返回下一跳，由请求者继续查。")

    q("判断·中", "MIME使邮件可传输多媒体与二进制，是对基本ASCII邮件格式的扩展。")
    ans("√", "课件：MIME为多用途Internet邮件扩展。")

    q("判断·难", "IMAP要求用户必须把邮件下载取走，服务器不再保留。")
    ans("×", "IMAP最大特点是邮件可留在服务器，支持多地访问；POP3更偏下载模式。")

    q("判断·难", "DNSSEC通过对称密钥加密全部DNS流量以防窃听。")
    ans("×", "课件强调数字签名保证真实性与完整性（私钥签名、公钥验证），不是描述为对称加密全部流量。")

    # 四、填空
    story.append(P("四、填空题", st["h1"]))
    q("填空·易", "DNS的两个关键RFC是____与____（1987）。")
    ans("RFC1034；RFC1035", "课件历史部分。")

    q("填空·易", "Internet域名管理机构缩写是____。")
    ans("ICANN", "Internet Corporation for Assigned Names and Numbers。")

    q("填空·中", "IPv4根服务器域名形如____到____。")
    ans("a.root-servers.net；m.root-servers.net", "共13套。")

    q("填空·中", "查询类型A表示____；PTR常用于____。")
    ans("由域名获取IPv4地址；反向查询（IP→域名）", "AAAA对应IPv6。")

    q("填空·中", "SMTP三阶段是____、____、____。")
    ans("连接建立；邮件传送；连接关闭", "命令/响应交互完成。")

    q("填空·难", "POP3三阶段：____、____、____；默认端口____。")
    ans("认证(Authorization)；事务(Transactions)；更新(Update)；110",
        "认证USER/PASS；事务LIST/RETR/DELE；QUIT后更新删除。")

    q("填空·难", "Flags中QR=____表示响应；Rcode=3表示____。")
    ans("1；NXDomain（域名不存在）", "查询时QR=0。")

    # 五、简答
    story.append(P("五、简答题", st["h1"]))
    q("简答·易", "简述别名与规范名、以及多IP映射的作用。")
    ans("一主机可有多名，其一为规范名；多名可映射同IP便于记忆。"
        "同名多IP可由多主机服务，用于延迟优化与负载均衡。",
        "对应课件概述幻灯片。")

    q("简答·中", "比较递归查询与迭代查询。")
    ans("递归：服务器替请求者继续查，请求者无额外操作，主机↔本地常用。"
        "迭代：返回下一跳由请求者再查，本地之上对根/TLD/权威常用。",
        "实际常组合使用；RD/RA影响选择。")

    q("简答·中", "说明区(zone)与域(domain)关系。")
    ans("权威管理按区划分；区≤域，不可大于域；可区=域，也可把子树划为更小的区。",
        "名字服务器管辖以区为单位。")

    q("简答·难", "DNS报文资源部分三段各有何作用？举一种RR类型。")
    ans("Answers：直接回答；Authority：权威名字服务器信息；Additional：附加（如权威服务器IP）。"
        "例：A记录给出IPv4；NS给出权威服务器名；MX给出邮件服务器。",
        "三段均采用RR格式。")

    q("简答·中", "比较POP3与IMAP。")
    ans("POP3简单，常下载到本地，三阶段认证/事务/更新。"
        "IMAP邮件可留服务器，支持多终端、文件夹与已读状态，更适合移动办公。",
        "端口约110 vs 143。")

    # 六、计算
    story.append(P("六、计算题", st["h1"]))
    q("计算·易", "域名各分量总长上限255，单分量上限63。若三级域名形如 a.b.cn，其中.cn占2字符、两个点占2字符，则 a 与 b 合计最多可用多少字符？")
    ans("251", "255−2(.cn)−2(两个点)=251；且 a、b 各自仍≤63。")

    q("计算·中", "某RR的TTL=7200秒。缓存写入后经过1.5小时再被查询，剩余有效时间多少秒？若典型策略按48小时存放，48小时等于多少秒？")
    ans("1800秒；172800秒", "7200−1.5×3600=7200−5400=1800；48×3600=172800。课件典型约48小时。")

    q("计算·中", "一次完整迭代解析：本地→根→TLD→权威→回本地，共4次请求+4次响应。若每段RTT=20ms且忽略处理时延，从本地发出首问到收齐最终答案约需多少ms？（主机↔本地的递归往返另计一次RTT）")
    ans("100ms", "本地向上4段往返共4×20=80ms，再加主机↔本地一次往返20ms，合计100ms。")

    q("计算·难", "SMTP会话：HELO/MAIL/RCPT/DATA/QUIT各算1个命令往返（各1 RTT），正文传输忽略。另TCP三次握手1.5RTT、挥手按1RTT计。从建连到正常关闭，命令阶段最少多少RTT？加上握手挥手共多少RTT？")
    ans("命令5RTT；合计7.5RTT", "5条命令各1RTT；握手1.5+挥手1=2.5，总计7.5RTT（理想下界估算）。")

    # 七、画图
    story.append(P("七、画图题（答案附图）", st["h1"]))
    q("画图·中", "画出Internet域名层次树（根→顶级→二级→三级/四级），并标注长度限制。")
    ans("见下图。", "总长≤255，分量≤63；至少含一个点。")
    story.append(img(figs["dns_tree"]))

    q("画图·中", "画出名字服务器层次，并标明本地/递归服务器与三层结构的关系。")
    ans("见下图。", "根/TLD/权威为标准三层；本地递归服务器不属于该结构。")
    story.append(img(figs["dns_servers"]))

    q("画图·难", "分别画出递归查询与迭代查询的交互示意图，并标注步骤编号。")
    ans("见下列两图。", "递归由服务器代查回传；迭代逐步返回下一跳。")
    story.append(img(figs["recursive"]))
    story.append(img(figs["iterative"]))

    q("画图·难", "以查询 y.abc.com 为例，画出“主机递归 + 本地向上迭代”的完整解析路径。")
    ans("见下图。", "①主机问本地；本地依次问根→TLD→权威；最后把IP返回主机。")
    story.append(img(figs["resolve_combo"]))

    q("画图·中", "画出DNS报文主要组成部分。")
    ans("见下图。", "首部+问题+Answers/Authority/Additional；UDP/53。")
    story.append(img(figs["dns_msg"]))

    q("画图·中", "画出Alice向Bob发邮件的体系结构，标明SMTP与访问协议位置。")
    ans("见下图。", "UA→本方服务器→SMTP→对方邮箱；Bob侧用POP3/IMAP/Webmail拉信。")
    story.append(img(figs["email_arch"]))

    q("画图·难", "画出SMTP会话主要命令/响应时序（含HELO、MAIL、RCPT、DATA、QUIT）。")
    ans("见下图。", "三阶段；响应含状态码；正文以单独一行“.”结束。")
    story.append(img(figs["smtp_session"]))

    q("画图·中", "画出POP3三阶段，并对照列出IMAP相对POP3的关键改进点。")
    ans("见下图。", "POP3：认证/事务/更新；IMAP：留服务器、多终端、文件夹状态。")
    story.append(img(figs["pop_imap"]))

    # 八、论述
    story.append(P("八、论述题", st["h1"]))
    q("论述·难", "从规模、可靠性、查询模式与缓存论述：为何DNS必须层次分布式？中心化hosts为何失败？")
    ans("见详解要点。",
        "①规模：数十亿映射、万亿级查询，单点hosts无法承载。"
        "②管理：需防重名，分级注册（ICANN/各国/机构）。"
        "③可靠性：分布式避免单点故障；根多套+镜像。"
        "④查询：递归+迭代结合，读多写少、毫秒级。"
        "⑤缓存：缓存A与TLD信息，显著减根负载。"
        "hosts适合极小网络；优先级仍高于DNS仅作本地覆盖。")

    q("论述·难", "结合RD/RA与实际部署，论述DNS解析中递归与迭代如何协同，并说明安全隐患与DNSSEC思路。")
    ans("见详解要点。",
        "①主机对本地多置RD=1做递归；本地对根/TLD/权威常迭代。"
        "②多层递归服务器时可先逐级递归，到顶层再迭代。"
        "③RD/RA组合决定最终是递归还是返回转介。"
        "④脆弱：UDP明文、无认证→篡改/污染/隐私。"
        "⑤DNSSEC：权威私钥签RR，解析公钥验真；失败则拒用。")

    q("论述·中", "论述电子邮件“推/拉”分离设计：SMTP、POP3/IMAP、Webmail各处什么位置？为何必要？")
    ans("见详解要点。",
        "①提交与服务器间投递用SMTP推（TCP/25），要求对端服务器在线收信入邮箱。"
        "②用户读取是拉：POP3下载型、IMAP在线管理型、Webmail用HTTP作UA通道。"
        "③若只用SMTP，离线UA无法被推送；拉协议使收信方可主动、异步取信。"
        "④MIME补足非ASCII；扩展SMTP补认证/安全等不足。")

    q("论述·中", "比较邮件格式RFC5322与MIME，并说明与SMTP“7位ASCII”限制的关系。")
    ans("RFC5322定义基本首部+正文（From/To等）；SMTP传输要求7位ASCII。"
        "MIME扩展体结构与编码，使多媒体/二进制可在ASCII通道上传输。",
        "传输协议与内容格式分层：SMTP似“如何传”，邮件格式似“如何描述”。")

    story.append(hr())
    story.append(P(f"全卷共 {qn[0]} 题。", st["meta"]))
    return story, qn[0]


def build_pdf(path, story):
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=1.7 * cm, rightMargin=1.7 * cm,
        topMargin=1.5 * cm, bottomMargin=1.7 * cm,
        title=os.path.basename(path),
    )
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    print("FIGS...")
    figs = make_figs()
    print("KNOWLEDGE...")
    ks, ni = build_knowledge(figs)
    kp = os.path.join(OUT, "知识清单.pdf")
    build_pdf(kp, ks)
    print("EXAM...")
    es, nq = build_exam(figs)
    ep = os.path.join(OUT, "测试题_含答案.pdf")
    build_pdf(ep, es)
    stats = os.path.join(OUT, "_stats.txt")
    with open(stats, "w", encoding="utf-8") as f:
        f.write(f"ITEMS={ni}\nQUESTIONS={nq}\nK={kp}\nE={ep}\n")
    print("DONE")
    print(f"ITEMS={ni}")
    print(f"QUESTIONS={nq}")
    print(f"K={kp}")
    print(f"E={ep}")


if __name__ == "__main__":
    main()
