"""Security/env + lineage tests (code-review fixes). Made-up shops; temp folders; fake Supabase client."""
import subprocess
from pathlib import Path

import pandas as pd
import pytest

import boba_index as bi
import render

REF = bi.PROJECT_REF
GOOD_URL = f"https://{REF}.supabase.co"
GOOD_KEY = "sb_secret_" + "x" * 30


def drink(**over):
    row = dict(episode_no=1, shoot_date="2026-12-11", state="TX", metro="DFW", city="Plano",
               shop_name="Example Tea Co.", drink_role="control", drink_name="Classic Milk Tea",
               size_oz=24, price_usd=6.50, pearls_30=27, tea_30=24, sweetness_20=17, value_20=15)
    row.update(over)
    return row


def env_file(tmp_path, url=GOOD_URL, key=GOOD_KEY):
    p = tmp_path / ".env"
    p.write_text(f"BOBA_SUPABASE_URL={url}\nBOBA_SUPABASE_SECRET_KEY={key}\n")
    return p


# --- 1. env / config -------------------------------------------------------------
def test_env_file_wins_over_shell_variables(tmp_path):
    shell = {"BOBA_SUPABASE_URL": "https://otherproject.supabase.co", "BOBA_SUPABASE_SECRET_KEY": "sb_secret_other"}
    url, key = bi.load_config(env_file(tmp_path), environ=shell)
    assert url == GOOD_URL and key == GOOD_KEY


def test_generic_supabase_vars_in_shell_are_ignored(tmp_path):
    with pytest.raises(RuntimeError, match=".env.example"):
        bi.load_config(tmp_path / "missing.env",
                       environ={"SUPABASE_URL": "https://otherproject.supabase.co", "SUPABASE_SECRET_KEY": "k"})


def test_wrong_project_is_refused(tmp_path):
    with pytest.raises(RuntimeError, match=REF):
        bi.load_config(env_file(tmp_path, url="https://hcdinqyuxrhzxdebajcj.supabase.co"), environ={})


@pytest.mark.parametrize("key,why", [("paste-secret-key-here", "placeholder"),
                                     ("sb_publishable_abc123", "publishable"),
                                     ("", "missing")])
def test_bad_keys_get_clear_errors(tmp_path, key, why):
    with pytest.raises(RuntimeError, match=why):
        bi.load_config(env_file(tmp_path, key=key), environ={})


def test_legacy_anon_jwt_refused(tmp_path):
    import base64, json
    payload = base64.urlsafe_b64encode(json.dumps({"role": "anon"}).encode()).decode().rstrip("=")
    with pytest.raises(RuntimeError, match="publishable"):
        bi.load_config(env_file(tmp_path, key=f"eyJhbGciOiJIUzI1NiJ9.{payload}.sig"), environ={})


def test_gitignore_covers_env_variants_but_not_example():
    root = Path(bi.__file__).parent
    def ignored(name):
        return subprocess.run(["git", "check-ignore", "-q", name], cwd=root).returncode == 0
    assert ignored(".env") and ignored(".env.local") and ignored(".env.prod")
    assert not ignored(".env.example")
    assert ignored("data/boba_index_log.csv")


# --- 2. provenance / stored verdict ------------------------------------------------
def test_csv_rows_carry_lineage(tmp_path):
    p = tmp_path / "log.csv"
    out = bi.add_drink(drink(), source="csv", csv_path=p)
    row = bi.load_drinks(source="csv", csv_path=p).iloc[0]
    assert row["source"] == "csv" and row["drink_uid"] == out["drink_uid"]
    assert row["ingest_batch_id"] and row["ingested_by"] and row["ingested_at"]
    assert row["rubric_version"] == bi.RUBRIC_VERSION and row["threshold_at_scoring"] == 90


def test_verdict_frozen_at_scoring_time(tmp_path, monkeypatch):
    p = tmp_path / "log.csv"
    bi.add_drink(drink(pearls_30=30, tea_30=30, sweetness_20=20, value_20=10), source="csv", csv_path=p)  # 90
    monkeypatch.setattr(bi, "CERTIFIED_THRESHOLD", 92)
    df = bi.load_drinks(source="csv", csv_path=p)
    assert bool(df["certified"].iloc[0]) is True           # still Certified: it was judged at 90
    assert bi.validate(drink(pearls_30=30, tea_30=30, sweetness_20=20, value_20=10))["certified"] is False


# --- 3. idempotency ----------------------------------------------------------------
def test_drink_uid_ignores_case_spacing_and_date_format():
    a = bi.validate(drink(shop_name="ShareTea ", city=" plano", shoot_date="2026-12-11"))["drink_uid"]
    b = bi.validate(drink(shop_name="sharetea", city="Plano", shoot_date="12/11/2026"))["drink_uid"]
    assert a == b


def test_drink_uid_matches_postgres_formula():
    # md5(concat_ws('|', shoot_date::text, lower(shop_name), lower(city), state, drink_role))
    import hashlib
    expect = hashlib.md5("2026-12-11|example tea co.|plano|TX|control".encode()).hexdigest()
    assert bi.validate(drink())["drink_uid"] == expect


def test_bad_date_names_field():
    with pytest.raises(ValueError, match="shoot_date"):
        bi.validate(drink(shoot_date="next tuesday"))


