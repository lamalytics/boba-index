# Episode 2 (Chicha San Chen, Carrollton TX): build scripts

Assets (video, VO, overlays, post copy) live in the project files under `Episodes/002 Chicha San Chen Carrollton TX/`.

| Script | What it does |
|---|---|
| `tx.py` | Local Whisper (faster-whisper small.en) word timings for the voiceover |
| `clean_bg2.py` | Car shots: cup upright and centred, portrait-mode background, car screen blacked out (rembg U2-Net + IS-Net) |
| `build_base_clean2.sh` | Cuts the 4 clips into the 51 s base, timed to the voiceover |
| `ep2_overlay_vo.py` | Caramel overlay in Fredoka, cues on the VO words (`cues_vo.json`), final mix |
| `make_cover.py` | Cover: the drink in clear view, no gradient, text above the lid |

Order: `tx.py` → `clean_bg2.py` (×3) → `build_base_clean2.sh` → `ep2_overlay_vo.py`.
`tx.py` and `clean_bg2.py` need a venv with `faster-whisper soundfile "rembg[cpu]" opencv-python-headless`.
