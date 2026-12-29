"""Regression tests for the read-only archived-DEMO replay adapter."""
from __future__ import annotations

import csv
import gzip
import json
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import pytest

from savehumanity.archive_io import iter_archive_rows, parse_timestamp
from savehumanity.maxexec_c57367ad import calibration_from_resolutions, load_archive
from sh_4262360a.demo_replay import (
    DEFAULT_ARCHIVE,
    DEFAULT_FINALS,
    DEFAULT_RESOLUTIONS,
    DEMO_ARCHIVE_EVIDENCE,
    OFFICIAL_EVIDENCE,
    load_resolutions,
    parse_full_game_ticker,
    prepare_replay,
    run_replay,
)
from sh_4262360a.models import StrategySpec, default_thresholds
from sh_4262360a.sample_data import sample_observations
from sh_4262360a.walkforward import run_walkforward


def _spec():
    return StrategySpec(
        strategy_id="SH-TEST-DEMO-REPLAY",
        signal="test-only frozen replay specification",
        universe=("NBA",),
        thresholds=default_thresholds(),
    )


def _write_fixture(tmp_path: Path) -> tuple[Path, Path, Path]:
    tip = datetime(2026, 12, 25, 22, 0, tzinfo=timezone.utc).timestamp()
    archive = tmp_path / "archive.jsonl.gz"
    rows = []
    for ticker, bid, ask in (
        ("KXNBAGAME-26DEC25PHILAL-PHI", 0.40, 0.45),
        ("KXNBAGAME-26DEC25PHILAL-LAL", 0.50, 0.55),
    ):
        rows.extend([
            {"ticker": ticker, "ts": tip - 100, "price_usd": 0.50,
             "yes_bid_dollars": str(bid), "yes_ask_dollars": str(ask),
             "volume_24h_fp": "10.0", "source": "kalshi_demo_poll",
             "source_url": "https://demo.invalid/markets"},
            # Later rows must not replace the pre-tip quote.
            {"ticker": ticker, "ts": tip + 1, "price_usd": 0.99,
             "yes_bid_dollars": "0.98", "yes_ask_dollars": "0.99",
             "volume_24h_fp": "999.0", "source": "kalshi_demo_poll"},
            # Trade-only rows are not entry quotes.
            {"ticker": ticker, "ts": tip - 50, "channel": "trade",
             "price_usd": 0.01, "count_fp": "1.0", "source": "kalshi_demo_ws"},
        ])
    with gzip.open(archive, "wt", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row) + "\n")

    finals = tmp_path / "finals.csv"
    fields = ["game_id", "league", "date", "home_team", "home_abbr", "away_team", "away_abbr",
              "home_score", "away_score", "home_period_scores", "away_period_scores", "venue",
              "verified_official_final", "source", "settled_stamp"]
    with finals.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerow({
            "game_id": "G1", "league": "NBA", "date": "2026-12-25T22:00Z",
            "home_team": "Los Angeles Lakers", "home_abbr": "LAL",
            "away_team": "Philadelphia 76ers", "away_abbr": "PHI",
            "home_score": "104", "away_score": "126", "home_period_scores": "",
            "away_period_scores": "", "venue": "test", "verified_official_final": "true",
            "source": "test official feed", "settled_stamp": "2026-12-26T01:00Z",
        })
    resolutions = tmp_path / "resolutions.jsonl"
    resolutions.write_text(json.dumps({
        "ticker": "KXNBAGAME-26DEC25PHILAL-LAL", "detected_at": "2026-12-26T01:00Z",
        "result": "yes", "price_usd": 1.0, "source": "kalshi_demo_poll",
    }) + "\n", encoding="utf-8")
    return archive, finals, resolutions


def test_ticker_date_is_yymmd_and_gzip_rows_stream(tmp_path):
    parts = parse_full_game_ticker("KXNBAGAME-26DEC25PHILAL-LAL")
    assert parts["date_label"] == "26DEC25"
    assert datetime.fromtimestamp(parts["date_ts"], timezone.utc).date().isoformat() == "2026-12-25"
    archive, _, _ = _write_fixture(tmp_path)
    counters = {}
    rows = list(iter_archive_rows(archive, counters))
    assert len(rows) == 6
    assert counters["rows"] == 6
    series, _ = load_archive(archive)
    assert len(series) == 2


