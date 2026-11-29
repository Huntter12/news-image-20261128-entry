# Saturday 28 November 2026 — THE SCARLET MERIDIAN, third edition (v14)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up Saturday 28 November 2026: 36 dated stories
from every part of the world, 13 of them pictured as original bright
flat-illustration scenes, plus a UTC timeline, a bold THE DAY IN
NUMBERS strip, a world map with 13 numbered pins, and a DATE CHECK
naming other days' news left off the page on purpose.

## The page

- **Masthead** — a scarlet brand band: "THE SCARLET MERIDIAN" in
  white serif with the date in large gold capitals beneath it:
  "SATURDAY, 28 NOVEMBER 2026". The brand and the date both read at
  300 pixels across.
- **Leads** — the day's three biggest stories, each with a LARGE
  bright dawn-lit scene: Taipei votes (Taipei 101 at dawn, ballot
  box, and a 22-cell seat bar — KMT 11, independents 1, DPP 10),
  the Kunar school blast (school and ambulance in morning light),
  and Kyiv (dawn skyline, drone silhouettes, low sun). Each lead
  carries a WHY IT MATTERS line and a verification badge (CONFIRMED
  / REPORTED / CLAIM / OFFICIAL).
- **The day in numbers** — a standalone navy band with gold rules:
  1,246 drones claimed, $13.1bn Black Friday spend, 110 hurt in
  Kunar, ~1,000 rescued off Crete, 100 Macy's balloons, 53.7% for
  Chiang in Taipei.
- **Pictured stories** — 10 more drawn scenes (Melbourne, Crete,
  Magway, Jerusalem, Riyadh, Black Friday, Entebbe, Falklands,
  Macy's, Peru), each with place, time and named source.
- **Also on Saturday** — 23 more briefs in two columns, every one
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

Our v6 (987,671, rank 41) is the only version of this series ever
inside the paid zone, and v13 (981,793, rank 564) regressed from it
despite claiming the same return: v13 actually carried v11/v12's
heavier load (39 stories, 26 briefs, small mid scenes, a thin
189,402-byte render). v14 is a true return to v6's recipe — 36
stories, 23 briefs, larger mid scenes (94px), richer scene detail
(232,853 bytes) — with the day's three biggest stories as leads and
WHY IT MATTERS lines, and with the date set far larger than in any
earlier version, the way the current #1 and #10 set theirs. The
three briefs dropped from v13 (Columbus Crew, NBA Cup group game,
Christchurch Test) are the weakest by news value — minor domestic
sport results — and are documented in stories.md. No new facts;
every number is traced to the outlet named beside it in stories.md.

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
