"""Offline regression tests for the isolated arena/a257281c research pack."""
from __future__ import annotations

import json
import sqlite3

import pytest

from savehumanity_a257281c.evidence__sh_a257281c_e4f3a3c0bb2e52f7 import (
    _demo_status, _normalise_gates, audit_trades, build_trade_records,
    is_synthetic_record, load_and_audit, load_sqlite_evidence, readonly_sqlite,
    read_jsonl,
)
from savehumanity_a257281c.report__sh_a257281c_ce69b5d7900ff002 import main, render_report
from savehumanity_a257281c.statistics__sh_a257281c_b475efaa8d69d0c6 import (
    summarize_price_ticks, weather_event_study,
)


def make_trade(**overrides):
    record = {
        "pick_id": "pick-valid",
        "client_order_id": "coid-valid",
        "ticker": "KXREAL",
        "event_label": "Real matchup",
        "event_family": "NBA_FULL_GAME",
        "strategy_id": "strategy-a",
        "decision": "TRADE",
        "side": "yes",
        "source": "kalshi_demo",
        "contracts": 10,
        "price_usd": 0.50,
        "units": 1.0,
        "order_status": "SENT",
        "order_response": {"order_id": "order-valid"},
        "status": "settled",
        "settled_at": 100,
        "outcome_yes": True,
        "pnl_usd": 5.0,
        "entry_reasoning": "model edge and verified demo quote",
        "exit_reasoning": "verified final settlement",
        "gates": [{"name": "PROVENANCE", "passed": True, "status": "PASS", "reasoning": "hashed source"}],
    }
    record.update(overrides)
    return record


def test_synthetic_classification_uses_labels_not_narrative():
    assert not is_synthetic_record({"synthetic": False, "ticker": "REAL"})
    assert is_synthetic_record({"synthetic": True, "ticker": "REAL"})
    assert is_synthetic_record({"ticker": "KX-SYN-REAL"})
    assert is_synthetic_record({"event_label": "A (SYN) @ B"})
    assert is_synthetic_record({"sources": [{"tier": "SEED_FIXTURE_SYNTHETIC"}]})
    assert not is_synthetic_record({"ticker": "REAL", "gates": [{"detail": "non-synthetic ratings"}]})
    assert not is_synthetic_record({"ticker": "REAL", "gates": [{"detail": "synthetic seed fails bets by design"}]})
    assert not is_synthetic_record({"ticker": "REAL", "event_label": "not synthetic"})
    assert not is_synthetic_record({"ticker": "REAL", "event_label": "not_synthetic"})
    assert not is_synthetic_record({"ticker": "REAL", "event_label": "not-synthetic"})


def test_realized_performance_requires_demo_order_and_settlement_evidence():
    valid = make_trade()
    synthetic = make_trade(pick_id="pick-syn", client_order_id="coid-syn", ticker="KX-SYN",
                           event_label="Fixture (SYN)", pnl_usd=100)
    dry_run = make_trade(pick_id="pick-dry", client_order_id="coid-dry", ticker="KXDRY",
                         order_status="DRY_RUN", order_response={"dry_run": True, "order_id": "paper-dry"},
                         pnl_usd=20)
    over_cap = make_trade(pick_id="pick-cap", client_order_id="coid-cap", ticker="KXCAP", units=1.5)
    non_demo = make_trade(pick_id="pick-live", client_order_id="coid-live", ticker="KXPROD",
                          source="production")
    unknown = make_trade(pick_id="pick-unknown", client_order_id="coid-unknown", ticker="KXUNKNOWN",
                         source="ledger")
    audit = audit_trades([valid, synthetic, dry_run, over_cap, non_demo, unknown], unit_usd=10)

    assert audit["summary"]["realized_demo_eligible"] == 1
    assert audit["realized_performance"]["n"] == 1
    assert audit["realized_performance"]["pnl_usd"] == 5.0
    assert audit["synthetic_history"]["n"] == 1
    by_id = {r["record_id"]: r for r in audit["records"]}
    assert by_id["pick-valid"]["performance_eligible"]
    assert by_id["pick-syn"]["performance_bucket"] == "synthetic_history"
    assert not by_id["pick-dry"]["performance_eligible"]
    assert "SETTLEMENT_WITHOUT_VERIFIED_ORDER" in {f["code"] for f in by_id["pick-dry"]["flags"]}
    assert "UNIT_CAP_VIOLATION" in {f["code"] for f in by_id["pick-cap"]["flags"]}
    assert "NON_DEMO_RECORD" in {f["code"] for f in by_id["pick-live"]["flags"]}
    assert "DEMO_STATUS_UNVERIFIED" in {f["code"] for f in by_id["pick-unknown"]["flags"]}


