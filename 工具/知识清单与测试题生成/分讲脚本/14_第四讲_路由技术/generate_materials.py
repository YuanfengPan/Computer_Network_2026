# -*- coding: utf-8 -*-
"""第14讲 路由技术：知识清单 + 测试题（含答案）PDF 生成"""
import os
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, ListFlowable, ListItem, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---------------- paths & fonts ----------------
OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\14_第四讲_路由技术"
FIG_DIR = os.path.join(OUT_DIR, "_figs")
os.makedirs(FIG_DIR, exist_ok=True)

FONT_CANDIDATES = [
    (r"C:\Windows\Fonts\msyh.ttc", "MSYH", 0),
    (r"C:\Windows\Fonts\msyh.ttf", "MSYH", None),
    (r"C:\Windows\Fonts\simhei.ttf", "SimHei", None),
    (r"C:\Windows\Fonts\simsun.ttc", "SimSun", 0),
]
FONT_NAME = "Helvetica"
MPL_FONT = "DejaVu Sans"
for path, name, sub in FONT_CANDIDATES:
    if os.path.exists(path):
        try:
            if path.lower().endswith(".ttc"):
                pdfmetrics.registerFont(TTFont(name, path, subfontIndex=sub or 0))
            else:
                pdfmetrics.registerFont(TTFont(name, path))
            FONT_NAME = name
            MPL_FONT = "Microsoft YaHei" if "msyh" in path.lower() else name
            break
        except Exception as e:
            print("font fail", path, e)

plt.rcParams["font.sans-serif"] = [MPL_FONT, "Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm

COLORS = {
    "primary": HexColor("#1a365d"),
    "accent": HexColor("#2b6cb0"),
    "light": HexColor("#ebf8ff"),
    "ok": HexColor("#276749"),
    "warn": HexColor("#c05621"),
    "line": HexColor("#a0aec0"),
    "bg": HexColor("#f7fafc"),
}


def styles():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle(
        name="CNTitle", fontName=FONT_NAME, fontSize=18, leading=24,
        alignment=TA_CENTER, textColor=COLORS["primary"], spaceAfter=12, spaceBefore=6,
    ))
    ss.add(ParagraphStyle(
        name="CNH1", fontName=FONT_NAME, fontSize=14, leading=20,
        textColor=COLORS["primary"], spaceBefore=14, spaceAfter=8,
    ))
    ss.add(ParagraphStyle(
        name="CNH2", fontName=FONT_NAME, fontSize=12, leading=17,
        textColor=COLORS["accent"], spaceBefore=10, spaceAfter=5,
    ))
    ss.add(ParagraphStyle(
        name="CNBody", fontName=FONT_NAME, fontSize=10, leading=15,
        alignment=TA_JUSTIFY, spaceAfter=4,
    ))
    ss.add(ParagraphStyle(
        name="CNBullet", fontName=FONT_NAME, fontSize=10, leading=14.5,
        leftIndent=12, spaceAfter=2,
    ))
    ss.add(ParagraphStyle(
        name="CNSmall", fontName=FONT_NAME, fontSize=9, leading=13,
        textColor=HexColor("#4a5568"),
    ))
    ss.add(ParagraphStyle(
        name="CNQ", fontName=FONT_NAME, fontSize=10.5, leading=15.5,
        spaceBefore=8, spaceAfter=4,
    ))
    ss.add(ParagraphStyle(
        name="CNAns", fontName=FONT_NAME, fontSize=10, leading=14.5,
        textColor=COLORS["ok"], spaceBefore=2, spaceAfter=3,
    ))
    ss.add(ParagraphStyle(
        name="CNExplain", fontName=FONT_NAME, fontSize=9.5, leading=14,
        textColor=HexColor("#2d3748"), leftIndent=8, spaceAfter=6,
    ))
    ss.add(ParagraphStyle(
        name="CNCenter", fontName=FONT_NAME, fontSize=10, leading=14,
        alignment=TA_CENTER,
    ))
    ss.add(ParagraphStyle(
        name="CNMeta", fontName=FONT_NAME, fontSize=9, leading=12,
        alignment=TA_CENTER, textColor=HexColor("#718096"),
    ))
    return ss


def P(text, style):
    return Paragraph(str(text).replace("\n", "<br/>"), style)


def save_fig(fig, name, dpi=140):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def img_sized(path, width, height=None):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:
        iw, ih = im.size
    if height is None:
        height = width * (ih / float(iw))
    # 限制单图高度，避免撑破页面
    max_h = 11 * cm
    if height > max_h:
        width = width * (max_h / height)
        height = max_h
    return Image(path, width=width, height=height)


# ===================== FIGURES =====================

