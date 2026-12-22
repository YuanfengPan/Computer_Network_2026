# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path

import fitz

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
LECTURES = [
    "01_第一讲_课程介绍",
    "02_第一讲_网络基础知识",
    "03_第二讲_Web与HTTP",
    "04_第二讲_DNS与电子邮件",
    "05_第二讲_其他应用层协议",
    "06_Tutorial_Socket编程",
    "07_第三讲_传输层基本概念与UDP",
    "08_第三讲_可靠传输",
    "09_第三讲_连接管理流量与拥塞控制",
    "10_第三讲_新型拥塞控制",
    "11_第三讲_新型传输层协议",
    "12_第四讲_网络层基本概念与路由器",
    "13_第四讲_网络层协议",
    "14_第四讲_路由技术",
    "15_第四讲_软件定义网络",
    "16_第四讲_网络层增强技术",
    "17_第五讲_链路层概述成帧差错与访问控制",
    "18_第五讲_有线局域网",
    "19_第五讲_无线网络",
    "20_综合例子",
    "21_考试答题注意事项",
]


def info(pdf: Path) -> dict:
    doc = fitz.open(str(pdf))
    images = 0
    chars = 0
    for page in doc:
        images += len(page.get_images(full=True) or [])
        chars += len(page.get_text("text") or "")
    out = {"pages": doc.page_count, "images": images, "chars": chars, "bytes": pdf.stat().st_size}
    doc.close()
    return out


def main() -> None:
    rows = []
    for i, name in enumerate(LECTURES, 1):
        d = ROOT / name
        kn = info(d / "知识清单.pdf")
        qz = info(d / "测试题_含答案.pdf")
        quiz_json = ROOT / "_scripts" / "quiz_data" / f"quiz_{i:02d}.json"
        counts = None
        if quiz_json.exists():
            data = json.loads(quiz_json.read_text(encoding="utf-8"))
            c = {}
            hard = 0
            for q in data["questions"]:
                c[q["type"]] = c.get(q["type"], 0) + 1
                if q.get("hard"):
                    hard += 1
            c["hard"] = hard
            c["total"] = len(data["questions"])
            counts = c
        rows.append({"seq": f"{i:02d}", "dir": name, "knowledge": kn, "quiz": qz, "counts": counts})
        print(f"{i:02d} KN {kn['pages']}p/{kn['images']}img  QZ {qz['pages']}p/{qz['images']}img  counts={counts}")
    (ROOT / "_stats_20261220.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