def test_zero_pnl_is_a_real_push_not_missing_data():
    record = make_trade(pnl_usd=0.0, outcome_yes=False)
    audit = audit_trades([record])
    assert audit["summary"]["realized_demo_eligible"] == 1
    assert audit["realized_performance"]["pushes"] == 1
    assert audit["realized_performance"]["pnl_usd"] == 0.0


def test_audit_cannot_weaken_the_one_unit_cap():
    with pytest.raises(ValueError):
        audit_trades([make_trade()], max_units=2.0)
    with pytest.raises(ValueError):
        audit_trades([make_trade()], unit_usd=0)


def test_verified_open_position_is_not_realized_or_mislabelled_as_invalid():
    record = make_trade(status="resting", settled_at=None, outcome_yes=None, pnl_usd=None)
    audit = audit_trades([record])
    row = audit["records"][0]
    assert row["performance_bucket"] == "open_demo"
    assert not row["performance_eligible"]
    assert audit["summary"]["open_demo_records"] == 1
    assert audit["summary"]["flagged_or_unverified_trades"] == 0


def test_duplicate_order_id_and_price_grid_are_flagged():
    first = make_trade(pick_id="one", client_order_id="same-coid", ticker="ONE")
    second = make_trade(pick_id="two", client_order_id="same-coid", ticker="TWO")
    grid = make_trade(pick_id="grid", client_order_id="grid-coid", ticker="GRID",
                      price_usd=0.545, tick_size=0.01, contracts=1, units=0.25)
    audit = audit_trades([first, second, grid], unit_usd=10)
    by_id = {r["record_id"]: r for r in audit["records"]}
    assert audit["summary"]["duplicate_client_order_ids"] == 1
    assert "DUPLICATE_CLIENT_ORDER_ID" in {f["code"] for f in by_id["one"]["flags"]}
    assert by_id["grid"]["price_grid_status"] == "off_grid"
    assert "OFF_GRID_PRICE" in {f["code"] for f in by_id["grid"]["flags"]}


def test_ledger_join_keeps_invalid_settlement_as_flagged_evidence():
    rows = [
        {"type": "PICK_PUBLISHED", "payload": {
            "pick_id": "bad-pick", "ticker": "KXNBAGAME-BAD", "event_label": "Real label",
            "decision": "TRADE", "contracts": 3000, "price_dollars": 0.005,
            "units": 1.5, "side": "no", "strategy_id": "strategy-b",
        }},
        {"type": "EVALUATION", "payload": {
            "pick_id": "bad-pick", "client_order_id": "bad-coid", "decision": "TRADE",
            "contracts": 3000, "price_dollars": 0.005, "units": 1.5,
            "event_family": "NBA_FULL_GAME", "event_label": "Real label",
            "entry_reasoning": "entry rationale", "exit_reasoning": "hold to final",
            "order_status": "DRY_RUN", "order_response": {"dry_run": True},
            "gates": [{"name": "RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES", "passed": True, "status": "PASS"}],
        }},
        {"type": "ORDER_ATTEMPT", "payload": {
            "client_order_id": "bad-coid", "status": "DRY_RUN", "response": {"dry_run": True},
        }},
        {"type": "PICK_SETTLED", "payload": {
            "pick_id": "bad-pick", "outcome_yes": True, "pnl": {"pnl_dollars": -2.0, "settled": True},
        }},
    ]
    records = build_trade_records(rows)
    assert len(records) == 1
    audit = audit_trades(records, unit_usd=10)
    record = audit["records"][0]
    codes = {f["code"] for f in record["flags"]}
    assert "UNIT_CAP_VIOLATION" in codes
    assert "SUB_CENT_PRICE_REVIEW" in codes
    assert "NO_VERIFIED_ORDER" in codes
    assert "SETTLEMENT_WITHOUT_VERIFIED_ORDER" in codes
    assert audit["summary"]["realized_demo_eligible"] == 0


def test_boolean_strings_do_not_override_explicit_mode():
    assert not is_synthetic_record({"synthetic": "false", "decision": "NO_TRADE"})
    assert is_synthetic_record({"is_synthetic": "true"})
    assert _demo_status({"demo_only": "false", "source": "kalshi_demo"})[0] == "demo"
    assert _demo_status({"demo_only": "false", "source": "unknown"})[0] != "demo"
    assert _demo_status({"demo_only": "true", "source": "unknown"})[0] == "demo"
    assert _normalise_gates([{"name": "gate", "passed": "false"}])[0]["passed"] is False
    assert _normalise_gates([{"name": "gate", "passed": "PASS"}])[0]["passed"] is True
    assert _normalise_gates([{"name": "gate", "passed": True, "status": "FAIL"}])[0]["passed"] is False


