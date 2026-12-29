"""Category models (SH-STRAT-007..011): estimators, gates, replay, cycle."""
import json
import time

import pytest

from savehumanity import category_models as cm
from savehumanity.config import Config
from savehumanity.db import connect
from savehumanity.ledger import verify_chain
from savehumanity.strategies import freeze_all

CFG = Config()


def _est(**over):
    e = cm.ModelEstimate(category="Weather", strategy_id="SH-STRAT-007-weather-threshold-v1",
                         p_a=0.7, p_b=0.66, p_model=0.68, ask_usd=0.55,
                         n_effective=100.0, inputs_age_h=0.5, provenance_ok=True)
    for k, v in over.items():
        setattr(e, k, v)
    return e


# --- estimators -------------------------------------------------------------
def test_weather_above_and_below_monotonic():
    fc = [{"ts": 1.0, "value": 70.0}]
    hi = cm.weather_model(forecasts=fc, threshold=65.0, days_to_event=1)
    lo = cm.weather_model(forecasts=fc, threshold=75.0, days_to_event=1)
    assert hi.has_model and hi.p_a > 0.5 > lo.p_a
    below = cm.weather_model(forecasts=fc, threshold=65.0, direction="below", days_to_event=1)
    assert below.p_a < 0.5
    between = cm.weather_model(forecasts=fc, threshold=68.0, direction="between",
                               threshold_hi=72.0, days_to_event=1)
    assert 0 < between.p_a < 1


def test_weather_no_forecast_no_model():
    e = cm.weather_model(forecasts=[], threshold=70.0)
    assert not e.has_model and e.p_model is None


def test_poll_model_requires_three_polls():
    assert not cm.poll_model(polls=[{"p_yes": 0.6}]).has_model
    e = cm.poll_model(polls=[{"p_yes": 0.6, "n": 1000, "days_ago": 1},
                             {"p_yes": 0.55, "n": 800, "days_ago": 3},
                             {"p_yes": 0.65, "n": 1200, "days_ago": 0}])
    assert e.has_model and 0.5 < e.p_model < 0.7
    assert e.disagreement is not None and e.disagreement < 0.2


def test_mentions_poisson_gt_nb_when_overdispersed():
    counts = [10, 30, 5, 40, 12, 25, 8, 35, 15, 20]  # mean 20, high var
    e = cm.mentions_model(daily_counts=counts, threshold=200, horizon_days=7)
    assert e.has_model
    # at least 200 in 7 days: overdispersed B puts more mass in the tail.
    assert e.p_b > e.p_a
    assert not cm.mentions_model(daily_counts=[1, 2], threshold=5).has_model


def test_base_rate_beta_posterior():
    e = cm.base_rate_model(series_results=["yes"] * 18 + ["no"] * 2,
                           category_results=["yes"] * 50 + ["no"] * 50)
    assert e.has_model
    assert e.p_a == pytest.approx(19 / 22, abs=0.01)
    assert e.p_b == pytest.approx(0.5, abs=0.01)
    assert not cm.base_rate_model(series_results=["yes"] * 3).has_model


def test_numeric_threshold_spot_vs_strike():
    above = cm.numeric_threshold_model(spot=110, strike=100, vol_annual=0.5, days_to_expiry=365)
    below = cm.numeric_threshold_model(spot=90, strike=100, vol_annual=0.5, days_to_expiry=365)
    assert above.p_a > 0.5 > below.p_a
    assert not cm.numeric_threshold_model(spot=0, strike=100, vol_annual=0.5,
                                           days_to_expiry=30).has_model


def test_poisson_sf_known_value():
    # P(X>=1|lam=1) = 1-e^-1
    import math
    assert cm._poisson_sf(1, 1.0) == pytest.approx(1 - math.exp(-1), abs=1e-9)
    assert cm._poisson_sf(0, 1.0) == 1.0


# --- taxonomy / strategies ---------------------------------------------------
def test_research_category_mapping():
    assert cm.research_category("NBA") == "Sports"
    assert cm.research_category("Politics") == "Elections/Politics"
    assert cm.research_category("Elections/Politics") == "Elections/Politics"
    assert cm.research_category("Tech/Science") == "Tech/Science"
    assert cm.strategy_for_category("Weather") == "SH-STRAT-007-weather-threshold-v1"
    assert cm.strategy_for_category("Mentions") == "SH-STRAT-010-mentions-poisson-v1"
    assert cm.strategy_for_category("Sports") is None
    assert cm.strategy_for_category("Other") is None


def test_category_specs_frozen_before_any_bet(tmp_path):
    conn = connect(tmp_path / "cat.db")
    out = {o["strategy_id"] for o in freeze_all(conn, CFG)}
    for sid in ("SH-STRAT-007-weather-threshold-v1", "SH-STRAT-008-culture-baserate-v1",
                "SH-STRAT-009-elections-pollavg-v1", "SH-STRAT-010-mentions-poisson-v1",
                "SH-STRAT-011-numeric-threshold-v1"):
        assert sid in out
    assert verify_chain(conn)["ok"]
    conn.close()


