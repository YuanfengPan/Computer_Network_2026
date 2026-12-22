# -*- coding: utf-8 -*-
"""Dump question stems only (no answers) for 做题官."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题")
DATA = ROOT / "_scripts" / "quiz_data"
OUT = ROOT / "_评审" / "做答"
OUT.mkdir(parents=True, exist_ok=True)

TYPE_LABEL = {
    "single": "单选",
    "multi": "多选",
    "tf": "判断",
    "fill": "填空",
    "short": "简答",
    "calc": "计算",
    "draw": "画图",
    "essay": "论述",
}


def main() -> None:
    for seq in ["17", "18", "19", "20", "21"]:
        data = json.loads((DATA / f"quiz_{seq}.json").read_text(encoding="utf-8"))
        lines = [f"# {seq} {data['title']} · 做题官题干（无答案）", ""]
        by = {}
        for q in data["questions"]:
            by.setdefault(q["type"], []).append(q)
        n = 0
        for t in ["single", "multi", "tf", "fill", "short", "calc", "draw", "essay"]:
            group = by.get(t, [])
            if not group:
                continue
            lines.append(f"## {TYPE_LABEL[t]}")
            for q in group:
                n += 1
                hard = " [真难]" if q.get("hard") else ""
                lines.append(f"{n}. [{q.get('diff','中')}{hard}] {q['q']}")
                for opt in q.get("opts") or []:
                    lines.append(f"   {opt}")
                lines.append("")
        path = OUT / f"{seq}_题干_无答案.md"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(path, "items", n)


if __name__ == "__main__":
    main()
