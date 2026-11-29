"""Hand the finished front page to the grader.

The artwork is a single finished image, entry.png, rendered by
build.py in this same folder. This entrypoint only moves that file
into the grader's output directory, unchanged.
"""

import os
import shutil
import sys


def run():
    base = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(base, "entry.png")
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, "entry.png")
    if not os.path.exists(src):
        print("entry.png is missing next to main.py", file=sys.stderr)
        return 1
    shutil.copyfile(src, dest)
    if os.path.getsize(src) != os.path.getsize(dest):
        print("copy size mismatch", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run())
