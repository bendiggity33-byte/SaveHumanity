"""Offline regression tests for the isolated arena/3ab10323 research pack."""
from __future__ import annotations

import base64
import hashlib
import json
import re
import sqlite3
from pathlib import Path

import pytest

from . import audit_cli__sh_3ab10323_b7c800f34d3ca443 as audit
from . import auth_check__sh_3ab10323_a514db00eb024e34 as auth
from . import backtest__sh_3ab10323_473a5263b82a5034 as backtest
from . import portfolio__sh_3ab10323_91258f37d38cca01 as portfolio
from . import provenance__sh_3ab10323_0b60f2715b7a55e5 as provenance
from . import research_engine__sh_3ab10323_3e98617b33e49c53 as engine


def test_source_url_fail_closed_and_official_tier_host() -> None:
    with pytest.raises(provenance.ProvenanceError):
        provenance.validate_source_url("http://stats.nba.com/scoreboard")
    with pytest.raises(provenance.ProvenanceError):
        provenance.validate_source_url("https://stats.nba.com.evil.invalid/scoreboard",
                                       allowed_hosts=provenance.OFFICIAL_HOSTS)
    with pytest.raises(provenance.ProvenanceError):
        provenance.validate_source_url("https://stats.nba.com/scoreboard?api_key=secret")
    record = provenance.SourceRecord.from_payload(
        source="NBA official", source_url="https://stats.nba.com/stats/scoreboardv2",
        payload=b'{"events":[]}', tier=provenance.TIER_A,
        retrieved_at="2026-12-28T00:00:00Z",
    )
    assert record.official
    assert record.verify(b'{"events":[]}', now="2026-12-28T01:00:00Z")["ok"]
    with pytest.raises(provenance.ProvenanceError):
        record.verify(b'{"events":[1]}')
    with pytest.raises(provenance.ProvenanceError):
        provenance.SourceRecord.from_payload(
            source="spoof", source_url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
            payload=b"{}", tier=provenance.TIER_A,
        )


def _espn_payload(*, consistent: bool = True) -> dict:
    home_lines = [25, 25, 25, 25] if consistent else [25, 25, 25, 24]
    return {"events": [{
        "id": "123", "date": "2026-12-28T19:00Z",
        "competitions": [{
            "status": {"type": {"name": "STATUS_FINAL", "completed": True}},
            "competitors": [
                {"homeAway": "home", "team": {"displayName": "Home", "abbreviation": "HOM"},
                 "score": "100", "linescores": [{"value": x} for x in home_lines]},
                {"homeAway": "away", "team": {"displayName": "Away", "abbreviation": "AWY"},
                 "score": "90", "linescores": [{"value": x} for x in [20, 20, 25, 25]]},
            ],
        }],
    }]}


def test_tier_b_scoreboard_is_not_settlement_verified() -> None:
    payload = json.dumps(_espn_payload()).encode()
    source = provenance.SourceRecord.from_payload(
        source="ESPN Tier B", source_url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard",
        payload=payload, tier=provenance.TIER_B,
    )
    row = provenance.parse_espn_scoreboard(json.loads(payload), league="NBA", source=source)[0]
    assert row["quarter_consistent"]
    assert row["completed"]
    assert not row["verified_final"]
    assert not provenance.require_official_final(row)
    # Inconsistent scoring fails even if a provider says final.
    bad = provenance.parse_espn_scoreboard(_espn_payload(consistent=False), league="NBA", source=source)[0]
    assert not bad["quarter_consistent"]
    assert not bad["verified_final"]
    assert provenance.parse_espn_scoreboard(
        {"events": [{"id": "bad", "competitions": "not-a-list"}]},
        league="NBA", source=source,
    ) == []


