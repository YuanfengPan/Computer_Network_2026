# -*- coding: utf-8 -*-
"""Merge all lecture PDFs with separator pages."""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
FONT = r"C:\Windows\Fonts\msyh.ttc"
pdfmetrics.registerFont(TTFont("CN", FONT, subfontIndex=0))

LECTURES = [
    ("01", "第一讲 课程介绍", "01_第一讲_课程介绍"),
    ("02", "第一讲 网络基础知识", "02_第一讲_网络基础知识"),
    ("03", "第二讲 Web与HTTP", "03_第二讲_Web与HTTP"),
    ("04", "第二讲 DNS与电子邮件", "04_第二讲_DNS与电子邮件"),
    ("05", "第二讲 其他应用层协议", "05_第二讲_其他应用层协议"),
    ("06", "Tutorial Socket编程", "06_Tutorial_Socket编程"),
    ("07", "第三讲 传输层基本概念与UDP", "07_第三讲_传输层基本概念与UDP"),
    ("08", "第三讲 可靠传输", "08_第三讲_可靠传输"),
    ("09", "第三讲 连接管理流量与拥塞控制", "09_第三讲_连接管理流量与拥塞控制"),
    ("10", "第三讲 新型拥塞控制", "10_第三讲_新型拥塞控制"),
    ("11", "第三讲 新型传输层协议", "11_第三讲_新型传输层协议"),
    ("12", "第四讲 网络层基本概念与路由器", "12_第四讲_网络层基本概念与路由器"),
    ("13", "第四讲 网络层协议", "13_第四讲_网络层协议"),
    ("14", "第四讲 路由技术", "14_第四讲_路由技术"),
    ("15", "第四讲 软件定义网络", "15_第四讲_软件定义网络"),
    ("16", "第四讲 网络层增强技术", "16_第四讲_网络层增强技术"),
    ("17", "第五讲 链路层概述成帧差错与访问控制", "17_第五讲_链路层概述成帧差错与访问控制"),
    ("18", "第五讲 有线局域网", "18_第五讲_有线局域网"),
    ("19", "第五讲 无线网络", "19_第五讲_无线网络"),
    ("20", "综合例子", "20_综合例子"),
    ("21", "考试答题注意事项", "21_考试答题注意事项"),
]

COVER = ParagraphStyle("c", fontName="CN", fontSize=20, leading=28, alignment=TA_CENTER, textColor=HexColor("#1a365d"))
SUB = ParagraphStyle("s", fontName="CN", fontSize=12, leading=18, alignment=TA_CENTER, textColor=HexColor("#2c5282"))


def sep_page(path: Path, seq: str, title: str, kind: str) -> None:
    story = [
        Spacer(1, 8 * 28),
        Paragraph(f"第 {seq} 讲", COVER),
        Spacer(1, 12),
        Paragraph(title, COVER),
        Spacer(1, 18),
        Paragraph(kind, SUB),
    ]
    SimpleDocTemplate(str(path), pagesize=A4).build(story)


def merge(kind: str, filename: str, out_name: str, alt_name: str) -> dict:
    writer = PdfWriter()
    tmpdir = ROOT / "_merge_tmp"
    tmpdir.mkdir(exist_ok=True)
    total = 0
    per = []
    for seq, title, dirname in LECTURES:
        src = ROOT / dirname / filename
        if not src.exists():
            raise SystemExit(f"missing {src}")
        sep = tmpdir / f"sep_{kind}_{seq}.pdf"
        sep_page(sep, seq, title, kind)
        n_src = len(PdfReader(str(src)).pages)
        for pdf in (sep, src):
            reader = PdfReader(str(pdf))
            for page in reader.pages:
                writer.add_page(page)
                total += 1
        per.append({"seq": seq, "title": title, "pages": n_src})
        print(f"add {seq} {title} pages={n_src}")
    tmp_out = ROOT / (out_name + "._new.pdf")
    with open(tmp_out, "wb") as f:
        writer.write(f)
    final = ROOT / out_name
    replaced = False
    last_err = None
    for _ in range(8):
        try:
            if final.exists():
                final.unlink()
            shutil.move(str(tmp_out), str(final))
            replaced = True
            break
        except Exception as e:
            last_err = e
            time.sleep(1.2)
    if not replaced:
        alt = ROOT / alt_name
        if alt.exists():
            try:
                alt.unlink()
            except Exception:
                pass
        shutil.move(str(tmp_out), str(alt))
        final = alt
        print(f"WARN locked, wrote {alt.name}: {last_err}")
    meta = {"path": str(final), "pages": total, "bytes": final.stat().st_size, "lectures": per}
    return meta


def main() -> None:
    kn = merge("知识清单", "知识清单.pdf", "计算机网络_知识清单_合并.pdf", "计算机网络_知识清单_合并_加厚名.pdf")
    qz = merge("测试题（含答案）", "测试题_含答案.pdf", "计算机网络_测试题_含答案_合并.pdf", "计算机网络_测试题_含答案_合并_加厚名.pdf")
    meta = {"knowledge": kn, "quiz": qz}
    (ROOT / "_merge_meta_20261220.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
