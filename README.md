# Boba Index production kit

Faceless POV Shorts ranking boba shops across the US.
Boba Index = pearls /30 + tea /30 + sweetness /20 + value /20. A score of 90+ gets **Certified!**

## What's here
| Path | What it is |
|---|---|
| `boba_index.py` | Validate a drink, save it, rank every shop (national + metro) |
| `render.py` | Speed Gauge scorecard frames + leaderboard end card (transparent PNGs). `PALETTE` setting: caramel (default, matches the channel art), brown_sugar, matcha, taro, thai_tea, milk_ink |
| `motion.py` | 30 s animated overlay timed to the script (31.5 s on Episode 1, with the rules card): mission tagline, stop chip, scorecard, leaderboard. `overlay_alpha.mov` + `overlay_greenscreen.mp4` |
| `brand/` | Channel art (logo options, banner, watermark, Instagram/TikTok avatar in `brand/social/`) from `brand/make_brand.py`, plus `channel-identity.md`: description, keywords, category |
| `docs/launch-kit.md` | Handles, bios and the sign-up checklist for YouTube, Instagram and TikTok |
| `drive_sync.py` | Copies an episode's finished files into the Google Drive folder |
| `post_copy.py` | Post copy for each Short (YouTube title options, description, tags, TikTok/Reels caption, pinned comment) built from the database row, plus a checker. Rules: `templates/post_copy.md`; output: `posts/` |
| `thumbnail.py` | Cover image from a still: "CERTIFIED?" tease, never shows the score |
| `docs/recording-guide.md` | A+B rig shoot plan, framing rule, voiceover setup |
| `templates/episode_script.md` | 30-second running order, VO lines, shot list |
| `supabase/migrations/` | `001` the `drinks` table, `002` lineage + audit history (both applied to the `boba-index` project) |
| `data/boba_index_log.csv` | Offline log, created on first offline add. Not committed to git. |

## Setup (once, on your laptop)
```bash
pip install -r requirements.txt
cp .env.example .env    # then paste the SECRET key into BOBA_SUPABASE_SECRET_KEY
                        # (Supabase > Project Settings > API keys)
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
- Offline? `add_drink(..., source="csv")`, then back home run `bi.sync_csv_to_supabase()`. It uploads only rows not yet synced, so running it twice is safe.
- A bad score (e.g. `pearls_30=35`) raises an error, and the database rejects it too.
- Settings at the top of `boba_index.py`: `CERTIFIED_THRESHOLD = 90`, `LEADERBOARD_DRINK = "control"`.
- Or tell Claude your scores and it adds them through the Supabase connector (`source='mcp'`).
- Running the same `add_drink` twice won't create a duplicate. You get the existing row back with `duplicate=True`.

## Make the overlays for an episode
```python
import render, motion, thumbnail
render.render_episode(1)          # overlays/ep001/00a_tagline.png, 00b_stop.png, 00c_rules.png (Ep 1 only), 01_pearls.png ... 05_index.png,
                                  # 05b_verdict.png (if verdict_line is logged), 06_leaderboard.png
motion.render_motion_episode(1)   # overlays/ep001/overlay_alpha.mov + overlay_greenscreen.mp4
                                  # rules=True/False overrides the Ep-1-only "how it's scored" card
# thumbnail: export a still from your hold shot first
thumbnail.render_thumbnail("still.jpg", drink_row_dict, "overlays/ep001/thumbnail.jpg")
```
Needs `ffmpeg` installed for motion (`brew install ffmpeg` on a Mac).

## Cloud copy of every asset (Google Drive)
Drive folder: [**Boba Index**](https://drive.google.com/drive/folders/1HfFDTW5YycCP-2bhmFLbTi0K0ZX6DyjC), owned by the Google account that holds the Fly the Ranks folder.
```
Boba Index/
  Branding/      logo, banner, watermark, avatar_1080.png, channel-identity.md
  Launch kit/    launch-kit.md
  Episodes/
    001 ChaHalo Plano TX/
      final/     the exported video, captions (.srt), cover.jpg
      overlays/  overlays/ep001/*
      post-copy.md
      raw/       camera footage (drag in by hand)
```
One-time setup: install [Google Drive for Desktop](https://www.google.com/drive/download/) and sign in with that account. Drive then appears as a folder on the Mac, so syncing is a plain copy (no API keys).
```bash
python drive_sync.py 1 --final ~/Movies/ep001_final.mp4 --captions ~/Movies/ep001.srt   # one episode
python drive_sync.py 2 --name "Shop Name City ST" --final ...                         # new episode: name its folder once
python drive_sync.py --brand                                                         # refresh Branding/ + Launch kit/
```
Only new or changed files are copied, so running it again is safe. If it can't find the folder, set `BOBA_DRIVE_DIR` to its path.

## Data lineage (where every number came from)
Each drink row carries:
| Column | Meaning |
|---|---|
| `drink_uid` | Same date + shop + city + state + role → same id. Stops duplicates. Computed in Python **and** by a database trigger. |
| `source` | `python`, `csv_sync`, `mcp`, `dashboard` or `unknown`: who wrote it |
| `ingested_by`, `ingest_batch_id` | Computer user and run id that added it (offline rows keep their original batch id when synced) |
| `created_at`, `updated_at` | When it was added and last changed (Supabase) |
| `certified`, `threshold_at_scoring`, `rubric_version` | The verdict **as judged when scored**. Changing `CERTIFIED_THRESHOLD` later doesn't rewrite past verdicts. |

Every insert, update and delete in Supabase is also copied to **`drinks_history`** (old and new row as JSON, who and when). That table is append-only: it can't be edited or deleted.
The database also tidies text (trims spaces, uppercases state) for every writer, so dashboard or MCP rows match Python rows.

```sql
-- what changed for one drink?
select changed_at, op, changed_by, old_row->>'pearls_30' as before, new_row->>'pearls_30' as after
from drinks_history where drink_id = 1 order by history_id;
```

## Security
- Only `BOBA_SUPABASE_URL` / `BOBA_SUPABASE_SECRET_KEY` are read, and the `.env` file wins over shell exports. The URL must be the boba-index project, or the code refuses.
- The placeholder value and publishable/anon keys are rejected with a clear message.
- `.env*` files (except `.env.example`) and `data/*.csv` are git-ignored.
- CSV text that starts like a spreadsheet formula (`= + - @`) is saved with a leading `'` and restored on load.

## Good to know
- Free Supabase projects **pause after ~7 days with no activity**. Unpause in the dashboard; no data is lost.
- Never commit `.env`. It's already in `.gitignore`.
- Run tests: `pytest -q`
