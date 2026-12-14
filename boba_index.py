"""Boba Index data: validate a drink, log it with lineage, rank every shop nationally.

Plain functions + pandas. Typical use:

    import boba_index as bi
    bi.add_drink({...})                    # Supabase (default) or source="csv" when offline
    bi.sync_csv_to_supabase()              # push offline rows up later (safe to re-run)
    df = bi.load_drinks()
    bi.leaderboard(df).head(10)

Lineage: every row records where it came from (source), who/what added it (ingested_by),
which run (ingest_batch_id), a natural key (drink_uid: same drink -> same id, so re-runs don't
duplicate), and the verdict + threshold + rubric it was judged with. In Supabase every
insert/update/delete is also copied to the append-only drinks_history table.
"""
import getpass
import hashlib
import math
import os
import uuid
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

# ---- settings (change here, nowhere else) ---------------------------------
CERTIFIED_THRESHOLD = 90          # Boba Index >= this gets the stamp (frozen onto each row when scored)
RUBRIC_VERSION = "v2"             # bump if the scoring rules/weights ever change (v2: value from price per oz)
# Value /20 comes from price per ounce (price w/ tax / size), anchored to Ep 1 ChaHalo (43¢/oz -> 13):
#   value = 20 - (cents_per_oz - VALUE_FULL_MARKS_CENTS) / VALUE_CENTS_PER_POINT, capped 0-20, rounded
#   30¢/oz or less = 20 · 43¢ = 13 · 50¢ = 10 · 70¢/oz or more = 0
VALUE_FULL_MARKS_CENTS = 30
VALUE_CENTS_PER_POINT = 2
# Sweetness /20 is balance, not sweetness: order 50% sugar; full marks when you still taste the tea and
# its fragrance, low marks for a sugar bomb.
LEADERBOARD_DRINK = "control"     # which drink the leaderboard ranks
CSV_PATH = Path(__file__).parent / "data" / "boba_index_log.csv"
ENV_PATH = Path(__file__).parent / ".env"
PROJECT_REF = "iojrinlnhgpxwvtkfhjf"   # the boba-index Supabase project; anything else is refused

PARTS = {"pearls_30": 30, "tea_30": 30, "sweetness_20": 20, "value_20": 20}   # column -> max points
ROLES = ("control", "signature")
REQUIRED = ["shoot_date", "state", "metro", "city", "shop_name", "drink_role", "drink_name",
            "size_oz", "price_usd", "pearls_30", "tea_30", "sweetness_20"]   # value_20: from price
GENERATED = ["price_per_oz", "boba_index", "certified"]        # computed here AND by Postgres
STAMPS = ["drink_uid", "source", "ingested_by", "ingest_batch_id"]   # set by add_drink, never by caller
CSV_ONLY = ["ingested_at", "synced_at"]                         # Supabase has created_at / its own row
COLUMNS = ["episode_no", "shoot_date", "post_date", "state", "metro", "city", "shop_name",
           "drink_role", "drink_name", "size_oz", "price_usd", "sugar_level", "ice_level",
           *PARTS, *GENERATED, "rubric_version", "threshold_at_scoring", *STAMPS, *CSV_ONLY,
           "wait_min", "verdict_line", "video_title", "yt_url", "yt_views",
           "stayed_pct", "avg_pct_viewed", "notes"]
TEXT_COLUMNS = ["state", "metro", "city", "shop_name", "drink_role", "drink_name", "sugar_level",
                "ice_level", "verdict_line", "video_title", "yt_url", "notes"]
BOARD_COLUMNS = ["national_rank", "metro_rank", "shop_name", "city", "state", "metro",
                 "boba_index", "certified", "price_per_oz", "episode_no", "shoot_date"]
_FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


# ---- small helpers -----------------------------------------------------------
def _tidy(s) -> str:
    return " ".join(str(s).split())


def _blank(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v)) or (isinstance(v, str) and not v.strip())


def _iso_date(field, v) -> str:
    try:
        return pd.Timestamp(str(v)).date().isoformat()
    except (ValueError, TypeError):
        raise ValueError(f"{field} must be a date like 2026-12-11, got {v!r}") from None


