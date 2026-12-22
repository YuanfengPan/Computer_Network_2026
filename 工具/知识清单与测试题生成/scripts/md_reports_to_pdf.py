# -*- coding: utf-8 -*-
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("CN", r"C:\Windows\Fonts\msyh.ttc", subfontIndex=0))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="T", fontName="CN", fontSize=14, leading=20, spaceAfter=8))
styles.add(ParagraphStyle(name="H", fontName="CN", fontSize=12, leading=18, spaceBefore=10, spaceAfter=4))
styles.add(ParagraphStyle(name="B", fontName="CN", fontSize=9.5, leading=14, spaceAfter=3))

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_评审")
FILES = [
    "质疑报告_剩余课件_20261220.md",
    "审核报告_剩余课件_20261220.md",
]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def convert(md_name: str) -> None:
    md = (ROOT / md_name).read_text(encoding="utf-8")
    story = []
    for line in md.splitlines():
        if line.startswith("# "):
            story.append(Paragraph(esc(line[2:]), styles["T"]))
        elif line.startswith("## "):
            story.append(Paragraph(esc(line[3:]), styles["H"]))
        elif line.startswith("### "):
            story.append(Paragraph(esc(line[4:]), styles["H"]))
        elif line.strip() == "":
            story.append(Spacer(1, 0.12 * cm))
        else:
            story.append(Paragraph(esc(line), styles["B"]))
    out = ROOT / md_name.replace(".md", ".pdf")
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm).build(story)
    print(out, out.stat().st_size)


def main() -> None:
    for name in FILES:
        convert(name)


if __name__ == "__main__":
    main()
