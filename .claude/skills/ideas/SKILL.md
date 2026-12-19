---
name: ideas
description: Boba Index shop scout. Find DFW boba shops not yet on the leaderboard, check them against primary sources, score them on the 5 criteria and pitch the top 5 as next-episode candidates. Use for "scout the next shop", "where should I go next", "next episode ideas".
---

# Shop scout (ideas step)

## Read first, in this order
1. `<data>/boba_index_learnings.md`: every entry's `For ideas:` line, the Analyst readout `For ideas`, and the prediction bias. Cite entry IDs (`L001`) in each pitch.
2. `pipeline/channel.md`: format menu, elimination criteria, banned topics.
3. `<data>/boba_index_idea_sheet.csv`: don't re-add a shop; update its row instead.
4. The leaderboard (shops already reviewed are out):
   `python -c "import boba_index as bi; print(bi.leaderboard(bi.load_drinks())[['shop_name','city']])"`
   If there is no `.env`, use the shops in `<data>/boba_index_videos.csv`.

## Where to look
- Area: Plano, Carrollton, Richardson, Frisco, Allen, Addison, Farmers Branch, Lewisville, Dallas (north). About 30 minutes' drive from Plano or Carrollton at most.
- Public pages only: search results, the shop's own site and online-ordering menu, review pages (Google Maps, Yelp) as **secondary** sources. No sign-ins, no forms.
- Search queries contain only shop names, cities and boba words: never the creator's name, handle or email.

## For each candidate (one idea-sheet row)
| Field | Rule |
|---|---|
| `classic_milk_tea`, `menu_price_pre_tax`, `size_oz` | From the shop's own menu or ordering page only. Blank if not found. |
| `price_source_url`, `price_checked` | The page and today's date. |
| `est_price_w_tax_rough` | menu price × 1.0825, labeled rough math. |
| `est_cents_per_oz_rough` | rough math; also note the value score it would give: `20 - (¢/oz - 30)/2`, clamped 0-20. |
| `rating`, `review_count`, `rating_source_url`, `rating_checked` | As shown on the page, dated. |
| `hours_note`, `parking_note` | For planning the shoot only; never copied into post copy. |
| `chain` | yes/no and number of DFW locations if known. |
| `format` | `F1` only for now (F2-F4 are on hold until 15-20 F1 episodes). |
| 5 criteria columns | `1` or `0` each: searched noun, stake, frame 1, primary source, ceiling. `criteria_score` = sum. |
| `status` | `idea` → `shortlist` (4-5/5 and logistics OK) → `picked` (creator only) → `shot` → `posted`, or `cut` with a reason in `pitch`. |
| `learnings_cited` | Entry IDs used. |
| `pitch` | One line, with the stake. E.g. "Could take #1: the only DFW shop that cooks pearls every 30 min (menu page)." |

Never write `picked`: only the creator picks.

## Ranking
Sort shortlisted rows by `criteria_score`, then by how strong the stake is against the current #1, then by drive time. Correct for prediction bias from the Analyst readout (if pitches have been too optimistic, say so).

## Report (end of every run)
- Top 5 pitches: shop, city, format, stake, rough value score, sources with dates, learnings cited.
- Rows added / updated / cut (counts).
- Missing numbers (blank fields) and why.
- Open questions for the creator (e.g. "Is Frisco too far?").
