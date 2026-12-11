"""Boba Index data: validate a drink, log it, rank every shop nationally.

Plain functions + pandas. Typical use:

    import boba_index as bi
    bi.add_drink({...})                    # Supabase (default) or source="csv"
    df = bi.load_drinks()
    bi.leaderboard(df).head(10)
"""
import os
from pathlib import Path

import pandas as pd

# ---- settings (change here, nowhere else) ---------------------------------
CERTIFIED_THRESHOLD = 90          # Boba Index >= this gets the stamp
LEADERBOARD_DRINK = "control"     # which drink the leaderboard ranks
CSV_PATH = Path(__file__).parent / "data" / "boba_index_log.csv"

PARTS = {"pearls_30": 30, "tea_30": 30, "sweetness_20": 20, "value_20": 20}   # column -> max points
ROLES = ("control", "signature")
REQUIRED = ["shoot_date", "state", "metro", "city", "shop_name", "drink_role", "drink_name",
            "size_oz", "price_usd", *PARTS]
GENERATED = ["price_per_oz", "boba_index"]    # computed here and by Postgres
COLUMNS = ["episode_no", "shoot_date", "post_date", "state", "metro", "city", "shop_name",
           "drink_role", "drink_name", "size_oz", "price_usd", "sugar_level", "ice_level",
           *PARTS, *GENERATED, "wait_min", "verdict_line", "video_title", "yt_url", "yt_views",
           "stayed_pct", "avg_pct_viewed", "notes"]
BOARD_COLUMNS = ["national_rank", "metro_rank", "shop_name", "city", "state", "metro",
                 "boba_index", "certified", "episode_no", "shoot_date"]


def validate(row: dict) -> dict:
    """Check one drink. Raises ValueError naming the bad field. Returns a cleaned copy
    with price_per_oz and boba_index added."""
    out = {k: v for k, v in row.items() if k in COLUMNS and k not in GENERATED}
    for f in REQUIRED:
        if out.get(f) is None or (isinstance(out[f], str) and not out[f].strip()):
            raise ValueError(f"{f} is required")
    for f, mx in PARTS.items():
        raw = out[f]
        try:
            v = float(raw)
        except (TypeError, ValueError):
            v = None
        if isinstance(raw, bool) or v is None or not v.is_integer() or not 0 <= v <= mx:
            raise ValueError(f"{f} must be a whole number 0-{mx}, got {raw!r}")
        out[f] = int(v)
    if out["drink_role"] not in ROLES:
        raise ValueError(f"drink_role must be one of {ROLES}, got {out['drink_role']!r}")
    if not float(out["size_oz"]) > 0:
        raise ValueError(f"size_oz must be above 0, got {out['size_oz']!r}")
    if not float(out["price_usd"]) >= 0:
        raise ValueError(f"price_usd can't be negative, got {out['price_usd']!r}")
    st = str(out["state"]).strip().upper()
    if len(st) != 2 or not st.isalpha():
        raise ValueError(f"state must be a 2-letter code like TX, got {out['state']!r}")
    out["state"] = st
    for f in ("shop_name", "city", "metro", "drink_name"):
        out[f] = " ".join(str(out[f]).split())      # trim + collapse spaces
    out["price_per_oz"] = round(float(out["price_usd"]) / float(out["size_oz"]), 3)
    out["boba_index"] = sum(out[f] for f in PARTS)
    return out


def supabase_payload(clean: dict) -> dict:
    """Row to insert into Supabase: Postgres computes the generated columns itself."""
    return {k: v for k, v in clean.items() if k not in GENERATED}


def _client():
    from dotenv import load_dotenv
    from supabase import create_client
    load_dotenv(Path(__file__).parent / ".env")
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SECRET_KEY"])


def add_drink(row: dict, source: str = "supabase", csv_path=CSV_PATH) -> dict:
    """Validate and save one drink. Nothing is written if validation fails."""
    clean = validate(row)
    if source == "supabase":
        _client().table("drinks").insert(supabase_payload(clean)).execute()
    elif source == "csv":
        p = Path(csv_path); p.parent.mkdir(parents=True, exist_ok=True)
        new = not p.exists() or p.stat().st_size == 0
        pd.DataFrame([clean]).reindex(columns=COLUMNS).to_csv(p, mode="a", header=new, index=False)
    else:
        raise ValueError(f"source must be 'supabase' or 'csv', got {source!r}")
    return clean


def load_drinks(source: str = "supabase", csv_path=CSV_PATH) -> pd.DataFrame:
    """All logged drinks as a DataFrame, plus a `certified` column."""
    if source == "supabase":
        df = pd.DataFrame(_client().table("drinks").select("*").order("id").execute().data)
    elif source == "csv":
        p = Path(csv_path)
        df = pd.read_csv(p) if p.exists() and p.stat().st_size else pd.DataFrame()
    else:
        raise ValueError(f"source must be 'supabase' or 'csv', got {source!r}")
    df = df.reindex(columns=list(dict.fromkeys([*COLUMNS, *df.columns])))
    df["certified"] = df["boba_index"] >= CERTIFIED_THRESHOLD
    return df


def leaderboard(df: pd.DataFrame) -> pd.DataFrame:
    """One row per shop (shop + city + state), ranked nationally and within its metro.
    Uses the LEADERBOARD_DRINK only; a revisited shop counts its latest shoot. Ties share a rank."""
    d = df[df["drink_role"] == LEADERBOARD_DRINK].copy()
    if d.empty:
        return pd.DataFrame(columns=BOARD_COLUMNS)
    d["_key"] = (d["shop_name"].str.split().str.join(" ").str.casefold() + "|"
                 + d["city"].str.casefold() + "|" + d["state"].str.upper())
    d = d.sort_values("shoot_date", kind="stable").groupby("_key").tail(1)
    d["national_rank"] = d["boba_index"].rank(method="min", ascending=False).astype(int)
    d["metro_rank"] = d.groupby("metro")["boba_index"].rank(method="min", ascending=False).astype(int)
    return d.sort_values(["national_rank", "shop_name"])[BOARD_COLUMNS].reset_index(drop=True)


def export_csv(df: pd.DataFrame, path) -> Path:
    """Backup copy of the log (e.g. from Supabase) as a CSV."""
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False)
    return p
