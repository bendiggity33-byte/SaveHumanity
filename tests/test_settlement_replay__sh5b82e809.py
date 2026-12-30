"""Offline unit tests for the settlement replay math (session sh5b82e809).

Synthetic fixtures only — no DB, no network. Pins: frozen join rules
(lookahead guard), per-contract PnL/fee math, ladder staking reuse,
drawdown, Student-t p-values against known values, calibration buckets,
and the frozen 144-config grid shape.
"""
import math

import pytest

from savehumanity.config import Config
from savehumanity.gate_tournament import GateConfig
from savehumanity.settlement_replay__sh5b82e809 import (
    _to_epoch, calibration_table, classify_settlement, fee_per_contract,
    frozen_grid, max_drawdown, resolve_signal, stake_bet, summarize_bets,
    t_two_sided_p)


def _sig(**kw):
    base = {"id": 1, "ts": 1000.0, "ticker": "KXTEST-1", "side": "yes",
            "strategy_id": "S1", "model_prob": 0.65, "market_prob": 0.52,
            "price_usd": 0.50, "decision": "BET", "disagreement": 0.01,
            "gates": {}}
    base.update(kw)
    return base


# --- join rules ------------------------------------------------------------

def test_settled_win_loss_yes_side():
    assert classify_settlement(_sig(), {"result": "yes", "settlement_ts": 2000})[1]["win"] is True
    assert classify_settlement(_sig(), {"result": "no", "settlement_ts": 2000})[1]["win"] is False


def test_no_side_inverts():
    s = _sig(side="no")
    assert classify_settlement(s, {"result": "no", "settlement_ts": 2000})[1]["win"] is True


def test_lookahead_excluded():
    status, _ = classify_settlement(_sig(ts=1000), {"result": "yes", "settlement_ts": 1000})
    assert status == "lookahead"
    status, _ = classify_settlement(_sig(ts=1000), {"result": "yes", "settlement_ts": 999})
    assert status == "lookahead"


def test_missing_and_bad_resolution_excluded():
    assert classify_settlement(_sig(), None)[0] == "no_resolution"
    assert classify_settlement(_sig(), {"result": "void", "settlement_ts": 2000})[0] == "bad_result"
    assert classify_settlement(_sig(price_usd=0.0), {"result": "yes", "settlement_ts": 2000})[0] == "bad_price"
    assert classify_settlement(_sig(price_usd=1.0), {"result": "yes", "settlement_ts": 2000})[0] == "bad_price"


# --- PnL / fee math ---------------------------------------------------------

def test_fee_symmetric_and_known_value():
    assert fee_per_contract(0.5) == pytest.approx(0.07 * 0.25)
    assert fee_per_contract(0.2) == pytest.approx(fee_per_contract(0.8))


def test_stake_bet_win_pnl():
    cfg = Config()
    bet = stake_bet(_sig(model_prob=0.65, price_usd=0.50, disagreement=0.01), True, cfg)
    assert bet is not None
    # High tier: disagreement<=0.03 and EV>=0.05 -> 1 unit = $10 -> 20 @ $0.50
    assert bet["tier"] == "High" and bet["contracts"] == 20
    assert bet["gross_pnl_usd"] == pytest.approx(20 * 0.5)
    assert bet["net_pnl_usd"] == pytest.approx(20 * (0.5 - 0.07 * 0.25))
    loss = stake_bet(_sig(model_prob=0.65, price_usd=0.50, disagreement=0.01), False, cfg)
    assert loss["gross_pnl_usd"] == pytest.approx(-10.0)
    assert loss["net_pnl_usd"] == pytest.approx(-10.0 - 20 * 0.07 * 0.25)


def test_stake_bet_negative_ev_no_stake():
    assert stake_bet(_sig(model_prob=0.40, price_usd=0.50), True, Config()) is None


def test_sent_price_is_whole_cent_floor():
    bet = stake_bet(_sig(model_prob=0.70, price_usd=0.545, disagreement=0.01), True, Config())
    assert bet["price"] == 0.54


# --- drawdown / t-test ------------------------------------------------------

def test_max_drawdown():
    assert max_drawdown([5, -2, -4, 1, -1]) == pytest.approx(6)  # peak 5 -> trough -1
    assert max_drawdown([]) == 0.0
    assert max_drawdown([1, 2, 3]) == 0.0


