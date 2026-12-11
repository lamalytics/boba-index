"""Motion overlay tests. Made-up shop; files go to pytest temp folders."""
import json
import subprocess

import pandas as pd
import pytest

import boba_index as bi
import motion


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=28, tea_30=27, sweetness_20=19, value_20=18)  # 92
    row.update(over)
    return bi.validate(row)


def test_nothing_on_screen_during_hook():
    s = motion.overlay_state(1.0, certified=True)
    assert s["card"] == 0 and s["board"] == 0


def test_parts_reveal_in_script_order():
    s = motion.overlay_state(10.0, certified=True)            # after Pearls, before Tea
    assert s["reveal"][0] == 1 and s["reveal"][1] == 0
    s = motion.overlay_state(20.0, certified=True)            # all four parts shown
    assert s["reveal"] == [1, 1, 1, 1] and not s["show_index"]


def test_gauge_sweeps_at_reveal_then_holds():
    mid = motion.overlay_state(motion.T_GAUGE + 0.5, certified=True)
    assert 0 < mid["gauge"] < 1 and mid["show_index"]
    assert motion.overlay_state(25.0, certified=True)["gauge"] == 1


def test_stamp_slams_only_when_certified():
    assert motion.overlay_state(25.0, certified=True)["stamp"] == 1
    assert motion.overlay_state(motion.T_STAMP + 0.05, certified=True)["stamp"] > 1
    assert motion.overlay_state(25.0, certified=False)["stamp"] is None


def test_leaderboard_takes_over_at_end():
    s = motion.overlay_state(29.0, certified=True)
    assert s["board"] == 1 and s["card"] == 0


def ffprobe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,pix_fmt,codec_name", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"][0]


def test_render_motion_writes_alpha_mov_and_greenscreen_mp4(tmp_path):
    board = bi.leaderboard(pd.DataFrame([{**drink(), "certified": True}]))
    mov, mp4 = motion.render_motion(drink(), board, ("Example Tea Co.", "Plano", "TX"), tmp_path,
                                    fps=2, duration=4)
    m = ffprobe(mov)
    assert m["codec_name"] == "prores" and m["pix_fmt"].startswith("yuva")    # has transparency
    g = ffprobe(mp4)
    assert g["codec_name"] == "h264" and (g["width"], g["height"]) == (1080, 1920)


def test_matcha_greenscreen_uses_magenta_key():
    assert motion.key_color("matcha") == (255, 0, 255)
    assert motion.key_color("brown_sugar") == (0, 255, 0)


def test_render_motion_episode_from_csv(tmp_path):
    log = tmp_path / "log.csv"
    bi.add_drink(dict(drink(episode_no=2)), source="csv", csv_path=log)
    out = motion.render_motion_episode(2, source="csv", csv_path=log, out_root=tmp_path, fps=2, duration=2)
    assert [p.name for p in out] == ["overlay_alpha.mov", "overlay_greenscreen.mp4"]
    assert out[0].parent.name == "ep002"
