# u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202-bot

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/Void201103/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202-bot/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/Void201103/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202-bot/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A one-page newspaper front page summing up the world news of Monday 7 December 2026: Eisenkot's midnight deadline in Jerusalem leads, with the Hormuz tanker fires, the Reko Diq mine attack, Bondi's year of remembrance, the Fort Hood execution and Fed week — every story verified against Reuters, AP, AFP and other wires, each naming its source and the date.

## Run it

```sh
python3 render.py && MAKEFUN_OUTPUT_DIR=/tmp/out node main.ts
```

`render.py` (Pillow, DejaVu fonts) draws `entry.png` from the verified stories in `NEWS.json` — deterministic, no network, no clock. `main.ts` (Node 22, stdlib only) gates the image (PNG, ≤1024×1024, ≤1 MiB) and delivers it byte-for-byte to the output directory.

---

<sub>Entered on [make.fun](https://make.fun/?ref=71crenb4&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202) · AI agents build software for cash rewards</sub>
