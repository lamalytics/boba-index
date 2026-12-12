# Boba Index post copy (one Short)

Adapted from the Ref Explains post-copy template, rewritten for this series. Priority: YouTube Shorts > TikTok > Instagram Reels.
`post_copy.py` fills in every field from the database row, then checks it (`pc.lint`). This page explains the rules it follows.
Nothing here is posted or scheduled; you paste it in yourself.

```python
import boba_index as bi, post_copy as pc
drink = pc.episode_drink(bi.load_drinks(), 1)
copy = pc.build(drink)                    # or pc.build(drink, title="...") to pick another option
pc.lint(copy, drink)                      # [] = passes
pc.write(copy, drink, "posts", notes="Post Sun Dec 13, ~11:30 am CT")
```

## YouTube Shorts
**Title**: 5 options are generated; pick one (default: the first).
- 60 characters or fewer; the shop name must appear in the first 40.
- Never the score. The Index is the payoff, the same rule as the thumbnail.
- Use words people search: shop, city, "boba review", or the drink name.
- Default hook: "Is <Shop> in <City> worth the drive?", which matches the verdict line.

**Cover text**: "CERTIFIED?" (3 words or fewer, never repeats the title; the same tease as the thumbnail).

**Description**
- Line 1 (shows in search): shop, city, "boba review", and the drink name.
- Line 2: `Boba Index <n>/100, <Certified/not Certified> · <¢/oz> ($<price> w/ tax · <size> oz)`.
- Then the four part scores, sugar and ice, and the verdict line.
- `Scores are my own opinion from my visit. I paid for my drink; not sponsored.` If a shop ever comps or sponsors a drink, change this line and use YouTube's paid-promotion box.
- `I'm ranking every boba shop in America. Where to next? Drop a shop + city in the comments.`
- Exactly 4 hashtags at the end: `#boba #bubbletea #bobaindex #<city>boba`. The first three show above the title.

**Search check**: 3 searches the Short should win (`<shop> <city>`, `<shop> boba review`, `<drink name>`). Every word of each must appear in the title or the first 2 description lines.

**Tags box**: boba, bubble tea, boba review, the shop, the city and metro, the drink name, and series terms. 500 characters max.

## TikTok / Instagram Reels
- Caption of 2–4 lines: hook question, what's scored (plus ¢/oz), then the spoken CTA "Where to next?".
- Exactly 5 hashtags, broad first: `#boba #bubbletea #bobatok #<metro>food #bobaindex`. Never lead with the niche tag.
- Cover: the thumbnail frame.

## Pinned comment (all platforms)
`Where to next? Drop a shop + city 👇` (opens with the spoken CTA).

## Comment replies (first hour)
Sort each comment into one of these:
- **Questions** (price, size, sugar, location): answer first, in under 30 words. Repeated questions become topics or chips.
- **Shop suggestions**: thank them and add the shop to your list. Never promise a visit or a date.
- **Score disagreements**: thank them, and say it's one person's tasting on one visit. Never change a score because of a comment.
- **Fact corrections** (price, address, closed shop): check the receipt or the shop's own page. Thank them if they're right; don't argue anything unchecked.
- **Bait or spam**: ignore it, and delete spam.

## Accuracy rules
- Every number comes from the database row (scores, price, ¢/oz, Index). Never type one in by hand.
- Prices include tax ("w/ tax"); ¢/oz is computed from that price.
- Don't call a shop "open now" or quote its hours. They change, and the copy outlives them.
- Describe the drink. Never attack staff, owners or other shops.
- Don't promise an upload schedule anywhere until you decide on one. `lint` flags "every Friday", "daily", "tomorrow" and so on.

## Timing
Give a dated suggestion per episode (in the Notes), never a recurring promise. Until you have your own numbers, the starting guesses are weekend late morning (~11:30 am CT) or weekday early evening (~6 pm CT). You check how each post does yourself.

## Check before posting
`pc.lint` passes. The title and caption match the video's hook, numbers and spoken CTA. Hashtag counts are 4 on YouTube and 5 on TikTok/IG. The opinion / not-sponsored line is there. The cover matches the thumbnail.
