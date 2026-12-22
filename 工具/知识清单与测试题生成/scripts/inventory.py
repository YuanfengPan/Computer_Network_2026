# -*- coding: utf-8 -*-
"""Phase A: inventory courseware vs existing lecture outputs."""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import fitz

COURSE_ROOT = Path(r"C:\Users\pyh\Desktop\2026秋\计算机网络")
DESKTOP = Path(r"C:\Users\pyh\Desktop")
OUT_ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
SKIP_DIR_NAMES = {
    "计算机网络_知识清单与测试题",
    "程序设计语言概论_知识清单与测试题",
    "node_modules",
    ".git",
    "__pycache__",
}

OLD_MAP = [
    ("01", "第一讲_(1) 课程介绍.pptx", "01_第一讲_课程介绍"),
    ("02", "第一讲_(2) 网络基础知识.pptx", "02_第一讲_网络基础知识"),
    ("03", "第二讲_应用层-(1)Web与HTTP.pptx", "03_第二讲_Web与HTTP"),
    ("04", "第二讲_应用层-(2)DNS、电子邮件.pptx", "04_第二讲_DNS与电子邮件"),
    ("05", "第二讲_应用层-(3)其他应用层协议.pptx", "05_第二讲_其他应用层协议"),
    ("06", "Turorial_1(a)_Socket编程.pptx", "06_Tutorial_Socket编程"),
    ("07", "第三讲_传输层(1)基本概念、UDP.pptx", "07_第三讲_传输层基本概念与UDP"),
    ("08", "第三讲_传输层(2)可靠传输.pptx", "08_第三讲_可靠传输"),
    ("09", "第三讲_传输层(3)连接管理、流量与拥塞控制.pptx", "09_第三讲_连接管理流量与拥塞控制"),
    ("10", "第三讲_传输层(4)新型拥塞控制.pptx", "10_第三讲_新型拥塞控制"),
    ("11", "第三讲_传输层(5)新型传输层协议.pptx", "11_第三讲_新型传输层协议"),
    ("12", "第四讲_网络层(1)基本概念、路由器.pptx", "12_第四讲_网络层基本概念与路由器"),
    ("13", "第四讲_网络层(2)协议.pptx", "13_第四讲_网络层协议"),
    ("14", "第四讲_网络层(3)路由技术(1).pptx", "14_第四讲_路由技术"),
    ("15", "第四讲_网络层(4)软件定义网络.pptx", "15_第四讲_软件定义网络"),
    ("16", "第四讲_网络层(5)网络层增强技术(1).pptx", "16_第四讲_网络层增强技术"),
]

NEW_MAP = [
    ("17", "第五讲_链路层(1)概述、成帧、差错检测、访问控制.pptx", "17_第五讲_链路层概述成帧差错与访问控制"),
    ("18", "第五讲_链路层(2)有线局域网.pptx", "18_第五讲_有线局域网"),
    ("19", "第五讲_链路层(3)无线网络.pptx", "19_第五讲_无线网络"),
    ("20", "综合例子.pptx", "20_综合例子"),
    ("21", "考试答题注意事项.pptx", "21_考试答题注意事项"),
]


def should_skip(path: Path) -> bool:
    parts = set(path.parts)
    if parts & SKIP_DIR_NAMES:
        return True
    s = str(path)
    if "计算机网络_知识清单与测试题" in s:
        return True
    if "程序设计语言概论_知识清单与测试题" in s:
        return True
    return False


def pdf_info(path: Path) -> dict:
    if not path.is_file():
        return {"exists": False, "pages": 0, "bytes": 0, "images": 0, "chars": 0}
    doc = fitz.open(str(path))
    images = 0
    chars = 0
    for page in doc:
        chars += len(page.get_text("text") or "")
        images += len(page.get_images(full=True) or [])
    info = {
        "exists": True,
        "pages": doc.page_count,
        "bytes": path.stat().st_size,
        "images": images,
        "chars": chars,
        "mtime": datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds"),
    }
    doc.close()
    return info


def collect_courseware() -> list[dict]:
    found = []
    roots = [COURSE_ROOT, DESKTOP]
    seen = set()
    exts = {".pptx", ".ppt", ".pdf"}
    # Course tree first
    for p in COURSE_ROOT.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in exts:
            continue
        key = str(p.resolve()).lower()
        if key in seen:
            continue
        seen.add(key)
        found.append(
            {
                "path": str(p),
                "name": p.name,
                "suffix": p.suffix.lower(),
                "bytes": p.stat().st_size,
                "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                "rel": str(p.relative_to(COURSE_ROOT)),
                "source": "course_dir",
            }
        )
    # Desktop recursive, keep only likely computer-network courseware
    keywords = ("计算机网络", "链路层", "无线网络", "有线局域网", "综合例子", "Socket", "黄群")
    for dirpath, dirnames, filenames in os.walk(DESKTOP):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES and not d.startswith(".")]
        dpath = Path(dirpath)
        if should_skip(dpath):
            continue
        # skip other courses under 2026秋 except 计算机网络
        if "2026秋" in dpath.parts and "计算机网络" not in dpath.parts:
            continue
        for fn in filenames:
            p = dpath / fn
            if p.suffix.lower() not in exts:
                continue
            key = str(p.resolve()).lower()
            if key in seen:
                continue
            blob = str(p)
            if not any(k.lower() in blob.lower() or k.lower() in fn.lower() for k in keywords):
                continue
            if "计算机网络_知识清单" in blob:
                continue
            seen.add(key)
            found.append(
                {
                    "path": str(p),
                    "name": p.name,
                    "suffix": p.suffix.lower(),
                    "bytes": p.stat().st_size,
                    "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                    "rel": str(p.relative_to(DESKTOP)) if DESKTOP in p.parents or p.parent == DESKTOP else str(p),
                    "source": "desktop_search",
                }
            )
    return found


