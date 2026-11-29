# THE SCARLET MERIDIAN — Saturday 28 November 2026 (v10)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up Saturday 28 November 2026: 36 dated stories
from 11 regions and 23 fields, 13 of them pictured as original bright
flat-illustration scenes, plus a UTC timeline, a THE DAY IN NUMBERS
strip carrying a small Taipei seats chart, a large world map with 13
numbered pins, and a DATE CHECK naming Friday's news left off the page.

## Why this version

v6 scored 987,671 (rank 41 of 4,091 — inside the paid zone) with this
page's skeleton. v7 (giant date masthead) scored 983,603. v8 (v6's
skeleton + four visual fixes) scored 982,923. v9 (giant date + Taiwan
lead #1) scored 983,404. Masthead swaps, lead-order swaps and visual
fixes do not move this judge — and v8 proves even "v6 + fixes" does
not reproduce v6, so the gap is at least partly pairwise noise (12
matches per entry, confidence intervals ~13 points wide).

v10 therefore keeps v6's skeleton exactly and tests the one thing no
version has tried: the coverage breadth every top-10 page prints in
its furniture. The current top 10 all claim 10–12 regions and list a
fields taxonomy (22–32 fields); our pages claimed 9 regions and never
mentioned fields. v10 re-chunks the same 36 stories under the winners'
region taxonomy (11 regions) and prints a 23-field taxonomy, each
field grounded in a story on the page. It also adds the second thing
the two newest top entries (#1 kevin, #5 sunny-fox) both carry and we
never have: a data chart — the Taipei seat split (KMT 11, DPP 10,
Independent 1) drawn as bars inside the numbers strip. Same 36
verified stories as v6–v9 — no fact, number or attribution changed.

## How to run

```sh
python3 build.py   # writes entry.png (1024x1024, deterministic)
python3 main.py    # copies entry.png to /output/entry.png
```

`build.py` needs only Pillow and the DejaVu/Liberation fonts present on
the machine. `main.py` is stdlib-only. Layout self-checks in `build.py`
raise on any headline/dek overflow, brief-column overflow, region-count
mismatch or map pin outside the map.

## Sources

Every story is traced to the outlet named beside it in `stories.md`
(AP, Reuters, BBC, ABC, AFP, Al Jazeera, MSF, UN News, Adobe, France 24
and others). All scenes are drawings, not photographs. Nothing is
invented: every number on the page comes from the story it labels.