def test_prepare_replay_excludes_post_tip_and_resolution_prices(tmp_path):
    archive, finals, resolutions = _write_fixture(tmp_path)
    prepared = prepare_replay(archive, finals, resolutions)
    assert prepared["join_audit"]["matched_games"] == 1
    assert len(prepared["observations"]) == 1
    obs = prepared["observations"][0]
    assert obs.evidence_class == DEMO_ARCHIVE_EVIDENCE
    assert obs.metadata["settlement_evidence_class"] == OFFICIAL_EVIDENCE
    assert obs.metadata["final_timestamp_verified"] is False
    assert obs.metadata["result_available_at"] == "2026-12-26T01:00:00Z"
    assert obs.market_home_price == 0.55
    assert obs.market_away_price == 0.45
    assert parse_full_game_ticker(obs.market_ticker)["date_label"] == "26DEC25"
    assert obs.metadata["quote_pair"]["home"]["ts"] < parse_timestamp(obs.metadata["pre_tip_cutoff"])
    # The selected quote is the old ask, not the later 0.99 ask.
    assert obs.metadata["quote_pair"]["home"]["ask"] == 0.55
    assert obs.metadata["quote_pair"]["away"]["ask"] == 0.45
    assert obs.injury_status_known is False
    # Sports calibration has an explicit pre-tip cutoff as well as detection cutoff.
    calibration = prepared["resolution_calibration"]
    assert calibration["pre_tip_cutoff_required"] is True
    assert calibration["verified_out_of_sample"] is False


def test_calibration_tip_cutoff_rejects_post_game_prices():
    series = {"T": {"series": [(10.0, 0.2, None, None), (20.0, 0.9, None, None)]}}
    resolutions = [{"ticker": "T", "detected_at": 30.0, "result": "yes"}]
    result = calibration_from_resolutions(series, resolutions, tip_by_ticker={"T": 15.0})
    assert result["joined"] == 1
    assert result["buckets"][0]["mean_last_price"] == 0.2
    missing = calibration_from_resolutions(series, resolutions, tip_by_ticker={})
    assert missing["joined"] == 0
    assert missing["skipped"]["no_pre_tip_cutoff"] == 1


def test_result_availability_not_start_like_final_at_controls_calibration():
    rows = sample_observations(2)
    base = datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp()
    first, second = rows
    first = replace(first, game_id="A", evaluated_at=base, tip_time=base + 100,
                    final_at=base + 200, retrieved_at=base - 100)
    second = replace(second, game_id="B", evaluated_at=base + 300, tip_time=base + 400,
                     final_at=base + 500, retrieved_at=base + 200)
    for row in (first, second):
        row.metadata["result_available_at"] = base + 1000
        row.metadata["result_availability_basis"] = "test retrieval time"
        row.metadata["calibration_class"] = DEMO_ARCHIVE_EVIDENCE
    result = run_walkforward([first, second], spec=_spec(), n_sims=500, seed=4)
    assert all(record["calibration"]["n"] == 0 for record in result["records"])


def test_pre_tip_result_availability_is_not_settled_or_used_for_calibration():
    first, second = sample_observations(2)
    first_meta = dict(first.metadata)
    first_meta.update({
        "calibration_class": DEMO_ARCHIVE_EVIDENCE,
        "result_available_at": parse_timestamp(first.tip_time) - 1,
    })
    second_meta = dict(second.metadata)
    second_meta.update({
        "calibration_class": DEMO_ARCHIVE_EVIDENCE,
        "result_available_at": second.final_at,
    })
    first = replace(first, metadata=first_meta)
    second = replace(second, metadata=second_meta)
    result = run_walkforward([first, second], spec=_spec(), n_sims=500)
    assert result["records"][0]["decision"] == "REJECT"
    assert result["records"][0]["outcome"] is None
    assert result["records"][0]["settled"] is False
    assert "FRESHNESS" in result["records"][0]["failed_gates"]
    assert result["records"][1]["calibration"]["n"] == 0
    assert [row["game_id"] for row in result["prediction_history"]] == [second.game_id]


