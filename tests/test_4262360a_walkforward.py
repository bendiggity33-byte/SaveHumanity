"""Focused tests for the isolated SH-4262360a paper research harness."""
from __future__ import annotations

import json
import re
from dataclasses import replace
from pathlib import Path

import pytest

from sh_4262360a.analytics import time_price_summary, weather_event_study
from sh_4262360a.cli import _sanitize_error, main as cli_main, read_only_auth_check
from sh_4262360a.models import (
    OFFICIAL_EVIDENCE,
    PAPER_EVIDENCE,
    StrategySpec,
    default_thresholds,
)
from sh_4262360a.reporting import write_artifacts
from sh_4262360a.sample_data import (
    sample_observations,
    sample_price_ticks,
    sample_weather_actuals,
    sample_weather_revisions,
)
from sh_4262360a.walkforward import (
    Ledger,
    evaluate_gates,
    freeze_preregistration,
    run_walkforward,
    size_trade,
)


def _spec(**changes):
    thresholds = default_thresholds()
    thresholds.update(changes)
    return StrategySpec(
        strategy_id="SH-TEST-WALKFORWARD",
        signal="test-only frozen specification",
        universe=("NBA",),
        thresholds=thresholds,
    )


def _official_observations(count=12):
    rows = []
    for index, row in enumerate(sample_observations(count)):
        metadata = dict(row.metadata)
        metadata["payload_sha256"] = f"official-{index:04d}-payload-hash"
        rows.append(replace(
            row,
            game_id=f"OFF-{index:03d}",
            market_ticker=f"OFFICIAL-{index:03d}",
            evidence_class=OFFICIAL_EVIDENCE,
            source_url=f"https://official.example.test/games/OFF-{index:03d}",
            metadata=metadata,
        ))
    return rows


def _gate_inputs(obs, **overrides):
    values = dict(
        obs=obs,
        spec=_spec(),
        mode="paper",
        freshness_hours=1.0,
        provenance_ok=True,
        ev_usd=0.10,
        disagreement=0.01,
        luck_z=0.0,
        luck_available=True,
        n_sims=500,
        mc_stderr=0.01,
        injury_swing=0.0,
        spread_usd=0.04,
        open_interest=100,
        exposure_after_fraction=0.01,
        units_planned=0.5,
        contracts=1,
        duplicate=False,
        daily_units_after=0.5,
    )
    values.update(overrides)
    return values


def test_walkforward_is_deterministic_and_prefix_has_no_lookahead():
    rows = sample_observations(14)
    full = run_walkforward(rows, spec=_spec(), n_sims=500, seed=77)
    prefix = run_walkforward(rows[:8], spec=_spec(), n_sims=500, seed=77)
    assert full["records"][:8] == prefix["records"]
    assert full["ledger_verify"]["ok"] is True
    assert all(len(record["gates"]) == 10 for record in full["records"])
    assert full["performance"]["verified_demo_trades"] == 0
    assert full["performance"]["paper_trades"] >= 0


def test_every_gate_and_hard_veto_behavior():
    obs = sample_observations(1)[0]
    gates, decision = evaluate_gates(**_gate_inputs(obs))
    assert len(gates) == 10
    assert decision["passed"] == 10
    assert decision["eligible"] is True

    # One non-hard gate failure still satisfies the pre-registered 75% rule.
    gates, decision = evaluate_gates(**_gate_inputs(obs, luck_z=8.0))
    assert decision["passed"] == 9
    assert decision["hard_ok"] is True
    assert decision["eligible"] is True

    # Provenance and risk are hard vetoes even at 9/10.
    for overrides in (
        {"provenance_ok": False},
        {"daily_units_after": 21.0},
        {"duplicate": True},
    ):
        gates, decision = evaluate_gates(**_gate_inputs(obs, **overrides))
        assert decision["passed"] == 9
        assert decision["hard_ok"] is False
        assert decision["eligible"] is False

    # Missing hard-gate evidence and missing timestamps never pass by
    # defaulting to now.  A missing soft luck diagnostic is a failed gate but
    # may still pass the explicitly pre-registered 75% rule.
    for overrides in (
        {"freshness_hours": None},
        {"spread_usd": None},
        {"open_interest": None},
    ):
        gates, decision = evaluate_gates(**_gate_inputs(obs, **overrides))
        assert decision["eligible"] is False
    gates, decision = evaluate_gates(**_gate_inputs(obs, luck_available=False))
    assert next(g for g in gates if g["gate_name"] == "LUCK_BAND")["passed"] is False
    assert decision["eligible"] is True


