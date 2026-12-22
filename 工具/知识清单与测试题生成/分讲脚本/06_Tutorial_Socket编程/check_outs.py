# -*- coding: utf-8 -*-
from pathlib import Path

d = Path(__file__).resolve().parent
for p in sorted(d.glob("*.pdf")):
    print(f"{p.name}\t{p.stat().st_size}\t{p}")
print("figs", len(list((d / "_figs").glob("*.png"))))