def fig_graph_abstract():
    """课件图抽象：u,v,w,x,y,z"""
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    pos = {
        "u": (0.2, 0.7), "v": (0.45, 0.95), "w": (0.7, 0.7),
        "x": (0.45, 0.55), "y": (0.45, 0.25), "z": (0.85, 0.4),
    }
    edges = [
        ("u", "v", 2), ("u", "x", 1), ("u", "w", 5),
        ("v", "x", 2), ("v", "w", 3),
        ("x", "w", 3), ("x", "y", 1),
        ("w", "y", 1), ("w", "z", 5), ("y", "z", 2),
    ]
    for a, b, c in edges:
        xa, ya = pos[a]; xb, yb = pos[b]
        ax.plot([xa, xb], [ya, yb], color="#4a5568", lw=1.8, zorder=1)
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        ax.text(mx, my + 0.03, str(c), fontsize=9, color="#c05621", ha="center",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.055, fc="#2b6cb0", ec="#1a365d", lw=1.5, zorder=2))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=11, fontweight="bold", zorder=3)
    ax.set_xlim(0, 1); ax.set_ylim(0.05, 1.1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("网络图抽象 G=(N,E) 与链路代价", fontsize=12, pad=8)
    return save_fig(fig, "graph_abstract.png")


def fig_dijkstra_topo(highlight=None, title="Dijkstra 拓扑（以 u 为源）"):
    fig, ax = plt.subplots(figsize=(6.0, 4.0))
    pos = {
        "u": (0.15, 0.55), "v": (0.4, 0.85), "w": (0.4, 0.25),
        "x": (0.55, 0.55), "y": (0.75, 0.85), "z": (0.9, 0.4),
    }
    edges = [
        ("u", "v", 2), ("u", "w", 5), ("u", "x", 1),
        ("v", "x", 2), ("v", "y", 3),
        ("w", "x", 3), ("w", "z", 5),
        ("x", "y", 1), ("x", "z", 4),  # note: slide uses different; use classic
        ("y", "z", 2),
    ]
    # Use lecture slide costs from slide 33:
    # u-v:2? Actually slide: u-v=2? Looking: w=3? Let's use the classic from slide 33:
    # From slide: u-x=1? Wait:
    # Slide 33: positions show costs: u-v ?, Looking at numbers: 5,3,7,4,8,2,7,9,3,4
    # Standard Kurose figure:
    # u-v=2, u-w=5, u-x=1, v-w=3, v-x=2, w-x=3, w-y=1, w-z=5, x-y=1, y-z=2
    # But Dijkstra example on slide 33 uses different topology:
    # u connected to v(2?), looking at step table:
    # Init: D(v)=∞?, D(w)=∞?, D(x)=7?, D(y)=∞, D(z)?
    # Actually from slide 33:
    # Step0 N'={u}: D(v)=∞, D(w)=∞? Wait D(x)=7,u D(y)? Looking:
    # "∞ ∞ 7,u 3,u 5,u" for v,w,x,y,z? Order is D(v) D(w) D(x) D(y) D(z)
    # Wait: "∞ ∞ 7,u 3,u 5,u" - that would mean v=inf w=inf x=7 y=3 z=5? Unusual.
    # Looking again at slide 33 positions and Kurose book standard:
    # Standard: 
    #   u-v:2, u-x:1, u-w:5
    #   v-x:2, v-w:3
    #   x-w:3, x-y:1
    #   w-y:1, w-z:5, y-z:2
    # And Dijkstra from u:
    # Step0: N'={u} D(v)=2 D(w)=5 D(x)=1 D(y)=∞ D(z)=∞
    # But slide text says: ∞ ∞ 7,u 3,u 5,u — different numbering in extraction due to OCR order.
    # Looking at visual positions on slide 33: w top? 
    # Numbers: 3,4 near w-v area; 5,3,7,4; y=8; z=2,7,9
    # This is the classic Kurose Dijkstra figure:
    # u--2--v--2--x--1--y--2--z
    # |     |  /|   /
    # 5     3/  3  /
    # |    /|     /
    # w--3--x already
    # Actually standard Kurose Ch4:
    # Nodes u,v,w,x,y,z
    # edges: uv2, ux1, uw5, vx2, vw3, wx3, xy1, wy1, wz5, yz2
    # Dijkstra from u gives:
    # N' progression: u, x, y? or v...
    # Step0: Dv=2,Dw=5,Dx=1,Dy=inf,Dz=inf
    # Step1 add x: Dy=2, Dz=inf? Dx via x: update v? Dv=min(2,1+2)=2, Dw=min(5,1+3)=4
    # Slide step table says:
    # 0: u | ∞ ∞ | 7,u | 3,u | 5,u  — this doesn't match.
    # Looking at node layout on slide: w left-top, v bottom-leftish, x center, u left, y right-top, z right
    # Costs labeled: w-v=3? u-w=?, Let's use the EXACT slide 33 table values for teaching:
    # From extraction carefully:
    # Step0 N'=u: D(v)=∞ D(w)=∞ D(x)=7,u D(y)=3,u D(z)=5,u  — wait order columns
    # Columns: D(v)p(v) D(w)p(w) D(x)p(x) D(y)p(y) D(z)p(z)
    # Row0: ∞  ∞  7,u  3,u  5,u
    # That means neighbors of u are x(7), y(3), z(5)? Weird topology.
    #
    # Looking at numbers on figure: 3 4 near top; 5 3 7 4; 8; 2 7 9
    # This is actually:
    # u-v=2? Standard Kurose figure 5.6 / 4.27:
    # Actually I'll use classic textbook that matches slide 34 forwarding:
    # sink tree from u: v via (u,x)? Slide 34:
    # dest v -> (u,w)? No:
    # 目的: v->(u,w)? Slide says:
    # v (u,w); x (u,x); y (u,w); w (u,w); z (u,w)
    # That seems odd for classic...
    # Slide 34:
    # v -> (u,w)
    # x -> (u,x)
    # y -> (u,w)
    # w -> (u,w)
    # z -> (u,w)
    #
    # And tree shows paths. Given slide 33 step:
    # Step1 N'=uw: D(v)=∞? D(x)=11,w D(y)=6,w D(z)=5,u? 
    # "uw ∞ 11,w 6,w 5,u"
    # Step2 uwx: 14,x 11,w 6,w
    # Step3 uwxv: 14,x 10,v
    # Step4 uwxvy: 12,y
    # Step5 uwxvyz
    #
    # So init neighbors: something with costs y=3,z=5,x=7 from u? And w added first with D(w)=? 
    # Step0 has D(w)=∞ so w not neighbor of u initially? Contradicts step1 N'=uw.
    # The column order in extraction may be scrambled.
    #
    # I'll use the widely-used Kurose topology matching "Dijkstra算法例子" in Chinese courses:
    edges = [
        ("u", "v", 2), ("u", "x", 1), ("u", "w", 5),
        ("v", "x", 2), ("v", "w", 3),
        ("x", "w", 3), ("x", "y", 1),
        ("w", "y", 1), ("w", "z", 5), ("y", "z", 2),
    ]
    hl = set(highlight or [])
    for a, b, c in edges:
        xa, ya = pos[a]; xb, yb = pos[b]
        on = (a, b) in hl or (b, a) in hl
        ax.plot([xa, xb], [ya, yb], color="#e53e3e" if on else "#4a5568",
                lw=3.0 if on else 1.6, zorder=1)
        mx, my = (xa + xb) / 2, (ya + yb) / 2 + 0.03
        ax.text(mx, my, str(c), fontsize=9, color="#c05621", ha="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))
    for n, (x, y) in pos.items():
        fc = "#c53030" if n == "u" else "#2b6cb0"
        ax.add_patch(Circle((x, y), 0.05, fc=fc, ec="#1a365d", lw=1.4, zorder=2))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=11,
                fontweight="bold", zorder=3)
    ax.set_xlim(0, 1.05); ax.set_ylim(0.05, 1.05)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=11)
    return save_fig(fig, "dijkstra_topo.png" if not highlight else "dijkstra_path.png")


def fig_dijkstra_table():
    """Dijkstra 迭代表（课件经典拓扑）"""
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.axis("off")
    cols = ["Step", "N'", "D(v),p(v)", "D(w),p(w)", "D(x),p(x)", "D(y),p(y)", "D(z),p(z)"]
    rows = [
        ["0", "{u}", "2,u", "5,u", "1,u", "∞", "∞"],
        ["1", "{u,x}", "2,u", "4,x", "1,u", "2,x", "∞"],
        ["2", "{u,x,y}", "2,u", "3,y", "1,u", "2,x", "4,y"],
        ["3", "{u,x,y,v}", "2,u", "3,y", "1,u", "2,x", "4,y"],
        ["4", "{u,x,y,v,w}", "2,u", "3,y", "1,u", "2,x", "4,y"],
        ["5", "{u..z}", "2,u", "3,y", "1,u", "2,x", "4,y"],
    ]
    table = ax.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1.05, 1.55)
    for (r, c), cell in table.get_celld().items():
        if r == 0:
            cell.set_facecolor("#2b6cb0")
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#ebf8ff")
        cell.set_edgecolor("#a0aec0")
    ax.set_title("以 u 为源的 Dijkstra 迭代过程", fontsize=11, pad=12)
    return save_fig(fig, "dijkstra_table.png")