def test_t_pvalue_known_values():
    assert t_two_sided_p(0.0, 10) == pytest.approx(1.0)
    # t=2.228, df=10 -> two-sided p ~= 0.05 (standard table value)
    assert t_two_sided_p(2.228, 10) == pytest.approx(0.05, abs=0.002)
    # t=1.812, df=10 -> p ~= 0.10
    assert t_two_sided_p(1.812, 10) == pytest.approx(0.10, abs=0.002)
    assert t_two_sided_p(float("inf"), 10) == pytest.approx(0.0, abs=1e-9)


def test_summarize_stable_flag_and_halves():
    cfg = Config()
    bets = []
    for i, win in enumerate([True, True, True, True, True, True]):
        b = stake_bet(_sig(id=i + 1, ts=100.0 + i * 100), win, cfg)
        bets.append(b)
    summ = summarize_bets(bets, median_ts=350.0, settlement_ts_by_id={})
    assert summ["n_bets"] == 6 and summ["win_rate"] == 1.0
    assert summ["stable"] is True
    assert summ["total_net_pnl_usd"] > 0
    losing = summarize_bets([dict(b, win=False, net_pnl_usd=-b["net_pnl_usd"])
                              for b in bets], 350.0, {})
    assert losing["stable"] is False


# --- calibration ------------------------------------------------------------

def test_calibration_buckets_and_brier():
    rows = []
    for i in range(10):
        rows.append(_sig(id=i, model_prob=0.55, market_prob=0.50, win=True))
        rows.append(_sig(id=100 + i, model_prob=0.55, market_prob=0.50, win=False))
    cal = calibration_table(rows)
    bucket = [b for b in cal["buckets"] if b["n"] == 20][0]
    assert bucket["win_frequency"] == pytest.approx(0.5)
    assert cal["brier_model"] == pytest.approx((0.55 - 1) ** 2 * 0.5 + (0.55) ** 2 * 0.5, abs=1e-3)
    assert cal["brier_market"] == pytest.approx(0.25, abs=1e-3)


# --- frozen grid ------------------------------------------------------------

def test_frozen_grid_shape():
    grid = frozen_grid()
    assert len(grid) == 144
    assert all(isinstance(g, GateConfig) for g in grid)
    ks = sorted({g.required_passes for g in grid})
    assert ks == [5, 6, 7, 8, 9, 10]
    names = [g.name for g in grid]
    assert len(set(names)) == 144
    # market-hard set present exactly as frozen
    mh = [g for g in grid if g.hard_gates == ("provenance", "risk_limits",
                                              "edge_vs_market", "edge_ev")]
    assert len(mh) == 48


# --- v2 multi-source resolver ----------------------------------------------

def _ctx(**over):
    ctx = {
        "resolutions": {},
        "games": {"G1": {"game_id": "G1", "date": "2026-12-25",
                         "away_team": "Philadelphia 76ers",
                         "home_team": "Los Angeles Lakers",
                         "away_score": 100, "home_score": 110,
                         "status": "final", "source": "espn_scoreboard_tierb",
                         "verified": 0, "retrieved_at": 5000.0}},
        "markets": {"KXNBAGAME-26DEC25PHILAL-LAL":
                    {"side_team": "Los Angeles Lakers", "game_id": "G1"}},
        "espn_finals": {},
    }
    ctx.update(over)
    return ctx


def _rsig(**kw):
    base = _sig(id=7, ts=1000.0, ticker="KXNBAGAME-26DEC25PHILAL-LAL", game_id="G1")
    base.update(kw)
    return base


def test_to_epoch_iso_and_numeric():
    assert _to_epoch(123.5) == 123.5
    assert _to_epoch("2026-12-28T07:02:19.041592Z") == pytest.approx(1798441339.041592)
    assert _to_epoch("garbage") is None
    assert _to_epoch(None) is None


def test_s1_takes_priority_over_finals():
    ctx = _ctx(resolutions={"KXNBAGAME-26DEC25PHILAL-LAL":
                            {"result": "no", "settlement_ts": "2026-12-26T00:00:00Z"}})
    status, detail = resolve_signal(_rsig(), ctx)
    assert status == "settled" and detail["source"] == "S1_kalshi_resolution"
    assert detail["win"] is False  # S1 says NO even though S3 final says LAL won


