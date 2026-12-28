"""Offline regression tests for the read-only Strategy Lab.

These tests use synthetic quotes only to verify mechanisms.  They never label a
synthetic outcome as an official result or an exchange fill.
"""
from __future__ import annotations

import copy
import json
from dataclasses import replace
from pathlib import Path

import pytest

from savehumanity.strategy_lab.backtest import (
    evaluate_gates, metrics, replay, verify_chain,
)
from savehumanity.strategy_lab.calibration import (
    build_observations, paired_bootstrap, run_calibration, summarize_observations,
)
from savehumanity.strategy_lab.data import (
    Quote, Resolution, build_features, load_quotes, load_resolutions,
    make_signals, signals_for_resolution,
)
from savehumanity.strategy_lab.runner import run_experiment
from savehumanity.strategy_lab.verification import prepare_verified_resolutions, verify_resolutions
from savehumanity.strategy_lab.specs import (
    HARD_GATES, StrategySpec, common_thresholds, spec_sha256, v1_specs, v2_specs,
    write_frozen_specs,
)


def _quote(ticker: str, ts: float, mid: float, *, source: str = "kalshi_demo_ws",
           bid: float | None = None, ask: float | None = None) -> Quote:
    bid = mid - 0.01 if bid is None else bid
    ask = mid + 0.01 if ask is None else ask
    return Quote(ticker, ts, bid, ask, (bid + ask) / 2, source, "ticker", "active", 100.0, "Test wins")


def _resolution(ticker: str, ts: float, result: str = "yes") -> Resolution:
    verification = {
        "source_url": "https://example.invalid/verified-final",
        "verified_at": "1970-01-01T00:00:00Z",
        "method": "synthetic unit-test evidence",
    }
    return Resolution(ticker, ts, result, "finalized", "kalshi_demo_poll", "Test wins", {
        "verification_status": "verified", "verification": verification,
    })


def _spec(strategy_id: str = "SL-TEST-HARD4-V1") -> StrategySpec:
    thresholds = common_thresholds()
    thresholds["min_move_usd"] = 0.0
    return StrategySpec(strategy_id, "momentum_blend", HARD_GATES, 1.0, thresholds)


def _signal(spec: StrategySpec, quote: Quote, resolution: Resolution, feature_index: int = -1):
    features = build_features([quote], spec) if feature_index == -1 else None
    # Build a small established history so the feature is well formed.
    history = [_quote(quote.ticker, quote.ts - (8 - i) * 100, 0.20 + i * 0.01) for i in range(8)]
    history.append(quote)
    features = build_features(history, spec)
    signals = make_signals(spec, features[feature_index], resolution, "NBA")
    assert signals, "test fixture must produce a positive-EV side"
    return signals[0]


def _calibration_fixture(tmp_path: Path, result: str = "yes") -> tuple[Path, Path]:
    ticker = "KXNBAGAME-TEST-CAL"
    archive = tmp_path / "calibration_archive.jsonl"
    archive.write_text("".join(json.dumps({
        "channel": "ticker", "ticker": ticker, "ts": ts,
        "yes_bid": bid, "yes_ask": ask, "source": "kalshi_demo_ws",
    }) + "\n" for ts, bid, ask in [(100, .20, .22), (200, .60, .62), (300, .90, .91)]))
    resolutions = tmp_path / f"calibration_resolutions_{result}.jsonl"
    resolutions.write_text(json.dumps({
        "ticker": ticker, "detected_at": "1970-01-01T00:04:10Z", "result": result,
        "status": "finalized", "source": "kalshi_demo_poll", "title": "Test wins",
        "verification_status": "verified",
        "verification": {"source_url": "https://example.invalid/final", "verified_at": "1970-01-01T00:05:00Z"},
    }) + "\n")
    return archive, resolutions


