# Boba Index, Episode [EP_NO]: [SHOP], [CITY] [ST]

**Title:** `Boba Index: [SHOP], [CITY] [ST]. Certified?`
**Shoot date:** [YYYY-MM-DD] · **Target length:** ~30 s · **Rules:** hands and drink only, no face. Your own voice for the VO and the "Certified!" call.

## Order (same at every shop)
| Role | Drink | Size (oz) | Price | Sugar | Ice |
|---|---|---|---|---|---|
| control | [classic boba milk tea] | [ ] | $[ ] | [50%] | [regular] |
| signature | [shop signature] | [ ] | $[ ] | [ ] | [ ] |

Price = what you paid, **tax included** (the card shows it as "$8.65 w/ tax · 20 oz" plus ¢/oz in the Value tile).

## Running order
| Time | On screen | VO |
|---|---|---|
| 0-2 s | First sip **in motion**. Hand lifts cup, straw punch or pull. Overlay: "BOBA INDEX #[EP_NO] / RANKING EVERY BOBA SHOP IN AMERICA". | "I'm ranking every boba shop in America. Is this one Certified?" |
| 2-4.5 s | Storefront, sign only. Overlay: "STOP #[EP_NO] · [CITY], [ST]" ("FIRST STOP" on Ep 1). | "[SHOP], [CITY]." |
| *Ep 1 only* 4.5-8.5 s | Cup on the table. Overlay: **rules card**. Everything below starts 1.5 s later. | "Pearls and tea out of 30, sweetness and value out of 20. Ninety or above gets Certified." |
| 4.5-7 s | Cup on table with the shop in the background (blurred), then the menu or receipt. | "Classic milk tea and their [SIGNATURE], [PRICE]." |
| 7-12 s | Close-up of pearls on the straw or a spoon. **Scorecard frame 1 (Pearls).** | "Pearls: [PEARLS]/30. [one line: chew, warmth]" |
| 12-16 s | Pour or swirl showing the tea colour. **Frame 2 (Tea).** | "Tea: [TEA]/30. [one line]" |
| 16-19 s | Second sip. **Frame 3 (Sweetness).** | "Sweetness: [SWEET]/20." |
| 19-22 s | Receipt or price on screen. **Frame 4 (Value)**: price chip shows ¢/oz and the price w/ tax. | "Value: [VALUE]/20. [$/oz] an ounce." |
| 22-27 s | Hold on the cup. **Frame 5 (Index + stamp if ≥ 90).** Verdict caption fades in under the card, line 1 at 23.6 s, line 2 at 25 s. | "Boba Index: [INDEX]." If ≥ 90: "**Certified!**" (same delivery every time). Then the verdict: "Worth the drive? [..] In the area? [..]" |
| 27-30 s | **Leaderboard end card** (this shop highlighted). | "Number [NATIONAL_RANK] in the country, [METRO_RANK] in [METRO]. Where to next?" |

## Shot list (hands only)
- [ ] First sip in motion (record 3 takes)
- [ ] Pearl close-up (straw or spoon)
- [ ] Tea pour or swirl
- [ ] Menu or receipt (price visible)
- [ ] Shop sign or storefront (no people's faces)
- [ ] Hold shot of the cup, 5 s (for the Index reveal)

## After the shoot
```python
import boba_index as bi
bi.add_drink({...control row...})
bi.add_drink({...signature row...})
```
Then run `render.py` for the scorecard frames and the end card (see README).

**Verdict line (deadpan, logged as `verdict_line`, shown on screen in two lines):** "Worth the drive? [ ]. In the area? [ ]."