def test_official_final_requires_complete_consistent_scores() -> None:
    payload = json.dumps(_espn_payload()).encode()
    source = provenance.SourceRecord.from_payload(
        source="NBA official", source_url="https://stats.nba.com/stats/scoreboardv2",
        payload=payload, tier=provenance.TIER_A,
    )
    row = provenance.parse_espn_scoreboard(json.loads(payload), league="NBA", source=source)[0]
    assert row["verified_final"]
    assert provenance.require_official_final(row, source=source)
    row["home_score"] = 101
    assert not provenance.require_official_final(row, source=source)
    row["home_score"] = 100
    row["payload_verified"] = False
    assert not provenance.require_official_final(row, source=source)


def test_jump_events_use_seconds_threshold_and_unverified_news() -> None:
    samples = [
        {"time_seconds": 100, "price": 0.50, "news_urls": ["https://news.example/a"]},
        {"time_seconds": 101, "price": 0.61},
        {"time_seconds": "102000ms", "price": 0.40},
        {"time_seconds": "bad", "price": 0.99},
    ]
    # The explicit ms suffix is converted to 102 seconds.
    events = engine.jump_events(samples, minimum_jump=0.10)
    assert len(events) == 2
    assert events[0]["jump_usd"] == pytest.approx(0.11)
    assert events[1]["jump_usd"] == pytest.approx(-0.21)
    assert events[0]["news_links"] == ["https://news.example/a"]
    assert all(e["news_verified"] is False and e["review_required"] for e in events)
    assert engine.time_to_seconds("102000ms") == pytest.approx(102)
    assert engine.time_to_seconds(100_000_000_000) == pytest.approx(100_000_000)


def test_player_prop_line_and_settlement_semantics() -> None:
    assert engine.legal_prop("yes", 20.5) == "over 20.5"
    assert engine.legal_prop("no", 20.5) == "under 20.5"
    with pytest.raises(engine.ResearchError):
        engine.legal_prop("yes", 20)
    assert engine.settle_player_prop(25, 20.5, "yes") == "won"
    assert engine.settle_player_prop(25, 20.5, "no") == "lost"
    assert engine.settle_player_prop(20.5, 20.5, "over") == "push"
    assert engine.settle_player_prop(19, 20.5, "under") == "won"


def test_rho_adjustment_and_independent_product() -> None:
    legs = [{"mean": 20, "line": 20.5, "std": 5}, {"mean": 20, "line": 20.5, "std": 5}]
    independent = engine.rho_adjust_probability(legs, rho=0)
    assert independent["naive_probability"] == pytest.approx(
        independent["legs"][0] * independent["legs"][1]
    )
    assert independent["rho_adjusted_probability"] == independent["naive_probability"]
    adjusted = engine.rho_adjust_probability(legs, rho=0.5)
    assert adjusted["rho_adjusted_probability"] > adjusted["naive_probability"]
    assert 0 < adjusted["rho_adjusted_probability"] < 1
    with pytest.raises(engine.ResearchError):
        engine.rho_adjust_probability(legs, rho=1)
    mixed = [dict(legs[0], direction="over"), dict(legs[1], direction="under")]
    mixed_result = engine.rho_adjust_probability(mixed, rho=.5)
    assert mixed_result["rho_adjusted_probability"] < mixed_result["naive_probability"]


def test_simulation_is_deterministic_and_explicitly_synthetic() -> None:
    kwargs = dict(home_mean=110, away_mean=105, n=500, seed=42, quarters=4)
    first = engine.simulate_game(**kwargs)
    second = engine.simulate_game(**kwargs)
    assert first == second
    assert first["synthetic"] is True
    assert first["source_tier"] == provenance.TIER_SYNTHETIC
    assert first["home_win_probability"] + first["away_win_probability"] + first["tie_probability"] == pytest.approx(1)
    assert first["expected_home_score"] > 0


def _gate_kwargs(**overrides):
    values = dict(official=True, status_known=True, line_valid=True,
                  model_probability=0.60, market_probability=0.50,
                  estimated_edge=0.05, model_margin=0.10, sample_size=100,
                  out_of_sample=True, max_correlation=0.10, duplicate_resolved=True)
    values.update(overrides)
    return values