def test_calibration_excludes_post_resolution_quotes_and_does_not_use_outcome(tmp_path):
    archive, resolutions = _calibration_fixture(tmp_path)
    observations, metadata = build_observations(archive=archive, resolutions_path=resolutions)
    assert observations
    assert {row["quote_ts"] for row in observations} == {200.0}
    assert all(row["resolution_ts"] == 250.0 for row in observations)
    baseline = next(row for row in observations if row["model"] == "market_baseline")
    assert baseline["model_p_yes"] == pytest.approx(.61)
    assert baseline["outcome_yes"] == 1
    assert metadata["split"]["resolved_markets"] == 1

    other_archive, other_resolutions = _calibration_fixture(tmp_path, "no")
    other, _ = build_observations(archive=other_archive, resolutions_path=other_resolutions)
    assert [row["model_p_yes"] for row in observations] == [row["model_p_yes"] for row in other]


def test_calibration_metrics_bootstrap_and_durable_outputs(tmp_path):
    archive, resolutions = _calibration_fixture(tmp_path)
    payload = run_calibration(root=tmp_path, archive=archive, resolutions_path=resolutions,
                              write=True, bootstrap_iterations=20)
    baseline = next(row for row in payload["summary"]
                    if row["model"] == "market_baseline" and row["scope"] == "holdout")
    assert baseline["n"] == 1
    assert baseline["brier"] == pytest.approx((.61 - 1) ** 2)
    assert baseline["accuracy"] == 1.0
    assert payload["paired_holdout_comparisons"][0]["n_paired"] == 1
    assert payload["execution_policy"] == "PAPER_RESEARCH_ONLY_NO_ORDERS"
    for relative in payload["outputs"].values():
        assert (tmp_path / relative).exists(), relative
    assert "NO ORDERS PLACED" in (tmp_path / payload["outputs"]["report"]).read_text()


def test_frozen_grid_has_requested_gate_counts_and_hard_vetoes():
    specs = v1_specs()
    assert len(specs) == 15
    assert {len(s.gate_names) for s in specs} == {4, 6, 8, 9, 10}
    for spec in specs:
        assert set(HARD_GATES) <= set(spec.gate_names)
        assert len(spec.gate_names) == len(set(spec.gate_names))
        assert spec.payload()["execution_policy"] == "PAPER_RESEARCH_ONLY_NO_ORDERS"


def test_v2_gate_ladder_covers_four_through_ten_with_hard_vetoes():
    specs = v2_specs()
    assert len(specs) == 35
    assert {len(spec.gate_names) for spec in specs} == set(range(4, 11))
    assert len({spec.strategy_id for spec in specs}) == len(specs)
    for spec in specs:
        assert set(HARD_GATES) <= set(spec.gate_names)
        assert len(spec.gate_names) == len(set(spec.gate_names))
        assert spec.min_gate_fraction == .75
        assert spec.version == "2.0.0"
        assert spec.payload()["execution_policy"] == "PAPER_RESEARCH_ONLY_NO_ORDERS"


def test_frozen_spec_change_cannot_reuse_strategy_id(tmp_path):
    spec = _spec("SL-FREEZE-TEST-V1")
    write_frozen_specs(tmp_path, [spec])
    changed = replace(spec, thresholds={**spec.thresholds, "max_move_z": 3.0})
    with pytest.raises(ValueError, match="changed in place"):
        write_frozen_specs(tmp_path, [changed])
    assert len(list(tmp_path.glob("*.json"))) == 1


