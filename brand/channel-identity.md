# Boba Index: channel identity

Everything here is ready to paste into YouTube Studio. Nothing gets posted or scheduled for you.

## Basics
| | |
|---|---|
| **Name** | Boba Index |
| **Handle** | `@BobaIndex` first choice. Backups: `@TheBobaIndex`, `@BobaIndexUSA`. (Availability not checked: YouTube shows it when you type it in.) |
| **Tagline** | Ranking every boba shop in America. |
| **Format** | Faceless POV Shorts, about 30 s: hands and drink only, your own voiceover, one score out of 100, "Certified!" at 90+. |
| **Voice** | Calm, specific, deadpan. One honest line per score; the verdict lands in a single sentence. |
| **Genre** | Food review · POV taste test · ranking series |
| **YouTube category** | **Travel & Events** (the series moves shop to shop, city to city). People & Blogs is the usual alternative. Category is a small signal, so pick one and keep it. |
| **Audience setting** | "No, it's not made for kids." |

## Look
| Role | Colour | Hex |
|---|---|---|
| Channel art background | caramel gradient | `#D69250` → `#A8622E` |
| Overlay cards and thumbnails | caramel | `#B06832` card, `#FFF7E9` cream text and accents |
| Text | milk cream | `#F4E6D0` |
| Secondary text | oat | `#C8AF91` |
| Accent (gauge, chips) | caramel | `#D9A066` |
| Pearls | tapioca black | `#1C110A` |

Font: **Poppins** Bold for headings and numbers, Regular for body (in `fonts/`, OFL licence).
Mark: the **speed gauge with a boba pearl as the pivot**, which also opens the scorecard in every episode.

## Files (`brand/`, regenerate with `python brand/make_brand.py`)
| File | Where it goes |
|---|---|
| **`logo.png`** (the gauge, chosen) | Studio → Customization → Branding → **Picture** (800×800; shown as a 98 px circle). The unused options stay in `logo_b_stamp.png`, `logo_c_monogram.png`. |
| `banner.png` | Branding → **Banner image** (2560×1440; text kept inside the 1546×423 area every device shows) |
| `watermark.png` | Branding → **Video watermark** (150×150, transparent) |

## Channel description (Studio → Customization → Basic info)
> I'm ranking every boba shop in America, one cup at a time.
>
> Every drink gets a Boba Index score out of 100:
> • Pearls /30: chew, warmth, flavour
> • Tea /30: can you actually taste the tea?
> • Sweetness /20: balance at the level ordered
> • Value /20: what you get for the price
>
> Score 90 or more and it's Certified.
>
> Same scorecard at every shop, hands and drink only, and a national leaderboard that updates every episode. Starting in Dallas–Fort Worth.
>
> Which shop should I hit next? Drop it in the comments.

(About 500 characters; the limit is 1,000. If it's true, you can add "I pay for every drink. No sponsored scores." That kind of line builds trust in a ranking channel.)

## Channel keywords (Studio → Settings → Channel → Keywords)
```
boba, bubble tea, boba review, bubble tea review, milk tea, boba ranking, best boba, boba shops, boba tea, tapioca pearls, POV food review, taste test, food review shorts, Dallas boba, DFW boba, Plano boba, Boba Index
```

## Per-episode upload kit
Moved so there's one version: the rules are in `templates/post_copy.md`, and `post_copy.py` fills them in from the database row (title options, description, tags, TikTok/Reels caption, pinned comment) and checks them.

- Episode 1 (ChaHalo): `posts/ep001-chahalo-post-copy.md`
