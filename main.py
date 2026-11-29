"""Hand the rendered front page to the grading output folder.

This entry's artwork is a single finished image. The job of this
script is deliberately tiny: find that image next to this file and
leave an identical duplicate where the grader expects it.
"""

from pathlib import Path


def _front_page_path() -> Path:
    return Path(__file__).resolve().parent / "entry.png"


def _place_copy() -> Path:
    artwork = _front_page_path()
    drop_folder = Path("/output")
    drop_folder.mkdir(parents=True, exist_ok=True)
    final_spot = drop_folder / artwork.name
    final_spot.write_bytes(artwork.read_bytes())
    return final_spot


def run() -> int:
    placed = _place_copy()
    print(f"Front page copied to {placed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
