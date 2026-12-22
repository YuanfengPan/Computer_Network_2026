# -*- coding: utf-8 -*-
"""Extract PPTX text via zip+xml (no python-pptx required)."""
import zipfile
import re
import os
from xml.etree import ElementTree as ET

PPT = r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第二讲_应用层-(2)DNS、电子邮件.pptx"
OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\04_第二讲_DNS与电子邮件"
EXTRACT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_extracted_texts"
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def slide_texts(z, slide_path):
    root = ET.fromstring(z.read(slide_path))
    texts = []
    for t in root.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t"):
        if t.text and t.text.strip():
            texts.append(t.text.strip())
    # merge runs that were split: keep line-ish by paragraph
    paras = []
    for p in root.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}p"):
        parts = []
        for t in p.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t"):
            if t.text:
                parts.append(t.text)
        s = "".join(parts).strip()
        if s:
            paras.append(s)
    return paras if paras else texts


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(EXTRACT_DIR, exist_ok=True)
    with zipfile.ZipFile(PPT, "r") as z:
        names = sorted(
            [n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)],
            key=lambda x: int(re.search(r"(\d+)", x).group(1)),
        )
        out = [f"source: {PPT}", f"slides: {len(names)}"]
        for i, name in enumerate(names, 1):
            out.append(f"\n{'='*60}\nSLIDE {i}\n{'='*60}")
            out.extend(slide_texts(z, name))
        text = "\n".join(out)
    paths = [
        os.path.join(OUT_DIR, "ppt_extract.txt"),
        os.path.join(EXTRACT_DIR, "04_第二讲_应用层_DNS电子邮件.txt"),
    ]
    for p in paths:
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        print("Wrote", p)
    print("slides", len(names), "chars", len(text))


if __name__ == "__main__":
    main()
