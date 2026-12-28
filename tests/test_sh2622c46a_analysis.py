"""Tests for the isolated sh2622c46a research pack (claim #213).

These import only the session module and (optionally) the canonical
validation/staking modules to cross-check mirrors. No network, no DB writes.
"""
import importlib.util
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "sh2622_analysis", ROOT / "sh_2622c46a" / "analysis__sh2622c46a.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def test_pearson_and_spearman():
    assert abs(A.pearson([1, 2, 3], [2, 4, 6]) - 1.0) < 1e-9
    assert abs(A.pearson([1, 2, 3], [6, 4, 2]) + 1.0) < 1e-9
    assert A.pearson([1, 1, 1], [1, 2, 3]) is None
    assert A.pearson([1, 2], [1, 2]) is None
    assert abs(A.spearman([1, 2, 3, 4], [10, 20, 30, 40]) - 1.0) < 1e-9
    # ties handled
    r = A.spearman([1, 2, 2, 4], [1, 2, 3, 4])
    assert r is not None and 0.8 < r <= 1.0


def test_linregress():
    reg = A.linregress([0, 1, 2, 3], [1, 3, 5, 7])
    assert reg["slope"] == 2.0 and reg["intercept"] == 1.0 and reg["r2"] == 1.0
    assert A.linregress([5, 5, 5], [1, 2, 3])["slope"] is None


def test_quote_state_and_mid():
    assert A.quote_state(0, 0, 0) == "unquoted_placeholder"
    assert A.quote_state(0.4, 0, 0) == "one_sided"
    assert A.quote_state(0.4, 0.5, 0.45) == "quoted"
    assert A.tick_mid({"yes_bid": 0.4, "yes_ask": 0.5}) == 0.45
    assert A.tick_mid({"yes_bid": 0, "yes_ask": 0.5}) is None


def test_detect_moves_ignores_placeholders():
    ticks = [
        {"ticker": "T", "ts": 1, "yes_mid": 0.50},
        {"ticker": "T", "ts": 2, "yes_mid": None},   # placeholder — skipped
        {"ticker": "T", "ts": 3, "yes_mid": 0.55},   # +0.05 no jump
        {"ticker": "T", "ts": 4, "yes_mid": 0.70},   # +0.15 jump
    ]
    moves = A.detect_moves(ticks)
    assert len(moves) == 1 and moves[0]["move_usd"] == 0.15


def test_recompute_decision_75pct_and_hard_gates():
    sports = A.gate_keys_for_profile("sports")
    rows = [{"gate_key": k, "passed": True} for k in sports]
    rows[2]["passed"] = False  # edge_ev fail -> 9/10
    rec = A.recompute_decision(rows, "sports")
    assert rec["n_pass"] == 9 and rec["recomputed"] == "BET"
    rows[1]["passed"] = False  # provenance (HARD) fail -> 8/10 but REJECT
    rec = A.recompute_decision(rows, "sports")
    assert rec["n_pass"] == 8 and rec["hard_ok"] is False and rec["recomputed"] == "REJECT"
    # incomplete: denominator stays 10 (8 present all pass -> still REJECT)
    eight_pass = [{"gate_key": k, "passed": True} for k in sports[:8]]
    rec = A.recompute_decision(eight_pass, "sports")
    assert rec["complete"] is False and rec["recomputed"] == "REJECT"
    assert rec["pass_fraction"] == 0.8  # 8/10 denominator, not 8/8


def test_canonical_profiles_match_mirrors():
    sys.path.insert(0, str(ROOT))
    try:
        from savehumanity.validation import (MARKET_PROFILE_GATES,
                                             SPORT_PROFILE_GATES)
    except Exception:
        return  # canonical package unavailable in this env; mirrors tested above
    assert list(SPORT_PROFILE_GATES) == list(A.SPORT_PROFILE)
    assert list(MARKET_PROFILE_GATES) == list(A.MARKET_PROFILE)


