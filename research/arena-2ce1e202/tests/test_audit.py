"""Regression tests for the branch-local, read-only audit (issue #64)."""
from __future__ import annotations

import importlib.util
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "2ce1e202_audit__sh-b0fd0d6182e2.py"
SPEC = importlib.util.spec_from_file_location("arena_2ce1e202_audit", MODULE_PATH)
audit = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(audit)


def test_synthetic_verification_flags_cannot_contaminate_eligibility():
    record = {
        "source": "kalshi_demo",
        "note": "SEED_FIXTURE_SYNTHETIC",
        "verified_final": True,
        "demo_fill_verified": True,
    }
    assert not audit.official_settlement(record)
    assert not audit.explicit_fill(record)
    assert audit.classify_record(record) == "synthetic_seed"

    paper = {"source": "paper", "demo_fill_verified": True}
    assert not audit.explicit_fill(paper)


def test_seed_fixture_official_label_is_a_critical_finding():
    findings = audit.Findings()
    rows = []
    audit.audit_record(
        {
            "event_id": "seed-1",
            "source": "seed-fixture://seed-1",
            "official": True,
            "provenance": "pass",
        },
        "fixture.json:record",
        findings,
        rows,
    )
    assert any(row["rule"] == "SEED_FIXTURE_MARKED_OFFICIAL" and row["severity"] == "critical"
               for row in findings.rows)
    findings.add("TEST_REDACTION", "review", "scratch", "test", '{"api_key":"do-not-print"}')
    assert "do-not-print" not in findings.rows[-1]["evidence"]


def test_market_prices_are_usd_and_seconds_to_close_is_computed():
    retrieved = 1_700_000_000.0
    close = datetime.fromtimestamp(retrieved + 900, timezone.utc).isoformat().replace("+00:00", "Z")
    market = audit.normalize_market({
        "ticker": "KXTEST",
        "series_ticker": "KXTEST",
        "title": "Example over",
        "category": "NBA",
        "yes_bid": 0.40,
        "yes_ask": 0.44,
        "close_time": close,
        "retrieved_at": retrieved,
        "source": "kalshi_demo",
    })
    assert market["yes_mid"] == pytest.approx(0.42)
    assert market["seconds_to_close"] == pytest.approx(900)
    assert market["quote_quality"] == "two_sided"
    assert market["retrieved_utc"].endswith("Z")
    coverage = {row["category"]: row["exact_label_markets"]
                for row in audit.market_summary([market])["requested_categories"]}
    assert coverage["NBA"] == 1
    assert coverage["Crypto"] == 0


def test_linear_stats_are_descriptive_and_have_sample_guards():
    points = [{"ts": float(t), "price": price} for t, price in [(0, 0.2), (3600, 0.4), (7200, 0.6)]]
    stat = audit.linear_stats(points)
    assert stat["slope_usd_per_hour"] == pytest.approx(0.2)
    assert stat["pearson_r"] == pytest.approx(1.0)
    assert not stat["inference_ready"]
    assert stat["status"] == "descriptive_only_insufficient_span_or_n"

    many = [{"ts": float(i * 125), "price": 0.2 + i * 0.01} for i in range(30)]
    assert audit.linear_stats(many)["inference_ready"]


def test_time_series_excludes_wide_quotes_from_slopes_but_keeps_jump_review():
    ticks = [
        {"ticker": "KXTEST", "ts": 0, "yes_bid": 0.40, "yes_ask": 0.44, "yes_mid": 0.42, "source": "kalshi_demo"},
        {"ticker": "KXTEST", "ts": 100, "yes_bid": 0.0, "yes_ask": 1.0, "yes_mid": 0.5, "source": "kalshi_demo"},
        {"ticker": "KXTEST", "ts": 200, "yes_bid": 0.70, "yes_ask": 0.74, "yes_mid": 0.72, "source": "kalshi_demo"},
        {"ticker": "KXTEST", "ts": 300, "yes_bid": 0.50, "yes_ask": 0.50, "yes_mid": 0.50, "source": "kalshi_demo"},
    ]
    result = audit.time_series_summary(ticks, [])
    assert result["demo_ticks"] == 4
    assert result["wide_ticks_excluded_from_slopes"] == 1
    assert result["locked_or_invalid_ticks_excluded"] == 1
    assert result["series"][0]["n"] == 2
    assert result["series"][0]["inference_ready"] is False
    assert result["reliable_jump_count"] == 0
    assert result["jumps"] and all(not jump["slope_eligible"] for jump in result["jumps"])


