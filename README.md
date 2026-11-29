# Saturday 28 November 2026 — one broadsheet front page (v12)

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up Saturday 28 November 2026: 39 dated stories from
every part of the world, 13 of them pictured as original bright
flat-illustration scenes, plus a UTC timeline, a bold THE DAY IN NUMBERS
strip, a world map with 13 numbered pins, and a DATE CHECK naming other
days' news left off the page on purpose.

## The page

- **Masthead** — the date itself is the title: "Saturday 28 November
  2026" in large serif, with a red italic deck in our own words.
- **Lead** — Taiwan votes, drawn as a real Taipei landscape: Taipei 101
  against green mountains, birds, and a ballot box. Headline carries the
  seat numbers — KMT keeps Taipei and 11 posts, DPP doubles to 10 —
  with a seat bar chart: KMT 11, independents 1, DPP 10 of 22 cities and
  counties, Chiang 53.7% to Shen 45.7%.
- **Map, top right** — "WHERE IT HAPPENED", 13 numbered pins matching
  the 13 pictured stories, spread so none overlap, with a legible place
  legend. Pins 9 and 12 are both New York.
- **Pictured stories** — 12 more drawn scenes (Kunar, Kyiv, Melbourne,
  Crete, Magway, Jerusalem, Riyadh, Black Friday, Entebbe, Falklands,
  Macy's, Peru), each with a verification badge (CONFIRMED / REPORTED /
  CLAIM / OFFICIAL), place, time and named source. Kyiv, Magway and Peru
  are redrawn bright and legible in this version.
- **Also on Saturday** — 26 more briefs in three columns, every one with
  its source.
- **Date check** — Germany's €556bn budget, the Kenya cult verdict, the
  ICJ Rohingya ruling, the $6.3bn crypto theft, Spain's vote and the
  COP31 collapse are other days' news and are named as left out; a
  correction notes the Myanmar strike hit a school and monastery, not a
  wedding, and the Kunar toll update from 7 to 10 dead.

## Why this version

Our v11 (984,446, rank 154/7,227) rebuilt the page the way the current
#1 does it — classic broadsheet, date masthead, Taiwan lead with a seat
chart, map top right — and climbed from the 983 cluster, but it stayed
3,878 below the #50 bar (988,324). Viewed side by side with #1
(992,219), v11's visible gaps were: a lead scene that read as an
abstract blue bar chart instead of Taipei; a headline without the seat
numbers; map pins bunched and overlapping in Europe with a cramped
legend; and three weak scenes (dark Kyiv night, plain Magway, unclear
Peru helicopter). v12 fixes exactly those four things on v11's
skeleton, changing no fact and no story.

## How to run

```
python3 build.py        # renders entry.png (1024x1024, < 1 MiB)
python3 main.py         # copies entry.png to /output/entry.png
```

`build.py` uses only the Python standard library plus Pillow and the
DejaVu / Liberation fonts shipped with the system. Rendering is
deterministic: running `build.py` twice produces a byte-identical
`entry.png`. All scenes are drawn with code, not photographs.