def test_ingest_excludes_empty_books_and_resolution_cutoff(tmp_path):
    ticker = "KXNBAGAME-TEST-A"
    rows = [
        {"channel": "ticker", "ticker": ticker, "ts": 100, "yes_bid": .20, "yes_ask": .22, "source": "kalshi_demo_ws"},
        {"channel": "ticker", "ticker": ticker, "ts": 200, "yes_bid": 0, "yes_ask": 1, "source": "kalshi_demo_ws"},
        {"channel": "ticker", "ticker": ticker, "ts": 300, "yes_bid": .30, "yes_ask": .32, "source": "kalshi_demo_ws"},
        {"channel": "ticker", "ticker": ticker, "ts": 400, "yes_bid": .90, "yes_ask": .91, "source": "kalshi_demo_ws"},
    ]
    archive = tmp_path / "quotes.jsonl"
    archive.write_text("".join(json.dumps(row) + "\n" for row in rows))
    resolution_path = tmp_path / "resolutions.jsonl"
    resolution_path.write_text(json.dumps({
        "ticker": ticker, "detected_at": "1970-01-01T00:06:40Z", "result": "yes",
        "status": "finalized", "source": "kalshi_demo_poll", "title": "Test wins",
        "verification_status": "verified",
        "verification": {"source_url": "https://example.invalid/final", "verified_at": "1970-01-01T00:00:00Z"},
    }) + "\n")
    resolutions, _ = load_resolutions(resolution_path)
    quotes, counters = load_quotes(archive, resolutions)
    assert [q.ts for q in quotes[ticker]] == [100, 300, 400]
    assert counters["invalid_or_empty_book"] == 1
    resolution = resolutions[ticker]
    signals = signals_for_resolution(_spec(), quotes[ticker], resolution, "NBA")
    assert all(signal.ts < resolution.detected_at for signal in signals)
    assert all(signal.ts != 400 for signal in signals)


def test_verified_label_without_evidence_is_not_loaded(tmp_path):
    ticker = "KXNBAGAME-TEST-NOEVIDENCE"
    path = tmp_path / "resolutions.jsonl"
    path.write_text(json.dumps({
        "ticker": ticker, "detected_at": "1970-01-01T00:06:40Z", "result": "yes",
        "status": "finalized", "source": "kalshi_demo_poll",
        "verification_status": "verified",
    }) + "\n")
    resolutions, counters = load_resolutions(path)
    assert resolutions == {}
    assert counters["unverified"] == 1


def test_ambiguous_same_timestamp_quotes_are_not_used(tmp_path):
    ticker = "KXNBAGAME-TEST-B"
    rows = [
        {"channel": "ticker", "ticker": ticker, "ts": 100, "yes_bid": .2, "yes_ask": .21, "source": "kalshi_demo_ws"},
        {"channel": "ticker", "ticker": ticker, "ts": 100, "yes_bid": .8, "yes_ask": .81, "source": "kalshi_demo_ws"},
    ]
    archive = tmp_path / "quotes.jsonl"
    archive.write_text("".join(json.dumps(row) + "\n" for row in rows))
    quotes, counters = load_quotes(archive, [ticker])
    assert quotes[ticker] == []
    assert counters["ambiguous_same_timestamp"] == 1


def test_entry_hash_precedes_outcome_and_yes_settlement_pnl():
    spec = _spec()
    ticker = "KXNBAGAME-TEST-C"
    resolution = _resolution(ticker, 2000, "yes")
    quote = _quote(ticker, 1900, .50)
    signal = _signal(spec, quote, resolution)
    assert "resolution_result" not in signal.audit_payload()
    result = replay(spec, {ticker: [signal]}, {ticker: resolution})
    assert len(result["positions"]) == 1
    position = result["positions"][0]
    assert position["status"] == "settled" and position["outcome"] == "win"
    expected = position["contracts"] * (1 - position["entry_price"] - position["fee_per_contract"])
    assert position["pnl_usd"] == pytest.approx(expected)
    assert result["ledger_verify"]["ok"]
    assert verify_chain(result["ledger"])["ok"]