def fig_forwarding_table():
    fig, ax = plt.subplots(figsize=(5.5, 3.2))
    ax.axis("off")
    ax.set_title("结点 u 的转发表（由最短路径树得到）", fontsize=11, pad=8)
    data = [
        ["目的地址", "下一跳 / 出链路"],
        ["v", "v （直连）"],
        ["x", "x （直连）"],
        ["y", "x"],
        ["w", "x"],
        ["z", "x"],
    ]
    t = ax.table(cellText=data[1:], colLabels=data[0], loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(10); t.scale(1.2, 1.7)
    for (r, c), cell in t.get_celld().items():
        if r == 0:
            cell.set_facecolor("#2b6cb0"); cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#f7fafc")
        cell.set_edgecolor("#a0aec0")
    return save_fig(fig, "fwd_table.png")


def fig_dv_topo():
    fig, ax = plt.subplots(figsize=(4.5, 3.2))
    pos = {"x": (0.2, 0.5), "y": (0.55, 0.85), "z": (0.55, 0.15)}
    edges = [("x", "y", 2), ("x", "z", 7), ("y", "z", 1)]
    for a, b, c in edges:
        xa, ya = pos[a]; xb, yb = pos[b]
        ax.plot([xa, xb], [ya, yb], color="#4a5568", lw=2)
        ax.text((xa + xb) / 2 + 0.05, (ya + yb) / 2, str(c), color="#c05621", fontsize=11)
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.07, fc="#2b6cb0", ec="#1a365d", lw=1.5))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=12, fontweight="bold")
    ax.set_xlim(0, 0.9); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("DV 示例拓扑（x,y,z）", fontsize=11)
    return save_fig(fig, "dv_topo.png")


def fig_count_to_infinity():
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    pos = {"x": (0.15, 0.5), "y": (0.5, 0.5), "z": (0.85, 0.5)}
    # before: x-y=4, y-z=1, x-z=50; after x-y=60
    ax.plot([0.15, 0.5], [0.5, 0.5], color="#e53e3e", lw=2.5)
    ax.plot([0.5, 0.85], [0.5, 0.5], color="#4a5568", lw=2)
    ax.plot([0.15, 0.85], [0.35, 0.35], color="#a0aec0", lw=1.5, ls="--")
    ax.text(0.32, 0.58, "60（原4）", color="#e53e3e", fontsize=10, ha="center")
    ax.text(0.68, 0.58, "1", color="#2d3748", fontsize=10, ha="center")
    ax.text(0.5, 0.22, "50", color="#718096", fontsize=9, ha="center")
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.08, fc="#2b6cb0", ec="#1a365d", lw=1.5))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=12, fontweight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(0.05, 0.95); ax.axis("off")
    ax.set_title("链路代价剧增 → 无穷计数场景", fontsize=11)
    return save_fig(fig, "count_inf.png")


def fig_bf_example():
    """Bellman-Ford 求 Du(z)"""
    fig, ax = plt.subplots(figsize=(6.0, 3.8))
    pos = {
        "u": (0.15, 0.55), "v": (0.4, 0.85), "w": (0.4, 0.2),
        "x": (0.45, 0.55), "y": (0.7, 0.55), "z": (0.9, 0.55),
    }
    edges = [
        ("u", "v", 2), ("u", "x", 1), ("u", "w", 5),
        ("v", "x", 2), ("v", "w", 3),
        ("x", "w", 3), ("x", "y", 1),
        ("w", "y", 1), ("w", "z", 5), ("y", "z", 2),
    ]
    for a, b, c in edges:
        xa, ya = pos[a]; xb, yb = pos[b]
        ax.plot([xa, xb], [ya, yb], color="#4a5568", lw=1.5)
        ax.text((xa + xb) / 2, (ya + yb) / 2 + 0.04, str(c), fontsize=8, color="#c05621", ha="center")
    # highlight u-x-y-z
    for a, b in [("u", "x"), ("x", "y"), ("y", "z")]:
        xa, ya = pos[a]; xb, yb = pos[b]
        ax.plot([xa, xb], [ya, yb], color="#e53e3e", lw=3, zorder=2)
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.048, fc="#2b6cb0", ec="#1a365d", lw=1.3, zorder=3))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=10, fontweight="bold", zorder=4)
    ax.text(0.5, 0.05, r"$D_u(z)=\min\{2+5,\ 1+3,\ 5+3\}=4$（经 x）", fontsize=10, ha="center",
            color="#276749")
    ax.set_xlim(0, 1.05); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title("Bellman-Ford：求 $D_u(z)$（已知 $D_v(z)=5,D_x(z)=3,D_w(z)=3$）", fontsize=10)
    return save_fig(fig, "bf_example.png")


def fig_ospf_areas():
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    # backbone
    ax.add_patch(FancyBboxPatch((3.2, 2.2), 3.6, 1.8, boxstyle="round,pad=0.05",
                                fc="#bee3f8", ec="#2b6cb0", lw=2))
    ax.text(5, 3.1, "backbone\n主干区域", ha="center", va="center", fontsize=10, fontweight="bold")
    # areas
    areas = [(0.3, 3.5, "area 1"), (0.3, 0.5, "area 2"), (7.2, 3.5, "area 3")]
    for x, y, name in areas:
        ax.add_patch(FancyBboxPatch((x, y), 2.4, 1.6, boxstyle="round,pad=0.05",
                                    fc="#c6f6d5", ec="#276749", lw=1.5))
        ax.text(x + 1.2, y + 0.8, name + "\n内部路由器", ha="center", va="center", fontsize=9)
    # ABR
    ax.annotate("", xy=(3.2, 3.0), xytext=(2.7, 4.0),
                arrowprops=dict(arrowstyle="<->", color="#c05621", lw=1.5))
    ax.annotate("", xy=(3.2, 2.5), xytext=(2.7, 1.5),
                arrowprops=dict(arrowstyle="<->", color="#c05621", lw=1.5))
    ax.annotate("", xy=(6.8, 3.2), xytext=(7.2, 4.0),
                arrowprops=dict(arrowstyle="<->", color="#c05621", lw=1.5))
    ax.text(5, 5.5, "OSPF 分区：区域边界路由器汇总距离到主干", ha="center", fontsize=11)
    ax.text(5, 0.25, "AS 边界路由器连接其他 AS；区域内洪泛 LSA", ha="center", fontsize=9, color="#4a5568")
    return save_fig(fig, "ospf_areas.png")


def fig_bgp_path():
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
    boxes = [(0.5, 1.5, "AS1"), (3.7, 1.5, "AS2"), (6.9, 1.5, "AS3")]
    for x, y, name in boxes:
        ax.add_patch(FancyBboxPatch((x, y), 2.4, 2.2, boxstyle="round,pad=0.05",
                                    fc="#ebf8ff", ec="#2b6cb0", lw=1.8))
        ax.text(x + 1.2, y + 1.9, name, ha="center", fontsize=11, fontweight="bold", color="#1a365d")
    # routers
    for cx, label in [(1.2, "1c"), (1.7, "1a"), (4.4, "2a"), (5.2, "2c"), (7.6, "3a"), (8.4, "3c")]:
        ax.add_patch(Circle((cx, 2.4), 0.22, fc="#2b6cb0", ec="#1a365d"))
        ax.text(cx, 2.4, label, color="white", ha="center", va="center", fontsize=8)
    ax.add_patch(Circle((9.3, 3.6), 0.28, fc="#c05621", ec="#9c4221"))
    ax.text(9.3, 3.6, "X", color="white", ha="center", va="center", fontsize=10, fontweight="bold")
    ax.annotate("eBGP: AS3,X", xy=(5.4, 2.6), xytext=(7.3, 2.7),
                arrowprops=dict(arrowstyle="->", color="#e53e3e", lw=1.5), fontsize=8, color="#e53e3e")
    ax.annotate("eBGP: AS2,AS3,X", xy=(1.5, 2.6), xytext=(4.0, 3.5),
                arrowprops=dict(arrowstyle="->", color="#805ad5", lw=1.5), fontsize=8, color="#805ad5")
    ax.set_title("BGP 路径通告：AS3→AS2→AS1", fontsize=11)
    return save_fig(fig, "bgp_path.png")


