# -*- coding: utf-8 -*-
import os
d = os.path.dirname(os.path.abspath(__file__))
for n in sorted(os.listdir(d)):
    p = os.path.join(d, n)
    if os.path.isfile(p):
        print(f"{n}\t{os.path.getsize(p)}")
meta = os.path.join(d, "_gen_meta.txt")
if os.path.exists(meta):
    print("---meta---")
    print(open(meta, encoding="utf-8").read())
