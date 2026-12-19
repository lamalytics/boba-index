---
name: review
description: Boba Index weekly review and analysis (Mondays). Read YouTube Studio, TikTok Studio and Instagram Insights read-only, log metrics and retention in the fixed schema, find the biggest leak and one change, update the hook log and learnings; then the analyst validates and computes the scoreboard. Use for "review Ep N", "how did the last Short do", "weekly review".
---

# Review step (reviewer, then analyst)

Run on Mondays (posts are weekly) for the latest episode that is at least 48 h old, and before the next episode's script and post copy.

## A. Reviewer: read the dashboards (read-only)
1. **Account check, on every platform, every time.** The creator's Chrome is signed in to more than one account. Before reading any number on a platform, open a neutral page (YouTube Studio dashboard, TikTok Studio home, Instagram profile) and read the handle shown. The expected handles are in `pipeline/channel.md`.
   - Right account → go on.
   - Wrong account → use that platform's own **account switcher** to pick the Boba Index account from the accounts already signed in (YouTube: avatar → Switch account; TikTok: profile → Switch account; Instagram: profile name → switch). Then check the handle again on the neutral page.
   - The Boba Index account isn't in the switcher, the switcher asks for a password or code, or the expected handle isn't confirmed → stop on that platform, read nothing, and report it. Never type credentials, never sign in or out, never add an account.
   - Log which handle each number was read from in `_review.md`.
2. After the review, leave each platform on the account it was on when you arrived, if you switched (say so in the report).
3. Read only. Never click Post, Edit, Reply, Heart, Pin, Delete, Settings or anything that changes the channel. Never sign in or out.
4. If the dashboards can't be read, use screenshots the creator sends; note `screenshot` as the source.
5. Per platform, read the metrics in `pipeline/metrics_schema.csv` (exact names only). Unreadable → leave it out and list it; never guess.
6. **Retention (YouTube):** read the curve at 0, 1, 3, 5, 10, 15, 20, 30 s and the end, `source = chart_read`. Note the second of the steepest drop.

## B. Reviewer: log
- Append rows to `<data>/boba_index_metrics_long.csv` and `<data>/boba_index_retention.csv` (plain numbers: `40.8`, not `40.8%`). Same-day re-read replaces the row.
- Add `post_date` and `length_s` to `<data>/boba_index_videos.csv` if missing.

## C. Reviewer: diagnose → `boba_index_NNN_review.md`
- Numbers vs the post-writer's prediction (rank at 1 d / 7 d).
- **Biggest leak:** the second most viewers left, and what was on screen and in the VO there (use `_vo.md`, `working/cues_vo.json`, `_captions.srt`).
- Check cheap blockers first: wrong file uploaded (watermarked download), cover not set, IG/TikTok eligibility notices, missing search words in the title.
- **One change** for the next episode (one variable only), with the metric it should move.
- **Title-swap call:** swap or keep (YouTube only, if stayed-to-watch is fine but views stall).
- Running test readout: compare with its win and loss lines; under 3 episodes it is a hint.
- Fill the right half of the episode's hook-log row and add a Script notes row in the learnings file.
- New or updated learnings entry: ID, date, status (hint/pattern), claim, evidence with numbers, snapshot dates and n, `For ideas:` and `For scripts:`. Propose a **rule** only when a pattern holds in 3+ episodes at different shops; the creator promotes it.

## D. Analyst (after the reviewer)
1. `python pipeline/analyst.py`. Validation must be clean before reading numbers; report every problem with its row.
2. Update `<data>/boba_index_learnings.md`'s **Scoreboard** and **Analyst readout** (numbers only, each with n):
   - `For ideas`: formats leading or slipping, search share (TikTok `search_pct`), prediction bias.
   - `For scripts`: retention at 3/5/10 s by hook template, drop at the payoff and at the CTA, average view duration, engagement per 1,000 views (likes + comments + shares), running-test readouts.
3. `python pipeline/analyst.py --charts` refreshes the public charts in `pipeline/charts/`. Charts may be public; the data files never are.
3. Never call a winner. Under 3 episodes per group: "hint".

## Report
Files written, the headline in 2-3 lines (one leak, one change), unreadable metrics, open questions.
