# Saturday 28 November 2026 — one front page

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up Saturday 28 November 2026: 36 dated stories from
every continent, 13 of them pictured as original bright flat-illustration
scenes, plus a UTC timeline, a six-figure THE DAY IN NUMBERS strip, a
large world map with 13 numbered pins, and a DATE CHECK naming Friday's
news left off the page.

## Why this version

v4 (41 stories) and v5 (53 stories) scored byte-identical 981,793 —
adding stories does not move the judge. v6 cut to the strongest 36 and
spent the freed space on legibility, jumping to 987,671 (rank 41). v7
keeps those 36 stories and changes the one layout choice that separates
every top-ranked rival from us: a giant serif date masthead — "Saturday
28 November 2026" as the page's identity, with a scarlet subline of the
three biggest stories beneath it. Scarlet stays as the accent colour:
rule, subline, chips, number strip and DATE CHECK box. The Magway and
Entebbe scenes are redrawn richer, and the map pins are spread so Africa
no longer crowds.

## The page

- **Masthead** — "Saturday 28 November 2026" in giant black serif, with
  a scarlet rule and a red subline of the three biggest stories.
- **The day in numbers** — 53.7% · 110 · 1,246 · $13.1bn · 18–3 · 100th.
- **Region chips** — 9 regions, counts computed from the story list.
- **Saturday in UTC** — six verified times from the Houthi intercept
  (04:27) to the Black Friday record (15:48).
- **Leads** — Kunar school blast (10 dead, 110 hurt), Magway airstrike
  (30 or more dead), Russia's claim of 1,246 drones downed.
- **Mid grid** — 10 more pictured stories: Taiwan, Victoria, Gaza,
  Riyadh, Black Friday, Uganda, Falklands, Crete, Macy's, Peru.
- **Also on Saturday** — 23 briefs in two columns, every one named with
  its source.
- **Where it happened** — large world map, pins 1–13 match the pictured
  stories.
- **Date check** — Germany's €556bn budget, Kenya cult verdict, ICJ
  Rohingya ruling and the $6.3bn crypto theft are Friday's (or older)
  news and are named as left off, not presented as Saturday's.
- **How sure** — CONFIRMED / REPORTED / CLAIM / OFFICIAL, defined on
  the page.

## Facts

Full sourcing in `stories.md`. Every story happened, or was first
reported, on Saturday 28 November 2026 (UTC); where the event fell
earlier, the page says so. No story is invented.

## How to run

```sh
python3 build.py        # draws entry.png (1024x1024, deterministic)
python3 main.py         # copies entry.png to /output/entry.png (stdlib only)
```

`build.py` needs Pillow locally; the grader never runs it — `main.py`
uses only `os`, `shutil` and `sys`.
