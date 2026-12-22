---
name: video
description: Boba Index house look and silent-cut build. Clean the footage so the drink is the focus, draw the overlay (Fredoka, caramel, drink-action open, leaderboard last, motto 3 times), cut the no-VO version, the cover and a contact sheet. Use for "build the cut", "make the overlay", "make the cover".
---

# Video step (silent cut)

**Gate:** open `boba_index_NNN_vo.md`. If the `**Approval:**` line does not start with `approved by creator`, stop and report "not approved".

Reference build: Episode 2 (`Episodes/002 Chicha San Chen Carrollton TX/working/`: `clean_bg2.py`, `build_base_clean2.sh`, `ep2_overlay_vo.py`). Reuse those scripts; copy them into this episode's `working/` and change only what the script needs.

## House look
| | |
|---|---|
| Canvas | 1080×1920, 30 fps, H.264, yuv420p |
| Palette | caramel from `render.py` (`PALETTE = "caramel"`): card `#B06832`, cream text `#FFF7E9` / `#F4E6D0`, oat `#C8AF91`, accent `#D9A066`, pearl black `#1C110A` |
| Font | **Fredoka** variable (`Fredoka[wdth,wght].ttf`, OFL): weight 650 for headings and numbers, 420 for body. Not Poppins. |
| Text floor | 26 px for small print, 30 px for anything the viewer must read, numbers ≥ 44 px |
| Safe area | key text inside x 64-960 and y 220-1560; keep the right 120 px and the bottom 360 px free of key text (Shorts buttons and title) |
| Pills | one sub-score at a time at the top of the frame (y ≈ 250-470), clear of the cup |

## Structure (creator, Ep 2 recut 2026-12-19 + shot rules 2026-12-20)
1. **0 to about 1.5 s:** straw stab at the shop's table, its own sound only (no VO, no music); small chip `BOBA INDEX #NNN`, off the cup.
2. **1.5 to 3 s:** pearl money shot under the first VO line.
3. **3 to 5 s:** storefront cutaway; chip `STOP #N · CITY, ST` + tagline `RANKING EVERY BOBA SHOP IN AMERICA`.
4. **Cup in hand:** chip `<size> OZ · $<price> W/ TAX` (price always with tax). Chips never sit on the lid.
5. **Tasting:** Pearls, Tea, Sweetness, Value pills in that order, each with the creator's own tasting words; the Value pill shows ¢/oz.
6. **Payoff:** scorecard + gauge sweep to the total; `<score> BEATS <score>` if it does; then the hands-only thumb shot on the spoken catchphrase (thumb table in `CLAUDE.md`): 90+ thumb up with the Certified stamp landing on "Certified!"; under 90 `N SHORT OF CERTIFIED`, no stamp, thumb sideways at 70-89 or down below 70. If the thumb clip is missing, report it; don't draw one in.
7. **Rankings last:** leaderboard with the new rank, `NEW #1` if so; verdict caption from the creator's VO; `90+ GETS CERTIFIED`; `WHERE SHOULD WE GO NEXT?`. No rules card or rules line.
- **Motto "90+ gets Certified" shows 3 times:** hook footer, after the score, end card.

## Footage cleanup
- **No blur** (creator, 2026-12-20): keep the natural background, sharp, no centring or rotating. Hide only what identifies someone: names, plates, faces, personal screen content. `clean_bg2.py` (portrait blur) is retired unless the creator asks for it. Reference: Ep 2 `build_base_recut_natural.sh`.
- **Faceless:** hands and drink only. No faces, reflections, plates, car screens (crush to black) or logos sharp.
- **No names on cups, stickers or receipts.** Blur or crop any name; if unsure, treat it as a name. Ep 1's raw IMG_3823 has a name on the cup: never use it uncropped.
- Storefront glass: crop or cover only a reflection that shows a face or plate.
- Never invent footage: stretch a static shot (≥ 0.8x speed) if a beat needs more time.

## Cover (`final/cover.jpg`, 1080×1920)
A clean, centred frame of the drink, fully in view. No bottom gradient, no gauge, nothing over the cup. Text stacked above the lid in Fredoka: chip `BOBA INDEX #NNN`, `CERTIFIED?`, shop, city. **Never the score.** (Ep 2's cover is the reference; `thumbnail.py` still has the old gradient layout.)

## Outputs
- `boba_index_NNN_cut_no_vo.mp4` (clip sound only) and `overlays/overlay_greenscreen.mp4` (for CapCut chroma key).
- `overlays/still_<t>.png` at each beat, and `working/contact_sheet.jpg` (one frame per beat) to check the look.
- `working/cues.json`: beat start times.
- `final/cover.jpg`.
- Never delete or overwrite raw clips, takes or earlier exports; write a new name instead.

## Checks before the report
Look at the contact sheet: cup centred and sharp, no name or face anywhere, text inside the safe area, motto ×3, numbers match `_vo.md`, cover has no score. Check stills, then encode once.

## Report
Files written, length, checks and results, anything you could not fix (e.g. "cup starts 0.5 s left of centre"), the timed beat list for the creator's VO read.
