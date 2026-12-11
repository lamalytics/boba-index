# Boba Index production kit

Faceless POV Shorts ranking boba shops across the US.
Boba Index = pearls /30 + tea /30 + sweetness /20 + value /20. A score of 90+ gets **Certified!**

## What's here
| Path | What it is |
|---|---|
| `boba_index.py` | Validate a drink, save it, rank every shop (national + metro) |
| `render.py` | Speed Gauge scorecard frames + leaderboard end card (transparent PNGs). `PALETTE` setting: brown_sugar, matcha, taro, thai_tea, milk_ink |
| `motion.py` | 30 s animated overlay timed to the script: `overlay_alpha.mov` + `overlay_greenscreen.mp4` |
| `thumbnail.py` | Cover image from a still: "CERTIFIED?" tease, never shows the score |
| `docs/recording-guide.md` | A+B rig shoot plan, framing rule, voiceover setup |
| `templates/episode_script.md` | 30-second running order, VO lines, shot list |
| `supabase/migrations/001_drinks.sql` | The `drinks` table (already applied to the `boba-index` project) |
| `data/boba_index_log.csv` | Offline copy / backup of the log (headers only to start) |

## Setup (once, on your laptop)
```bash
pip install -r requirements.txt
cp .env.example .env    # then paste the SECRET key from Supabase > Project Settings > API keys
```

## Log a drink and see the leaderboard
```python
import boba_index as bi
bi.add_drink(dict(episode_no=1, shoot_date="2026-12-14", state="TX", metro="DFW", city="Plano",
                  shop_name="<shop>", drink_role="control", drink_name="Classic Milk Tea",
                  size_oz=24, price_usd=6.50, sugar_level="50%", ice_level="regular",
                  pearls_30=None, tea_30=None, sweetness_20=None, value_20=None))  # <- fill in your real scores
board = bi.leaderboard(bi.load_drinks())
board.head(10)
```
- Offline? Add `source="csv"` to `add_drink` and `load_drinks`.
- A bad score (e.g. `pearls_30=35`) raises an error, and the database rejects it too.
- Settings at the top of `boba_index.py`: `CERTIFIED_THRESHOLD = 90`, `LEADERBOARD_DRINK = "control"`.
- Or tell Claude your scores and it adds them through the Supabase connector.

## Make the overlays for an episode
```python
import render, motion, thumbnail
render.render_episode(1)          # overlays/ep001/01_pearls.png ... 06_leaderboard.png
motion.render_motion_episode(1)   # overlays/ep001/overlay_alpha.mov + overlay_greenscreen.mp4
# thumbnail: export a still from your hold shot first
thumbnail.render_thumbnail("still.jpg", drink_row_dict, "overlays/ep001/thumbnail.jpg")
```
Needs `ffmpeg` installed for motion (`brew install ffmpeg` on a Mac).

## Good to know
- Free Supabase projects **pause after ~7 days with no activity**. Unpause in the dashboard; no data is lost.
- Never commit `.env`. It's already in `.gitignore`.
- Run tests: `pytest -q`
