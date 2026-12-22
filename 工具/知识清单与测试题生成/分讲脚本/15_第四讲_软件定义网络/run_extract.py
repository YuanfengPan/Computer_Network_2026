# -*- coding: utf-8 -*-
import re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

PPTX = Path(r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第四讲_网络层(4)软件定义网络.pptx")
OUT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\15_第四讲_软件定义网络\ppt_extract.txt")
NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

OUT.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(PPTX) as z:
    slides = sorted(
        [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)],
        key=lambda n: int(re.search(r"\d+", Path(n).name).group()),
    )
    lines = [f"SOURCE: {PPTX}", f"SLIDE_COUNT: {len(slides)}", ""]
    for name in slides:
        sid = int(re.search(r"\d+", Path(name).name).group())
        lines.append(f"===== SLIDE {sid}/{len(slides)} =====")
        root = ET.fromstring(z.read(name))
        for p in root.iter(NS + "p"):
            bits = [t.text for t in p.iter(NS + "t") if t.text]
            if bits:
                lines.append("".join(bits))
        lines.append("")
OUT.write_text("\n".join(lines), encoding="utf-8")
print("OK", len(slides), OUT.stat().st_size)
