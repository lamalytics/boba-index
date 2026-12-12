"""Verdict caption: appears under the scorecard after the Index, one line at a time."""
import pandas as pd
import pytest

import boba_index as bi
import motion
import render

SAFE = (40, 288, 888, 1248)
VERDICT = "Worth the drive? Not really. In the area? Why not."


def drink(**over):
    row = dict(episode_no=2, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=28, tea_30=27, sweetness_20=19, value_20=18,
               verdict_line=VERDICT)
    row.update(over)
    return bi.validate(row)


def test_verdict_splits_into_two_balanced_lines():
    assert render.verdict_lines(VERDICT) == ["Worth the drive? Not really.", "In the area? Why not."]
    assert render.verdict_lines("Great tea, firm pearls.") == ["Great tea, firm pearls."]


@pytest.mark.parametrize("missing", [None, "", float("nan"), pd.NA])
def test_no_verdict_means_no_lines(missing):
    assert render.verdict_lines(missing) == []


def test_verdict_caption_stays_in_safe_zone_and_below_card():
    im = render.draw_verdict("A much longer verdict line that keeps going? It really does. Still fits though.")
    l, t, r, b = im.getchannel("A").getbbox()
    assert l >= SAFE[0] and t >= SAFE[1] and r <= SAFE[2] and b <= SAFE[3], (l, t, r, b)
    card_bottom = render._screen_box(render.CARD)[3]
    assert t > card_bottom


def test_motion_reveals_verdict_after_the_index_then_hands_to_leaderboard():
    s = motion.overlay_state(motion.T_GAUGE + 0.5, certified=False)
    assert s["verdict"] == [0, 0]
    s = motion.overlay_state(motion.T_VERDICT[0] + 0.5, certified=False)
    assert s["verdict"][0] > 0 and s["verdict"][1] == 0
    s = motion.overlay_state(motion.T_VERDICT[1] + 0.5, certified=False)
    assert s["verdict"] == [1, 1]
    assert motion.overlay_state(motion.T_BOARD + 1, certified=False)["verdict"] == [0, 0]


def test_verdict_shifts_with_rules_card():
    t = motion.T_VERDICT[0] + 0.5
    assert motion.overlay_state(t, certified=False, rules=True)["verdict"][0] == 0
    assert motion.overlay_state(t + motion.RULES_SHIFT, certified=False, rules=True)["verdict"][0] > 0


def test_overlay_frame_draws_verdict_only_when_there_is_one():
    board = bi.leaderboard(pd.DataFrame([{**drink(), "certified": True}]))
    hl = ("Example Tea Co.", "Plano", "TX")
    t = motion.T_VERDICT[1] + 0.5
    below = (0, render._screen_box(render.CARD)[3] + 5, render.W, render.H)
    with_v = motion.overlay_frame(drink(), board, hl, t).crop(below).getchannel("A").getbbox()
    without = motion.overlay_frame(drink(verdict_line=None), board, hl, t).crop(below).getchannel("A").getbbox()
    assert with_v is not None and without is None


def test_render_episode_writes_verdict_frame_when_logged(tmp_path):
    log = tmp_path / "log.csv"
    bi.add_drink(drink(), source="csv", csv_path=log)
    names = [p.name for p in render.render_episode(2, source="csv", csv_path=log, out_root=tmp_path)]
    assert "05b_verdict.png" in names
