# -*- coding: utf-8 -*-
"""Extract SDN lecture PPTX text; prefer shared _extracted_texts if present."""
from __future__ import annotations

import os
import re
import shutil
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

PPTX = Path(r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第四讲_网络层(4)软件定义网络.pptx")
OUT_DIR = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\15_第四讲_软件定义网络")
SHARED = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_extracted_texts")
SHARED_CANDIDATES = [
    SHARED / "15_第四讲_网络层_软件定义网络.txt",
    SHARED / "15_第四讲_软件定义网络.txt",
]
LOCAL_OUT = OUT_DIR / "ppt_extract.txt"


def iter_shapes(shapes):
    for shape in shapes:
        yield shape
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from iter_shapes(shape.shapes)


def extract_table(table):
    lines = []
    for row in table.rows:
        cells = []
        for cell in row.cells:
            text = (cell.text or "").replace("\r", "\n").strip()
            text = re.sub(r"\n+", " / ", text)
            cells.append(text)
        if any(cells):
            lines.append(" | ".join(cells))
    return lines


def extract_slide(slide):
    parts = []
    seen = set()
    for shape in iter_shapes(slide.shapes):
        if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            text = (shape.text_frame.text or "").replace("\r", "\n").strip()
            if text:
                parts.append(text)
        if getattr(shape, "has_table", False) and shape.has_table:
            tid = id(shape.table)
            if tid not in seen:
                seen.add(tid)
                rows = extract_table(shape.table)
                if rows:
                    parts.append("[TABLE]")
                    parts.extend(rows)
                    parts.append("[/TABLE]")
    try:
        if slide.has_notes_slide and slide.notes_slide and slide.notes_slide.notes_text_frame:
            notes = (slide.notes_slide.notes_text_frame.text or "").replace("\r", "\n").strip()
            if notes:
                parts.append("[NOTES]")
                parts.append(notes)
                parts.append("[/NOTES]")
    except Exception:
        pass
    return parts


def extract_from_pptx(src: Path, dst: Path) -> tuple[int, int]:
    prs = Presentation(str(src))
    n = len(prs.slides)
    lines = [f"SOURCE: {src.resolve()}", f"SLIDE_COUNT: {n}", ""]
    for i, slide in enumerate(prs.slides, 1):
        lines.append(f"===== SLIDE {i}/{n} =====")
        parts = extract_slide(slide)
        lines.extend(parts if parts else ["(empty)"])
        lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")
    return n, len(text.splitlines())


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    used = None
    for cand in SHARED_CANDIDATES:
        if cand.is_file() and cand.stat().st_size > 100:
            shutil.copy2(cand, LOCAL_OUT)
            used = f"copied from {cand}"
            text = LOCAL_OUT.read_text(encoding="utf-8")
            print(used)
            print(f"Wrote {LOCAL_OUT} chars={len(text)} lines={len(text.splitlines())}")
            print(text[:2500])
            return

    if not PPTX.is_file():
        raise SystemExit(f"Missing PPTX: {PPTX}")
    slides, lines = extract_from_pptx(PPTX, LOCAL_OUT)
    # also mirror into shared folder for consistency
    SHARED.mkdir(parents=True, exist_ok=True)
    shared_out = SHARED / "15_第四讲_网络层_软件定义网络.txt"
    shutil.copy2(LOCAL_OUT, shared_out)
    text = LOCAL_OUT.read_text(encoding="utf-8")
    print(f"extracted slides={slides} lines={lines}")
    print(f"Wrote {LOCAL_OUT}")
    print(f"Also {shared_out}")
    print(text[:2500])


if __name__ == "__main__":
    main()