def test_gate_fraction_excludes_only_explicit_na_and_hard_veto_is_enforced():
    gates = [
        {"gate": "estimator_agreement", "passed": True},
        {"gate": "liquidity", "passed": False},
        {"gate": "weather_revision", "status": "NA", "passed": False},
    ]
    passed, applicable, fraction = audit.gate_fraction({}, gates)
    assert (passed, applicable) == (1, 2)
    assert fraction == pytest.approx(0.5)

    hard = [
        {"gate": "provenance", "passed": True},
        {"gate": "risk_limits", "passed": False},
        {"gate": "edge", "passed": True},
        {"gate": "liquidity", "passed": True},
    ]
    integrity = audit.gate_integrity({"gates": hard}, hard)
    assert integrity["fraction"] == pytest.approx(0.75)
    assert integrity["eligible"] is False
    assert integrity["hard_failures"] == ["risk_limits"]


def test_trade_eligibility_converts_cents_and_ranks_only_verified_demo_rows():
    record = {
        "source": "kalshi_demo",
        "decision": "TRADE",
        "ticker": "KXTEST",
        "event_type": "sports_full_game",
        "status": "FILLED",
        "kalshi_order_id": "exchange-1",
        "verified_final": True,
        "price_cents": 55,
        "pnl_cents": 45,
        "contracts": 2,
        "units": 1.0,
        "outcome": "yes",
        "side": "yes",
    }
    row = audit.trade_row(record, "scratch.json:record")
    assert row["price_usd"] == pytest.approx(0.55)
    assert row["pnl_usd"] == pytest.approx(0.45)
    assert row["eligible_verified_demo"] is True
    performance = audit.performance_summary([row])
    assert performance["eligible_verified_demo_settled"] == 1
    assert performance["best_trades"][0]["ticker"] == "KXTEST"
    assert all(item["pearson_r"] is None for item in performance["correlations"])
    assert performance["correlations"][1]["n"] == 1

    record["source"] = "SEED_SYNTHETIC"
    synthetic = audit.trade_row(record, "scratch.json:synthetic")
    assert synthetic["eligible_verified_demo"] is False
    assert audit.performance_summary([synthetic])["best_trades"] == []


def test_invalid_gate_evidence_cannot_enter_performance_ranking():
    record = {
        "source": "kalshi_demo",
        "decision": "TRADE",
        "ticker": "KXTEST",
        "status": "FILLED",
        "kalshi_order_id": "exchange-1",
        "verified_final": True,
        "price_usd": 0.50,
        "pnl_usd": 0.50,
        "contracts": 1,
        "units": 1.0,
        "outcome": "yes",
        "gates": [{"gate": "provenance", "passed": False}] + [
            {"gate": f"g{i}", "passed": True} for i in range(3)
        ],
    }
    row = audit.trade_row(record, "scratch.json:record")
    assert row["gate_integrity"]["eligible"] is False
    assert row["eligible_verified_demo"] is False
    assert "gate_threshold_or_hard_veto_failed" in row["exclusion_reason"]

    action_record = dict(record)
    action_record.pop("decision")
    action_record["action"] = "buy"
    findings = audit.Findings()
    audit.audit_record(action_record, "scratch.json:action", findings, [])
    assert any(finding["rule"] == "HARD_GATE_VETO_BYPASSED" for finding in findings.rows)


def test_unit_summary_flags_cap_and_notional_inconsistency():
    row = audit.trade_row({
        "source": "kalshi_demo", "decision": "TRADE", "ticker": "KXTEST",
        "status": "sealed", "contracts": 10, "price_usd": 0.50,
        "units": 1.5, "unit_dollars": 10.0, "notional_dollars": 7.50,
    }, "scratch.json:size")
    summary = audit.unit_summary([row])["stored_demo_snapshot"]
    assert summary["over_one_unit"] == 1
    assert summary["notional_mismatch_records"] == ["scratch.json:size"]


def test_nested_sizing_is_extracted_and_mock_order_link_stays_synthetic(tmp_path):
    pick = {
        "hash": "a" * 64,
        "type": "pick",
        "t_s": 1,
        "payload": {
            "environment": "mock-sandbox",
            "ticker": "KXTEST",
            "contracts": 10,
            "price_c": 50,
            "status": "sealed",
            "sizing": {"units": 0.5, "unit_dollars": 25.0, "notional_dollars": 5.0},
        },
        "prev_hash": "0" * 64,
    }
    # Use the payload-only algorithm implemented by the verifier.
    pick["hash"] = audit.hashlib.sha256(
        ("0" * 64 + audit.canonical(pick["payload"])).encode()
    ).hexdigest()
    order = {
        "hash": "b" * 64,
        "type": "order",
        "t_s": 2,
        "payload": {
            "ticker": "KXTEST",
            "sealed_pick_hash": pick["hash"],
            "order": {"ticker": "KXTEST", "count": 10, "price_c": 50,
                      "status": "FILLED", "order_id": "mock-1", "side": "bid"},
            "sizing": {"units": 0.5, "unit_dollars": 25.0, "notional_dollars": 5.0},
        },
        "prev_hash": pick["hash"],
    }
    order["hash"] = audit.hashlib.sha256(
        (pick["hash"] + audit.canonical(order["payload"])).encode()
    ).hexdigest()
    path = tmp_path / "mock.jsonl"
    path.write_text(audit.canonical(pick) + "\n" + audit.canonical(order) + "\n")
    findings = audit.Findings()
    rows = []
    audit.audit_structured_file(path, findings, rows, root=tmp_path)
    assert len(rows) == 2
    assert {row["class"] for row in rows} == {"synthetic_mock"}
    assert not any(row["verified_fill"] for row in rows)
    pick_row = next(row for row in rows if row["status"] == "sealed")
    assert pick_row["units"] == pytest.approx(0.5)
    assert pick_row["unit_dollars"] == pytest.approx(25.0)


