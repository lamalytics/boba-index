# Boba Index production kit

Faceless POV Shorts ranking boba shops across the US.
Boba Index = pearls /30 + tea /30 + sweetness /20 + value /20. A score of 90+ gets **Certified!**

## What's here
| Path | What it is |
|---|---|
| `boba_index.py` | Validate a drink, save it, rank every shop (national + metro) |
| `render.py` | Scorecard frames + leaderboard end card as transparent PNGs *(built once a theme is picked)* |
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

## Good to know
- Free Supabase projects **pause after ~7 days with no activity**. Unpause in the dashboard; no data is lost.
- Never commit `.env`. It's already in `.gitignore`.
- Run tests: `pytest -q`
