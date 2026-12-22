# -*- coding: utf-8 -*-
"""Fast PPTX text extraction via zip+XML (no python-pptx)."""
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

PPTX = Path(r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第四讲_网络层(4)软件定义网络.pptx")
OUT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\15_第四讲_软件定义网络\ppt_extract.txt")
NS_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(PPTX) as z:
        slides = sorted(
            [n for n in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)],
            key=lambda n: int(re.search(r"(\d+)", Path(n).name).group(1)),
        )
        lines = [f"SOURCE: {PPTX}", f"SLIDE_COUNT: {len(slides)}", ""]
        for name in slides:
            sid = int(re.search(r"(\d+)", Path(name).name).group(1))
            lines.append(f"===== SLIDE {sid}/{len(slides)} =====")
            root = ET.fromstring(z.read(name))
            # Collect text runs in document order; group by paragraph
            paras = []
            for p in root.iter(NS_A + "p"):
                bits = []
                for t in p.iter(NS_A + "t"):
                    if t.text:
                        bits.append(t.text)
                if bits:
                    paras.append("".join(bits))
            if paras:
                lines.extend(paras)
            else:
                lines.append("(empty)")
            lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"slides={len(slides)} chars={len(text)}")

if __name__ == "__main__":
    main()
