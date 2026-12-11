# Boba Index production kit: design

Date: 2026-12-11. Status: draft, waiting for Brian's approval.

## Intent
A reusable kit so every Boba Index Short is made the same way: same scorecard, same stamp, same data log, one national leaderboard. The goal is YouTube Shorts growth. A consistent look means viewers know the channel in one second without seeing a face, and the data log covers the "boba data guy" angle.

## Decided by Brian
- Score: Boba Index out of 100 = pearls /30 + tea /30 + sweetness /20 + value /20.
- Order at each shop: control (plain boba milk tea) and signature drink.
- Score revealed at the end. "Certified!" is his own VO plus a stamp with a boba pearl in it.
- Faceless: hands and drink only.
- **National leaderboard** (Dec 11): every shop in the US is ranked on one list.
- Build the production kit first (option A, Dec 11).

## Approaches considered
| Approach | Trade-off | Picked? |
|---|---|---|
| A. Production kit (overlays, log, leaderboard script, script template) | Reusable in every episode; look decided along the way | **Yes** |
| B. Launch plan doc | Nothing usable on camera | No |
| C. Episode 1 package | Fastest single post, needs a shop picked | No |

## What gets built
```
boba-index/
├── data/boba_index_log.csv      # one row per drink, header only (no fake rows)
├── boba_index.py                # score, validate, leaderboard, render overlays
├── overlays/                    # generated PNGs, 1080x1920, transparent
│   ├── stamp_certified.png      # reusable stamp
│   └── ep001/                   # per-episode scorecard frames
├── templates/episode_script.md  # VO + shot list with placeholders
└── docs/
```

1. **Log CSV.** Schema from the context doc, plus `state` and `metro` columns (e.g. `TX`, `DFW`) so the national leaderboard can also say "#1 in DFW".
2. **`boba_index.py`** (plain functions + pandas, no classes):
   - `add_drink(...)` checks each part is in range, computes `price_per_oz`, `boba_index` and `certified`, then appends a row.
   - `leaderboard()` gives one row per shop ranked nationally, with its metro rank alongside.
   - `render_scorecard(episode_no)` writes 5 PNG frames for the reveal (pearls → tea → sweetness → value → Index + stamp), to drop into any editor (CapCut, Premiere).
   - `render_leaderboard(episode_no)` writes the end card: top 5 nationally with this shop highlighted.
3. **Episode script template**: the 30 s running order with `[PLACEHOLDER]` slots for shop, city, price and scores.

### Scorecard sketch (frame 5)
```
┌─────────────────────────┐
│  BOBA INDEX             │
│  Sharetea · Plano, TX   │
│  Pearls     ████████░ 27│
│  Tea        ██████░░░ 24│
│  Sweetness  ███████░░ 17│
│  Value      ██████░░░ 15│
│        83 / 100         │
│      [ CERTIFIED ◉ ]    │  ← only if ≥ threshold
└─────────────────────────┘
```
Numbers are made up, for illustration only.

## Data storage: Supabase (decided Dec 11)
- New free project **boba-index** in lamalytics's Org, us-east-1. This is the source of truth.
- Table `public.drinks`: the log schema plus `state` and `metro`. `price_per_oz` and `boba_index` are **generated columns**, so the database does the maths. **Check constraints** reject out-of-range scores (e.g. pearls 35) and roles other than control/signature.
- Security: RLS is on with no public policies, so nobody can read or write with the public key. `boba_index.py` on Brian's laptop connects with the project's secret key, kept in a git-ignored `.env`. Claude can also add rows through the Supabase MCP when Brian reads out his scores.
- `boba_index.py` loads rows into pandas with `load_drinks(source="supabase" | "csv")`. Ranking, Certified and rendering all happen in Python, so the logic lives in one place. `export_csv()` writes a backup copy.
- Free-plan caveat: the project pauses after about 7 days with no activity. Unpause it in the dashboard; no data is lost.
- This cloud workspace can't reach supabase.co from Python (network allowlist), so the Supabase code path is tested on Brian's laptop. Here it's tested through the MCP plus the CSV path.

## My calls (Brian can override)
- **Leaderboard scores the control drink.** It's the same order everywhere, which is the A/B logic. The signature score still gets logged and shown on screen. This is a single setting.
- **Certified threshold = 90.** Also a setting. Shops under it get no stamp and no special line.
- **Static PNG frames, not animated video.** They work in any editor. Animation can come later.
- **Style:** dark card, boba-brown and cream colours, bold sans font. I'll show one mockup with made-up numbers before rendering anything else.
- Title pattern: `Boba Index: <Shop>, <City> <ST>. Certified?`

## Non-goals
- No posting, scheduling or view-tracking automation.
- No AI voice, no face shots.
- No real scores invented. Rows only come from Brian.

## Still open (not needed for the kit)
Below-the-line treatment, scoring rubric anchors, control order spec (sugar/ice/size), channel handles, first shop.
