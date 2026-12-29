import json
import sqlite3
from argparse import Namespace
from pathlib import Path

import savehumanity.category4 as category4
from savehumanity.category4 import (
    DEMO_PUBLIC_BASE,
    audit_price_moves,
    collect_command,
    collect_resolutions,
    coverage_snapshot,
    leaderboard_rows,
    position_audit_rows,
    render_category_report,
    replay_command,
    verify_market_payload,
)
from savehumanity.category4 import _validate_replay_resolutions
from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport


def original(ticker="KXHIGHNY-26DEC25-T51", result="no"):
    return {
        "ticker": ticker,
        "title": "archived title",
        "result": result,
        "resolved_yes_no": result,
        "status": "finalized",
        "source": "kalshi_demo_poll",
        "detected_at": "2026-12-26T14:00:00Z",
    }


def market(ticker="KXHIGHNY-26DEC25-T51", result="no", **changes):
    value = {
        "ticker": ticker,
        "title": "Will the maximum temperature be <51° on Dec 25, 2026?",
        "status": "finalized",
        "result": result,
        "settlement_ts": "2026-12-26T13:26:12Z",
        "settlement_value_dollars": "1.0000" if result == "yes" else "0.0000",
        "rules_primary": "If the maximum temperature is less than 51, resolve Yes.",
        "rules_secondary": "DEMO rules",
        "strike_type": "less",
        "floor_strike": 51,
    }
    value.update(changes)
    return value


def test_verify_requires_consistent_final_demo_evidence():
    row, reason = verify_market_payload(original(), market(), retrieved_at="2026-12-28T00:00:00Z")
    assert reason == "verified"
    assert row["verification_status"] == "verified_exchange"
    assert row["verification"]["source_url"].startswith(DEMO_PUBLIC_BASE)
    assert row["verification"]["payload_sha256"]
    assert row["detected_at"] == original()["detected_at"]
    assert row["verification"]["independent_crosschecked"] is False


def test_verify_rejects_result_conflict_and_missing_rules():
    row, reason = verify_market_payload(original(result="no"), market(result="yes"))
    assert reason == "archived_official_result_conflict"
    assert row["verification_status"] == "unverified"
    row, reason = verify_market_payload(original(), market(rules_primary=""))
    assert reason == "missing_primary_settlement_rules"
    assert row["verification_status"] == "unverified"


def test_verify_rejects_settlement_value_mismatch():
    row, reason = verify_market_payload(original(), market(settlement_value_dollars="1.0000"))
    assert reason == "settlement_value_result_mismatch"
    assert row["verification_status"] == "unverified"


def test_collector_is_unsigned_get_and_preserves_prior_and_failures():
    ticker = "KXHIGHNY-26DEC25-T51"
    transport = MockKalshiTransport({ticker: market()})
    client = KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)
    prior = [{
        **original("KXNBAGAME-26DEC25PHILAL-LAL", "no"),
        "verification_status": "verified",
        "verification": {"source_url": "https://example.com/final", "verified_at": "2026-12-26T00:00:00Z"},
    }]
    audited, summary = collect_resolutions(
        [original(), original("KXRAIN-26DEC25-NYC", "yes")],
        client,
        prior_verified=prior,
        now=lambda: "2026-12-28T00:00:00Z",
    )
    assert summary["requests_made"] == 2
    assert summary["verified_rows"] == 2  # one new DEMO row + reviewed prior row
    assert summary["orders_placed"] == 0
    assert all(call[0] == "GET" for call in transport.calls)
    assert all("KALSHI-ACCESS-SIGNATURE" not in call[2] for call in transport.calls)
    assert any(row["ticker"] == "KXRAIN-26DEC25-NYC" and row["verification_status"] == "unverified"
               for row in audited)
    assert any(row["ticker"] == prior[0]["ticker"] and row["verification_status"] == "verified"
               for row in audited)


def test_price_move_audit_excludes_open_book_and_warmup(tmp_path):
    path = tmp_path / "quotes.jsonl"
    rows = [
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 0,
         "yes_bid": 0.0, "yes_ask": 0.0, "source": "kalshi_demo_ws"},
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 100,
         "yes_bid": 0.2, "yes_ask": 0.3, "source": "kalshi_demo_ws"},
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 200,
         "yes_bid": 0.4, "yes_ask": 0.5, "source": "kalshi_demo_ws"},
        {"ticker": "KXRAIN-26DEC25-NYC", "channel": "ticker", "ts": 1000,
         "yes_bid": 0.6, "yes_ask": 0.7, "source": "kalshi_demo_ws"},
    ]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    moves, counters = audit_price_moves(path, ["KXRAIN-26DEC25-NYC"], min_history_seconds=600)
    # The 0.25 -> 0.45 move is warm-up; the established 0.45 -> 0.65 move remains.
    assert len(moves) == 1
    assert moves[0]["from_price"] == 0.45
    assert moves[0]["to_price"] == 0.65
    assert moves[0]["news_status"] == "NOT_COLLECTED"
    assert counters["moves_ge_threshold"] == 1