def test_resume_state_exactly_matches_uninterrupted_run():
    rows = sample_observations(7)
    spec = _spec()
    full = run_walkforward(rows, spec=spec, n_sims=500, seed=77)
    assert full["performance"]["evidence_class_counts"]["paper"] == len(rows)
    assert full["performance"]["evidence_class_counts"]["synthetic_fixture"] == len(rows)
    assert full["performance"]["evidence_class_counts"]["kalshi_demo_archive"] == 0
    states = []
    run_walkforward(rows[:3], spec=spec, n_sims=500, seed=77,
                    state_callback=lambda state: states.append(state))
    assert states
    resumed = run_walkforward(rows, spec=spec, n_sims=500, seed=77,
                              resume_state=states[-1])
    assert resumed["records"] == full["records"]
    assert resumed["ledger_verify"]["ok"] is True
    with pytest.raises(ValueError, match="does not match"):
        run_walkforward(rows, spec=spec, n_sims=500, seed=78, resume_state=states[-1])


@pytest.mark.skipif(
    not all(path.exists() for path in (DEFAULT_ARCHIVE, DEFAULT_FINALS, DEFAULT_RESOLUTIONS)),
    reason="persisted replay archives are not present",
)
def test_persisted_archive_join_and_cutoff_audit():
    prepared = prepare_replay()
    audit = prepared["join_audit"]
    assert set(prepared["manifest"]["evidence_classes"]) == {
        "synthetic_fixture", "paper", "kalshi_demo_archive", "official_verified",
    }
    assert prepared["manifest"]["session_id"] == "arena/d0bdd66f-savehumanity"
    assert audit["full_game_tickers"] == 186
    assert audit["join_eligible_tickers"] == 176
    assert len(audit["unsupported_tickers"]) == 10
    assert audit["matched_games"] == 36
    assert audit["matched_tickers"] == 72
    assert Counter(row["league"] for row in prepared["matches"]) == {
        "NBA": 23, "NFL": 12, "NCAAF": 1,
    }
    assert not audit["ambiguous_tickers"]
    assert len(prepared["observations"]) == 34
    assert {row["game_id"] for row in prepared["quote_exclusions"]} == {
        "401909099", "401873142",
    }
    for obs in prepared["observations"]:
        assert parse_timestamp(obs.evaluated_at) < parse_timestamp(obs.tip_time)
        assert obs.metadata["quote_pair"]["home"]["ts"] < parse_timestamp(obs.metadata["quote_cutoff"])
        assert obs.metadata["quote_pair"]["away"]["ts"] < parse_timestamp(obs.metadata["quote_cutoff"])
        assert obs.injury_status_known is False


def test_resolution_duplicate_uses_conservative_earliest_detection(tmp_path):
    path = tmp_path / "resolutions.jsonl"
    rows = [
        {"ticker": "T", "detected_at": "2026-12-26T02:00Z", "result": "yes"},
        {"ticker": "T", "detected_at": "2026-12-26T01:00Z", "result": "no"},
    ]
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    by_ticker, counters = load_resolutions(path)
    assert counters["duplicates"] == 1
    assert by_ticker["T"]["detected_ts"] == parse_timestamp("2026-12-26T01:00Z")
    assert by_ticker["T"]["result"] == "no"


def test_fixture_replay_comparison_and_completed_resume(tmp_path):
    archive, finals, resolutions = _write_fixture(tmp_path)
    output = tmp_path / "replay"
    first = run_replay(
        archive, finals, resolutions, output, specs=[_spec()], n_sims=500, resume=False,
    )
    strategy_id = _spec().strategy_id
    assert (output / "research_comparison.json").exists()
    assert (output / "research_comparison.md").exists()
    comparison = first["research_comparison"]
    assert set(comparison["rankings"]) == {
        "roi_pct", "win_rate", "brier_p_final", "log_loss_p_final",
        "max_drawdown_usd", "risk_reward_ratio", "average_gate_pass_fraction",
    }
    execution = comparison["execution_evidence"][0]
    assert execution["orders_placed"] == 0
    assert execution["verified_demo_trades"] == 0
    assert execution["verified_demo_trade_flags"] == 0
    assert comparison["by_league"]
    second = run_replay(
        archive, finals, resolutions, output, specs=[_spec()], n_sims=500, resume=True,
    )
    assert second["results"][strategy_id]["records"] == first["results"][strategy_id]["records"]
    assert second["results"][strategy_id]["ledger_verify"]["ok"] is True
    checkpoint_path = output / "resume_checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    checkpoint["engine_fingerprint"] = "0" * 64
    checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")
    with pytest.raises(ValueError, match="engine fingerprint mismatch"):
        run_replay(
            archive, finals, resolutions, output, specs=[_spec()], n_sims=500, resume=True,
        )
