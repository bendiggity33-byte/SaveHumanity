"""Regression tests: trade accounting separation + gate tournament + sim fixes.

Session arena/f0b5f8d9 (2026-12-30).
"""
from __future__ import annotations

import pytest

from savehumanity.trade_accounting import (
    actual_demo_accounting,
    classify_trade,
    counterfactual_signal_accounting,
    reconcile_trades,
)


def _trade(**kw):
    base = {"id": 1, "ticker": "KXNBAGAME-26JAN01AAA-BBB", "side": "yes",
            "contracts": 10, "price_usd": 0.50, "status": "resting",
            "source": "kalshi_demo", "kalshi_order_id": "oid-1",
            "client_order_id": "coid-1", "pnl_usd": None, "outcome": None}
    base.update(kw)
    return base


# ---------------------------------------------------------------------------
# Lifecycle classification: intentions are not positions
# ---------------------------------------------------------------------------
def test_resting_order_is_intention_not_position():
    c = classify_trade(_trade(status="resting"))
    assert c["category"] == "submitted_not_filled"
    assert not c["counts_as_filled_position"]
    assert not c["counts_as_realised_pnl"]


def test_executed_is_filled_but_not_realised_pnl():
    c = classify_trade(_trade(status="executed"))
    assert c["counts_as_filled_position"]
    assert not c["counts_as_realised_pnl"]


def test_rejected_never_counts():
    c = classify_trade(_trade(status="rejected"))
    assert not c["counts_as_filled_position"] and not c["counts_as_realised_pnl"]


def test_mock_rows_never_enter_actual_book():
    trades = [_trade(id=1, status="closed", pnl_usd=5.0, outcome="win",
                     source="mock_kalshi_demo")]
    acc = actual_demo_accounting(trades)
    assert acc["n_realised"] == 0
    assert acc["n_mock_or_other_trades_excluded"] == 1


def test_demo_row_without_order_id_cannot_claim_realised_pnl():
    c = classify_trade(_trade(status="closed", pnl_usd=5.0, kalshi_order_id=None))
    assert not c["counts_as_realised_pnl"]


def test_actual_roi_subtracts_estimated_taker_fee():
    # win at 0.50 x10: gross = +5.00; taker fee = ceil(0.07*10*0.25)=0.1750
    trades = [_trade(status="closed", pnl_usd=5.0, outcome="win")]
    acc = actual_demo_accounting(trades)
    assert acc["realised_pnl_gross_usd"] == pytest.approx(5.0)
    assert acc["realised_fee_estimate_usd_taker"] == pytest.approx(0.175, abs=1e-6)
    assert acc["realised_pnl_net_taker_estimate_usd"] == pytest.approx(4.825, abs=1e-6)


def test_resting_stake_is_not_in_realised_stake():
    trades = [_trade(id=1, status="resting", contracts=100, price_usd=0.90),
              _trade(id=2, status="closed", pnl_usd=-5.0, outcome="loss",
                     contracts=10, price_usd=0.50, client_order_id="c2",
                     kalshi_order_id="oid-2")]
    acc = actual_demo_accounting(trades)
    assert acc["realised_stake_usd"] == pytest.approx(5.0)
    assert acc["n_unfilled_intentions"] == 1
    assert acc["unfilled_intention_stake_usd"] == pytest.approx(90.0)


def test_reconcile_flags_duplicate_settlement_and_pnl_mismatch():
    trades = [_trade(id=1, status="closed", pnl_usd=9.99, outcome="win")]  # true gross +5.00
    settlements = [{"trade_id": 1}, {"trade_id": 1}]
    rec = reconcile_trades(trades, settlements)
    kinds = {a["kind"] for a in rec["anomalies"]}
    assert "duplicate_settlement" in kinds
    assert "pnl_mismatch" in kinds


def test_reconcile_flags_duplicate_client_order_id():
    trades = [_trade(id=1), _trade(id=2)]  # same client_order_id
    rec = reconcile_trades(trades)
    assert any(a["kind"] == "duplicate_client_order_id" for a in rec["anomalies"])


