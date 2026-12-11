# Boba Index Production Kit Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A reusable kit (Supabase table, Python data module, PNG overlay renderer, episode script template) for Boba Index Shorts.

**Architecture:** Supabase `public.drinks` is the source of truth (generated columns + check constraints). `boba_index.py` holds plain pandas functions: load, validate, add, rank. `render.py` turns a DataFrame row into transparent 1080x1920 PNGs with Pillow. The CSV path mirrors Supabase for offline use and for tests.

**Tech Stack:** Python 3.11+, pandas, Pillow, supabase-py, python-dotenv, pytest. Supabase Postgres 17.

**Spec:** `docs/2026-12-11-production-kit-design.md`

## Global Constraints
- Index = pearls_30 + tea_30 + sweetness_20 + value_20; ranges 0-30, 0-30, 0-20, 0-20.
- `CERTIFIED_THRESHOLD = 90` and `LEADERBOARD_DRINK = "control"`: single settings in `boba_index.py`.
- drink_role ∈ {control, signature}.
- National rank plus metro rank; a shop = (shop_name, city, state).
- PNGs are 1080x1920 RGBA with a transparent background.
- No real scores in the repo. Test data lives in pytest tmp dirs only.
- No classes (Brian prefers plain functions).
- The secret key only lives in `.env`, which is git-ignored.

## Review Focus
1. Shop name typed with different case or spacing ("ShareTea " vs "Sharetea") → treated as one shop.
2. Shop with only a signature row → left off the leaderboard, no crash.
3. Shop revisited (two control rows) → the latest `shoot_date` counts.
4. Tied Index → same rank (`method="min"`).
5. Long shop name → the font shrinks to fit the card width.
(Also: empty log → empty leaderboard, and the end card renders with fewer than 5 shops.)

---

### Task 1: Supabase project and schema
**Files:** Create `supabase/migrations/001_drinks.sql`
**Produces:** table `public.drinks` with the columns of `COLUMNS` (Task 2) plus `id bigint identity`, `created_at timestamptz default now()`.
- [ ] Create project `boba-index`, org `mogtmtdpxkcnqtlppkdd`, us-east-1; wait for ACTIVE_HEALTHY.
- [ ] Apply migration: generated `price_per_oz = round(price_usd/size_oz, 3)` and `boba_index = pearls_30+tea_30+sweetness_20+value_20`; check constraints for score ranges, drink_role, size_oz > 0, price_usd >= 0; RLS on, no policies.
- [ ] Verify: inserting pearls_30=35 fails with a check violation; a valid insert returns boba_index 83 for 27/24/17/15; delete the test row; table is empty again.
- [ ] Run security advisors; expect no "RLS disabled" error.

### Task 2: Data module `boba_index.py`
**Files:** Create `boba_index.py`, `tests/test_boba_index.py`, `requirements.txt`, `.gitignore`, `.env.example`, `data/boba_index_log.csv` (header only)
**Produces:**
- `COLUMNS: list[str]` (input columns, in CSV order)
- `validate(row: dict) -> dict`: raises `ValueError` naming the bad field; returns the row with the shop name tidied (strip + collapse spaces) and `price_per_oz`, `boba_index` added
- `add_drink(row: dict, source="supabase", csv_path=CSV_PATH) -> dict`
- `load_drinks(source="supabase", csv_path=CSV_PATH) -> pd.DataFrame` (adds `certified`)
- `leaderboard(df: pd.DataFrame) -> pd.DataFrame` with columns shop_name, city, state, metro, boba_index, certified, national_rank, metro_rank, episode_no
- `export_csv(df, path) -> Path`
- [ ] Tests: `validate` rejects pearls 31, value -1 and role "dessert"; computes 83 and 0.271 for 27/24/17/15 at $6.50/24 oz; add+load round trip via CSV; certified True at 90 and False at 89; Review Focus 1-4 plus empty log.
- [ ] Run tests → FAIL; implement; run → PASS; commit.

### Task 3: Renderer `render.py`
**Files:** Create `render.py`, `tests/test_render.py`
**Consumes:** `load_drinks`, `leaderboard`, `CERTIFIED_THRESHOLD`
**Produces:** `render_stamp(out) -> Path`, `render_scorecard(drink: dict, out_dir) -> list[Path]` (5 frames: `01_pearls.png` … `05_index.png`), `render_leaderboard(board: pd.DataFrame, highlight: tuple[str,str,str], out) -> Path`
- [ ] Tests: 5 files, each 1080x1920 RGBA, corner pixel alpha 0; stamp region differs between a 92 row and an 83 row only on frame 5; leaderboard renders with 2 shops; a 40-character shop name doesn't raise and fits inside the card.
- [ ] FAIL → implement (dark card, brown/cream, DejaVu Sans Bold) → PASS; render a mockup with made-up numbers to the scratchpad for Brian; commit.

### Task 4: Episode template and README
**Files:** Create `templates/episode_script.md`, `README.md`
- [ ] Template: the 0-2 / 2-7 / 7-22 / 22-27 / 27-30 s running order, `[PLACEHOLDER]` slots, title pattern `Boba Index: <Shop>, <City> <ST>. Certified?`, hands-only shot list.
- [ ] README: setup (pip, `.env` with SUPABASE_URL + SUPABASE_SECRET_KEY), a 6-line usage example, how to unpause the free project.
- [ ] Full `pytest` run passes; commit.
