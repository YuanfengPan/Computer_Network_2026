# -*- coding: utf-8 -*-
"""Render 测试题_含答案.pdf from quiz JSON for 计算机网络."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.units import cm
from reportlab.platypus import HRFlowable, Image, KeepTogether, PageBreak, Spacer

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from pdf_kit import PdfKit, box, clear_ax  # noqa: E402

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
COURSE = "计算机网络"

TYPE_LABEL = {
    "single": "单选题",
    "multi": "多选题",
    "tf": "判断题",
    "fill": "填空题",
    "short": "简答题",
    "calc": "计算/推导题",
    "draw": "画图题",
    "essay": "论述题",
}

MIN_COUNTS = {
    "single": 8,
    "multi": 4,
    "tf": 6,
    "fill": 6,
    "short": 4,
    "calc": 2,
    "draw": 2,
    "essay": 2,
}


def find_out_dir(seq: str, title: str, dir_name: str | None) -> Path:
    if dir_name:
        p = ROOT / dir_name
        p.mkdir(parents=True, exist_ok=True)
        return p
    matches = list(ROOT.glob(f"{seq}_*"))
    if matches:
        return matches[0]
    raise SystemExit(f"Cannot find lecture dir for {seq} {title}")


def draw_from_spec(ax, spec: dict) -> None:
    kind = spec.get("kind", "boxes")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    ax.set_title(spec.get("title", "示意图"), fontsize=12, color="#1a365d")
    if kind == "boxes":
        for b in spec.get("items", []):
            box(ax, b[0], b[1], b[2], b[3], b[4], fc=b[5] if len(b) > 5 else "#ebf8ff")
        for line in spec.get("lines", []):
            ax.annotate(
                "",
                xy=(line[2], line[3]),
                xytext=(line[0], line[1]),
                arrowprops=dict(arrowstyle="->", color="#4a5568", lw=1.3),
            )
        for t in spec.get("texts", []):
            ax.text(t[0], t[1], t[2], fontsize=t[3] if len(t) > 3 else 9, ha="center")
    elif kind == "flow":
        boxes = spec.get("boxes", [])
        n = max(len(boxes), 1)
        w = min(1.6, 8.5 / n)
        gap = 0.25
        x = 0.4
        y = 2.4
        for i, name in enumerate(boxes):
            box(ax, x, y, w, 1.1, name, fontsize=8)
            if i < n - 1:
                ax.annotate(
                    "",
                    xy=(x + w + gap, y + 0.55),
                    xytext=(x + w, y + 0.55),
                    arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=1.4),
                )
            x += w + gap
    elif kind == "stack":
        frames = spec.get("frames", [])
        y = 5.2
        for name in frames:
            box(ax, 2.2, y - 0.7, 5.6, 0.65, name, fontsize=9)
            y -= 0.75
    elif kind == "bits":
        bits = spec.get("bits", "")
        labels = spec.get("labels", [])
        n = max(len(bits), 1)
        w = min(0.55, 9.0 / n)
        x0 = (10 - n * w) / 2
        for i, ch in enumerate(bits):
            fc = "#fed7d7" if ch in "01" and labels and i < len(labels) and labels[i] else "#ebf8ff"
            box(ax, x0 + i * w, 2.6, w - 0.04, 0.8, ch, fc=fc, fontsize=8)
            if labels and i < len(labels) and labels[i]:
                ax.text(x0 + i * w + w / 2, 2.2, labels[i], ha="center", fontsize=7)
        if spec.get("note"):
            ax.text(5, 1.4, spec["note"], ha="center", fontsize=9)
    else:
        y = 5.2
        for line in spec.get("lines_text", ["（自定义图）"]):
            ax.text(0.5, y, line, fontsize=10, va="top")
            y -= 0.45


def render_figures(kit: PdfKit, figures: dict) -> dict[str, Path]:
    paths: dict[str, Path] = {}
    for name, spec in (figures or {}).items():
        path = kit.fig_dir / f"quiz_{name}.png"
        fig, ax = plt.subplots(figsize=(7.4, 4.3))
        draw_from_spec(ax, spec)
        fig.tight_layout()
        fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        paths[name] = path
    return paths


def build_quiz_story(kit: PdfKit, data: dict, fig_paths: dict[str, Path]) -> list:
    qs = data["questions"]
    meta = data.get("meta") or [
        "结构：先题目，后「答案与解析」",
        "难题侧重综合推理/计算/协议交互/状态推演",
        "画图题答案区嵌入真实示意图",
        "三角色流水线 · 题量达标版",
    ]
    story = kit.cover(
        f"测试题（含答案）· {data['title']}",
        f"第 {data['seq']} 讲 · 扩大覆盖 · 真难题>=6",
        meta,
    )
    story.append(kit.P("一、题目", "CNH1"))

    by_type: dict[str, list] = {}
    for q in qs:
        by_type.setdefault(q["type"], []).append(q)

    order = ["single", "multi", "tf", "fill", "short", "calc", "draw", "essay"]
    qnum = 0
    q_index: list[tuple[int, dict]] = []
    for t in order:
        group = by_type.get(t, [])
        if not group:
            continue
        story.append(kit.P(TYPE_LABEL[t], "CNH2"))
        for q in group:
            qnum += 1
            q_index.append((qnum, q))
            diff = q.get("diff", "中")
            hard = " [真难]" if q.get("hard") else ""
            story.append(kit.P(f"<b>{qnum}.</b> [{diff}{hard}] {q['q']}", "CNQ"))
            if q["type"] in ("single", "multi") and q.get("opts"):
                for opt in q["opts"]:
                    story.append(kit.P(opt, "CNOpt"))
            if q["type"] == "tf":
                story.append(kit.P("（正确 / 错误）", "CNOpt"))
            if q["type"] == "essay" and q.get("rubric_hint"):
                story.append(kit.P(f"评分提示：{q['rubric_hint']}", "CNSmall"))
            if q.get("kp"):
                story.append(kit.P(f"考点：{q['kp']}", "CNSmall"))
            story.append(Spacer(1, 0.06 * cm))

    story.append(PageBreak())
    story.append(kit.P("二、答案与解析", "CNH1"))
    story.append(HRFlowable(width="100%", thickness=0.8, color=kit.S["CNH1"].textColor, spaceAfter=8))

    for qnum, q in q_index:
        block = []
        hard = " · 真难" if q.get("hard") else ""
        block.append(
            kit.P(
                f"<b>第 {qnum} 题</b>（{TYPE_LABEL[q['type']]} · {q.get('diff', '中')}{hard}）",
                "CNH3",
            )
        )
        block.append(kit.P(f"<b>答案：</b>{q.get('ans', '')}", "CNAns"))
        if q.get("explain"):
            block.append(kit.P(f"<b>解析：</b>{q['explain']}", "CNExplain"))
        if q.get("kp"):
            block.append(kit.P(f"<b>考点回溯：</b>{q['kp']}", "CNSmall"))
        if q["type"] == "essay" and q.get("rubric"):
            block.append(kit.P("<b>评分要点：</b>", "CNExplain"))
            block.extend(kit.bullets(q["rubric"], "CNSmall"))
        if q["type"] == "draw" and q.get("fig"):
            fp = fig_paths.get(q["fig"])
            if fp and Path(fp).exists():
                block.append(kit.P("参考图（答案）：", "CNSmall"))
                block.append(Image(str(fp), width=15 * cm, height=8.5 * cm, kind="proportional"))
            else:
                block.append(kit.P("（参考图缺失）", "CNSmall"))
        story.append(KeepTogether(block))
        story.append(Spacer(1, 0.12 * cm))

    return story


def count_types(qs: list[dict]) -> dict[str, int]:
    c = {k: 0 for k in MIN_COUNTS}
    hard = 0
    for q in qs:
        t = q.get("type")
        if t in c:
            c[t] += 1
        if q.get("hard"):
            hard += 1
    c["hard"] = hard
    c["total"] = len(qs)
    return c


def check_minimums(counts: dict[str, int]) -> list[str]:
    issues = []
    for k, mn in MIN_COUNTS.items():
        if counts.get(k, 0) < mn:
            issues.append(f"{k}: {counts.get(k, 0)} < {mn}")
    if counts.get("hard", 0) < 6:
        issues.append(f"hard: {counts.get('hard', 0)} < 6")
    return issues


def render_one(json_path: Path) -> dict[str, Any]:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    out_dir = find_out_dir(data["seq"], data["title"], data.get("dir_name"))
    quiz_path = out_dir / "测试题_含答案.pdf"
    kit = PdfKit(COURSE, f"{data['seq']} {data['title']}", out_dir)
    fig_paths = render_figures(kit, data.get("figures") or {})
    story = build_quiz_story(kit, data, fig_paths)
    kit.build(quiz_path, story, title=f"测试题-{data['title']}")
    counts = count_types(data["questions"])
    issues = check_minimums(counts)
    info = {
        "seq": data["seq"],
        "title": data["title"],
        "path": str(quiz_path),
        "bytes": quiz_path.stat().st_size,
        "counts": counts,
        "issues": issues,
        "ok": not issues,
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return info


def main() -> None:
    files = [Path(a) for a in sys.argv[1:]]
    if not files:
        raise SystemExit("usage: quiz_render.py quiz_NN.json ...")
    bad = []
    for jf in files:
        info = render_one(jf)
        if not info["ok"]:
            bad.append(info)
    if bad:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