@pytest.mark.parametrize("field", ["evaluated_at", "retrieved_at", "tip_time", "final_at"])
def test_missing_timestamp_fails_closed_and_is_logged(field):
    row = replace(sample_observations(1)[0], **{field: None})
    result = run_walkforward([row], spec=_spec(), n_sims=500)
    record = result["records"][0]
    assert record["decision"] == "REJECT"
    assert len(record["gates"]) == 10
    assert "FRESHNESS" in record["failed_gates"]
    assert record["pick_sha256"] is None
    assert record["seconds_to_close_at_evaluation"] is None or field != "tip_time"
    assert result["ledger_verify"]["ok"] is True


def test_late_pick_is_rejected_without_an_eleventh_gate():
    row = sample_observations(1)[0]
    # Evaluation at the exact tip is not strictly before the event start.
    row = replace(row, evaluated_at=row.tip_time)
    result = run_walkforward([row], spec=_spec(), n_sims=500)
    record = result["records"][0]
    assert record["decision"] == "REJECT"
    assert len(record["gates"]) == 10
    assert "FRESHNESS" in record["failed_gates"]


def test_evaluation_order_and_final_availability_prevent_lookahead():
    first = sample_observations(1)[0]
    second = sample_observations(2)[1]
    base = 1_800_000_000.0
    # The later game is evaluated first; the earlier game is evaluated later.
    early_eval_late_tip = replace(
        second, date="2027-01-01", retrieved_at=base + 0.0,
        evaluated_at=base + 1.0, tip_time=base + 20.0 * 3600,
        final_at=base + 22.0 * 3600,
    )
    late_eval_early_tip = replace(
        first, date="2027-01-01", retrieved_at=base + 8.0 * 3600,
        evaluated_at=base + 9.0 * 3600, tip_time=base + 10.0 * 3600,
        final_at=base + 12.0 * 3600,
    )
    combined = run_walkforward(
        [late_eval_early_tip, early_eval_late_tip], spec=_spec(), n_sims=500,
    )
    alone = run_walkforward([early_eval_late_tip], spec=_spec(), n_sims=500)
    assert [r["game_id"] for r in combined["records"]] == [
        early_eval_late_tip.game_id, late_eval_early_tip.game_id,
    ]
    # The first record is identical with or without the later-evaluated row.
    assert combined["records"][0] == alone["records"][0]


def test_preloaded_final_is_rejected_as_look_ahead():
    row = sample_observations(1)[0]
    row = replace(row, final_at=row.evaluated_at)
    result = run_walkforward([row], spec=_spec(), n_sims=500)
    assert result["records"][0]["decision"] == "REJECT"
    assert "FRESHNESS" in result["records"][0]["failed_gates"]


def test_live_mode_is_read_only_and_never_labels_a_demo_trade():
    result = run_walkforward(
        _official_observations(8), spec=_spec(), mode="live", n_sims=500,
    )
    assert result["execution_policy"] == "READ_ONLY_EVALUATION_NO_ORDERS"
    assert result["performance"]["paper_trades"] == 0
    assert result["performance"]["verified_demo_trades"] == 0
    assert all(record["decision"] != "BET" for record in result["records"])
    assert all(record["verified_demo_trade"] is False for record in result["records"])
    assert any(record["decision"] == "ELIGIBLE_NOT_EXECUTED" for record in result["records"])