def test_collect_command_writes_durable_checkpoint(tmp_path, monkeypatch):
    ticker = "KXHIGHNY-26DEC25-T51"
    input_path = tmp_path / "input.jsonl"
    input_path.write_text(json.dumps(original()) + "\n" + json.dumps(original("KXRAIN-26DEC25-NYC", "yes")) + "\n")
    transport = MockKalshiTransport({ticker: market()})
    client = KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)
    monkeypatch.setattr(category4, "_client", lambda: client)
    out = tmp_path / "out"
    args = Namespace(input=str(input_path), prior=str(tmp_path / "missing-prior.jsonl"),
                     out_dir=str(out), delay=0, limit=None)
    assert collect_command(args) == 0
    checkpoint = json.loads((out / "checkpoint.json").read_text())
    assert checkpoint["verified_rows"] == 1
    assert checkpoint["audit_rows"] == 2
    assert checkpoint["execution_policy"].startswith("PAPER_RESEARCH_ONLY")
    assert Path(checkpoint["outputs"]["verified"]).is_file()
    assert Path(checkpoint["outputs"]["audit"]).is_file()
    assert any(path.name.startswith("category4_verified_resolutions__") for path in out.iterdir())


def test_report_preserves_category_metrics_and_entry_exit_evidence():
    position = {
        "scope": "holdout", "strategy_id": "SL2-TEST", "spec_sha256": "abc",
        "signal_hash": "def", "ticker": "KXRAIN-26DEC25-NYC", "category": "Weather",
        "side": "yes", "entry_time_utc": "2026-12-25T00:00:00Z", "entry_price": 0.4,
        "yes_bid": 0.3, "yes_ask": 0.4, "contracts": 10, "units": 1.0,
        "status": "settled", "settled_time_utc": "2026-12-26T00:00:00Z",
        "resolution_result": "yes", "outcome": "win", "pnl_usd": 6.0,
        "exit_reason": "paper settlement", "gates": [{"gate_name": "PROVENANCE", "passed": True}],
        "short_delta": 0.2, "long_delta": 0.1,
    }
    metrics = {
        "positions": 1, "settled": 1, "open": 0, "pnl_usd": 6.0,
        "cumulative_pnl_usd": 6.0, "cost_basis_usd": 4.0, "roi_on_settled_cost": 1.5,
        "win_rate": 1.0, "mean_model_ev_per_contract": 0.2,
        "mean_pnl_per_contract_ci95_normal": [0.6, 0.6], "max_drawdown_usd": 0.0,
        "risk_reward_mean_win_over_mean_loss": None,
    }
    payload = {
        "generated_at": "2026-12-28T00:00:00Z", "run_id": "run",
        "analysis_schema_version": "2.1", "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "inputs": {"archive": {"sha256": "a" * 64}, "resolutions": {"sha256": "b" * 64}},
        "split": {"resolved_markets": 1, "development_markets": 0, "holdout_markets": 1},
        "specs": [{"strategy_id": "SL2-TEST", "model": "market", "gate_names": ["PROVENANCE"]}],
        "runs": {"full": {}, "development": {}, "holdout": {
            "SL2-TEST": {"metrics": {**metrics, "by_category": [{"category": "Weather", **metrics}]},
                         "paper_entries": 1, "near_miss_count": 0, "failed_gate_counts": {},
                         "ledger_verify": {"ok": True}},
        }},
        "position_rows": [position],
    }
    audited = position_audit_rows(payload)
    assert audited[0]["settlement_payout"] == 1.0
    assert audited[0]["gross_price_move_usd"] == 0.6
    rows = leaderboard_rows(payload)
    assert {row["category"] for row in rows} == {"ALL", "Weather"}
    report = render_category_report(payload, [original()], None)
    assert "FLAGGED FOR REVIEW" in report
    assert "SL2-TEST" in report
    assert "Weather" in report
    assert "No orders" in report
    assert "NO-side entries use the explicitly labelled implied-NO complement assumption" in report


def test_verify_rejects_source_and_freshness_violations():
    row, reason = verify_market_payload(
        original(), market(), source_url=DEMO_PUBLIC_BASE + "/markets/ANOTHER-TICKER")
    assert reason == "non_demo_source_url"
    assert row["verification_status"] == "unverified"
    assert row["verification"]["payload_sha256"]

    early_observation = original()
    early_observation["detected_at"] = "2026-12-25T00:00:00Z"
    row, reason = verify_market_payload(
        early_observation, market(), retrieved_at="2026-12-26T00:00:00Z")
    assert reason == "settlement_after_retrieval"

    bad_observation = original()
    bad_observation["detected_at"] = "not-a-timestamp"
    row, reason = verify_market_payload(bad_observation, market())
    assert reason == "missing_observation_timestamp"

    row, reason = verify_market_payload(original(), market(resolved_yes_no="yes"))
    assert reason == "invalid_yes_no_result"