def test_counterfactual_is_separate_and_net_of_fees():
    rows = [{"price_usd": 0.50, "won": True, "decision": "BET", "event_id": "E1"},
            {"price_usd": 0.50, "won": False, "decision": "REJECT", "event_id": "E1"}]
    cf = counterfactual_signal_accounting(rows)
    assert "NOT actual" in cf["label"]
    assert cf["all_settled_signals"]["n"] == 2
    assert cf["all_settled_signals"]["n_unique_events"] == 1
    assert cf["bet_signals_only"]["n"] == 1
    # win: (1-.5)-fee; lose: -.5-fee; fee(0.5,1)=0.0175 -> net -0.035
    assert cf["all_settled_signals"]["pnl_net_usd"] == pytest.approx(-0.035, abs=1e-6)


# ---------------------------------------------------------------------------
# Gate tournament (pure-row level)
# ---------------------------------------------------------------------------
def test_tournament_qualifies_requires_hard_gates():
    from savehumanity.gate_tournament_controlled import _qualifies
    gates = {g: True for g in ("freshness", "provenance", "edge_ev", "agreement",
                               "luck_band", "sample_mc", "injury_risk", "liquidity",
                               "concentration", "risk_limits")}
    row = {"gates_canonical": dict(gates)}
    assert _qualifies(row, k=8)
    row["gates_canonical"]["risk_limits"] = False
    assert not _qualifies(row, k=1), "hard gate failure blocks at any k"
    row["gates_canonical"]["risk_limits"] = True
    row["gates_canonical"]["freshness"] = False
    row["gates_canonical"]["agreement"] = False
    row["gates_canonical"]["liquidity"] = False
    assert not _qualifies(row, k=8)
    assert _qualifies(row, k=7)


def test_tournament_verdict_refuses_small_event_counts():
    from savehumanity.gate_tournament_controlled import summarise
    rows = [{"event_key": f"E{i}", "stake_usd": 0.55, "pnl_usd": 0.45, "won": True,
             "ts": i} for i in range(5)]  # all winners, but only 5 events
    s = summarise(rows, bootstrap=False)
    assert s["verdict"].startswith("NO EVIDENCE")


def test_tournament_independent_ev_variant_excludes_unknown():
    from savehumanity.config import Config
    from savehumanity.gate_tournament_controlled import _independent_ev_pass, _qualifies
    cfg = Config()
    row = {"gates_canonical": {g: True for g in (
        "freshness", "provenance", "edge_ev", "agreement", "luck_band", "sample_mc",
        "injury_risk", "liquidity", "concentration", "risk_limits")},
        "price_usd": 0.50, "p_independent": None, "estimator_a": None}
    assert _independent_ev_pass(row, cfg) is None
    assert not _qualifies(row, k=8, independent_ev=True, cfg=cfg)
    row["p_independent"] = 0.90  # strong independent edge at 0.50
    assert _independent_ev_pass(row, cfg) is True
    assert _qualifies(row, k=8, independent_ev=True, cfg=cfg)


# ---------------------------------------------------------------------------
# Simulation fixes: event seeds, real prop SD, split-half convergence
# ---------------------------------------------------------------------------
def test_event_seed_deterministic_and_event_specific():
    from savehumanity.simulation import event_seed
    assert event_seed(42, "GAME-A") == event_seed(42, "GAME-A")
    assert event_seed(42, "GAME-A") != event_seed(42, "GAME-B")
    assert event_seed(42, "GAME-A") != event_seed(7, "GAME-A")
    assert 0 <= event_seed(42, "GAME-A") < 2 ** 31


def _players(prefix, ppg, sd):
    return [{"player_id": f"{prefix}{i}", "name": f"P{prefix}{i}", "team": prefix,
             "season_ppg": ppg, "season_sd": sd, "minutes_share": 0.2}
            for i in range(5)]


