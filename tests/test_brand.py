"""Channel art generator: right sizes for YouTube, banner text inside the safe area."""
import importlib.util
from pathlib import Path

from PIL import Image

spec = importlib.util.spec_from_file_location("make_brand", Path(__file__).parent.parent / "brand" / "make_brand.py")
mb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mb)


def test_make_all_writes_youtube_sizes(tmp_path):
    names = {p.name: p for p in mb.make_all(tmp_path)}
    for logo in ["logo_a_gauge.png", "logo_b_stamp.png", "logo_c_monogram.png"]:
        assert Image.open(names[logo]).size == (800, 800)
    assert Image.open(names["logo.png"]).tobytes() == Image.open(names["logo_a_gauge.png"]).tobytes()   # gauge chosen
    assert Image.open(names["banner.png"]).size == (2560, 1440)
    wm = Image.open(names["watermark.png"])
    assert wm.size == (150, 150) and wm.mode == "RGBA"
    assert wm.getpixel((0, 0))[3] == 0                     # transparent corners


def test_banner_text_stays_in_safe_area():
    im = mb.banner().convert("RGB")
    W, H = mb.BANNER
    sw, sh = mb.BANNER_SAFE
    x0, y0 = (W - sw) // 2, (H - sh) // 2
    # wordmark-coloured pixels only appear inside the safe area
    text = mb.THEMES[mb.THEME]["text"]
    cream = [(x, y) for x in range(0, W, 4) for y in range(0, H, 4)
             if sum(abs(a - b) for a, b in zip(im.getpixel((x, y)), text)) < 30]
    assert cream
    assert all(x0 <= x <= x0 + sw and y0 <= y <= y0 + sh for x, y in cream)


def test_social_avatar_and_preview(tmp_path):
    names = {p.name: p for p in mb.make_all(tmp_path)}
    av = Image.open(names["avatar_1080.png"])
    assert av.size == (1080, 1080) and av.mode == "RGB"     # IG/TikTok want square, no transparency
    assert Image.open(names["profile_preview.png"]).height > max(s for _, s in mb.PROFILE_SPECS.values())
