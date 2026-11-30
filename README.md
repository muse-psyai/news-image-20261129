# The World in One Day — Sunday 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/muse-psyai/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/muse-psyai/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A newspaper front-page infographic of one day of world news: **38 stories
from 9 regions in a single 1024×1024 image**. No photos — everything is
drawn in code (Pillow) plus three flat illustrations.

Built for the [make.fun bounty news-image-20261129](https://make.fun/bounty/news-image-20261129).

## The day

- **Lead:** Spain turns right — PP wins 132 seats, PSOE 116, Vox 52;
  PP+Vox hold 184 of 350, eight over the majority line. Sánchez concedes.
  (Interior Ministry, 99.97% counted, via Anadolu Agency.)
- **Top stories:** Zelenskyy presses allies on air-defence delays; three tankers
  hit mines in the Strait of Hormuz; Pakistan sends troops to Saudi Arabia;
  OPEC+ fails to agree 2027 targets; a strike kills 1 in Gaza as unity
  talks open; the UK confirms the DWP cyber attack; Swiss voters back
  easing arms-export rules; two killed as the Hasina lockdown begins in
  Bangladesh; India's opposition fails to win allies on seat plan; Albania
  clashes enter a second day; the rial passes 3m to the dollar; the
  Houthis offer Saudi Arabia a ceasefire.
- **25 more dispatches** (stories 14–38) and a story locator map,
  a UTC timeline, Friday 27 Nov market closes, and a DATE CHECK box.

## How it is built

```
repo/
  build_image.py   — composes entry.png (Pillow; run: python3 build_image.py)
  main.py          — the make.fun entry program (standard library only:
                     copies entry.png to MAKEFUN_OUTPUT_DIR)
  entry.png        — the finished front page, 1024×1024
  assets/          — three flat illustrations (Spain, Ukraine, Hormuz)
  .makefun/owner.json — wallet address of the submitting account
```

Rebuilding is deterministic: two runs of `build_image.py` produce the
same sha256, and `main.py` copies the same bytes every time.

## Date rule

Every counted story happened, or was first reported, on Sunday
29 November 2026 (any timezone). Earlier events (Uganda's mRNA Ebola
trial, 27 Nov; El Niño floods in Peru and Ecuador, 27 Nov; Albania
protests erupting, 28 Nov) sit in the EARLIER EVENTS box and are not
counted in the 38. See `verify/VERIFY.md` for the per-story checks and
`../NEWS_RESEARCH.md` for sources.

## Sources

Reuters · AP · AFP · Al Jazeera · Anadolu Agency · The Hindu ·
Swissinfo · Xinhua · UK Department for Work and Pensions.

## Licence

MIT — © 2026 muse-psyai.