def test_tier_ladder_matches_canonical_when_available():
    sys.path.insert(0, str(ROOT))
    try:
        from savehumanity.staking import confidence_tier_units
    except Exception:
        return
    from savehumanity.config import Config
    cfg = Config()
    for dis, ev in [(0.01, 0.06), (0.05, 0.03), (0.20, 0.10), (0.01, -0.01)]:
        mine, _ = A.tier_for(dis, ev)
        theirs = confidence_tier_units(p_final=0.6, price_usd=0.5,
                                       disagreement=dis, ev_usd=ev, cfg=cfg)["units"]
        assert mine == theirs, (dis, ev, mine, theirs)


def test_counterfactual_thresholds_monotone():
    sports = A.gate_keys_for_profile("sports")
    def rows_npass(n):
        return [{"gate_key": k, "passed": i < n} for i, k in enumerate(sports)]
    # ensure hard gates (provenance idx1, risk_limits idx9) pass in rows_npass>=9;
    # for n=8 make risk fail -> construct manually
    r8 = [{"gate_key": k, "passed": True} for k in sports]
    r8[0]["passed"] = False; r8[2]["passed"] = False  # 8/10, hard ok
    sg = {1: ("sports", rows_npass(10)), 2: ("sports", r8)}
    out = A.counterfactual_thresholds(sg)
    assert out[0.75] == 2 and out[0.80] == 2 and out[0.90] == 1 and out[1.00] == 1


def test_staking_monte_carlo_deterministic_and_sane():
    bets = [{"model_prob": 0.65, "market_prob": 0.55, "price_usd": 0.55,
             "ev_per_contract": 0.06, "disagreement": 0.02}]
    r1 = A.staking_monte_carlo(bets, n_paths=50, bets_per_path=20, seed=7)
    r2 = A.staking_monte_carlo(bets, n_paths=50, bets_per_path=20, seed=7)
    assert r1 == r2  # deterministic
    assert set(r1) == {"tiered", "flat025", "flat100"}
    assert A.staking_monte_carlo([], n_paths=5) == {}


def test_weather_dedupe_and_event_study():
    revs = [{"ticker": "W", "ts": 100, "forecast_value": 58.5},
            {"ticker": "W", "ts": 200, "forecast_value": 58.5},  # dup within tol
            {"ticker": "W", "ts": 1000, "forecast_value": 61.0}]
    assert len(A.dedupe_revisions(revs)) == 2
    ticks = {"W": [(0, 0.40), (900, 0.42), (1000, 0.42), (1900, 0.55), (4600, 0.60)]}
    st = A.weather_event_study(A.dedupe_revisions(revs), ticks, windows=(900, 3600))
    assert len(st["events"]) == 1
    ev = st["events"][0]
    assert ev["forecast_delta"] == 2.5 and abs(ev["dp_900s"] - 0.13) < 1e-9


def test_parlay_copula_bounds_and_rho_effect():
    p = A.naive_vs_rho_parlay([0.7, 0.7], rho=0.0)
    assert abs(p["naive"] - 0.49) < 1e-9 and p["copula"] == p["naive"]
    p2 = A.naive_vs_rho_parlay([0.7, 0.7], rho=0.3)
    assert 0.49 < p2["copula"] < 0.7  # positive corr raises joint over-prob
    p3 = A.naive_vs_rho_parlay([0.3, 0.3], rho=0.3)
    assert 0.09 < p3["copula"] < 0.3


def test_parse_last10_and_prop_prob():
    assert A.parse_last10('{"points_24": 9}') == {"points_24": 9}
    assert A.parse_last10("junk") == {}
    assert A.prop_over_prob(25, 7, 24) > 0.5
    assert A.prop_over_prob(25, 0, 24) is None


def test_roi():
    assert A.roi(-1.25, 2.5) == -0.5
    assert A.roi(1, 0) is None