# --- gates -------------------------------------------------------------------
def test_category_gates_exactly_market_profile_roster():
    gates = cm.evaluate_category_gates(
        cfg=CFG, est=_est(), market_age_hours=0.1, spread_usd=0.02, open_interest=500,
        event_integrity=(True, "ok"), exposure_after_fraction=0.01, units_planned=0.5,
        units_used_today=0.0, duplicate_open_order=False, execution_ready=True,
        min_sample=25.0, sample_detail="test sample")
    dec = cm.category_decision(gates, CFG)
    assert dec["profile"] == "market_slate" and dec["profile_ok"]
    assert len(gates) == 10


def test_category_gates_strong_signal_passes_hard_gates():
    # p_model .68 vs ask .55: edge .13 (>=.03, <=.20), EV>0.03, agreement .04
    gates = cm.evaluate_category_gates(
        cfg=CFG, est=_est(), market_age_hours=0.1, spread_usd=0.02, open_interest=500,
        event_integrity=(True, "ok"), exposure_after_fraction=0.01, units_planned=0.5,
        units_used_today=0.0, duplicate_open_order=False, execution_ready=True,
        min_sample=25.0, sample_detail="test sample")
    dec = cm.category_decision(gates, CFG)
    assert dec["decision"] == "BET" or dec["n_pass"] >= 8


def test_no_model_never_bets():
    e = _est(p_a=None, p_b=None, p_model=None, ask_usd=None, provenance_ok=False,
             n_effective=0)
    gates = cm.evaluate_category_gates(
        cfg=CFG, est=e, market_age_hours=0.1, spread_usd=0.02, open_interest=500,
        event_integrity=(True, "ok"), exposure_after_fraction=0.0, units_planned=0.0,
        units_used_today=0.0, duplicate_open_order=False, execution_ready=True,
        min_sample=25.0, sample_detail="test")
    assert cm.category_decision(gates, CFG)["decision"] == "REJECT"


# --- DB-backed cycle + replay -------------------------------------------------
def _seeded_conn(tmp_path):
    conn = connect(tmp_path / "cycle.db")
    freeze_all(conn, CFG)
    now = time.time()
    # culture market + 20 verified settlements for its series
    conn.execute(
        "INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,record_count) "
        "VALUES('kalshi_demo',?,?,'abc123','kalshi_demo_markets',1)",
        ("https://external-api-read.demo.kalshi.co/trade-api/v2/markets", now - 60))
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,yes_bid,yes_ask,"
        "yes_mid,open_interest,close_time,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        ("KXCULT-1", "KXCULT-EV", "KXCULTSER", "Will X happen?", "Culture",
         0.40, 0.44, 0.42, 500, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now + 86400)),
         "kalshi_demo", now - 60))
    for i in range(20):
        conn.execute(
            "INSERT INTO market_resolutions(ticker,series_ticker,category,title,result,"
            "close_time,settlement_ts,source,retrieved_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (f"KXCULTSER-OLD{i}", "KXCULTSER", "Culture", "old", "yes" if i < 16 else "no",
             "", "", "kalshi_demo", now - 3600))
    conn.commit()
    return conn, now


def test_culture_cycle_publishes_signal_and_hash(tmp_path):
    conn, now = _seeded_conn(tmp_path)
    res = cm.run_category_cycle(conn, CFG, now_ts=now)
    assert res["by_category"]["Culture"]["signals"] == 1
    row = conn.execute("SELECT * FROM signals WHERE ticker='KXCULT-1'").fetchone()
    assert row is not None and row["strategy_id"] == "SH-STRAT-008-culture-baserate-v1"
    # base rate 17/22=0.77 vs ask .44 -> strong YES edge; decision logged either way
    n_gates = conn.execute("SELECT COUNT(*) n FROM validation_gates WHERE signal_id=?",
                           (row["id"],)).fetchone()["n"]
    assert n_gates == 10
    assert verify_chain(conn)["ok"]
    conn.close()


def test_settled_replay_counts_only_realized(tmp_path):
    conn, now = _seeded_conn(tmp_path)
    replay = cm.settled_replay(conn, cfg=CFG, now_ts=now)
    cult = replay["categories"]["Culture"]
    assert cult["resolutions"] == 20
    assert cult["realized_roi_pct"] is None  # no settled model signals yet
    sweep = cm.gate_sweep_by_category(conn, CFG)
    assert sweep == {} or "Culture" in sweep
    conn.close()


def test_write_category_reports(tmp_path):
    conn, now = _seeded_conn(tmp_path)
    out = cm.write_category_reports(conn, CFG, out_dir=tmp_path / "r", data_dir=tmp_path / "d")
    payload = json.loads((tmp_path / "d" / "category_leaderboard__sh6599e5d6.json").read_text())
    assert "replay" in payload and "gate_sweep" in payload
    assert (tmp_path / "r" / "CATEGORY_LEADERBOARD__sh6599e5d6.md").exists()
    conn.close()
