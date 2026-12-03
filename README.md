# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/nothingwin/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/nothingwin/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-day newspaper front page for the [make.fun news-image-20261203](https://make.fun/c/news-image-20261203) bounty: 13 main stories, 17 more inside, 30 stories in total — every one happened or was first reported on Thursday 3 December 2026.

## What it is

A flat-illustration front page (1024×1024 PNG): navy masthead, a "Thursday in Numbers" strip, three big illustrated stories, a grid of ten more, a world map with numbered pins 1–13, the "Also on Thursday — 17 more" list, and a red footer naming four stories that were *not* 3 December and were left out on purpose. All scenes are drawn with Pillow vector primitives — no photographs, no downloaded assets, system fonts only.

## How to run

```sh
python3 render.py            # renders entry.png (1024x1024, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/
```

`main.ts` (Node 22, stdlib only) refuses with a stderr message if the picture is over 1 MiB or 1024×1024.

## Determinism

`render.py` uses no randomness, no timestamps, and a fixed drawing order — running it twice produces byte-identical PNGs.
