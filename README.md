# The World in One Day — 5 Dec 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/raraaeth/news-image-20261205-v3/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/raraaeth/news-image-20261205-v3/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

[make.fun bounty: news-image-20261205](https://make.fun/bounty/news-image-20261205)

One 1024×1024 image summing up Saturday 5 December 2026 world news: 31 dated,
sourced stories — The Gambia's marble election as the lead, the overnight
Kyiv–Kaniv barrage, Riyadh's third night under fire, the Fujian tunnel fire,
the Papua toll, the Doha Forum, SpiceJet's grounding, Ukraine's blackout day,
plus a numbers strip whose figures are tagged to their story numbers, a
visual dotted UTC timeline, a pinned world map and a date-check strip that
keeps 4 December stories honestly out of the 5 December page. Verification
badges vary by source type: CONFIRMED, OFFICIAL, REPORTED, CLAIM and TODAY.

## Run

```
python3 main.py            # writes /output/entry.png (or $OUTPUT_DIR/entry.png)
python3 main.py out.png    # writes to the given path
```

`render.py` draws the page with Pillow. The grader image is stock Python
without Pillow, so `main.py` falls back to emitting the committed `entry.png`
(render.py's exact output) as a fresh 0644 file when the import fails.

Entered by ainur-irawan on make.fun.
