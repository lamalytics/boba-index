"""Boba Index post copy: YouTube Shorts, TikTok and Reels text for one episode, built from the drink row.

    import boba_index as bi, post_copy as pc
    drink = pc.episode_drink(bi.load_drinks(), 1)
    copy = pc.build(drink)                 # every field, numbers straight from the row
    pc.lint(copy, drink)                   # [] = passes the checklist in templates/post_copy.md
    pc.write(copy, drink, "posts")         # posts/ep001-chahalo-post-copy.md

Because every number comes from the row, the copy can't disagree with the card.
Titles are options: pick one with build(drink, title=...). Nothing here posts or schedules anything.
"""
import re
from pathlib import Path

import boba_index as bi
import render
import thumbnail

CTA = "Where to next?"                          # the spoken sign-off; pinned comment and captions match it
PINNED = f"{CTA} Drop a shop + city 👇"
SERIES_TAG = "#bobaindex"
TITLE_MAX, TITLE_HEAD = 60, 40                  # YouTube cuts long titles; the shop must be in the first 40
TAGS_MAX = 500                                  # YouTube Tags box limit (characters)
DISCLOSURE = "Scores are my own opinion from my visit. I paid for my drink; not sponsored."
# words that promise an upload schedule (don't, until you decide on one)
SCHEDULE_WORDS = re.compile(r"\b(every (day|week|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
                            r"daily|weekly|tomorrow|next week|new episode (on|every))\b", re.I)


def _slug(s) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(s).lower())


def episode_drink(df, episode_no: int) -> dict:
    """The control drink for an episode (the one on the card and the leaderboard)."""
    rows = df[(df["episode_no"] == episode_no) & (df["drink_role"] == bi.LEADERBOARD_DRINK)]
    if rows.empty:
        raise ValueError(f"episode {episode_no} has no {bi.LEADERBOARD_DRINK} drink")
    return rows.iloc[-1].to_dict()


def certified_text(drink) -> str:
    return "Certified" if bool(drink["certified"]) else "not Certified"


def title_candidates(drink) -> list:
    """Five title options, longest-first ones dropped if over 60 characters. The score stays out (it's the reveal)."""
    s, c, st, dn = drink["shop_name"], drink["city"], drink["state"], drink["drink_name"]
    options = [f"Is {s} in {c} worth the drive? Boba review",
               f"Boba Index: {s}, {c} {st}. Certified?",
               f"{s} {c} boba review: {dn}",
               f"Rating {s} in {c}, {st} on the Boba Index",
               f"{s} boba in {c}, {st}: worth it?"]
    return [t for t in options if len(t) <= TITLE_MAX]


def hashtags_youtube(drink) -> list:
    """Exactly 4; the first three show above the title."""
    return ["#boba", "#bubbletea", SERIES_TAG, f"#{_slug(drink['city'])}boba"]


def hashtags_short_video(drink) -> list:
    """TikTok / Reels: exactly 5, broad first, series tag last."""
    return ["#boba", "#bubbletea", "#bobatok", f"#{_slug(drink['metro'])}food", SERIES_TAG]


def score_line(drink) -> str:
    return (f"Pearls {int(drink['pearls_30'])}/30 · Tea {int(drink['tea_30'])}/30 · "
            f"Sweetness {int(drink['sweetness_20'])}/20 · Value {int(drink['value_20'])}/20")


def _has(v) -> bool:
    return v is not None and str(v).strip() not in ("", "nan", "None", "<NA>")


def description(drink) -> str:
    s, c, st, dn = drink["shop_name"], drink["city"], drink["state"], drink["drink_name"]
    price = render.price_label(drink)
    lines = [f"{s} in {c}, {st}: is it worth the drive? Boba review of the {dn}.",
             f"Boba Index {int(drink['boba_index'])}/100, {certified_text(drink)}"
             + (f" · {price[0]} ({price[1]})" if price else ""),
             "",
             score_line(drink)]
    order = []
    if _has(drink.get("sugar_level")):
        order.append(f"Sugar {drink['sugar_level']}")
    if _has(drink.get("ice_level")):
        ice = str(drink["ice_level"])
        order.append(ice if "ice" in ice.lower() else f"Ice {ice}")       # "No ice", or "Ice regular"
    order = " · ".join(order)
    if order:
        lines.append(order)
    if _has(drink.get("verdict_line")):
        lines.append(" ".join(str(drink["verdict_line"]).split()))
    lines += ["", DISCLOSURE, f"I'm ranking every boba shop in America. {CTA} Drop a shop + city in the comments.",
              " ".join(hashtags_youtube(drink))]
    return "\n".join(lines)


def caption(drink) -> str:
    """TikTok / Reels caption: hook, what's scored, CTA, then the 5 hashtags."""
    price = render.price_label(drink)
    line2 = "Pearls, tea, sweetness, value: scored out of 100." + (f" {price[0]} w/ tax." if price else "")
    return "\n".join([f"Is {drink['shop_name']} in {drink['city']} worth the drive? 🧋", line2,
                      f"{CTA} Drop a shop + city.", " ".join(hashtags_short_video(drink))])


