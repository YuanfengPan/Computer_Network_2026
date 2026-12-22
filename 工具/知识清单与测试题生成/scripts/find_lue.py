# -*- coding: utf-8 -*-
from pathlib import Path
import fitz

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
files = [
    ROOT / "17_第五讲_链路层概述成帧差错与访问控制" / "知识清单.pdf",
    ROOT / "19_第五讲_无线网络" / "知识清单.pdf",
    ROOT / "21_考试答题注意事项" / "知识清单.pdf",
    ROOT / "17_第五讲_链路层概述成帧差错与访问控制" / "测试题_含答案.pdf",
    ROOT / "19_第五讲_无线网络" / "测试题_含答案.pdf",
    ROOT / "21_考试答题注意事项" / "测试题_含答案.pdf",
]
for pdf in files:
    doc = fitz.open(str(pdf))
    print("====", pdf.parent.name, pdf.name)
    for i, page in enumerate(doc, 1):
        text = page.get_text("text") or ""
        if "略" in text:
            for line in text.splitlines():
                if "略" in line:
                    print(f"p{i}: {line}")
    doc.close()