def test_no_side_uses_complement_and_loss_is_not_flipped():
    spec = _spec()
    ticker = "KXNBAGAME-TEST-D"
    resolution = _resolution(ticker, 2000, "yes")
    quote = _quote(ticker, 1900, .20)
    # Select the NO side explicitly; its entry is 1-YES-bid.  A down move
    # makes implied-NO the positive-EV side in this fixture.
    history = [_quote(ticker, 1100 + i * 100, .50 - i * .01) for i in range(8)]
    history.append(quote)
    feature = build_features(history, spec)[-1]
    no_signal = next(s for s in make_signals(spec, feature, resolution, "NBA") if s.side == "no")
    assert no_signal.complement_assumed
    assert no_signal.entry_price == pytest.approx(1 - quote.bid)
    result = replay(spec, {ticker: [no_signal]}, {ticker: resolution})
    position = result["positions"][0]
    assert position["outcome"] == "loss"
    assert position["pnl_usd"] < 0


def test_duplicate_open_ticker_is_rejected_not_stacked():
    spec = _spec()
    ticker = "KXNBAGAME-TEST-E"
    resolution = _resolution(ticker, 3000, "yes")
    first = _signal(spec, _quote(ticker, 1900, .50), resolution)
    second = replace(first, ts=2000, signal_hash="f" * 64)
    result = replay(spec, {ticker: [first, second]}, {ticker: resolution})
    assert len(result["positions"]) == 1
    rejected = [e for e in result["evaluations"] if e["signal_hash"] == second.signal_hash]
    assert len(rejected) == 1 and rejected[0]["decision"] == "REJECT"
    assert "RISK_LIMITS" in rejected[0]["failed_gates"]


def test_prefix_replay_does_not_change_earlier_entry():
    spec = _spec()
    ticker1, ticker2 = "KXNBAGAME-TEST-F1", "KXNBAGAME-TEST-F2"
    r1 = _resolution(ticker1, 2000, "yes")
    r2 = _resolution(ticker2, 5000, "no")
    s1 = _signal(spec, _quote(ticker1, 1900, .50), r1)
    s2 = _signal(spec, _quote(ticker2, 4900, .50), r2)
    alone = replay(spec, {ticker1: [s1]}, {ticker1: r1})
    combined = replay(spec, {ticker1: [s1], ticker2: [s2]}, {ticker1: r1, ticker2: r2})
    first_alone = alone["positions"][0]
    first_combined = next(p for p in combined["positions"] if p["ticker"] == ticker1)
    assert first_alone == first_combined


def test_metrics_empty_sample_is_not_zero_roi_and_drawdown_is_realized():
    empty = metrics([])
    assert empty["settled"] == 0 and empty["roi_on_settled_cost"] is None
    base = {
        "status": "settled", "outcome": "win", "cost_basis_usd": 10.0,
        "pnl_usd": 5.0, "contracts": 10, "entry_price": 1.0,
        "fee_per_contract": 0.0, "ev_per_contract": 0.1,
        "settled_at": 1.0, "position_id": "a", "complement_assumed": False,
    }
    loss = {**base, "outcome": "loss", "pnl_usd": -10.0, "position_id": "b", "settled_at": 2.0}
    result = metrics([base, loss], bankroll_usd=100.0)
    assert result["settled"] == 2 and result["pnl_usd"] == -5.0
    assert result["max_drawdown_usd"] == 10.0
    assert result["roi_on_settled_cost"] == -0.25


def test_unverified_resolution_is_excluded_and_negative_candidates_are_audited(tmp_path):
    raw = {"ticker": "KXNBAGAME-TEST-U", "detected_at": "1970-01-01T00:00:00Z",
           "result": "yes", "status": "finalized", "source": "kalshi_demo_poll"}
    path = tmp_path / "raw.jsonl"
    path.write_text(json.dumps(raw) + "\n")
    loaded, counters = load_resolutions(path)
    assert loaded == {} and counters["unverified"] == 1

    spec = _spec()
    ticker = "KXNBAGAME-TEST-NEG"
    resolution = _resolution(ticker, 2000, "yes")
    quotes = [_quote(ticker, 1000 + i * 100, .50) for i in range(9)]
    feature = build_features(quotes, spec)[-1]
    signals = make_signals(spec, feature, resolution, "NBA")
    assert len(signals) == 2
    assert all(s.units == 0 and s.contracts == 0 and s.ev_per_contract <= 0 for s in signals)
    result = replay(spec, {ticker: signals}, {ticker: resolution})
    assert result["positions"] == []
    assert len(result["evaluations"]) == 2
    assert len(result["near_misses"]) == 2