def lecture_status() -> list[dict]:
    rows = []
    for seq, src_name, dirname in OLD_MAP + NEW_MAP:
        d = OUT_ROOT / dirname
        kn = pdf_info(d / "知识清单.pdf")
        quiz = pdf_info(d / "测试题_含答案.pdf")
        src = COURSE_ROOT / "01-课件" / src_name
        complete = kn["exists"] and quiz["exists"] and kn["pages"] > 0 and quiz["pages"] > 0
        rows.append(
            {
                "seq": seq,
                "source": src_name,
                "dir": dirname,
                "source_exists": src.is_file(),
                "source_bytes": src.stat().st_size if src.is_file() else 0,
                "source_mtime": datetime.fromtimestamp(src.stat().st_mtime).isoformat(timespec="seconds")
                if src.is_file()
                else "",
                "knowledge": kn,
                "quiz": quiz,
                "complete": complete,
                "batch": "old" if int(seq) <= 16 else "new",
            }
        )
    return rows


def extra_pptx() -> list[dict]:
    mapped = {m[1] for m in OLD_MAP + NEW_MAP}
    extras = []
    for p in COURSE_ROOT.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".pptx", ".ppt", ".pdf"}:
            if p.name not in mapped:
                extras.append({"path": str(p), "name": p.name, "bytes": p.stat().st_size})
    return extras


def main() -> None:
    cw = collect_courseware()
    status = lecture_status()
    extras = extra_pptx()
    remaining = [r for r in status if (not r["complete"]) or r["batch"] == "new"]
    missing_pdf = [r for r in status if r["batch"] == "old" and not r["complete"]]
    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "courseware": cw,
        "lectures": status,
        "extras": extras,
        "remaining": remaining,
        "old_missing_pdf": missing_pdf,
    }
    out_json = OUT_ROOT / "_inventory_20261220.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = []
    lines.append("# 计算机网络 · 盘点报告（2026-12-20）")
    lines.append("")
    lines.append(f"- 盘点时间：{report['generated_at']}")
    lines.append(f"- 课件根：`{COURSE_ROOT}`")
    lines.append(f"- 输出根：`{OUT_ROOT}`")
    lines.append("")
    lines.append("## 1. 课程目录内全部 pptx/ppt/pdf")
    lines.append("")
    lines.append("| 相对路径 | 大小(bytes) | 修改时间 |")
    lines.append("|---|---:|---|")
    for item in sorted([x for x in cw if x["source"] == "course_dir"], key=lambda z: z["rel"]):
        lines.append(f"| `{item['rel']}` | {item['bytes']} | {item['mtime']} |")
    lines.append("")
    lines.append("## 2. 桌面补充搜索（排除输出目录与其他课程）")
    lines.append("")
    desk = [x for x in cw if x["source"] == "desktop_search"]
    if not desk:
        lines.append("未发现课程目录以外的新增计算机网络课件。")
    else:
        for item in desk:
            lines.append(f"- `{item['path']}` ({item['bytes']} bytes, {item['mtime']})")
    lines.append("")
    lines.append("## 3. 输出根讲次齐套情况")
    lines.append("")
    lines.append("| 讲次 | 目录 | 知识清单 | 测试题 | 清单页/图/字 | 试题页/图/字 | 状态 |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in status:
        kn, qz = r["knowledge"], r["quiz"]
        st = "已完成" if r["complete"] else "待处理"
        if r["batch"] == "new" and not r["complete"]:
            st = "新增待处理"
        lines.append(
            f"| {r['seq']} | `{r['dir']}` | {'有' if kn['exists'] else '缺'} | "
            f"{'有' if qz['exists'] else '缺'} | "
            f"{kn['pages']}/{kn['images']}/{kn['chars']} | "
            f"{qz['pages']}/{qz['images']}/{qz['chars']} | {st} |"
        )
    lines.append("")
    lines.append("## 4. 未映射的课件/实验幻灯")
    lines.append("")
    for e in extras:
        lines.append(f"- `{e['path']}` ({e['bytes']} bytes)")
    lines.append("")
    lines.append("## 5. 剩余清单")
    lines.append("")
    if not remaining and not missing_pdf:
        lines.append("无新增课件，且旧讲次 PDF 齐全。按任务要求应停止，不重做。")
    else:
        for r in remaining:
            lines.append(f"- [{r['batch']}] {r['seq']} `{r['source']}` -> `{r['dir']}`  complete={r['complete']}")
        for r in missing_pdf:
            lines.append(f"- [补PDF] {r['seq']} `{r['dir']}`")
    md = OUT_ROOT / "_inventory_20261220.md"
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(md.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
