import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("analyst", ROOT / "pipeline" / "analyst.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)


def df(rows, cols):
    return pd.DataFrame(rows, columns=cols).astype(str)


VIDEOS = df([["ep001", "1", "F1", "2026-12-13", "3", "4"],
             ["ep002", "2", "F1", "2026-12-20", "1", "1"]],
            ["video", "episode_no", "format", "post_date", "pred_rank_1d", "pred_rank_7d"])
SCHEMA = df([["youtube", "views"], ["youtube", "stayed_to_watch_pct"]], ["platform", "metric"])


def metrics(rows):
    return df(rows, an.METRIC_COLUMNS)


def test_templates_are_empty_and_validate_clean():
    d = an.load(an.TEMPLATES)
    assert d["metrics"].empty and d["retention"].empty and d["videos"].empty   # no data in the public repo
    assert an.validate_metrics(d["metrics"], d["schema"], d["videos"]) == []
    assert "## Validation\n- clean" in an.report(an.TEMPLATES)


def test_no_data_files_outside_templates():
    stray = [p.name for p in (ROOT / "pipeline").glob("boba_index_*")]
    assert stray == [], f"data files belong in the private folder, not the repo: {stray}"


def test_data_dir_prefers_argument_then_env(monkeypatch, tmp_path):
    monkeypatch.setenv("BOBA_PIPELINE_DATA", str(tmp_path))
    assert an.data_dir() == tmp_path
    assert an.data_dir("/x") == Path("/x")
    monkeypatch.delenv("BOBA_PIPELINE_DATA")
    assert an.data_dir() == an.HERE / "data"


def test_engagement_per_1k_views():
    m = metrics([["2026-12-18", "youtube", "ep001", "views", "2000", "studio_read"],
                 ["2026-12-18", "youtube", "ep001", "likes", "30", "studio_read"],
                 ["2026-12-18", "youtube", "ep001", "shares", "10", "studio_read"]])
    board = an.scoreboard(m, VIDEOS)
    assert board.iloc[0]["engagement_per_1k"] == 20.0     # (30 + 10) / 2000 * 1000


def test_charts_are_saved(tmp_path):
    d = {"metrics": metrics([["2026-12-18", "youtube", "ep001", "views", "1000", "studio_read"]]),
         "retention": df([["2026-12-18", "youtube", "ep001", 0, 100, "chart_read"],
                          ["2026-12-18", "youtube", "ep001", 5, 60, "chart_read"]], an.RETENTION_COLUMNS)}
    names = sorted(p.name for p in an.save_charts(d, tmp_path))
    assert names == ["youtube_by_episode.png", "youtube_retention.png"]


def test_unknown_metric_bad_value_and_duplicate_are_flagged():
    m = metrics([["2026-12-18", "youtube", "ep001", "views", "1K", "studio_read"],
                 ["2026-12-18", "youtube", "ep001", "views", "1000", "studio_read"],
                 ["2026-12-18", "youtube", "ep001", "watch_hours", "3", "studio_read"],
                 ["18/12/2026", "youtube", "ep009", "views", "5", "guess"]])
    problems = "\n".join(an.validate_metrics(m, SCHEMA, VIDEOS))
    assert "'1K' is not a plain number" in problems
    assert "duplicate key" in problems
    assert "'watch_hours' is not in metrics_schema.csv" in problems
    assert "'ep009' is not in boba_index_videos.csv" in problems
    assert "source 'guess'" in problems
    assert "not YYYY-MM-DD" in problems


def test_scoreboard_uses_latest_snapshot_and_labels_hints():
    m = metrics([["2026-12-14", "youtube", "ep001", "views", "100", "studio_read"],
                 ["2026-12-18", "youtube", "ep001", "views", "1000", "studio_read"],
                 ["2026-12-21", "youtube", "ep002", "views", "3000", "studio_read"]])
    board = an.scoreboard(m, VIDEOS)
    row = board.iloc[0]
    assert row["views"] == 2000          # median of 1000 (latest ep001) and 3000
    assert row["n"] == 2 and row["label"] == "hint"


def test_retention_checkpoints_interpolate_and_find_steepest_drop():
    r = df([["2026-12-18", "youtube", "ep001", s, p, "chart_read"]
            for s, p in [(0, 100), (2, 90), (4, 85), (8, 50), (12, 45)]], an.RETENTION_COLUMNS)
    cp = an.retention_checkpoints(r, "ep001")
    assert cp["at_3s"] == 87.5
    assert cp["at_10s"] == 47.5
    assert cp["steepest_drop_ends_at_s"] == 8.0     # 85 -> 50 over 4 s
    assert "at_15s" not in cp                       # past the end of the curve


def test_prediction_check_ranks_by_views_at_age():
    m = metrics([["2026-12-14", "youtube", "ep001", "views", "500", "studio_read"],
                 ["2026-12-21", "youtube", "ep002", "views", "800", "studio_read"]])
    pc = an.prediction_check(m, VIDEOS)
    one_day = pc[pc["age_days"] == 1].set_index("video")
    assert one_day.loc["ep002", "actual"] == 1 and one_day.loc["ep002", "bias"] == 0
    assert one_day.loc["ep001", "actual"] == 1 and one_day.loc["ep001", "bias"] == 2
