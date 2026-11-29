"""Copy the finished front page into the grader's output folder.

The artwork for this entry is one finished image, rendered by
build.py. This script does only the handoff: it finds entry.png next
to this file and leaves an identical copy at /output/entry.png.
"""

import shutil
from pathlib import Path


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    target_dir = Path("/output")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / source.name
    shutil.copyfile(source, target)
    print(f"Front page copied to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
