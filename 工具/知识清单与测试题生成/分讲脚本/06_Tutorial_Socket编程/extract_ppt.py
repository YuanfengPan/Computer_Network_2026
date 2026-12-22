# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
import os

PPT = r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\Turorial_1(a)_Socket编程.pptx"
OUT = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\06_Tutorial_Socket编程\ppt_extract.txt"

def shape_text(shape):
    lines = []
    if shape.has_text_frame:
        t = shape.text_frame.text.strip()
        if t:
            lines.append(t)
    if shape.has_table:
        for row in shape.table.rows:
            cells = [c.text.strip().replace("\n", " ") for c in row.cells]
            lines.append(" | ".join(cells))
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for s in shape.shapes:
            lines.extend(shape_text(s))
    return lines

p = Presentation(PPT)
out = []
out.append(f"slides: {len(p.slides)}")
out.append(f"slide_width: {p.slide_width}")
out.append(f"slide_height: {p.slide_height}")
for i, s in enumerate(p.slides, 1):
    out.append(f"\n{'='*60}\nSLIDE {i}\n{'='*60}")
    notes = ""
    if s.has_notes_slide and s.notes_slide.notes_text_frame:
        notes = s.notes_slide.notes_text_frame.text.strip()
    for sh in s.shapes:
        for line in shape_text(sh):
            out.append(line)
    if notes:
        out.append(f"[NOTES]\n{notes}")

text = "\n".join(out)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(text)
print(f"Wrote {OUT}")
print(f"Slides: {len(p.slides)}, chars: {len(text)}")

