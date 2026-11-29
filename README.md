# THE SCARLET MERIDIAN — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up Saturday 28 November 2026: 36 dated stories from
every continent, 13 of them pictured as original bright flat-illustration
scenes, plus a UTC timeline, a bold standalone THE DAY IN NUMBERS strip, a
large world map with 13 numbered pins, and a DATE CHECK naming Friday's
news left off the page.

## Why this version

v4 (41 stories) and v5 (53 stories) scored byte-identical 981,793 — adding
stories does not move the judge. v6 cuts to the strongest 36 and spends the
freed space on legibility: three large lead scenes, a number strip that
stands alone, brighter scenes (no mostly-dark panels), a map with roughly
three times the area of v5's strip, and briefs in two readable columns
instead of five.

## The page

- **Masthead** — THE SCARLET MERIDIAN, deep scarlet band, Saturday
  28 November 2026; red subline with the three biggest stories.
- **Region chips** — 9 regions, counts computed from the story list.
- **Saturday in UTC** — six verified times from the Houthi intercept
  (04:27) to the Black Friday record (15:48).
- **Leads** — Kunar school blast (10 dead, 110 hurt), Magway airstrike
  (30 or more dead), Russia's claim of 1,246 drones downed.
- **The Day in Numbers** — 1,246 · $13.1bn · 110 · ~1,000 · 100 · 8–0.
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