def test_verifier_rejects_stale_verified_label_without_current_public_final(tmp_path):
    row = {"ticker": "KXNFLGAME-26DEC27TBATL-TB", "detected_at": "2026-12-28T00:00:00Z",
           "result": "yes", "status": "finalized", "source": "kalshi_demo_poll",
           "verification_status": "verified",
           "verification": {"source_url": "https://example.invalid/stale", "verified_at": "2026-12-28T00:00:00Z"}}
    audited, _ = verify_resolutions(tmp_path, [row])
    assert audited[0]["verification_status"] == "unverified"
    assert audited[0]["verification_reason"] == "no_unique_public_final_match"


def test_verifier_requires_unique_consistent_final_and_supports_feed_only(tmp_path):
    root = tmp_path
    finals_dir = root / "data" / "finals"
    feeds_dir = root / "data" / "feeds"
    finals_dir.mkdir(parents=True)
    feeds_dir.mkdir(parents=True)
    header = ("game_id,league,date,home_team,home_abbr,away_team,away_abbr,home_score,away_score,"
              "home_period_scores,away_period_scores,venue,verified_official_final,source,settled_stamp,source_url\n")
    csv_row = ("g1,NFL,2026-12-27T18:00Z,Atlanta Falcons,ATL,Tampa Bay Buccaneers,TB,9,26,"
               "3|3|3|0,7|13|3|3,Test Stadium,true,public final,2026-12-28T00:00:00Z,\n")
    (finals_dir / "official_finals_feed.csv").write_text(header + csv_row)
    feed = {"source_url": "https://example.invalid/football/nfl/scoreboard", "fetched_at": "2026-12-28T00:00:00Z",
            "games": [{"game_id": "g1", "date": "2026-12-27T18:00Z", "status": "STATUS_FINAL",
                       "away": {"abbrev": "TB", "score": 26, "linescores": [7, 13, 3, 3]},
                       "home": {"abbrev": "ATL", "score": 9, "linescores": [3, 3, 3, 0]}}]}
    feed_path = feeds_dir / "schedule_NFL_20261227.json"
    feed_path.write_text(json.dumps(feed))
    row = {"ticker": "KXNFLGAME-26DEC27TBATL-TB", "detected_at": "2026-12-28T00:00:00Z",
           "result": "yes", "status": "finalized", "source": "kalshi_demo_poll", "title": "Tampa Bay wins"}
    audited, _ = verify_resolutions(root, [row])
    assert audited[0]["verification_status"] == "verified"
    assert audited[0]["verification"]["game_id"] == "g1"

    # Feed-only verification is allowed when the payload itself is complete.
    (finals_dir / "official_finals_feed.csv").unlink()
    audited, _ = verify_resolutions(root, [row])
    assert audited[0]["verification_status"] == "verified"

    # A conflicting valid final is rejected rather than selectively chosen.
    (finals_dir / "official_finals_feed.csv").write_text(header + csv_row)
    feed["games"][0]["away"]["score"] = 25
    feed["games"][0]["away"]["linescores"] = [7, 12, 3, 3]
    feed_path.write_text(json.dumps(feed))
    audited, _ = verify_resolutions(root, [row])
    assert audited[0]["verification_status"] == "unverified"