def test_synthetic_history_does_not_calibrate_official_surface():
    spec = _spec(min_calibration_events=2)
    synthetic = run_walkforward(sample_observations(10), spec=spec, n_sims=500)
    assert synthetic["calibration"]["n"] == 0
    assert synthetic["calibration"]["calibrated"] is False
    assert synthetic["synthetic_calibration_diagnostic"]["n"] == 10

    official = run_walkforward(_official_observations(10), spec=spec, n_sims=500)
    assert official["calibration"]["n"] == 10
    assert official["calibration"]["calibrated"] is True


def test_verified_final_is_required_for_paper_settlement():
    row = replace(sample_observations(1)[0], verified_final=False, home_score=None, away_score=None)
    result = run_walkforward([row], spec=_spec(), n_sims=500)
    record = result["records"][0]
    if record["decision"] == "BET":
        assert record["outcome"] == "open"
        assert record["pnl_usd"] is None
        assert record["settled"] is False
    else:
        assert record["outcome"] is None
    assert result["performance"]["verified_demo_trades"] == 0


def test_no_side_requires_an_explicit_away_quote():
    rows = sample_observations(8)
    # SYN-007 is a NO-side candidate in the frozen fixture run.
    rows[6] = replace(rows[6], market_away_price=None)
    result = run_walkforward(rows, spec=_spec(), n_sims=500)
    record = next(r for r in result["records"] if r["game_id"] == "SYN-007")
    assert record["side"] == "no"
    assert record["decision"] == "REJECT"
    assert "PROVENANCE" in record["failed_gates"]
    assert any("complement assumption" in concern for concern in record["concerns"])


def test_one_unit_cap_and_contract_notional():
    spec = _spec()
    sized = size_trade(
        probability=0.8, price_usd=0.4, disagreement=0.01,
        ev_usd=0.10, spec=spec, bankroll_usd=1000,
    )
    assert sized["units"] == 1.0
    assert sized["contracts"] == 25
    assert sized["notional_usd"] <= sized["unit_usd"] + 1e-9
    capped = _spec(max_units_per_trade=0.25)
    sized = size_trade(
        probability=0.8, price_usd=0.4, disagreement=0.01,
        ev_usd=0.10, spec=capped, bankroll_usd=1000,
    )
    assert sized["units"] == 0.25
    assert sized["notional_usd"] <= 2.5 + 1e-9
    invalid = size_trade(
        probability=0.0, price_usd=0.4, disagreement=0.01,
        ev_usd=0.10, spec=spec, bankroll_usd=1000,
    )
    assert invalid["units"] == 0.0
    assert invalid["contracts"] == 0


def test_preregistration_rejects_changed_terms_under_same_strategy_id(tmp_path):
    first = freeze_preregistration(_spec(), tmp_path)
    assert first["payload_sha256"]
    with pytest.raises(ValueError, match="different terms"):
        freeze_preregistration(_spec(min_ev_per_contract_usd=0.02), tmp_path)


def test_ledger_detects_payload_tampering():
    ledger = Ledger()
    entry = ledger.append("pick", {"game_id": "G-1", "price": 0.4}, ts=1.0)
    assert ledger.verify()["ok"] is True
    entry["payload"]["price"] = 0.9
    verification = ledger.verify()
    assert verification["ok"] is False
    assert verification["first_bad_seq"] == 1


def test_price_time_and_weather_event_studies_are_descriptive():
    ticks = sample_price_ticks()
    price_summary = time_price_summary(ticks, threshold_usd=0.10)
    assert price_summary["status"] == "ok"
    assert len(price_summary["sharp_moves"]) == 2
    assert all("news_status" in move for move in price_summary["sharp_moves"])

    study = weather_event_study(
        sample_weather_revisions(), ticks, sample_weather_actuals(),
    )
    assert study["n_revisions"] == 3
    assert study["n_paired_events"] == 2
    assert study["beta_price_per_forecast_unit"] is not None
    assert "no causal" in study["interpretation"]