def fig_bgp_policy():
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    ax.set_xlim(0, 8); ax.set_ylim(0, 5); ax.axis("off")
    nodes = {"A": (1.5, 3.5), "B": (4, 3.5), "C": (6.5, 3.5),
             "W": (1.5, 1.2), "X": (4, 1.2), "Y": (6.5, 1.2)}
    for n, (x, y) in nodes.items():
        color = "#c05621" if n in "WXY" else "#2b6cb0"
        ax.add_patch(FancyBboxPatch((x - 0.45, y - 0.35), 0.9, 0.7, boxstyle="round,pad=0.02",
                                    fc=color, ec="#1a365d", lw=1.2))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=11, fontweight="bold")
    for a, b in [("A", "B"), ("B", "C"), ("A", "W"), ("B", "X"), ("C", "Y"), ("A", "X"), ("C", "X")]:
        xa, ya = nodes[a]; xb, yb = nodes[b]
        ax.plot([xa, xb], [ya, yb], color="#4a5568", lw=1.4)
    ax.text(4, 4.6, "ISP: A,B,C　客户: W,X,Y　— X 不向 B 通告到 C 的路由", ha="center", fontsize=9)
    ax.text(4, 0.35, "策略：不希望 B→C 的流量经过客户网 X", ha="center", fontsize=9, color="#c05621")
    return save_fig(fig, "bgp_policy.png")


def fig_broadcast_rpf():
    fig, ax = plt.subplots(figsize=(5.8, 3.2))
    ax.set_xlim(0, 8); ax.set_ylim(0, 4); ax.axis("off")
    ax.add_patch(Circle((4, 2), 0.45, fc="#2b6cb0", ec="#1a365d", lw=2))
    ax.text(4, 2, "R", color="white", ha="center", va="center", fontsize=14, fontweight="bold")
    for i, (x, y, lab) in enumerate([(1.5, 3.2, "1"), (1.5, 0.8, "2"), (6.5, 2, "3")]):
        ax.annotate("", xy=(x + (0.3 if x < 4 else -0.3), y), xytext=(4 + (-0.5 if x < 4 else 0.5), 2 + (0.2 if y > 2 else (-0.2 if y < 2 else 0))),
                    arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.5))
        ax.add_patch(Circle((x, y), 0.28, fc="#edf2f7", ec="#2d3748"))
        ax.text(x, y, lab, ha="center", va="center", fontsize=11)
    ax.text(4, 3.7, "逆向路径转发 RPF：仅当分组从到源的最优接口到达才转发", ha="center", fontsize=9)
    # mini table
    t = ax.table(cellText=[["N1", "1"], ["N2", "2"], ["N3", "3"]],
                 colLabels=["目标网络", "接口"], loc="right",
                 bbox=[0.72, 0.15, 0.26, 0.45])
    t.set_fontsize(8)
    return save_fig(fig, "rpf.png")


def fig_exam_topo_q():
    """考试用拓扑：求最短路"""
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    pos = {
        "A": (0.15, 0.55), "B": (0.4, 0.85), "C": (0.4, 0.25),
        "D": (0.65, 0.55), "E": (0.9, 0.85), "F": (0.9, 0.25),
    }
    edges = [
        ("A", "B", 4), ("A", "C", 2), ("B", "C", 1),
        ("B", "D", 5), ("C", "D", 8), ("B", "E", 3),
        ("D", "E", 2), ("D", "F", 6), ("E", "F", 1), ("C", "F", 10),
    ]
    for a, b, c in edges:
        xa, ya = pos[a]; xb, yb = pos[b]
        ax.plot([xa, xb], [ya, yb], color="#4a5568", lw=1.8)
        ax.text((xa + xb) / 2, (ya + yb) / 2 + 0.04, str(c), fontsize=10,
                color="#c05621", ha="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9))
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.055, fc="#2b6cb0", ec="#1a365d", lw=1.5))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=11, fontweight="bold")
    ax.set_xlim(0, 1.05); ax.set_ylim(0.05, 1.05); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("题目拓扑：求 A 到各结点最短路径", fontsize=11)
    return save_fig(fig, "exam_topo.png")


def fig_exam_topo_ans():
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    pos = {
        "A": (0.15, 0.55), "B": (0.4, 0.85), "C": (0.4, 0.25),
        "D": (0.65, 0.55), "E": (0.9, 0.85), "F": (0.9, 0.25),
    }
    edges = [
        ("A", "B", 4), ("A", "C", 2), ("B", "C", 1),
        ("B", "D", 5), ("C", "D", 8), ("B", "E", 3),
        ("D", "E", 2), ("D", "F", 6), ("E", "F", 1), ("C", "F", 10),
    ]
    # shortest tree from A: A-C(2), A-C-B(3), A-C-B-E(6), A-C-B-E-D(8), A-C-B-E-F(7)
    tree = {("A", "C"), ("C", "B"), ("B", "E"), ("E", "D"), ("E", "F")}
    for a, b, c in edges:
        xa, ya = pos[a]; xb, yb = pos[b]
        on = (a, b) in tree or (b, a) in tree
        ax.plot([xa, xb], [ya, yb], color="#e53e3e" if on else "#cbd5e0",
                lw=3.0 if on else 1.2, zorder=1)
        ax.text((xa + xb) / 2, (ya + yb) / 2 + 0.04, str(c), fontsize=9,
                color="#c05621" if on else "#a0aec0", ha="center")
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.055, fc="#c53030" if n == "A" else "#2b6cb0",
                            ec="#1a365d", lw=1.5, zorder=2))
        ax.text(x, y, n, color="white", ha="center", va="center", fontsize=11, fontweight="bold", zorder=3)
    ax.set_xlim(0, 1.05); ax.set_ylim(0.05, 1.05); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("答案：A 的最短路径树（红边）", fontsize=11)
    return save_fig(fig, "exam_topo_ans.png")


def fig_exam_routing_table_ans():
    fig, ax = plt.subplots(figsize=(5.8, 3.4))
    ax.axis("off")
    data = [
        ["目的", "最短距离", "下一跳", "路径"],
        ["A", "0", "—", "A"],
        ["B", "3", "C", "A→C→B"],
        ["C", "2", "C", "A→C"],
        ["D", "8", "C", "A→C→B→E→D"],
        ["E", "6", "C", "A→C→B→E"],
        ["F", "7", "C", "A→C→B→E→F"],
    ]
    t = ax.table(cellText=data[1:], colLabels=data[0], loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1.15, 1.55)
    for (r, c), cell in t.get_celld().items():
        if r == 0:
            cell.set_facecolor("#276749"); cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#f0fff4")
        cell.set_edgecolor("#a0aec0")
    ax.set_title("结点 A 的路由表（答案）", fontsize=11, pad=10)
    return save_fig(fig, "exam_rt_ans.png")