def test_independent_web_final_supplies_provenance_but_cannot_override_conflict(tmp_path):
    finals_dir = tmp_path / "data" / "finals"
    finals_dir.mkdir(parents=True)
    header = ("game_id,league,date,home_team,home_abbr,away_team,away_abbr,home_score,away_score,"
              "home_period_scores,away_period_scores,venue,verified_official_final,source,settled_stamp,source_url\n")
    csv_row = ("g1,NFL,2026-12-27T18:00Z,Atlanta Falcons,ATL,Tampa Bay Buccaneers,TB,9,26,"
               "3|3|3|0,7|13|3|3,Test Stadium,true,public final,2026-12-28T00:00:00Z,\n")
    (finals_dir / "official_finals_feed.csv").write_text(header + csv_row)
    web_record = {"game_id": "g1", "league": "NFL", "date": "2026-12-27",
                  "away_abbr": "TB", "home_abbr": "ATL", "away_score": 26, "home_score": 9,
                  "away_period_scores": [7, 13, 3, 3], "home_period_scores": [3, 3, 3, 0],
                  "completed": True, "source_url": "https://example.invalid/football/nfl/final",
                  "retrieved_at": "2026-12-28T00:00:00Z", "verification_method": "public final table"}
    web_path = finals_dir / "independent_web_finals.json"
    web_path.write_text(json.dumps({"records": [web_record]}))
    row = {"ticker": "KXNFLGAME-26DEC27TBATL-TB", "detected_at": "2026-12-28T00:00:00Z",
           "result": "yes", "status": "finalized", "source": "kalshi_demo_poll"}
    audited, summary = verify_resolutions(tmp_path, [row])
    assert audited[0]["verification_status"] == "verified"
    assert audited[0]["verification"]["independent_crosschecked"] is True
    assert audited[0]["verification"]["source_url"] == web_record["source_url"]
    assert summary["finals"]["independent_web_records"] == 1

    web_record["away_period_scores"] = [7, 12, 3, 3]
    web_path.write_text(json.dumps({"records": [web_record]}))
    audited, _ = verify_resolutions(tmp_path, [row])
    assert audited[0]["verification_status"] == "unverified"


def test_prepare_summary_keeps_counts_and_relative_artifact_paths(tmp_path):
    source = tmp_path / "input.jsonl"
    source.write_text(json.dumps({
        "ticker": "KXRAIN-TEST", "detected_at": "2026-12-28T00:00:00Z", "result": "yes",
        "status": "finalized", "source": "kalshi_demo_poll",
    }) + "\n")
    summary = prepare_verified_resolutions(tmp_path, source)
    assert summary["verified"] == 0 and summary["verified_rows"] == 0
    assert summary["audit"] == "data/strategy_lab/resolution_audit.jsonl"
    assert summary["verified_artifact"] == "data/strategy_lab/verified_resolutions.jsonl"


def test_collector_preserves_raw_payload_and_retrieval_envelope(tmp_path, monkeypatch):
    import savehumanity.strategy_lab.collect as collect_module
    body = json.dumps({"events": [{"id": "g1"}]}).encode()
    metadata = {"source_url": "https://example.invalid/scoreboard", "retrieved_at": "2026-12-28T00:00:00Z",
                "http_status": 200, "league": "NFL", "date": "20261227", "bytes": len(body),
                "sha256": __import__("hashlib").sha256(body).hexdigest()}
    monkeypatch.setattr(collect_module, "fetch_scoreboard", lambda league, date: (body, metadata))
    summary = collect_module.collect_feeds(root=tmp_path, dates=["20261227"], leagues=["NFL"])
    assert summary["successes"] == 1
    record = summary["records"][0]
    assert Path(record["raw_path"]).read_bytes() == body
    envelope = json.loads(Path(record["path"]).read_text())
    assert envelope["source_url"] == metadata["source_url"]
    assert envelope["raw_payload_sha256"] == metadata["sha256"]


