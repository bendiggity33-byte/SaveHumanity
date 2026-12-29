"""Comprehensive pytest suite for SaveHumanity (sh_3dcf8352)."""

from __future__ import annotations

import base64
import json
import sys
from decimal import Decimal
from pathlib import Path

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sh_3dcf8352.core import (
    estimators_and_sim__59bb6fb2caef as sim,
    gate_and_sizing__f535406d12c4 as gs,
    injury_pdf_differ__f0afea98083d as ir,
    kalshi_demo_client__9e0bd02262b2 as kdc,
    ledger_and_prereg__28ee404558f2 as lp,
    live_tracker_and_improvement_log__afea5cc117c5 as lti,
    nba_reference_data__7ddece07ea63 as ref,
    parlay_and_timeprice__baf632a52e79 as pt,
    portfolio_and_injury_flow__8a32299929a6 as pif,
    self_improve_backtest__479e0cc946c3 as sib,
    team_stats_and_weather_regime__e4298bf08890 as tsw,
    uid_manifest__b9af20ffedaa as uid,
)


def test_ed25519_rest_and_ws_signing_roundtrip() -> None:
    priv = Ed25519PrivateKey.generate()
    pub = priv.public_key()
    pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("ascii")

    client = kdc.KalshiDemoClient(key_id="demo-key-uuid", private_key_pem=pem)
    assert kdc.key_type_label(client.private_key) == "ed25519"  # type: ignore[arg-type]

    # REST query string MUST be stripped before signing!
    ts = "1798236000123"
    headers = kdc.build_auth_headers(
        "demo-key-uuid",
        client.private_key,  # type: ignore[arg-type]
        "GET",
        "/trade-api/v2/portfolio/orders?limit=25&status=resting",
        timestamp_ms=ts,
    )
    expected_msg = f"{ts}GET/trade-api/v2/portfolio/orders".encode("utf-8")
    sig_bytes = base64.b64decode(headers["KALSHI-ACCESS-SIGNATURE"])
    assert len(sig_bytes) == 64
    pub.verify(sig_bytes, expected_msg)  # raises InvalidSignature on mismatch

    # WebSocket handshake signs GET /trade-api/ws/v2
    ws_headers = client.ws_handshake_headers(timestamp_ms=ts)
    pub.verify(base64.b64decode(ws_headers["KALSHI-ACCESS-SIGNATURE"]), f"{ts}GET/trade-api/ws/v2".encode("utf-8"))


def test_production_host_strictly_rejected() -> None:
    with pytest.raises(kdc.ProductionHostForbiddenError):
        kdc.KalshiDemoClient(rest_base_url="https://external-api.kalshi.com/trade-api/v2")
    with pytest.raises(kdc.ProductionHostForbiddenError):
        kdc.assert_demo_url("wss://api.elections.kalshi.com/trade-api/ws/v2")
    # Demo hosts accepted
    assert kdc.assert_demo_url(kdc.DEMO_REST_PRIMARY) == kdc.DEMO_REST_PRIMARY
    assert kdc.assert_demo_url(kdc.DEMO_WS_PRIMARY) == kdc.DEMO_WS_PRIMARY


def test_idempotent_duplicate_order_guard(tmp_path: Path) -> None:
    guard = kdc.IdempotentOrderGuard(tmp_path / "orders.json")
    cid = kdc.make_client_order_id("KXNBAGAME-SASNYK", "yes", "PREREG-1", "2026-12-25", "abc123def456")
    guard.check_and_record(cid, {"qty": 1})
    with pytest.raises(kdc.DuplicateOrderError):
        guard.check_and_record(cid, {"qty": 1})
    # Reload from disk and verify persistence
    guard2 = kdc.IdempotentOrderGuard(tmp_path / "orders.json")
    with pytest.raises(kdc.DuplicateOrderError):
        guard2.check_and_record(cid)


def test_ws_orderbook_decimal_and_seq_gap() -> None:
    book = kdc.LocalOrderbook("HIGHNY-26DEC25-B40.5")
    book.apply_snapshot({
        "seq": 10,
        "msg": {
            "yes_dollars_fp": [["0.42", "100"], ["0.41", "50"]],
            "no_dollars_fp": [["0.55", "80"]],
        },
    })
    assert book.best_yes_bid_ask() == (Decimal("0.42"), Decimal("0.45"))
    book.apply_delta({"seq": 11, "msg": {"side": "yes", "price_dollars": "0.42", "delta_fp": "-100"}})
    assert book.best_yes_bid_ask() == (Decimal("0.41"), Decimal("0.45"))
    with pytest.raises(kdc.SequenceGapError):
        book.apply_delta({"seq": 13, "msg": {"side": "yes", "price_dollars": "0.41", "delta_fp": "10"}})


