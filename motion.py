"""Boba Index motion overlay: one 30-second clip to lay over the whole Short.

    import motion
    motion.render_motion_episode(1)   # -> overlays/ep001/overlay_alpha.mov + overlay_greenscreen.mp4

Timeline (matches templates/episode_script.md):
  0-2 s   mission tagline + episode chip        2-4.5 s  stop chip ("FIRST STOP · PLANO, TX")
  4.5-7 s nothing (cup on the table shows clean)
  7 s     card slides up; Pearls counts up      12 s Tea   16 s Sweetness   19 s Value (+ price chip)
  22 s    gauge needle sweeps to the Index       23.4 s stamp slams (if Certified)
  23.6 s  verdict line 1 fades in under the card  25 s verdict line 2 (if a verdict is logged)
  27 s    leaderboard end card takes over        30 s end
With the rules card (Episode 1 by default), "how it's scored" plays 4.5-8.5 s and everything
from the scorecard on starts RULES_SHIFT (1.5 s) later, so the clip runs 31.5 s.
Two files: .mov with transparency (ProRes 4444) and .mp4 on a key colour for CapCut's Chroma Key.
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

import boba_index as bi
import render

DURATION, FPS = 30.0, 30
T_CARD, CARD_SLIDE = 7.0, 0.4
T_PARTS, COUNT = [7.4, 12.0, 16.0, 19.0], 0.6
T_GAUGE, SWEEP = 22.0, 1.2
T_STAMP, SLAM = 23.4, 0.18
T_BOARD, FADE, ROWS = 27.0, 0.3, 0.9
T_VERDICT, VERDICT_FADE = (23.6, 25.0), 0.3
T_TAG_END, T_STOP_END, T_RULES, RULES_LEN = 2.0, 4.5, 4.5, 4.0
RULES_SHIFT = T_RULES + RULES_LEN - T_CARD     # 1.5 s: scorecard waits for the rules card


def _p(t, start, length):
    return max(0.0, min(1.0, (t - start) / length))


def _ease(x):                      # ease-out cubic: fast start, soft landing
    return 1 - (1 - x) ** 3


def wants_rules(episode_no) -> bool:
    """The 'how it's scored' card runs on Episode 1 only, unless you say otherwise."""
    return int(episode_no) == 1


def total_duration(rules: bool) -> float:
    return DURATION + (RULES_SHIFT if rules else 0.0)


def _window(t, start, end, fade_in=0.15, fade_out=0.15):
    if not start <= t < end:
        return 0.0
    return min(1.0, (t - start) / fade_in, (end - t) / fade_out)


def overlay_state(t: float, certified: bool, rules: bool = False) -> dict:
    """What the overlay shows at time t (seconds). Pure function: easy to test and tweak."""
    intro = dict(tagline=_window(t, 0.0, T_TAG_END, 0.15, 0.12),
                 stop=_window(t, T_TAG_END, T_STOP_END, 0.2, 0.15),
                 rules=_window(t, T_RULES, T_RULES + RULES_LEN, 0.25, 0.2) if rules else 0.0,
                 rules_t=t - T_RULES)
    t = t - (RULES_SHIFT if rules else 0.0)
    board = _p(t, T_BOARD, FADE)
    slam = _p(t, T_STAMP, SLAM)
    return dict(
        card=_ease(_p(t, T_CARD, CARD_SLIDE)) * (1 - board),
        reveal=[_ease(_p(t, s, COUNT)) for s in T_PARTS],
        gauge=_ease(_p(t, T_GAUGE, SWEEP)),
        show_index=t >= T_GAUGE,
        stamp=(1 + 1.2 * (1 - slam)) if certified and t >= T_STAMP else None,
        board=board,
        rows_in=_p(t, T_BOARD + 0.1, ROWS),
        verdict=[_ease(_p(t, v, VERDICT_FADE)) * (1 - board) for v in T_VERDICT],
        **intro,
    )


def _fade(im, k):
    if k >= 1:
        return im
    a = np.array(im); a[..., 3] = (a[..., 3] * k).astype(np.uint8)
    return Image.fromarray(a)


def key_color(palette: str) -> tuple:
    """Green-screen colour; magenta for the green Matcha palette so the card isn't keyed out."""
    return (255, 0, 255) if palette == "matcha" else (0, 255, 0)