def test_spec_set_output_namespaces_cannot_overlap(tmp_path):
    missing_archive = tmp_path / "missing-archive.jsonl"
    missing_resolutions = tmp_path / "missing-resolutions.jsonl"
    with pytest.raises(ValueError, match="v2 uses the fixed"):
        run_experiment(root=tmp_path, archive=missing_archive, resolutions_path=missing_resolutions,
                       spec_set="v2", namespace="strategy_lab", write=False)
    with pytest.raises(ValueError, match="v1 uses the fixed"):
        run_experiment(root=tmp_path, archive=missing_archive, resolutions_path=missing_resolutions,
                       spec_set="v1", namespace="strategy_lab_v2", write=False)


def test_runner_writes_reproducible_read_only_artifacts(tmp_path):
    archive = tmp_path / "archive.jsonl"
    resolutions = tmp_path / "resolutions.jsonl"
    rows = []
    resolution_rows = []
    for j in range(4):
        ticker = f"KXNBAGAME-TEST-R{j}"
        base = 1000 + j * 10000
        for i, mid in enumerate([.20, .21, .22, .23, .24, .50, .51, .52]):
            rows.append({"channel": "ticker", "ticker": ticker, "ts": base + i * 100,
                         "yes_bid": mid - .01, "yes_ask": mid + .01,
                         "volume_fp": "100", "source": "kalshi_demo_ws"})
        resolution_rows.append({"ticker": ticker, "detected_at": base + 1000,
                                "result": "yes" if j % 2 == 0 else "no", "status": "finalized",
                                "source": "kalshi_demo_poll", "title": "Test wins",
                                "verification_status": "verified",
                                "verification": {"source_url": "https://example.invalid/final",
                                                 "verified_at": "1970-01-01T00:00:00Z"}})
    archive.write_text("".join(json.dumps(row) + "\n" for row in rows))
    resolutions.write_text("".join(json.dumps(row) + "\n" for row in resolution_rows))
    payload = run_experiment(root=tmp_path, archive=archive, resolutions_path=resolutions,
                             write=True, bootstrap_iterations=10)
    assert payload["execution_policy"] == "PAPER_RESEARCH_ONLY_NO_ORDERS"
    for relative in payload["outputs"].values():
        assert (tmp_path / relative).exists(), relative
    run_json = json.loads((tmp_path / payload["outputs"]["run"]).read_text())
    assert run_json["run_id"] == payload["run_id"]
    checkpoint = json.loads((tmp_path / "data/strategy_lab/checkpoint.json").read_text())
    assert checkpoint["status"] == "complete_read_only_paper"
    v1_report = (tmp_path / "reports/STRATEGY_LAB_LEADERBOARD.md").read_text()
    assert "PAPER RESEARCH ONLY" in v1_report
    assert "permissive HARD4 and CORE6" in v1_report

    v2 = run_experiment(root=tmp_path, archive=archive, resolutions_path=resolutions,
                        write=True, bootstrap_iterations=2, spec_set="v2")
    assert v2["spec_set"] == "v2" and len(v2["specs"]) == 35
    assert v2["analysis_schema_version"] == "2.1"
    assert v2["outputs"]["run"].startswith("data/strategy_lab_v2/")
    assert v2["outputs"]["checkpoint"] == "data/strategy_lab_v2/checkpoint.json"
    v2_report = (tmp_path / v2["outputs"]["report"]).read_text()
    assert "Gate-count sensitivity" in v2_report
    assert "Analysis schema 2.1" in v2_report
    assert "does not make eligibility strictly nested" in v2_report
    assert "4/4; 0 max failed" in v2_report
    assert "4/5; 1 max failed" in v2_report
    assert "8/10; 2 max failed" in v2_report
    assert "permissive HARD4 and CORE6" not in v2_report
    assert all("metric_variants" in row for row in v2["gate_count_sensitivity"])
    for relative in v2["outputs"].values():
        assert (tmp_path / relative).exists(), relative