def test_windows_filename_validation_and_uids() -> None:
    safe = uid.make_unique_filename("Trade Analysis Report", "md")
    assert uid.validate_windows_filename(safe) == []
    assert uid.validate_windows_filename("CON.txt") != []
    assert uid.validate_windows_filename("bad:name*.json") != []
    assert uid.validate_windows_filename("trailing.") != []


def test_pinned_hca_and_luck_noise_band() -> None:
    hca = sim.pinned_hca_points()
    assert 1.3 < hca < 1.8  # consistent with 55.4% win rate at sigma=11.4
    assert abs(sim.norm_cdf(hca / sim.NBA_SIGMA_MARGIN) - ref.PINNED_NBA_HCA_HOME_WIN_RATE) < 0.002

    lucky = sim.team_luck_z_score(26, 4, 110.0, 108.0)
    assert lucky["outside_noise_band"] is True
    assert lucky["z_score"] > 1.96

    normal = sim.team_luck_z_score(16, 14, 113.2, 110.8)
    assert normal["outside_noise_band"] is False


def test_ten_gates_75pct_threshold_and_luck_hard_block() -> None:
    ok_res = gs.evaluate_ten_gates(
        event_id="TEST-OK",
        freshness_age_minutes=30.0,
        provenance_url="https://www.nba.com",
        injury_synced=True,
        estimator_disagreement_p=0.04,
        luck_outside_band=False,
        anchored_ev_usd=0.03,
        z_edge=0.25,
        schedule_checked=True,
        spread_usd=0.08,  # fail G09
        is_duplicate=False,
        weather_rule_verified=False,  # fail G10 -> 8/10 = 80% >= 75%!
        weather_note="test",
    )
    assert ok_res["gates_passed"] == 8
    assert ok_res["pass_ratio"] == 0.8
    assert ok_res["eligible_for_demo_trade"] is True

    # Even with 9/10 passed, luck outlier MUST refuse publication!
    blocked = gs.evaluate_ten_gates(
        event_id="TEST-LUCK",
        freshness_age_minutes=30.0,
        provenance_url="https://www.nba.com",
        injury_synced=True,
        estimator_disagreement_p=0.02,
        luck_outside_band=True,
        anchored_ev_usd=0.05,
        z_edge=0.40,
        schedule_checked=True,
        spread_usd=0.02,
        is_duplicate=False,
        weather_rule_verified=True,
        weather_note="indoor",
    )
    assert blocked["gates_passed"] == 9
    assert blocked["hard_luck_block"] is True
    assert blocked["eligible_for_demo_trade"] is False


def test_one_unit_sizing_caps_and_zero_ev() -> None:
    no_bet = gs.standardize_one_unit_bet(0.45, 0.50, 0.02, 0.90)
    assert no_bet["recommended_units"] == 0.0
    capped = gs.standardize_one_unit_bet(0.95, 0.30, 0.00, 1.00)
    assert capped["recommended_units"] <= 1.00


def test_tamper_evident_ledger_and_prereg(tmp_path: Path) -> None:
    pfile = tmp_path / "prereg.json"
    lp.freeze_preregistration({"prereg_id": "P1", "signal": "test"}, pfile)
    assert lp.verify_preregistration(pfile) is True
    tampered = json.loads(pfile.read_text(encoding="utf-8"))
    tampered["signal"] = "altered"
    pfile.write_text(json.dumps(tampered), encoding="utf-8")
    assert lp.verify_preregistration(pfile) is False

    ledger = lp.TamperEvidentLedger()
    r1 = ledger.append_pick({"sel": "SAS ML"}, "2026-12-25T16:00:00Z")
    ledger.settle_pick(r1["entry_hash"], "WIN", "93-91", "https://www.nba.com", "2026-12-25T20:25:00Z")
    assert ledger.verify_chain()["valid"] is True
    ledger.entries[0]["pick"]["sel"] = "NYK ML"
    assert ledger.verify_chain()["valid"] is False


