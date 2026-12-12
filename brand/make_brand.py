"""Boba Index channel art, drawn from the same Speed Gauge theme as the overlays.

    python brand/make_brand.py            # writes into brand/

Files (YouTube specs):
  logo_a_gauge.png, logo_b_stamp.png, logo_c_monogram.png   800x800 profile picture options (shown as a 98 px circle)
  logo_options.jpg                                          the three side by side, as circles
  logo.png                                                  the chosen profile picture (CHOSEN_LOGO)
  banner.png                                                2560x1440; text kept inside the 1546x423 centre safe area
  watermark.png                                             150x150 transparent, for Studio > Customization > Branding
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render as R  # noqa: E402

OUT = Path(__file__).resolve().parent
SS = 4                                    # draw 4x larger, then shrink: smooth edges
P = R._pal(R.PALETTE)
CARD, TEXT, SUB, ACC = P["card"], P["text"], P["sub"], P["accent"]
PEARL = (28, 17, 10)
TAGLINE = "Ranking every boba shop in America"
RUBRIC = "Pearls 30 · Tea 30 · Sweetness 20 · Value 20 · 90+ gets Certified"
BANNER, BANNER_SAFE = (2560, 1440), (1546, 423)
CHOSEN_LOGO = "logo_a_gauge.png"          # picked 2026-12-12


def _pearl(d, cx, cy, r, base=PEARL):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=R._rgba(base))
    hl = R._mix(base, (255, 255, 255), .55)
    d.ellipse([cx - r * .55, cy - r * .62, cx - r * .05, cy - r * .2], fill=R._rgba(hl, 210))


def _gauge(d, cx, cy, r, width, value=0.92, ticks=True):
    """Half-circle gauge, accent sweep to `value`, cream needle, boba pearl as the pivot."""
    box = [cx - r, cy - r, cx + r, cy + r]
    d.arc(box, 180, 360, fill=R._rgba(R._mix(CARD, TEXT, .2)), width=width)
    d.arc(box, 180, 180 + 180 * value, fill=R._rgba(ACC), width=width)
    if ticks:
        for i in range(11):
            a = math.radians(180 + 18 * i)
            r1, r2 = r - width * 1.25, r - width * (1.6 if i % 5 else 1.95)
            d.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + r2 * math.cos(a), cy + r2 * math.sin(a))],
                   fill=R._rgba(SUB), width=max(2, width // 6))
    a = math.radians(180 + 180 * value)
    d.line([(cx, cy), (cx + r * .78 * math.cos(a), cy + r * .78 * math.sin(a))], fill=R._rgba(TEXT), width=width // 2)
    _pearl(d, cx, cy, width * .95)


def _circle_canvas(size, bg):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([0, 0, size - 1, size - 1], fill=R._rgba(bg))
    return im


def logo_gauge(size=800):
    S = size * SS
    im = Image.new("RGBA", (S, S), R._rgba(CARD))
    d = ImageDraw.Draw(im)
    _gauge(d, S / 2, S * .60, S * .33, int(S * .075))
    d.text((S / 2, S * .80), "BOBA INDEX", font=R._font(R.BOLD, int(S * .085)), fill=R._rgba(TEXT), anchor="mm")
    return im.resize((size, size), Image.LANCZOS)


def logo_stamp(size=800):
    S = size * SS
    im = Image.new("RGBA", (S, S), R._rgba(TEXT))
    st = R._stamp_image(CARD, size=int(S * .36), angle=-8)
    R._paste_center(im, st, S / 2, S / 2)
    return im.resize((size, size), Image.LANCZOS)


def logo_monogram(size=800):
    S = size * SS
    im = Image.new("RGBA", (S, S), R._rgba(ACC))
    d = ImageDraw.Draw(im)
    f = R._font(R.BOLD, int(S * .52))
    d.text((S * .47, S * .56), "B", font=f, fill=R._rgba(CARD), anchor="rm")
    # an "i" whose dot is a boba pearl
    stem_w, x = S * .095, S * .56
    d.rounded_rectangle([x, S * .41, x + stem_w, S * .74], int(stem_w / 3), fill=R._rgba(CARD))
    _pearl(d, x + stem_w / 2, S * .29, S * .085)
    return im.resize((size, size), Image.LANCZOS)


def circle_preview(logos, pad=40, size=360):
    sheet = Image.new("RGB", (len(logos) * (size + pad) + pad, size + 2 * pad + 60), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(logos):
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
        x = pad + i * (size + pad)
        sheet.paste(im.resize((size, size), Image.LANCZOS).convert("RGB"), (x, pad), mask)
        d.text((x + size / 2, size + pad + 30), name, font=R._font(R.BOLD, 30), fill=(235, 235, 235), anchor="mm")
    return sheet


def banner():
    W, H = BANNER
    S = SS // 2                                    # 2x is plenty at this size
    im = Image.new("RGBA", (W * S, H * S), R._rgba(CARD))
    d = ImageDraw.Draw(im)
    # quiet pearl scatter outside the safe area
    import random
    rnd = random.Random(7)
    sx0, sy0 = (W - BANNER_SAFE[0]) / 2 * S, (H - BANNER_SAFE[1]) / 2 * S
    sx1, sy1 = sx0 + BANNER_SAFE[0] * S, sy0 + BANNER_SAFE[1] * S
    for _ in range(140):
        x, y = rnd.uniform(0, W * S), rnd.uniform(0, H * S)
        if sx0 - 60 * S < x < sx1 + 60 * S and sy0 - 60 * S < y < sy1 + 60 * S:
            continue
        _pearl(d, x, y, rnd.uniform(14, 34) * S, R._mix(CARD, PEARL, .55))
    # safe-area content: gauge mark | wordmark, tagline, rubric
    cy = H * S / 2
    _gauge(d, sx0 + 230 * S, cy + 70 * S, 175 * S, int(38 * S))
    tx = sx0 + 470 * S
    d.text((tx, cy - 70 * S), "BOBA INDEX", font=R._font(R.BOLD, 150 * S), fill=R._rgba(TEXT), anchor="lm")
    d.text((tx, cy + 55 * S), TAGLINE, font=R.fit_font(TAGLINE, 1040 * S, 62 * S, R.REG), fill=R._rgba(ACC), anchor="lm")
    d.text((tx, cy + 135 * S), RUBRIC, font=R.fit_font(RUBRIC, 1040 * S, 34 * S, R.REG), fill=R._rgba(SUB), anchor="lm")
    return im.resize((W, H), Image.LANCZOS)


def watermark(size=150):
    S = size * SS
    im = _circle_canvas(S, CARD)
    d = ImageDraw.Draw(im)
    _gauge(d, S / 2, S * .62, S * .34, int(S * .09), ticks=False)
    return im.resize((size, size), Image.LANCZOS)


def make_all(out=OUT):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    logos = [("A  Gauge", logo_gauge()), ("B  Stamp", logo_stamp()), ("C  Monogram", logo_monogram())]
    paths = []
    for (name, im), fname in zip(logos, ["logo_a_gauge.png", "logo_b_stamp.png", "logo_c_monogram.png"]):
        im.convert("RGB").save(out / fname); paths.append(out / fname)
    circle_preview(logos).save(out / "logo_options.jpg", quality=92); paths.append(out / "logo_options.jpg")
    Image.open(out / CHOSEN_LOGO).save(out / "logo.png"); paths.append(out / "logo.png")
    banner().convert("RGB").save(out / "banner.png"); paths.append(out / "banner.png")
    watermark().save(out / "watermark.png"); paths.append(out / "watermark.png")
    return paths


if __name__ == "__main__":
    for p in make_all():
        print(p)
