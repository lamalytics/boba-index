---
name: edit
description: Boba Index voiceover sync and final edit. Transcribe the creator's take with local Whisper, put every overlay cue on its word, retime the cut to the voice, mix to -14 LUFS, and write captions. Use for "here's my VO", "sync the voiceover", "final cut".
---

# Edit step (VO sync)

**Gate:** `boba_index_NNN_vo.md` `**Approval:**` line must start with `approved by creator`. Otherwise stop.

## Steps
1. Keep the creator's raw take untouched in `audio/` (e.g. `audio/vo_<shop>.m4a`). Work on copies.
2. **Transcribe locally** (approved by the creator): faster-whisper `small.en` in a venv, `HF_HUB_DISABLE_XET=1`, audio converted to WAV and fed via `soundfile`, `word_timestamps=True`. Save `working/vo_words.json`. Ep 2's `working/tx.py` is the reference. Audio never leaves the machine.
3. **Cue map:** each overlay beat starts on the word it belongs to (pill on the score word, "BEATS" on "beats", verdict caption on its first word, the thumb shot on the catchphrase, plus the stamp at 90+). Save `working/cues_vo.json`.
4. **Retime the picture to the voice**, never the voice to the picture. Stretch static shots (slow-mo ≥ 0.8x) if the VO runs long; trim dead air between lines only if no word is cut. No new footage.
5. **Mix:** VO `loudnorm` to -14 LUFS integrated; clip nat sound at 22% under it.
6. **Captions** `boba_index_NNN_captions.srt`: 2-4 words per cue, on Whisper word timings, spelled as the creator said it (fix only obvious Whisper misspellings of shop names; list them).
7. Render `boba_index_NNN_final.mp4` (1080×1920, 30 fps, AAC).

## Listen-points (put in the report)
Times where the creator should listen: a misread number, a word Whisper got low confidence on (< 0.6), a cue that had to move > 0.3 s from its word, a stretched shot, the verdict line. Compare every spoken number with `_vo.md`; a mismatch is a listen-point, never silently "fixed". So is a catchphrase or thumb that doesn't match the total ("Certified!" and thumb up at 90+; "Not Certified." under 90, sideways at 70-89, down below 70).

## Report
Files, final length, LUFS reading, cue table (beat, word, time), listen-points, open questions.