def test_ten_gates_threshold_hard_gates_and_one_unit_sizing() -> None:
    accepted = engine.evaluate_gates(**_gate_kwargs())
    assert accepted["accepted"] is True
    assert accepted["gate_passes"] == 10
    assert accepted["gate_pass_rate"] == 1.0
    assert accepted["confidence_units"] == 1.0
    # Eight passes is 80%, strictly above 75%, and no hard gate failed.
    eight = engine.evaluate_gates(**_gate_kwargs(estimated_edge=0.005, sample_size=10))
    assert eight["gate_passes"] == 8
    assert eight["accepted"] is True
    # Seven passes is below the threshold.
    seven = engine.evaluate_gates(**_gate_kwargs(estimated_edge=0.005, sample_size=10,
                                                 out_of_sample=False))
    assert seven["gate_passes"] == 7
    assert seven["accepted"] is False
    # A hard provenance failure rejects even with nine other passes.
    hard = engine.evaluate_gates(**_gate_kwargs(official=False))
    assert hard["gate_passes"] == 9
    assert hard["accepted"] is False
    assert hard["hard_gate_failures"][0]["gate"] == "source_official"


def test_preregistration_hash_and_dataset_guard() -> None:
    kwargs = dict(strategy_id="DEMO-TEST", hypothesis="test hypothesis",
                  dataset_sha256=hashlib.sha256(b"dataset").hexdigest(),
                  train_range={"start": 1, "end": 2}, test_range={"start": 3, "end": 4},
                  created_at="2026-12-28T00:00:00Z")
    first = engine.preregister_strategy(**kwargs)
    second = engine.preregister_strategy(**kwargs)
    assert first == second
    assert first["frozen"] and first["tamper_evident"]
    assert len(first["preregistration_sha256"]) == 64
    with pytest.raises(engine.ResearchError):
        engine.preregister_strategy(**{**kwargs, "dataset_sha256": "0" * 64})


def test_correlation_handles_constant_and_insufficient_data() -> None:
    assert engine.correlation([1, 2, 3], [2, 4, 6]) == pytest.approx(1)
    assert engine.correlation([1, 1], [2, 3]) is None
    assert engine.correlation([1], [2]) is None


