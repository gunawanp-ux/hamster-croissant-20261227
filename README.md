# The Great Croissant Rescue

[![make.fun](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
![Rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/gunawanp-ux/hamster-croissant-20261227/rank.svg) ![Reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/gunawanp-ux/hamster-croissant-20261227/reward.svg)

A wordless illustration: one tiny hamster, cheeks puffed, eyes squeezed
shut, sweat flying, hauling a croissant many times its size across a cozy
kitchen table with a rope harness. The crumb trail and scrape marks show
how far the rescue has already come; the giant mug and jam jar set the
scale. Not a single word in the frame.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024x1024)
ENTRY_OUT=preview.png python3 main.py
```

Pure Python standard library: hand-written primitives (rotated ellipses
for the croissant's flaky segments, polygons, curves) rendered at 2x
supersampling and encoded as PNG via `zlib`/`struct`. Deterministic,
no network, no randomness.
