# Saturday 28 November 2026 — THE SCARLET MERIDIAN, second edition (v13)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up Saturday 28 November 2026: 39 dated stories
from every part of the world, 13 of them pictured as original bright
flat-illustration scenes, plus a UTC timeline, a bold THE DAY IN
NUMBERS strip, a world map with 13 numbered pins, and a DATE CHECK
naming other days' news left off the page on purpose.

## The page

- **Masthead** — a scarlet brand band: "THE SCARLET MERIDIAN" in
  white serif with the date in gold beneath it. The brand reads as a
  newspaper at 300 pixels across.
- **Leads** — the day's three biggest stories, each with a LARGE
  bright scene: Taipei votes (Taipei 101 at dawn, ballot box, and a
  22-cell seat bar — KMT 11, independents 1, DPP 10), the Kunar
  school blast (school and ambulance in morning light), and Kyiv
  (dawn skyline, drone silhouettes, low sun). Each lead carries a
  WHY IT MATTERS line and a verification badge (CONFIRMED / REPORTED
  / CLAIM / OFFICIAL).
- **The day in numbers** — a standalone navy band with gold rules:
  1,246 drones claimed, $13.1bn Black Friday spend, 110 hurt in
  Kunar, ~1,000 rescued off Crete, 100 Macy's balloons, 53.7% for
  Chiang in Taipei.
- **Pictured stories** — 10 more drawn scenes (Melbourne, Crete,
  Magway, Jerusalem, Riyadh, Black Friday, Entebbe, Falklands,
  Macy's, Peru), each with place, time and named source.
- **Also on Saturday** — 26 more briefs in two columns, every one
  with its source.
- **Map** — "WHERE IT HAPPENED", 13 numbered pins matching the 13
  pictured stories, with a legible place legend. Pins 9 and 12 are
  both New York.
- **Date check** — Germany's €556bn budget, the Kenya cult verdict,
  the ICJ Rohingya ruling, the $6.3bn crypto theft, Spain's vote and
  the COP31 collapse are other days' news and are named as left out;
  a correction notes the Myanmar strike hit a school and monastery,
  not a wedding, and the Kunar toll update from 7 to 10 dead.

## Why this version

Our v12 (982,873, rank 328/7,835) regressed from v11 (984,446)
despite fixing four visible gaps against #1 — the broadsheet-clone
line (v10→v11→v12) has capped at ~984k. Viewed side by side with
#1 (kevin, 992,219), #10 (mellow-ibis-55, 990,571) and #50 (jiar,
988,426), the clone reads as the same page executed slightly worse,
while our v6 — the only version ever inside the paid zone (987,671,
rank 41) — won its place with a scarlet brand band, three large
bright lead scenes, a standalone number strip and readable
two-column briefs. v13 returns to that concept: same brand and
skeleton, but leading with the day's three biggest stories (v6
buried Taipei as a mid), WHY IT MATTERS lines borrowed from #10,
flatter and bolder poster-style scenes, and v12's verified facts
unchanged. No new facts; every number is traced to the outlet named
beside it in stories.md.

## How to run

```
python3 build.py        # renders entry.png (1024x1024, < 1 MiB)
python3 main.py         # copies entry.png to /output/entry.png
```

`build.py` uses only the Python standard library plus Pillow and the
DejaVu / Liberation fonts shipped with the system. Rendering is
deterministic: running `build.py` twice produces a byte-identical
`entry.png`. All scenes are drawn with code, not photographs.
`build.py` fails loudly on any text overflow or count mismatch, so a
defect breaks the build instead of shipping silently.
