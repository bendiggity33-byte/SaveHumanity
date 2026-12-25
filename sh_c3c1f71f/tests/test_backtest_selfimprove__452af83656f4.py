import os

from sh_c3c1f71f import backtest, gates as gates_mod, selfimprove as si, sportsdata
from sh_c3c1f71f.pipeline import CONFIG_DIR, _to_game_results


def _run_bt():
    rows = sportsdata.load_fixture("results-history")["games"]
    teams = sportsdata.load_fixture("teams")["teams"]
    return backtest.walk_forward(
        _to_game_results(rows), teams,
        gate_config=gates_mod.load_gate_config(CONFIG_DIR, "sports-fullgame"))


def test_walk_forward_metrics_realistic():
    bt = _run_bt()
    assert bt["n_games"] > 150  # 6 games/day x ~29 walk-forward days
    # a market-anchored blend should be well below 0.25 Brier (coin is 0.25)
    assert bt["brier_blend"] < 0.25
    assert 0 <= bt["brier_A_power"] <= 0.30
    w = bt["blend_weights"]
    assert abs(w["power"] + w["market_anchored"] - 1.0) < 1e-6
    # calibration bins: predicted vs observed within reasonable distance
    for b in bt["calibration_bins"]:
        assert abs(b["mean_pred"] - b["observed_rate"]) < 0.35
    assert "roi_pct" in bt["roi_total"]


def test_walk_forward_is_out_of_sample():
    """Day N predictions must not train on day N games."""
    bt = _run_bt()
    # if it peeked, Brier would collapse below 0.15
    assert bt["brier_blend"] > 0.15


def test_roi_by_league_present():
    bt = _run_bt()
    assert set(bt["roi_by_league"]) == {"NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"}
    for lg, r in bt["roi_by_league"].items():
        assert r["n_trades"] >= 0 and "staked_c" in r


def test_propose_respects_bounds():
    bt = _run_bt()
    bt["roi_total"] = {**bt["roi_total"], "roi_pct": -5.0, "n_gated_trades": 30}
    bt["roi_by_league"]["NBA"] = {"n_trades": 40, "roi_pct": -20, "staked_c": 1, "pnl_c": 1}
    props = si.propose(bt, [], {})
    for p in props:
        if p["kind"] == "bounded" and p["param"] == "min_edge_c":
            lo, hi = si.BOUNDS["min_edge_c"]
            assert lo <= p["proposed"] <= hi
        if p["param"] and p["param"].startswith("slope:"):
            lo, hi = si.BOUNDS["calibration_slope"]
            assert lo <= p["proposed"] <= hi


def test_test_and_apply_writes_overrides_and_changelog(tmp_path, monkeypatch):
    monkeypatch.setattr(si, "GEN_DIR", str(tmp_path))
    monkeypatch.setattr(si, "CH_DIR", str(tmp_path))
    bt = _run_bt()
    bt["roi_total"] = {**bt["roi_total"], "roi_pct": -2.0, "n_gated_trades": 40}
    bt["roi_by_league"]["NBA"] = {"n_trades": 40, "roi_pct": -10, "staked_c": 1, "pnl_c": 1}
    proposals = si.propose(bt, [], {})
    out = si.test_and_apply(proposals, bt, {}, apply=True)
    assert out["applied"], "expected at least one bounded change applied"
    assert os.path.exists(out["overrides_path"])
    assert si.read_changelog()
    # apply is idempotent in effect: overrides accumulate deterministically
    out2 = si.test_and_apply(proposals, bt, out["overrides"], apply=True)
    assert out2["overrides"]


def test_questions_to_answer_generated():
    bt = _run_bt()
    qs = si.questions_to_answer(bt)
    assert len(qs) >= 8
    assert any("Brier" in q for q in qs)  # weakest-metric question present


def test_gate_history_analysis():
    stats = si.analyze_gate_history([
        {"gate_results": [{"gate": "a", "passed": True}, {"gate": "b", "passed": False}]},
        {"gate_results": [{"gate": "a", "passed": True}]},
    ])
    by = {g["gate"]: g for g in stats}
    assert by["a"]["pass_rate"] == 1.0 and by["b"]["pass_rate"] == 0.0