def test_injury_diff_catches_luka_doncic() -> None:
    diff = ir.diff_injury_reports(ir.REPORT_2026_12_24_0800PM, ir.REPORT_2026_12_25_0800AM)
    luka = [c for c in diff["changes"] if c["player"] == "Doncic, Luka"]
    assert len(luka) == 1
    assert luka[0]["new_status"] == "Out"
    assert luka[0]["impact_estimate"]["spread_impact_pts"] == -7.2


def test_parlay_correlated_rho_exceeds_naive_for_positive_rho() -> None:
    legs = [
        {"player": "A", "team": "BOS", "game_id": "G1", "market": "AST", "line": 5.5, "last10_hits": 9, "p_win": 0.65, "price_yes_usd": 0.58},
        {"player": "B", "team": "LAL", "game_id": "G2", "market": "PA", "line": 28.5, "last10_hits": 9, "p_win": 0.60, "price_yes_usd": 0.52},
    ]
    res = pt.price_correlated_parlay(legs, measured_rho=0.35, n_sims=40000, seed=42)
    assert res["correlated_joint_prob"] > res["naive_independent_product"]
    assert res["naive_independent_product"] == pytest.approx(0.39, abs=0.001)


def test_time_price_jump_detector() -> None:
    series = [
        {"time_s": 0, "price_usd": 0.72},
        {"time_s": 3600, "price_usd": 0.49, "note": "Luka Out"},
        {"time_s": 7200, "price_usd": 0.48},
    ]
    res = pt.analyze_time_price_series(series, jump_threshold_usd=0.10)
    assert len(res["jumps_ge_10c"]) == 1
    assert res["jumps_ge_10c"][0]["delta_usd"] == pytest.approx(-0.23, abs=1e-4)


def test_poisson_discrete_prop_and_self_improvement_suite() -> None:
    p_over = sib.poisson_prob_over(3.5, 3.1)
    assert 0.35 < p_over < 0.42
    # Discrete AST prop must select POISSON_DISCRETE model family
    ast_prop = {
        "player": "Jayson Tatum", "team": "BOS", "game_id": "NBA-20261225-MIA-BOS",
        "market": "AST", "line": 5.5, "season_avg": 6.8, "career_prior": 4.2, "std_dev": 2.2,
        "price_yes_usd": 0.58, "last10_hits": 9, "actual": None, "settled": False, "outcome": None,
        "source_url": "https://www.nba.com",
    }
    sim_out = sim.simulate_player_prop(ast_prop, n_sims=5000, seed=7)
    assert sim_out["model_family"] == "POISSON_DISCRETE"

    bench = sib.run_all_self_improvement_tests()
    assert bench["hca_pinned_vs_legacy"]["pinned_hca_log_loss"] <= bench["hca_pinned_vs_legacy"]["legacy_hca_log_loss"] + 0.01
    assert bench["market_anchor_vs_raw"]["log_loss_anchored"] < bench["market_anchor_vs_raw"]["log_loss_raw_model"]
    assert len(bench["gate_threshold_sweep"]) == 4


def test_gb_chi_settled_result_verified() -> None:
    gb = [r for r in ref.OFFICIAL_GAME_RESULTS if r["game_id"] == "NFL-20261225-GB-CHI"]
    assert len(gb) == 1
    assert gb[0]["away_final"] + gb[0]["home_final"] == 40
    assert gb[0]["verified"] is True


def test_kalshi_v2_read_host_split_and_limit_order_builder() -> None:
    client = kdc.KalshiDemoClient()
    assert "external-api-read.demo.kalshi.co" in client._base_for_method("GET")
    assert "external-api.demo.kalshi.co" in client._base_for_method("POST")
    # Role checks are enforced at construction, not just by callers.
    with pytest.raises(kdc.ProductionHostForbiddenError):
        kdc.KalshiDemoClient(rest_read_base_url=kdc.DEMO_REST_PRIMARY)
    with pytest.raises(kdc.ProductionHostForbiddenError):
        kdc.KalshiDemoClient(rest_base_url=kdc.DEMO_REST_READ_PRIMARY)
    payload = kdc.KalshiDemoClient.build_v2_limit_order_payload(
        ticker="kxnbagame-26dec25-den-gsw",
        side="bid",
        price_dollars="0.37",
        count=2,
        client_order_id="sh-test-001",
    )
    assert payload["ticker"] == "KXNBAGAME-26DEC25-DEN-GSW"
    assert payload["side"] == "bid"
    assert payload["price"] == "0.37"
    assert payload["post_only"] is True
    with pytest.raises(ValueError):
        kdc.KalshiDemoClient.build_v2_limit_order_payload(
            ticker="X", side="yes", price_dollars="0.50", count=1, client_order_id="bad"
        )


