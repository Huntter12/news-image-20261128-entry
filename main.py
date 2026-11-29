#!/usr/bin/env python3
"""Entrypoint for the news-image-20261128 entry (stdlib only).

The front page is pre-drawn by build.py and shipped as entry.png next to
this file. All this program does is place that exact file at the path the
grader expects, /output/entry.png.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                   "entry.png")

os.makedirs(os.path.dirname(DST), exist_ok=True)
shutil.copyfile(SRC, DST)
print("copied", SRC, "->", DST)
sys.exit(0)
