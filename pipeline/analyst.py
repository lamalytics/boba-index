"""Boba Index analyst: checks the metrics files and turns them into a few small tables.

Run after every review:
    python pipeline/analyst.py                 # report
    python pipeline/analyst.py --charts        # also save chart PNGs to pipeline/charts/

The data files are private and never live in this public repo. The folder is, in order:
the path given on the command line, $BOBA_PIPELINE_DATA, or pipeline/data/ (git-ignored).
Empty templates for every file are in pipeline/templates/.

Plain functions on pandas DataFrames (no classes). Every number it reports carries n.
It never calls a winner: under 3 episodes per group everything is a hint.
"""
from pathlib import Path
import os
import sys

import pandas as pd

HERE = Path(__file__).parent
TEMPLATES = HERE / "templates"
CHARTS = HERE / "charts"
SCHEMA = HERE / "metrics_schema.csv"
PLATFORMS = ("youtube", "tiktok", "instagram")
SOURCES = ("studio_read", "screenshot", "creator_report", "export", "chart_read")
METRIC_COLUMNS = ["snapshot", "platform", "video", "metric", "value", "source"]
RETENTION_COLUMNS = ["snapshot", "platform", "video", "second", "pct_remaining", "source"]
KEY = ["snapshot", "platform", "video", "metric"]
CHECKPOINTS = (1, 3, 5, 10, 15, 20, 30)          # seconds read off every retention curve
PATTERN_N = 3                                    # episodes needed before anything is more than a hint
SCOREBOARD_METRICS = ["stayed_to_watch_pct", "avg_pct_viewed", "avg_view_duration_s", "views", "engagement_per_1k"]
ENGAGEMENT = ("likes", "comments", "shares")       # summed per 1,000 views


def data_dir(arg=None) -> Path:
    """Where the private data files are: argument, then $BOBA_PIPELINE_DATA, then pipeline/data/."""
    return Path(arg or os.environ.get("BOBA_PIPELINE_DATA") or HERE / "data")


def load(folder=None) -> dict:
    """Read the pipeline CSVs into a dict of DataFrames (all text, so nothing is silently converted)."""
    folder = data_dir(folder)
    read = lambda name: pd.read_csv(folder / name, dtype=str, keep_default_na=False)
    return {
        "metrics": read("boba_index_metrics_long.csv"),
        "retention": read("boba_index_retention.csv"),
        "videos": read("boba_index_videos.csv"),
        "schema": pd.read_csv(SCHEMA, dtype=str, keep_default_na=False),
    }


def _bad_dates(col: pd.Series) -> pd.Series:
    return pd.to_datetime(col, format="%Y-%m-%d", errors="coerce").isna()


def _bad_numbers(col: pd.Series) -> pd.Series:
    return pd.to_numeric(col, errors="coerce").isna()


def validate_metrics(metrics: pd.DataFrame, schema: pd.DataFrame, videos: pd.DataFrame) -> list:
    """Return a list of problems (empty list = clean)."""
    if list(metrics.columns) != METRIC_COLUMNS:
        return [f"metrics columns must be {METRIC_COLUMNS}, got {list(metrics.columns)}"]
    problems = []
    allowed = set(zip(schema["platform"], schema["metric"]))
    known_videos = set(videos["video"])
    for i, r in metrics.iterrows():
        line = i + 2                                     # row number as seen in a spreadsheet
        if r["platform"] not in PLATFORMS:
            problems.append(f"row {line}: unknown platform {r['platform']!r}")
        elif (r["platform"], r["metric"]) not in allowed:
            problems.append(f"row {line}: {r['metric']!r} is not in metrics_schema.csv for {r['platform']}")
        if r["video"] not in known_videos:
            problems.append(f"row {line}: video {r['video']!r} is not in boba_index_videos.csv")
        if r["source"] not in SOURCES:
            problems.append(f"row {line}: source {r['source']!r} must be one of {SOURCES}")
    for i in metrics.index[_bad_dates(metrics["snapshot"])]:
        problems.append(f"row {i + 2}: snapshot {metrics.at[i, 'snapshot']!r} is not YYYY-MM-DD")
    for i in metrics.index[_bad_numbers(metrics["value"])]:
        problems.append(f"row {i + 2}: value {metrics.at[i, 'value']!r} is not a plain number (no %, s, K or commas)")
    dupes = metrics[metrics.duplicated(KEY, keep=False)]
    for key, grp in dupes.groupby(KEY):
        problems.append(f"duplicate key {key} on rows {[i + 2 for i in grp.index]}")
    return problems


