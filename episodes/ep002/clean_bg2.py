"""Ep 2 car shots: keep the cup upright and centred, and give it a portrait-mode background
(drink and hand sharp; everything else blurred, darkened, desaturated; dark areas such as the car's
centre screen crushed to black).

Usage: python clean_bg2.py <src> <start_s> <dur_s> <out.mp4> [--isnet-mask-until S] [--dark-top]
Pass 1: rembg masks every 2nd frame. U2-Net = what stays sharp; IS-Net (cup only, no hand) = where the
cup is and how it leans. Pass 2: per frame, rotate the cup upright and move it to the horizontal
centre (smoothed over ~0.5 s so it doesn't jitter), then composite. Video only, 1080x1920 @ 30.
--isnet-mask-until S: also limit the sharp area to a dilated IS-Net mask for the first S seconds
(keeps the steering wheel out of IMG_3837's mask). --cut-below-cup: nothing under the
cup's base stays sharp. --dark-top: drop near-black pixels in the top
half of the sharp mask (IMG_3838's screen).
"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image
from rembg import new_session, remove

SRC, SS, DUR, OUT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
args = sys.argv[5:]
ISNET_MASK_UNTIL = float(args[args.index("--isnet-mask-until") + 1]) if "--isnet-mask-until" in args else -1
DARK_TOP = "--dark-top" in args
CUT_BELOW = "--cut-below-cup" in args                     # nothing under the cup stays sharp (steering wheel)
W, H, FPS = 1080, 1920, 30
MW, MH = 360, 640
SX = W / MW
u2, isn = new_session("u2net"), new_session("isnet-general-use")
KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))


def frames():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(SS), "-t", str(DUR), "-i", SRC,
                            "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    dec.wait()


def cup_stats(m_isnet):
    """Centre (x, y) and lean (degrees, + = top leans right) of the largest IS-Net blob, in mask px."""
    b = (m_isnet > 200).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    blob = lab == k
    span = np.array([(np.flatnonzero(r)[-1] - np.flatnonzero(r)[0]) if r.any() else 0 for r in blob])
    rows = np.flatnonzero(span >= 0.6 * np.median(span[span > 0]))   # cup rows: skip narrow fingers/straw
    y0, y1 = rows[0], rows[-1]
    h = y1 - y0
    rr = [r for r in range(int(y0 + 0.4 * h), int(y1 - 0.05 * h)) if blob[r].any()]
    mids = np.array([np.flatnonzero(blob[r])[[0, -1]].mean() for r in rr]); rr = np.array(rr, float)
    keep = np.ones(len(rr), bool)
    for _ in range(3):                                  # line through the body's row midpoints, outliers dropped
        k_, c_ = np.polyfit(rr[keep], mids[keep], 1)
        res = np.abs(mids - (k_ * rr + c_)); keep = res <= max(2.0, np.percentile(res, 70))
    lean = np.degrees(np.arctan(-k_))                   # + = top leans right
    yc = (y0 + y1) / 2
    tx = bx = k_ * yc + c_; ty = by = yc
    return (tx + bx) / 2, (ty + by) / 2, float(np.clip(lean, -15, 15)), float(y1)


# ---- pass 1: masks + cup position ----
sharp, stats, n = {}, {}, 0
for i, rgb in enumerate(frames()):
    n = i + 1
    if i % 2:
        continue
    small = cv2.resize(rgb, (MW, MH), interpolation=cv2.INTER_AREA)
    im = Image.fromarray(small)
    m = np.asarray(remove(im, session=u2, only_mask=True), np.float32) / 255
    mi = np.asarray(remove(im, session=isn, only_mask=True), np.uint8)
    if DARK_TOP:
        top = np.arange(MH)[:, None] < MH * 0.5
        m = m * ~(top & (small.mean(axis=2) < 50))
    if i / FPS < ISNET_MASK_UNTIL:
        d = cv2.dilate((mi > 96).astype(np.uint8) * 255, KERNEL).astype(np.float32) / 255
        m = m * cv2.GaussianBlur(d, (31, 31), 0)
    sharp[i] = m
    stats[i] = cup_stats(mi)


def series(idx):
    keys = sorted(k for k, v in stats.items() if v is not None)
    xs = np.array(keys, float)
    vals = np.array([stats[k][idx] for k in keys])
    full = np.interp(np.arange(n), xs, vals)
    return cv2.GaussianBlur(full.reshape(1, -1).astype(np.float32), (0, 0), sigmaX=7).ravel()   # ~0.5 s


cx, cy, lean, bottom = series(0) * SX, series(1) * SX, series(2), series(3) * SX
TY = float(np.median(cy))                       # keep each shot's own height, steady


def mask_at(i):
    if i in sharp:
        return sharp[i]
    a, b = sharp.get(i - 1), sharp.get(i + 1)
    return a if b is None else (b if a is None else 0.5 * (a + b))


def background(rgb):
    small = cv2.resize(rgb, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 9)
    bg = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    grey = bg.mean(axis=2, keepdims=True)
    bg = grey + (bg - grey) * 0.55
    return np.clip((bg - 55) * (0.6 * 255 / 200), 0, 255)


# ---- pass 2: straighten, centre, composite ----
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                        "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i, rgb in enumerate(frames()):
    A = cv2.getRotationMatrix2D((float(cx[i]), float(cy[i])), float(lean[i]), 1.0)   # rotate the lean away
    A[0, 2] += W / 2 - cx[i]
    A[1, 2] += TY - cy[i]
    warped = cv2.warpAffine(rgb, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
    full = cv2.resize(mask_at(i), (W, H), interpolation=cv2.INTER_LINEAR)
    if CUT_BELOW:                                       # soft cut 40-100 px under the cup's base
        ramp = np.clip((np.arange(H) - (bottom[i] + 40)) / 60, 0, 1)[:, None]
        full = full * (1 - ramp)
    full = cv2.warpAffine(full, A, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    full = cv2.GaussianBlur(full, (0, 0), 5)[..., None]
    out = warped.astype(np.float32) * full + background(warped) * (1 - full)
    enc.stdin.write(out.astype(np.uint8).tobytes())
enc.stdin.close()
assert enc.wait() == 0
print(OUT, n, "frames; lean deg min/max", round(float(lean.min()), 1), round(float(lean.max()), 1),
      "x shift px min/max", round(float((W / 2 - cx).min())), round(float((W / 2 - cx).max())))