def test_repeated_ticker_never_joins_different_ledger_rows():
    rows = [
        {"type": "PICK_PUBLISHED", "payload": {
            "ticker": "SAME-TICKER", "decision": "TRADE", "contracts": 1,
            "price_dollars": 0.5, "units": 0.25, "event_label": "first",
        }},
        {"type": "EVALUATION", "payload": {
            "ticker": "SAME-TICKER", "decision": "TRADE", "contracts": 1,
            "price_dollars": 0.5, "units": 0.25, "event_label": "second",
            "entry_reasoning": "wrong-game reasoning",
        }},
    ]
    records = build_trade_records(rows)
    assert len(records) == 2
    assert len({r["record_id"] for r in records}) == 2
    pick = next(r for r in records if r["evidence_origin"] == "ledger_pick")
    assert pick["entry_reasoning"] == ""


def test_idless_direct_records_have_deterministic_unique_ids():
    row = {"ticker": "IDLESS", "decision": "TRADE", "contracts": 1,
           "price_usd": 0.5, "units": 0.25, "source": "unknown"}
    first = build_trade_records(direct_records=[row, dict(row)])
    second = build_trade_records(direct_records=[row, dict(row)])
    assert len(first) == 2
    assert len({r["record_id"] for r in first}) == 2
    assert [r["record_id"] for r in first] == [r["record_id"] for r in second]
    assert audit_trades(first)["summary"]["duplicate_record_ids"] == 0


def test_string_false_cannot_execute_a_projection():
    rows = [{"ticker": "NOT-EXECUTED", "executed": "false", "gates": {"allowed": "true"}}]
    records = build_trade_records(direct_records=rows)
    assert records[0]["decision"] != "TRADE"


def test_sqlite_is_read_only_and_database_only_signals_are_included(tmp_path):
    path = tmp_path / "evidence.db"
    con = sqlite3.connect(path)
    con.executescript("""
        CREATE TABLE trades (id INTEGER, signal_id INTEGER, client_order_id TEXT, ticker TEXT,
          side TEXT, contracts REAL, price_usd REAL, units REAL, strategy_id TEXT, category TEXT,
          league TEXT, status TEXT, entry_reason TEXT, exit_reason TEXT, placed_at REAL,
          settled_at REAL, outcome TEXT, pnl_usd REAL, kalshi_order_id TEXT, source TEXT);
        CREATE TABLE signals (id INTEGER, game_id TEXT, ticker TEXT, strategy_id TEXT, side TEXT,
          model_prob REAL, market_prob REAL, price_usd REAL, ev_per_contract REAL, units REAL,
          decision TEXT, decision_reason TEXT, created_at REAL);
        CREATE TABLE validation_gates (id INTEGER, signal_id INTEGER, gate_name TEXT,
          passed INTEGER, value TEXT, detail TEXT);
    """)
    con.execute("INSERT INTO trades VALUES (1,1,'db-coid','DBREAL','yes',10,0.5,1,'strat','NBA','NBA','settled','entry','exit',1,2,'win',2,'db-order','kalshi_demo')")
    con.execute("INSERT INTO signals VALUES (1,'game-1','DBREAL','strat','yes',0.6,0.5,0.5,0.1,1,'BET','reason',1)")
    con.execute("INSERT INTO signals VALUES (2,'game-2','DBREJECT','strat','yes',0.4,0.5,0.5,-0.1,0,'REJECT','reason',2)")
    con.execute("INSERT INTO validation_gates VALUES (1,1,'PROVENANCE',1,'True','official')")
    con.execute("INSERT INTO validation_gates VALUES (2,2,'PROVENANCE',0,'False','missing')")
    con.commit()
    con.close()

    evidence = load_sqlite_evidence(path)
    records = build_trade_records(db_evidence=evidence)
    assert {r["evidence_origin"] for r in records} == {"sqlite_trades", "sqlite_signals"}
    audit = audit_trades(records)
    assert audit["summary"]["records"] == 2
    assert audit["summary"]["realized_demo_eligible"] == 1
    with readonly_sqlite(path) as readonly:
        with pytest.raises(sqlite3.OperationalError):
            readonly.execute("INSERT INTO signals VALUES (3,'x','x','x','yes',0,0,0,0,0,'REJECT','x',3)")