def tags(drink) -> str:
    s, c, m, dn = (str(drink[k]).lower() for k in ("shop_name", "city", "metro", "drink_name"))
    words = ["boba", "bubble tea", "boba review", s, f"{s} boba", f"{c} boba", f"{m} boba", dn,
             "milk tea", "best boba", "boba index", "boba ranking"]
    return ", ".join(dict.fromkeys(words))


def queries(drink) -> list:
    """Three searches this Short should win."""
    s, c = drink["shop_name"].lower(), drink["city"].lower()
    return [f"{s} {c}", f"{s} boba review", drink["drink_name"].lower()]


def build(drink: dict, title: str = None) -> dict:
    options = title_candidates(drink)
    return dict(title=title or options[0], title_options=options,
                cover=thumbnail.thumbnail_text(drink).split("\n")[1],     # same tease as the thumbnail
                description=description(drink), caption=caption(drink), tags=tags(drink),
                pinned=PINNED, queries=queries(drink))


def lint(copy: dict, drink: dict) -> list:
    """Problems with the copy, in plain words. [] means it passes."""
    out = []
    t, desc, cap = copy["title"], copy["description"], copy["caption"]
    if len(t) > TITLE_MAX:
        out.append(f"title is {len(t)} characters (max {TITLE_MAX})")
    if drink["shop_name"].lower() not in t[:TITLE_HEAD].lower():
        out.append(f"shop name isn't in the first {TITLE_HEAD} characters of the title")
    if re.search(rf"\b{int(drink['boba_index'])}\b", t):
        out.append("title gives away the score (keep it for the reveal)")
    if len(copy["cover"].split()) > 3 or copy["cover"].lower() in t.lower():
        out.append("cover text must be 3 words or fewer and not repeat the title")
    yt = re.findall(r"#\w+", desc)
    if yt != hashtags_youtube(drink) or not desc.rstrip().endswith(yt[-1] if yt else "#"):
        out.append("YouTube description needs exactly the 4 hashtags, at the end")
    tk = re.findall(r"#\w+", cap)
    if len(tk) != 5 or tk[0] != "#boba" or tk[-1] != SERIES_TAG:
        out.append("caption needs exactly 5 hashtags, broad first, #bobaindex last")
    body = [ln for ln in cap.split("\n") if not ln.startswith("#")]
    if not 2 <= len(body) <= 4 or not body[-1].startswith(CTA):
        out.append(f"caption must be 2-4 lines ending with the spoken CTA ({CTA!r})")
    if not copy["pinned"].startswith(CTA):
        out.append("pinned comment must open with the spoken CTA")
    head = desc.split("\n")[:2]
    for must in (f"Boba Index {int(drink['boba_index'])}/100", score_line(drink)):
        if must not in desc:
            out.append(f"description is missing or changed: {must!r}")
    price = render.price_label(drink)
    if price and price[0] not in head[1]:
        out.append("price per ounce should be in the first two description lines")
    snippet = (t + " " + " ".join(head)).lower()
    for q in copy["queries"]:
        missing = [w for w in q.split() if w not in snippet]
        if missing:
            out.append(f"search {q!r}: title + first 2 lines lack {missing}")
    if DISCLOSURE not in desc:
        out.append("description is missing the opinion / not-sponsored line")
    if len(copy["tags"]) > TAGS_MAX:
        out.append(f"tags are {len(copy['tags'])} characters (max {TAGS_MAX})")
    for name in ("title", "description", "caption", "pinned"):
        if SCHEDULE_WORDS.search(copy[name]):
            out.append(f"{name} promises an upload schedule")
    return out


def to_markdown(copy: dict, drink: dict, notes: str = "") -> str:
    ep = int(drink["episode_no"])
    opts = "\n".join(f"{i}. {o} ({len(o)})" + ("  ← chosen" if o == copy["title"] else "")
                     for i, o in enumerate(copy["title_options"], 1))
    problems = lint(copy, drink)
    check = "Passes every check." if not problems else "\n".join(f"- [ ] {p}" for p in problems)
    notes_md = f"\n## Notes\n{notes.strip()}\n" if notes.strip() else ""
    return f"""# Boba Index #{ep:03d}: {drink['shop_name']}, {drink['city']} {drink['state']} — post copy

Generated by `post_copy.py` from the database row. Nothing here is posted or scheduled.

## YouTube Shorts
**Title** ({len(copy['title'])} chars)
```
{copy['title']}
```
Options:
{opts}

**Cover text:** `{copy['cover']}` (matches the thumbnail)

**Description**
```
{copy['description']}
```
**Tags**
```
{copy['tags']}
```
**Search check:** {', '.join(f'"{q}"' for q in copy['queries'])}

## TikTok / Instagram Reels
```
{copy['caption']}
```
Cover: the thumbnail frame.

## Pinned comment (all platforms)
```
{copy['pinned']}
```

## Checklist
{check}
{notes_md}"""


def write(copy: dict, drink: dict, out_dir="posts", notes: str = "") -> Path:
    out = Path(out_dir) / f"ep{int(drink['episode_no']):03d}-{_slug(drink['shop_name'])}-post-copy.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(to_markdown(copy, drink, notes))
    return out