def test_prop_sim_sd_is_measured_not_echoed_input():
    from savehumanity.simulation import simulate_game
    res = simulate_game(
        league="NBA", home_players=_players("H", 20.0, 5.0),
        away_players=_players("A", 18.0, 5.0),
        home_base_ppg=100.0, away_base_ppg=95.0, exp_margin_a=2.0,
        injuries={}, home_rest={}, away_rest={}, n_sims=6000, seed=123,
        pace_sd=0.0,
        prop_lines=[{"player_id": "H0", "line": 19.5, "side": "over"}])
    prop = res["props"]["H0"]
    assert prop["input_season_sd"] == pytest.approx(5.0)
    # measured sd of a N(20,5) truncated at 0 is just under 5; crucially it is
    # the SIMULATED spread, not an echo of the input, and edge_z uses it.
    assert 4.5 < prop["sim_sd"] < 5.3
    assert prop["edge_z"] == pytest.approx(
        (prop["sim_mean"] - 19.5) / prop["sim_sd"], rel=1e-9)


def test_simulation_reproducible_per_event_seed():
    from savehumanity.simulation import event_seed, simulate_game
    kw = dict(league="NBA", home_players=_players("H", 20.0, 5.0),
              away_players=_players("A", 18.0, 5.0), home_base_ppg=100.0,
              away_base_ppg=95.0, exp_margin_a=2.0, injuries={}, home_rest={},
              away_rest={}, n_sims=2000, pace_sd=0.05)
    a1 = simulate_game(seed=event_seed(9, "G1"), **kw)
    a2 = simulate_game(seed=event_seed(9, "G1"), **kw)
    b = simulate_game(seed=event_seed(9, "G2"), **kw)
    assert a1["estimator_b_sim_home_win"] == a2["estimator_b_sim_home_win"]
    assert a1["estimator_b_sim_home_win"] != b["estimator_b_sim_home_win"]
    assert "mc_split_half_diff" in a1 and "mc_stderr_sim" in a1
    assert a1["mc_split_half_diff"] >= 0.0


# ---------------------------------------------------------------------------
# Authoritative report smoke (empty DB: must not crash, must be deterministic)
# ---------------------------------------------------------------------------
def test_authoritative_payload_deterministic_on_empty_db(tmp_path):
    from savehumanity.authoritative_report import build_payload, render_markdown
    from savehumanity.db import connect
    dbp = tmp_path / "empty.db"
    conn = connect(dbp)
    conn.close()
    p1 = build_payload(dbp)
    p2 = build_payload(dbp)
    assert p1["payload_sha256"] == p2["payload_sha256"]
    md = render_markdown(p1)
    assert "authoritative research dashboard" in md
    assert "NO EVIDENCE" in md or "no defensible edge" in md


# ---------------------------------------------------------------------------
# Fill ingest (schema v2): idempotent, fees estimated only when unreported
# ---------------------------------------------------------------------------
def test_ingest_fills_idempotent_and_fee_paths(tmp_path):
    from savehumanity.db import connect
    from savehumanity.trade_accounting import ingest_fills
    conn = connect(tmp_path / "fills.db")
    payload = {"fills": [
        {"fill_id": "f1", "order_id": "o1", "ticker": "KXNBAGAME-26JAN01AAA-BBB",
         "side": "yes", "count_fp": "10", "yes_price_dollars": "0.5000"},
        {"fill_id": "f2", "order_id": "o2", "ticker": "KXNBAGAME-26JAN01AAA-BBB",
         "side": "yes", "count_fp": "4", "yes_price_dollars": "0.2500",
         "fee_usd": 0.0525},
        {"garbage": True},
    ]}
    r1 = ingest_fills(conn, payload)
    assert r1["inserted"] == 2 and r1["skipped_unusable"] == 1
    assert r1["fee_estimated"] == 1  # only f1 lacked a reported fee
    r2 = ingest_fills(conn, payload)
    assert r2["inserted"] == 0 and r2["ignored_duplicates"] == 2
    fees = {r[0]: r[1] for r in conn.execute("SELECT fill_id, fee_usd FROM order_fills")}
    assert fees["f2"] == pytest.approx(0.0525)          # payload fee kept
    assert fees["f1"] == pytest.approx(0.175, abs=1e-6)  # taker estimate
    conn.close()
