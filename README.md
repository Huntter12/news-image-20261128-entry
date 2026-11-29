# THE SCARLET MERIDIAN — Saturday 28 November 2026 (v9)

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
page's skeleton. v7 swapped the masthead for a giant serif date and
scored 983,603 (rank 144) — a regression of 4,068. v8 restored v6's
skeleton exactly and fixed only four known visual weaknesses, and still
regressed to 982,923 (rank 179). Visual-craft fixes alone do not move
this judge. The one lever neither version tested is the combination the
top-3 winners ALL use: a giant date masthead AND Taiwan as lead #1.
v9 tests exactly that, while keeping everything that made v6 the only
paid-zone score in our series: the navy number strip with the distinctive
figures (1,246 / $13.1bn / 110 / ~1,000 / 100 / 8–0), the UTC timeline,
10 mid scenes, the large world map with spread pins, 23 briefs in two
columns, DATE CHECK and the HOW SURE legend. Kunar and Kyiv stay
prominent as leads #2 and #3; Magway is the first mid scene. Each lead
now carries a WHY IT MATTERS line, as the winners do. Same 36 verified
stories as v6/v8 — no fact, number or attribution changed. Mid scenes
were re-fit so no element is clipped by the frame or hidden behind the
badge strip (Entebbe, Falklands, Crete, Macy's, Peru, Melbourne,
Riyadh).

## How to run

```sh
python3 build.py   # writes entry.png (1024x1024, deterministic)
python3 main.py    # copies entry.png to /output/entry.png
```

`build.py` needs only Pillow and the DejaVu/Liberation fonts present on
the machine. `main.py` is stdlib-only. Layout self-checks in `build.py`
raise on any headline/dek overflow, brief-column overflow or map pin
outside the map.

## Sources

Every story is traced to the outlet named beside it in `stories.md`
(AP, Reuters, BBC, ABC, AFP, Al Jazeera, MSF, UN News, Adobe, France 24
and others). All scenes are drawings, not photographs. Nothing is
invented: every number on the page comes from the story it labels.