def overlay_frame(drink, board, highlight, t, palette=render.PALETTE, _cache=None, rules=False) -> Image.Image:
    s = overlay_state(t, certified=int(drink["boba_index"]) >= bi.CERTIFIED_THRESHOLD, rules=rules)
    if s["tagline"] or s["stop"] or s["rules"]:
        ep = int(drink["episode_no"])
        if s["tagline"]:
            im = render.draw_tagline(ep, palette) if _cache is None else \
                _cache.setdefault(("tagline", palette), render.draw_tagline(ep, palette))
            return _fade(im, s["tagline"])
        if s["stop"]:
            im = render.draw_stop_chip(ep, drink["city"], drink["state"], palette) if _cache is None else \
                _cache.setdefault(("stop", palette), render.draw_stop_chip(ep, drink["city"], drink["state"], palette))
            return _fade(im, s["stop"])
        return _fade(render.draw_rules_card(s["rules_t"], palette), s["rules"])
    key = (round(s["card"], 3), tuple(round(r, 3) for r in s["reveal"]), round(s["gauge"], 3),
           s["show_index"], None if s["stamp"] is None else round(s["stamp"], 2),
           round(s["board"], 3), round(s["rows_in"], 3), tuple(round(v, 3) for v in s["verdict"]))
    if _cache is not None and key in _cache:
        return _cache[key]
    canvas = Image.new("RGBA", (render.W, render.H), (0, 0, 0, 0))
    if s["card"] > 0:
        card = render.draw_scorecard(drink, palette, s["reveal"], s["gauge"], s["show_index"], s["stamp"])
        dy = int((1 - s["card"]) * 400) if s["board"] == 0 else 0
        canvas.alpha_composite(_fade(card.crop((0, 0, render.W, render.H - dy)), s["card"]), (0, dy))
        if any(s["verdict"]) and render.verdict_lines(drink.get("verdict_line")):
            canvas.alpha_composite(render.draw_verdict(drink["verdict_line"], s["verdict"], palette))
    if s["board"] > 0:
        canvas.alpha_composite(_fade(render.draw_leaderboard(board, highlight, palette, s["rows_in"]), s["board"]))
    if _cache is not None:
        _cache[key] = canvas
    return canvas


def _ffmpeg(out, pix_in, fps, codec_args):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", pix_in,
                             "-s", f"{render.W}x{render.H}", "-r", str(fps), "-i", "-", *codec_args, str(out)],
                            stdin=subprocess.PIPE)


def render_motion(drink, board, highlight, out_dir, palette=render.PALETTE, fps=FPS, duration=None, rules=False):
    """Write overlay_alpha.mov (transparent) and overlay_greenscreen.mp4. Returns both paths.
    duration None = the full timeline (30 s, or 31.5 s with the rules card)."""
    render._pal(palette)
    duration = total_duration(rules) if duration is None else duration
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    mov, mp4 = out_dir / "overlay_alpha.mov", out_dir / "overlay_greenscreen.mp4"
    a = _ffmpeg(mov, "rgba", fps, ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"])
    g = _ffmpeg(mp4, "rgb24", fps, ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"])
    bg = Image.new("RGBA", (render.W, render.H), (*key_color(palette), 255))
    cache = {}
    for n in range(int(round(duration * fps))):
        frame = overlay_frame(drink, board, highlight, n / fps, palette, cache, rules)
        a.stdin.write(frame.tobytes())
        g.stdin.write(Image.alpha_composite(bg, frame).convert("RGB").tobytes())
    for proc in (a, g):
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed")
    return mov, mp4


def render_motion_episode(episode_no, source="supabase", csv_path=bi.CSV_PATH, out_root=render.OUT_ROOT,
                          palette=render.PALETTE, fps=FPS, duration=None, rules=None):
    """Motion overlay for an episode's control drink, into out_root/epNNN/.
    rules: include the 'how it's scored' card; default only on Episode 1."""
    df = bi.load_drinks(source=source, csv_path=csv_path)
    rows = df[(df["episode_no"] == episode_no) & (df["drink_role"] == bi.LEADERBOARD_DRINK)]
    if rows.empty:
        raise ValueError(f"episode {episode_no} has no {bi.LEADERBOARD_DRINK} drink in {source}; "
                         f"if you logged it offline, run bi.sync_csv_to_supabase() first")
    drink = rows.iloc[-1].to_dict()
    highlight = (drink["shop_name"], drink["city"], drink["state"])
    rules = wants_rules(episode_no) if rules is None else rules
    return list(render_motion(drink, bi.leaderboard(df), highlight, Path(out_root) / f"ep{int(episode_no):03d}",
                              palette, fps, duration, rules))
