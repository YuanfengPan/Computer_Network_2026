# -*- coding: utf-8 -*-
import os
base = r"C:\Users\pyh\Desktop\计算机网络_知识清单与测试题"
for root, dirs, files in os.walk(base):
    for f in files:
        if f.endswith((".py", ".pdf")):
            print(os.path.join(root, f), os.path.getsize(os.path.join(root, f)))