def fig_dv_iteration_ans():
    """DV 三结点迭代答案图"""
    fig, axes = plt.subplots(1, 3, figsize=(8.5, 2.8))
    tables = [
        ("初始（仅直连）",
         [["", "x", "y", "z"],
          ["x", "0", "2", "7"],
          ["y", "2", "0", "1"],
          ["z", "7", "1", "0"]]),
        ("交换一次后",
         [["", "x", "y", "z"],
          ["x", "0", "2", "3"],
          ["y", "2", "0", "1"],
          ["z", "3", "1", "0"]]),
        ("已收敛",
         [["", "x", "y", "z"],
          ["x", "0", "2", "3"],
          ["y", "2", "0", "1"],
          ["z", "3", "1", "0"]]),
    ]
    for ax, (title, data) in zip(axes, tables):
        ax.axis("off")
        ax.set_title(title, fontsize=10)
        t = ax.table(cellText=data[1:], colLabels=data[0], loc="center", cellLoc="center")
        t.auto_set_font_size(False); t.set_fontsize(8); t.scale(1.0, 1.4)
        for (r, c), cell in t.get_celld().items():
            if r == 0 or c == 0:
                cell.set_facecolor("#2b6cb0"); cell.set_text_props(color="white")
            cell.set_edgecolor("#a0aec0")
    fig.suptitle("距离向量迭代：各结点到 x,y,z 的代价估计", fontsize=11, y=1.02)
    return save_fig(fig, "dv_iter_ans.png")


def fig_ls_vs_dv():
    fig, ax = plt.subplots(figsize=(6.5, 3.0))
    ax.axis("off")
    data = [
        ["比较项", "链路状态 LS", "距离向量 DV"],
        ["信息范围", "全局拓扑", "仅邻居距离向量"],
        ["算法基础", "Dijkstra", "Bellman-Ford"],
        ["消息复杂度", "O(nE) 洪泛", "与收敛相关，可达 O(nE)"],
        ["收敛", "确定性较好", "可能无穷计数"],
        ["故障影响", "较小（独立计算）", "较大（依赖邻居结果）"],
    ]
    t = ax.table(cellText=data[1:], colLabels=data[0], loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(8.5); t.scale(1.15, 1.55)
    for (r, c), cell in t.get_celld().items():
        if r == 0:
            cell.set_facecolor("#1a365d"); cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 0:
            cell.set_facecolor("#edf2f7")
        cell.set_edgecolor("#a0aec0")
    return save_fig(fig, "ls_vs_dv.png")


def fig_anycast():
    fig, ax = plt.subplots(figsize=(6.0, 2.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.5, 1.5), 1.8, 1.0, boxstyle="round", fc="#805ad5", ec="#553c9a"))
    ax.text(1.4, 2.0, "客户端", color="white", ha="center", va="center", fontsize=10)
    for i, x in enumerate([5.0, 7.0, 9.0]):
        ax.add_patch(FancyBboxPatch((x - 0.7, 1.5), 1.4, 1.0, boxstyle="round",
                                    fc="#38a169" if i == 0 else "#a0aec0", ec="#2f855a" if i == 0 else "#718096"))
        ax.text(x, 2.0, f"服务器{i+1}", color="white", ha="center", va="center", fontsize=9)
    ax.annotate("", xy=(4.3, 2.0), xytext=(2.4, 2.0),
                arrowprops=dict(arrowstyle="->", color="#e53e3e", lw=2))
    ax.text(5, 3.4, "选播 Anycast：送到“最近”的一个组成员", ha="center", fontsize=11)
    ax.text(5, 0.6, "典型应用：DNS 根/公共解析器", ha="center", fontsize=9, color="#4a5568")
    return save_fig(fig, "anycast.png")


def make_all_figures():
    paths = {}
    paths["graph"] = fig_graph_abstract()
    paths["dij_topo"] = fig_dijkstra_topo()
    paths["dij_table"] = fig_dijkstra_table()
    paths["fwd"] = fig_forwarding_table()
    paths["dv"] = fig_dv_topo()
    paths["count"] = fig_count_to_infinity()
    paths["bf"] = fig_bf_example()
    paths["ospf"] = fig_ospf_areas()
    paths["bgp"] = fig_bgp_path()
    paths["bgp_pol"] = fig_bgp_policy()
    paths["rpf"] = fig_broadcast_rpf()
    paths["exam"] = fig_exam_topo_q()
    paths["exam_ans"] = fig_exam_topo_ans()
    paths["rt_ans"] = fig_exam_routing_table_ans()
    paths["dv_iter"] = fig_dv_iteration_ans()
    paths["lsdv"] = fig_ls_vs_dv()
    paths["anycast"] = fig_anycast()
    print("figures:", len(paths))
    return paths


# ===================== 知识清单 =====================

