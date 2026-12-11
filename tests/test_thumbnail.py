"""Thumbnail tests: made-up shop, generated stand-in photos in temp folders."""
import pytest
from PIL import Image

import boba_index as bi
import thumbnail


def drink(**over):
    row = dict(episode_no=7, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=28, tea_30=27, sweetness_20=19, value_20=18)
    row.update(over)
    return bi.validate(row)


def photo(tmp_path, size, name="still.jpg"):
    p = tmp_path / name
    Image.new("RGB", size, (150, 110, 80)).save(p)
    return p


@pytest.mark.parametrize("size", [(1080, 1920), (4032, 3024), (800, 800)])
def test_any_photo_shape_becomes_vertical_1080x1920(tmp_path, size):
    out = thumbnail.render_thumbnail(photo(tmp_path, size), drink(), tmp_path / "thumb.jpg")
    assert Image.open(out).size == (1080, 1920)


def test_thumbnail_never_shows_the_score(tmp_path):
    assert "92" not in thumbnail.thumbnail_text(drink())
    assert "CERTIFIED?" in thumbnail.thumbnail_text(drink())


def test_thumbnail_text_has_shop_city_and_episode():
    t = thumbnail.thumbnail_text(drink())
    assert "Example Tea Co." in t and "Plano, TX" in t and "#007" in t


def test_missing_photo_raises_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        thumbnail.render_thumbnail(tmp_path / "nope.jpg", drink(), tmp_path / "t.jpg")
