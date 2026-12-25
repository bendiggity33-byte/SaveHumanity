import pytest

from sh_c3c1f71f import gates


def _cfg():
    return [
        {"id": "data_freshness", "params": {"max_age_s": 100}},
        {"id": "provenance", "params": {}},
        {"id": "estimator_agreement", "params": {"max_disagreement": 0.08}},
        {"id": "edge_positive", "params": {"min_edge_c": 3.0}},
        {"id": "price_band", "params": {}},
        {"id": "liquidity_spread", "params": {}},
        {"id": "calibration", "params": {}},
        {"id": "sample_size", "params": {}},
        {"id": "injury_stability", "params": {}},
        {"id": "risk_limits", "params": {}},
    ]


def _good_ctx():
    return {
        "freshness_ok": True, "freshness_detail": [{"age_s": 10}],
        "sources": [{"source_id": "s1", "status": "fixture"}],
        "estimator_disagreement": 0.03,
        "value": {"edge_c": 6.0, "ev": 0.03},
        "price_c": 50, "spread_c": 3,
        "calibration": {"brier": 0.25, "n": 50},
        "n_sims": 3000, "history_games": 30,
        "injury_changes": [], "now_s": 0,
        "risk": {"within_limits": True, "violations": []},
        "signal_flips": 0,
    }


def test_all_pass_allows_trade():
    out = gates.evaluate(_cfg(), _good_ctx())
    assert out["n_gates"] == 10 and out["n_passed"] == 10
    assert out["allowed"] and out["decision"] == "TRADE_ALLOWED"
    assert out["pass_ratio"] == 1.0


def test_75_percent_ratio_rule():
    # exactly 75% pass (fail 2 soft gates + keep criticals) -> allowed
    ctx = _good_ctx()
    ctx["estimator_disagreement"] = 0.5   # fails agreement
    ctx["value"] = {"edge_c": -100, "ev": -1}  # fails edge
    out = gates.evaluate(_cfg(), ctx)
    assert out["n_passed"] >= 7
    assert out["allowed"] is (out["pass_ratio"] >= 0.75)


def test_critical_gate_blocks_even_at_ratio():
    ctx = _good_ctx()
    ctx["risk"] = {"within_limits": False, "violations": ["duplicate"]}
    out = gates.evaluate(_cfg(), ctx, min_pass_ratio=0.5)
    assert out["pass_ratio"] >= 0.5 and out["allowed"] is False
    assert "risk_limits" in out["critical_failed"]


def test_max_ten_gates_enforced():
    cfg = _cfg() + [{"id": "edge_positive", "params": {}}]
    with pytest.raises(ValueError):
        gates.evaluate(cfg, _good_ctx())


def test_unknown_gate_counts_as_failure():
    cfg = _cfg()[:9] + [{"id": "no_such_gate", "params": {}}]
    out = gates.evaluate(cfg, _good_ctx())
    assert out["n_gates"] == 10 and out["n_passed"] == 9
    assert out["gates"][-1]["passed"] is False


def test_every_gate_carries_reasoning():
    out = gates.evaluate(_cfg(), _good_ctx())
    for g in out["gates"]:
        assert g["reason"] and isinstance(g["evidence"], dict)


def test_gate_config_load():
    from sh_c3c1f71f.pipeline import CONFIG_DIR
    for etype in ("sports-fullgame", "player-props", "weather", "generic"):
        cfg = gates.load_gate_config(CONFIG_DIR, etype)
        assert 1 <= len(cfg) <= 10
        assert {g["id"] for g in cfg} <= set(gates.CHECKS)
    assert gates.load_gate_config(CONFIG_DIR, "nonexistent") == \
        gates.load_gate_config(CONFIG_DIR, "generic")
