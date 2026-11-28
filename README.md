# THE SATURDAY GLOBE — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

A one-page pictured newspaper front page summing up the world's news of
Saturday 28 November 2026: **41 stories, 10 regions, 13 drawn scenes**,
a UTC timeline, THE DAY IN NUMBERS, a world map with 13 numbered pins, and
a DATE CHECK that names Friday's news left off the page.

The lead: two schools struck on one day — a blast beside a school in Kunar,
Afghanistan (10 killed, 110 hurt) and an airstrike on a school and monastery
in Sinbaungwe, Myanmar (30 or more killed, first reported Saturday) — as a
record drone night, two elections under pressure, and a record Black Friday
reshape the map.

## How it is built

- `build.py` draws the whole page with Pillow (Liberation fonts) and writes
  `entry.png` (1024×1024). Deterministic: run it twice, get byte-identical
  output.
- `main.py` is the entrypoint: standard library only, it copies `entry.png`
  to `/output/entry.png`.
- `stories.md` lists all 41 stories with sources, verification notes, the
  numbers strip, the UTC timeline, and the date check.

## How to run and test

```sh
python3 build.py            # writes entry.png (1024x1024, < 1 MB)
python3 build.py && md5sum entry.png   # run twice: md5 must match
python3 main.py             # copies entry.png to /output/entry.png
```

## Sources

AP, Reuters, BBC, ABC, AFP, Al Jazeera, MSF, UN News, Adobe, France 24,
and the outlets named beside each story in `stories.md`. Every number on
the page is traced to the outlet named beside it. Scenes are drawings,
not photographs.
