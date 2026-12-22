# -*- coding: utf-8 -*-
"""Generate 知识清单.pdf for remaining lectures 17-21."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from kn_builder import count_images, generate_knowledge
from content_17 import PACK as P17
from content_18 import PACK as P18
from content_19 import PACK as P19
from content_20 import PACK as P20
from content_21 import PACK as P21


def main() -> None:
    packs = [P17, P18, P19, P20, P21]
    only = sys.argv[1:]
    for pack in packs:
        if only and pack["seq"] not in only:
            continue
        path = generate_knowledge(pack)
        pages, images = count_images(path)
        print(f"{pack['seq']} {path} pages={pages} images={images} bytes={path.stat().st_size}")


if __name__ == "__main__":
    main()