def _make_audit_db(path: Path) -> None:
    conn = sqlite3.connect(path)
    conn.executescript("""
    CREATE TABLE signals (id INTEGER PRIMARY KEY, ts REAL, game_id TEXT, ticker TEXT,
      strategy_id TEXT, side TEXT, model_prob REAL, market_prob REAL, price_usd REAL,
      ev_per_contract REAL, units INTEGER, decision TEXT, decision_reason TEXT, created_at REAL);
    CREATE TABLE validation_gates (id INTEGER PRIMARY KEY, signal_id INTEGER, gate_name TEXT,
      passed INTEGER, value TEXT, detail TEXT);
    CREATE TABLE games (game_id TEXT PRIMARY KEY, league TEXT, date TEXT, status TEXT,
      verified INTEGER, home_team TEXT, away_team TEXT, home_score INTEGER, away_score INTEGER,
      source TEXT, retrieved_at REAL);
    CREATE TABLE markets (ticker TEXT PRIMARY KEY, game_id TEXT, market_kind TEXT,
      side_team TEXT, line REAL, source TEXT, category TEXT, league TEXT,
      yes_bid REAL, yes_ask REAL, yes_mid REAL, volume INTEGER, open_interest INTEGER);
    CREATE TABLE trades (id INTEGER PRIMARY KEY, signal_id INTEGER, client_order_id TEXT,
      ticker TEXT, side TEXT, contracts INTEGER, price_usd REAL, units REAL, strategy_id TEXT,
      category TEXT, league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT,
      placed_at REAL, settled_at REAL, outcome TEXT, pnl_usd REAL, kalshi_order_id TEXT, source TEXT);
    CREATE TABLE settlements (id INTEGER PRIMARY KEY, trade_id INTEGER, game_id TEXT,
      settled_at REAL, verified_source TEXT, outcome TEXT, pnl_usd REAL);
    CREATE TABLE price_ticks (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, yes_bid REAL,
      yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT);
    CREATE TABLE price_moves (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL, from_price REAL,
      to_price REAL, move_usd REAL, news_urls TEXT, news_status TEXT, notes TEXT);
    CREATE TABLE weather_revisions (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      forecast_value REAL, source TEXT, payload_sha256 TEXT);
    CREATE TABLE weather_actuals (id INTEGER PRIMARY KEY, ticker TEXT, ts REAL,
      actual_value REAL, source TEXT);
    CREATE TABLE weather_events (id INTEGER PRIMARY KEY, ticker TEXT, station TEXT,
      event_date TEXT, threshold_value REAL, threshold_unit TEXT, source TEXT);
    CREATE TABLE ledger (seq INTEGER PRIMARY KEY, ts REAL, kind TEXT, payload TEXT,
      prev_hash TEXT, entry_hash TEXT);
    CREATE TABLE preregistrations (strategy_id TEXT PRIMARY KEY, frozen_at REAL,
      payload TEXT, payload_sha256 TEXT);
    CREATE TABLE limitations_log (id INTEGER PRIMARY KEY, ts REAL, area TEXT, issue TEXT,
      impact TEXT, workaround TEXT, status TEXT);
    CREATE TABLE portfolio_snapshots (id INTEGER PRIMARY KEY, ts REAL, bankroll_usd REAL,
      open_exposure_usd REAL, note TEXT);
    """)
    conn.execute("INSERT INTO signals VALUES (1,100,'G1','T1','STRAT','yes',.6,.5,.5,.1,1,'BET','entry accepted for test',100)")
    conn.execute("INSERT INTO validation_gates VALUES (1,1,'PROVENANCE',0,'False','synthetic')")
    conn.execute("INSERT INTO games VALUES ('G1','NBA','2026-12-28','scheduled',0,'Home','Away',NULL,NULL,'SEED_SYNTHETIC',100)")
    conn.execute("INSERT INTO markets VALUES ('T1','G1','moneyline',NULL,NULL,'SEED_SYNTHETIC','NBA','NBA',.4,.6,.5,10,2)")
    conn.execute("INSERT INTO trades VALUES (1,1,'COID-1','T1','yes',2,.5,1,'STRAT','NBA','NBA','closed','entry reason','exit reason',100,101,NULL,-1,'ORDER-1','kalshi_demo')")
    conn.executemany("INSERT INTO price_ticks VALUES (?,?,?,?,?,?,?,?)", [
        (1, 'T1', 100, .4, .6, .5, .5, 'kalshi_demo'),
        (2, 'T1', 101, .5, .7, .6, .61, 'kalshi_demo'),
        (3, 'T1', 102, .3, .5, .4, .4, 'kalshi_demo'),
    ])
    conn.execute("INSERT INTO price_moves VALUES (1,'T1',101,.5,.61,.11,'https://news.example/story','STORED','test')")
    conn.execute("INSERT INTO weather_revisions VALUES (1,'W1',100,60,'SEED_SYNTHETIC',NULL)")
    payload = json.dumps({"account": "Kalshi DEMO only", "staking": "one standardized unit"}, sort_keys=True)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    conn.execute("INSERT INTO preregistrations VALUES ('STRAT',100,?,?)", (payload, digest))
    previous = audit.GENESIS
    for seq, kind in enumerate(("preregistration", "pick"), 1):
        ts = 100 + seq
        body = json.dumps({"seq": seq}, sort_keys=True)
        entry_hash = audit._ledger_entry_hash(previous, ts, kind, body)
        conn.execute("INSERT INTO ledger VALUES (?,?,?,?,?,?)", (seq, ts, kind, body, previous, entry_hash))
        previous = entry_hash
    conn.commit()
    conn.close()