def shop_key(shop, city, state) -> tuple:
    """One shop = shop + city + state, ignoring case and extra spaces. Used everywhere."""
    return (_tidy(shop).casefold(), _tidy(city).casefold(), str(state).strip().upper())


def drink_uid(clean: dict) -> str:
    """Natural key: same date + shop + city + state + role -> same id.
    Must match the Postgres trigger: md5(concat_ws('|', shoot_date, lower(shop), lower(city), state, role))."""
    key = "|".join([clean["shoot_date"], clean["shop_name"].lower(), clean["city"].lower(),
                    clean["state"], clean["drink_role"]])
    return hashlib.md5(key.encode()).hexdigest()


# ---- validation ---------------------------------------------------------------
def value_score(price_usd, size_oz) -> int:
    """Value /20 from price per ounce. Use the price paid WITH tax ($8.65 / 20 oz -> 43.25¢ -> 13)."""
    cents = Decimal(str(price_usd)) / Decimal(str(size_oz)) * 100
    raw = Decimal(20) - (cents - VALUE_FULL_MARKS_CENTS) / VALUE_CENTS_PER_POINT
    return int(min(Decimal(20), max(Decimal(0), raw)).quantize(Decimal(1), ROUND_HALF_UP))


def validate(row: dict) -> dict:
    """Check one drink. Raises ValueError naming the bad field. Returns a cleaned copy with
    price_per_oz, boba_index, certified (+ the threshold/rubric used) and drink_uid added.
    Leave value_20 out and it is computed from price per ounce (value_score); pass it only to override."""
    out = {k: v for k, v in row.items()
           if k in COLUMNS and k not in GENERATED and k not in STAMPS and k not in CSV_ONLY}
    for f in REQUIRED:
        if _blank(out.get(f)):
            raise ValueError(f"{f} is required")
    value_from_price = _blank(out.get("value_20"))
    for f, mx in PARTS.items():
        if f == "value_20" and value_from_price:
            continue                      # filled in below, once price and size are checked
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
    for f, ok, rule in (("size_oz", lambda x: x > 0, "above 0"), ("price_usd", lambda x: x >= 0, "0 or more")):
        try:
            val = Decimal(str(out[f]))
        except Exception:
            raise ValueError(f"{f} must be a number {rule}, got {out[f]!r}") from None
        if not val.is_finite() or not ok(val):
            raise ValueError(f"{f} must be a number {rule}, got {out[f]!r}")
    if value_from_price:
        out["value_20"] = value_score(out["price_usd"], out["size_oz"])
    st = str(out["state"]).strip().upper()
    if len(st) != 2 or not st.isalpha():
        raise ValueError(f"state must be a 2-letter code like TX, got {out['state']!r}")
    out["state"] = st
    for f in ("shop_name", "city", "metro", "drink_name"):
        out[f] = _tidy(out[f])
    out["shoot_date"] = _iso_date("shoot_date", out["shoot_date"])
    if not _blank(out.get("post_date")):
        out["post_date"] = _iso_date("post_date", out["post_date"])
    # same rounding as Postgres numeric round(): halves go up (Python's round() would go to even)
    ppo = (Decimal(str(out["price_usd"])) / Decimal(str(out["size_oz"]))).quantize(Decimal("0.001"), ROUND_HALF_UP)
    out["price_per_oz"] = float(ppo)
    out["boba_index"] = sum(out[f] for f in PARTS)
    thr = row.get("threshold_at_scoring")
    out["threshold_at_scoring"] = CERTIFIED_THRESHOLD if _blank(thr) else int(thr)
    out["rubric_version"] = RUBRIC_VERSION if _blank(row.get("rubric_version")) else str(row["rubric_version"])
    out["certified"] = bool(out["boba_index"] >= out["threshold_at_scoring"])
    out["drink_uid"] = drink_uid(out)
    return out


# ---- Supabase connection --------------------------------------------------------
def _key_role(key: str) -> str:
    if key.startswith("sb_publishable_"):
        return "publishable"
    if key.startswith("eyJ") and key.count(".") == 2:          # legacy JWT keys: read the role claim
        import base64, json
        part = key.split(".")[1]
        try:
            return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))).get("role", "")
        except Exception:
            return ""
    return "secret"


