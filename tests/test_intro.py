"""Intro overlays: mission tagline (every episode), stop chip, and the Episode 1 rules card."""
import pandas as pd
import pytest

import boba_index as bi
import motion
import render

SAFE = (40, 288, 888, 1248)   # same Shorts safe zone as test_render.py


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=28, tea_30=27, sweetness_20=19, value_20=18)  # 92
    row.update(over)
    return bi.validate(row)


def test_stop_label_first_episode_and_later():
    assert render.stop_label(1, "Plano", "TX") == "FIRST STOP · PLANO, TX"
    assert render.stop_label(2, "Carrollton", "TX") == "STOP #2 · CARROLLTON, TX"


def test_tagline_says_america():
    assert " ".join(render.TAGLINE_LINES) == "RANKING EVERY BOBA SHOP IN AMERICA"


@pytest.mark.parametrize("which", ["tagline", "stop", "rules"])
def test_intro_overlays_stay_inside_shorts_safe_zone(which):
    im = {"tagline": lambda: render.draw_tagline(12),
          "stop": lambda: render.draw_stop_chip(12, "Rancho Cucamonga", "CA"),
          "rules": lambda: render.draw_rules_card()}[which]()
    l, t, r, b = im.getchannel("A").getbbox()
    assert l >= SAFE[0] and t >= SAFE[1] and r <= SAFE[2] and b <= SAFE[3], (l, t, r, b)


def test_rules_card_builds_up_over_time():
    start = render.draw_rules_card(t=0.0).getchannel("A").histogram()
    full = render.draw_rules_card().getchannel("A").histogram()
    assert start != full


def test_render_episode_adds_intro_frames_and_rules_only_on_episode_1(tmp_path):
    log = tmp_path / "log.csv"
    bi.add_drink(drink(episode_no=1), source="csv", csv_path=log)
    bi.add_drink(drink(episode_no=2, shop_name="Other Tea", shoot_date="2026-12-12"), source="csv", csv_path=log)
    one = [p.name for p in render.render_episode(1, source="csv", csv_path=log, out_root=tmp_path / "o")]
    two = [p.name for p in render.render_episode(2, source="csv", csv_path=log, out_root=tmp_path / "o")]
    assert one[:3] == ["00a_tagline.png", "00b_stop.png", "00c_rules.png"]
    assert two[:2] == ["00a_tagline.png", "00b_stop.png"] and "00c_rules.png" not in two


def test_motion_intro_timeline_without_rules():
    s = motion.overlay_state(1.0, certified=False)
    assert s["tagline"] > 0 and s["stop"] == 0 and s["card"] == 0
    s = motion.overlay_state(3.0, certified=False)
    assert s["tagline"] == 0 and s["stop"] > 0
    s = motion.overlay_state(6.0, certified=False)
    assert s["stop"] == 0 and s["rules"] == 0 and s["card"] == 0
    assert motion.total_duration(rules=False) == motion.DURATION


def test_motion_rules_card_pushes_scorecard_back():
    s = motion.overlay_state(6.0, certified=False, rules=True)
    assert s["rules"] > 0 and s["card"] == 0
    assert motion.overlay_state(motion.T_CARD + 0.5, certified=False, rules=True)["card"] == 0
    assert motion.overlay_state(motion.T_CARD + motion.RULES_SHIFT + 0.5, certified=False, rules=True)["card"] > 0
    end = motion.total_duration(rules=True)
    assert end == motion.DURATION + motion.RULES_SHIFT
    assert motion.overlay_state(end - 0.5, certified=False, rules=True)["board"] == 1


def test_rules_card_default_is_episode_1_only():
    assert motion.wants_rules(1) and not motion.wants_rules(2)


def test_overlay_frame_draws_tagline_during_hook():
    board = bi.leaderboard(pd.DataFrame([{**drink(), "certified": True}]))
    im = motion.overlay_frame(drink(), board, ("Example Tea Co.", "Plano", "TX"), 1.0)
    assert im.getchannel("A").getbbox() is not None
