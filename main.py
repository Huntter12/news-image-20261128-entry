#!/usr/bin/env python3
"""Entrypoint for the news-image-20261128 entry (stdlib only).

The front page is pre-drawn by build.py and shipped as entry.png next to
this file. All this program does is place that exact file at the path the
competition expects, so the grader sees the same bytes every run.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST = os.path.join("/output", "entry.png")


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, DST)
    print("copied entry.png to /output/entry.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
