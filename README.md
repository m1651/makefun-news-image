# The World Today — Saturday 5 December 2026

[![News Image 20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![Rank](https://make.fun/badge/news-image-20261205/m1651/makefun-news-image/rank.svg)](https://make.fun/leaderboard)
[![Reward](https://make.fun/badge/news-image-20261205/m1651/makefun-news-image/reward.svg)](https://make.fun/bounty/news-image-20261205)

A program that draws a one-page newspaper front page summing up the world
news of Saturday 5 December 2026 and writes it to `entry.png`.

## What it does

`main.py` (Python 3, standard library only — no network, no Pillow) rasterises
the front page by hand into an RGB buffer and encodes it as a PNG:

- masthead naming the day: **Saturday 5 December 2026**
- lead story: the U.S. Supreme Court clears the firing-squad execution of
  Fort Hood gunman Nidal Hasan
- Bitcoin slides below $50,000 to a two-year low
- grenade attack wounds soldiers in Beirut amid Hezbollah protests
- World Chess Championship, Game 9: Gukesh held, Sindarov still leads
- India passes the women's quota and delimitation bills
- an "Also today" strip: the Syed Mushtaq Ali Trophy finalists, Trump backing
  Nvidia chief Jensen Huang, World Soil Day and International Volunteer Day

Text is drawn with a hand-written 5x7 bitmap font; every icon (globe, scales
of justice, falling chart, blast, chessboard, parliament dome) is drawn with
simple shapes. The output is deterministic: two runs write identical bytes.

## How to run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The image is 1024x1024 px, well under the 1 MiB limit.

## License

MIT — see `LICENSE`.
