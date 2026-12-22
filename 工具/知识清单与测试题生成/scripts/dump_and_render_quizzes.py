# -*- coding: utf-8 -*-
"""Dump quiz JSON and render PDFs for lectures 17-21."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from quiz_data_17 import QUIZ as Q17
from quiz_data_18 import QUIZ as Q18
from quiz_data_19 import QUIZ as Q19
from quiz_data_20 import QUIZ as Q20
from quiz_data_21 import QUIZ as Q21
from quiz_render import render_one

DATA_DIR = HERE / "quiz_data"
DATA_DIR.mkdir(exist_ok=True)


def main() -> None:
    quizzes = [Q17, Q18, Q19, Q20, Q21]
    only = set(sys.argv[1:])
    results = []
    for q in quizzes:
        if only and q["seq"] not in only:
            continue
        path = DATA_DIR / f"quiz_{q['seq']}.json"
        path.write_text(json.dumps(q, ensure_ascii=False, indent=2), encoding="utf-8")
        info = render_one(path)
        results.append(info)
    bad = [r for r in results if not r["ok"]]
    if bad:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
