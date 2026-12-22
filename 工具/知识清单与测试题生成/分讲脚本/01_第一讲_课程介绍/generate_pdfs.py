# -*- coding: utf-8 -*-
"""第一讲 课程介绍：知识清单 + 测试题(含答案) PDF"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Image, HRFlowable
)

OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\01_第一讲_课程介绍"
FIG_DIR = os.path.join(OUT_DIR, "_figures")
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
pdfmetrics.registerFont(TTFont("MSYH", FONT_PATH, subfontIndex=0))
FONT_NAME = "MSYH"
_mpl_font = font_manager.FontProperties(fname=FONT_PATH)
plt.rcParams["axes.unicode_minus"] = False

# ---------- styles ----------
def styles():
    ss = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "CNTitle", parent=ss["Title"], fontName=FONT_NAME, fontSize=18,
            leading=26, alignment=TA_CENTER, spaceAfter=12, textColor=colors.HexColor("#1a365d")),
        "h1": ParagraphStyle(
            "CNH1", parent=ss["Heading1"], fontName=FONT_NAME, fontSize=14,
            leading=22, spaceBefore=14, spaceAfter=8, textColor=colors.HexColor("#1a365d")),
        "h2": ParagraphStyle(
            "CNH2", parent=ss["Heading2"], fontName=FONT_NAME, fontSize=12,
            leading=18, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#2c5282")),
        "h3": ParagraphStyle(
            "CNH3", parent=ss["Heading3"], fontName=FONT_NAME, fontSize=11,
            leading=16, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#2d3748")),
        "body": ParagraphStyle(
            "CNBody", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=16, alignment=TA_JUSTIFY, spaceAfter=4),
        "item": ParagraphStyle(
            "CNItem", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=15, leftIndent=12, spaceAfter=3),
        "subitem": ParagraphStyle(
            "CNSub", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9.5,
            leading=14, leftIndent=28, spaceAfter=2, textColor=colors.HexColor("#2d3748")),
        "meta": ParagraphStyle(
            "CNMeta", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=13, alignment=TA_CENTER, textColor=colors.HexColor("#4a5568"), spaceAfter=8),
        "q": ParagraphStyle(
            "CNQ", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10.5,
            leading=16, spaceBefore=8, spaceAfter=4),
        "opt": ParagraphStyle(
            "CNOpt", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=14, leftIndent=18, spaceAfter=1),
        "ans": ParagraphStyle(
            "CNAns", parent=ss["Normal"], fontName=FONT_NAME, fontSize=10,
            leading=15, leftIndent=6, spaceBefore=2, spaceAfter=2,
            textColor=colors.HexColor("#276749")),
        "explain": ParagraphStyle(
            "CNExplain", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9.5,
            leading=14, leftIndent=6, spaceAfter=6, textColor=colors.HexColor("#2c5282")),
        "sep": ParagraphStyle(
            "CNSep", parent=ss["Normal"], fontName=FONT_NAME, fontSize=11,
            leading=16, alignment=TA_CENTER, spaceBefore=10, spaceAfter=10,
            textColor=colors.HexColor("#c53030")),
        "rubric": ParagraphStyle(
            "CNRubric", parent=ss["Normal"], fontName=FONT_NAME, fontSize=9,
            leading=13, leftIndent=10, textColor=colors.HexColor("#744210"), spaceAfter=2),
    }


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def hr():
    return HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#cbd5e0"), spaceBefore=4, spaceAfter=8)


def footer_cb(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT_NAME, 8)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(A4[0] / 2, 12 * mm, f"— {doc.page} —")
    canvas.restoreState()


def _save_fig(fig, name, w=6.5, h=3.5):
    path = os.path.join(FIG_DIR, name)
    fig.set_size_inches(w, h)
    fig.tight_layout()
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# ===================== FIGURES =====================
def fig_arpanet_timeline():
    fp = _mpl_font
    fig, ax = plt.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title("ARPANET / 互联网关键时间线", fontproperties=fp, fontsize=13)
    events = [
        (1.0, "1958\nARPA成立"),
        (2.8, "1969\nARPANET\n四节点"),
        (4.6, "1983\n采用TCP/IP"),
        (6.4, "1990\nARPANET退役"),
        (8.4, "1995\n完全商业化"),
    ]
    ax.plot([0.8, 9.2], [3, 3], color="#2c5282", lw=2.5)
    for x, lab in events:
        ax.plot(x, 3, "o", color="#e53e3e", ms=10)
        ax.text(x, 4.2, lab, fontproperties=fp, ha="center", va="bottom", fontsize=8.5,
                color="#1a365d")
        ax.plot([x, x], [3, 3.7], color="#718096", lw=1)
    ax.text(5, 1.2, "创新：分组交换；现代互联网标志：TCP/IP 成为标准",
            fontproperties=fp, ha="center", fontsize=9, color="#2d3748")
    return _save_fig(fig, "timeline.png", 7.0, 3.2)


def fig_internet_vs_internet():
    fp = _mpl_font
    fig, axes = plt.subplots(1, 2)
    for ax, title, items, color in [
        (axes[0], "Internet（因特网）",
         ["专用名词", "全球特定实例", "必须用TCP/IP", "路由器互连", "网络的网络之一"],
         "#ebf8ff"),
        (axes[1], "internet（互连网）",
         ["通用名词", "泛指互连类型", "可用其他协议", "多种网络互连", "一类结构"],
         "#f0fff4"),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis("off")
        ax.set_title(title, fontproperties=fp, fontsize=12)
        for i, t in enumerate(items):
            y = 6.5 - i * 1.1
            ax.add_patch(FancyBboxPatch((1, y - 0.35), 8, 0.8, boxstyle="round,pad=0.05",
                                        facecolor=color, edgecolor="#2c5282", lw=1))
            ax.text(5, y, t, fontproperties=fp, ha="center", va="center", fontsize=10)
    return _save_fig(fig, "internet_vs.png", 7.2, 3.6)


def fig_packet_switch_vs_circuit():
    fp = _mpl_font
    fig, axes = plt.subplots(1, 2)
    # circuit
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("电路交换（电话网思路）", fontproperties=fp, fontsize=11)
    ax.add_patch(Circle((2, 4), 0.6, facecolor="#bee3f8", edgecolor="#2c5282"))
    ax.add_patch(Circle((8, 4), 0.6, facecolor="#bee3f8", edgecolor="#2c5282"))
    ax.text(2, 4, "A", ha="center", va="center", fontproperties=fp)
    ax.text(8, 4, "B", ha="center", va="center", fontproperties=fp)
    ax.annotate("", xy=(7.3, 4), xytext=(2.7, 4),
                arrowprops=dict(arrowstyle="<->", color="#c53030", lw=3))
    ax.text(5, 5.2, "独占端到端电路", fontproperties=fp, ha="center", fontsize=9, color="#c53030")
    ax.text(5, 2.2, "资源预留；空闲时浪费", fontproperties=fp, ha="center", fontsize=9)

    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("分组交换（ARPANET创新）", fontproperties=fp, fontsize=11)
    ax.add_patch(Circle((1.5, 4), 0.55, facecolor="#c6f6d5", edgecolor="#276749"))
    ax.add_patch(Circle((5, 6), 0.55, facecolor="#feebc8", edgecolor="#c05600"))
    ax.add_patch(Circle((5, 2), 0.55, facecolor="#feebc8", edgecolor="#c05600"))
    ax.add_patch(Circle((8.5, 4), 0.55, facecolor="#c6f6d5", edgecolor="#276749"))
    ax.text(1.5, 4, "A", ha="center", va="center", fontproperties=fp)
    ax.text(5, 6, "R1", ha="center", va="center", fontproperties=fp, fontsize=8)
    ax.text(5, 2, "R2", ha="center", va="center", fontproperties=fp, fontsize=8)
    ax.text(8.5, 4, "B", ha="center", va="center", fontproperties=fp)
    for (x1, y1, x2, y2) in [(2.1, 4.3, 4.4, 5.6), (2.1, 3.7, 4.4, 2.4),
                              (5.6, 5.6, 7.9, 4.3), (5.6, 2.4, 7.9, 3.7)]:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.5))
    ax.text(5, 0.8, "报文分片存储转发；共享链路", fontproperties=fp, ha="center", fontsize=9)
    return _save_fig(fig, "packet_vs_circuit.png", 7.5, 3.8)


def fig_threat_taxonomy():
    fp = _mpl_font
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.set_title("课件中的网络安全威胁分类示意", fontproperties=fp, fontsize=13)
    boxes = [
        (1, 5.5, "恶意软件", "病毒：需用户交互\n蠕虫：可自传播"),
        (4.5, 5.5, "拒绝服务", "DoS/DDoS\n淹没资源"),
        (8, 5.5, "账号攻击", "拖库/洗库/撞库"),
        (2.5, 2.2, "后门", "绕过安全控制"),
        (6.5, 2.2, "监听/监控", "棱镜门等"),
    ]
    for x, y, t, d in boxes:
        ax.add_patch(FancyBboxPatch((x, y), 3.2, 2.0, boxstyle="round,pad=0.08",
                                    facecolor="#fff5f5", edgecolor="#c53030", lw=1.2))
        ax.text(x + 1.6, y + 1.45, t, fontproperties=fp, ha="center", fontsize=10, color="#9b2c2c")
        ax.text(x + 1.6, y + 0.55, d, fontproperties=fp, ha="center", fontsize=8, color="#2d3748")
    return _save_fig(fig, "threats.png", 7.0, 3.8)


def fig_isoc_structure():
    fp = _mpl_font
    fig, ax = plt.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("互联网标准化相关组织关系（示意）", fontproperties=fp, fontsize=12)

    def box(x, y, w, h, text, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                    facecolor=fc, edgecolor="#2c5282", lw=1))
        ax.text(x + w / 2, y + h / 2, text, fontproperties=fp, ha="center", va="center", fontsize=9)

    box(3.2, 8.5, 3.6, 1.0, "ISOC 互联网协会", "#ebf8ff")
    box(3.2, 6.8, 3.6, 1.0, "IAB 体系结构委员会", "#e9d8fd")
    box(0.8, 4.5, 3.6, 1.2, "IRTF\n研究报告（不定标准）", "#fefcbf")
    box(5.6, 4.5, 3.6, 1.2, "IETF\n制定协议标准", "#c6f6d5")
    box(0.8, 2.5, 3.6, 1.0, "RG 研究组", "#faf089")
    box(5.6, 2.5, 3.6, 1.0, "WG 工作组", "#9ae6b4")
    for (x1, y1, x2, y2) in [(5, 8.5, 5, 7.8), (5, 6.8, 2.6, 5.7), (5, 6.8, 7.4, 5.7),
                              (2.6, 4.5, 2.6, 3.5), (7.4, 4.5, 7.4, 3.5)]:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.2))
    ax.text(5, 0.8, "另：ISO(OSI)、ITU、IEEE、W3C、WiFi联盟、CCSA等",
            fontproperties=fp, ha="center", fontsize=8.5, color="#4a5568")
    return _save_fig(fig, "isoc.png", 6.8, 4.5)


def fig_china_five_nets():
    fp = _mpl_font
    fig, ax = plt.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis("off")
    ax.set_title("我国五大骨干网络（课件列举）", fontproperties=fp, fontsize=13)
    nets = [
        (1.5, 4.5, "CHINANET\n电信"),
        (5, 5.5, "UNINET\n联通"),
        (8.5, 4.5, "CMNET\n移动"),
        (3, 2.2, "CERNET\n教育网"),
        (7, 2.2, "CSTNET\n科技网"),
    ]
    ax.add_patch(Circle((5, 3.8), 0.7, facecolor="#2b6cb0", edgecolor="#1a365d"))
    ax.text(5, 3.8, "互联\n出口", fontproperties=fp, ha="center", va="center",
            fontsize=8, color="white")
    for x, y, lab in nets:
        ax.add_patch(FancyBboxPatch((x - 1.1, y - 0.55), 2.2, 1.1, boxstyle="round,pad=0.05",
                                    facecolor="#ebf8ff", edgecolor="#2c5282"))
        ax.text(x, y, lab, fontproperties=fp, ha="center", va="center", fontsize=9)
        ax.plot([x, 5], [y - 0.55 if y > 3.8 else y + 0.55, 3.8], color="#a0aec0", lw=1)
    return _save_fig(fig, "five_nets.png", 6.5, 3.8)


# ===================== 知识清单 =====================
KNOWLEDGE_ITEMS = []  # count entries


def add_item(story, s, text, level=0):
    KNOWLEDGE_ITEMS.append(text)
    style = s["item"] if level == 0 else s["subitem"]
    prefix = "• " if level == 0 else "– "
    story.append(P(prefix + text, style))


def build_knowledge():
    s = styles()
    story = []
    story.append(P("计算机网络 · 第一讲 课程介绍 · 知识清单", s["title"]))
    story.append(P("依据课件：第一讲_(1) 课程介绍.pptx（73页）整理 · 供复习使用", s["meta"]))
    hr()

    story.append(P("一、课程概况与要求", s["h1"]))
    story.append(P("1.1 课程目标", s["h2"]))
    for t in [
        "掌握计算机网络基本概念",
        "掌握以TCP/IP为核心的Internet各层协议基本工作原理",
        "掌握计算机网络基本设计方法",
        "通过实验掌握协议基本实现技术",
        "为后续专题学习与研究奠定基础",
    ]:
        add_item(story, s, t)

    story.append(P("1.2 教材与延伸阅读", s["h2"]))
    add_item(story, s, "主教材：《计算机网络：自顶向下方法》第7版（Kurose / Ross，陈鸣译）")
    add_item(story, s, "参考：Tanenbaum《计算机网络》第5版；Peterson《计算机网络：系统方法》第5版")
    add_item(story, s, "深入：《UNIX网络编程》《TCP/IP详解》《UNIX环境高级编程》；GNU libc手册")
    add_item(story, s, "讲义来源：Kurose官方讲义（课程参考第7版）+ 教案社区 + 论文/白皮书等")

    story.append(P("1.3 考核与Lab", s["h2"]))
    add_item(story, s, "平时60%：4次编程Lab，每次15%；期末闭卷40%")
    add_item(story, s, "期末题型：名词解释、辨析与简答、计算与证明；约8–10道大题")
    add_item(story, s, "Lab：必须C/C++；Github Classroom / CLab；以DDL前最后一次提交为准")
    add_item(story, s, "迟交：每超出DDL 1小时扣实际得分1%；勿面向样例编程；Lab0不计分")
    add_item(story, s, "两大原则：绝不人为制造不及格；绝不故意压缩优秀率")

    story.append(P("1.4 AI与学术诚信", s["h2"]))
    add_item(story, s, "严禁抄袭；提供方与抄袭方当次均0分；改名改函数仍属抄袭")
    add_item(story, s, "允许 vibe coding，但须附完整 AI session 记录供查重")
    add_item(story, s, "期望：驾驭AI——懂原理、亲自动手，而非被AI蒙蔽")

    story.append(P("1.5 答疑与课堂", s["h2"]))
    add_item(story, s, "答疑优先级：Piazza > 微信群 > 私信助教；须实名；不回应树洞")
    add_item(story, s, "不点名，但听课勿影响秩序；内容从零讲起，偏浅可考虑实验班")

    story.append(P("二、计算机网络基本认识", s["h1"]))
    story.append(P("2.1 通信网络与计算机网络", s["h2"]))
    add_item(story, s, "网络 = 结点(Node) + 链路(Link)，可抽象为图(Graph)")
    add_item(story, s, "通信网络：经链路在结点间传递内容（烽火、驿站、电报、电话等早已存在）")
    add_item(story, s, "计算机网络结点：PC/服务器/手机、路由器/交换机、智能设备等")
    add_item(story, s, "链路：网线、光纤、无线媒介；传输对象：0/1比特构成的数字信息")
    add_item(story, s, "区别传统网络：服务主体/功能/接口/内容不同；QoS关注丢失率、带宽、时延、稳定性")

    story.append(P("2.2 Internet 与 internet（易混）", s["h2"]))
    add_item(story, s, "Internet（因特网）：专用名词；遵循TCP/IP、路由器互连、覆盖全球的特定互连网")
    add_item(story, s, "internet（互连网）：通用名词；泛指多网络互连；协议不限于TCP/IP")
    add_item(story, s, "共同点：都是“网络的网络”；Internet是该类型的一个具体全球实例")

    story.append(P("2.3 互联网分层生态（课件示意）", s["h2"]))
    for t in ["移动网络", "家庭网络", "企业网/校园网", "地区ISP", "国家或全球ISP", "内容提供商/数据中心网络"]:
        add_item(story, s, t, 1)

    story.append(P("三、发展历史", s["h1"]))
    story.append(P("3.1 阶段脉络", s["h2"]))
    add_item(story, s, "60年代：早期网络；1969 ARPANET诞生（分组交换；UCLA/SRI/UCSB/Utah）")
    add_item(story, s, "70年代：网络互联；80年代：TCP/IP成为标准（1983 ARPANET采用TCP/IP）")
    add_item(story, s, "90年代：WWW，爆炸增长；21世纪：移动互联网、数据中心、AI网络")
    add_item(story, s, "1958 ARPA成立（应对苏联卫星）；1990 ARPANET退役移交NSF；1995完全商业化")

    story.append(P("3.2 标志技术与人物", s["h2"]))
    add_item(story, s, "Paul Baran：分布式架构 + 分组交换（相对电话电路交换）")
    add_item(story, s, "Robert Kahn / Vinton Cerf：TCP/IP（2004图灵奖）")
    add_item(story, s, "Tim Berners-Lee：WWW与浏览器（2016图灵奖）")
    add_item(story, s, "Robert Metcalfe：以太网（2022图灵奖）")
    add_item(story, s, "互联网诞生两种说法：①1969 ARPANET；②1983采用TCP/IP")

    story.append(P("3.3 Web演进与带宽代际（记忆）", s["h2"]))
    add_item(story, s, "Web1.0：浏览器/门户/电商；ISDN ~64Kbps；静态、以下载为主")
    add_item(story, s, "Web2.0：博客/社交/视频；DSL/LAN ~10Mbps；用户产生动态内容")
    add_item(story, s, "移动互联：导航/网购/互联网+；光纤+4G ~100Mbps")
    add_item(story, s, "智能互联：万物互联；5G+一体化；仍以TCP/IP为根基")

    story.append(P("3.4 各国路径与启示", s["h2"]))
    add_item(story, s, "美：ARPANET/NSFNET → TCP/IP+WWW；英NPL、法CYCLADES、苏OGAS/红书等竞争")
    add_item(story, s, "诞生：重大战略需求 + 理论与原型并举 + 政府持续支持")
    add_item(story, s, "壮大：简单实用(TCP/IP) + 科教示范网 + IETF/RFC开放协作 + 试错演进（无事先完整蓝图）")

    story.append(P("3.5 中国互联网要点", s["h2"]))
    add_item(story, s, "1987首封邮件“越过长城，走向世界”；1994全功能接入（64K专线）")
    add_item(story, s, "宽带中国：全面提速→推广普及→优化升级；拨号→双绞线→光纤入户")
    add_item(story, s, "牌照：2009 3G；2013 4G；2019 5G（含广电）")
    add_item(story, s, "五大网：CHINANET/UNINET/CMNET/CERNET/CSTNET")
    add_item(story, s, "规模记忆点：国际出口带宽、4G/5G基站占比、IPv6地址世界第二、.CN域名全球第一等")

    story.append(P("四、当前问题", s["h1"]))
    story.append(P("4.1 四大类问题", s["h2"]))
    for t in ["安全漏洞与隐私泄露", "性能瓶颈", "管理困难", "政策法规与伦理道德"]:
        add_item(story, s, t)

    story.append(P("4.2 安全相关术语", s["h2"]))
    add_item(story, s, "最初设想：相互信任用户 + 透明网络 → 安全性考虑不足")
    add_item(story, s, "网络空间成为第五大战略空间（陆海空天之后）")
    add_item(story, s, "病毒：需用户交互传播；蠕虫：无需明显交互即可自传播扫描漏洞")
    add_item(story, s, "WannaCry：蠕虫传播部分 + 勒索加密部分；利用永恒之蓝(EternalBlue/MS17-010)")
    add_item(story, s, "DoS/DDoS：虚假流量占用资源，合法流量无法使用（如AWS DNS受DDoS影响案例）")
    add_item(story, s, "拖库=盗用户资料；洗库=数据变现；撞库=用泄露账号试其他站点")
    add_item(story, s, "后门：绕过安全控制获取访问；网络监听：监视并截获传输信息（棱镜门）")

    story.append(P("4.3 性能与数据量", s["h2"]))
    add_item(story, s, "尼尔森定律：网络连接速度每年约增50%（低于摩尔定律）")
    add_item(story, s, "安迪-比尔定律：Andy给出的硬件性能被Bill侧软件吃掉")
    add_item(story, s, "海量数据场景：AWS Snowmobile卡车+集装箱一次可传约100PB，说明“卡车有时快于因特网”")

    story.append(P("4.4 网络管理难点", s["h2"]))
    add_item(story, s, "设备数量大、功能复杂、难复现测试")
    add_item(story, s, "Gray Failure（灰失效）：间歇/随机丢包或性能下降，难察觉")
    add_item(story, s, "工具问题：日志海量如大海捞针；信息过底层需人工拼接分析")

    story.append(P("五、当今发展与热点", s["h1"]))
    story.append(P("5.1 未来网络与中国短板", s["h2"]))
    add_item(story, s, "网络仍处初级阶段；性能是永恒追求")
    add_item(story, s, "美：NSF未来网络计划；DARPA Pronto（可编程、5G、自动化验证、闭环等）")
    add_item(story, s, "中：上层应用强、底层通信强，中间网络体系结构相对薄弱")

    story.append(P("5.2 新型场景", s["h2"]))
    for t in [
        "移动互联网：无线不可靠，固定→移动",
        "数据中心网络：大规模、低时延关乎收益",
        "主机/虚拟机容器网络；卫星网络",
        "AI智算网络：通信墙；单DC→跨DC",
    ]:
        add_item(story, s, t)

    story.append(P("5.3 热点技术四象限", s["h2"]))
    add_item(story, s, "新型硬件：可编程交换机（网内计算）、智能网卡卸载、RDMA等；网络从黑盒管道→可卸载计算")
    add_item(story, s, "新型协议：HTTP/2+TLS+TCP → HTTP over QUIC（QUIC over UDP）")
    add_item(story, s, "新型软件：DPDK用户态直接操作网卡；DPU等；内存访问>>网络I/O的旧假设改变")
    add_item(story, s, "网络数据分析：数据平面/控制平面；目标历史可追溯、现状可感知、未来可预测")

    story.append(P("六、标准化与学术", s["h1"]))
    story.append(P("6.1 组织", s["h2"]))
    add_item(story, s, "ISO：OSI七层参考模型；ITU：政府间电信机构")
    add_item(story, s, "ISOC下：IAB；IRTF（研究报告，不定标准）与IETF（实际制定协议标准）")
    add_item(story, s, "IEEE、WiFi联盟、W3C；中国CCSA及多个TC技术委员会")

    story.append(P("6.2 顶会（记忆）", s["h2"]))
    add_item(story, s, "ACM SIGCOMM：网络顶会；USENIX NSDI：网络系统；IEEE INFOCOM：面广量大；ACM MOBICOM：无线")
    add_item(story, s, "2019清华承办SIGCOMM（互联网诞生约50周年）")

    story.append(P("七、关系对比与易混点速查", s["h1"]))
    rows = [
        [P("对比项", s["body"]), P("A", s["body"]), P("B", s["body"])],
        [P("Internet / internet", s["item"]), P("全球TCP/IP特定实例", s["item"]), P("泛指互连网类型", s["item"])],
        [P("病毒 / 蠕虫", s["item"]), P("需用户交互传播", s["item"]), P("可无交互自传播", s["item"])],
        [P("IRTF / IETF", s["item"]), P("研究、出报告", s["item"]), P("工程、定标准", s["item"])],
        [P("电路交换 / 分组交换", s["item"]), P("预留独占电路", s["item"]), P("存储转发共享", s["item"])],
        [P("TCP栈 / QUIC栈", s["item"]), P("HTTP+TLS+TCP+IP", s["item"]), P("HTTP/QUIC+UDP+IP", s["item"])],
        [P("Detected / Gray Failure", s["item"]), P("明显故障如打不开", s["item"]), P("间歇性能降难察觉", s["item"])],
    ]
    t = Table(rows, colWidths=[4.2 * cm, 5.5 * cm, 5.5 * cm])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#edf2f7")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#a0aec0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t)
    for r in rows[1:]:
        KNOWLEDGE_ITEMS.append("对比:" + r[0].text if hasattr(r[0], "text") else "对比项")

    story.append(P("八、记忆要点（考前速记）", s["h1"]))
    for t in [
        "考核：Lab×4=60% + 期末40%；Lab用C/C++；迟交按小时扣1%",
        "ARPANET：1969四节点+分组交换；1983 TCP/IP；1995商业化",
        "Internet≠internet；因特网必须TCP/IP",
        "安全四问题 + 病毒/蠕虫/DoS/拖洗撞库",
        "尼尔森定律50%/年；Snowmobile≈100PB",
        "IETF定标准，IRTF做研究；SIGCOMM是顶会",
        "阅读：教材1.7；Brief History of the Internet",
    ]:
        add_item(story, s, t)

    path = os.path.join(OUT_DIR, "知识清单.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.6 * cm, bottomMargin=1.8 * cm)
    doc.build(story, onFirstPage=footer_cb, onLaterPages=footer_cb)
    return path, len(KNOWLEDGE_ITEMS)


# ===================== 测试题 =====================
def build_exam():
    s = styles()
    story = []
    story.append(P("计算机网络 · 第一讲 课程介绍 · 测试题（含答案）", s["title"]))
    story.append(P("紧扣课件内容 · 简单题与难题均有 · 先题后答案", s["meta"]))
    hr()

    # ---------- 题目部分 ----------
    story.append(P("【试卷部分】", s["h1"]))

    # 单选
    story.append(P("一、单项选择题（每题2分，共10题）", s["h2"]))
    singles = [
        ("本课程平时成绩占比为：", ["A. 40%", "B. 50%", "C. 60%", "D. 70%"]),
        ("主教材是：", [
            "A. Tanenbaum《计算机网络》第5版",
            "B. Kurose/Ross《计算机网络：自顶向下方法》第7版",
            "C. Peterson《计算机网络：系统方法》",
            "D. 《TCP/IP详解》卷1",
        ]),
        ("ARPANET诞生并采用分组交换的年份是：", ["A. 1958", "B. 1969", "C. 1983", "D. 1995"]),
        ("关于 Internet 与 internet，正确的是：", [
            "A. 二者完全同义",
            "B. Internet 是通用名词，internet 是专用名词",
            "C. Internet 特指全球TCP/IP互连网；internet 泛指互连类型",
            "D. internet 必须使用TCP/IP",
        ]),
        ("病毒与蠕虫的关键区别是：", [
            "A. 病毒只能攻击Windows",
            "B. 蠕虫需要用户打开附件才能传播，病毒不需要",
            "C. 病毒通常需用户交互传播；蠕虫可无需明显交互自传播",
            "D. 二者没有任何区别",
        ]),
        ("尼尔森定律描述的是：", [
            "A. CPU性能每18个月翻倍",
            "B. 网络连接速度约每年增长50%",
            "C. 存储价格每两年减半",
            "D. 软件复杂度不变",
        ]),
        ("实际制定互联网协议标准的主要组织是：", ["A. IRTF", "B. IETF", "C. ISOC本身直接定标准", "D. 仅ISO"]),
        ("我国通过64K专线全功能接入互联网大约在：", ["A. 1987", "B. 1994", "C. 2009", "D. 2019"]),
        ("课件中“五大网络”不包括：", ["A. CHINANET", "B. CERNET", "C. Facebook专网", "D. CSTNET"]),
        ("关于Lab迟交规则，正确的是：", [
            "A. 迟交一律0分",
            "B. 每超出DDL 1天扣1%",
            "C. 每超出DDL 1小时扣实际得分1%",
            "D. 迟交不影响成绩",
        ]),
    ]
    for i, (q, opts) in enumerate(singles, 1):
        story.append(P(f"{i}. {q}", s["q"]))
        for o in opts:
            story.append(P(o, s["opt"]))

    # 多选
    story.append(P("二、多项选择题（每题3分，共5题；少选/错选不得分）", s["h2"]))
    multis = [
        ("课程目标包括：", [
            "A. 掌握基本概念与TCP/IP各层原理",
            "B. 掌握基本设计方法",
            "C. 通过实验掌握协议实现技术",
            "D. 只背诵OSI七层名称即可",
        ]),
        ("当前计算机网络主要问题包括：", [
            "A. 安全漏洞与隐私泄露", "B. 性能瓶颈", "C. 管理困难", "D. 政策法规与伦理道德",
        ]),
        ("下列属于课件列举的新型网络场景的有：", [
            "A. 数据中心网络", "B. AI智算网络", "C. 卫星网络", "D. 仅拨号上网家庭",
        ]),
        ("关于AI使用政策，正确的有：", [
            "A. 允许vibe coding但需附完整session记录",
            "B. 抄袭双方当次0分",
            "C. 改变量名就不算抄袭",
            "D. 期望懂原理、亲自动手",
        ]),
        ("下列会议匹配正确的有：", [
            "A. SIGCOMM—网络顶会",
            "B. NSDI—网络系统",
            "C. MOBICOM—无线网络",
            "D. INFOCOM—每年仅收不足10篇",
        ]),
    ]
    for i, (q, opts) in enumerate(multis, 1):
        story.append(P(f"{i}. {q}", s["q"]))
        for o in opts:
            story.append(P(o, s["opt"]))

    # 判断
    story.append(P("三、判断题（每题1分，共8题；正确打√，错误打×）", s["h2"]))
    judges = [
        "本课程期末考试为开卷考试。",
        "Lab作业必须使用C/C++实现。",
        "IRTF负责制定协议标准，IETF只出研究报告。",
        "分组交换是ARPANET相对电话网络的重要创新之一。",
        "Internet与internet在课件中被严格区分。",
        "Gray Failure指网站完全无法访问这类明显故障。",
        "华为在课件中被作为网络设备商案例讨论。",
        "课堂实行严格点名，缺勤直接扣分。",
    ]
    for i, t in enumerate(judges, 1):
        story.append(P(f"{i}. {t}（　）", s["q"]))

    # 填空
    story.append(P("四、填空题（每空1分，共10空）", s["h2"]))
    fills = [
        "网络可抽象为图，由______和______组成。",
        "1983年ARPANET采用______协议族，常被视为现代互联网诞生标志之一。",
        "TCP/IP主要贡献者Robert Kahn与Vinton Cerf于______年获图灵奖。",
        "WannaCry利用名为______（永恒之蓝）的漏洞传播。",
        "答疑优先级：______ > 微信群 > 私信助教。",
        "AWS Snowmobile一次传输数据量可达约______ PB量级。",
        "中国首封电子邮件节点建成于______年，邮件内容含“越过长城，走向世界”。",
        "基于QUIC的传输架构中，QUIC通常运行在______之上。",
    ]
    for i, t in enumerate(fills, 1):
        story.append(P(f"{i}. {t}", s["q"]))

    # 简答
    story.append(P("五、简答题（每题6分，共3题）", s["h2"]))
    shorts = [
        "简述计算机网络与传统通信网络在“传输对象/服务/QoS关注点”上的区别要点。",
        "说明拖库、洗库、撞库三者含义及关系，并给出一条密码使用建议。",
        "用课件观点解释：为何说互联网“没有事先完整蓝图”，其成长依赖什么机制？",
    ]
    for i, t in enumerate(shorts, 1):
        story.append(P(f"{i}. {t}", s["q"]))
        story.append(Spacer(1, 28))

    # 计算
    story.append(P("六、计算题（每题8分，共2题）", s["h2"]))
    story.append(P(
        "1. 按尼尔森定律，网络连接速度每年增长约50%。若某地当前接入速率为100 Mbps，"
        "估算3年后的速率（保留1位小数，单位Mbps），并写出递推公式。", s["q"]))
    story.append(Spacer(1, 20))
    story.append(P(
        "2. 某同学Lab得分原始分为90分，超出DDL共5小时提交。按课件规则计算最终该次Lab计分"
        "（说明扣分基数是“实际得分”）。若另一同学原始80分、迟交20小时，结果如何？", s["q"]))
    story.append(Spacer(1, 20))

    # 画图
    story.append(P("七、画图题（每题10分，共2题）", s["h2"]))
    story.append(P(
        "1. 画出电路交换与分组交换的对比示意图：标注端系统、可能的中间结点/路由器，"
        "并用一句话指出ARPANET采用何种方式及其相对电话网的意义。", s["q"]))
    story.append(Spacer(1, 36))
    story.append(P(
        "2. 根据课件，画出 Internet 标准化相关组织的层次关系示意图"
        "（至少包含 ISOC、IAB、IETF、IRTF，并标注谁定标准/谁做研究）。", s["q"]))
    story.append(Spacer(1, 36))

    # 论述
    story.append(P("八、论述题（每题12分，共2题）", s["h2"]))
    story.append(P(
        "1. 结合课件中“当前问题—当今发展”，论述：为何说计算机网络“仍处于初级阶段”？"
        "请从安全、性能、管理、新型场景与热点技术中至少选三个方面展开，并联系TCP/IP根基说明“演进而非推倒重来”。", s["q"]))
    story.append(P("（答题纸自拟提纲，注意分点）", s["opt"]))
    story.append(Spacer(1, 24))
    story.append(P(
        "2. 从ARPANET到商业互联网，再到中国接入与五大骨干网，论述“战略需求、技术路线、开放协作、商业化”"
        "在互联网成功中的作用，并对比苏联OGAS计划未能落地的启示（可简要）。", s["q"]))
    story.append(Spacer(1, 24))

    story.append(PageBreak())
    story.append(P("【答案与解析部分】", s["h1"]))
    story.append(P("以下为参考答案与详细解析；论述题附评分要点。", s["meta"]))
    hr()

    # 单选答案
    story.append(P("一、单项选择题答案", s["h2"]))
    single_ans = [
        ("C", "课件明确：平时60%（4次Lab×15%），期末40%。"),
        ("B", "主教材为自顶向下方法第7版；其余为参考或延伸。"),
        ("B", "1969年8月ARPANET诞生，四节点并采用分组交换。1958是ARPA成立；1983是TCP/IP；1995商业化。"),
        ("C", "对照课件表格：Internet为专用、全球TCP/IP实例；internet为通用、协议可不同。"),
        ("C", "病毒需某种用户交互传播；蠕虫可独立运行扫描传播。选项B说反。"),
        ("B", "尼尔森定律：连接速度每年约+50%，且低于摩尔定律。"),
        ("B", "IETF实际制定协议标准；IRTF只出研究报告不定标准。"),
        ("B", "1994年64K专线全功能连接；1987是首封邮件节点。"),
        ("C", "五大网：电信CHINANET、联通UNINET、移动CMNET、教育CERNET、科技CSTNET。"),
        ("C", "每超出DDL 1小时，扣除实际得分的1%。"),
    ]
    for i, (a, exp) in enumerate(single_ans, 1):
        story.append(P(f"{i}. 答案：{a}", s["ans"]))
        story.append(P(f"解析：{exp}", s["explain"]))

    # 多选答案
    story.append(P("二、多项选择题答案", s["h2"]))
    multi_ans = [
        ("ABC", "D错误：课程强调原理、设计与实验，非仅背OSI名称。"),
        ("ABCD", "课件“现有互联网存在问题”四条全选。"),
        ("ABC", "D不是课件所列新型场景；移动/DC/卫星/AI等才是。"),
        ("ABD", "C错误：改函数/变量名仍属抄袭。"),
        ("ABC", "D错误：INFOCOM每年300+篇，并非极少。"),
    ]
    for i, (a, exp) in enumerate(multi_ans, 1):
        story.append(P(f"{i}. 答案：{a}", s["ans"]))
        story.append(P(f"解析：{exp}", s["explain"]))

    # 判断答案
    story.append(P("三、判断题答案", s["h2"]))
    judge_ans = [
        ("×", "期末书面考试闭卷。"),
        ("√", "课件：编程语言必须用C/C++。"),
        ("×", "说反了：IRTF研究；IETF定标准。"),
        ("√", "Baran分布式+分组交换；有别于电话电路交换。"),
        ("√", "专用名词 vs 通用名词表格专门对比。"),
        ("×", "明显打不开属Detected Failure；Gray Failure是间歇/隐蔽性能问题。"),
        ("√", "有“网络设备商:华为”专页。"),
        ("×", "课堂不点名。"),
    ]
    for i, (a, exp) in enumerate(judge_ans, 1):
        story.append(P(f"{i}. {a}", s["ans"]))
        story.append(P(f"解析：{exp}", s["explain"]))

    # 填空答案
    story.append(P("四、填空题答案", s["h2"]))
    fill_ans = [
        ("结点(Node)；链路(Link)", "网络=结点+链路，可抽象为图。"),
        ("TCP/IP", "1983采用TCP/IP，现代互联网标志说法之一。"),
        ("2004", "课件人物页：Kahn/Cerf 2004图灵奖。"),
        ("EternalBlue（永恒之蓝）", "WannaCry蠕虫部分利用NSA泄露的EternalBlue；关联MS17-010。"),
        ("Piazza", "Piazza > 微信群 > 私信助教。"),
        ("100", "Snowmobile一次可传输高达100PB。"),
        ("1987", "1987建成首个电子邮件节点。"),
        ("UDP", "课件对比：HTTP over QUIC / QUIC / UDP / IP。"),
    ]
    for i, (a, exp) in enumerate(fill_ans, 1):
        story.append(P(f"{i}. {a}", s["ans"]))
        story.append(P(f"解析：{exp}", s["explain"]))

    # 简答答案
    story.append(P("五、简答题参考答案", s["h2"]))
    story.append(P("1. 参考要点：", s["ans"]))
    story.append(P(
        "传输对象：计算机网络传0/1比特数字信息。服务：主体、功能、接口、内容不同于传统通信网。"
        "QoS：关注丢失率、带宽、时延、稳定性等。结点含主机与路由器/交换机等计算设备，链路含有线无线。",
        s["explain"]))
    story.append(P("2. 参考要点：", s["ans"]))
    story.append(P(
        "拖库：盗走用户资料；洗库：黑产把数据变现；撞库：拿泄露账号密码到其他网站碰运气。"
        "关系：拖库是源头→洗库变现→撞库横向扩散。建议：不同网站使用不同且足够复杂的密码（课件提问导向）。",
        s["explain"]))
    story.append(P("3. 参考要点：", s["ans"]))
    story.append(P(
        "课件启示：没有事先蓝图，也不靠天才灵光一现；依赖简单实用技术路线（TCP/IP）、科教示范网、"
        "IETF/RFC开放协作，以及全世界工程师在实践中不断试错演进。",
        s["explain"]))

    # 计算答案
    story.append(P("六、计算题参考答案", s["h2"]))
    story.append(P("1. 答案：约337.5 Mbps", s["ans"]))
    story.append(P(
        "解析：递推 R(n+1)=R(n)×1.5。R3=100×1.5^3=100×3.375=337.5 Mbps。"
        "考点：尼尔森定律“每年约50%”，注意是乘性增长而非加50Mbps。",
        s["explain"]))
    story.append(P("2. 答案：甲85.5分；乙64分", s["ans"]))
    story.append(P(
        "解析：课件“每超出DDL 1小时，扣除实际得分1%”。最终=原始×(1−0.01×小时数)。"
        "甲：90×(1−0.05)=85.5分；乙：80×(1−0.20)=64分。考点：扣的是比例而非固定分值。",
        s["explain"]))

    # 画图答案 — 真图
    story.append(P("七、画图题参考答案（含作图）", s["h2"]))
    p1 = fig_packet_switch_vs_circuit()
    story.append(P("1. 参考图：电路交换 vs 分组交换", s["ans"]))
    story.append(Image(p1, width=16 * cm, height=8.2 * cm))
    story.append(P(
        "要点：ARPANET创新采用分组交换；报文分片经路由器存储转发、共享链路；"
        "相对电话网电路交换的独占预留，更适应突发数据与资源共享。评分：结构清晰4分，标注正确3分，一句话结论3分。",
        s["explain"]))

    p2 = fig_isoc_structure()
    story.append(P("2. 参考图：标准化组织关系", s["ans"]))
    story.append(Image(p2, width=15 * cm, height=10 * cm))
    story.append(P(
        "要点：ISOC→IAB；下分IRTF（研究、报告、不定标准）与IETF（工程、定标准）；"
        "再下为RG/WG。可补充ISO/ITU/IEEE/W3C/CCSA。评分：层次3分，IETF/IRTF职责4分，整洁完整3分。",
        s["explain"]))

    # 额外嵌入威胁分类图作为论述辅助（画图题已有2题；可在论述解析引用）
    # 论述
    story.append(P("八、论述题评分要点与参考提纲", s["h2"]))
    story.append(P("1. 评分要点（12分）", s["ans"]))
    for line in [
        "【提出观点2分】明确“初级阶段”：问题仍多、需求增长快、技术持续演进。",
        "【安全2–3分】初始信任假设；病毒/蠕虫/DoS/隐私与战略空间。",
        "【性能2–3分】尼尔森定律慢于算力；海量数据（Snowmobile）；移动/DC/AI通信墙。",
        "【管理1–2分】规模、Gray Failure、日志大海捞针。",
        "【发展与TCP/IP根基2分】可编程硬件、QUIC、DPDK、数据分析等是演进增强，Web时代仍以TCP/IP为根基。",
        "【结构与表述1分】分点清楚、联系课件术语。",
    ]:
        story.append(P(line, s["rubric"]))
    story.append(P(
        "参考提纲：问题四类→安全威胁举例→性能与数据量矛盾→管理灰失效→热点技术（硬件/协议/软件/分析）"
        "说明“仍在初级阶段但持续发展”，且多为在IP根基上叠加创新。",
        s["explain"]))

    story.append(P("2. 评分要点（12分）", s["ans"]))
    for line in [
        "【战略需求2分】冷战/国防实验→民用；重大需求驱动（苏联卫星→ARPA）。",
        "【技术路线3分】分组交换+分布式；TCP/IP简单实用；WWW推动爆发。",
        "【开放协作2分】IETF/RFC、科教示范网、全球工程师试错演进。",
        "【商业化2分】1995 NSF退役后完全商业化；Web公司与带宽代际。",
        "【中国线索1–2分】1987邮件、1994接入、五大网与移动牌照演进。",
        "【对比启示1–2分】OGAS/红书超前但未成功落地；对照美路径的持续支持、开放与市场化。",
    ]:
        story.append(P(line, s["rubric"]))

    # 附送时间线小图强化记忆（放在答案区辅助）
    story.append(P("附录图：关键时间线（复习用）", s["h3"]))
    story.append(Image(fig_arpanet_timeline(), width=16 * cm, height=7 * cm))
    story.append(Image(fig_internet_vs_internet(), width=16 * cm, height=8 * cm))
    story.append(Image(fig_threat_taxonomy(), width=16 * cm, height=8.5 * cm))

    # fix calc answer display
    # We'll patch the wrong "81分" by rewriting that paragraph - actually looking at my text:
    # story.append(P("2. 答案：81分；64分", s["ans"]))  -- WRONG
    # I need to fix this. I'll use a replace after writing or fix now before running.
    # Since I'm writing the file in one go, let me correct the content above... 
    # I already wrote "81分" - need to fix in the Write content.
    
    path = os.path.join(OUT_DIR, "测试题_含答案.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4,
                            leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            topMargin=1.6 * cm, bottomMargin=1.8 * cm)
    doc.build(story, onFirstPage=footer_cb, onLaterPages=footer_cb)

    stats = {
        "单选": 10, "多选": 5, "判断": 8, "填空": 8, "简答": 3,
        "计算": 2, "画图": 2, "论述": 2,
    }
    # 填空题我写了8题但有的一题两空：统计按题目数8，空约10
    stats["填空题数"] = 8
    stats["填空空数"] = 10
    stats["总题数"] = 10 + 5 + 8 + 8 + 3 + 2 + 2 + 2
    return path, stats


def main():
    # fix calc ans before build - patch build_exam string
    kpath, kcount = build_knowledge()
    epath, stats = build_exam()
    print("KNOWLEDGE_PDF:", kpath)
    print("KNOWLEDGE_ITEMS:", kcount)
    print("EXAM_PDF:", epath)
    print("STATS:", stats)


if __name__ == "__main__":
    main()
