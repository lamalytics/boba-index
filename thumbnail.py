"""Boba Index cover/thumbnail: a still from your footage + a "CERTIFIED?" tease. Never shows the score.

    import thumbnail
    thumbnail.render_thumbnail("still.jpg", drink_row, "overlays/ep001/thumbnail.jpg")
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

import render

W, H = render.W, render.H


def thumbnail_text(drink: dict) -> str:
    """All text on the thumbnail (kept in one place so the 'no score' rule is testable)."""
    ep = int(drink["episode_no"]) if drink.get("episode_no") is not None else 0
    return "\n".join([f"BOBA INDEX #{ep:03d}", "CERTIFIED?", drink["shop_name"],
                      f"{drink['city']}, {drink['state']}"])


def render_thumbnail(photo, drink: dict, out, palette: str = render.PALETTE) -> Path:
    photo = Path(photo)
    if not photo.exists():
        raise FileNotFoundError(f"no photo at {photo}: export a still from your footage first")
    P = render._pal(palette)
    chip, tease, shop, city = thumbnail_text(drink).split("\n")
    im = ImageOps.fit(Image.open(photo).convert("RGB"), (W, H), Image.LANCZOS).convert("RGBA")
    # wash the lower half (black, or the palette's shade) so text pops
    g = np.zeros((H, W, 4), np.uint8)
    g[..., :3] = P.get("shade", (0, 0, 0))
    g[..., 3] = (np.clip((np.arange(H) - H * 0.35) / (H * 0.5), 0, 1) ** 1.3 * 215).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(g))
    d = ImageDraw.Draw(im)
    f = render._font(render.BOLD, 38)
    w = f.getlength(chip) + 70
    d.rounded_rectangle([(W - w) / 2, 120, (W + w) / 2, 190], 35, fill=render._rgba(P["accent"]))
    d.text((W / 2, 155), chip, font=f, fill=render._rgba(P["card"]), anchor="mm")
    # mini gauge with "?"
    cx, cy, r = W / 2, 1060, 120
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(255, 255, 255, 90), width=24)
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 300, fill=render._rgba(P.get("gauge", P["accent"])), width=24)
    a = math.radians(300)
    needle = render._rgba(P.get("needle", (255, 255, 255)))
    d.line([(cx, cy), (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a))], fill=needle, width=8)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=needle)
    ft = render.fit_font(tease, 980, 170)
    d.text((W / 2, 1230), tease, font=ft, fill=render._rgba(P["accent"]), anchor="mm",
           stroke_width=8, stroke_fill=(20, 12, 8, 255))
    d.text((W / 2, 1380), shop, font=render.fit_font(shop, 960, 92), fill=(255, 255, 255, 255), anchor="mm",
           stroke_width=5, stroke_fill=(20, 12, 8, 255))
    d.text((W / 2, 1475), city, font=render._font(render.REG, 54), fill=(240, 230, 215, 255), anchor="mm",
           stroke_width=3, stroke_fill=(20, 12, 8, 255))
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(out, quality=92)
    return out
