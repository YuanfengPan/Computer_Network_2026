# -*- coding: utf-8 -*-
import os
base = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题\08_第三讲_可靠传输"
for n in sorted(os.listdir(base)):
    p = os.path.join(base, n)
    if os.path.isfile(p):
        print(f"FILE {n}\t{os.path.getsize(p)}")
    else:
        print(f"DIR  {n}")
        for m in sorted(os.listdir(p))[:5]:
            print(f"  {m}\t{os.path.getsize(os.path.join(p,m))}")
stats = os.path.join(base, "_stats.txt")
if os.path.exists(stats):
    print("---STATS---")
    print(open(stats, encoding="utf-8").read())
