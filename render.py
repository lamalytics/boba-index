"""Boba Index overlays: "Speed Gauge" theme (mockups #21-25).

Transparent 1080x1920 PNGs to drop onto the video in CapCut / Premiere.

    import render
    render.render_episode(1)          # -> overlays/ep001/01_pearls.png ... 06_leaderboard.png

Frames 1-4 reveal one part each; frame 5 reveals the Boba Index (+ stamp if Certified);
frame 6 is the national leaderboard end card.
"""
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

import boba_index as bi

# ---- settings -------------------------------------------------------------
PALETTE = "caramel"         # house look, matches the channel art. Others: brown_sugar, matcha, taro, thai_tea, milk_ink
OUT_ROOT = Path(__file__).parent / "overlays"

PALETTES = {
    "brown_sugar": dict(card=(59, 42, 30), text=(244, 230, 208), sub=(200, 175, 145), accent=(217, 160, 102)),
    "matcha":      dict(card=(40, 56, 38), text=(238, 243, 226), sub=(185, 205, 170), accent=(155, 197, 61)),
    "taro":        dict(card=(60, 45, 87), text=(241, 233, 255), sub=(200, 185, 230), accent=(201, 167, 255)),
    "thai_tea":    dict(card=(78, 42, 20), text=(255, 241, 224), sub=(240, 195, 150), accent=(255, 140, 43)),
    "milk_ink":    dict(card=(255, 255, 255), text=(27, 27, 27), sub=(110, 100, 90), accent=(228, 87, 46)),
    # matches the channel art (brand/make_brand.py, THEME "caramel"); `shade`/`gauge`/`needle` are thumbnail-only
    "caramel":     dict(card=(176, 104, 50), text=(255, 247, 233), sub=(255, 226, 188), accent=(255, 247, 233),
                        shade=(168, 98, 46), gauge=(214, 146, 80), needle=(59, 34, 18)),
}
W, H = 1080, 1920
FONTS = Path(__file__).parent / "fonts"
BOLD, REG = "Poppins-Bold.ttf", "Poppins-Regular.ttf"

# Layout (pixels on the 1080x1920 frame). Card sits above the Shorts caption/button area.
CARD = (60, 800, 1020, 1660)
CARD_TEXT_WIDTH = 860
GAUGE = (540, 1150, 250)                  # centre x, centre y, radius
STAMP_CENTER, STAMP_SIZE = (900, 790), 120

# Everything above is drawn on a full-size "design" canvas, then scaled + moved into the Shorts
# safe zone (clear of the top bar, the like/comment buttons on the right and the title at the bottom).
PLACE_SCALE, PLACE_OFFSET = 0.8, (2, -198)     # screen = design * scale + offset


def _screen_box(box):
    s, (ox, oy) = PLACE_SCALE, PLACE_OFFSET
    return tuple(int(v * s + (ox if i % 2 == 0 else oy)) for i, v in enumerate(box))


GAUGE_NUMBER_BOX = _screen_box((400, 960, 680, 1110))   # where the Index number appears (screen px)
STAMP_BOX = _screen_box((830, 660, 970, 770))           # area only the stamp ever touches (screen px)
LABELS = {"pearls_30": "Pearls", "tea_30": "Tea", "sweetness_20": "Sweetness", "value_20": "Value"}
FRAME_NAMES = ["01_pearls.png", "02_tea.png", "03_sweetness.png", "04_value.png", "05_index.png"]


# ---- helpers --------------------------------------------------------------
def _font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def fit_font(text: str, max_width: int, size: int, name: str = BOLD) -> ImageFont.FreeTypeFont:
    """Largest font (<= size) that fits text into max_width."""
    while size > 12 and _font(name, size).getlength(text) > max_width:
        size -= 2
    return _font(name, size)


def _pal(palette):
    if palette not in PALETTES:
        raise ValueError(f"palette must be one of {list(PALETTES)}, got {palette!r}")
    return PALETTES[palette]


def _mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def _rgba(c, a=255):
    return (*c[:3], a)


def _pearl(d, cx, cy, r, color):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_rgba(color))
    d.ellipse([cx - r * .55, cy - r * .6, cx - r * .1, cy - r * .2], fill=_rgba(_mix(color, (255, 255, 255), .6), 200))


