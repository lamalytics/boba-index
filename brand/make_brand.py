"""Boba Index channel art, drawn from the same Speed Gauge theme as the overlays.

    python brand/make_brand.py            # writes into brand/

Files (YouTube specs):
  logo_a_gauge.png, logo_b_stamp.png, logo_c_monogram.png   800x800 profile picture options (shown as a 98 px circle)
  logo_options.jpg                                          the three side by side, as circles
  logo.png                                                  the chosen profile picture (CHOSEN_LOGO)
  banner.png                                                2560x1440; text kept inside the 1546x423 centre safe area
  watermark.png                                             150x150 transparent, for Studio > Customization > Branding
  social/avatar_1080.png                                    Instagram + TikTok profile picture (same gauge, 1080x1080)
  social/profile_preview.png                                the avatar at each app's real display size, as circles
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
P = R._pal("brown_sugar")               # base colours for the brown_sugar theme and logo options B/C
CARD, TEXT, SUB, ACC = P["card"], P["text"], P["sub"], P["accent"]
PEARL = (28, 17, 10)
TAGLINE = "Ranking every boba shop in America"
RUBRIC = "Pearls 30 · Tea 30 · Sweetness 20 · Value 20 · 90+ gets Certified"
BANNER, BANNER_SAFE = (2560, 1440), (1546, 423)
CHOSEN_LOGO = "logo_a_gauge.png"          # picked 2026-12-12
THEME = "caramel"                         # picked 2026-12-12 (brown_sugar | caramel | milk_tea)

# bg -> bg2 is a top-to-bottom gradient. Video overlays use render.PALETTE (caramel by default).
THEMES = {
    "brown_sugar": dict(bg=CARD, bg2=CARD, text=TEXT, sub=SUB, sweep=ACC, tagline=ACC,
                        track=R._mix(CARD, TEXT, .2), scatter=R._mix(CARD, PEARL, .55)),
    "caramel":     dict(bg=(214, 146, 80), bg2=(168, 98, 46), text=(255, 247, 233), sub=(255, 228, 192),
                        sweep=(255, 247, 233), tagline=(59, 34, 18), track=(150, 88, 42), scatter=(48, 28, 15)),
    "milk_tea":    dict(bg=(250, 239, 221), bg2=(236, 210, 170), text=(59, 42, 30), sub=(120, 88, 60),
                        sweep=(205, 122, 52), tagline=(196, 112, 44), track=(226, 200, 162), scatter=PEARL),
}


def _pearl(d, cx, cy, r, base=PEARL):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=R._rgba(base))
    hl = R._mix(base, (255, 255, 255), .55)
    d.ellipse([cx - r * .55, cy - r * .62, cx - r * .05, cy - r * .2], fill=R._rgba(hl, 210))


def _theme(theme):
    if theme not in THEMES:
        raise ValueError(f"theme must be one of {list(THEMES)}, got {theme!r}")
    return THEMES[theme]


def _fill_bg(im, T):
    """Vertical gradient bg -> bg2 (flat when they match)."""
    import numpy as np
    w, h = im.size
    k = np.linspace(0, 1, h)[:, None, None]
    rows = (np.array(T["bg"]) * (1 - k) + np.array(T["bg2"]) * k).astype(np.uint8)
    im.paste(Image.fromarray(np.repeat(rows, w, axis=1), "RGB").convert("RGBA"))


def _gauge(d, cx, cy, r, width, T, value=0.92, ticks=True):
    """Half-circle gauge, sweep to `value`, needle, boba pearl as the pivot."""
    box = [cx - r, cy - r, cx + r, cy + r]
    d.arc(box, 180, 360, fill=R._rgba(T["track"]), width=width)
    d.arc(box, 180, 180 + 180 * value, fill=R._rgba(T["sweep"]), width=width)
    if ticks:
        for i in range(11):
            a = math.radians(180 + 18 * i)
            r1, r2 = r - width * 1.25, r - width * (1.6 if i % 5 else 1.95)
            d.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + r2 * math.cos(a), cy + r2 * math.sin(a))],
                   fill=R._rgba(T["sub"]), width=max(2, width // 6))
    a = math.radians(180 + 180 * value)
    d.line([(cx, cy), (cx + r * .78 * math.cos(a), cy + r * .78 * math.sin(a))], fill=R._rgba(T["text"]),
           width=width // 2)
    _pearl(d, cx, cy, width * .95)


def _circle_canvas(size, T):
    full = Image.new("RGBA", (size, size))
    _fill_bg(full, T)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    im.paste(full, (0, 0), mask)
    return im


def logo_gauge(size=800, theme=THEME):
    T, S = _theme(theme), size * SS
    im = Image.new("RGBA", (S, S))
    _fill_bg(im, T)
    d = ImageDraw.Draw(im)
    _gauge(d, S / 2, S * .60, S * .33, int(S * .075), T)
    d.text((S / 2, S * .80), "BOBA INDEX", font=R._font(R.BOLD, int(S * .085)), fill=R._rgba(T["text"]), anchor="mm")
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


def banner(theme=THEME):
    T, (W, H) = _theme(theme), BANNER
    S = SS // 2                                    # 2x is plenty at this size
    im = Image.new("RGBA", (W * S, H * S))
    _fill_bg(im, T)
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
        _pearl(d, x, y, rnd.uniform(14, 34) * S, T["scatter"])
    # safe-area content: gauge mark | wordmark, tagline, rubric
    cy = H * S / 2
    _gauge(d, sx0 + 230 * S, cy + 70 * S, 175 * S, int(38 * S), T)
    tx = sx0 + 470 * S
    d.text((tx, cy - 70 * S), "BOBA INDEX", font=R._font(R.BOLD, 150 * S), fill=R._rgba(T["text"]), anchor="lm")
    d.text((tx, cy + 55 * S), TAGLINE, font=R.fit_font(TAGLINE, 1040 * S, 62 * S, R.REG), fill=R._rgba(T["tagline"]),
           anchor="lm")
    d.text((tx, cy + 135 * S), RUBRIC, font=R.fit_font(RUBRIC, 1040 * S, 34 * S, R.REG), fill=R._rgba(T["sub"]),
           anchor="lm")
    return im.resize((W, H), Image.LANCZOS)


def theme_preview():
    """Banner + round logo for every theme, stacked, to pick from."""
    rows = []
    for name in THEMES:
        b = banner(name).resize((1280, 720), Image.LANCZOS).convert("RGB")
        lg = logo_gauge(400, name)
        mask = Image.new("L", (400, 400), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 399, 399], fill=255)
        row = Image.new("RGB", (1280 + 480, 780), (24, 24, 24))
        row.paste(b, (20, 20))
        row.paste(lg.convert("RGB"), (1340, 180), mask)
        ImageDraw.Draw(row).text((1540, 640), name, font=R._font(R.BOLD, 40), fill=(235, 235, 235), anchor="mm")
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * r.height))
    return sheet


def watermark(size=150, theme=THEME):
    T, S = _theme(theme), size * SS
    im = _circle_canvas(S, T)
    d = ImageDraw.Draw(im)
    _gauge(d, S / 2, S * .62, S * .34, int(S * .09), T, ticks=False)
    return im.resize((size, size), Image.LANCZOS)


# profile picture: (upload size, size the app shows it at). Sources: Buffer 2026 image-size guide.
PROFILE_SPECS = {"YouTube": (800, 98), "Instagram": (320, 110), "TikTok": (200, 100)}


def social_avatar(size=1080, theme=THEME):
    """Same gauge as logo.png, larger, so Instagram and TikTok can downscale it cleanly."""
    return logo_gauge(size, theme).convert("RGB")


def profile_preview(avatar, pad=40):
    """The avatar as each app shows it: a small circle. Checks the wordmark still reads."""
    shown = [s for _, s in PROFILE_SPECS.values()]
    W = sum(shown) + pad * (len(shown) + 1) + 120
    sheet = Image.new("RGB", (W, max(shown) + 2 * pad + 40), (250, 250, 250))
    d = ImageDraw.Draw(sheet)
    x = pad
    for name, (_, s) in PROFILE_SPECS.items():
        mask = Image.new("L", (s, s), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, s - 1, s - 1], fill=255)
        sheet.paste(avatar.resize((s, s), Image.LANCZOS), (x, pad), mask)
        d.text((x + s / 2, pad + max(shown) + 22), f"{name} {s}px", font=R._font(R.REG, 16), fill=(60, 60, 60), anchor="mm")
        x += s + pad + 40
    return sheet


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
    theme_preview().save(out / "theme_options.jpg", quality=90); paths.append(out / "theme_options.jpg")
    (out / "social").mkdir(exist_ok=True)
    av = social_avatar()
    av.save(out / "social" / "avatar_1080.png"); paths.append(out / "social" / "avatar_1080.png")
    profile_preview(av).save(out / "social" / "profile_preview.png"); paths.append(out / "social" / "profile_preview.png")
    return paths


if __name__ == "__main__":
    for p in make_all():
        print(p)
