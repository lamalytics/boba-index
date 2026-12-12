"""Price chip: cost per ounce and the price paid (with tax), inside the Value tile."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import boba_index as bi
import render


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-12", state="TX", metro="DFW", city="Plano",
               shop_name="ChaHalo", drink_role="control", drink_name="Osmanthus Oolong Milk Tea",
               size_oz=20, price_usd=8.65, pearls_30=22, tea_30=27, sweetness_20=17, value_20=13)
    row.update(over)
    return bi.validate(row)


def _value_tile_right(im):
    """Screen pixels (RGBA) of the right half of the Value tile, where the chip lives."""
    x0, y0, x1, y1 = render._screen_box((550 + 200, 1445, 550 + 430, 1445 + 140))
    return np.array(im)[y0:y1, x0:x1].astype(int)


def test_price_label_for_chahalo():
    assert render.price_label(drink()) == ("43¢/oz", "$8.65 w/ tax · 20 oz")


@pytest.mark.parametrize("price,size,per_oz", [(6.50, 24, "27¢/oz"), (12.00, 10, "$1.20/oz"), (5.00, 16.5, "30¢/oz")])
def test_price_per_oz_formats(price, size, per_oz):
    assert render.price_label(drink(price_usd=price, size_oz=size))[0] == per_oz


def test_odd_size_keeps_one_decimal():
    assert render.price_label(drink(size_oz=16.5))[1].endswith("16.5 oz")


@pytest.mark.parametrize("field", ["price_usd", "size_oz"])
def test_missing_price_or_size_means_no_chip(field):
    d = dict(drink()); d[field] = None
    assert render.price_label(d) is None


def test_chip_shows_only_once_value_is_revealed():
    d = drink()
    no_price = dict(d); no_price["price_usd"] = None
    card = lambda row, v: _value_tile_right(render.draw_scorecard(row, reveal=(1, 1, 1, v), gauge=0, show_index=False))
    assert (card(d, 1) != card(no_price, 1)).sum() > 500         # chip drawn once Value is in
    assert (card(d, 0) == card(no_price, 0)).all()               # nothing before the Value reveal


def test_chip_does_not_touch_the_label_or_the_biggest_score():
    """Detail line sits right of 'VALUE'; the per-ounce number sits right of a 20/20 score."""
    d = drink(value_20=20, price_usd=12.75, size_oz=32.5)
    per_oz, detail = render.price_label(d)
    label_right = 28 + render._font(render.BOLD, 28).getlength("VALUE")
    assert label_right + 16 < 402 - render.PRICE_DETAIL_W
    assert render.fit_font(detail, render.PRICE_DETAIL_W, 24, render.REG).getlength(detail) <= render.PRICE_DETAIL_W
    score_right = 28 + render._font(render.BOLD, 72).getlength("20") + 12 + render._font(render.REG, 32).getlength("/20")
    assert score_right + 16 < 402 - render._font(render.BOLD, render.PRICE_PER_OZ_SIZE).getlength(per_oz)


# ---- leaderboard ¢/oz column ----
def test_leaderboard_carries_price_per_oz():
    df = pd.DataFrame([drink(), drink(shop_name="Other Tea", size_oz=24, price_usd=6.50, tea_30=20)])
    board = bi.leaderboard(df)
    assert "price_per_oz" in bi.BOARD_COLUMNS
    assert dict(zip(board["shop_name"], board["price_per_oz"])) == {"ChaHalo": 0.433, "Other Tea": 0.271}


@pytest.mark.parametrize("per,text", [(0.433, "43¢/oz"), (0.271, "27¢/oz"), (1.2, "$1.20/oz"), (0.996, "$1.00/oz"),
                                      (None, None), (float("nan"), None)])
def test_per_oz_text(per, text):
    assert render.per_oz_text(per) == text


def _board(per):
    row = {c: None for c in bi.BOARD_COLUMNS}
    row.update(national_rank=1, metro_rank=1, shop_name="ChaHalo", city="Plano", state="TX", metro="DFW",
               boba_index=79, certified=False, price_per_oz=per, episode_no=1, shoot_date="2026-12-12")
    return pd.DataFrame([row], columns=bi.BOARD_COLUMNS)


def test_leaderboard_row_shows_per_oz_only_when_known():
    hl = ("ChaHalo", "Plano", "TX")
    x0, y0, x1, y1 = render._screen_box((render.BOARD_PER_OZ_X - 140, 950, render.BOARD_PER_OZ_X, 950 + 112))
    crop = lambda per: np.array(render.draw_leaderboard(_board(per), hl))[y0:y1, x0:x1].astype(int)
    assert (crop(0.433) != crop(None)).sum() > 300


def test_leaderboard_name_column_stops_before_per_oz():
    widest = render._font(render.BOLD, 30).getlength("$9.99/oz")
    assert 250 + render.BOARD_NAME_W + 16 < render.BOARD_PER_OZ_X - widest


def test_supabase_leaderboard_view_has_every_board_column():
    sql = (Path(__file__).parents[1] / "supabase/migrations/003_leaderboard_price.sql").read_text()
    view = sql[sql.index("create view public.leaderboard"):]
    for col in bi.BOARD_COLUMNS:
        assert col in view, col
    assert "security_invoker" in view