def test_price_time_statistics_keep_sources_and_synthetic_ticks_separate():
    ticks = [
        {"ticker": "T", "source": "A", "ts": i * 60, "price_usd": 0.50 + i * 0.02}
        for i in range(5)
    ]
    ticks += [
        {"ticker": "T", "source": "B", "ts": 0, "price_usd": 0.40},
        {"ticker": "T", "source": "B", "ts": 60, "price_usd": 0.41},
        {"ticker": "T", "source": "SEED_SYNTHETIC", "ts": 0, "price_usd": 0.99},
        {"ticker": "J", "source": "A", "ts": 0, "price_usd": 0.50},
        {"ticker": "J", "source": "A", "ts": 60, "price_usd": 0.50},
        {"ticker": "J", "source": "A", "ts": 120, "price_usd": 0.65},
    ]
    result = summarize_price_ticks(ticks, min_ticks=5)
    assert result["excluded_synthetic_ticks"] == 1
    assert result["mixed_source_tickers"] == ["T"]
    series_a = next(r for r in result["series"] if r["ticker"] == "T" and r["source"] == "A")
    assert series_a["n"] == 5
    assert series_a["correlation_elapsed_price"] == pytest.approx(1.0)
    assert series_a["slope_usd_per_hour"] == pytest.approx(1.2)
    jump = next(r for r in result["series"] if r["ticker"] == "J")
    assert jump["jump_count"] == 1
    assert jump["sufficient_sample"] is False


def test_weather_event_study_matches_revisions_and_actuals():
    revisions = [
        {"ticker": "W", "ts": 0, "forecast_value": 50, "source": "NWS"},
        {"ticker": "W", "ts": 100, "forecast_value": 60, "source": "NWS"},
    ]
    ticks = [
        {"ticker": "W", "source": "KALSHI_DEMO", "ts": 50, "price_usd": 0.50},
        {"ticker": "W", "source": "KALSHI_DEMO", "ts": 150, "price_usd": 0.60},
        {"ticker": "NOT_WEATHER", "source": "KALSHI_DEMO", "ts": 50, "price_usd": 0.40},
    ]
    actuals = [
        {"ticker": "W", "ts": 200, "actual_value": 65, "source": "NWS"},
        {"ticker": "W", "ts": 201, "actual_value": 999, "source": "SYNTHETIC"},
    ]
    result = weather_event_study(revisions, ticks, actuals)
    assert len(result["series"]) == 1
    row = result["series"][0]
    assert row["ticker"] == "W"
    assert row["paired_revision_count"] == 1
    assert row["mean_revision_lag_seconds"] == 50
    assert row["actual_error_count"] == 1
    assert row["mean_actual_minus_forecast"] == 5


def test_report_contains_every_bucket_rankings_and_questions():
    valid = make_trade()
    synthetic = make_trade(pick_id="pick-syn", client_order_id="coid-syn", ticker="KX-SYN",
                           event_label="Fixture (SYN)")
    projection = {"pick_id": "projection", "ticker": "PROJ", "decision": "NO_TRADE",
                  "event_family": "NBA", "strategy_id": "strat",
                  "gates": [{"name": "PROVENANCE", "passed": False, "status": "FAIL", "reasoning": "missing source"}]}
    audit = audit_trades([valid, synthetic, projection])
    report = render_report(audit, generated_at="2026-12-26T00:00:00Z")
    assert "TRADE ANALYSIS & STRATEGY RESEARCH" in report
    assert "Every accepted or placed record" in report
    assert "Every projection or rejection" in report
    assert "Flagged for Review" in report
    assert "Questions to answer next" in report
    assert "pick-valid" in report and "pick-syn" in report and "projection" in report
    assert "||---" not in report


def test_markdown_escapes_evidence_pipes_and_newlines():
    record = make_trade(ticker="KX|REAL\nINJECTED", entry_reasoning="line one\nline two | still one cell")
    report = render_report(audit_trades([record]), generated_at="2026-12-26T00:00:00Z")
    assert "KX\\|REAL INJECTED" in report
    assert "line one line two \\| still one cell" in report
    assert "KX|REAL\nINJECTED" not in report


def test_jsonl_parse_errors_are_logged_without_losing_valid_rows(tmp_path):
    path = tmp_path / "rows.jsonl"
    path.write_text('{"contracts": 1, "price_usd": 0.5}\nnot-json\n', encoding="utf-8")
    rows, errors = read_jsonl(path)
    assert len(rows) == 1
    assert len(errors) == 1 and errors[0]["line"] == 2
    audit = load_and_audit(direct_path=path)
    assert audit["summary"]["parse_errors"] == 1


def test_cli_writes_markdown_and_json_without_network(tmp_path):
    source = tmp_path / "direct.jsonl"
    source.write_text(json.dumps(make_trade()) + "\n", encoding="utf-8")
    markdown = tmp_path / "report.md"
    json_path = tmp_path / "report.json"
    rc = main(["--direct", str(source), "--output", str(markdown), "--json-output", str(json_path),
               "--generated-at", "2026-12-26T00:00:00Z", "--compact"])
    assert rc == 0
    assert markdown.exists() and json_path.exists()
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["summary"]["realized_demo_eligible"] == 1
    assert "TRADE ANALYSIS" in markdown.read_text(encoding="utf-8")
