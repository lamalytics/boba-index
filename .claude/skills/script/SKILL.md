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
- Start from the template `Episodes/boba_index_shotlist_template.md` (private episodes folder). Its 7 rules are standing creator rules (2026-12-20) and apply to every episode:
  1. **Frame 1 = action on the drink:** straw stab through the seal at the shop's table, interior behind it. Backup stab in the car.
  2. **Sound before voice:** 0 to about 1.5 s is the stab sound only.
  3. **No blur:** Portrait/Cinematic mode off; only names, plates and faces are hidden, in the edit.
  4. **Pearl money shot:** pearls pulled up the clear straw, or a tilt/swirl in the light (1.5 to 3 s, and the Pearls pill).
  5. **Clean stab audio:** phone close, quiet moment, 3 takes.
  6. **Storefront later:** 2 to 3 s cutaway at about 3 to 5 s, no people, mind reflections.
  7. **No people anywhere:** hands and drink only; inside, only the drink, tables and decor.
- Other shots: hero push-in (sharp) and cover still on the table; setting clips; first sip; price with the receipt (name covered, fact check only); all three thumbs (up, sideways, down), hand only, since the total isn't known yet.
- Include a "first 5 seconds" table: time, picture, sound, on-screen text.
- Notes for the creator to say right after tasting (in their own words): pearls, tea, sweetness at 50%, one-line verdict.

## B. After the shoot: `boba_index_NNN_vo.md`
Top of the file, exactly:
```
# Boba Index #NNN: <Shop>, <City> <ST>
**Approval:** pending
**Learnings applied:** ...
```
Then:
- **Logline** (one sentence) and **stakes** (can it beat #1 at <score>? can it hit 90?).
- **Creator's numbers:** size, price w/ tax, ¢/oz, the four scores and total, verdict. Copied from the creator's words or the drink row; nothing added. Missing → leave blank and list it in the report.
- **VO table:** `Time | On screen | Line`, in the structure from the `video` skill: stab sound with no VO (0 to about 1.5 s), hook question over the pearl shot (for example "Is <Shop> in <City> worth it?"), shop and city over the storefront cutaway (3 to 5 s), cup + price chip, four pills, payoff (total score, then the **catchphrase** with its thumb shot: "Certified!" at 90 or up, "Not Certified." under 90 with "N SHORT OF CERTIFIED" on screen), verdict, leaderboard last, "Where should we go next?". **No rules explanation** in the VO or on a card. Target 35 to 40 s. About 2.5 words per second. Tasting lines use the creator's own words.
- **CTA:** "Where should we go next?"
- **Search line:** the 3 searches this Short should win (`<shop> <city>`, `<shop> boba review`, `<city> boba`).
- **Motto check:** "90+ gets Certified" placed 3 times.
- **Catchphrase check:** add up the four scores. The line right after the total is "Certified!" with a thumb up at 90 or up, "Not Certified." with a sideways thumb at 70 to 89, and "Not Certified." with a thumb down under 70. For a total of 81 to 89, list the thumb as an open question until the creator confirms that range. If a score is missing, leave the line blank and ask.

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
