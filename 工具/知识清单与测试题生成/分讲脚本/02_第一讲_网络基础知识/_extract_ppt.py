# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
import os

ppt_path = r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第一讲_(2) 网络基础知识.pptx"
out_dir = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\02_第一讲_网络基础知识"
os.makedirs(out_dir, exist_ok=True)
out_txt = os.path.join(out_dir, "_extract.txt")

p = Presentation(ppt_path)
lines = [
    f"SLIDES={len(p.slides)}",
    f"SLIDE_W={p.slide_width}",
    f"SLIDE_H={p.slide_height}",
]


def dump_shape(sh, prefix=""):
    out = []
    if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
        t = sh.text_frame.text.strip()
        if t:
            out.append(prefix + t)
    if getattr(sh, "has_table", False) and sh.has_table:
        out.append(prefix + "[TABLE]")
        for row in sh.table.rows:
            cells = [c.text.strip().replace("\n", " / ") for c in row.cells]
            out.append(prefix + " | ".join(cells))
    if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
        for g in sh.shapes:
            out.extend(dump_shape(g, prefix="[G] "))
    return out


for i, s in enumerate(p.slides):
    lines.append(f"\n===== SLIDE {i+1} =====")
    if s.has_notes_slide and s.notes_slide.notes_text_frame:
        notes = s.notes_slide.notes_text_frame.text.strip()
        if notes:
            lines.append("[NOTES] " + notes)
    for sh in s.shapes:
        lines.extend(dump_shape(sh))

with open(out_txt, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("slides", len(p.slides))
print("wrote", out_txt)
print("chars", sum(len(x) for x in lines))
