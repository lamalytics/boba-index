"""Tests use made-up shops in temp folders only. Nothing here touches the real log."""
import pandas as pd
import pytest

import boba_index as bi


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=27, tea_30=24, sweetness_20=17, value_20=15)
    row.update(over)
    return row


# --- validate -------------------------------------------------------------
@pytest.mark.parametrize("field,bad", [("pearls_30", 31), ("value_20", -1), ("drink_role", "dessert"),
                                       ("size_oz", 0), ("state", "Texas")])
def test_validate_rejects_bad_values_and_names_the_field(field, bad):
    with pytest.raises(ValueError, match=field):
        bi.validate(drink(**{field: bad}))


def test_validate_rejects_missing_required_field():
    row = drink(); del row["tea_30"]
    with pytest.raises(ValueError, match="tea_30"):
        bi.validate(row)


def test_validate_computes_index_and_price_per_oz():
    out = bi.validate(drink())
    assert out["boba_index"] == 83
    assert out["price_per_oz"] == 0.271


def test_validate_tidies_shop_name_spacing():
    assert bi.validate(drink(shop_name="  Example   Tea Co. "))["shop_name"] == "Example Tea Co."


# --- add / load (CSV) -------------------------------------------------------
def test_add_then_load_round_trip(tmp_path):
    p = tmp_path / "log.csv"
    bi.add_drink(drink(), source="csv", csv_path=p)
    bi.add_drink(drink(drink_role="signature", drink_name="Brown Sugar"), source="csv", csv_path=p)
    df = bi.load_drinks(source="csv", csv_path=p)
    assert len(df) == 2
    assert list(df["boba_index"]) == [83, 83]


def test_add_bad_row_writes_nothing(tmp_path):
    p = tmp_path / "log.csv"
    with pytest.raises(ValueError):
        bi.add_drink(drink(pearls_30=99), source="csv", csv_path=p)
    assert bi.load_drinks(source="csv", csv_path=p).empty


@pytest.mark.parametrize("scores,expected", [((30, 30, 20, 10), True), ((30, 30, 20, 9), False)])
def test_certified_at_threshold(tmp_path, scores, expected):  # 90 vs 89
    p = tmp_path / "log.csv"
    bi.add_drink(drink(pearls_30=scores[0], tea_30=scores[1], sweetness_20=scores[2], value_20=scores[3]),
                 source="csv", csv_path=p)
    assert bool(bi.load_drinks(source="csv", csv_path=p)["certified"].iloc[0]) is expected


# --- leaderboard ------------------------------------------------------------
def board_from(tmp_path, rows):
    p = tmp_path / "log.csv"
    for r in rows:
        bi.add_drink(r, source="csv", csv_path=p)
    return bi.leaderboard(bi.load_drinks(source="csv", csv_path=p))


def test_leaderboard_ranks_nationally_and_by_metro(tmp_path):
    b = board_from(tmp_path, [
        drink(shop_name="A", value_20=20),                                        # 88, DFW
        drink(shop_name="B", value_20=10),                                        # 78, DFW
        drink(shop_name="C", state="CA", metro="SoCal", city="Irvine", value_20=19),  # 87, SoCal
    ])
    assert list(b["shop_name"]) == ["A", "C", "B"]
    assert list(b["national_rank"]) == [1, 2, 3]
    assert list(b["metro_rank"]) == [1, 1, 2]


def test_leaderboard_uses_control_drink_only(tmp_path):
    b = board_from(tmp_path, [drink(shop_name="A", value_20=5),
                              drink(shop_name="A", drink_role="signature", value_20=20),
                              drink(shop_name="Sig Only", drink_role="signature")])
    assert list(b["shop_name"]) == ["A"]
    assert b["boba_index"].iloc[0] == 73


def test_leaderboard_merges_name_case_and_spacing(tmp_path):
    b = board_from(tmp_path, [drink(shop_name="ShareTea ", shoot_date="2026-12-01"),
                              drink(shop_name="Sharetea", shoot_date="2026-12-05")])
    assert len(b) == 1


def test_leaderboard_revisit_uses_latest_shoot(tmp_path):
    b = board_from(tmp_path, [drink(shop_name="A", shoot_date="2026-12-01", value_20=5),
                              drink(shop_name="A", shoot_date="2026-12-20", value_20=20)])
    assert len(b) == 1 and b["boba_index"].iloc[0] == 88


def test_leaderboard_same_chain_different_city_are_different_shops(tmp_path):
    b = board_from(tmp_path, [drink(shop_name="Sharetea", city="Plano"),
                              drink(shop_name="Sharetea", city="Frisco")])
    assert len(b) == 2


def test_leaderboard_ties_share_rank(tmp_path):
    b = board_from(tmp_path, [drink(shop_name="A"), drink(shop_name="B"), drink(shop_name="C", value_20=0)])
    assert list(b["national_rank"]) == [1, 1, 3]


def test_leaderboard_empty_log(tmp_path):
    b = bi.leaderboard(bi.load_drinks(source="csv", csv_path=tmp_path / "none.csv"))
    assert b.empty and "national_rank" in b.columns


def test_export_csv(tmp_path):
    p = tmp_path / "log.csv"; bi.add_drink(drink(), source="csv", csv_path=p)
    out = bi.export_csv(bi.load_drinks(source="csv", csv_path=p), tmp_path / "backup.csv")
    assert len(pd.read_csv(out)) == 1


def test_supabase_insert_payload_leaves_out_generated_columns():
    payload = bi.supabase_payload(bi.validate(drink()))
    assert "boba_index" not in payload and "price_per_oz" not in payload
    assert payload["pearls_30"] == 27


def test_validate_accepts_score_typed_as_text():
    assert bi.validate(drink(pearls_30="27"))["pearls_30"] == 27


def test_validate_rejects_non_number_score_naming_field():
    with pytest.raises(ValueError, match="tea_30"):
        bi.validate(drink(tea_30="abc"))


# --- value from price per ounce (rubric v2) -----------------------------------
@pytest.mark.parametrize("price,size,expected", [
    (8.65, 20, 13),    # Ep 1 ChaHalo, Plano: $8.65 w/ tax, 20 oz = 43.25¢/oz (the anchor)
    (6.00, 20, 20),    # 30¢/oz = full marks
    (4.00, 20, 20),    # under 30¢ still capped at 20
    (10.00, 20, 10),   # 50¢/oz, the "outrageous" $10 cup
    (14.00, 20, 0),    # 70¢/oz = 0
    (20.00, 20, 0),    # over 70¢ capped at 0
    (6.50, 24, 20),    # 27¢/oz
])
def test_value_score_formula(price, size, expected):
    assert bi.value_score(price, size) == expected


def test_validate_fills_value_from_price_when_left_out():
    row = drink(price_usd=8.65, size_oz=20); del row["value_20"]
    out = bi.validate(row)
    assert out["value_20"] == 13
    assert out["boba_index"] == 27 + 24 + 17 + 13
    assert out["rubric_version"] == "v2"


def test_validate_keeps_a_typed_value_as_an_override():
    assert bi.validate(drink(value_20=15))["value_20"] == 15


def test_chahalo_row_still_scores_13():
    row = drink(shop_name="ChaHalo", drink_name="Osmanthus Oolong Milk Tea", price_usd=8.65, size_oz=20,
                pearls_30=22, tea_30=27, sweetness_20=17)
    del row["value_20"]
    out = bi.validate(row)
    assert (out["value_20"], out["boba_index"]) == (13, 79)