def test_readonly_auth_cli_keeps_read_and_write_bases_separate(monkeypatch, capsys) -> None:
    monkeypatch.setenv("KALSHI_KEY_ID", "")
    monkeypatch.setenv("KALSHI_PRIVATE_KEY", "")
    monkeypatch.setenv("KALSHI_DEMO_READ_BASE_URL", kdc.DEMO_REST_READ_PRIMARY)
    monkeypatch.setenv("KALSHI_DEMO_BASE_URL", kdc.DEMO_REST_PRIMARY)
    assert kdc.run_readonly_auth_check() == 2
    result = json.loads(capsys.readouterr().out)
    assert result["read_base_url"] == kdc.DEMO_REST_READ_PRIMARY
    assert result["write_base_url"] == kdc.DEMO_REST_PRIMARY


def test_portfolio_metrics_and_injury_flow_simulator() -> None:
    journal = [
        {"trade_id": "T1", "event_type": "NFL", "decision": "ACCEPTED_PAPER_DEMO", "status": "SETTLED_PAPER_WIN", "units": 0.361, "pnl_units": 0.329},
        {"trade_id": "T2", "event_type": "NBA", "decision": "ACCEPTED_PAPER_DEMO", "status": "SETTLED_PAPER_WIN", "units": 0.162, "pnl_units": 0.080},
        {"trade_id": "T3", "event_type": "NBA", "decision": "ACCEPTED_PAPER_DEMO", "status": "PAPER_PENDING", "units": 0.200, "pnl_units": 0.0},
    ]
    pm = pif.compute_portfolio_metrics(journal, starting_bankroll_units=25.0)
    assert pm["wins"] == 2 and pm["losses"] == 0
    assert pm["win_rate_pct"] == 100.0
    assert pm["open_exposure_units"] == pytest.approx(0.200, abs=1e-6)
    assert pm["max_drawdown_units"] == 0.0

    flow = pif.simulate_injury_game_flow(
        scenario_name="Luka Out",
        game_id="NBA-20261225-PHI-LAL",
        baseline_home_margin=4.2,
        home_injury_pts_delta=-7.2,
        away_injury_pts_delta=-3.1,
        star_player_out="Luka Doncic",
        minutes_vacated=36.5,
        beneficiary_player="Austin Reaves",
        beneficiary_base_usage_pct=21.5,
        usage_boost_pct=14.0,
        n_sims=4000,
    )
    assert flow["margin_shock_pts"] == pytest.approx(-4.1, abs=1e-6)
    assert flow["wp_delta_home"] < 0


def test_three_table_nba_recut_and_weather_maker_fee_math() -> None:
    recut = tsw.recut_nba_matchup_inputs(ref.NBA_DEC25_SLATE, pinned_hca_pts=1.55)
    assert len(recut) == len(ref.NBA_DEC25_SLATE)
    bos_row = next(r for r in recut if r["game_id"] == "NBA-20261225-MIA-BOS")
    assert bos_row["recut_home_margin_raw"] > 5.0
    assert bos_row["recut_total_pts"] > 200.0

    # At T-12h, typical 2°F NWS revision moves ~$0.018 -> unprofitable as taker ($0.032 fee)
    # but positive net EV as post_only maker ($0.010 fee)
    sens = tsw.build_weather_horizon_sensitivity()
    t12 = next(s for s in sens if s["horizon"] == "T-12h")
    assert t12["taker_viable"] is False
    assert t12["maker_net_ev_usd"] > 0
    assert len(tsw.WEATHER_REGIME_BENCHMARKS) >= 4
    assert len(tsw.CROSS_ASSET_TIME_PRICE_MATRIX) >= 4


def test_live_tracker_brier_sharp_jumps_and_improvement_registry() -> None:
    snap = lti.compute_tracker_metrics()
    assert snap["total_events_tracked"] >= 7
    assert snap["resolved_count"] >= 4
    assert snap["open_count"] >= 3
    assert 0.0 < snap["mean_brier_resolved"] < 0.30
    assert snap["sharp_jump_count"] >= 5
    reg = snap["improvement_registry"]
    assert len(reg["kept_implemented"]) >= 5
    assert len(reg["pruned_removed"]) >= 5
    assert len(reg["proposed_next_experiments"]) >= 4




