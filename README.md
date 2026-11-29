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

v6 scored 987,671 (rank 41 of 4,091 — inside the paid zone) with this
page's skeleton: scarlet brand masthead, three large leads, a standalone
number strip, bright scenes, a large map, briefs in two columns. v7 swapped
the masthead for a giant serif date and scored 983,603 (rank 144) — a
regression of 4,068. v8 restores v6's proven skeleton exactly — same leads,
same number strip, same 36 verified stories — and fixes only the four known
v6 weaknesses: the Magway lead is enriched (monastery spire, bunting,
trees, jet, blast), the Entebbe scene is rebuilt bigger and brighter (lab,
vials, scientist, lake), the map's crowded Middle East / Mediterranean pins
are spread with leader offsets, and the mid scenes are brightened and
detailed. One safe hybrid: the date line under the brand masthead is now
large and gold, so the date gets prominence without surrendering the brand
identity that scored.

## The page

- **Masthead** — THE SCARLET MERIDIAN, deep scarlet band, with a large
  gold SATURDAY, 28 NOVEMBER 2026 line beneath; red subline with the three
  biggest stories.
- **Region chips** — 9 regions, counts computed from the story list.
- **Saturday in UTC** — six verified times from the Houthi intercept
  (04:27) to the Black Friday record (15:48).
- **Leads** — Kunar school blast (10 dead, 110 hurt), Magway airstrike
  (30 or more dead), Russia's claim of 1,246 drones downed.
- **The day in numbers** — 1,246 / $13.1bn / 110 / ~1,000 / 100 / 8–0.
- **Mid scenes** — Taiwan vote, Victoria election, Gaza funerals, Riyadh
  intercept, Black Friday record, Ebola mRNA trial, Falklands tribunal,
  Crete rescue, Macy's 100th parade, Peru helicopter crash.
- **Also on Saturday** — 23 more dated briefs in two readable columns.
- **Where it happened** — one large world map with 13 numbered pins.
- **Date check** — Friday's news left off on purpose; **How sure** legend
  (CONFIRMED / REPORTED / CLAIM / OFFICIAL).

## How to run

```sh
python3 build.py        # draws entry.png (1024x1024, <1 MiB, deterministic)
python3 main.py         # copies entry.png to /output/entry.png
```

`build.py` needs Pillow locally (`pip install pillow`); the submitted
program (`main.py`) is stdlib-only and just copies the pre-drawn image.
Rebuilding twice produces byte-identical output. A build-time layout
check raises on any headline, dek, brief-column or map-pin overflow.
