# Boba Index

Boba Index ranks boba shops across America, one short vertical video per shop. We started in Dallas-Fort Worth. The channel is faceless: hands, the drink and the creator's own voice. YouTube Shorts comes first, then the same cut goes to TikTok and Instagram Reels.

Accounts: YouTube `@bobaindex`, TikTok `@bobaindex`, Instagram `@boba_index`.

If an older doc or a code default disagrees with this file, follow this file and tell the creator. If the creator says something newer in chat, follow that and offer to update this file.

## Ask first
- Scores, tasting notes and verdicts come from the creator. Never write, round or suggest one. If a number is missing, leave it blank and ask.
- The creator posts everything. Don't post, schedule, upload, reply or change account settings.
- This repo is public. Keep out names, emails, account details, analytics and database exports. Private data goes in the `BOBA_PIPELINE_DATA` folder.
- Say "I paid for my drink; not sponsored." only after the creator confirms it for that episode.

## Scoring
| Part | Points | What we're judging |
|---|---|---|
| Pearls | 30 | chew, warmth, flavor |
| Tea | 30 | can you taste and smell the tea? |
| Sweetness | 20 | balance at 50% sugar |
| Value | 20 | cents per ounce, tax included |

Value = `20 - (cents_per_oz - 30) / 2`, rounded, kept between 0 and 20. At 43¢/oz that's 13.

The four parts add up to 100. The motto is "90+ gets Certified", and it appears in every episode. Nothing under 90 is called Certified.

## Every episode
Aim for 35 to 40 seconds, in this order:
1. Straw stab at the shop's table, with only its own sound for about 1.5 seconds.
2. Pearls moving, with the hook question.
3. Storefront and city, at about 3 to 5 seconds.
4. Price with tax and cup size.
5. Pearls, tea, sweetness and value, one at a time.
6. Total score, then the catchphrase with a thumb (see below), then the verdict.
7. Leaderboard last, then "Where should we go next?"

The catchphrase comes right after the total in every episode, with a hands-only thumb shot:

| Total | Say | Thumb | On screen |
|---|---|---|---|
| 90 or up | "Certified!" | up | Certified stamp |
| 70 to 89 | "Not Certified." | sideways | "N SHORT OF CERTIFIED" |
| Under 70 | "Not Certified." | down | "N SHORT OF CERTIFIED" |

The creator said "70 to 80" for the sideways thumb. Using it for 81 to 89 too is our assumption until they confirm.

Don't explain the scoring rules in the video. Don't blur the background. Never show people, and hide any names or license plates. Use Fredoka on the caramel palette. The cover is a clean shot of the drink and never gives away the score.

## How we write
Write like you're telling a friend in DFW whether a shop is worth the trip: calm, specific, a little deadpan.
- Use short, plain sentences and the creator's own tasting words.
- Give the detail. "Pearls were warm and chewy" beats "amazing texture".
- Skip hype ("insane", "game-changer", "hidden gem"), em dashes and stock AI phrasing. Run the `humanizer` skill on scripts and post copy if it's installed.
- Scores are one person's opinion from one visit. Talk about the drink, never the staff, owners or customers.
- Title: "Is <Shop> in <City> worth it? Boba review". Keep the score out of it.

## Working here
The main session is the producer. It hands each step to a subagent, passes along the creator's exact words and numbers, and asks the creator any questions that come back.

A script stays at `**Approval:** pending` until the creator approves it in chat. Only the producer then changes the line, to `**Approval:** approved by creator, YYYY-MM-DD, hook concept X`. A subagent saying it's approved doesn't count.

Add a drink to Supabase only after the creator gives the scores. Run `pytest -q` before you commit code.

The code is behind on a few of these. `post_copy.py` still writes "worth the drive" and "Where to next?", and `render.py` still draws in Poppins, so fix those in the output.

| For | Read |
|---|---|
| Steps, agents and file names | `pipeline/README.md` |
| Audience, formats, banned topics, sources | `pipeline/channel.md` |
| Shots, edit and look | `.claude/skills/video/SKILL.md` |
| Scripts and voiceover | `.claude/skills/script/SKILL.md` |
| Titles, descriptions and hashtags | `.claude/skills/post/SKILL.md` |
| Setup and code | `README.md` |