def load_config(env_path=ENV_PATH, environ=None) -> tuple:
    """(url, secret key) for the boba-index project. The .env file wins over shell variables, and
    only BOBA_-prefixed names are read, so another project's SUPABASE_* exports can't redirect writes."""
    from dotenv import dotenv_values
    environ = os.environ if environ is None else environ
    file_vals = dotenv_values(env_path) if Path(env_path).exists() else {}
    url = file_vals.get("BOBA_SUPABASE_URL") or environ.get("BOBA_SUPABASE_URL") or ""
    key = file_vals.get("BOBA_SUPABASE_SECRET_KEY") or environ.get("BOBA_SUPABASE_SECRET_KEY") or ""
    hint = "copy .env.example to .env and fill it in"
    if not url:
        raise RuntimeError(f"BOBA_SUPABASE_URL is missing: {hint}")
    if not key:
        raise RuntimeError(f"BOBA_SUPABASE_SECRET_KEY is missing: {hint} (.env.example)")
    if PROJECT_REF not in url:
        raise RuntimeError(f"BOBA_SUPABASE_URL points at another project ({url}); expected {PROJECT_REF}")
    if "paste" in key.lower() or "here" in key.lower():
        raise RuntimeError("BOBA_SUPABASE_SECRET_KEY is still the placeholder from .env.example")
    role = _key_role(key)
    if role in ("publishable", "anon"):
        raise RuntimeError("that's the publishable/anon key; the drinks table is private, "
                           "use the SECRET key (Project Settings > API keys)")
    return url, key


def _client(client=None):
    if client is not None:
        return client
    from supabase import create_client
    return create_client(*load_config())


def _is_unique_violation(err) -> bool:
    try:
        from postgrest.exceptions import APIError
    except ImportError:
        return False
    return isinstance(err, APIError) and getattr(err, "code", None) == "23505"


def _json_safe(v):
    if _blank(v) and not isinstance(v, str):
        return None
    return v.item() if hasattr(v, "item") else v


def supabase_payload(clean: dict) -> dict:
    """Row to insert into Supabase: Postgres computes the generated columns itself; CSV-only fields stay out."""
    drop = set(GENERATED) | set(CSV_ONLY) | {"duplicate", "id", "created_at", "updated_at"}
    return {k: _json_safe(v) for k, v in clean.items() if k not in drop}


# ---- CSV (offline log) --------------------------------------------------------------
def _escape(v):
    return "'" + v if isinstance(v, str) and v.startswith(_FORMULA_START) else v


def _unescape(v):
    return v[1:] if isinstance(v, str) and len(v) > 1 and v[0] == "'" and v[1:].startswith(_FORMULA_START) else v


def _csv_safe(df: pd.DataFrame) -> pd.DataFrame:
    """Spreadsheet-safe copy: text that starts like a formula gets a leading ' (undone on load)."""
    df = df.copy()
    for c in df.columns:
        if df[c].dtype == object or pd.api.types.is_string_dtype(df[c]):
            df[c] = df[c].astype(object).map(_escape)
    return df


def _read_csv(p: Path) -> pd.DataFrame:
    if not (p.exists() and p.stat().st_size):
        return pd.DataFrame(columns=COLUMNS)
    df = pd.read_csv(p, dtype={c: "string" for c in TEXT_COLUMNS + STAMPS + CSV_ONLY + ["rubric_version"]},
                     keep_default_na=False, na_values=[""])
    if list(df.columns) != COLUMNS:
        raise ValueError(f"{p} has an older column layout; export it and re-import with add_drink(), "
                         f"or move it aside so a new log can start")
    for c in df.columns:
        if str(df[c].dtype) == "string":
            df[c] = df[c].astype(object).where(df[c].notna(), None).map(_unescape)
    return df


def _write_csv(df: pd.DataFrame, p: Path, mode="w"):
    p.parent.mkdir(parents=True, exist_ok=True)
    header = mode == "w" or not (p.exists() and p.stat().st_size)
    _csv_safe(df.reindex(columns=COLUMNS)).to_csv(p, mode=mode, header=header, index=False)


