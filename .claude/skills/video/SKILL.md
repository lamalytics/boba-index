---
name: video
description: Boba Index house look and silent-cut build. Clean the footage so the drink is the focus, draw the overlay (Fredoka, caramel, hook-first leaderboard with a ? row, motto 3 times), cut the no-VO version, the cover and a contact sheet. Use for "build the cut", "make the overlay", "make the cover".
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

## Structure (from the creator's Ep 2 edit)
1. **Hook 0-6 s:** current leaderboard; the new shop's row shows `#?` and `?`; headline `CAN IT BEAT <#1 score>?`; chip `BOBA INDEX #NNN`; footer `90+ gets Certified`.
2. **Storefront:** chip `STOP #N · CITY, ST`.
3. **Cup in hand:** chip `<size> OZ · $<price> W/ TAX` (price always with tax).
4. **Tasting:** Pearls, Tea, Sweetness, Value pills in that order, each with the creator's own tasting words; the Value pill shows ¢/oz.
5. **Payoff at the end:** scorecard + gauge sweep to the total; `<score> BEATS <score>` if it does; `N SHORT OF CERTIFIED` under 90, the Certified stamp at 90+.
6. **End card:** leaderboard with the new rank, `NEW #1` if so; verdict caption from the creator's VO; `90+ GETS CERTIFIED`; `WHERE SHOULD WE GO NEXT?`. Rules = one footer line only.
- **Motto "90+ gets Certified" shows 3 times:** hook footer, after the score, end card.

## Footage cleanup
- The drink is the focus: cup upright and horizontally centred; background portrait-mode (blurred, darkened, desaturated) with rembg U2-Net mask + IS-Net cup finder (`clean_bg2.py`; `--cut-below-cup` on hand-held shots).
- **Faceless:** hands and drink only. No faces, reflections, plates, car screens (crush to black) or logos sharp.
- **No names on cups, stickers or receipts.** Blur or crop any name; if unsure, treat it as a name. Ep 1's raw IMG_3823 has a name on the cup: never use it uncropped.
- Blur storefront glass (reflections).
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
