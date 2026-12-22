# -*- coding: utf-8 -*-
import os
base = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题"
for root, dirs, files in os.walk(base):
    level = root.replace(base, "").count(os.sep)
    if level > 2:
        continue
    indent = "  " * level
    print(f"{indent}{os.path.basename(root)}/")
    for f in files:
        fp = os.path.join(root, f)
        print(f"{indent}  {f} ({os.path.getsize(fp)})")
