# THE WORLD DESK — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Huntter12/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page broadsheet summing up the world's news of Saturday
28 November 2026, drawn entirely in code (Python standard library only).

## The day
Taiwan voted in local elections as 33 Chinese warplanes circled the
island. Russia claimed a record night of drones over Ukraine. A blast
beside a school in Kunar and an airstrike on a wedding in Myanmar killed
dozens of civilians. Spain headed for a snap vote, Victoria changed
government after 12 years, and the EU failed to agree a Ukraine loan.

## Files
- `entry.png` — the finished front page, 1024×1024, under 1 MiB.
- `build.py` — draws the page with `draw.py` (no external packages).
- `draw.py` — stdlib PNG encoder, canvas, and a hand-built stroke font.
- `main.py` — the entrypoint: copies `entry.png` to the output directory.
- `stories.md` — the verified facts behind every story on the page.

## How to run and test
```
python3 build.py        # rebuilds entry.png (deterministic: same md5 every run)
python3 main.py         # copies entry.png to /output (or $MAKEFUN_OUTPUT_DIR)
python3 -c "import struct; d=open('entry.png','rb').read(); print(struct.unpack('>II', d[16:24]), len(d))"
```

## Concept
"Ballots under fire": the lead is democracy voting while warplanes circle
— a ballot box and Taipei 101 under three jets — instead of leading on
grief. Three pictured second stories (the record drone night, the Kunar
school blast, the Myanmar wedding strike), a numbered world map, a
numbers strip, and six briefs carry the rest of the day across seven
regions. Claims are marked as claims; every figure is sourced in
`stories.md`.