def test_collection_retains_verifier_rejection_and_input_failures():
    ticker = "KXHIGHNY-26DEC25-T51"
    transport = MockKalshiTransport({ticker: market(result="yes")})
    client = KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)
    audited, summary = collect_resolutions(
        [original(), original("not a valid ticker"), {}], client,
        now=lambda: "2026-12-28T00:00:00Z")
    assert summary["requests_made"] == 1
    assert summary["audit_rows"] == 3
    conflict = next(row for row in audited if row.get("ticker") == ticker)
    assert conflict["verification_reason"] == "archived_official_result_conflict"
    assert conflict["collection_error"] == conflict["verification_reason"]
    assert conflict["verification"]["payload_sha256"]
    assert any(row["verification_reason"] == "invalid_ticker" for row in audited)
    assert any(row["verification_reason"] == "missing_ticker" for row in audited)


def test_coverage_separates_verified_settlements_from_inventory(tmp_path):
    retrieved = "2026-12-28T00:00:00Z"
    weather, reason = verify_market_payload(original(), market(), retrieved_at=retrieved)
    assert reason == "verified"
    nba_ticker = "KXNBAGAME-26DEC25PHILAL-LAL"
    nba, reason = verify_market_payload(
        original(nba_ticker, "no"), market(nba_ticker, "no"), retrieved_at=retrieved)
    assert reason == "verified"
    unverified = original("KXBTC-26DEC2617-B40375", "no")
    probe = {
        "ts_utc": "2026-12-28T00:00:00Z",
        "categories": [
            {"category": "Sports", "universe_label": "sports", "open_markets": 10, "two_sided_markets": 2},
            {"category": "Climate and Weather", "universe_label": "weather", "open_markets": 3, "two_sided_markets": 1},
            {"category": "Crypto", "universe_label": "crypto", "open_markets": 5, "two_sided_markets": 1},
            {"category": "Entertainment", "universe_label": "other", "open_markets": 7, "two_sided_markets": 0},
        ],
    }
    db_path = tmp_path / "coverage.db"
    connection = sqlite3.connect(db_path)
    connection.execute("CREATE TABLE markets (ticker TEXT, category TEXT)")
    connection.execute("CREATE TABLE price_ticks (ticker TEXT)")
    connection.executemany("INSERT INTO markets VALUES (?, ?)", [
        (nba_ticker, "NBA"), ("KXRAIN-26DEC25-NYC", "Weather")])
    connection.execute("INSERT INTO price_ticks VALUES (?)", (nba_ticker,))
    connection.commit()
    connection.close()

    snapshot = coverage_snapshot([weather, nba, unverified], probe=probe, db_path=db_path)
    by_label = {row["label"]: row for row in snapshot["categories"]}
    assert snapshot["verified_ticker_count"] == 2
    assert by_label["weather"]["verified_resolutions"] == 1
    assert by_label["nba"]["verified_resolutions"] == 1
    assert by_label["sports"]["verified_resolutions"] == 1  # overlapping rollup
    assert by_label["nba"]["archived_markets"] == 1
    assert by_label["nba"]["archived_price_ticks"] == 1
    assert by_label["crypto"]["verified_resolutions"] == 0
    assert by_label["crypto"]["coverage_status"] == "inventory_or_prices_only_no_verified_settlements"
    assert by_label["other"]["open_markets"] == 7

    missing = coverage_snapshot([], probe={}, db_path=tmp_path / "missing.db")
    assert all(row["coverage_status"] == "unknown_database_unavailable"
               for row in missing["categories"])


def test_position_audit_fails_closed_on_contradictory_settlement():
    row = {
        "side": "yes", "resolution_result": "yes", "outcome": "loss",
        "status": "settled", "entry_price": 0.4,
    }
    audited = position_audit_rows({"position_rows": [row]})[0]
    assert audited["settlement_payout"] is None
    assert audited["gross_price_move_usd"] is None
    assert audited["audit_error"] == "settlement_outcome_conflict"


