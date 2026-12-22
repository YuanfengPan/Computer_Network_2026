# -*- coding: utf-8 -*-
"""Extract text from lecture 1 PPTX (large file; text-only)."""
import os
import sys
import traceback

PPT = r"C:\Users\pyh\Desktop\2026秋\计算机网络\01-课件\第一讲_(1) 课程介绍.pptx"
OUT_DIR = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\01_第一讲_课程介绍"
OUT = os.path.join(OUT_DIR, "ppt_extract.txt")
OUT2 = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\_extracted_texts\01_第一讲_课程介绍.txt"

def main():
    print("importing pptx...", flush=True)
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    def shape_text(shape):
        lines = []
        try:
            if shape.has_text_frame:
                t = shape.text_frame.text.strip()
                if t:
                    lines.append(t)
        except Exception:
            pass
        try:
            if shape.has_table:
                for row in shape.table.rows:
                    cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                    lines.append(" | ".join(cells))
        except Exception:
            pass
        try:
            if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                for s in shape.shapes:
                    lines.extend(shape_text(s))
        except Exception:
            pass
        return lines

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(OUT2), exist_ok=True)

    print(f"opening {PPT} ...", flush=True)
    p = Presentation(PPT)
    print(f"slides: {len(p.slides)}", flush=True)
    out = [f"slides: {len(p.slides)}"]
    for i, s in enumerate(p.slides, 1):
        print(f"slide {i}/{len(p.slides)}", flush=True)
        out.append(f"\n{'='*60}\nSLIDE {i}\n{'='*60}")
        for sh in s.shapes:
            for line in shape_text(sh):
                out.append(line)
        try:
            if s.has_notes_slide and s.notes_slide.notes_text_frame:
                notes = s.notes_slide.notes_text_frame.text.strip()
                if notes:
                    out.append(f"[NOTES]\n{notes}")
        except Exception:
            pass

    text = "\n".join(out)
    for path in (OUT, OUT2):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Wrote {path}", flush=True)
    print(f"DONE slides={len(p.slides)} chars={len(text)}", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
