# -*- coding: utf-8 -*-
from pptx import Presentation
from pathlib import Path

PPTX = Path(r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第四讲_网络层(2)协议.pptx")
OUT = Path(__file__).with_name("ppt_extract.txt")
SHARED = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_extracted_texts")
SHARED.mkdir(parents=True, exist_ok=True)
SHARED_OUT = SHARED / "13_第四讲_网络层协议.txt"

prs = Presentation(str(PPTX))
lines = [f"SLIDES={len(prs.slides)}", ""]
for i, slide in enumerate(prs.slides, 1):
    lines.append(f"===== SLIDE {i} =====")
    for shape in slide.shapes:
        if hasattr(shape, "text") and shape.text.strip():
            lines.append(shape.text.strip())
        if shape.has_table:
            for row in shape.table.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                lines.append(" | ".join(cells))
    lines.append("")

text = "\n".join(lines)
OUT.write_text(text, encoding="utf-8")
SHARED_OUT.write_text(text, encoding="utf-8")
print(f"Wrote {OUT}")
print(f"Wrote {SHARED_OUT}")
print(f"slides={len(prs.slides)} chars={len(text)}")
