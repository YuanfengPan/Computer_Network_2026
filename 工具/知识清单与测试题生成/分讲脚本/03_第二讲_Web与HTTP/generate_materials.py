# -*- coding: utf-8 -*-
"""第二讲 Web与HTTP：知识清单 + 测试题(含答案)"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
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

OUT = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\03_第二讲_Web与HTTP"
FIG = os.path.join(OUT, "_figures")
os.makedirs(FIG, exist_ok=True)

FONT = "MSYH"
pdfmetrics.registerFont(TTFont(FONT, r"C:\Windows\Fonts\msyh.ttc", subfontIndex=0))
FP = font_manager.FontProperties(fname=r"C:\Windows\Fonts\msyh.ttc")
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


# ---------- figures ----------
def fig_persist():
    fig, axes = plt.subplots(1, 2)
    for ax, title, steps in [
        (axes[0], "非持久连接(HTTP/1.0缺省)", [
            "TCP握手", "GET /index.html", "响应+关闭",
            "TCP握手", "GET /a.jpg", "响应+关闭",
            "TCP握手", "GET /b.jpg", "响应+关闭"]),
        (axes[1], "持久连接(HTTP/1.1缺省)", [
            "TCP握手(一次)", "GET /index.html", "响应HTML",
            "GET /a.jpg", "响应", "GET /b.jpg", "响应", "可选关闭"]),
    ]:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, len(steps) + 1)
        ax.invert_yaxis()
        ax.axis("off")
        ax.set_title(title, fontproperties=FP, fontsize=10)
        ax.plot([2, 2], [0.5, len(steps) + 0.3], "k-", lw=1)
        ax.plot([8, 8], [0.5, len(steps) + 0.3], "k-", lw=1)
        ax.text(2, 0.25, "客户端", fontproperties=FP, ha="center", fontsize=8)
        ax.text(8, 0.25, "服务器", fontproperties=FP, ha="center", fontsize=8)
        for i, lab in enumerate(steps, 1):
            ax.annotate("", xy=(8, i), xytext=(2, i),
                        arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1))
            ax.text(5, i - 0.22, lab, fontproperties=FP, ha="center", fontsize=7.5)
    return save_fig(fig, "persist.png", 7.0, 3.8)


def fig_req_resp():
    fig, axes = plt.subplots(1, 2)
    data = [
        (axes[0], "HTTP请求报文", "#ebf8ff", [
            ("请求行", "GET /index.html HTTP/1.1"),
            ("首部行", "Host: cs.pku.edu.cn"),
            ("首部行", "Connection: keep-alive"),
            ("空行", "CRLF"),
            ("实体主体", "(GET通常无)")]),
        (axes[1], "HTTP响应报文", "#f0fff4", [
            ("状态行", "HTTP/1.1 200 OK"),
            ("首部行", "Content-Type: text/html"),
            ("首部行", "Content-Length: 1024"),
            ("空行", "CRLF"),
            ("实体主体", "<html>...</html>")]),
    ]
    for ax, title, fc, rows in data:
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.invert_yaxis()
        ax.axis("off")
        ax.set_title(title, fontproperties=FP, fontsize=11)
        for i, (part, ex) in enumerate(rows, 1):
            ax.add_patch(plt.Rectangle((0.4, i - 0.35), 9.2, 0.7,
                                       facecolor=fc, edgecolor="#2c5282", lw=1))
            ax.text(0.8, i, f"{part}: {ex}", fontproperties=FP, va="center", fontsize=8)
    return save_fig(fig, "req_resp.png", 7.2, 3.2)


def fig_proxy():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    ax.set_title("Web代理缓存工作示意", fontproperties=FP, fontsize=11)

    def box(x, y, w, h, text, fc):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=fc, edgecolor="#2d3748", lw=1.1))
        ax.text(x + w / 2, y + h / 2, text, fontproperties=FP, ha="center", va="center", fontsize=8)

    box(0.4, 2.4, 2.3, 1.3, "客户端\n浏览器", "#bee3f8")
    box(4.0, 2.4, 2.5, 1.3, "代理服务器\n(缓存)", "#faf089")
    box(8.4, 2.4, 2.6, 1.3, "原始服务器", "#feb2b2")
    ax.annotate("", xy=(4.0, 3.2), xytext=(2.7, 3.2), arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(3.35, 3.45, "①请求", fontproperties=FP, fontsize=7, ha="center")
    ax.annotate("", xy=(2.7, 2.85), xytext=(4.0, 2.85), arrowprops=dict(arrowstyle="->", color="#38a169"))
    ax.text(3.35, 2.4, "④响应", fontproperties=FP, fontsize=7, ha="center")
    ax.annotate("", xy=(8.4, 3.2), xytext=(6.5, 3.2), arrowprops=dict(arrowstyle="->", color="#c53030"))
    ax.text(7.45, 3.45, "②未命中转发", fontproperties=FP, fontsize=7, ha="center")
    ax.annotate("", xy=(6.5, 2.85), xytext=(8.4, 2.85), arrowprops=dict(arrowstyle="->", color="#c53030"))
    ax.text(7.45, 2.4, "③取回缓存", fontproperties=FP, fontsize=7, ha="center")
    ax.text(6, 1.1, "命中：代理直接返回；未命中：向原始服务器取回后再返回", fontproperties=FP,
            fontsize=8, ha="center")
    ax.text(6, 0.5, "作用：降低时延、减少网络流量", fontproperties=FP, fontsize=8, ha="center")
    return save_fig(fig, "proxy.png", 6.6, 3.4)


def fig_cookie():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.5)
    ax.invert_yaxis()
    ax.axis("off")
    ax.set_title("Cookie维持HTTP会话状态", fontproperties=FP, fontsize=11)
    ax.plot([2, 2], [0.7, 7.8], "k-", lw=1.1)
    ax.plot([8, 8], [0.7, 7.8], "k-", lw=1.1)
    ax.text(2, 0.35, "客户端", fontproperties=FP, ha="center", fontsize=9)
    ax.text(8, 0.35, "服务器+数据库", fontproperties=FP, ha="center", fontsize=9)
    steps = [
        (1.4, "① 常规HTTP请求", True),
        (2.5, "② Set-Cookie: 1678", False),
        (3.6, "③ 浏览器保存cookie文件", True),
        (4.7, "④ 后续请求 Cookie: 1678", True),
        (5.8, "⑤ 服务器查库识别用户并响应", False),
        (6.9, "⑥ 复访仍可携带Cookie", True),
    ]
    for y, lab, l2r in steps:
        if l2r:
            ax.annotate("", xy=(8, y), xytext=(2, y), arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
        else:
            ax.annotate("", xy=(2, y), xytext=(8, y), arrowprops=dict(arrowstyle="->", color="#c05621"))
        ax.text(5, y - 0.25, lab, fontproperties=FP, ha="center", fontsize=8)
    return save_fig(fig, "cookie.png", 6.4, 3.8)


def fig_cond():
    fig, ax = plt.subplots()
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.5)
    ax.invert_yaxis()
    ax.axis("off")
    ax.set_title("询问式缓存更新（条件GET）", fontproperties=FP, fontsize=11)
    ax.plot([2, 2], [0.5, 6], "k-", lw=1)
    ax.plot([8, 8], [0.5, 6], "k-", lw=1)
    ax.text(2, 0.25, "客户端/代理", fontproperties=FP, ha="center", fontsize=8)
    ax.text(8, 0.25, "原始服务器", fontproperties=FP, ha="center", fontsize=8)
    ax.annotate("", xy=(8, 1.3), xytext=(2, 1.3), arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(5, 1.05, "If-Modified-Since: <date>", fontproperties=FP, ha="center", fontsize=7.5)
    ax.annotate("", xy=(2, 2.5), xytext=(8, 2.5), arrowprops=dict(arrowstyle="->", color="#38a169"))
    ax.text(5, 2.25, "未修改 → 304 Not Modified", fontproperties=FP, ha="center", fontsize=7.5)
    ax.annotate("", xy=(8, 3.8), xytext=(2, 3.8), arrowprops=dict(arrowstyle="->", color="#2b6cb0"))
    ax.text(5, 3.55, "If-Modified-Since: <date>", fontproperties=FP, ha="center", fontsize=7.5)
    ax.annotate("", xy=(2, 5.0), xytext=(8, 5.0), arrowprops=dict(arrowstyle="->", color="#c53030"))
    ax.text(5, 4.75, "已修改 → 200 OK + data", fontproperties=FP, ha="center", fontsize=7.5)
    return save_fig(fig, "cond.png", 6.4, 3.3)


def fig_cs_p2p():
    fig, axes = plt.subplots(1, 2)
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("客户/服务器(C/S)", fontproperties=FP, fontsize=10)
    ax.add_patch(plt.Circle((5, 7.5), 1.0, facecolor="#feb2b2", edgecolor="#742a2a"))
    ax.text(5, 7.5, "服务器\n始终在线", fontproperties=FP, ha="center", va="center", fontsize=7)
    for i, x in enumerate([1.8, 5, 8.2]):
        ax.add_patch(plt.Circle((x, 2.5), 0.85, facecolor="#bee3f8", edgecolor="#2a4365"))
        ax.text(x, 2.5, f"客户{i+1}", fontproperties=FP, ha="center", va="center", fontsize=7)
        ax.annotate("", xy=(5, 6.5), xytext=(x, 3.35), arrowprops=dict(arrowstyle="<->", color="#2b6cb0"))
    ax = axes[1]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("对等(P2P)", fontproperties=FP, fontsize=10)
    pts = [(5, 8), (1.8, 3.2), (8.2, 3.2)]
    for i, (x, y) in enumerate(pts):
        ax.add_patch(plt.Circle((x, y), 0.9, facecolor="#c6f6d5", edgecolor="#22543d"))
        ax.text(x, y, f"Peer{i+1}\n客户+服务器", fontproperties=FP, ha="center", va="center", fontsize=6.5)
    for i in range(3):
        for j in range(i + 1, 3):
            ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], color="#38a169", lw=1)
    return save_fig(fig, "cs_p2p.png", 6.8, 3.5)


def make_figs():
    return {
        "persist": fig_persist(),
        "req_resp": fig_req_resp(),
        "proxy": fig_proxy(),
        "cookie": fig_cookie(),
        "cond": fig_cond(),
        "cs_p2p": fig_cs_p2p(),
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
    story.append(P("知识清单：应用层概述、Web与HTTP", st["title"]))
    story.append(P("依据课件：第二讲_应用层-(1)Web与HTTP.pptx（76页）· 字体msyh", st["meta"]))
    story.append(hr())

    story.append(P("一、应用层概述", st["h1"]))
    story.append(P("1.1 定位与期望服务", st["h2"]))
    item("应用层运行在端系统(host)软件中，提供网络服务并屏蔽底层细节。")
    sub("同主机：OS进程间通信；不同主机：经应用层交互（浏览器↔Web服务器）")
    item("典型服务：Web、文件传输、邮件、即时通讯、远程登录、P2P、流媒体、在线游戏等。")
    item("进程经Socket与传输层交互：Socket如“门”，消息出入与排队。")
    item("应用期望：可靠传输、低时延、高吞吐、安全（加密与完整性）。")
    item("TCP：面向连接、可靠有序、流量/拥塞控制；不保证延迟/吞吐/安全。")
    item("UDP：无连接、不可靠；更简单性能更好；适用于可容忍丢包等场景。")
    item("应用层好处：屏蔽TCP/UDP差异与下层设备；封装通信模式；可提供SSL等安全。")

    story.append(P("1.2 实体、命名与协议", st["h2"]))
    item("应用层实体是应用程序；用IP地址+端口号标识（HTTP:80，邮件:25）。")
    item("协议规定：消息类型、语法、语义、处理规则；开放协议(RFC)可互操作，亦有私有协议。")
    item("常见映射：SMTP/Telnet/HTTP/FTP→TCP；流媒体/网络电话→TCP或UDP。")

    story.append(P("1.3 C/S 与 P2P、服务器工作方式", st["h2"]))
    item("C/S：客户主动发起；服务器始终在线、固定IP/端口；请求-响应。")
    item("P2P：对等通信，进程可同时是客户与服务器；易扩展但有管理开销。")
    story.append(img(figs["cs_p2p"]))
    story.append(P("图：C/S与P2P对比", st["tip"]))
    item("C/S四组合：面向连接/无连接 × 循环/并发。")
    item("循环方式：一次只服务一个客户，其余排队。")
    item("面向连接并发：主进程熟知端口监听；为每客户建从属进程与临时(连接)套接字。")
    item("无连接UDP难真正并发：通常仅一服务套接字，多进程共享需额外OS协调。")

    story.append(P("二、Web基本概念", st["h1"]))
    item("WWW=World Wide Web，IP上的Overlay；构成：HTTP客户/服务器、Web对象(URL)、HTTP协议。")
    item("服务器存对象；客户端请求、接收、解释HTML显示；部分对象需插件。")
    item("URL：协议://主机[:端口]/路径文件名。例 http://host:8000/comics.php")
    sub("协议例：http/https/ftp/file/mailto/rtsp/sip")
    item("静态对象：HTML/XML/CSS等；动态对象：CGI、脚本+数据库；超链接指向URL。")
    item("PHP多在服务器端执行；JavaScript多在客户端执行。")
    item("LAMP：Linux + Apache + MySQL + PHP(Perl/Python)。")

    story.append(P("三、HTTP协议", st["h1"]))
    story.append(P("3.1 特征与版本", st["h2"]))
    item("HTTP通常用TCP、默认80；无状态协议（简单，状态一致性负担小）。")
    item("版本：1.0(RFC1945)非持久；1.1(RFC2616)长连接/流水线/缓存优化；HTTPS=HTTP+TLS。")
    item("HTTP/2：二进制、多路复用、头压缩、服务端推送、应用层流量控制。")
    item("HTTP/3：RFC9114；传输层改为UDP+QUIC。")
    item("非持久：每对象建连-传输-关闭，多次慢启动；持久：同TCP多次请求/响应，可pipeline按序响应。")
    story.append(img(figs["persist"]))
    story.append(P("图：含2幅图像时非持久需多次完整TCP过程", st["tip"]))

    story.append(P("3.2 报文格式", st["h2"]))
    item("请求报文：请求行+首部行+实体；请求行=方法+URL+版本；行结束CRLF。")
    item("方法：GET/POST最常用；HEAD/PUT/DELETE/OPTIONS/TRACE/CONNECT。")
    item("GET参数在URL(?a=1&b=2)，长度受限、可缓存；POST参数在主体，几乎不限长、一般不缓存、相对更安全。")
    item("响应报文：状态行+首部+实体；状态行=版本+状态码+短语。")
    item("状态码：1xx通知；2xx成功；3xx重定向；4xx客户错；5xx服务器错。")
    sub("200 OK；301+Location；400；404；505；缓存相关304 Not Modified")
    story.append(img(figs["req_resp"]))

    story.append(P("3.3 缓存与代理", st["h2"]))
    item("浏览器缓存：本机副本；代理缓存：机构/ISP共享副本，降时延减流量。")
    item("代理流程：请求先到代理→命中直接返回；未命中则向原始服务器取回。")
    story.append(img(figs["proxy"]))
    item("性能分析：对象大小×请求速率/接入带宽=利用率；命中率可显著降时延。")
    item("一致性：启发式Last-Modified/Expires；询问式If-Modified-Since→304或200。")
    story.append(img(figs["cond"]))
    item("特殊：no-cache禁止缓存；需授权页面常限制缓存。")

    story.append(P("3.4 Cookie与安全", st["h2"]))
    item("无状态下用Cookie保状态：响应Set-Cookie；后续请求Cookie；浏览器本地保存；服务器库以cookie为键。")
    story.append(img(figs["cookie"]))
    item("Cookie要点：域、路径、内容(名=值约4K)、安全指示；每域客户有数量限制。")
    item("利：减认证与个性化开销；弊：隐私泄露、伪造请求/爬虫风险。")
    item("访问控制：IP限制、.htaccess、HTTP认证(401+WWW-Authenticate / Authorization)。")

    story.append(hr())
    story.append(P(f"共 {n[0]} 条自查条目。阅读建议：教材2.1、2.2。", st["meta"]))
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
    story.append(P("测试题（含答案与详解）：Web与HTTP", st["title"]))
    story.append(P("题型齐全：单选/多选/判断/填空/简答/计算/画图/论述 · 简单+难 · msyh", st["meta"]))
    story.append(hr())

    story.append(P("一、单项选择题", st["h1"]))
    q("单选·易", "HTTP通常使用的传输层协议与默认端口是？")
    opts("A. UDP，53", "B. TCP，80", "C. TCP，25", "D. UDP，80")
    ans("B", "课件：HTTP通常用TCP，缺省80。DNS常用UDP/53，SMTP常用TCP/25。")

    q("单选·易", "关于HTTP正确的是？")
    opts("A. 有状态协议", "B. 无状态协议", "C. 必须用UDP", "D. 默认端口443")
    ans("B", "HTTP无状态；443多为HTTPS。状态可用Cookie在应用层维护。")

    q("单选·中", "HTTP/1.0与HTTP/1.1缺省连接方式分别是？")
    opts("A. 持久；非持久", "B. 非持久；持久", "C. 都持久", "D. 都非持久")
    ans("B", "1.0缺省非持久；1.1缺省持久连接。")

    q("单选·中", "状态码301最接近？")
    opts("A. 成功", "B. 永久重定向，新位置在Location", "C. 找不到文档", "D. 版本不支持")
    ans("B", "200成功；301 Moved Permanently；404 Not Found；505 Version Not Supported。")

    q("单选·难", "HTTP/1.1-pipeline与HTTP/2多路复用？")
    opts("A. 二者都必须严格按序且不可交错",
         "B. pipeline可并发发请求但按序响应；HTTP/2可交错并设优先级",
         "C. HTTP/2禁止应用层流量控制",
         "D. pipeline可乱序响应，HTTP/2不可")
    ans("B", "课件：pipeline要按序响应；HTTP/2允许交错/优先级，并支持应用层流量控制。")

    q("单选·难", "无连接UDP难真正并发的原因？")
    opts("A. UDP不能传大数据", "B. 通常仅一服务套接字，难被多从属进程同时共享",
         "C. UDP无端口", "D. OS禁止UDP多进程")
    ans("B", "课件：无连接UDP只有一个套接字，多进程访问需额外OS协调。")

    story.append(P("二、多项选择题", st["h1"]))
    q("多选·易", "属于应用层典型服务的有？")
    opts("A. Web访问", "B. 电子邮件", "C. IP选路", "D. 流媒体")
    ans("A、B、D", "IP选路属网络层。")

    q("多选·中", "关于GET与POST正确的有？")
    opts("A. GET参数常在URL", "B. POST参数常在实体主体",
         "C. GET一般可缓存，POST一般不可", "D. 密码更宜用GET")
    ans("A、B、C", "敏感信息绝不要用GET；课件对比表明确安全性差异。")

    q("多选·中", "Cookie相关正确的有？")
    opts("A. 可用Set-Cookie下发", "B. 后续请求可带Cookie",
         "C. Cookie使HTTP标准本身变为有状态协议", "D. 由浏览器保存在用户主机")
    ans("A、B、D", "HTTP协议仍无状态；Cookie是应用层状态机制。")

    q("多选·难", "HTTP/2相对早期HTTP的增强包括？")
    opts("A. 二进制分帧", "B. TCP多路复用", "C. 头部压缩", "D. 传输层改为UDP+QUIC")
    ans("A、B、C", "UDP+QUIC属HTTP/3。")

    story.append(P("三、判断题", st["h1"]))
    q("判断·易", "路由器通常需理解HTTP语义才能转发分组。")
    ans("×", "网络核心通常不关心应用层逻辑。")

    q("判断·易", "P2P本质仍用C/S思想，但强调对等，进程可同时是客户与服务器。")
    ans("√", "课件原意如此。")

    q("判断·中", "HTTP/1.0页面含HTML+2幅图且非持久时，可能需三次完整TCP过程。")
    ans("√", "课件例子：三次连接建立/传输/终止。")

    q("判断·中", "条件GET对象未修改时，服务器返回200并附完整实体。")
    ans("×", "应返回304 Not Modified，无需实体；已改才200+data。")

    q("判断·难", "SSL是传输层协议，应用层无法通过库获得加密能力。")
    ans("×", "课件将SSL作应用层技术/库，在TCP之上加密。")

    story.append(P("四、填空题", st["h1"]))
    q("填空·易", "统一资源定位器缩写是____；Web对象靠它定位。")
    ans("URL", "Uniform Resource Locators。")

    q("填空·易", "响应报文开始行又称____；状态码为____位数字。")
    ans("状态行；三", "状态行=版本+状态码+短语。")

    q("填空·中", "LAMP分别是____、____、____、____。")
    ans("Linux；Apache；MySQL；PHP(Perl/Python)", "典型Web服务器软件集合。")

    q("填空·中", "条件GET常用请求头____；副本新鲜时响应____。")
    ans("If-Modified-Since；304 Not Modified", "询问式缓存更新。")

    q("填空·难", "面向连接并发：主进程在____端口监听，用____套接字；为客户建____套接字。")
    ans("熟知(well-known)；服务/监听；临时/连接", "HTTP熟知端口80。")

    story.append(P("五、简答题", st["h1"]))
    q("简答·易", "应用层协议需规定哪些方面？")
    ans("消息类型、语法、语义、处理规则；（开放/私有）",
        "类型如请求/响应；字段与取值；含义；如何发送响应；RFC开放协议可互操作。")

    q("简答·中", "比较浏览器缓存与代理服务器缓存。")
    ans("浏览器缓存在本机服务单用户重复访问；代理在ISP/机构侧可多客户共享，降时延与出口流量。",
        "二者都有一致性问题，可用Expires或If-Modified-Since等。")

    q("简答·难", "为何HTTP无状态“简单但可能效率低”？Cookie如何弥补？")
    ans("无状态无需维护历史，实现简单；但缺上下文可能重复认证/计算。Cookie用Set-Cookie/Cookie在客户端存标识，服务器库记录用户信息，实现会话状态。",
        "同时注意隐私与伪造风险。")

    story.append(P("六、计算题", st["h1"]))
    q("计算·中", "对象1 Mb，请求率15/s，接入15 Mbps，互联网RTT=2s。无缓存时接入利用率？总时延如何构成？")
    ans("利用率≈1；总时延≈RTT(2s)+接入排队/传输(可至分钟级)+机构网(ms级)。",
        "λL=15×10⁶/(15×10⁶)=1，接近饱和。课件：2sec+minutes+msecs。")

    q("计算·难", "上题加命中率40%代理。接入利用率？平均时延？（命中≈10ms；未命中≈2s+10ms）")
    ans("利用率≈0.6；E[T]≈0.6×2.01+0.4×0.01≈1.21s≈1.2s。",
        "未命中比例0.6→接入负载约0.6。命中绕过广域网瓶颈。")

    q("计算·中", "非持久HTTP取1个HTML+3对象，每对象约2RTT（忽略传输），总约多少RTT？")
    ans("约8 RTT", "4对象×2RTT。持久连接可显著减少握手次数。")

    story.append(P("七、画图题（答案附图）", st["h1"]))
    q("画图·中", "画出HTTP请求与响应报文逻辑结构，并各举示例行。")
    ans("见下图。", "请求行=方法+URL+版本；状态行=版本+状态码+短语；均有首部、空行、实体。")
    story.append(img(figs["req_resp"]))

    q("画图·难", "页面含HTML+两图像：分别画出非持久与持久连接时序。")
    ans("见下图。", "非持久每对象完整TCP；持久一次TCP上多次请求/响应。")
    story.append(img(figs["persist"]))

    q("画图·中", "画出Cookie从首次访问到复访的交互（含Set-Cookie/Cookie）。")
    ans("见下图。", "服务器下发唯一cookie；浏览器保存；后续携带；服务器查库。")
    story.append(img(figs["cookie"]))

    q("画图·难", "画出代理缓存命中/未命中路径，并说明对时延与流量影响。")
    ans("见下图。", "命中：客户↔代理；未命中：代理再取原始服务器。整体降时延、减流量。")
    story.append(img(figs["proxy"]))

    story.append(P("八、论述题", st["h1"]))
    q("论述·难", "从连接管理、多路复用、安全、传输层载体论述HTTP 1.0→1.1→HTTPS→2→3演进。")
    ans("见详解要点。",
        "①1.0非持久多次握手/慢启动；1.1持久+pipeline降RTT。"
        "②pipeline仍按序，队头阻塞；HTTP/2二进制多路复用可交错/优先级，头压缩、服务端推送、应用层流控。"
        "③HTTPS=HTTP+TLS加密完整性认证。"
        "④HTTP/3改UDP+QUIC。动机：对象增多、时延与安全需求增强。")

    q("论述·中", "论述Web缓存两类一致性策略及服务器禁止缓存的原因。")
    ans("启发式：Last-Modified/Expires，Expires难定；询问式：If-Modified-Since，未改304已改200。"
        "授权页、no-cache等禁止缓存防泄露/过期副本。",
        "实践常强缓存+协商缓存组合。")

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
    print("DONE")
    print(f"ITEMS={ni}")
    print(f"QUESTIONS={nq}")
    print(f"K={kp}")
    print(f"E={ep}")
    print(f"KS={os.path.getsize(kp)}")
    print(f"ES={os.path.getsize(ep)}")


if __name__ == "__main__":
    main()
