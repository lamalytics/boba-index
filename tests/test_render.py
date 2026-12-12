"""Renderer tests. Made-up shops only, written to pytest temp folders."""
import pandas as pd
import pytest
from PIL import Image

import boba_index as bi
import render


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=28, tea_30=27, sweetness_20=19, value_20=18)  # 92
    row.update(over)
    return bi.validate(row)


def board(n):
    rows = [dict(national_rank=i + 1, metro_rank=1, shop_name=f"Shop {i}", city="Plano", state="TX",
                 metro="DFW", boba_index=95 - i * 3, certified=95 - i * 3 >= 90, episode_no=i + 1,
                 shoot_date="2026-12-11") for i in range(n)]
    return pd.DataFrame(rows, columns=bi.BOARD_COLUMNS)


def test_scorecard_writes_five_transparent_vertical_frames(tmp_path):
    paths = render.render_scorecard(drink(), tmp_path)
    assert [p.name for p in paths] == ["01_pearls.png", "02_tea.png", "03_sweetness.png",
                                       "04_value.png", "05_index.png"]
    for p in paths:
        im = Image.open(p)
        assert im.size == (1080, 1920) and im.mode == "RGBA"
        assert im.getpixel((5, 5))[3] == 0          # clear: the video shows through


def test_index_hidden_until_last_frame(tmp_path):
    f = render.render_scorecard(drink(), tmp_path)
    box = render.GAUGE_NUMBER_BOX
    num4 = Image.open(f[3]).crop(box).tobytes()
    num5 = Image.open(f[4]).crop(box).tobytes()
    assert num4 != num5


def test_stamp_only_when_certified(tmp_path):
    yes = render.render_scorecard(drink(), tmp_path / "yes")[4]                 # 92
    no = render.render_scorecard(drink(value_20=9), tmp_path / "no")[4]         # 83
    blank = render.render_scorecard(drink(value_20=9), tmp_path / "no2")[4]
    box = render.STAMP_BOX
    assert Image.open(yes).crop(box).getextrema()[3][1] > 0                     # stamp ink present
    assert Image.open(no).crop(box).getextrema()[3][1] == 0                     # nothing there
    assert Image.open(no).crop(box).tobytes() == Image.open(blank).crop(box).tobytes()


def test_long_shop_name_fits_card():
    name = "The Extremely Long Named Boba & Tea House"           # 40+ characters
    f = render.fit_font(name, render.CARD_TEXT_WIDTH, 34)
    assert f.getlength(name) <= render.CARD_TEXT_WIDTH


def test_long_shop_name_renders(tmp_path):
    render.render_scorecard(drink(shop_name="The Extremely Long Named Boba & Tea House"), tmp_path)


@pytest.mark.parametrize("pal", list(render.PALETTES))
def test_every_palette_renders(tmp_path, pal):
    assert len(render.render_scorecard(drink(), tmp_path / pal, palette=pal)) == 5


def test_unknown_palette_names_choices(tmp_path):
    with pytest.raises(ValueError, match="brown_sugar"):
        render.render_scorecard(drink(), tmp_path, palette="mango")


def test_leaderboard_card_with_two_shops(tmp_path):
    p = render.render_leaderboard(board(2), ("Shop 1", "Plano", "TX"), tmp_path / "end.png")
    im = Image.open(p)
    assert im.size == (1080, 1920) and im.mode == "RGBA"


def test_leaderboard_highlight_outside_top5_still_shown(tmp_path):
    b = board(8)
    assert render.leaderboard_rows(b, ("Shop 7", "Plano", "TX"))[-1]["shop_name"] == "Shop 7"
    assert len(render.leaderboard_rows(b, ("Shop 7", "Plano", "TX"))) == 5
    assert len(render.leaderboard_rows(b, ("Shop 1", "Plano", "TX"))) == 5


def test_leaderboard_highlight_matches_case_insensitively():
    rows = render.leaderboard_rows(board(3), ("shop 2", "plano", "tx"))
    assert [r["highlight"] for r in rows] == [False, False, True]


def test_stamp_file(tmp_path):
    im = Image.open(render.render_stamp(tmp_path / "stamp.png"))
    assert im.mode == "RGBA" and im.getpixel((0, 0))[3] == 0


def test_render_episode_from_csv(tmp_path):
    log = tmp_path / "log.csv"
    bi.add_drink(dict(drink(episode_no=3)), source="csv", csv_path=log)
    bi.add_drink(dict(drink(episode_no=3, drink_role="signature", drink_name="Brown Sugar")),
                 source="csv", csv_path=log)
    out = render.render_episode(3, source="csv", csv_path=log, out_root=tmp_path / "overlays")
    names = sorted(p.name for p in (tmp_path / "overlays" / "ep003").iterdir())
    assert names == ["00a_tagline.png", "00b_stop.png", "01_pearls.png", "02_tea.png", "03_sweetness.png",
                     "04_value.png", "05_index.png", "06_leaderboard.png"]          # no rules card after Ep 1
    assert len(out) == 8


def test_render_episode_missing_control_row(tmp_path):
    log = tmp_path / "log.csv"
    bi.add_drink(dict(drink(episode_no=4, drink_role="signature")), source="csv", csv_path=log)
    with pytest.raises(ValueError, match="control"):
        render.render_episode(4, source="csv", csv_path=log, out_root=tmp_path)


SAFE = (40, 288, 888, 1248)   # left, top, right, bottom: clear of Shorts buttons, title and top bar


@pytest.mark.parametrize("which", ["scorecard", "leaderboard"])
def test_overlay_stays_inside_shorts_safe_zone(which):
    if which == "scorecard":
        im = render.draw_scorecard(drink(), stamp=1)
    else:
        im = render.draw_leaderboard(board(5), ("Shop 1", "Plano", "TX"))
    l, t, r, b = im.getchannel("A").getbbox()
    assert l >= SAFE[0] and t >= SAFE[1] and r <= SAFE[2] and b <= SAFE[3], (l, t, r, b)


def test_caramel_is_the_house_palette():
    assert render.PALETTE == "caramel"
