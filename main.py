#!/usr/bin/env python3
"""Entrypoint for the news-image-20261128 entry (stdlib only).

The front page is pre-drawn by build.py and shipped as entry.png next to
this file. All this program does is place that exact file at the path the
grader reads: $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
"""
import os
import pathlib
import shutil
import sys


def run() -> int:
    root = pathlib.Path(__file__).resolve().parent
    source = root / "entry.png"
    target_dir = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    shutil.copyfile(source, target)
    print(f"wrote {target} {target.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
