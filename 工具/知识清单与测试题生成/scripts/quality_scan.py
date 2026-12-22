# -*- coding: utf-8 -*-
"""Scan new lecture PDFs for pages, images, forbidden omissions."""
from __future__ import annotations

import json
from pathlib import Path

import fitz

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
LECTURES = [
    "17_第五讲_链路层概述成帧差错与访问控制",
    "18_第五讲_有线局域网",
    "19_第五讲_无线网络",
    "20_综合例子",
    "21_考试答题注意事项",
]
BAD = ["略", "见课件", "此处从略", "等。"]


def scan(pdf: Path) -> dict:
    doc = fitz.open(str(pdf))
    text = []
    images = 0
    for page in doc:
        text.append(page.get_text("text") or "")
        images += len(page.get_images(full=True) or [])
    blob = "\n".join(text)
    hits = {w: blob.count(w) for w in BAD}
    info = {
        "path": str(pdf),
        "pages": doc.page_count,
        "images": images,
        "chars": len(blob),
        "bytes": pdf.stat().st_size,
        "bad_hits": hits,
        "has_answer_section": ("答案与解析" in blob) or ("答案：" in blob),
    }
    doc.close()
    return info


def main() -> None:
    rows = []
    for name in LECTURES:
        d = ROOT / name
        kn = scan(d / "知识清单.pdf")
        qz = scan(d / "测试题_含答案.pdf")
        rows.append({"dir": name, "knowledge": kn, "quiz": qz})
        print(name, "KN", kn["pages"], kn["images"], kn["chars"], "QZ", qz["pages"], qz["images"], qz["chars"], qz["bad_hits"])
    out = ROOT / "_评审" / "剩余课件_20261220_抽检.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