def validate_retention(retention: pd.DataFrame, videos: pd.DataFrame) -> list:
    if list(retention.columns) != RETENTION_COLUMNS:
        return [f"retention columns must be {RETENTION_COLUMNS}, got {list(retention.columns)}"]
    problems = []
    for i, r in retention.iterrows():
        if r["video"] not in set(videos["video"]):
            problems.append(f"retention row {i + 2}: video {r['video']!r} is not in boba_index_videos.csv")
        if r["source"] not in SOURCES:
            problems.append(f"retention row {i + 2}: source {r['source']!r} must be one of {SOURCES}")
    pct = pd.to_numeric(retention["pct_remaining"], errors="coerce")
    for i in retention.index[pct.isna() | (pct < 0) | (pct > 200)]:
        problems.append(f"retention row {i + 2}: pct_remaining {retention.at[i, 'pct_remaining']!r} is not 0-200")
    for i in retention.index[_bad_numbers(retention["second"])]:
        problems.append(f"retention row {i + 2}: second {retention.at[i, 'second']!r} is not a number")
    dupes = retention.duplicated(["snapshot", "platform", "video", "second"])
    for i in retention.index[dupes]:
        problems.append(f"retention row {i + 2}: duplicate second")
    return problems


def latest(metrics: pd.DataFrame) -> pd.DataFrame:
    """The newest snapshot of each (platform, video, metric), with value as a number."""
    m = metrics.assign(value=pd.to_numeric(metrics["value"]), snapshot=pd.to_datetime(metrics["snapshot"]))
    return m.sort_values("snapshot").groupby(["platform", "video", "metric"], as_index=False).last()


def with_engagement(lat: pd.DataFrame) -> pd.DataFrame:
    """Add an `engagement_per_1k` row per (platform, video): (likes + comments + shares) / views * 1000.

    Only where views and at least one engagement metric were read; missing parts count as 0.
    """
    wide = lat.pivot_table(index=["platform", "video"], columns="metric", values="value", aggfunc="first")
    if "views" not in wide.columns:
        return lat
    parts = [c for c in ENGAGEMENT if c in wide.columns]
    if not parts:
        return lat
    ok = wide["views"].gt(0) & wide[parts].notna().any(axis=1)
    eng = (wide.loc[ok, parts].fillna(0).sum(axis=1) / wide.loc[ok, "views"] * 1000).round(1)
    extra = eng.rename("value").reset_index().assign(metric="engagement_per_1k")
    return pd.concat([lat, extra], ignore_index=True)


def scoreboard(metrics: pd.DataFrame, videos: pd.DataFrame) -> pd.DataFrame:
    """Median of each headline metric per format and platform, with n episodes and a hint flag.

    Like a groupby().median() pivot: rows = (format, platform), columns = metrics.
    """
    if metrics.empty:
        return pd.DataFrame()
    m = with_engagement(latest(metrics)).merge(videos[["video", "format"]], on="video", how="left")
    m = m[m["metric"].isin(SCOREBOARD_METRICS)]
    if m.empty:
        return pd.DataFrame()
    board = m.pivot_table(index=["format", "platform"], columns="metric", values="value", aggfunc="median")
    board["n"] = m.groupby(["format", "platform"])["video"].nunique()
    board["label"] = board["n"].map(lambda n: "pattern-size" if n >= PATTERN_N else "hint")
    cols = [c for c in SCOREBOARD_METRICS if c in board.columns] + ["n", "label"]
    return board[cols].reset_index()


def retention_checkpoints(retention: pd.DataFrame, video: str, platform: str = "youtube") -> dict:
    """Percent still watching at the checkpoint seconds, and the second with the steepest drop.

    Uses the newest snapshot of that video. Values between read points are linearly interpolated.
    """
    r = retention[(retention["video"] == video) & (retention["platform"] == platform)]
    if r.empty:
        return {}
    r = r[r["snapshot"] == r["snapshot"].max()]
    curve = (r.assign(second=pd.to_numeric(r["second"]), pct=pd.to_numeric(r["pct_remaining"]))
             .sort_values("second").set_index("second")["pct"])
    end = curve.index.max()
    out = {"snapshot": r["snapshot"].iloc[0], "n_points": len(curve)}
    for s in CHECKPOINTS:
        if s <= end:
            out[f"at_{s}s"] = round(float(pd.Series(curve).reindex(curve.index.union([s])).interpolate("index")[s]), 1)
    drops = (curve.shift(1) - curve) / (curve.index.to_series().diff())     # points lost per second
    drops = drops.dropna()
    if not drops.empty:
        worst = drops.idxmax()
        out["steepest_drop_ends_at_s"] = float(worst)
        out["steepest_drop_pts_per_s"] = round(float(drops.max()), 1)
    return out


