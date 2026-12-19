"""Ep 2 cover: the drink in clear sight, no gradient, text stacked above the lid (user, 2026-12-18).
Usage: python make_cover.py <repo_dir> <still.png> <out.jpg>   (still = a clean, centred cup frame)"""
import sys
from pathlib import Path

repo, still, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
sys.path.insert(0, str(repo))
import render as R                                        # noqa: E402
from PIL import Image, ImageDraw, ImageFont, ImageOps     # noqa: E402

FONT = repo / "fonts" / "Fredoka[wdth,wght].ttf"
W, H, INK = R.W, R.H, (20, 12, 8, 255)
P = R._pal("caramel")


def font(bold, size):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([650 if bold else 420, 100])      # Weight, Width
    return f


im = ImageOps.fit(Image.open(still).convert("RGB"), (W, H)).convert("RGBA")
d = ImageDraw.Draw(im)
chip = "BOBA INDEX #002"
fc = font(True, 38); w = fc.getlength(chip) + 70
d.rounded_rectangle([(W - w) / 2, 110, (W + w) / 2, 180], 35, fill=R._rgba(P["accent"]))
d.text((W / 2, 145), chip, font=fc, fill=R._rgba(P["card"]), anchor="mm")
d.text((W / 2, 300), "CERTIFIED?", font=font(True, 150), fill=R._rgba(P["accent"]), anchor="mm", stroke_width=8, stroke_fill=INK)
d.text((W / 2, 430), "Chicha San Chen", font=font(True, 84), fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK)
d.text((W / 2, 515), "Carrollton, TX", font=font(False, 50), fill=(240, 230, 215, 255), anchor="mm", stroke_width=3, stroke_fill=INK)
im.convert("RGB").save(out, quality=92)
