"""Boba Index Ep 2 (Chicha San Chen, Carrollton TX): overlay timed to the user's voiceover, final mix.

Usage: python ep2_overlay_vo.py <repo_dir> <base_vo.mp4> <vo audio> <out_dir> [--stills]
Writes out_dir/ep002_final_vo.mp4 (base + overlay + VO over low nat sound) and overlay_greenscreen_vo.mp4.
Cue times come from Whisper word timings of the VO (working/vo_words.json); see cues.json.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

REPO, BASE, VO, OUT = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
sys.path.insert(0, str(REPO))
import numpy as np                                    # noqa: E402
from PIL import Image, ImageDraw                      # noqa: E402
import render as R                                    # noqa: E402
R_ = R
from PIL import ImageFont                             # noqa: E402

# Episode font: Fredoka (user's pick, 2026-12-18). Variable font: SemiBold-ish for bold text, Regular for the rest.
FREDOKA = REPO / "fonts" / "Fredoka[wdth,wght].ttf"
_FCACHE = {}


def _fredoka(name, size):
    key = (name == R.BOLD, size)
    if key not in _FCACHE:
        f = ImageFont.truetype(str(FREDOKA), size)
        f.set_variation_by_axes([650 if key[0] else 420, 100])     # axes: Weight, Width
        _FCACHE[key] = f
    return _FCACHE[key]


R._font = _fredoka

PAL = "caramel"
P = R._pal(PAL)
W, H, FPS = R.W, R.H, 30
DUR = 51.0
GREEN = (0, 255, 0)

# ---- episode data (user's scores and city, 2026-12-18) ----
CHICHA = dict(name="Chicha San Chen", city="Carrollton", state="TX", price=7.85, oz=16,
              parts=dict(pearls_30=28, tea_30=25, sweetness_20=17, value_20=10))
CHAHALO = dict(name="ChaHalo", per_oz=0.4325, index=79)
CHICHA_INDEX = sum(CHICHA["parts"].values())          # 80
PER_OZ = CHICHA["price"] / CHICHA["oz"]               # 0.49

PILLS = [  # (start, end, label, col, notes: the user's own tasting notes)
    (16.7, 19.95, "PEARLS", "pearls_30", ("Warm, chewy, tender", "good sweetness")),
    (20.1, 24.9, "TEA", "tea_30", ("Well balanced, milder", "less fragrant than ChaHalo")),
    (25.2, 28.45, "SWEETNESS", "sweetness_20", ("Mildly sweet", "same 17 as ChaHalo")),
    (28.6, 32.2, "VALUE", "value_20", (f"${CHICHA['price']:.2f} w/ tax · {CHICHA['oz']} oz",
                                         f"{round(PER_OZ * 100)}¢/oz")),
]
# each cue sits on a word of the VO ("Stop" 6.58, "16 ounces" 12.48, "Pearls" 16.8, "Teas" 20.18, "Mildly" 25.3,
# "Value" 28.66, "Total score" 33.08, "80" 33.6, "Beats" 34.56, "still 10 short" 35.78, "New number one" 39.08,
# "Worth it" 41.36, "not worth" 42.7, "Nobody certified" 44.84, "Where should we go next" 48.28)
T_HOOK_END, STOP, PRICE = 6.45, (6.5, 10.75), (12.3, 16.4)
T_CARD, T_GAUGE, SWEEP, T_PASS, T_SHORT, T_BOARD = 32.3, 32.6, 1.0, 34.45, 35.7, 38.9
T_NEW, T_VERDICT, T_MOTTO, T_NEXT = 39.5, (41.25, 42.6), 44.7, 48.15
VERDICT = "Worth it if you're nearby. Not worth a special trip."      # the user's VO, 2026-12-18
CUES = dict(hook=0.0, store=STOP[0], price=PRICE[0], pearls=16.7, tea=20.1, sweetness=25.2, value=28.6,
            reveal=T_CARD, gauge=T_GAUGE, beats=T_PASS, short=T_SHORT, board=T_BOARD, new1=T_NEW,
            verdict1=T_VERDICT[0], verdict2=T_VERDICT[1], motto=T_MOTTO, next=T_NEXT, end=DUR)


def p(t, a, n):
    return max(0.0, min(1.0, (t - a) / n))


def ease(x):
    return 1 - (1 - max(0.0, min(1.0, x))) ** 3


def win(t, a, b, fi=0.2, fo=0.2):
    return 0.0 if not a <= t < b else min(1.0, (t - a) / fi, (b - t) / fo)


def fade(im, k):
    if k >= 1:
        return im
    a = np.array(im); a[..., 3] = (a[..., 3] * max(0.0, k)).astype(np.uint8)
    return Image.fromarray(a)


def blank():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def headline(text, y, size=78):
    im = blank()
    ImageDraw.Draw(im).text((R.SAFE_CX, y), text, font=R.fit_font(text, 800, size), fill=(255, 255, 255, 255),
                            anchor="mm", stroke_width=6, stroke_fill=R.INK)
    return im


def chip(text, cy=395, size=32):
    im = blank()
    R._chip(ImageDraw.Draw(im), text, cy, R.fit_font(text, 760, size).size, P)
    return im


# ---- leaderboard (house look, plus a mystery row) ----
def board(rows, rows_in=1.0, footer=None, pulse=0.0):
    """rows: dicts name, sub, rank ('#1' or '#?'), index ('79' or '?'), per_oz (float|None), hi (bool)."""
    footer = MOTTO if footer is None else footer
    im = blank(); d = ImageDraw.Draw(im)
    R._card(d, P)
    d.text((540, 885), "NATIONAL LEADERBOARD", font=R._font(R.BOLD, 44), fill=R._rgba(P["text"]), anchor="mm")
    for i, row in enumerate(rows):
        k = max(0.0, min(1.0, rows_in * (len(rows) + 1) - i))
        if k <= 0:
            continue
        y0 = 950 + i * 128 + (1 - k) ** 2 * 60
        layer = blank(); d = ImageDraw.Draw(layer)
        hi = row["hi"]
        fg, sub = (P["card"], P["card"]) if hi else (P["text"], P["sub"])
        g = int(6 * pulse) if hi else 0
        d.rounded_rectangle([95 - g, y0 - g, 985 + g, y0 + 112 + g], 22,
                            fill=R._rgba(P["accent"] if hi else R._mix(P["card"], P["text"], .07)))
        d.text((130, y0 + 56), row["rank"], font=R._font(R.BOLD, 44), fill=R._rgba(fg), anchor="lm")
        d.text((250, y0 + 38), row["name"], font=R.fit_font(row["name"], R.BOARD_NAME_W, 38), fill=R._rgba(fg), anchor="lm")
        d.text((250, y0 + 82), row["sub"], font=R._font(R.REG, 26), fill=R._rgba(sub), anchor="lm")
        d.text((950, y0 + 56), row["index"], font=R._font(R.BOLD, 56), fill=R._rgba(fg), anchor="rm")
        if row.get("per_oz"):
            d.text((R.BOARD_PER_OZ_X, y0 + 56), R.per_oz_text(row["per_oz"]), font=R._font(R.BOLD, 30),
                   fill=R._rgba(fg if hi else P["sub"]), anchor="rm")
        im.alpha_composite(fade(layer, k)); d = ImageDraw.Draw(im)
    lines = [footer] if isinstance(footer, str) else list(footer)
    for j, line in enumerate(lines):           # 1 line at 1610; 2 lines: bold motto, then the rules
        y = 1610 if len(lines) == 1 else 1572 + j * 56
        d.text((540, y), line, font=R.fit_font(line, 860, 36 if j == 0 else 30, R.BOLD if j == 0 else R.REG),
               fill=R._rgba(P["text"] if (j == 0 and len(lines) > 1) else P["sub"]), anchor="mm")
    return R._place(im)


ROW_CHAHALO = dict(name=CHAHALO["name"], per_oz=CHAHALO["per_oz"])
CHICHA_WHERE = f"{CHICHA['city']}, {CHICHA['state']}"
HOOK_ROWS = [dict(ROW_CHAHALO, sub="Plano, TX · #1 in DFW", rank="#1", index="79", hi=False),
             dict(name=CHICHA["name"], sub=CHICHA_WHERE, rank="#?", index="?", per_oz=None, hi=True)]
FINAL_ROWS = [dict(name=CHICHA["name"], sub=f"{CHICHA_WHERE} · #1 in DFW", rank="#1", index=str(CHICHA_INDEX), per_oz=PER_OZ, hi=True),
              dict(ROW_CHAHALO, sub="Plano, TX · #2 in DFW", rank="#2", index="79", hi=False)]
RULES_LINE = "Pearls 30 · Tea 30 · Sweetness 20 · Value 20 = 100"
MOTTO = f"{R.bi.CERTIFIED_THRESHOLD}+ gets Certified"   # the channel motto (user, 2026-12-18)
SHORT = f"{R.bi.CERTIFIED_THRESHOLD - CHICHA_INDEX} SHORT OF CERTIFIED"


# ---- sub-score pill (top of frame, clear of the cup) ----
def pill(label, col, notes, k_count, done_cols):
    im = blank(); d = ImageDraw.Draw(im)
    mx = R.bi.PARTS[col]; s = round(CHICHA["parts"][col] * k_count)
    x0, y0, x1, y1 = 64, 250, 864, 470
    d.rounded_rectangle([x0, y0, x1, y1], 34, fill=R._rgba(P["card"], 240))
    d.text((x0 + 40, y0 + 46), label, font=R._font(R.BOLD, 34), fill=R._rgba(P["sub"]), anchor="lm")
    big = R._font(R.BOLD, 104)
    d.text((x0 + 40, y0 + 140), str(s), font=big, fill=R._rgba(P["text"]), anchor="lm")
    d.text((x0 + 48 + big.getlength(str(s)), y0 + 160), f"/{mx}", font=R._font(R.REG, 40), fill=R._rgba(P["sub"]), anchor="lm")
    for j, line in enumerate(notes):
        d.text((x1 - 40, y0 + 100 + j * 50), line, font=R.fit_font(line, 400, 34 if j == 0 else 30, R.BOLD if j == 0 else R.REG),
               fill=R._rgba(P["text"] if j == 0 else P["sub"]), anchor="rm")
    track = R._mix(P["card"], P["text"], .18)
    d.rounded_rectangle([x0 + 40, y1 - 28, x1 - 40, y1 - 18], 5, fill=R._rgba(track))
    if s:
        d.rounded_rectangle([x0 + 40, y1 - 28, x0 + 40 + (x1 - x0 - 80) * s / mx, y1 - 18], 5, fill=R._rgba(P["accent"]))
    # progress: 4 dots, filled for parts already scored
    for j, c in enumerate(R.bi.PARTS):
        cx = x1 - 40 - (3 - j) * 30
        on = c in done_cols
        d.ellipse([cx - 9, y0 + 37, cx + 9, y0 + 55], fill=R._rgba(P["text"] if on else track))
    return im


# ---- scorecard (house card) ----
def scorecard(reveal, gauge, show_index):
    drink = dict(shop_name=CHICHA["name"], city=CHICHA["city"], state=CHICHA["state"], price_usd=CHICHA["price"], size_oz=CHICHA["oz"],
                 **CHICHA["parts"])
    im = R.draw_scorecard(drink, PAL, reveal, gauge, show_index, None)
    return im


def frame(t, cache):
    out = blank()
    # hook
    if t < T_HOOK_END:
        k = win(t, 0, T_HOOK_END, 0.15, 0.2)
        key = ("hook", round(p(t, 0.15, 0.7), 2), round(0.5 + 0.5 * math.sin(t * 6), 1) if t > 1.0 else 0)
        if key not in cache:
            im = board(HOOK_ROWS, rows_in=key[1], pulse=key[2])
            im.alpha_composite(chip("BOBA INDEX #002", 250, 30))
            im.alpha_composite(headline("CAN IT BEAT 79?", 345))
            cache[key] = im
        out.alpha_composite(fade(cache[key], k))
    # stop chip / price chip
    for a, b, text in ((*STOP, f"STOP #2 · {CHICHA_WHERE.upper()}"),
                       (*PRICE, f"{CHICHA['oz']} OZ · ${CHICHA['price']:.2f} W/ TAX")):
        k = win(t, a, b)
        if k:
            out.alpha_composite(fade(cache.setdefault(text, chip(text)), k))
    # pills
    for i, (a, b, label, col, notes) in enumerate(PILLS):
        k = win(t, a, b, 0.25, 0.2)
        if k:
            cnt = round(ease(p(t, a + 0.15, 0.6)), 2)
            done = [c for (_, _, _, c, _) in PILLS[:i]] + ([col] if cnt >= 1 else [])
            key = ("pill", i, cnt, len(done))
            if key not in cache:
                cache[key] = pill(label, col, notes, cnt, done)
            dx = int((1 - ease(p(t, a, 0.3))) * -120)
            out.alpha_composite(fade(cache[key], k), (dx, 0)) if dx == 0 else \
                out.alpha_composite(fade(cache[key].crop((-dx, 0, W, H)), k), (0, 0))
    # scorecard reveal
    if T_CARD <= t < T_BOARD + 0.3:
        slide = ease(p(t, T_CARD, 0.4)); boardk = p(t, T_BOARD, 0.3)
        g = round(ease(p(t, T_GAUGE, SWEEP)), 3)
        key = ("card", g, t >= T_GAUGE)
        if key not in cache:
            cache[key] = scorecard((1, 1, 1, 1), g, t >= T_GAUGE)
        dy = int((1 - slide) * 400)
        out.alpha_composite(fade(cache[key].crop((0, 0, W, H - dy)), slide * (1 - boardk)), (0, dy))
        if t >= T_PASS:
            out.alpha_composite(fade(cache.setdefault("hl_pass", headline("80 BEATS 79", 265, 70)),
                                     ease(p(t, T_PASS, 0.3)) * (1 - boardk)))
        if t >= T_SHORT:                                # payoff 2: the Certified bar it didn't clear
            out.alpha_composite(fade(cache.setdefault("hl_short", headline(SHORT, 345, 46)),
                                     ease(p(t, T_SHORT, 0.3)) * (1 - boardk)))
    # final board
    if t >= T_BOARD:
        ri = round(p(t, T_BOARD + 0.1, 0.9), 2)
        key = ("final", ri)
        if key not in cache:
            cache[key] = board(FINAL_ROWS, rows_in=ri, footer=(MOTTO, RULES_LINE))
        out.alpha_composite(fade(cache[key], p(t, T_BOARD, 0.3)))
        k_new = ease(p(t, T_NEW, 0.3)) * (1 - p(t, T_MOTTO - 0.25, 0.25))
        if k_new:
            out.alpha_composite(fade(cache.setdefault("hl_new", chip("NEW #1", 335, 34)), k_new))
        k_m = ease(p(t, T_MOTTO, 0.3)) * (1 - p(t, T_NEXT - 0.25, 0.25))
        if k_m:
            out.alpha_composite(fade(cache.setdefault("hl_motto", headline(MOTTO.upper(), 330, 64)), k_m))
        if t >= T_NEXT:
            out.alpha_composite(fade(cache.setdefault("hl_next", headline("WHERE SHOULD WE GO NEXT?", 330, 56)),
                                     ease(p(t, T_NEXT, 0.3))))
        vk = tuple(round(ease(p(t, v, 0.3)), 2) for v in T_VERDICT)
        if vk[0]:
            out.alpha_composite(cache.setdefault(("verdict", vk), R_.draw_verdict(VERDICT, vk, PAL)))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if "--stills" in sys.argv:
        cache = {}
        for t in (3.0, 8.5, 14.0, 18.0, 22.5, 26.8, 30.4, 35.0, 37.0, 40.5, 43.5, 46.5, 50.0):
            frame(t, cache).save(OUT / f"still_{t:05.1f}.png")
        return
    n = int(DUR * FPS)
    mix = ("[0:a]volume=0.22[nat];[2:a]aresample=48000,aformat=channel_layouts=stereo,"
           "loudnorm=I=-14:TP=-1.5:LRA=11[vo];[nat][vo]amix=inputs=2:normalize=0:duration=longest,"
           f"alimiter=limit=0.89,atrim=0:{DUR}[a]")
    rc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "rgba",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", VO,
                           "-filter_complex", f"[0:v][1:v]overlay=0:0:shortest=1[v];{mix}", "-map", "[v]", "-map", "[a]",
                           "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                           "-t", str(DUR), "-movflags", "+faststart", str(OUT / "ep002_final_vo.mp4")], stdin=subprocess.PIPE)
    gs = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                           str(OUT / "overlay_greenscreen_vo.mp4")], stdin=subprocess.PIPE)
    bg = Image.new("RGBA", (W, H), (*GREEN, 255))
    cache = {}
    for i in range(n):
        f = frame(i / FPS, cache)
        rc.stdin.write(f.tobytes())
        gs.stdin.write(Image.alpha_composite(bg, f).convert("RGB").tobytes())
        if len(cache) > 400:
            cache.clear()
    for proc in (rc, gs):
        proc.stdin.close()
        assert proc.wait() == 0
    json.dump(CUES, open(OUT / "cues.json", "w"), indent=1)


if __name__ == "__main__":
    main()