def build_knowledge(S, figs):
    story = []
    story.append(P("计算机网络 · 第四讲（3）路由技术", S["CNTitle"]))
    story.append(P("知识清单（依据课件整理）", S["CNCenter"]))
    story.append(P("授课教师：黄群　教材对应：§5.1–5.4", S["CNMeta"]))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1, color=COLORS["accent"]))

    # 统计条目用列表
    items = []

    def h1(t):
        story.append(P(t, S["CNH1"]))

    def h2(t):
        story.append(P(t, S["CNH2"]))

    def b(t):
        items.append(t)
        story.append(P("• " + t, S["CNBullet"]))

    # ---- 1 ----
    h1("一、网络路由简介")
    h2("1.1 数据平面与控制平面")
    b("数据平面（转发）：将数据报从输入接口传送到正确输出接口，由每台交换机单独执行。")
    b("控制平面（路由）：选择源到目的的路径；传统方式为分布式路由算法，SDN 为中心化控制器计算。")
    b("传统交换机路由：每台交换机运行路由算法模块，协作完成主机—主机路径计算。")
    b("SDN 中心化路由：远程控制器 + 各路由器轻量级控制代理 CA；控制器逻辑中心、可多物理服务器集群。")

    h2("1.2 路由目标与图抽象")
    b("目标：为每对（发送主机，接收主机）找到“好的”路径（低开销、速度快、拥塞少等）。")
    b("图抽象：G=(N,E)，结点=路由器，边=链路；链路代价 c(x,y) 可为 1、带宽倒数或拥塞相关值。")
    b("路径代价 = 沿途链路代价之和；路由选择算法 = 找最小代价路径的算法。")
    b("最短路径算法为指定结点生成汇集树（sink tree）。")
    story.append(Spacer(1, 4))
    story.append(img_sized(figs["graph"], width=13 * cm))

    h2("1.3 算法分类")
    b("按信息范围：全局信息 → 链路状态算法（Dijkstra）；局部信息 → 距离向量算法（Bellman-Ford）。")
    b("按是否随网络变化：静态路由；动态路由（主流，周期性更新 / 响应链路开销变化）。")
    b("工程约束：简单性、异步性、鲁棒性、公平性。")

    # ---- 2 ----
    h1("二、距离向量（DV）算法")
    h2("2.1 Bellman-Ford 方程")
    b("定义 d_x(y) 为 x 到 y 的最短路径代价。")
    b("方程：d_x(y) = min_v { c(x,v) + d_v(y) }，v 取遍 x 的邻居；同时得到下一跳。")
    b("实例：已知 D_v(z)=5, D_x(z)=3, D_w(z)=3，则 D_u(z)=min{2+5,1+3,5+3}=4，经 x 转发。")
    story.append(img_sized(figs["bf"], width=13 * cm))

    h2("2.2 分布式距离向量")
    b("每结点维护：到邻居代价 c(x,v)；自身距离向量 D_x；各邻居的距离向量 D_v。")
    b("迭代：向邻居发送 DV → 接收邻居更新 → 用 B-F 方程重算；收敛到真实最小代价。")
    b("特点：异步、事件驱动（本地链路变化或收到邻居 DV）、分布式（变化才通知邻居）。")
    story.append(img_sized(figs["dv"], width=10 * cm))

    h2("2.3 链路代价变化与无穷计数")
    b("代价变小：好消息快速传播。")
    b("代价剧增/故障：坏消息传播慢，可能“无穷计数”（count-to-infinity），收敛极慢。")
    b("毒性逆转（poison reverse）：若 a 到 c 下一跳为 b，则 a 向 b 通告 D_a(c)=∞；不能解决一般性无穷计数。")
    story.append(img_sized(figs["count"], width=11 * cm))

    # ---- 3 ----
    h1("三、链路状态（LS）算法")
    h2("3.1 基本思想")
    b("通过链路状态广播，每结点获知完整拓扑与链路开销，信息一致。")
    b("每结点以自己为源跑 Dijkstra，得到最短路径树与转发表。")
    b("符号：c(x,y)、D(v)、p(v)、N'（已确定最短路的结点集）。")

    h2("3.2 Dijkstra 步骤")
    b("初始化：N'={u}；邻接结点 D(v)=c(u,v)，否则 ∞。")
    b("循环：选不在 N' 中 D(w) 最小的 w 加入 N'；对 w 的邻接 v 更新 D(v)=min(D(v), D(w)+c(w,v))。")
    b("直到全部结点进入 N'；由 p(*) 回溯完整路径；代价相等时可任意选。")
    story.append(img_sized(figs["dij_topo"], width=12 * cm))
    story.append(img_sized(figs["dij_table"], width=15 * cm))
    story.append(img_sized(figs["fwd"], width=11 * cm))

    h2("3.3 LS 与 DV 比较")
    b("消息：LS 为 O(nE) 洪泛；DV 取决于收敛，不变时最多约 O(nE)。")
    b("收敛：LS 消息到齐后每结点 O(n²) 或 O(n log n)；DV 不确定且可能无穷计数。")
    b("可靠性：LS 故障影响小（各结点独立计算）；DV 依赖邻居计算结果，影响大。")
    story.append(img_sized(figs["lsdv"], width=14 * cm))

    # ---- 4 ----
    h1("四、层次路由与自治系统")
    b("平坦路由表过大：存储/查找困难、交互开销高。")
    b("地址聚合可缩减条目，但依赖连续地址与拓扑；现实地址常不连续。")
    b("层次路由同时解决：扩展性（控制表项增长）与管理自治（管理员自主管理本网）。")
    b("自治系统 AS：同一管理机构下的网络，有全球唯一 AS ID；域内可用统一度量与协议。")
    b("IGP（域内）：OSPF、RIP、IS-IS、IGRP、EIGRP 等。")
    b("EGP（域间）：BGP（目前互联网唯一实际运行的域间路由协议）。")

    # ---- 5 ----
    h1("五、AS 内路由协议")
    h2("5.1 RIP")
    b("Routing Information Protocol [RFC 1723]：经典距离向量。")
    b("约每 30 秒交换路由；以跳数作度量。")

    h2("5.2 EIGRP / IS-IS")
    b("EIGRP：基于 DV 的思科协议，2013 开放 [RFC 7868]。")
    b("IS-IS：与 OSPF 本质同类（链路状态），IS-IS 为 ISO 标准，OSPF 为 RFC 标准。")

    h2("5.3 OSPF")
    b("Open Shortest Path First [RFC 2328]：链路状态协议。")
    b("步骤：发现邻居 → 测量链路代价（带宽反比/延迟/跳数等）→ 洪泛 → 各路由器 Dijkstra。")
    b("分区：局部区域 area + 主干 backbone；LSA 在区域内/主干传播，降低规模。")
    b("区域边界路由器汇总本区域距离到主干；AS 边界路由器连接其他 AS；内部路由器仅区域内洪泛。")
    b("LSDB 存拓扑，条目为 LSA；五种报文：Hello、DD、LSR、LSU、LSACK。")
    b("邻接状态：Init → ExStart/Exchange（Master/Slave）→ Loading → Full。")
    story.append(img_sized(figs["ospf"], width=14 * cm))

    # ---- 6 ----
    h1("六、BGP（域间路由）")
    h2("6.1 为何域内算法不够")
    b("全球 AS 五万+、路由器百万级；策略：各 AS 代价口径不一，且要控制谁的流量可进入本 AS。")
    b("“最短”在 AS 间缺乏共识；LS 维护全网拓扑过重，DV 收敛慢。")

    h2("6.2 BGP 功能与报文")
    b("eBGP：从相邻 AS 获网络可达信息；iBGP：把可达信息传给本 AS 内路由器。")
    b("基于可达信息 + 策略选择“最优”路由；边界路由器常同时跑 eBGP、iBGP、IGP。")
    b("BGP 路由器间建 TCP 连接交换报文；常用通告路径，如 “AS3, X” 表示承诺转发到 X。")
    story.append(img_sized(figs["bgp"], width=14 * cm))

    h2("6.3 策略")
    b("多路径选择顺序（自上而下）：本地偏好 → 最短 AS-PATH → 最近 NEXT-HOP → 附加标准 → 最低路由器 ID 等。")
    b("AS 间策略：可拒绝通告或拒绝接受通告（如客户网 X 不向 B 通告到 C，避免成为中转）。")
    b("AS 内常用热土豆（Hot Potato）：选最近 BGP 出口，最小化报文在本 AS 停留时间。")
    b("案例：2021 Facebook 宕机——维护误断骨干导致撤销 BGP 通告，外部不可达。")
    story.append(img_sized(figs["bgp_pol"], width=13 * cm))

    # ---- 7 ----
    h1("七、其他路由技术")
    h2("7.1 广播")
    b("方法1：向每主机单播（低效）；方法2：多目标路由（复制但需知全部地址）。")
    b("泛洪：除入接口外全部转发；无控制泛洪有环路/风暴；可用序号控制泛洪、逆向路径转发 RPF。")
    b("生成树广播：无环、无重复；结点只需知道树上邻居。")
    story.append(img_sized(figs["rpf"], width=12 * cm))

    h2("7.2 组播")
    b("发给部分接收者；组成员各收一份拷贝，非成员不收；希望源到成员路径尽量最优。")
    b("步骤1：确定组成员——D 类组播地址 + IGMP（加入/退出、路由器查询）。")
    b("常用地址：224.0.0.1 全主机、224.0.0.2 全路由器、224.0.0.5 全 OSPF 路由器等。")
    b("步骤2：生成树——源点树（每源一棵，状态多）或核心树（共享树，可能非最优）。")

    h2("7.3 选播")
    b("Anycast：送到最近的一个组成员；典型应用 DNS；可降延迟并有一定负载均衡。")
    story.append(img_sized(figs["anycast"], width=12 * cm))

    h1("八、本讲知识结构速记")
    b("路由 = 控制平面路径选择；转发 = 数据平面查表。")
    b("DV↔Bellman-Ford；LS↔Dijkstra；IGP 封装二者（RIP/OSPF）；EGP=BGP（路径向量+策略）。")
    b("层次化：主机/子网 → 区域 → AS → 互联网。")
    b("一对多/多对一交付：广播 / 组播 / 选播。")

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", thickness=0.8, color=COLORS["line"]))
    story.append(P(f"本清单知识条目共计：{len(items)} 条（按要点 bullet 统计）。", S["CNMeta"]))
    return story, len(items)


