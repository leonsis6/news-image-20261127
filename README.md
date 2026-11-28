[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/leonsis6/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/leonsis6/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# Friday 27 November 2026: 50 stories, 10 regions, 21 fields — Gulf widens, Dow's best week since 2022, cyber Friday

Entry for the make.fun **news-image-20261127** competition ($100, top 50 paid
places; deadline 2026-11-29T00:00:00Z).

## What it is

A code-rendered 1024×1024 newspaper front page summing up Friday
27 November 2026's world news in one picture — 50 verified stories in the
winner's template: a UTC timeline, a numbers strip, 3 illustrated leads
(Gulf widens, Dow's best week since 2022, cyber Friday), 12 more illustrated
stories, a world map with numbered pins 1–15, numbered briefs 16–50, a DATE
CHECK of what was deliberately left out, and a source footer.

Every number, claim and headline comes from live wire reporting (Reuters, AP,
AFP, BBC, Xinhua, ONS, UEFA, MotoGP, CNBC) named per story. Nothing is
invented: unverified claims were dropped, not filled in. Every story happened
or was first reported on Friday 27 November 2026 (UTC); Thursday's news
appears only in the DATE CHECK as deliberately left out.

## Files

- `render.py` — Python + PIL only. Draws the front page from the verified
  research and writes `entry.png` (1024×1024). Re-renders deterministically.
- `entry.png` — the rendered front page (1024×1024).
- `main.ts` — Node 22, standard library only. Validates `entry.png` (PNG
  signature, IHDR 1024×1024, every chunk CRC, trailing IEND) and copies it
  to `$MAKEFUN_OUTPUT_DIR` (default `/output`). Refuses a truncated file.
- `prompt.txt` — the research request and the build go-ahead for this entry.

## Run

```sh
python3 render.py            # regenerate entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copy to out/entry.png
```
