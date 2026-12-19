---
name: post
description: Boba Index post copy. Titles, description, tags, TikTok and Reels captions, pinned comment, cover text, a rank prediction and a re-check table, written for YouTube Shorts first. Use for "post copy for Ep N", "titles", "caption and hashtags".
---

# Post step

**Gate:** `boba_index_NNN_vo.md` `**Approval:**` must start with `approved by creator`. Otherwise stop.

The full rules live in `templates/post_copy.md`; `post_copy.py` builds and lints copy from the drink row. Use them when the row exists:
```python
import boba_index as bi, post_copy as pc
drink = pc.episode_drink(bi.load_drinks(), N)
copy = pc.build(drink); problems = pc.lint(copy, drink)
```
Then apply the house updates below (they are newer than `post_copy.py`). If the row isn't in Supabase yet, write by hand from `_vo.md` (as Ep 2 did) and say so.

## House updates (creator, Ep 2)
- **Title asks the hook question**, e.g. "Can Chicha San Chen beat our #1 boba? Carrollton TX". ≤ 60 characters; shop name in the first 40; never the score.
- Description line 2: `Boba Index <n>/100, <Certified / not Certified> (90+ gets Certified) · <¢/oz> ($<price> w/ tax · <size> oz)`.
- Sign-off and pinned comment: `Where should we go next? Drop a shop + city 👇`.
- Disclosure `Scores are my own opinion from my visit. I paid for my drink; not sponsored.` only once the creator confirms it for this episode; until then mark it **creator to confirm** at the top of the file.
- YouTube: exactly 4 hashtags `#boba #bubbletea #bobaindex #<city>boba`. TikTok/Reels: exactly 5, broad first: `#boba #bubbletea #bobatok #<metro>food #bobaindex`.
- Never: hours, "open now", a schedule promise, the creator's name, anything about staff.

## Files
- `boba_index_NNN_titles.txt`: 10 title options with character counts; flag any over 60 or with the shop after character 40.
- `boba_index_NNN_post_copy.md`:
  1. YouTube Shorts: recommended title + 4 alternates, cover text `CERTIFIED?`, description, tags (≤ 500 chars), search check (3 queries; every word appears in the title or the first 2 description lines).
  2. TikTok caption (2-4 lines) + 5 hashtags. 3. Instagram Reels caption + 5 hashtags.
  4. Pinned comment.
  5. **Prediction:** rank among the last 10 episodes by YouTube views at 1 day and 7 days, with one line of reasoning. Also add `pred_rank_1d` / `pred_rank_7d` to `<data>/boba_index_videos.csv`.
  6. **Re-check table:** | Fact | Value in the copy | Re-check if | e.g. price ("menu price changes by ≥ $0.25"), rank ("a new shop scores above it"), "made to order".
  7. Suggested post time (dated, one-off; e.g. "Sun Dec 21, ~11:30 am CT"), never a recurring promise.
- Public pages only (no sign-ins) if anything needs checking (shop name spelling, city).

## Report
Files, lint result (`pc.lint` or a manual pass on each rule), what still needs the creator (sponsorship line, title pick).