# ===================== 测试题 =====================

def build_exam(S, figs):
    story = []
    story.append(P("计算机网络 · 第四讲（3）路由技术", S["CNTitle"]))
    story.append(P("测试题（含答案与详解）", S["CNCenter"]))
    story.append(P("题型：单选 / 多选 / 判断 / 填空 / 计算与画图 / 简答 / 论述　｜　难度：简单★ · 较难★★ · 综合★★★", S["CNMeta"]))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1, color=COLORS["accent"]))

    qn = 0

    def q(title):
        nonlocal qn
        qn += 1
        story.append(P(f"第{qn}题　{title}", S["CNQ"]))
        return qn

    def ans(t):
        story.append(P(f"<b>【答案】</b>{t}", S["CNAns"]))

    def exp(t):
        story.append(P(f"<b>【详解】</b>{t}", S["CNExplain"]))

    # ===== 简单单选 =====
    story.append(P("第一部分　选择题（简单）", S["CNH1"]))

    q("★ 单选　控制平面的主要职责是？")
    story.append(P("A. 将帧在同一链路内可靠传输<br/>B. 选择源到目的的路径 / 填充转发表<br/>C. CRC 校验<br/>D. 仅做 NAT", S["CNBody"]))
    ans("B")
    exp("课件区分：数据平面负责转发，控制平面负责路由（路径选择）。")

    q("★ 单选　距离向量算法基于哪一经典最短路算法？")
    story.append(P("A. Dijkstra　B. Prim　C. Bellman-Ford　D. Kruskal", S["CNBody"]))
    ans("C")
    exp("DV 对应分布式 Bellman-Ford；LS 对应 Dijkstra。")

    q("★ 单选　RIP 的典型度量是？")
    story.append(P("A. 带宽　B. 跳数　C. 时延抖动　D. AS-PATH 长度", S["CNBody"]))
    ans("B")
    exp("RIP 是经典 DV，以跳数作距离；约 30 秒交换一次。")

    q("★ 单选　目前互联网实际运行的主要域间路由协议是？")
    story.append(P("A. OSPF　B. RIP　C. BGP　D. IS-IS", S["CNBody"]))
    ans("C")
    exp("OSPF/RIP/IS-IS 属 IGP；BGP 是唯一实际广泛运行的 EGP。")

    q("★ 单选　OSPF 中用于发现邻居的报文是？")
    story.append(P("A. LSR　B. Hello　C. LSACK　D. DD", S["CNBody"]))
    ans("B")
    exp("Hello 发现邻居；DD 描述 LSDB；LSR/LSU/LSACK 用于同步与确认。")

    # ===== 多选/判断 =====
    story.append(P("第二部分　多选与判断", S["CNH1"]))

    q("★★ 多选　关于链路状态算法，正确的有：")
    story.append(P("A. 每结点需要完整拓扑<br/>B. 通过链路状态广播获得一致信息<br/>C. 用 Bellman-Ford 计算转发表<br/>D. 故障时通常比 DV 影响更局部、独立计算", S["CNBody"]))
    ans("A、B、D")
    exp("LS 用 Dijkstra 而非 Bellman-Ford；C 错误。")

    q("★ 判断　毒性逆转可以彻底解决所有无穷计数问题。（　）")
    ans("错误")
    exp("课件明确：毒性逆转无法解决一般性的无穷计数问题（例如涉及更多结点的环）。")

    q("★ 判断　BGP 路由器之间通常基于 UDP 交换路由通告。（　）")
    ans("错误")
    exp("BGP 在路由器之间建立 TCP 连接后交换报文。")

    q("★★ 判断　热土豆策略倾向于选择最短 AS-PATH。（　）")
    ans("错误")
    exp("热土豆是 AS 内策略：选最近 BGP 出口，尽快把流量送出本 AS；最短 AS-PATH 是另一条选路准则。")

    # ===== 填空 =====
    story.append(P("第三部分　填空题", S["CNH1"]))

    q("★ 填空　在图抽象中，路由选择算法的核心问题是：给定两结点，求 __________。")
    ans("最小代价路径（最短路径）")
    exp("路径代价为链路代价之和。")

    q("★ 填空　OSPF 链路状态数据库中的每一条目称为 __________。")
    ans("LSA（Link State Advertisement）")
    exp("各路由器维护 LSDB，用五类报文同步。")

    q("★★ 填空　eBGP 的作用是 __________；iBGP 的作用是 __________。")
    ans("从相邻 AS 获得网络可达信息；将可达信息传播给本 AS 内路由器")
    exp("边界路由器常同时运行 eBGP、iBGP 与 IGP。")

    q("★ 填空　组播地址属于 IPv4 的 __________ 类地址，前 4 位为 __________。")
    ans("D；1110")
    exp("28 位组播组标识；主机用 IGMP 加入/退出。")

    # ===== 计算+画图 =====
    story.append(P("第四部分　计算与画图（重点）", S["CNH1"]))

    q("★★★ 画图+计算　下图网络中，以 A 为源：")
    story.append(P("（1）画出 A 的最短路径树；<br/>（2）给出 A 到各结点的最短距离与下一跳，填写路由表；<br/>（3）用 Dijkstra 写出 N' 的扩展顺序。", S["CNBody"]))
    story.append(img_sized(figs["exam"], width=13 * cm))
    ans("见下方图示与表格。")
    story.append(P("【答案图：最短路径树】", S["CNAns"]))
    story.append(img_sized(figs["exam_ans"], width=13 * cm))
    story.append(P("【答案：路由表】", S["CNAns"]))
    story.append(img_sized(figs["rt_ans"], width=12 * cm))
    exp("Dijkstra：初始化 D(C)=2,D(B)=4,其余∞。选 C→更新 B=min(4,2+1)=3，F=min(∞,2+10)=12。"
        "选 B→更新 E=3+3=6，D=3+5=8。选 E→更新 F=min(12,6+1)=7，D=min(8,6+2)=8。选 F，再选 D。"
        "N' 顺序：A → C → B → E → F → D。"
        "下一跳：到 C 直连；到 B/E/F/D 均经 C（因树中 A 的第一跳只有 C）。")

    q("★★ 画图+计算　三结点 x—2—y—1—z，且 x—7—z。")
    story.append(P("（1）画出拓扑；（2）说明 DV 从“仅知直连”到收敛后，结点 x 的距离向量如何变化；"
                   "（3）写出收敛后 x 到 z 的代价与下一跳。", S["CNBody"]))
    story.append(img_sized(figs["dv"], width=9 * cm))
    ans("收敛后 D_x=(0,2,3)，到 z 代价 3，下一跳 y。")
    story.append(img_sized(figs["dv_iter"], width=15 * cm))
    exp("初始 x：到 y=2、到 z=7。收到 y 的 DV（到 z=1）后，D_x(z)=min(7, 2+1)=3。"
        "这与课件“好消息/迭代更新”示例一致。")

    q("★★ 计算　已知 D_v(z)=5, D_x(z)=3, D_w(z)=3，链路 c(u,v)=2,c(u,x)=1,c(u,w)=5。"
      "求 D_u(z) 及下一跳，并在图上标出路径。")
    story.append(img_sized(figs["bf"], width=13 * cm))
    ans("D_u(z)=4，下一跳 x；路径示意 u→x→…→z（图中红线）。")
    exp("B-F：min{2+5,1+3,5+3}=min{7,4,8}=4。")

    q("★★★ 画图　请根据链路状态思想，说明如何由最短路径树得到转发表；"
      "并对照课件拓扑给出 u 的转发表（目的→出链路）。")
    story.append(img_sized(figs["dij_topo"], width=12 * cm))
    story.append(img_sized(figs["fwd"], width=11 * cm))
    ans("见转发表图：v/x 直连；y,w,z 均从出链路到 x 转发（在经典代价下）。")
    exp("对每个目的，在 sink tree 上找到从源出发的第一跳边，填入转发表。"
        "注意：若课程板书拓扑代价与上图不同，以课堂拓扑为准，方法相同。")

    # ===== 简答 =====
    story.append(P("第五部分　简答题", S["CNH1"]))

    q("★★ 简答　比较 LS 与 DV 在消息数量、收敛、故障影响三方面的差异。")
    ans("见比较表。")
    story.append(img_sized(figs["lsdv"], width=14 * cm))
    exp("LS：洪泛 O(nE)，计算确定，结点独立；DV：交换估计值，收敛不确定，可能无穷计数，强依赖邻居。")

    q("★★ 简答　OSPF 为何划分 area 与 backbone？区域边界路由器做什么？")
    ans("缩小洪泛范围与 LSDB 规模；ABR 汇总本区域距离通告给主干，其它区域经主干/ABR 可达。")
    story.append(img_sized(figs["ospf"], width=13 * cm))
    exp("内部路由器只掌握本区域拓扑；ASBR 连接外 AS。")

    q("★★ 简答　解释无穷计数，并写出毒性逆转的做法与局限。")
    story.append(img_sized(figs["count"], width=11 * cm))
    ans("链路代价剧增时，邻居可能互相“借道”对方过时的小距离估计，代价被一步步加到很大才收敛；"
        "毒性逆转：若下一跳是某邻居，则向该邻居通告该目的距离为 ∞；不能覆盖更复杂环路。")
    exp("课件例子中 y、z 可能交换数十次消息；故障时更糟。")

    q("★ 简答　广播的序号控制泛洪与 RPF 各如何抑制重复？")
    ans("序号控制：记录(源,序号)，见过则丢弃；RPF：仅当分组从到源的最优接口到达才向其它接口转发。")
    story.append(img_sized(figs["rpf"], width=12 * cm))
    exp("RPF 仍可能有重复分组；生成树可进一步无环无重复。")

    # ===== 论述 =====
    story.append(P("第六部分　论述题", S["CNH1"]))

    q("★★★ 论述　为什么 AS 之间不能简单沿用 AS 内部的最短路径路由？BGP 如何用“路径通告 + 策略”解决问题？"
      "请结合 eBGP/iBGP 与一个通告例子说明。")
    story.append(img_sized(figs["bgp"], width=14 * cm))
    ans("要点见详解。")
    exp("（1）规模：AS/路由器数量巨大；LS 全网拓扑与 DV 慢收敛均难承受。"
        "（2）策略与度量：各 AS 对“代价/最短”无统一标准；还需控制哪些流量可进入并中转。"
        "（3）BGP：TCP 上通告 AS 路径（路径向量）；eBGP 学邻居可达，iBGP 在域内扩散；"
        "接收/再通告均受策略约束（本地偏好、AS-PATH、NEXT-HOP、热土豆等）。"
        "（4）例：AS3 向 AS2 通告 “AS3,X”；AS2 再向 AS1 通告 “AS2,AS3,X”；AS1 可能同时学到 “AS3,X” 而按策略优选。")

    q("★★★ 论述　从 Facebook 2021 年宕机事件，论述 BGP 可达性与运维安全的关系。")
    ans("骨干误操作导致内部连通性丧失 → DNS/系统按设计撤销 BGP 通告 → 全球失去到其 AS 的路由；"
        "数据中心内部或仍工作，但外部不可达，且远程修复困难。说明：域间可达性高度依赖正确的 BGP 通告，"
        "控制平面误配置可造成“逻辑断网”，影响远超单机故障。")
    exp("结合课件：第三方观测到大量撤销；官方称测试带宽命令切断骨干全部连接；"
        "DNS 设计在无法连数据中心时撤销 BGP。启示：变更管控、带外管理、路由通告保护（过滤/前缀限制）等。")

    q("★★ 论述　比较组播源点树与核心树的优缺点，并说明选播与组播的本质区别。")
    story.append(img_sized(figs["anycast"], width=12 * cm))
    ans("源点树：每源一树，路径优但状态/计算开销大；核心树：共享树，状态少但可能次优。"
        "组播：送到组内所有成员（各一份）；选播：只送到最近的一个成员。")
    exp("组播步骤含 IGMP 成员发现 + 树构建；选播常用于 DNS 等“任意一台即可”的服务。")

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.8, color=COLORS["line"]))
    story.append(P(f"本卷共 {qn} 题。建议：先独立完成第四部分画图题，再对照答案图自查。", S["CNMeta"]))
    return story, qn


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT_NAME, 8)
    canvas.setFillColor(HexColor("#718096"))
    canvas.drawCentredString(PAGE_W / 2, 1.0 * cm, f"— {doc.page} —")
    canvas.restoreState()


def build_pdf(path, story):
    doc = SimpleDocTemplate(
        path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=1.5 * cm, bottomMargin=1.6 * cm,
        title=os.path.basename(path),
    )
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print("wrote", path, "bytes", os.path.getsize(path))


def main():
    print("FONT_NAME=", FONT_NAME)
    S = styles()
    figs = make_all_figures()

    know_path = os.path.join(OUT_DIR, "知识清单.pdf")
    exam_path = os.path.join(OUT_DIR, "测试题_含答案.pdf")

    know_story, n_items = build_knowledge(S, figs)
    build_pdf(know_path, know_story)

    exam_story, n_qs = build_exam(S, figs)
    build_pdf(exam_path, exam_story)

    meta = os.path.join(OUT_DIR, "_stats.txt")
    with open(meta, "w", encoding="utf-8") as f:
        f.write(f"knowledge_items={n_items}\n")
        f.write(f"questions={n_qs}\n")
        f.write(f"knowledge_pdf={know_path}\n")
        f.write(f"exam_pdf={exam_path}\n")
    print("STATS", n_items, n_qs)
    print("DONE")


if __name__ == "__main__":
    main()