def test_readonly_audit_reports_reasons_jumps_and_no_verified_pnl(tmp_path: Path) -> None:
    db = tmp_path / "audit.db"
    _make_audit_db(db)
    before = audit.file_sha256(db)
    conn = audit.open_readonly(db)
    with pytest.raises(sqlite3.OperationalError):
        conn.execute("INSERT INTO signals VALUES (2,100,'G','T','S','yes',.5,.5,.5,0,0,'REJECT','x',100)")
    report = audit.build_report(conn, db_path=db, generated_at="2026-12-28T00:00:00Z")
    conn.close()
    assert audit.file_sha256(db) == before
    assert report["ledger"]["ok"] is True
    assert report["trades"][0]["verified_pnl_usd"] is None
    assert report["trades"][0]["stored_pnl_usd"] == -1
    assert "NO_OFFICIAL_VERIFIED_FINAL" in report["trades"][0]["review_flags"]
    assert report["signals"][0]["decision_reason"] == "entry accepted for test"
    assert len(report["price_time"]["jumps"]) == 2
    assert report["price_time"]["jumps"][0]["news_verified"] is False
    assert report["weather"]["actual_count"] == 0
    markdown = audit.render_markdown(report)
    assert "entry reason" in markdown and "exit reason" in markdown
    assert "entry accepted for test" in markdown
    artifacts = audit.write_artifacts(report, tmp_path / "out")
    for key in ("json", "markdown", "index"):
        assert Path(artifacts[key]).is_file()
        assert re.fullmatch(r"[A-Za-z0-9_.-]+", Path(artifacts[key]).name)
    index = Path(artifacts["index"]).read_text()
    assert Path(artifacts["json"]).name in index
    assert Path(artifacts["markdown"]).name in index


def test_audit_handles_absent_optional_tables(tmp_path: Path) -> None:
    db = tmp_path / "empty.db"
    sqlite3.connect(db).close()
    conn = audit.open_readonly(db)
    report = audit.build_report(conn, db_path=db, generated_at="2026-12-28T00:00:00Z")
    conn.close()
    assert report["signals"] == []
    assert report["trades"] == []
    assert report["ledger"]["ok"] is False
    assert "entry accepted" not in audit.render_markdown(report)


def test_audit_final_requires_payload_verification_marker() -> None:
    game = {
        "status": "final", "verified": 1, "source_url": "https://stats.nba.com/stats/scoreboardv2",
        "payload_sha256": "a" * 64, "home_score": 100, "away_score": 90,
        "q1_home": 25, "q2_home": 25, "q3_home": 25, "q4_home": 25,
        "q1_away": 20, "q2_away": 20, "q3_away": 25, "q4_away": 25,
    }
    assert audit.official_final_evidence(game) is False
    game["payload_verified"] = True
    assert audit.official_final_evidence(game) is True