def _views_at_age(metrics: pd.DataFrame, videos: pd.DataFrame, days: int, slack: int = 1) -> pd.Series:
    """YouTube views per video at `days` after posting (closest snapshot within +/- slack days)."""
    v = videos[videos["post_date"] != ""][["video", "post_date"]]
    m = metrics[(metrics["platform"] == "youtube") & (metrics["metric"] == "views")].merge(v, on="video")
    if m.empty:
        return pd.Series(dtype=float)
    age = (pd.to_datetime(m["snapshot"]) - pd.to_datetime(m["post_date"])).dt.days
    m = m.assign(gap=(age - days).abs(), value=pd.to_numeric(m["value"]))
    m = m[m["gap"] <= slack].sort_values("gap")
    return m.groupby("video")["value"].first()


def prediction_check(metrics: pd.DataFrame, videos: pd.DataFrame, window: int = 10) -> pd.DataFrame:
    """Predicted vs actual rank (1 = most YouTube views) among the last `window` episodes, at 1 and 7 days.

    bias = predicted - actual: negative means the post-writer was too optimistic.
    """
    rows = []
    order = videos.assign(ep=pd.to_numeric(videos["episode_no"])).sort_values("ep")
    for days, col in ((1, "pred_rank_1d"), (7, "pred_rank_7d")):
        views = _views_at_age(metrics, videos, days)
        for _, v in order.iterrows():
            if v[col] == "" or v["video"] not in views.index:
                continue
            peers = order[order["ep"] <= v["ep"]].tail(window)["video"]
            pool = views[views.index.isin(peers)]
            actual = int(pool.rank(ascending=False, method="min")[v["video"]])
            rows.append({"video": v["video"], "age_days": days, "predicted": int(v[col]), "actual": actual,
                         "pool_n": len(pool), "bias": int(v[col]) - actual})
    return pd.DataFrame(rows)


def save_charts(d: dict, out=CHARTS) -> list:
    """Save the public charts (no raw tables): headline metrics per episode, and YouTube retention curves."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    saved = []
    if not d["metrics"].empty:
        lat = with_engagement(latest(d["metrics"]))
        yt = lat[(lat["platform"] == "youtube") & lat["metric"].isin(SCOREBOARD_METRICS)]
        wide = yt.pivot_table(index="video", columns="metric", values="value")
        if not wide.empty:
            ax = wide.plot(kind="bar", subplots=True, layout=(1, len(wide.columns)), figsize=(4 * len(wide.columns), 4),
                           legend=False, rot=0, color="#B06832")
            plt.suptitle("Boba Index: YouTube Shorts by episode (latest snapshot)")
            plt.tight_layout()
            path = out / "youtube_by_episode.png"
            plt.savefig(path, dpi=120)
            plt.close("all")
            saved.append(path)
    r = d["retention"]
    if not r.empty:
        fig, ax = plt.subplots(figsize=(7, 4))
        for video, grp in r[r["platform"] == "youtube"].groupby("video"):
            grp = grp[grp["snapshot"] == grp["snapshot"].max()]
            ax.plot(pd.to_numeric(grp["second"]), pd.to_numeric(grp["pct_remaining"]), marker="o", label=video)
        ax.set(xlabel="second", ylabel="% still watching", title="YouTube retention (latest snapshot)")
        ax.legend()
        path = out / "youtube_retention.png"
        fig.tight_layout()
        fig.savefig(path, dpi=120)
        plt.close(fig)
        saved.append(path)
    return saved


def report(folder=None) -> str:
    d = load(folder)
    lines = []
    problems = validate_metrics(d["metrics"], d["schema"], d["videos"]) + validate_retention(d["retention"], d["videos"])
    lines.append("## Validation")
    lines += [f"- {p}" for p in problems] or ["- clean"]
    if problems:
        return "\n".join(lines + ["", "Fix the problems above before reading any numbers."])
    lines += ["", "## Scoreboard (latest snapshot, medians)"]
    board = scoreboard(d["metrics"], d["videos"])
    lines.append(board.to_string(index=False) if not board.empty else "_no data_")
    lines += ["", "## Retention checkpoints (YouTube)"]
    for video in d["videos"]["video"]:
        cp = retention_checkpoints(d["retention"], video)
        lines.append(f"- {video}: {cp if cp else 'no retention rows'}")
    lines += ["", "## Prediction check"]
    pc = prediction_check(d["metrics"], d["videos"])
    if pc.empty:
        lines.append("_no predictions with matching snapshots yet_")
    else:
        lines.append(pc.to_string(index=False))
        lines.append(f"\nMean bias {pc['bias'].mean():+.1f} ranks (n = {len(pc)}; negative = too optimistic)")
    return "\n".join(lines)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--charts"]
    folder = data_dir(args[0] if args else None)
    if not (folder / "boba_index_metrics_long.csv").exists():
        sys.exit(f"No data in {folder}. Set BOBA_PIPELINE_DATA to the private pipeline folder "
                 "(or copy pipeline/templates/ there to start).")
    print(report(folder))
    if "--charts" in sys.argv:
        for path in save_charts(load(folder)):
            print(f"chart: {path}")
