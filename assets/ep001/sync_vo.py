"""Cut the one-take voiceover into script phrases, tighten pauses, lay them out, and
derive the overlay cue times from where each phrase now starts.
Usage: python sync_vo.py <vo.m4a> <words.json> <out_dir>
Writes out_dir/vo_synced.wav and out_dir/cues.json."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SRC, WORDS, OUT = sys.argv[1], json.load(open(sys.argv[2])), Path(sys.argv[3])
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32).copy()

# speech mask on 10 ms frames
HOP = SR // 100
n = len(audio) // HOP
rms = np.sqrt((audio[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12)
db = 20 * np.log10(rms)
floor = np.percentile(db, 10)
speech = db > floor + 12
# close gaps < 120 ms, drop blips < 50 ms
def runs(mask):
    out, i = [], 0
    while i < len(mask):
        j = i
        while j < len(mask) and mask[j] == mask[i]:
            j += 1
        out.append((bool(mask[i]), i, j)); i = j
    return out
for val, a, b in runs(speech):
    if not val and b - a < 12 and a > 0 and b < n:
        speech[a:b] = True
for val, a, b in runs(speech):
    if val and b - a < 5:
        speech[a:b] = False

# phrases: (first word, last word, cue name)
PHRASES = [(0, 6, "tagline"), (7, 10, "stop"), (11, 25, "rules"), (26, 29, "card"), (30, 41, "pearls"),
           (42, 48, "tea"), (49, 55, "sweetness"), (56, 62, "value"), (63, 65, "gauge"),
           (66, 70, "verdict1"), (71, 75, "verdict2"), (76, 84, "board")]

def cut_between(e_prev, s_next):
    """Middle of the longest silent run between two words (seconds)."""
    a, b = int(max(0, e_prev - 0.25) * 100), int(min(n / 100, s_next + 0.25) * 100)
    best = None
    for val, i, j in runs(speech[a:b]):
        if not val and (best is None or j - i > best[1] - best[0]):
            best = (a + i, a + j)
    return (best[0] + best[1]) / 200 if best else (e_prev + s_next) / 2

bounds = [0.0]
for (f0, l0, _), (f1, l1, _) in zip(PHRASES, PHRASES[1:]):
    bounds.append(cut_between(WORDS[l0]["e"], WORDS[f1]["s"]))
bounds.append(len(audio) / SR)

PAD, KEEP_GAP, MAX_GAP = 0.06, 0.22, 0.30
pieces, cues, t = [], {}, 0.0
BETWEEN = 0.28                                   # silence between phrases
for k, (f, l, name) in enumerate(PHRASES):
    a, b = int(bounds[k] * 100), int(bounds[k + 1] * 100)
    seg = speech[a:b]
    idx = np.flatnonzero(seg)
    s0, s1 = a + idx[0], a + idx[-1] + 1             # first/last speech frame
    chunk = []
    for val, i, j in runs(speech[s0:s1]):
        x0, x1 = (s0 + i) * HOP, (s0 + j) * HOP
        if not val and (j - i) / 100 > MAX_GAP:     # tighten long inner pauses
            half = int(KEEP_GAP / 2 * SR)
            chunk += [audio[x0:x0 + half], audio[x1 - half:x1]]
        else:
            chunk.append(audio[x0:x1])
    p0, p1 = max(0, s0 * HOP - int(PAD * SR)), s0 * HOP
    q0, q1 = s1 * HOP, min(len(audio), s1 * HOP + int(PAD * SR))
    body = np.concatenate([audio[p0:p1], *chunk, audio[q0:q1]])
    # 10 ms fades so cuts never click
    f_ = min(len(body) // 2, SR // 100)
    body[:f_] *= np.linspace(0, 1, f_); body[-f_:] *= np.linspace(1, 0, f_)
    if k:
        pieces.append(np.zeros(int(BETWEEN * SR), np.float32)); t += BETWEEN
    cues[name] = round(t, 3)
    pieces.append(body); t += len(body) / SR
cues["end_of_speech"] = round(t, 3)
vo = np.concatenate(pieces)
OUT.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                str(OUT / "vo_synced.wav")], input=vo.tobytes(), check=True)
json.dump(cues, open(OUT / "cues.json", "w"), indent=1)
print(json.dumps(cues, indent=1))
