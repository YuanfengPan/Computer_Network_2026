# -*- coding: utf-8 -*-
"""Thick knowledge-checklist PDF helpers (Chinese fonts + figures + tables)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Callable, Iterable, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, Polygon
import matplotlib.patches as mpatches

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, HRFlowable,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

PAGE_W, PAGE_H = A4

C_TITLE = HexColor("#1a365d")
C_H1 = HexColor("#2b6cb0")
C_H2 = HexColor("#2c5282")
C_ACCENT = HexColor("#c05621")
C_LIGHT = HexColor("#ebf8ff")
C_BOX = HexColor("#f7fafc")
C_GREEN = HexColor("#276749")
C_MUTED = HexColor("#718096")
C_SOFT = HexColor("#edf2f7")
C_WARN = HexColor("#fffaf0")

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyh.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
]


def setup_fonts() -> str:
    font_path = None
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            font_path = p
            break
    if not font_path:
        raise SystemExit("No Chinese font found (msyh/simsun)")
    try:
        pdfmetrics.registerFont(TTFont("CN", font_path, subfontIndex=0))
        pdfmetrics.registerFont(TTFont("CNB", font_path, subfontIndex=0))
    except Exception:
        pdfmetrics.registerFont(TTFont("CN", font_path))
        pdfmetrics.registerFont(TTFont("CNB", font_path))
    try:
        font_manager.fontManager.addfont(font_path)
    except Exception:
        pass
    name = Path(font_path).stem
    # Prefer Microsoft YaHei for matplotlib
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimSun", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    return font_path


def make_styles():
    styles = getSampleStyleSheet()
    specs = [
        ("CNCover", dict(fontName="CN", fontSize=18, leading=26, alignment=TA_CENTER, textColor=C_TITLE, spaceAfter=10)),
        ("CNSub", dict(fontName="CN", fontSize=11, leading=16, alignment=TA_CENTER, textColor=C_H2, spaceAfter=6)),
        ("CNH1", dict(fontName="CN", fontSize=13, leading=20, textColor=C_H1, spaceBefore=11, spaceAfter=5)),
        ("CNH2", dict(fontName="CN", fontSize=11.5, leading=17, textColor=C_H2, spaceBefore=7, spaceAfter=3)),
        ("CNH3", dict(fontName="CN", fontSize=10.5, leading=15, textColor=C_ACCENT, spaceBefore=5, spaceAfter=2)),
        ("CNBody", dict(fontName="CN", fontSize=9.5, leading=14.5, alignment=TA_JUSTIFY, spaceAfter=3)),
        ("CNBullet", dict(fontName="CN", fontSize=9.5, leading=14, leftIndent=8, spaceAfter=2)),
        ("CNSmall", dict(fontName="CN", fontSize=8.5, leading=12, textColor=HexColor("#4a5568"), spaceAfter=2)),
        ("CNCaption", dict(fontName="CN", fontSize=8.5, leading=12, textColor=C_MUTED, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6)),
        ("CNMeta", dict(fontName="CN", fontSize=8.5, leading=12, textColor=C_MUTED, alignment=TA_CENTER)),
        ("CNTermName", dict(fontName="CN", fontSize=10, leading=14, textColor=C_TITLE, spaceBefore=4, spaceAfter=1)),
        ("CNCell", dict(fontName="CN", fontSize=8.5, leading=12)),
        ("CNQ", dict(fontName="CN", fontSize=10, leading=15, spaceBefore=7, spaceAfter=3, textColor=black)),
        ("CNOpt", dict(fontName="CN", fontSize=9.5, leading=13, leftIndent=14, spaceAfter=1)),
        ("CNAns", dict(fontName="CN", fontSize=9.5, leading=14, textColor=C_GREEN, spaceBefore=3, spaceAfter=2)),
        ("CNExplain", dict(fontName="CN", fontSize=9, leading=13, textColor=HexColor("#2d3748"), spaceAfter=5, leftIndent=6)),
    ]
    for name, kw in specs:
        styles.add(ParagraphStyle(name=name, **kw))
    return styles


class PdfKit:
    def __init__(self, course: str, lecture_label: str, out_dir: Path):
        setup_fonts()
        self.course = course
        self.lecture_label = lecture_label
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.fig_dir = self.out_dir / "_figs"
        self.fig_dir.mkdir(exist_ok=True)
        self.S = make_styles()

    def escape(self, text: str) -> str:
        t = (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        for tag in ("b", "i", "br/", "br"):
            t = t.replace(f"&lt;{tag}&gt;", f"<{tag}>").replace(f"&lt;/{tag}&gt;", f"</{tag}>")
        t = t.replace("&lt;br/&gt;", "<br/>").replace("\n", "<br/>")
        return t

    def P(self, text: str, style: str = "CNBody"):
        return Paragraph(self.escape(text), self.S[style])

    def bullets(self, items: Iterable[str], style: str = "CNBullet"):
        return [self.P(f"• {it}", style) for it in items]

    def section_box(self, title: str, body_paras: list, bg=C_BOX):
        data = [[self.P(f"<b>{title}</b>", "CNH3")]] + [[p] for p in body_paras]
        t = Table(data, colWidths=[PAGE_W - 4.5 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), bg),
            ("BOX", (0, 0), (-1, -1), 0.5, HexColor("#a0aec0")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        return t

    def term_card(self, name: str, definition: str, why: str = "", vs: str = ""):
        lines = [self.P(f"<b>{name}</b>", "CNTermName"), self.P(f"定义：{definition}", "CNBody")]
        if why:
            lines.append(self.P(f"为何重要 / 如何用：{why}", "CNBody"))
        if vs:
            lines.append(self.P(f"易混区分：{vs}", "CNSmall"))
        data = [[x] for x in lines]
        t = Table(data, colWidths=[PAGE_W - 4.5 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), C_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.6, C_H1),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        return t

    def simple_table(self, headers: Sequence[str], rows: Sequence[Sequence[str]], col_widths=None):
        w = PAGE_W - 4.5 * cm
        n = len(headers)
        if col_widths is None:
            col_widths = [w / n] * n
        data = [[self.P(f"<b>{h}</b>", "CNCell") for h in headers]]
        for row in rows:
            data.append([self.P(str(c), "CNCell") for c in row])
        t = Table(data, colWidths=col_widths)
        style = [
            ("BACKGROUND", (0, 0), (-1, 0), HexColor("#bee3f8")),
            ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#a0aec0")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]
        for i in range(1, len(data)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), C_SOFT))
        t.setStyle(TableStyle(style))
        return t

    def header_footer(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("CN", 8)
        canvas.setFillColor(C_MUTED)
        canvas.drawString(2 * cm, 1.2 * cm, f"{self.course} · {self.lecture_label}")
        canvas.drawRightString(PAGE_W - 2 * cm, 1.2 * cm, f"第 {doc.page} 页")
        canvas.setStrokeColor(HexColor("#cbd5e0"))
        canvas.line(2 * cm, 1.6 * cm, PAGE_W - 2 * cm, 1.6 * cm)
        canvas.restoreState()

    def build(self, path: Path, story: list, title: str = ""):
        doc = SimpleDocTemplate(
            str(path),
            pagesize=A4,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
            topMargin=1.8 * cm,
            bottomMargin=2.0 * cm,
            title=title or path.stem,
        )
        doc.build(story, onFirstPage=self.header_footer, onLaterPages=self.header_footer)

    def img(self, path: str | Path, width: float = 15.8 * cm):
        return Image(str(path), width=width, height=width * 0.52, kind="proportional")

    def cover(self, main: str, sub: str, meta_lines: Sequence[str]):
        story = [
            Spacer(1, 1.6 * cm),
            self.P(self.course, "CNSub"),
            Spacer(1, 0.3 * cm),
            self.P(main, "CNCover"),
            self.P(sub, "CNSub"),
            Spacer(1, 0.45 * cm),
            HRFlowable(width="80%", thickness=1, color=C_H1, spaceBefore=4, spaceAfter=10),
        ]
        for m in meta_lines:
            story.append(self.P(m, "CNMeta"))
        story.append(PageBreak())
        return story

    def save_fig(self, name: str, draw: Callable, figsize=(7.6, 4.3)) -> Path:
        path = self.fig_dir / f"{name}.png"
        fig, ax = plt.subplots(figsize=figsize)
        draw(ax)
        fig.tight_layout()
        fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        return path


# ---------- shared drawing primitives ----------

def box(ax, x, y, w, h, text, fc="#ebf8ff", ec="#2b6cb0", fontsize=9, lw=1.2):
    r = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                       facecolor=fc, edgecolor=ec, linewidth=lw)
    ax.add_patch(r)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            wrap=True, color="#1a202c")


def arrow(ax, x1, y1, x2, y2, color="#4a5568"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.4))


def clear_ax(ax, title=""):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=12, color="#1a365d", pad=8)