def test_s3_main_db_final_settles():
    status, detail = resolve_signal(_rsig(), ctx=_ctx())
    assert status == "settled" and detail["source"] == "S3_main_db_final"
    assert detail["win"] is True  # LAL 110 > PHI 100, leg = LAL, side yes


def test_s2_espn_finals_orientation_reversed():
    ctx = _ctx(games={"G1": {"game_id": "G1", "date": "2026-12-25",
                             "away_team": "Philadelphia 76ers",
                             "home_team": "Los Angeles Lakers",
                             "away_score": None, "home_score": None,
                             "status": "scheduled", "source": "kalshi_demo_event_ticker",
                             "verified": 0, "retrieved_at": 900.0}},
               espn_finals={("2026-12-25", frozenset(
                   {"philadelphia 76ers", "los angeles lakers"})):
                   {"game_id": "401", "home_team": "Philadelphia 76ers",
                    "away_team": "Los Angeles Lakers",
                    "home_score": 120, "away_score": 99, "fetched_at": 6000.0}})
    status, detail = resolve_signal(_rsig(), ctx)
    assert status == "settled" and detail["source"] == "S2_espn_finals_sqlite"
    assert detail["win"] is False  # PHI won per finals orientation; leg is LAL


def test_seed_excluded_and_no_fallthrough_lookahead():
    ctx = _ctx()
    status, _ = resolve_signal(_rsig(ticker="KXNRA-SEED-AUR-BAY"), ctx)
    assert status == "seed_excluded"
    # S3 evidence predates the signal -> lookahead, no fallthrough to S2
    ctx2 = _ctx()
    ctx2["games"]["G1"]["retrieved_at"] = 500.0
    status, detail = resolve_signal(_rsig(ts=1000.0), ctx2)
    assert status == "lookahead" and detail["source"] == "S3_main_db_final"


def test_leg_unknown_and_tie_unresolved():
    ctx = _ctx(markets={})
    status, _ = resolve_signal(_rsig(), ctx)
    assert status == "unresolved_leg_unknown"
    ctx_tie = _ctx()
    ctx_tie["games"]["G1"]["home_score"] = 100
    status, _ = resolve_signal(_rsig(), ctx_tie)
    assert status == "unresolved_tie"


def test_resolutions_only_mode_matches_v1_semantics():
    ctx = _ctx()
    status, _ = resolve_signal(_rsig(), ctx, sources=("resolutions",))
    assert status == "no_resolution"
    status, _ = resolve_signal(_rsig(ticker="KXNRA-SEED-X"), ctx,
                               sources=("resolutions",), seed_exclude=False)
    assert status == "no_resolution"


# --- regression: degenerate-sample significance (2026-12-30) -----------------
# 24 of 144 grid configs were flagged Bonferroni-significant on n=3 identical
# losing bets (t = -187.49 from a ~1e-17 standard deviation). A test on so few
# bets must not produce a p-value at all.

def test_identical_returns_produce_no_p_value():
    cfg = Config()
    bets = [stake_bet(_sig(id=i + 1, ts=100.0 + i), False, cfg) for i in range(3)]
    summ = summarize_bets(bets, median_ts=None, settlement_ts_by_id={})
    assert summ["n_bets"] == 3
    assert summ["t_stat"] is None and summ["p_value"] is None


def test_small_n_has_no_p_value_even_with_variance():
    from savehumanity.settlement_replay__sh5b82e809 import MIN_BETS_FOR_P_VALUE
    cfg = Config()
    bets = [stake_bet(_sig(id=i + 1, ts=100.0 + i), i % 2 == 0, cfg)
            for i in range(MIN_BETS_FOR_P_VALUE - 1)]
    assert summarize_bets(bets, median_ts=None, settlement_ts_by_id={})["p_value"] is None


def test_adequate_sample_with_variance_still_gets_p_value():
    cfg = Config()
    bets = [stake_bet(_sig(id=i + 1, ts=100.0 + i), i % 3 != 0, cfg) for i in range(12)]
    summ = summarize_bets(bets, median_ts=None, settlement_ts_by_id={})
    assert summ["p_value"] is not None and summ["t_stat"] is not None
