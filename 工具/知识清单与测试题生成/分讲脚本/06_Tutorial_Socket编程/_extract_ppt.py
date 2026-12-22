# -*- coding: utf-8 -*-
from pptx import Presentation
from pathlib import Path

ppt = Path(r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\Turorial_1(a)_Socket编程.pptx")
out = Path(__file__).with_name("_ppt_extract.txt")

p = Presentation(str(ppt))
lines = [f"slides={len(p.slides)}", f"file={ppt}"]
for i, s in enumerate(p.slides, 1):
    lines.append(f"\n=== SLIDE {i} ===")
    for sh in s.shapes:
        if hasattr(sh, "text") and sh.text and sh.text.strip():
            lines.append(sh.text.strip())
            lines.append("---")
        if sh.has_table:
            table = sh.table
            for row in table.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                lines.append(" | ".join(cells))
            lines.append("---")

out.write_text("\n".join(lines), encoding="utf-8")
print(f"wrote {out} slides={len(p.slides)}")
