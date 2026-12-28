"""Regression tests for the isolated read-only 60be4fd6 audit.

All fixtures are in-memory or under pytest tmp_path.  No test imports an order
client, writes the canonical DB, or touches shared reports/dashboard files.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from savehumanity.db import connect
from savehumanity.ids import validate_windows_safe
from savehumanity.arena_60be4fd6.audit__sh_60be4fd6_a1 import (
    _event_ticker_date, audit_database, open_read_only,
)
from savehumanity.arena_60be4fd6.report__sh_60be4fd6_a2 import render_markdown
from savehumanity.arena_60be4fd6.cli__sh_60be4fd6_a3 import main as audit_main

NOW = datetime(2026, 12, 28, 0, 40, tzinfo=timezone.utc).timestamp()
STRATEGY = "SH-STRAT-005-market-slate-neutral-fullgame-v1"
MARKET_GATES = [
    "FRESHNESS", "PROVENANCE", "EDGE_VS_MARKET", "EDGE_EV", "AGREEMENT",
    "SAMPLE_MC", "LIQUIDITY", "EVENT_INTEGRITY", "CONCENTRATION", "RISK_LIMITS",
]


def _fixture():
    conn = connect(":memory:")
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,status,source,verified) "
        "VALUES(?,?,?,?,?,?,?,?)",
        ("MK-TEST", "NBA", "2026-12-26", "Away", "Home", "scheduled", "kalshi_demo_event_ticker", 0),
    )
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,game_id,source,category,close_time,retrieved_at) "
        "VALUES(?,?,?,?,?,?,?)",
        ("KXNBAGAME-TEST-HOME", "KXNBAGAME-26DEC26TESTHOME", "MK-TEST", "kalshi_demo", "NBA",
         "2026-12-29T01:00:00Z", NOW - 300),
    )
    conn.execute(
        "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,ev_per_contract,units,decision,decision_reason) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (NOW - 3600, "MK-TEST", "KXNBAGAME-TEST-HOME", STRATEGY, "yes", 0.55, 0.50, 0.36, 0.10, 0.25, "BET", "fixture"),
    )
    sid = conn.execute("SELECT id FROM signals").fetchone()[0]
    for name in MARKET_GATES:
        conn.execute(
            "INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) VALUES(?,?,?,?,?)",
            (sid, name, 1, "1", "fixture evidence"),
        )
    conn.execute(
        "INSERT INTO trades(signal_id,client_order_id,ticker,side,contracts,price_usd,units,strategy_id,category,league,status,entry_reason,placed_at,kalshi_order_id,source) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (sid, "cid-1", "KXNBAGAME-TEST-HOME", "yes", 6, 0.36, 0.25, STRATEGY, "NBA", "NBA",
         "resting", "fixture entry", NOW - 3600, "oid-1", "kalshi_demo"),
    )
    for offset in (60, 120):
        conn.execute(
            "INSERT INTO price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source) "
            "VALUES(?,?,?,?,?,?,?,?)",
            ("KXNBAGAME-TEST-HOME", NOW - offset, 86400 - offset, 0.35, 0.37, 0.36, 0.36, "kalshi_demo"),
        )
    conn.commit()
    return conn, sid


def _check(result, code):
    return next(c for c in result["checks"] if c["code"] == code)


def test_event_ticker_date_handles_team_suffix():
    assert _event_ticker_date("KXNBAGAME-26DEC26PHILAL").isoformat() == "2026-12-26"
    assert _event_ticker_date("not-a-date") is None


def test_unconfirmed_past_event_and_simulation_coverage_are_flagged():
    conn, _ = _fixture()
    result = audit_database(conn, now_ts=NOW)
    assert result["counts"]["open_order_records"] == 1
    assert result["counts"]["unconfirmed_open_records"] == 1
    assert result["counts"]["recorded_unconfirmed_notional_usd"] == pytest.approx(2.16)
    assert _check(result, "OPEN_ORDER_UNCONFIRMED_FILL")["count"] == 1
    assert _check(result, "OPEN_ORDER_PAST_EVENT")["count"] == 1
    assert _check(result, "SIMULATION_COVERAGE")["count"] == 1
    assert result["counts"]["bet_signals_without_simulation"] == 1
    assert result["trade_evidence"][0]["audit_flags"] == ["UNCONFIRMED_FILL", "PAST_EVENT_OPEN_ORDER"]
    conn.close()


def test_clean_gate_structure_and_current_unit_cap_pass():
    conn, _ = _fixture()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "GATE_STRUCTURE")["count"] == 0
    assert _check(result, "GATE_DECISION_CONSISTENCY")["count"] == 0
    assert _check(result, "V2_STAKING_VIOLATION")["count"] == 0
    assert _check(result, "TRADE_SIGNAL_MISMATCH")["count"] == 0
    conn.close()


def test_past_close_time_is_flagged_without_auto_settling():
    conn, _ = _fixture()
    conn.execute("UPDATE markets SET close_time='2026-12-27T01:00:00Z'")
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "OPEN_ORDER_CLOSE_PASSED")["count"] == 1
    assert conn.execute("SELECT status FROM trades").fetchone()[0] == "resting"
    conn.close()


def test_bet_below_gate_floor_is_flagged():
    conn, sid = _fixture()
    conn.execute("UPDATE validation_gates SET passed=0 WHERE signal_id=? AND gate_name IN ('FRESHNESS','LIQUIDITY','CONCENTRATION')", (sid,))
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "GATE_DECISION_CONSISTENCY")["count"] == 1
    assert _check(result, "GATE_STRUCTURE")["count"] == 0
    conn.close()


def test_v2_nonstandard_units_are_blocked_but_legacy_history_is_segmented():
    conn, sid = _fixture()
    conn.execute("UPDATE signals SET strategy_id='SH-STRAT-001-fullgame-dual-estimator-v2',units=2 WHERE id=?", (sid,))
    conn.execute("UPDATE trades SET strategy_id='SH-STRAT-001-fullgame-dual-estimator-v2',units=2 WHERE signal_id=?", (sid,))
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "V2_STAKING_VIOLATION")["count"] == 1
    conn.execute("UPDATE signals SET strategy_id='SH-STRAT-002-player-prop-edge-z',units=5 WHERE id=?", (sid,))
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "LEGACY_STAKE_MIXED_IN_REPORTS")["count"] == 1
    conn.close()


def test_settlement_requires_verified_final_and_consistent_pnl():
    conn, _ = _fixture()
    conn.execute("UPDATE games SET status='final',verified=0,home_score=100,away_score=90")
    conn.execute("UPDATE trades SET status='settled',outcome='win',pnl_usd=999 WHERE id=1")
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "SETTLED_WITHOUT_VERIFIED_FINAL")["count"] == 1
    assert _check(result, "SETTLED_PNL_MISMATCH")["count"] == 1
    conn.close()


def test_settled_missing_pnl_and_exchange_order_evidence_are_flagged():
    conn, _ = _fixture()
    conn.execute(
        "UPDATE games SET status='final',verified=1,home_score=100,away_score=90,"
        "q1_home=25,q2_home=25,q3_home=25,q4_home=25,q1_away=20,q2_away=25,q3_away=20,q4_away=25"
    )
    conn.execute(
        "UPDATE trades SET status='settled',outcome='win',pnl_usd=NULL,kalshi_order_id=NULL,placed_at=NULL,source='kalshi_demo'"
    )
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "SETTLED_PNL_MISSING")["count"] == 1
    assert _check(result, "SETTLED_WITHOUT_EXCHANGE_ORDER_ID")["count"] == 1
    assert _check(result, "SETTLED_WITHOUT_VERIFIED_FINAL")["count"] == 0
    assert conn.execute("SELECT status FROM trades").fetchone()[0] == "settled"
    conn.close()


def test_preregistration_row_overwrite_is_distinct_from_first_freeze_evidence():
    conn, _ = _fixture()
    payload = "{}"
    digest = hashlib.sha256(payload.encode()).hexdigest()
    conn.execute(
        "INSERT INTO preregistrations(strategy_id,frozen_at,payload,payload_sha256) VALUES(?,?,?,?)",
        (STRATEGY, NOW, payload, digest),
    )
    conn.execute(
        "INSERT INTO ledger(ts,kind,payload,prev_hash,entry_hash) VALUES(?,?,?,?,?)",
        (NOW - 7200, "preregistration", json.dumps({"strategy_id": STRATEGY, "sha256": digest}), "0" * 64, "f" * 64),
    )
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert _check(result, "PREREGISTRATION_ROW_TIMESTAMP")["count"] == 1
    assert _check(result, "PREREGISTRATION_FIRST_FREEZE")["count"] == 0
    assert _check(result, "PREREGISTRATION_HASH_MISMATCH")["count"] == 0
    conn.close()


def test_markdown_contains_trade_reasoning_rankings_questions_and_review_limits():
    conn, _ = _fixture()
    result = audit_database(conn, now_ts=NOW)
    text = render_markdown(result)
    assert "READ ONLY / FLAGGED FOR REVIEW" in text
    assert "fixture entry" in text
    assert "Best realized non-synthetic trades" in text
    assert "Questions to answer" in text
    assert "Limitations and Flagged for Review" in text
    assert "not proof of a fill" in text
    assert "Suggestions and changes for owner review" in text
    assert "Gate-failure rankings" in text
    assert result["suggestions"]
    assert result["gate_failure_rankings"]
    assert result["correlation_status"]["status"] == "insufficient_sample"
    conn.close()


def test_package_has_no_order_placement_surface():
    package = Path(__file__).resolve().parents[1] / "savehumanity" / "arena_60be4fd6"
    for source in package.glob("*.py"):
        validate_windows_safe(source.name)
        text = source.read_text()
        assert "place_order" not in text
        assert "requests.post" not in text
        assert "urllib.request.Request" not in text


def test_cli_hashes_source_and_writes_only_session_artifacts(tmp_path, capsys):
    db_path = tmp_path / "source.db"
    conn = connect(str(db_path))
    conn.close()
    before = hashlib.sha256(db_path.read_bytes()).hexdigest()
    out = tmp_path / "artifacts"
    rc = audit_main(["--db", str(db_path), "--out", str(out), "--now", str(NOW)])
    assert rc == 0
    assert hashlib.sha256(db_path.read_bytes()).hexdigest() == before
    payload = json.loads(capsys.readouterr().out)
    assert payload["source_unchanged"] is True
    assert Path(payload["markdown"]).exists()
    assert Path(payload["json"]).exists()
    machine = json.loads(Path(payload["json"]).read_text())
    assert machine["source"]["unchanged_during_audit"] is True
    assert machine["source"]["sha256"] == before


def test_read_only_connection_rejects_writes(tmp_path):
    db_path = tmp_path / "source.db"
    conn = connect(str(db_path))
    conn.close()
    ro = open_read_only(db_path)
    with pytest.raises(sqlite3.OperationalError):
        ro.execute("INSERT INTO meta(key,value) VALUES('x','y')")
    ro.close()


def test_tick_coverage_excludes_dead_books_and_missing_time_fields():
    conn, _ = _fixture()
    conn.execute("UPDATE price_ticks SET yes_bid=0, yes_ask=1, seconds_to_close=NULL")
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    finding = _check(result, "TRADED_TICK_COVERAGE")
    assert finding["count"] == 1
    item = finding["items"][0]
    assert item["tick_count"] == 2
    assert item["two_sided_tick_count"] == 0
    assert item["usable_time_price_tick_count"] == 0

    conn.execute("UPDATE price_ticks SET yes_bid=0.35, yes_ask=0.37, seconds_to_close=NULL")
    conn.execute("UPDATE price_ticks SET seconds_to_close=100 WHERE id=(SELECT MIN(id) FROM price_ticks)")
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    item = _check(result, "TRADED_TICK_COVERAGE")["items"][0]
    assert item["two_sided_tick_count"] == 2
    assert item["usable_time_price_tick_count"] == 1

    conn.execute("UPDATE price_ticks SET seconds_to_close=NULL")
    conn.commit()
    item = _check(audit_database(conn, now_ts=NOW), "TRADED_TICK_COVERAGE")["items"][0]
    assert item["usable_time_price_tick_count"] == 0
    conn.close()


def test_duplicate_groups_include_side_and_blank_run_ids_are_flagged():
    conn, sid = _fixture()
    conn.execute("ALTER TABLE signals ADD COLUMN run_id TEXT")
    conn.execute(
        """INSERT INTO signals
        (ts,game_id,ticker,strategy_id,side,model_prob,market_prob,price_usd,ev_per_contract,units,decision,decision_reason,created_at,run_id)
        SELECT ts,game_id,ticker,strategy_id,'yes',model_prob,market_prob,price_usd,ev_per_contract,units,decision,decision_reason,created_at,NULL
        FROM signals WHERE id=?""",
        (sid,),
    )
    clone_id = conn.execute("SELECT MAX(id) FROM signals").fetchone()[0]
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert result["counts"]["duplicate_signal_groups"] == 1
    attribution = _check(result, "SIGNAL_RUN_ATTRIBUTION")
    assert attribution["count"] == 1
    assert set(attribution["items"][0]["missing_run_signal_ids"]) == {sid, clone_id}

    conn.execute("UPDATE signals SET run_id='run-a' WHERE id=?", (sid,))
    conn.execute("UPDATE signals SET run_id='run-b' WHERE id=?", (clone_id,))
    conn.commit()
    assert _check(audit_database(conn, now_ts=NOW), "SIGNAL_RUN_ATTRIBUTION")["count"] == 0

    conn.execute("UPDATE signals SET run_id='' WHERE id=?", (clone_id,))
    conn.commit()
    attribution = _check(audit_database(conn, now_ts=NOW), "SIGNAL_RUN_ATTRIBUTION")
    assert attribution["items"][0]["missing_run_signal_ids"] == [clone_id]

    conn.execute("UPDATE signals SET side='no' WHERE id=?", (clone_id,))
    conn.commit()
    result = audit_database(conn, now_ts=NOW)
    assert result["counts"]["duplicate_signal_groups"] == 0
    conn.close()


def test_disposable_copy_audit_preserves_source_and_copy(tmp_path, capsys):
    source = tmp_path / "source.db"
    conn = connect(str(source))
    conn.close()
    copy = tmp_path / "disposable" / "copy.db"
    copy.parent.mkdir()
    shutil.copy2(source, copy)
    source_before = hashlib.sha256(source.read_bytes()).hexdigest()
    copy_before = hashlib.sha256(copy.read_bytes()).hexdigest()

    rc = audit_main([
        "--db", str(copy), "--out", str(tmp_path / "artifacts"), "--now", str(NOW),
    ])

    assert rc == 0
    assert hashlib.sha256(source.read_bytes()).hexdigest() == source_before
    assert hashlib.sha256(copy.read_bytes()).hexdigest() == copy_before
    payload = json.loads(capsys.readouterr().out)
    assert payload["source_unchanged"] is True
    machine = json.loads(Path(payload["json"]).read_text())
    assert machine["source"]["path"] == str(copy)
    assert machine["source"]["sha256"] == copy_before
    assert machine["source"]["read_only_connection"] is True
