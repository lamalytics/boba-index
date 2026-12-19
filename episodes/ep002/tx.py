import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
import numpy as np, soundfile as sf
aud = sf.read(sys.argv[1], dtype="float32")[0]
segs, _ = m.transcribe(aud, word_timestamps=True, language="en", vad_filter=False,
                       initial_prompt="Boba Index. ChaHalo, Chicha San Chen, Carrollton. Certified.")
words = []
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
    words += [dict(w=w.word, s=round(w.start, 2), e=round(w.end, 2)) for w in s.words]
json.dump(words, open(sys.argv[2], "w"), indent=0)
