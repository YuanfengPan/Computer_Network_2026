# -*- coding: utf-8 -*-
"""Build thick 知识清单.pdf for 计算机网络 remaining lectures."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from reportlab.lib.units import cm
from reportlab.platypus import HRFlowable, KeepTogether, Spacer

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from pdf_kit import C_BOX, C_WARN, PAGE_W, PdfKit  # noqa: E402

COURSE = "计算机网络"


def build_story(kit: PdfKit, pack: dict, fig_paths: dict[str, Path]) -> list:
    story = kit.cover(
        f"知识清单 · {pack['title']}",
        f"第 {pack['seq']} 讲 · 加厚精讲版（含图示）",
        [
            "用途：课后系统复习 / 考前串讲（非提纲索引）",
            "结构：本讲目标与知识地图 → 分模块精讲 → 对比与易混点 → 知识网络小结",
            "写作原则：定义写透、机制讲清、对比写全；禁止省略敷衍",
            "依据：本讲课件全文 + 课件口径；示意图由程序生成并嵌入",
        ],
    )

    story.append(kit.P("一、本讲目标与知识地图", "CNH1"))
    if pack.get("goals_intro"):
        story.append(kit.P(pack["goals_intro"], "CNBody"))
    if pack.get("goals"):
        story.extend(kit.bullets(pack["goals"]))
    if pack.get("map_fig") and pack["map_fig"] in fig_paths:
        story.append(Spacer(1, 0.15 * cm))
        story.append(kit.img(fig_paths[pack["map_fig"]]))
        story.append(kit.P(pack.get("map_caption", "图：本讲知识地图总览"), "CNCaption"))

    story.append(kit.P("二、分模块精讲", "CNH1"))
    for i, sec in enumerate(pack.get("sections", []), 1):
        story.append(kit.P(f"模块 {i}　{sec['title']}", "CNH2"))
        if sec.get("intuition"):
            story.append(kit.section_box("先建立直觉", [kit.P(sec["intuition"], "CNBody")]))
            story.append(Spacer(1, 0.08 * cm))
        for p in sec.get("paras", []):
            story.append(kit.P(p, "CNBody"))
        if sec.get("bullets"):
            story.extend(kit.bullets(sec["bullets"]))
        for term in sec.get("terms", []):
            story.append(
                kit.term_card(
                    term["name"],
                    term["def"],
                    why=term.get("why", ""),
                    vs=term.get("vs", ""),
                )
            )
            story.append(Spacer(1, 0.08 * cm))
        if sec.get("steps"):
            story.append(kit.P("关键步骤 / 机制流程", "CNH3"))
            story.extend(kit.bullets(sec["steps"]))
        if sec.get("table"):
            tb = sec["table"]
            story.append(kit.P(tb.get("title", "对比表"), "CNH3"))
            story.append(kit.simple_table(tb["headers"], tb["rows"], tb.get("widths")))
            story.append(Spacer(1, 0.1 * cm))
        if sec.get("example"):
            story.append(
                kit.section_box("例题级说明", [kit.P(sec["example"], "CNBody")], bg=C_WARN)
            )
            story.append(Spacer(1, 0.08 * cm))
        if sec.get("fig") and sec["fig"] in fig_paths:
            story.append(kit.img(fig_paths[sec["fig"]]))
            story.append(kit.P(sec.get("fig_caption", "图示"), "CNCaption"))
        if sec.get("box"):
            title, items = sec["box"]
            story.append(kit.section_box(title, kit.bullets(items)))
        story.append(Spacer(1, 0.12 * cm))

    story.append(kit.P("三、关键易混点与对比", "CNH1"))
    if pack.get("compare_intro"):
        story.append(kit.P(pack["compare_intro"], "CNBody"))
    for item in pack.get("compares", []):
        story.append(kit.P(item["title"], "CNH2"))
        if item.get("paras"):
            for p in item["paras"]:
                story.append(kit.P(p, "CNBody"))
        if item.get("points"):
            story.extend(kit.bullets(item["points"]))
        if item.get("table"):
            tb = item["table"]
            story.append(kit.simple_table(tb["headers"], tb["rows"], tb.get("widths")))
        if item.get("fig") and item["fig"] in fig_paths:
            story.append(kit.img(fig_paths[item["fig"]]))
            story.append(kit.P(item.get("fig_caption", "对比图"), "CNCaption"))
    if pack.get("pitfalls"):
        story.append(kit.P("易混 / 易错提醒", "CNH2"))
        story.extend(kit.bullets(pack["pitfalls"]))

    story.append(kit.P("四、本讲知识网络小结", "CNH1"))
    if pack.get("summary_intro"):
        story.append(kit.P(pack["summary_intro"], "CNBody"))
    if pack.get("summary_fig") and pack["summary_fig"] in fig_paths:
        story.append(kit.img(fig_paths[pack["summary_fig"]]))
        story.append(kit.P(pack.get("summary_caption", "图：本讲知识关系网络"), "CNCaption"))
    if pack.get("summary"):
        story.extend(kit.bullets(pack["summary"]))
    if pack.get("memory"):
        story.append(kit.section_box("记忆要点（考前速记）", kit.bullets(pack["memory"])))

    story.append(Spacer(1, 0.3 * cm))
    story.append(HRFlowable(width="100%", thickness=0.6, color=C_BOX, spaceBefore=4, spaceAfter=6))
    story.append(
        kit.P(
            "说明：本清单依据本讲课件全文要点重写，对各核心术语给出定义、用途与易混区分；"
            "示意图由程序生成并嵌入，供复习对照。协议细节以课件口径为准。",
            "CNSmall",
        )
    )
    return story


def generate_knowledge(pack: dict) -> Path:
    out_dir = Path(pack["out_dir"])
    kit = PdfKit(COURSE, f"{pack['seq']} {pack['title']}", out_dir)
    fig_paths: dict[str, Path] = {}
    for name, drawer in (pack.get("figures") or {}).items():
        fig_paths[name] = kit.save_fig(name, drawer)
    story = build_story(kit, pack, fig_paths)
    kn_path = out_dir / "知识清单.pdf"
    kit.build(kn_path, story, title=f"知识清单-{pack['title']}")
    return kn_path


def count_images(pdf_path: Path) -> int:
    import fitz

    doc = fitz.open(str(pdf_path))
    n = 0
    for page in doc:
        n += len(page.get_images(full=True) or [])
    pages = doc.page_count
    doc.close()
    return pages, n
