#!/usr/bin/env python3
"""Entrypoint for THE SATURDAY GLOBE (news-image-20261128).

Copies the pre-rendered front page (entry.png, drawn by build.py in this
repository) to the grader's output directory. Standard library only, no
network, fully deterministic: the same bytes are written on every run.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
