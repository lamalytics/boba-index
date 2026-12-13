"""Render the Ep 1 motion overlay retimed to the voiceover cues (cues.json)."""
import json, sys
sys.path.insert(0, "/home/user/boba-index")
import motion as M

cues = json.load(open(sys.argv[1]))
out = sys.argv[2]
csv = sys.argv[3]
M.T_TAG_END = cues["stop"]
M.T_STOP_END = M.T_RULES = cues["rules"]
M.RULES_LEN = cues["card"] - cues["rules"]
M.RULES_SHIFT = 0.0
M.T_CARD = cues["card"] - 0.2                      # card is up as he names the drink
M.T_PARTS = [cues[k] for k in ("pearls", "tea", "sweetness", "value")]
M.T_GAUGE = cues["gauge"]
M.T_STAMP = cues["gauge"] + 1.4
M.T_VERDICT = (cues["verdict1"], cues["verdict2"])
M.T_BOARD = cues["board"]
dur = round(cues["end_of_speech"] + 1.0, 2)
print(M.render_motion_episode(1, source="csv", csv_path=csv, out_root=out, duration=dur, rules=True), dur)
