from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import sqlite3
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

HERE = Path(__file__).resolve().parent


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = load("sh_audit_core", "audit_core__sh-25d88863-37eb007b9ab44b8d.py")
capture = load("sh_readonly_capture", "readonly_capture__sh-25d88863-3d00f41bcf46cb12.py")


def make_db(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
      strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units REAL, decision TEXT, decision_reason TEXT, created_at REAL);
    CREATE TABLE validation_gates (signal_id INTEGER, gate_name TEXT, passed INTEGER, value TEXT, detail TEXT);
    CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,
      kalshi_order_id TEXT, ticker TEXT, side TEXT, contracts REAL, price_usd REAL, units REAL,
      strategy_id TEXT, category TEXT, league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT,
      placed_at REAL, pnl_usd REAL, outcome TEXT);
    CREATE TABLE markets (ticker TEXT PRIMARY KEY, title TEXT, category TEXT, league TEXT,
      series_ticker TEXT, market_kind TEXT, yes_bid REAL, yes_ask REAL, yes_mid REAL,
      last_price REAL, open_interest REAL, close_time TEXT, source TEXT, retrieved_at REAL);
    CREATE TABLE games (game_id TEXT PRIMARY KEY, status TEXT, source TEXT, verified INTEGER);
    CREATE TABLE ledger (seq INTEGER PRIMARY KEY, ts REAL, kind TEXT, payload TEXT, prev_hash TEXT, entry_hash TEXT);
    CREATE TABLE preregistrations (strategy_id TEXT, frozen_at REAL, payload TEXT, payload_sha256 TEXT);
    CREATE TABLE ingestions (id INTEGER, notes TEXT);
    CREATE TABLE limitations_log (id INTEGER, area TEXT, issue TEXT, impact TEXT, workaround TEXT, status TEXT);
    CREATE TABLE weather_revisions (id INTEGER, ticker TEXT, ts REAL, forecast_value REAL, source TEXT);
    CREATE TABLE weather_actuals (id INTEGER, ticker TEXT, ts REAL, actual_value REAL, source TEXT);
    CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, seconds_to_close REAL,
      yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
    CREATE TABLE price_moves (id INTEGER, ticker TEXT, ts REAL, from_price REAL, to_price REAL,
      news_urls TEXT, news_status TEXT);
    CREATE TABLE team_stats (league TEXT, team TEXT, games_played INTEGER, points_for REAL,
      points_against REAL, source TEXT, retrieved_at REAL, payload_sha256 TEXT);
    """)
    return conn


def add_signal(conn, sid: int, decision: str, passed: int, hard_ok: bool = True) -> None:
    conn.execute("INSERT INTO signals VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 (sid, 1.0, "g1", f"T{sid}", "S1", "yes", .6, .5, .5, .1, 1.0, decision, "test", 1.0))
    names = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "SAMPLE_MC", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS", "EVENT_INTEGRITY", "INJURY_RISK"]
    for i, name in enumerate(names):
        ok = i < passed
        if name == "PROVENANCE":
            ok = hard_ok
        if name == "RISK_LIMITS":
            ok = hard_ok
        conn.execute("INSERT INTO validation_gates VALUES (?,?,?,?,?)", (sid, name, int(ok), str(ok), "test"))


def test_gate_recompute_requires_threshold_and_both_hard_gates(tmp_path):
    db = tmp_path / "audit.db"
    conn = make_db(db)
    add_signal(conn, 1, "BET", 8, hard_ok=True)
    add_signal(conn, 2, "BET", 9, hard_ok=False)
    add_signal(conn, 3, "REJECT", 9, hard_ok=True)
    conn.commit()
    conn.close()
    result = audit.audit_database(db, now=100, include_price_ticks=False)
    by_id = {s["id"]: s for s in result["signals"]}
    assert by_id[1]["gate_eligible"] is True
    assert by_id[1]["decision_mismatch"] is False
    assert by_id[2]["gate_eligible"] is False
    assert by_id[2]["decision_mismatch"] is True
    assert by_id[3]["gate_eligible"] is True
    assert by_id[3]["decision_mismatch"] is True


def test_ledger_hash_chain_detects_tampering(tmp_path):
    db = tmp_path / "ledger.db"
    conn = make_db(db)
    previous = audit.GENESIS
    for seq, kind in enumerate(("pick", "demo_order"), 1):
        ts = 100.0 + seq
        payload = json.dumps({"seq": seq}, sort_keys=True)
        entry_hash = hashlib.sha256(f"{previous}|{ts:.6f}|{kind}|{payload}".encode()).hexdigest()
        conn.execute("INSERT INTO ledger VALUES (?,?,?,?,?,?)", (seq, ts, kind, payload, previous, entry_hash))
        previous = entry_hash
    conn.commit()
    conn.close()
    assert audit.verify_ledger(audit.connect_ro(db))["ok"] is True
    writable = sqlite3.connect(db)
    writable.execute("UPDATE ledger SET payload='tampered' WHERE seq=2")
    writable.commit()
    writable.close()
    assert audit.verify_ledger(audit.connect_ro(db))["ok"] is False


def test_source_database_is_read_only_and_unchanged(tmp_path):
    db = tmp_path / "readonly.db"
    conn = make_db(db)
    conn.execute("INSERT INTO signals VALUES (1,1,'g','T','S','yes',.5,.5,.5,.1,1,'REJECT','x',1)")
    conn.commit()
    conn.close()
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    result = audit.audit_database(db, now=100, include_price_ticks=False)
    assert result["database_read_only"] is True
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before
    ro = audit.connect_ro(db)
    with pytest.raises(sqlite3.OperationalError):
        ro.execute("INSERT INTO signals(id) VALUES (99)")
    ro.close()


def test_price_jump_ignores_zero_and_one_sided_book_artifacts(tmp_path):
    db = tmp_path / "prices.db"
    conn = make_db(db)
    ticks = [
        (1, "T", 100, 10, 0, 0, 0, 0, "seed"),
        (2, "T", 101, 9, .4, .5, .45, .45, "demo"),
        (3, "T", 102, 8, .45, .55, .50, .50, "demo"),
        (4, "T", 103, 7, 0, .8, None, .8, "demo"),
        (5, "T", 104, 6, .5, .6, .55, .55, "demo"),
    ]
    conn.executemany("INSERT INTO price_ticks VALUES (?,?,?,?,?,?,?,?,?)", ticks)
    conn.execute("INSERT INTO price_moves VALUES (1,'T',102,0,.5,'https://example.invalid/news','ok')")
    conn.commit()
    conn.close()
    result = audit.audit_database(db, now=100, include_price_ticks=True)
    jumps = result["price_time"]["jumps"]
    # The 0 -> .5 stored move is flagged as an artifact, not accepted as a
    # valid-book market jump. Valid .45 -> .50 is a separate observation.
    assert all(j["from_price_usd"] > 0 for j in jumps)
    assert result["price_time"]["existing_moves_from_zero"] == 1


def test_api_reconciliation_does_not_infer_settlement_from_local_status(tmp_path):
    db = tmp_path / "reconcile.db"
    conn = make_db(db)
    add_signal(conn, 1, "BET", 8, hard_ok=True)
    conn.execute("INSERT INTO games VALUES ('g1','final','SEED_SYNTHETIC',0)")
    conn.execute("INSERT INTO markets VALUES ('T1','title','NBA','NBA','KXNBAGAME','moneyline',.4,.5,.45,.45,100,'2020-01-01T00:00:00Z','kalshi_demo',1)")
    conn.execute("INSERT INTO trades VALUES (1,1,'client-1','api-1','T1','yes',1,.5,1,'S','NBA','NBA','resting','entry','exit',1,NULL,NULL)")
    conn.commit()
    conn.close()
    snapshot = {
        "authenticated": True,
        "orders": [{"order_id": "api-1", "client_order_id": "client-1", "ticker": "T1", "status": "executed", "fill_count_fp": "1.00"}],
        "markets": [{"ticker": "T1", "status": "closed", "result": None, "close_time": "2020-01-01T00:00:00Z"}],
    }
    result = audit.audit_database(db, live_snapshot=snapshot, now=100, include_price_ticks=False)
    trade = result["trades"][0]
    assert trade["api_fill_verified"] is True
    assert trade["api_status_mismatch"]
    assert trade["resolution"]["state"] != "api_finalized"
    assert result["portfolio"]["local_realized_pnl_usd"] is None


def test_demo_url_and_mutation_path_are_refused():
    for url in (
        "https://api.kalshi.com/trade-api/v2",
        "https://external-api.demo.kalshi.co.evil.invalid/trade-api/v2",
        "http://external-api.demo.kalshi.co/trade-api/v2",
        "https://external-api.demo.kalshi.co/trade-api/v2?x=1",
    ):
        with pytest.raises(capture.CaptureError):
            capture.validate_base_url(url)
    with pytest.raises(capture.CaptureError):
        capture.validate_get_path(capture.READ_BASE, "/portfolio/events/orders")
    with pytest.raises(capture.CaptureError):
        capture.validate_get_path(capture.READ_BASE, "/portfolio/orders?status=resting#fragment")


def test_signature_uses_full_api_path_and_snapshot_has_no_credentials():
    private = ed25519.Ed25519PrivateKey.generate()
    pem = private.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    public = private.public_key()
    seen = {}

    def transport(method, url, headers, body):
        seen.update({"method": method, "url": url, "headers": headers, "body": body})
        return 200, {"balance": {"balance": 100}, "updated_ts": 123}

    client = capture.ReadOnlyDemoClient(base_url=capture.READ_BASE, key_id="offline-test-key", private_key=pem, transport=transport)
    client.get("/portfolio/balance", signed=True)
    assert seen["method"] == "GET"
    assert seen["body"] is None
    signature = base64.b64decode(seen["headers"]["KALSHI-ACCESS-SIGNATURE"])
    timestamp = seen["headers"]["KALSHI-ACCESS-TIMESTAMP"]
    public.verify(signature, f"{timestamp}GET/trade-api/v2/portfolio/balance".encode())
    assert "offline-test-key" not in json.dumps(client.requests)
    assert client.requests[0]["response_sha256"]


def test_unique_names_are_windows_safe_and_content_sensitive():
    first = audit.unique_name("A/B.md", "md", b"one")
    second = audit.unique_name("A/B.md", "md", b"two")
    assert first != second
    assert "/" not in first and "\\" not in first
    assert first.endswith(".md")
    assert capture.unique_snapshot_name() == "read_only_demo_snapshot__sh-25d88863-781bff3a1144dad2.json"


def test_duplicate_client_order_ids_are_flagged(tmp_path):
    db = tmp_path / "duplicates.db"
    conn = make_db(db)
    add_signal(conn, 1, "BET", 8, hard_ok=True)
    add_signal(conn, 2, "REJECT", 8, hard_ok=True)
    for sid in (1, 2):
        conn.execute("INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (sid, sid, "duplicate-client", f"api-{sid}", f"T{sid}", "yes", 1, .5, 1,
                      "S", "NBA", "NBA", "resting", "entry", None, 1, None, None))
    conn.commit()
    conn.close()
    result = audit.audit_database(db, now=100, include_price_ticks=False)
    finding = next(f for f in result["findings"] if f["code"] == "duplicate_client_order_id")
    assert finding["count"] == 1
    assert finding["ids"] == ["duplicate-client"]


def test_fullgame_and_player_prop_classification_is_not_guessed(tmp_path):
    db = tmp_path / "inventory.db"
    conn = make_db(db)
    def market_row(ticker, series):
        return (ticker, "title", "NBA", "NBA", series, "moneyline", .4, .5, .45, .45, 100,
                "2030-01-01T00:00:00Z", "kalshi_demo", 1)
    conn.execute("INSERT INTO markets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", market_row("KXNBAGAME-1", "KXNBAGAME"))
    conn.execute("INSERT INTO markets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", market_row("KXNBATOTALPRECISE-1", "KXNBATOTALPRECISE"))
    conn.execute("INSERT INTO markets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", market_row("KXNBAPTS-1", "KXNBAPTS"))
    conn.commit()
    conn.close()
    result = audit._market_inventory(audit.connect_ro(db), now=100)
    assert [m["ticker"] for m in result["upcoming_sports"]] == ["KXNBAGAME-1"]
    assert [m["ticker"] for m in result["player_props"]] == ["KXNBAPTS-1"]


def test_weather_lookback_captures_revision_response(tmp_path):
    db = tmp_path / "weather.db"
    conn = make_db(db)
    conn.execute("INSERT INTO weather_revisions VALUES (1,'W',1000,50,'SEED_SYNTHETIC')")
    conn.execute("INSERT INTO weather_revisions VALUES (2,'W',1100,60,'SEED_SYNTHETIC')")
    for row in ((1, "W", 700, 100, .4, .4, .4, .4, "SEED_SYNTHETIC"),
                (2, "W", 1050, 100, .45, .55, .50, .50, "SEED_SYNTHETIC"),
                (3, "W", 1150, 100, .50, .60, .55, .55, "SEED_SYNTHETIC")):
        conn.execute("INSERT INTO price_ticks VALUES (?,?,?,?,?,?,?,?,?)", row)
    conn.commit()
    conn.close()
    result = audit._weather_analysis(audit.connect_ro(db))
    assert result["event_count"] == 1
    assert result["events"][0]["d_forecast"] == 10
    assert result["events"][0]["d_price_usd"] == pytest.approx(.15)
    assert result["lookback_s"] == 300


def test_manifest_hashes_and_windows_safe_names(tmp_path):
    db = tmp_path / "manifest.db"
    conn = make_db(db)
    conn.execute("INSERT INTO signals VALUES (1,1,'g','T','S','yes',.5,.5,.5,.1,0,'REJECT','x',1)")
    conn.commit()
    conn.close()
    result = audit.audit_database(db, now=100, include_price_ticks=False)
    out = tmp_path / "out"
    written = audit.write_outputs(result, out)
    manifest = json.loads(Path(written["manifest"]).read_text())
    assert manifest["artifacts"]
    for record in manifest["artifacts"]:
        path = Path(record["path"])
        assert path.exists()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
        assert Path(record["name"]).name == record["name"]
        assert "/" not in record["name"] and "\\" not in record["name"]
    report = Path(written["artifacts"]["TRADE_ANALYSIS_STRATEGY_RESEARCH.md"]["path"]).read_text()
    assert "Evidence boundary" in report
    assert "Flagged" in Path(written["artifacts"]["LIMITATIONS_AND_FLAGGED_FOR_REVIEW.md"]["path"]).read_text()


def test_stable_correlation_and_snapshot_sanitization(tmp_path):
    db = tmp_path / "correlation.db"
    conn = make_db(db)
    for row in ((1, "CONST", 100, 10, .4, .5, .45, .45, "demo"),
                (2, "CONST", 200, 10, .4, .5, .45, .45, "demo"),
                (3, "CONST", 300, 10, .4, .5, .45, .45, "demo"),
                (4, "LINEAR", 100, 10, .1, .2, .15, .15, "demo"),
                (5, "LINEAR", 200, 10, .2, .3, .25, .25, "demo"),
                (6, "LINEAR", 300, 10, .3, .4, .35, .35, "demo")):
        conn.execute("INSERT INTO price_ticks VALUES (?,?,?,?,?,?,?,?,?)", row)
    conn.commit()
    conn.close()
    result = audit._price_time_analysis(audit.connect_ro(db), now=100)
    by_ticker = {s["ticker"]: s for s in result["series"]}
    assert by_ticker["CONST"]["time_price_correlation"] is None
    assert by_ticker["LINEAR"]["time_price_correlation"] == pytest.approx(1.0)
    clean = audit.sanitize_evidence({"key_id": "secret", "nested": {"private_key": "secret"}, "orders": [{"ticker": "T"}]})
    assert clean == {"nested": {}, "orders": [{"ticker": "T"}]}


def test_missing_credentials_make_no_signed_request():
    called = []
    def transport(*args):
        called.append(args)
        raise AssertionError("network/transport must not be called")
    snapshot = capture.collect_snapshot(
        key_id=None, private_key=None, transport=transport,
        max_market_pages=0, include_sports_series=False,
    )
    assert snapshot["authenticated"] is False
    assert snapshot["requests"] == []
    assert called == []
    assert "not configured" in snapshot["auth_check"]["error"]
