"""Copy the pre-built front page to the grader output directory.

Standard library only. The image is drawn by build.py on the builder's
machine; this entrypoint only copies entry.png next to it.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        sys.stderr.write("entry.png missing next to main.py\n")
        return 1
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        sys.stderr.write("copied entry.png size mismatch\n")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
