# Boba Index: channel file

The channel-specific half of the pipeline (blueprint section 11). Every agent and skill reads this first.
Change it only with the creator. Agents may propose a change in their report; they never edit this file.

## 1. Lane and audience
- **Lane:** one faceless POV Short per boba shop, scored on one fixed rubric, ranked on a national leaderboard that starts in Dallas–Fort Worth.
- **Audience:** boba drinkers in DFW (Plano, Carrollton, Richardson, Frisco, Dallas) deciding where to go next, and boba fans anywhere who like rankings.
- **Banned topics:** staff, owners or customers as people (looks, accents, service gossip); health or diet claims; food-safety accusations; "closed" or "open now" claims; comparisons that mock a shop; anything sponsored, comped or gifted unless it is disclosed (then the post copy changes and YouTube's paid-promotion box is ticked by the creator).

## 2. Voice file
- **Who we talk to:** one friend in DFW asking "is it worth going?".
- **Tone:** calm, specific, deadpan. One honest line per score. The verdict lands in one sentence.
- **Words we never use:** "insane", "game-changer", "best ever", "obsessed", "literally", "you won't believe", "smash that", "hidden gem" (unless the creator says it first).
- **Claims we never make:** a score the creator did not give; a tasting note the creator did not say; a price not paid or not read off the shop's own page; "open now", hours or wait times in post copy; "certified" for anything under 90; "sponsored" or "not sponsored" without the creator confirming it for that episode.
- **Fixed lines:** motto **"90+ gets Certified"**; catchphrase right after the total, **"Certified!"** at 90 or up and **"Not Certified."** under 90, with the thumb from the table in `CLAUDE.md`; disclosure **"I paid for my drink; not sponsored."** (only after the creator confirms it for that episode); sign-off **"Where should we go next?"**.

## 3. Platform order
1. **YouTube Shorts** (primary). Every decision (shop, hook, title, length, cover) is made for Shorts first.
2. **TikTok** (same cut, own caption and 5 hashtags).
3. **Instagram Reels** (same cut, own caption; handle not final yet).

**Accounts the reviewer must land on** (check on every visit, switch if needed; confirmed by the creator 2026-12-19): YouTube `@bobaindex`, TikTok `@bobaindex`, Instagram `@boba_index`. Any other handle is the wrong account.

## 4. Format menu
| Code | Format | Hook template | Status |
|---|---|---|---|
| `F1` | **Shop review: can it beat #1?** One shop, classic milk tea at 50% sugar, the leaderboard opens with the new shop's row as "?". | "Can <Shop> beat our #1 boba?" | live (Ep 2) |
| `F2` | **Head-to-head:** two shops, same drink, same day. | "<Shop A> vs <Shop B>: which <metro> boba wins?" | on hold |
| `F3` | **Chain check:** a big chain vs the local #1, or two locations of one chain. | "Is the most famous boba chain actually good?" | on hold |
| `F4` | **Viewer pick:** a shop a commenter suggested. | "You told me to try <Shop>. Was it worth it?" | on hold |

**F1 only until 15-20 single-shop, single-boba reviews are posted** (creator, 2026-12-19). F2-F4 are tested after that, one at a time. Until then the scout pitches F1 only and may note "good F2/F3/F4 later" in the pitch.

Elimination criteria for the idea sheet (one point each, keep 4-5/5):
1. **Searched noun:** the shop or "<city> boba" is something people type.
2. **Stake:** a real question (could take #1, could hit 90, priciest cup yet, viewer asked).
3. **Frame 1:** a visual that stops the swipe (layered colours, cheese foam, pearls being cooked, clear cup).
4. **Primary source:** the shop's own menu or price page exists, or the receipt will be the source.
5. **Ceiling:** a chain or a well-known name has a bigger audience than a one-off.

Plus logistics (not scored, but a "no" cuts it): within about 30 minutes of Plano or Carrollton, open when the creator can shoot, parking, classic milk tea on the menu.

## 5. Rubric (v2, creator 2026-12-14)
| Part | Points | What it means |
|---|---|---|
| Pearls | /30 | chew, warmth, flavour |
| Tea | /30 | can you taste the tea and its fragrance? |
| Sweetness balance | /20 | balance at **50% sugar**: taste the tea, not a sugar bomb |
| Value | /20 | `20 - (cents_per_oz - 30) / 2`, rounded, clamped 0-20, from the price **with tax** (30¢/oz = 20, 43¢ = 13, 50¢ = 10, 70¢ = 0) |

Boba Index = sum, out of 100. **90+ gets Certified.**
Scores, tasting notes and verdicts come only from the creator's own words. No agent ever writes a score.

## 6. House look (summary; full rules in the `video` skill)
Caramel palette from `render.py`, **Fredoka** (650 bold / 420 regular), drink-only cover, straw-stab open with its own sound before any voice, no blur, pearl money shot, storefront at 3-5 s, leaderboard last, motto on screen 3 times, faceless, no names on cups.

## 7. Sources for numbers
| Number | Source | Label |
|---|---|---|
| Price paid, size | receipt or cup, from the creator | primary |
| Menu price, sizes | the shop's own site or ordering page, dated | primary (pre-tax) |
| Price with tax before a visit | menu price × 1.0825 (Plano and Carrollton sales tax) | rough math |
| Rating, review count | the review page itself, dated | secondary |
| Scores, notes, verdict | the creator | primary, never invented |
| Leaderboard | Supabase `drinks` via `boba_index.load_drinks()` / `leaderboard()` | primary |