def _stamp_image(color, size=STAMP_SIZE, angle=14):
    S = size
    im = Image.new("RGBA", (S * 3, S * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = S * 1.5
    r, r2 = S, S * .8
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=_rgba(color), width=int(S * .07))
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], outline=_rgba(color), width=int(S * .03))
    d.text((cx, cy + S * .08), "CERTIFIED", font=fit_font("CERTIFIED", int(r2 * 1.75), int(S * .34)),
           fill=_rgba(color), anchor="mm")
    _pearl(d, cx, cy - S * .42, S * .15, color)
    d.text((cx, cy + S * .45), "BOBA INDEX", font=_font(BOLD, int(S * .13)), fill=_rgba(color), anchor="mm")
    a = np.array(im)
    rng = np.random.default_rng(3)                       # fixed seed: same ink texture every episode
    a[..., 3] = (a[..., 3] * (rng.random(a.shape[:2]) > .10)).astype(np.uint8)
    return Image.fromarray(a).rotate(angle, expand=True, resample=Image.BICUBIC)


def _paste_center(base, im, cx, cy):
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def _place(design: Image.Image) -> Image.Image:
    """Scale the full-size design canvas into the safe zone."""
    s, (ox, oy) = PLACE_SCALE, PLACE_OFFSET
    small = design.resize((int(W * s), int(H * s)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    top = max(0, -oy)                                   # rows pushed above the frame are cropped
    out.alpha_composite(small.crop((0, top, small.width, min(small.height, H - oy))), (ox, max(0, oy)))
    return out


# ---- price chip (inside the Value tile) ----
PRICE_NOTE = "w/ tax"             # house rule: price_usd is what you paid, tax included
PRICE_DETAIL_W = 240              # design px for "$8.65 w/ tax · 20 oz", right of the VALUE label
PRICE_PER_OZ_SIZE = 40            # "43¢/oz", right of the score


def _num(x):
    return None if x is None or pd.isna(x) else float(x)


def per_oz_text(per):
    """0.433 -> "43¢/oz"; 1.2 -> "$1.20/oz"; missing -> None. One format for the card and the leaderboard."""
    per = _num(per)
    if per is None:
        return None
    return f"{round(per * 100)}¢/oz" if per < 0.995 else f"${per:.2f}/oz"


def price_label(drink: dict):
    """("43¢/oz", "$8.65 w/ tax · 20 oz") for the Value tile, or None if price or size is missing."""
    price, size = _num(drink.get("price_usd")), _num(drink.get("size_oz"))
    if price is None or not size:
        return None
    per_oz = per_oz_text(price / size)
    size_txt = f"{size:g}" if size == int(size) else f"{size:.1f}"
    return per_oz, f"${price:.2f} {PRICE_NOTE} · {size_txt} oz"


def _price_chip(d, drink, x0, y0, k, P):
    """Draw the price chip into the Value tile at (x0, y0), faded in by k (0..1)."""
    label = price_label(drink)
    if label is None or k <= 0:
        return
    per_oz, detail = label
    a = int(255 * min(1.0, k))
    right = x0 + 402
    d.text((right, y0 + 38), detail, font=fit_font(detail, PRICE_DETAIL_W, 24, REG), fill=_rgba(P["sub"], a), anchor="rm")
    d.text((right, y0 + 100), per_oz, font=_font(BOLD, PRICE_PER_OZ_SIZE), fill=_rgba(P["text"], a), anchor="rm")


def _card(d, P):
    d.rounded_rectangle(CARD, 40, fill=_rgba(P["card"], 240))
    d.rounded_rectangle([360, 770, 720, 830], 30, fill=_rgba(P["accent"]))
    d.text((540, 800), "BOBA INDEX", font=_font(BOLD, 34), fill=_rgba(P["card"]), anchor="mm")


# ---- public ---------------------------------------------------------------
def render_stamp(out, palette: str = PALETTE) -> Path:
    """The Certified stamp on its own (for thumbnails or a separate overlay)."""
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    _stamp_image(_pal(palette)["accent"], size=300).save(out)
    return out


_STAMP_CACHE = {}


def draw_scorecard(drink: dict, palette: str = PALETTE, reveal=(1, 1, 1, 1), gauge: float = 1.0,
                   show_index: bool = True, stamp: float = None) -> Image.Image:
    """One scorecard image. Used by the static frames and by motion.py.
    reveal: per part 0 (hidden) .. 1 (full); in between counts the number up.
    gauge: 0..1 share of the Index swept by the needle. show_index False shows "?".
    stamp: None = no stamp; 1 = landed; >1 = bigger and fainter (mid-slam)."""
    P = _pal(palette)
    track = _mix(P["card"], P["text"], .18)
    tile_bg = _mix(P["card"], P["text"], .07)
    index = int(sum(int(drink[k]) for k in bi.PARTS))
    shop_line = f"{drink['shop_name']} · {drink['city']}, {drink['state']}"
    cx, cy, r = GAUGE
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _card(d, P)
    swept = index * max(0.0, min(1.0, gauge))
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=_rgba(track), width=44)
    if swept > 0:
        d.arc([cx - r, cy - r, cx + r, cy + r], 180, 180 + 180 * swept / 100, fill=_rgba(P["accent"]), width=44)
    ang = math.radians(180 + 180 * swept / 100)
    d.line([(cx, cy), (cx + (r - 60) * math.cos(ang), cy + (r - 60) * math.sin(ang))], fill=_rgba(P["text"]), width=10)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=_rgba(P["text"]))
    d.text((cx, cy - 110), str(round(swept)) if show_index else "?", font=_font(BOLD, 120),
           fill=_rgba(P["text"] if show_index else P["sub"]), anchor="mm")
    d.text((cx, cy + 50), shop_line, font=fit_font(shop_line, CARD_TEXT_WIDTH, 34, REG), fill=_rgba(P["sub"]), anchor="mm")
    for i, (col, mx) in enumerate(bi.PARTS.items()):
        x0, y0 = 95 + (i % 2) * 455, 1250 + (i // 2) * 195
        k = max(0.0, min(1.0, reveal[i]))
        d.rounded_rectangle([x0, y0, x0 + 430, y0 + 175], 24, fill=_rgba(tile_bg))
        d.text((x0 + 28, y0 + 38), LABELS[col].upper(), font=_font(BOLD, 28), fill=_rgba(P["sub"]), anchor="lm")
        d.rounded_rectangle([x0 + 28, y0 + 148, x0 + 402, y0 + 158], 5, fill=_rgba(track))
        if k > 0:
            s = round(int(drink[col]) * k)
            d.text((x0 + 28, y0 + 100), str(s), font=_font(BOLD, 72), fill=_rgba(P["text"]), anchor="lm")
            d.text((x0 + 28 + _font(BOLD, 72).getlength(str(s)) + 12, y0 + 112), f"/{mx}",
                   font=_font(REG, 32), fill=_rgba(P["sub"]), anchor="lm")
            if s:
                d.rounded_rectangle([x0 + 28, y0 + 148, x0 + 28 + 374 * s / mx, y0 + 158], 5, fill=_rgba(P["accent"]))
            if col == "value_20":
                _price_chip(d, drink, x0, y0, k, P)
        else:
            d.text((x0 + 28, y0 + 100), "–", font=_font(BOLD, 72), fill=_rgba(track), anchor="lm")
    if stamp is not None and index >= bi.CERTIFIED_THRESHOLD:
        key = (palette, round(stamp, 2))
        if key not in _STAMP_CACHE:
            st = _stamp_image(P["accent"])
            if stamp != 1:
                st = st.resize((int(st.width * stamp), int(st.height * stamp)), Image.BICUBIC)
                a = np.array(st); a[..., 3] = (a[..., 3] * min(1.0, 1 / stamp ** 2)).astype(np.uint8)
                st = Image.fromarray(a)
            _STAMP_CACHE[key] = st
        _paste_center(im, _STAMP_CACHE[key], *STAMP_CENTER)
    return _place(im)


def render_scorecard(drink: dict, out_dir, palette: str = PALETTE) -> list:
    """Five frames: one part revealed per frame, then the Index (+ stamp if Certified)."""
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for frame in range(1, 6):
        final = frame == 5
        im = draw_scorecard(drink, palette, reveal=[1 if i < frame else 0 for i in range(4)],
                            gauge=1 if final else 0, show_index=final, stamp=1 if final else None)
        p = out_dir / FRAME_NAMES[frame - 1]
        im.save(p)
        paths.append(p)
    return paths


_key = bi.shop_key      # one definition of "same shop" for the whole kit


def leaderboard_rows(board, highlight: tuple, top_n: int = 5) -> list:
    """Rows for the end card: the top N; if the highlighted shop isn't in it, it replaces the last slot."""
    rows = board.to_dict("records")
    target = _key(*highlight)
    for row in rows:
        row["highlight"] = _key(row["shop_name"], row["city"], row["state"]) == target
    top = rows[:top_n]
    if not any(r["highlight"] for r in top):
        hit = [r for r in rows if r["highlight"]]
        if hit:
            top = rows[:top_n - 1] + hit[:1]
    return top


BOARD_NAME_W = 390          # design px for the shop name (x 250..640)
BOARD_PER_OZ_X = 790        # right edge of the ¢/oz column
BOARD_PEARL_X = 828         # Certified pearl, between ¢/oz and the Index


def draw_leaderboard(board, highlight: tuple, palette: str = PALETTE, rows_in: float = 1.0) -> Image.Image:
    """Leaderboard end card image. rows_in 0..1 slides the rows in one after another (motion.py)."""
    P = _pal(palette)
    rows = leaderboard_rows(board, highlight)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _card(d, P)
    d.text((540, 885), "NATIONAL LEADERBOARD", font=_font(BOLD, 44), fill=_rgba(P["text"]), anchor="mm")
    for i, row in enumerate(rows):
        k = max(0.0, min(1.0, rows_in * (len(rows) + 1) - i))      # stagger: row i starts after row i-1
        if k <= 0:
            continue
        y0 = 950 + i * 128 + (1 - k) ** 2 * 60
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        hi = row["highlight"]
        fg, sub = (P["card"], P["card"]) if hi else (P["text"], P["sub"])
        d.rounded_rectangle([95, y0, 985, y0 + 112], 22,
                            fill=_rgba(P["accent"] if hi else _mix(P["card"], P["text"], .07)))
        d.text((130, y0 + 56), f"#{int(row['national_rank'])}", font=_font(BOLD, 44), fill=_rgba(fg), anchor="lm")
        d.text((250, y0 + 38), row["shop_name"], font=fit_font(row["shop_name"], BOARD_NAME_W, 38), fill=_rgba(fg), anchor="lm")
        d.text((250, y0 + 82), f"{row['city']}, {row['state']} · #{int(row['metro_rank'])} in {row['metro']}",
               font=_font(REG, 26), fill=_rgba(sub), anchor="lm")
        d.text((950, y0 + 56), str(int(row["boba_index"])), font=_font(BOLD, 56), fill=_rgba(fg), anchor="rm")
        per_oz = per_oz_text(row.get("price_per_oz"))
        if per_oz:
            d.text((BOARD_PER_OZ_X, y0 + 56), per_oz, font=_font(BOLD, 30), fill=_rgba(fg if hi else P["sub"]), anchor="rm")
        if bool(row["certified"]):
            _pearl(d, BOARD_PEARL_X, y0 + 56, 14, fg if hi else P["accent"])
        if k < 1:
            a = np.array(layer); a[..., 3] = (a[..., 3] * k).astype(np.uint8); layer = Image.fromarray(a)
        im.alpha_composite(layer)
        d = ImageDraw.Draw(im)
    d.text((540, 1610), "Where to next?", font=_font(BOLD, 36), fill=_rgba(P["sub"]), anchor="mm")
    return _place(im)


def render_leaderboard(board, highlight: tuple, out, palette: str = PALETTE) -> Path:
    """National leaderboard end card with this episode's shop highlighted."""
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    draw_leaderboard(board, highlight, palette).save(out)
    return out


# ---- intro: mission tagline (every episode), stop chip, rules card (Episode 1) ----
TAGLINE_LINES = ("RANKING EVERY", "BOBA SHOP IN AMERICA")
SAFE_CX = 464                       # centre of the safe zone (x 40..888), clear of the right-side buttons
RULE_ROWS = [("PEARLS", "pearls_30"), ("TEA", "tea_30"), ("SWEETNESS", "sweetness_20"), ("VALUE", "value_20")]
INK = (20, 12, 8, 255)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _chip(d, text, cy, size, P):
    f = _font(BOLD, size)
    w = f.getlength(text) + 64
    d.rounded_rectangle([SAFE_CX - w / 2, cy - 32, SAFE_CX + w / 2, cy + 32], 32, fill=_rgba(P["accent"]))
    d.text((SAFE_CX, cy), text, font=f, fill=_rgba(P["card"]), anchor="mm")


def stop_label(episode_no: int, city: str, state: str) -> str:
    where = f"{city}, {state}".upper()
    return f"FIRST STOP · {where}" if int(episode_no) == 1 else f"STOP #{int(episode_no)} · {where}"


def draw_tagline(episode_no: int, palette: str = PALETTE) -> Image.Image:
    """Mission line over the hook (0-2 s) of every episode."""
    P = _pal(palette)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _chip(d, f"BOBA INDEX #{int(episode_no):03d}", 335, 30, P)
    for y, line in zip((430, 515), TAGLINE_LINES):
        d.text((SAFE_CX, y), line, font=fit_font(line, 800, 78), fill=(255, 255, 255, 255), anchor="mm",
               stroke_width=6, stroke_fill=INK)
    return im


def draw_stop_chip(episode_no: int, city: str, state: str, palette: str = PALETTE) -> Image.Image:
    """'FIRST STOP · PLANO, TX' over the storefront shot."""
    P = _pal(palette)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    label = stop_label(episode_no, city, state)
    f = fit_font(label, 760, 32)
    _chip(d, label, 395, f.size, P)
    return im


def draw_rules_card(t: float = None, palette: str = PALETTE) -> Image.Image:
    """How the 100 points split, and the Certified line. t = seconds into the 4 s build; None = complete."""
    P = _pal(palette)
    t = 99.0 if t is None else t
    track = _mix(P["card"], P["text"], .18)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(CARD, 40, fill=_rgba(P["card"], 240))
    d.rounded_rectangle([330, 770, 750, 830], 30, fill=_rgba(P["accent"]))
    d.text((540, 800), "HOW IT'S SCORED", font=_font(BOLD, 34), fill=_rgba(P["card"]), anchor="mm")
    top = max(bi.PARTS.values())
    for i, (label, col) in enumerate(RULE_ROWS):
        mx, k, y = bi.PARTS[col], _ease((t - 0.35 - i * 0.4) / 0.35), 900 + i * 130
        d.text((110, y + 25), label, font=_font(BOLD, 34), fill=_rgba(P["sub"] if k else track), anchor="lm")
        d.rounded_rectangle([110, y + 62, 760, y + 82], 10, fill=_rgba(track))
        if k:
            d.rounded_rectangle([110, y + 62, 110 + 650 * mx / top * k, y + 82], 10, fill=_rgba(P["accent"]))
            d.text((910, y + 50), str(round(mx * k)), font=_font(BOLD, 64), fill=_rgba(P["text"]), anchor="rm")
    k = _ease((t - 2.1) / 0.35)
    if k:
        d.line([(110, 1430), (970, 1430)], fill=_rgba(track), width=4)
        d.text((110, 1500), f"= {sum(bi.PARTS.values())}", font=_font(BOLD, 64),
               fill=_rgba(P["text"], int(255 * k)), anchor="lm")
        d.text((110, 1580), f"{bi.CERTIFIED_THRESHOLD}+ gets Certified", font=_font(REG, 40),
               fill=_rgba(P["sub"], int(255 * k)), anchor="lm")
    s = (t - 2.6) / 0.25
    if s >= 0:
        scale = 1.0 if s >= 1 else 1.8 - 0.8 * _ease(s)
        st = _stamp_image(P["accent"], size=95)
        if scale != 1:
            st = st.resize((int(st.width * scale), int(st.height * scale)), Image.BICUBIC)
            a = np.array(st); a[..., 3] = (a[..., 3] * min(1.0, 1 / scale ** 2)).astype(np.uint8)
            st = Image.fromarray(a)
        _paste_center(im, st, 820, 1520)
    return _place(im)


# ---- verdict caption (under the scorecard, after the Index) ----
VERDICT_Y = (1162, 1214)            # screen px, between the card bottom (1130) and the safe-zone bottom (1248)
VERDICT_MAX_W = 760


def verdict_lines(text) -> list:
    """Split a verdict into at most two balanced lines at sentence breaks. Missing/blank -> []."""
    if text is None or (not isinstance(text, str) and pd.isna(text)):
        return []
    text = " ".join(str(text).split())
    if not text:
        return []
    parts = re.split(r"(?<=[.?!])\s+", text)
    if len(parts) == 1:
        return [text]
    k = min(range(1, len(parts)), key=lambda i: abs(len(" ".join(parts[:i])) - len(" ".join(parts[i:]))))
    return [" ".join(parts[:k]), " ".join(parts[k:])]


def draw_verdict(text, lines_in=(1, 1), palette: str = PALETTE) -> Image.Image:
    """Verdict caption, centred under the card. lines_in: 0..1 fade per line."""
    _pal(palette)
    lines = verdict_lines(text)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not lines:
        return im
    cx = _screen_box((CARD[0], 0, CARD[2], 0))
    cx = (cx[0] + cx[2]) / 2
    size = min(fit_font(line, VERDICT_MAX_W, 38).size for line in lines)
    f = _font(BOLD, size)
    for line, y, k in zip(lines, VERDICT_Y, lines_in):
        if k <= 0:
            continue
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((cx, y), line, font=f, fill=(255, 255, 255, 255), anchor="mm",
                                   stroke_width=4, stroke_fill=INK)
        if k < 1:
            a = np.array(layer); a[..., 3] = (a[..., 3] * k).astype(np.uint8); layer = Image.fromarray(a)
        im.alpha_composite(layer)
    return im


def render_intro(drink: dict, out_dir, rules: bool, palette: str = PALETTE) -> list:
    """Static intro frames: 00a_tagline, 00b_stop, and 00c_rules when rules is True."""
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    ep = int(drink["episode_no"])
    frames = [("00a_tagline.png", draw_tagline(ep, palette)),
              ("00b_stop.png", draw_stop_chip(ep, drink["city"], drink["state"], palette))]
    if rules:
        frames.append(("00c_rules.png", draw_rules_card(None, palette)))
    paths = []
    for name, im in frames:
        im.save(out_dir / name)
        paths.append(out_dir / name)
    return paths


def render_episode(episode_no: int, source: str = "supabase", csv_path=bi.CSV_PATH,
                   out_root=OUT_ROOT, palette: str = PALETTE, rules: bool = None) -> list:
    """Intro frames + scorecard frames (control drink) + leaderboard end card into out_root/epNNN/.
    rules: show the 'how it's scored' card; default only on Episode 1."""
    df = bi.load_drinks(source=source, csv_path=csv_path)
    rows = df[(df["episode_no"] == episode_no) & (df["drink_role"] == bi.LEADERBOARD_DRINK)]
    if rows.empty:
        raise ValueError(f"episode {episode_no} has no {bi.LEADERBOARD_DRINK} drink in {source}; "
                         f"if you logged it offline, run bi.sync_csv_to_supabase() first")
    drink = rows.iloc[-1].to_dict()
    out_dir = Path(out_root) / f"ep{int(episode_no):03d}"
    rules = int(episode_no) == 1 if rules is None else rules
    paths = render_intro(drink, out_dir, rules, palette)
    paths += render_scorecard(drink, out_dir, palette=palette)
    if verdict_lines(drink.get("verdict_line")):
        draw_verdict(drink["verdict_line"], palette=palette).save(out_dir / "05b_verdict.png")
        paths.append(out_dir / "05b_verdict.png")
    highlight = (drink["shop_name"], drink["city"], drink["state"])
    paths.append(render_leaderboard(bi.leaderboard(df), highlight, out_dir / "06_leaderboard.png", palette=palette))
    return paths