def test_artifacts_are_windows_safe_content_addressed_and_separate(tmp_path):
    result = run_walkforward(sample_observations(6), spec=_spec(), n_sims=500)
    paths = write_artifacts(
        result, tmp_path, ticks=sample_price_ticks(),
        weather_revisions=sample_weather_revisions(), weather_actuals=sample_weather_actuals(),
    )
    assert len(paths) == 9
    for logical, filename in paths.items():
        path = Path(filename)
        assert path.parent == tmp_path
        assert re.fullmatch(r"[A-Za-z0-9._-]+", path.name)
        assert not path.name.endswith((".", " "))
        assert "__sh-" in path.name
        assert not set(path.name) & set('<>:"/\\|?*')
        payload = path.read_bytes()
        import hashlib
        assert path.name.split("__sh-")[1].split(".")[0] == hashlib.sha256(payload).hexdigest()[:16]
        if path.suffix == ".json":
            json.loads(payload)
    trade_report = Path(paths["TRADE_ANALYSIS_STRATEGY_RESEARCH"]).read_text()
    assert "PAPER-ONLY" in trade_report
    assert "Verified Kalshi demo" in trade_report
    daily_report = Path(paths["DAILY_SLATE"]).read_text()
    assert "Projection / evaluation surface" in daily_report
    assert "Paper bet surface" in daily_report
    assert "Seconds to close" in daily_report
    assert "Verified Kalshi demo surface" in daily_report


def test_repeated_runs_are_byte_identical_across_output_directories(tmp_path):
    rows = sample_observations(6)
    outputs = []
    for name in ("run-a", "run-b"):
        directory = tmp_path / name
        result = run_walkforward(rows, spec=_spec(), n_sims=500, out_dir=directory)
        paths = write_artifacts(
            result, directory, ticks=sample_price_ticks(),
            weather_revisions=sample_weather_revisions(), weather_actuals=sample_weather_actuals(),
        )
        outputs.append({Path(path).name: Path(path).read_bytes() for path in paths.values()})
    assert outputs[0] == outputs[1]


def test_cli_writes_content_addressed_deterministic_run_summary(tmp_path, capsys):
    outputs = []
    for name in ("cli-a", "cli-b"):
        directory = tmp_path / name
        assert cli_main(["--mode", "paper", "--n-sims", "500", "--out-dir", str(directory)]) == 0
        files = {path.name: path.read_bytes() for path in directory.iterdir() if path.is_file()}
        summaries = [path for path in directory.glob("run_summary__sh-*.json")]
        assert len(summaries) == 1
        import hashlib
        summary = summaries[0]
        assert summary.name.split("__sh-")[1].split(".")[0] == hashlib.sha256(summary.read_bytes()).hexdigest()[:16]
        assert not (directory / "run_summary__sh4262360a.json").exists()
        outputs.append(files)
    capsys.readouterr()
    assert outputs[0] == outputs[1]


def test_error_sanitizer_redacts_multiline_private_keys():
    text = "before\n-----BEGIN PRIVATE KEY-----\nsecret-one\nsecret-two\n-----END PRIVATE KEY-----\nafter"
    sanitized = _sanitize_error(text)
    assert "secret-one" not in sanitized
    assert "secret-two" not in sanitized
    assert "[redacted private key]" in sanitized


def test_auth_check_without_credentials_does_not_send_or_order(monkeypatch):
    monkeypatch.delenv("KALSHI_KEY_ID", raising=False)
    monkeypatch.delenv("KALSHI_PRIVATE_KEY", raising=False)
    outcome = read_only_auth_check()
    assert outcome["authenticated"] is False
    assert outcome["orders_placed"] == 0
    assert "no request sent" in outcome["error"]