# ---- public API ----------------------------------------------------------------------
def add_drink(row: dict, source: str = "supabase", csv_path=CSV_PATH, client=None,
              batch_id: str = None, origin: str = None) -> dict:
    """Validate and save one drink with lineage. Safe to re-run: the same drink (same date, shop,
    city, state, role) is never stored twice; the existing row comes back with duplicate=True.
    Returns the stored row (from Supabase: with its id and the database-computed values)."""
    clean = validate(row)
    stamp = dict(source=origin or ("python" if source == "supabase" else "csv"),
                 ingested_by=getpass.getuser(), ingest_batch_id=batch_id or str(uuid.uuid4()))
    clean.update(stamp)
    if source == "supabase":
        c = _client(client)
        try:
            res = c.table("drinks").insert(supabase_payload(clean)).execute()
            return {**res.data[0], "duplicate": False}
        except Exception as err:
            if not _is_unique_violation(err):
                raise
            existing = c.table("drinks").select("*").eq("drink_uid", clean["drink_uid"]).execute().data
            return {**existing[0], "duplicate": True}
    if source == "csv":
        p = Path(csv_path)
        df = _read_csv(p)
        hit = df[df["drink_uid"] == clean["drink_uid"]]
        if not hit.empty:
            return {**hit.iloc[0].to_dict(), "duplicate": True}
        clean["ingested_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        _write_csv(pd.DataFrame([clean]), p, mode="a")
        return {**clean, "duplicate": False}
    raise ValueError(f"source must be 'supabase' or 'csv', got {source!r}")


def sync_csv_to_supabase(csv_path=CSV_PATH, client=None) -> dict:
    """Upload offline CSV rows that haven't been synced yet (source='csv_sync', original batch id kept),
    then mark them synced. Safe to re-run."""
    p = Path(csv_path)
    df = _read_csv(p)
    todo = df[df["synced_at"].isna()]
    counts = {"uploaded": 0, "already_there": 0}
    if todo.empty:
        return counts
    c = _client(client)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for i, r in todo.iterrows():
        out = add_drink(r.to_dict(), client=c, batch_id=r["ingest_batch_id"], origin="csv_sync")
        counts["already_there" if out["duplicate"] else "uploaded"] += 1
        df.loc[i, "synced_at"] = now
    _write_csv(df, p)
    return counts


def load_drinks(source: str = "supabase", csv_path=CSV_PATH, client=None) -> pd.DataFrame:
    """All logged drinks as a DataFrame. `certified` is the verdict stored when the drink was scored."""
    if source == "supabase":
        df = pd.DataFrame(_client(client).table("drinks").select("*").order("id").execute().data)
    elif source == "csv":
        df = _read_csv(Path(csv_path))
    else:
        raise ValueError(f"source must be 'supabase' or 'csv', got {source!r}")
    df = df.reindex(columns=list(dict.fromkeys([*COLUMNS, *df.columns])))
    thr = pd.to_numeric(df["threshold_at_scoring"], errors="coerce").fillna(CERTIFIED_THRESHOLD)
    computed = pd.to_numeric(df["boba_index"], errors="coerce") >= thr
    df["certified"] = df["certified"].where(df["certified"].notna(), computed).astype(bool)
    return df


def leaderboard(df: pd.DataFrame) -> pd.DataFrame:
    """One row per shop (shop + city + state), ranked nationally and within its metro.
    Uses the LEADERBOARD_DRINK only; a revisited shop counts its latest shoot. Ties share a rank."""
    d = df[df["drink_role"] == LEADERBOARD_DRINK].copy()
    if d.empty:
        return pd.DataFrame(columns=BOARD_COLUMNS)
    d["_key"] = [shop_key(s, c, st) for s, c, st in zip(d["shop_name"], d["city"], d["state"])]
    d = d.sort_values("shoot_date", kind="stable").groupby("_key").tail(1)
    d["national_rank"] = d["boba_index"].rank(method="min", ascending=False).astype(int)
    d["metro_rank"] = d.groupby("metro")["boba_index"].rank(method="min", ascending=False).astype(int)
    return d.sort_values(["national_rank", "shop_name"])[BOARD_COLUMNS].reset_index(drop=True)


def export_csv(df: pd.DataFrame, path) -> Path:
    """Backup copy of the log (e.g. from Supabase), spreadsheet-safe."""
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    _csv_safe(df).to_csv(p, index=False)
    return p
