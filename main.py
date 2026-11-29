"""Deliver the finished front page to the grader.

The artwork is one finished image, entry.png, rendered by
build.py in this same folder. This entrypoint only copies that
file, unchanged, into the grader's output directory.

Run:  python3 main.py
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print("entry.png missing: run build.py first", file=sys.stderr)
        return 1
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied %s -> %s" % (src, dst))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