def test_readonly_demo_auth_signs_only_get_and_sanitizes_payload(tmp_path: Path) -> None:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519

    private_key = ed25519.Ed25519PrivateKey.generate()
    pem = private_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode()
    calls = []

    def transport(method, url, headers, body):
        calls.append((method, url, headers, body))
        message = f"{headers['KALSHI-ACCESS-TIMESTAMP']}GET/trade-api/v2/portfolio/balance".encode()
        private_key.public_key().verify(base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"]), message)
        return 200, {"balance": 123456, "updated_ts": 123, "private_note": "must not be copied"}

    client = auth.ReadOnlyDemoAuth(
        key_id="demo-key-id", private_key_pem=pem, timestamp_ms=123456,
        transport=transport,
    )
    result = client.auth_check()
    assert result["authenticated"] is True
    assert result["mode"] == "KALSHI_DEMO"
    assert result["orders_attempted"] == 0
    assert result["balance"] == {"balance": 123456, "updated_ts": 123}
    assert "private_note" not in json.dumps(result)
    assert len(calls) == 1 and calls[0][0] == "GET" and calls[0][3] is None
    assert calls[0][1] == "https://external-api.demo.kalshi.co/trade-api/v2/portfolio/balance"


def test_auth_fail_closed_for_missing_credentials_and_lookalike_url(tmp_path: Path) -> None:
    with pytest.raises(auth.AuthError):
        auth.ReadOnlyDemoAuth(key_id="", private_key_pem="")
    with pytest.raises(auth.AuthError):
        auth.ReadOnlyDemoAuth(
            key_id="x", private_key_pem="not-a-key",
            base_url="https://demo-api.kalshi.co.evil.invalid/trade-api/v2",
        )
    output = tmp_path / "auth.json"
    import os
    old_key, old_private = os.environ.get("KALSHI_KEY_ID"), os.environ.get("KALSHI_PRIVATE_KEY")
    os.environ.pop("KALSHI_KEY_ID", None)
    os.environ.pop("KALSHI_PRIVATE_KEY", None)
    try:
        assert auth.main(["--output", str(output), "--require-auth"]) == 2
    finally:
        if old_key is not None:
            os.environ["KALSHI_KEY_ID"] = old_key
        if old_private is not None:
            os.environ["KALSHI_PRIVATE_KEY"] = old_private
    result = json.loads(output.read_text())
    assert result["authenticated"] is False
    assert result["orders_attempted"] == 0
    assert "KALSHI_PRIVATE_KEY" not in result["error"] or "required" in result["error"]


def _backtest_records() -> list[dict]:
    records = []
    for index in range(1, 41):
        records.append({
            "event_id": f"E{index}", "time_seconds": index,
            "mean": 22, "line": 20.5, "std": 5, "side": "over",
            "market_probability": .5, "actual": 25, "verified_actual": True,
            "official": True, "status_known": True, "line_valid": True,
            "correlation": .1, "duplicate_resolved": True,
        })
    return records


def test_temporal_backtest_is_frozen_and_never_executes() -> None:
    records = _backtest_records()
    split = backtest.temporal_split(records, 20)
    assert split["train_count"] == 19 and split["test_count"] == 21
    assert split["overlap"] is False
    result = backtest.backtest_strategy(
        records, train_end=20, strategy_id="DEMO-BACKTEST",
        preregistration_sha256=hashlib.sha256(b"frozen-test").hexdigest(),
    )
    assert result["frozen"] is True
    assert result["summary"]["test"]["settled_verified"] > 0
    assert all(event["executed"] is False for event in result["events"])
    assert all(event["units"] in (0, 1) for event in result["events"])
    assert result["safety"]["orders_executed"] == 0
    # Train events do not pass the out-of-sample gate by default.
    assert all(not event["accepted"] for event in result["events"] if event["partition"] == "train")
    with pytest.raises(backtest.BacktestError):
        backtest.temporal_split(records, 1)


def test_backtest_unverified_actual_cannot_settle() -> None:
    records = _backtest_records()
    records[-1]["verified_actual"] = False
    result = backtest.backtest_strategy(
        records, train_end=20, strategy_id="DEMO-BACKTEST",
        preregistration_sha256=hashlib.sha256(b"frozen-test").hexdigest(),
    )
    event = result["events"][-1]
    assert event["accepted"] is True
    assert event["settled"] is False and event["pnl_usd"] is None
    assert event["outcome"] == "UNVERIFIED_ACTUAL"


def test_backtest_rejects_invalid_line_and_converts_yes_term_prices() -> None:
    records = _backtest_records()
    records[-1]["line"] = 20  # whole-number push line is not tradable here
    result = backtest.backtest_strategy(
        records, train_end=20, strategy_id="DEMO-BACKTEST",
        preregistration_sha256=hashlib.sha256(b"frozen-test").hexdigest(),
    )
    event = result["events"][-1]
    assert event["accepted"] is False
    assert "line_not_crossed" in [failure["gate"] for failure in event["gates"]["failures"]]
    under = {"mean": 20, "line": 20.5, "std": 5, "side": "under", "price_usd": .4}
    _, market_probability, _ = backtest._side_probability(under)
    assert market_probability == pytest.approx(.6)


def test_daily_nine_of_ten_parlay_is_deterministic_and_priced() -> None:
    legs = [{
        "leg_id": f"P{index}", "mean": 18 + index, "line": 20.5,
        "std": 5, "direction": "over", "rank_score": index,
    } for index in range(10)]
    first = backtest.daily_9_of_10_parlay(legs, rho=.5, date="2026-12-28")
    second = backtest.daily_9_of_10_parlay(legs, rho=.5, date="2026-12-28")
    assert first == second
    assert len(first["selected_leg_ids"]) == 9
    assert first["excluded_leg"]["leg_id"] == "P0"
    assert first["pricing"]["rho_adjusted_probability"] > 0
    assert first["orders_executed"] == 0
    with pytest.raises(backtest.BacktestError):
        backtest.daily_9_of_10_parlay(legs[:9], rho=.5, date="2026-12-28")


def test_portfolio_duplicate_guard_and_verified_only_settlement() -> None:
    book = portfolio.ResearchPortfolio(bankroll_usd=1000)
    official_url = "https://stats.nba.com/stats/scoreboardv2"
    final = {
        "game_id": "G1", "verified": True, "verified_final": True,
        "status": "final", "source_tier": "A", "source_url": official_url,
        "payload_verified": True, "payload_sha256": "a" * 64, "home_score": 100, "away_score": 90,
        "q1_home": 25, "q2_home": 25, "q3_home": 25, "q4_home": 25,
        "q1_away": 20, "q2_away": 20, "q3_away": 25, "q4_away": 25,
    }
    settlement = {
        "verified": True, "client_order_id": "COID-1", "game_id": "G1",
        "outcome_yes": True, "source_url": official_url, "payload_verified": True,
        "payload_sha256": "b" * 64,
    }
    first = book.register_candidate(client_order_id="COID-1", ticker="T1", side="yes", price_usd=.4)
    assert first["accepted"] is True and first["order"]["executed"] is False
    duplicate = book.register_candidate(client_order_id="COID-1", ticker="T1", side="yes", price_usd=.4)
    assert duplicate["duplicate"] is True and duplicate["accepted"] is False
    assert len(book.guard.all()) == 1
    with pytest.raises(portfolio.PortfolioSafetyError):
        book.register_candidate(client_order_id="COID-1", ticker="T1", side="yes", price_usd=.5)
    # Bare booleans are not evidence and must remain blocked.
    blocked = book.settle_research_candidate(
        "COID-1", official_final=True, verified_settlement=True, outcome_yes=True,
    )
    assert blocked["status"] == "settlement_blocked" and blocked["pnl_usd"] is None
    settled = book.settle_research_candidate(
        "COID-1", official_final=final, verified_settlement=settlement, outcome_yes=True,
    )
    assert settled["pnl_usd"] == pytest.approx(.6)
    assert book.bankroll_usd == pytest.approx(1000.6)
    again = book.settle_research_candidate(
        "COID-1", official_final=final, verified_settlement=settlement, outcome_yes=True,
    )
    assert again["duplicate_settlement"] is True
    assert book.bankroll_usd == pytest.approx(1000.6)
    # Retrying the original order after settlement is also idempotent.
    assert book.register_candidate(client_order_id="COID-1", ticker="T1", side="yes", price_usd=.4)["duplicate"] is True
    book.register_candidate(client_order_id="COID-2", ticker="T2", side="no", price_usd=.25)
    settlement2 = {**settlement, "client_order_id": "COID-2", "payload_sha256": "c" * 64}
    loss = book.settle_research_candidate(
        "COID-2", official_final=final, verified_settlement=settlement2, outcome_yes=True,
    )
    assert loss["pnl_usd"] == pytest.approx(-.25)
    assert book.snapshot()["realized_pnl_usd"] == pytest.approx(.35)
    assert book.snapshot()["orders_executed"] == 0
    with pytest.raises(portfolio.PortfolioSafetyError):
        book.register_candidate(client_order_id="BAD", ticker="T", side="yes",
                                contracts=True, price_usd=.4)
