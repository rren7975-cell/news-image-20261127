# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/rren7975-cell/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/rren7975-cell/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image that sums up Friday 27 November 2026: a 1024×1024 newspaper front page, "The World in One Day", with three lead stories, thirty briefs, a seventeen-item "Also on 27 November" strip, a schematic world map with ten pins, a six-item UTC timeline and an explicit date check — fifty stories in all, across ten regions, with thirty-four drawn pictures (three lead scenes, thirty pictograms and the map).

Date discipline: only events that happened, or were first reported, on 27 November are shown. The Cairo tanker crash (31 dead), the Bangkok refinery fire, the Macy's parade postponement, the India tariff announcement and the Ramaphosa court win are all 26 November and are excluded — only the 27 November detention of the Cairo driver counts.

## How to run it

```sh
python3 render.py   # redraws entry.png from the story tables (PIL only)
python3 main.py     # validates the PNG and copies it to /output/entry.png
```

`main.py` uses only the Python standard library. It walks every PNG chunk and checks each chunk's CRC (so a flipped byte anywhere is caught, not just a cut-off tail), requires IHDR first and once, verifies the 1024×1024 IHDR, requires IEND to be the last thing in the file, decodes the joined IDAT stream to prove the picture itself is intact, and enforces the ≤1 MiB limit. It then copies `entry.png` to `/output/entry.png`, re-inspects the copy, checks its SHA-256 matches, and runs the whole delivery a second time — the bounty runs the program twice and requires identical bytes. No network, deterministic (same bytes every run).

## What the image shows

- **Leads:** Zelenskyy warns of an imminent Russian attack on Ukraine's power grid; the EU summit splits over a €45–49bn Ukraine loan on day two; UK net migration falls to 77,000, the lowest since 1997.
- **Map:** ten pinned places — Kyiv, Brussels, London, Riyadh, Cairo, Bogotá, Mexico City, New Delhi, Jakarta, Beijing.
- **Briefs:** thirty stories across North America, Latin America, Europe, the Middle East, Africa, South Asia, East Asia and Southeast Asia, each with its own pictogram.
- **Also:** seventeen more 27 November items, from the TSMC Arizona visit to the South Africa flood clean-up.
- **Timeline:** the day as reported (UTC), 02:52–03:53.
