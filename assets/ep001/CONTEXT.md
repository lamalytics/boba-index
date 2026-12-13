# Boba Index — Episode 1 (ChaHalo, Plano TX): assets and context

Handoff from the production session (Dec 12–13, 2026). Code and docs live on `main`. This branch only adds the
Ep 1 files that are git-ignored there (`overlays/`) or were in scratch space.

## Files in this folder
| File | What it is |
|---|---|
| `ep001_rough_cut_caramel_vo.mp4` | **Final rough cut**: 38.7 s, 1080×1920, 30 fps, Brian's voiceover (AAC), caramel theme |
| `thumbnail.jpg` | Cover/thumbnail (caramel): "BOBA INDEX #001 · CERTIFIED? · ChaHalo · Plano, TX". Never shows the score |
| `overlays/00a…06_*.png` | Transparent 1080×1920 overlay stills: tagline, stop chip, rules card, 4 part reveals, Index, verdict caption, leaderboard |
| `overlays/overlay_greenscreen_vo.mp4` | Animated overlay timed to the voiceover, on green, for CapCut's Chroma Key |
| `vo_synced.wav` | Brian's voiceover with long pauses tightened (37.7 s, no words cut) |
| `cues.json` | When each voiceover line starts (s); the overlay timeline follows these |
| `sync_vo.py`, `render_vo_overlay.py` | Scripts that made the two items above (they use scratch paths; for reference) |

**Not included:**
- `overlay_alpha.mov` (transparent ProRes, 272–349 MB): over GitHub's 100 MB limit. Re-render with `motion.py` if needed.
- Raw footage: IMG_3823 shows Brian's full name on the cup sticker. **Never publish it uncropped.**
- No captions `.srt` exists yet.

## Episode 1 data (Supabase `public.drinks`, row id 5)
- ChaHalo, Plano TX (DFW) · control drink: Osmanthus Oolong Milk Tea · 20 oz · **$8.65 w/ tax** · 43¢/oz · 50% sugar · no ice
- Pearls 22/30 · Tea 27/30 · Sweetness 17/20 · Value 13/20 → **Boba Index 79/100, not Certified** (threshold 90)
- Verdict: "Worth the drive? Not really. In the area? Why not."
- Note: this cup had no boba. Pearls were rated from an earlier ChaHalo visit (Brian chose to review it as served with boba).
- Leaderboard: #1 nationally, #1 in DFW (the only shop so far).

## Decisions made
- **Theme:** caramel everywhere (overlays, thumbnail, channel art). Gauge logo.
- **Prices:** always what was paid, tax included, labelled "w/ tax". ¢/oz shows on the Value tile and the leaderboard.
- **Database:** migration 003 added column comments and a `leaderboard` view with cents per ounce (private, security_invoker).
- **Post copy:** `post_copy.py` builds it from the database row and checks it. Ep 1 copy is in `posts/ep001-chahalo-post-copy.md` on `main`.
  - Title: "Is ChaHalo in Plano worth the drive? Boba review"
  - "Not sponsored" confirmed by Brian.
- **Voiceover:** Brian's own voice only (no AI voice). Animations are retimed to his voice, not the other way round.

## Standing rules
- Hands and drink only; nothing that identifies Brian (face, name, plates, reflections, car screen).
- Never invent scores, prices or verdicts; every number comes from Brian after tasting.
- Don't post or schedule anything; Brian posts and checks his numbers himself.
- Keep this series separate from Everyday ML and Ref Explains.
- No upload-schedule promises in any copy.

## Open items
- Check channel handle availability (@BobaIndex / @TheBobaIndex / @BobaIndexUSA).
- Optional: captions `.srt` from the voiceover; add voiceover auto-sync to the kit.
- Suggested first post time (a guess, not scheduled): Sun Dec 13 ~11:30 am CT or Mon Dec 14 ~6 pm CT.