def test_ledger_coverage_distinguishes_payload_only_chain(tmp_path):
    entry = {"seq": 0, "t_s": 1, "type": "pick", "payload": {"ticker": "KXTEST"},
             "prev_hash": "0" * 64}
    entry["hash"] = audit.hashlib.sha256(
        ("0" * 64 + audit.canonical(entry["payload"])).encode()
    ).hexdigest()
    path = tmp_path / "payload.jsonl"
    path.write_text(audit.canonical(entry) + "\n")
    result = audit.verify_jsonl_chain(path)
    assert result["status"] == "verified_with_exclusions"
    assert result["unhashed_fields"] == ["seq", "t_s", "type"]


def test_input_snapshot_detects_mutation(tmp_path):
    path = tmp_path / "input.json"
    path.write_text('{"value": 1}')
    before = audit.snapshot_inputs([path], tmp_path)
    path.write_text('{"value": 2}')
    after = audit.snapshot_inputs([path], tmp_path)
    assert before["input.json"]["sha256"] != after["input.json"]["sha256"]
    assert before["input.json"] != after["input.json"]


def test_scratch_end_to_end_audit_is_read_only_and_writes_only_outputs(tmp_path):
    root = tmp_path / "repo"
    data = root / "data"
    data.mkdir(parents=True)
    db_path = data / "savehumanity.db"
    conn = sqlite3.connect(db_path)
    conn.execute("""CREATE TABLE markets (
        ticker TEXT, series_ticker TEXT, title TEXT, category TEXT, league TEXT,
        yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL,
        open_interest REAL, volume REAL, close_time TEXT, source TEXT,
        retrieved_at REAL, market_kind TEXT
    )""")
    conn.execute("""CREATE TABLE price_ticks (
        id INTEGER, ticker TEXT, ts REAL, seconds_to_close REAL,
        yes_bid REAL, yes_ask REAL, yes_mid REAL, last_price REAL, source TEXT
    )""")
    close = datetime.fromtimestamp(2_000, timezone.utc).isoformat().replace("+00:00", "Z")
    conn.execute("INSERT INTO markets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
        "KXTEST", "KXTEST", "Example", "NBA", "NBA", 0.4, 0.44, 0.42,
        0.42, 10, 20, close, "kalshi_demo", 1_000.0, "full_game",
    ))
    conn.execute("INSERT INTO price_ticks VALUES (?,?,?,?,?,?,?,?,?)", (
        1, "KXTEST", 1_000.0, 1_000.0, 0.4, 0.44, 0.42, 0.42, "kalshi_demo",
    ))
    conn.commit()
    conn.close()
    (data / "records.json").write_text(json.dumps({
        "source": "SEED_SYNTHETIC", "decision": "TRADE", "ticker": "KXSEED",
        "status": "settled", "verified_final": True, "outcome": "yes",
        "contracts": 1, "price_usd": 0.5, "pnl_usd": 0.5,
    }))
    (root / "reports").mkdir()
    (root / "reports" / "audit_input.md").write_text("# scratch report\n")
    before = db_path.read_bytes()
    output = tmp_path / "output"
    result = audit.run_audit(root=root, output_dir=output)
    assert db_path.read_bytes() == before
    assert result["market"]["stored_demo"] == 1
    assert result["performance"]["eligible_verified_demo_settled"] == 0
    assert result["time_price"]["demo_ticks"] == 1
    assert result["input_changes"] == {"changed": [], "new": []}
    assert "data/savehumanity.db" in result["input_manifest"]
    assert len(result["output_files"]) == 5
    assert all(Path(path).exists() for path in result["output_files"])
    assert (output / "2ce1e202_report__sh-c61783bc80a1.md").read_text().find("seconds_to_close") >= 0
