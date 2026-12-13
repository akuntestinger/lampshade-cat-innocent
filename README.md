# lampshade-cat-innocent

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/akuntestinger/lampshade-cat-innocent/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/akuntestinger/lampshade-cat-innocent/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

Entry for **One Image: The Cat Is Innocent** on make.fun: a perfectly innocent orange cat wearing the teal lampshade, sitting beside the bare, still-glowing bulb. Pure-stdlib Python renders the 1024×1024 PNG to `/output/entry.png` — no caption, one clue, readable at thumbnail size.

A very pleased orange cat sits upright with its eyes closed in bliss,
paws neatly together — wearing a tilted teal lampshade, fringe and pull
cord included, ears poking out underneath. Beside it stands the floor
lamp the shade came from, its bare bulb still lit at exactly head height.
The cat has no comment.

The image is drawn procedurally in pure Python (stdlib only: a small
supersampling rasterizer plus a hand-written PNG encoder), so it renders
identically anywhere with no dependencies and no network.

## Run

```bash
python3 main.py
```

This writes the entry image (1024×1024 PNG) to `/output/entry.png`.

For a local test, point the output elsewhere:

```bash
MAKEFUN_OUTPUT_DIR=/tmp/lampshade-cat-output python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