def test_replay_validation_and_compact_isolated_export(tmp_path, monkeypatch):
    verified, reason = verify_market_payload(original(), market(), retrieved_at="2026-12-28T00:00:00Z")
    assert reason == "verified"
    resolutions = tmp_path / "verified.jsonl"
    resolutions.write_text(json.dumps(verified) + "\n")
    assert _validate_replay_resolutions(resolutions)["rows"] == 1
    raw = tmp_path / "raw.jsonl"
    raw.write_text(json.dumps(original()) + "\n")
    try:
        _validate_replay_resolutions(raw)
    except ValueError as exc:
        assert "unverified" in str(exc)
    else:
        raise AssertionError("raw unverified resolutions must not be replayed")

    position = {
        "scope": "holdout", "strategy_id": "SL2-TEST", "ticker": "KXHIGHNY-26DEC25-T51",
        "category": "Weather", "side": "yes", "entry_price": 0.4,
        "status": "settled", "resolution_result": "no", "outcome": "loss",
        "entry_time_utc": "2026-12-25T00:00:00Z", "settled_time_utc": "2026-12-26T00:00:00Z",
        "gates": [],
    }
    near = {"scope": "holdout", "strategy_id": "SL2-TEST", "decision": "REJECT",
            "failed_gates": ["RISK_LIMITS"]}
    payload = {
        "run_id": "run", "generated_at": "2026-12-28T00:00:00Z",
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS",
        "inputs": {"archive": {"sha256": "a" * 64}, "resolutions": {"sha256": "b" * 64}},
        "split": {"resolved_markets": 1, "development_markets": 0, "holdout_markets": 1},
        "specs": [], "runs": {"full": {}, "development": {}, "holdout": {}},
        "position_rows": [position], "near_miss_rows": [near],
    }
    captured = {}

    def fake_run(**kwargs):
        captured.update(kwargs)
        return payload

    monkeypatch.setattr("savehumanity.strategy_lab.runner.run_experiment", fake_run)
    out = tmp_path / "out"
    out.mkdir()
    collection_checkpoint = out / "checkpoint.json"
    collection_checkpoint.write_text("collection checkpoint sentinel")
    args = Namespace(root=".", archive="unused-archive", resolutions=str(resolutions),
                     audit="", collection_summary="", out_dir=str(out),
                     report_dir=str(tmp_path / "reports"), bootstrap_iterations=1000,
                     include_near_miss_ledger=False)
    assert replay_command(args) == 0
    assert captured["write"] is False
    assert captured["spec_set"] == "v2"
    assert captured["include_ledgers"] is True
    assert collection_checkpoint.read_text() == "collection checkpoint sentinel"
    assert not list(out.glob("category4_near_misses__*.jsonl"))
    assert list(out.glob("category4_near_miss_summary__*.json"))
    assert list(out.glob("category4_replay_checkpoint__*.json"))
    assert (out / "replay_checkpoint.json").is_file()
    run_file = next(out.glob("category4_replay__*.json"))
    compact = json.loads(run_file.read_text())
    assert "position_rows" not in compact and "near_miss_rows" not in compact

    args.include_near_miss_ledger = True
    args.out_dir = str(tmp_path / "out-with-ledger")
    assert replay_command(args) == 0
    ledger = next((tmp_path / "out-with-ledger").glob("category4_near_misses__*.jsonl"))
    assert ledger.is_file()
    assert len(ledger.read_text().splitlines()) == 1


def test_duplicate_tickers_are_retained_but_never_verified():
    transport = MockKalshiTransport({"KXHIGHNY-26DEC25-T51": market()})
    client = KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)
    audited, summary = collect_resolutions([original(), original()], client)
    assert summary["requests_made"] == 0
    assert summary["verified_rows"] == 0
    assert len(audited) == 2
    assert {row["verification_reason"] for row in audited} == {"duplicate_ticker"}
    assert not transport.calls


def test_label_only_exchange_evidence_is_not_reused(tmp_path):
    ticker = "KXHIGHNY-26DEC25-T51"
    forged = original()
    forged.update({
        "verification_status": "verified_exchange",
        "settlement_ts": "2026-12-26T13:26:12Z",
        "source_url": DEMO_PUBLIC_BASE + "/markets/" + ticker,
        "verification": {
            "source_url": DEMO_PUBLIC_BASE + "/markets/" + ticker,
            "verified_at": "2026-12-26T13:26:12Z",
        },
    })
    transport = MockKalshiTransport({ticker: market()})
    client = KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)
    audited, summary = collect_resolutions([forged], client, now=lambda: "2026-12-28T00:00:00Z")
    assert summary["requests_made"] == 1
    assert len(transport.calls) == 1
    assert audited[0]["verification_status"] == "verified_exchange"
    assert audited[0]["verification"]["payload_sha256"]

    forged_path = tmp_path / "forged.jsonl"
    forged_path.write_text(json.dumps(forged) + "\n")
    try:
        _validate_replay_resolutions(forged_path)
    except ValueError:
        pass
    else:
        raise AssertionError("label-only exchange evidence must not pass replay validation")