def test_csv_add_twice_keeps_one_row(tmp_path):
    p = tmp_path / "log.csv"
    first = bi.add_drink(drink(), source="csv", csv_path=p)
    again = bi.add_drink(drink(), source="csv", csv_path=p)
    assert len(bi.load_drinks(source="csv", csv_path=p)) == 1
    assert again["duplicate"] is True and first["duplicate"] is False


# --- fake Supabase client (no network in tests) --------------------------------------
class FakeAPIError(Exception):
    def __init__(self, code):
        super().__init__(code); self.code = code


class FakeQuery:
    def __init__(self, db, op=None, payload=None):
        self.db, self.op, self.payload, self.filters = db, op, payload, {}

    def insert(self, payload):
        return FakeQuery(self.db, "insert", payload)

    def select(self, *_):
        return FakeQuery(self.db, "select")

    def eq(self, col, val):
        self.filters[col] = val; return self

    def order(self, *_):
        return self

    def execute(self):
        class R: pass
        r = R()
        if self.op == "insert":
            if any(x["drink_uid"] == self.payload["drink_uid"] for x in self.db):
                raise FakeAPIError("23505")
            row = {**self.payload, "id": len(self.db) + 1, "boba_index": 83, "price_per_oz": 0.271,
                   "certified": False}
            self.db.append(row); r.data = [row]
        else:
            r.data = [x for x in self.db if all(x.get(k) == v for k, v in self.filters.items())]
        return r


class FakeClient:
    def __init__(self):
        self.db = []

    def table(self, name):
        assert name == "drinks"
        return FakeQuery(self.db)


def test_supabase_add_returns_db_row_with_id_and_lineage():
    c = FakeClient()
    out = bi.add_drink(drink(), client=c)
    assert out["id"] == 1 and out["duplicate"] is False
    sent = c.db[0]
    assert sent["source"] == "python" and sent["drink_uid"] and sent["ingest_batch_id"]
    assert "boba_index" not in bi.supabase_payload(bi.validate(drink()))
    assert "certified" not in bi.supabase_payload(bi.validate(drink()))


def test_supabase_retry_returns_existing_row_not_a_duplicate(monkeypatch):
    monkeypatch.setattr(bi, "_is_unique_violation", lambda e: getattr(e, "code", "") == "23505")
    c = FakeClient()
    bi.add_drink(drink(), client=c)
    again = bi.add_drink(drink(), client=c)
    assert len(c.db) == 1 and again["duplicate"] is True and again["id"] == 1


def test_sync_csv_to_supabase_uploads_once_and_marks_synced(tmp_path, monkeypatch):
    monkeypatch.setattr(bi, "_is_unique_violation", lambda e: getattr(e, "code", "") == "23505")
    p = tmp_path / "log.csv"
    bi.add_drink(drink(), source="csv", csv_path=p)
    bi.add_drink(drink(drink_role="signature", drink_name="Brown Sugar"), source="csv", csv_path=p)
    c = FakeClient()
    assert bi.sync_csv_to_supabase(csv_path=p, client=c) == {"uploaded": 2, "already_there": 0}
    assert all(r["source"] == "csv_sync" for r in c.db)
    assert bi.load_drinks(source="csv", csv_path=p)["synced_at"].notna().all()
    assert bi.sync_csv_to_supabase(csv_path=p, client=c) == {"uploaded": 0, "already_there": 0}


# --- 4. one shop key everywhere ------------------------------------------------------
def test_leaderboard_merges_city_whitespace_from_non_python_writers(tmp_path):
    p = tmp_path / "log.csv"
    bi.add_drink(drink(city="Irvine", state="CA", metro="SoCal", shoot_date="2026-12-01"), source="csv", csv_path=p)
    df = bi.load_drinks(source="csv", csv_path=p)
    raw = df.iloc[0].to_dict(); raw.update(city="Irvine ", shoot_date="2026-12-20")   # e.g. typed in dashboard
    df = pd.concat([df, pd.DataFrame([raw])], ignore_index=True)
    assert len(bi.leaderboard(df)) == 1


def test_render_uses_the_same_shop_key():
    assert render._key is bi.shop_key


# --- 5. rounding parity + CSV formula escaping ----------------------------------------
def test_price_per_oz_rounds_half_up_like_postgres():
    assert bi.validate(drink(price_usd=5.00, size_oz=16))["price_per_oz"] == 0.313


def test_csv_formula_text_is_escaped_on_disk_and_restored_on_load(tmp_path):
    p = tmp_path / "log.csv"
    bad = '=HYPERLINK("http://x","click")'
    bi.add_drink(drink(notes=bad, verdict_line="-5 for the wait"), source="csv", csv_path=p)
    assert "'=HYPERLINK" in p.read_text()
    row = bi.load_drinks(source="csv", csv_path=p).iloc[0]
    assert row["notes"] == bad and row["verdict_line"] == "-5 for the wait"


def test_render_episode_hints_at_sync_when_missing(tmp_path):
    p = tmp_path / "log.csv"
    bi.add_drink(drink(episode_no=9, drink_role="signature"), source="csv", csv_path=p)
    with pytest.raises(ValueError, match="sync_csv_to_supabase"):
        render.render_episode(9, source="csv", csv_path=p, out_root=tmp_path)
