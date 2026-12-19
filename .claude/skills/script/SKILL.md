---
name: script
description: Boba Index script step. Before the shoot, write the shot list; after the creator gives scores and notes, write the timed VO script, 5 scored hooks, the fact check and the hook-log row, with the approval line pending. Use for "shot list for Ep N", "write the script", "VO script".
---

# Script step

## Read first
1. `<data>/boba_index_learnings.md`: Script notes, Running tests, every `For scripts:` line.
2. The last 3 rows of `<data>/boba_index_hook_log.md`.
3. `pipeline/channel.md` (voice file, rubric) and the `video` skill (structure, motto).
4. The drink row, if it exists: `bi.load_drinks()` filtered to the episode. Otherwise the creator's numbers as the producer passed them.
5. The previous episode's `_vo.md` (or `vo-script.md` for Ep 2) as the model.

## A. Before the shoot: `boba_index_NNN_shotlist.md`
- Order: classic milk tea (control), **50% sugar**, regular ice unless the shop says otherwise. Clear cup if offered.
- Shots (hands and drink only; 3 takes of each):
  1. Frame 1 concept A/B/C (3 options, e.g. pearls being scooped, straw punch, layered pour).
  2. Storefront, sign only, no people, mind window reflections.
  3. Cup in hand, upright, centred, label/sticker turned **away** (no names on cups).
  4. Straw in + pearls close-up; shake showing the tea colour.
  5. Cup on a plain surface, 5 s hold, for the score reveal and the cover.
  6. Receipt with the total (tax included) and size, for the fact check only. Never shown with a name.
- Notes for the creator to say right after tasting (in their own words): pearls, tea, sweetness at 50%, one-line verdict.

## B. After the shoot: `boba_index_NNN_vo.md`
Top of the file, exactly:
```
# Boba Index #NNN: <Shop>, <City> <ST>
**Approval:** pending
**Learnings applied:** L001 (hook-first leaderboard), ...
```
Then:
- **Logline** (one sentence) and **stakes** (can it beat #1 at <score>? can it hit 90?).
- **Creator's numbers:** size, price w/ tax, ¢/oz, the four scores and total, verdict. Copied from the creator's words or the drink row; nothing added. Missing → leave blank and list it in the report.
- **VO table:** `Time | On screen | Line`, in the structure from the `video` skill: hook (0-6 s, leaderboard with "?" row), storefront, cup + price chip, four pills, payoff (scorecard, "N SHORT OF CERTIFIED" / "Certified!"), end board, verdict, "Where should we go next?". About 2.5 words per second. Tasting lines use the creator's own words.
- **CTA:** "Where should we go next?"
- **Search line:** the 3 searches this Short should win (`<shop> <city>`, `<shop> boba review`, `<city> boba`).
- **Motto check:** "90+ gets Certified" placed 3 times.

## C. `boba_index_NNN_hooks.txt`
5 hook options. Score each 1-5 on specificity, stakes, curiosity, brevity (≤ 10 words), searched noun; total /25. The score is a tiebreaker, not a target. Mark the recommendation.

## D. `boba_index_NNN_fact_check.md`
| Claim | Value | Source | Checked | Status |
Every number and factual claim (price, size, tax, ¢/oz, rank, "made to order", previous #1 score). Status: `ok`, `rough math`, `blank`, or `creator to confirm`. Includes "I paid for my drink; not sponsored." as `creator to confirm` until the creator confirms it for this episode.

## E. Hook log
Add the left half of the row in `<data>/boba_index_hook_log.md` (Ep, shop, format, hook template, first line, frame 1, length).

## Approval rules
- Never write anything but `pending` on the approval line.
- If you change the script after approval in any way the creator did not ask for, set it back to `pending` and say so in the report.

## Report
Files written; checks (motto ×3, words-per-second per beat, all numbers sourced); open questions (missing scores, verdict, sponsorship); which hook you recommend and why.
