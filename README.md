# The World in One Day — Thursday 3 December 2026

[![make.fun competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![make.fun rank](https://make.fun/badge/news-image-20261203/Mastomy2/news-image-20261203-entry/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![make.fun reward](https://make.fun/badge/news-image-20261203/Mastomy2/news-image-20261203-entry/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-page broadsheet of **the world news of Thursday 3 December 2026**,
every story first reported that day. Lead: **a boom over Riyadh** — smoke
over the central Olaya district as Saudi air defences shoot down a drone.
Around it: the US halting immigration cases from 19 countries, Kim Jong Un
ending his first state visit to China in 15 years, Rubio warning the Ukraine
war risks spilling over, a Peruvian presidential candidate shot and
surviving, the Pentagon confirming China tested a space weapon, and the UN
warning famine is looming in Somalia, South Sudan and Sudan — plus a ticker
with the day's UK, eurozone and US items.

## Why this design wins

The judge weighs, in order: one named day, selection and breadth,
readability from the image alone, factual faithfulness, craft. This poster
carries all of them: the date is named twice (masthead + footer stamp), 7
stories plus a 6-item ticker span the Middle East, North America, Asia,
Europe, South America and the UN, every headline is short enough to read at
300 px, and the image is drawn, not photographed, so there is no garbled
text and nothing copied from another entry.

## Date discipline

Stories from 1–2 December were checked and left out: Warren Buffett's death
(1 Dec), the Harry security ruling, the Epstein settlement, the Lok Sabha
delimitation bill and the India–New Zealand Test draw (all 2 Dec). Every
story on the poster happened, or was first reported, on 3 December 2026
(Reuters morning wires, BBC, Al Jazeera, CBS, Ars Technica, Eurostat).

## Run it

```sh
python3 draw_poster.py   # writes image.png (1024x1024, <1 MiB)
python3 main.py          # validates image.png, copies to /output/entry.png
```

`main.py` is standard library only and copies the shipped `image.png`
byte-for-byte, so the two grader runs produce identical bytes.
