# -*- coding: utf-8 -*-
from pptx import Presentation
import sys

pptx = r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第四讲_网络层(2)协议.pptx"
out = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\13_第四讲_网络层协议\slides_text.txt"
p = Presentation(pptx)
lines = [f"slides={len(p.slides)}"]
for i, s in enumerate(p.slides, 1):
    lines.append(f"\n===== SLIDE {i} =====")
    for sh in s.shapes:
        if hasattr(sh, "text") and sh.text.strip():
            lines.append(sh.text.strip())
        if sh.has_table:
            for row in sh.table.rows:
                lines.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))
with open(out, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(f"Wrote {out}, slides={len(p.slides)}")
