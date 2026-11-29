# Saturday 28 November 2026 — one broadsheet front page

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
- **Lead** — Taiwan votes: the KMT holds Taipei (Chiang 53.7% to Shen
  45.7%) while the DPP doubles its haul, drawn as a seat bar chart:
  KMT 11, independents 1, DPP 10 of 22 cities and counties.
- **Map, top right** — "WHERE IT HAPPENED", 13 numbered pins matching
  the 13 pictured stories, with a place legend.
- **Pictured stories** — 12 more drawn scenes (Kunar, Kyiv, Melbourne,
  Crete, Magway, Jerusalem, Riyadh, Black Friday, Entebbe, Falklands,
  Macy's, Peru), each with a verification badge (CONFIRMED / REPORTED /
  CLAIM / OFFICIAL), place, time and named source.
- **Also on Saturday** — 26 more briefs in two columns, every one with
  its source.
- **Date check** — Germany's €556bn budget, the Kenya cult verdict, the
  ICJ Rohingya ruling, the $6.3bn crypto theft, Spain's vote and the
  COP31 collapse are other days' news and are named as left out; a
  correction notes the Myanmar strike hit a school and monastery, not a
  wedding, and the Kunar toll update from 7 to 10 dead.

## Why this version

Our v6 (987,671, rank 41) was the only version to reach the paid zone;
v7–v10 (983,603 / 982,923 / 983,404 / 983,928) all landed back in the
same 983 cluster despite different mastheads, leads and breadth claims.
v11 stops iterating on those levers and rebuilds the page the way the
current #1 does it: a classic broadsheet with the date as masthead, the
Taiwan election as lead with a real seat chart, and the map at the top
right — but with our own verified facts, our own wording and scenes, and
two corrections the #1 page gets wrong (the Myanmar strike was a school
and monastery, not a wedding; Taipei's shares are 53.7% / 45.7%).

## How to run

```
python3 build.py        # renders entry.png (1024x1024, < 1 MiB)
python3 main.py         # copies entry.png to /output/entry.png
```

`build.py` uses Pillow only and is deterministic: rebuilding twice
produces a byte-identical file. All facts are listed with sources in
`stories.md`; claims are marked as claims.
