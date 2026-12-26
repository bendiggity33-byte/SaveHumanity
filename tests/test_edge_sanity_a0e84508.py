"""Regression tests for the edge-sanity fix (branch arena/a0e84508-savehumanity).

Audit evidence (data/savehumanity.db, signals #81): a BET was placed on an NBA
contract at ask $0.02 with model p=0.26 (gap 0.24, EV 0.24/contract). It passed
9/10 gates because EDGE_VS_MARKET allowed any gap >= 3c and EDGE_EV was soft.
It was then stopped out at $0.01 (-$1.25). These tests pin the corrected rule:
the market path needs a real, believable, non-tick-noise edge as HARD gates.
"""
from savehumanity.config import Config
from savehumanity.validation import (decision_from_gates, edge_vs_market_ok,
                                     evaluate_market_gates)

CFG = Config()


def _market_gates(*, edge_prob, ask, ev=0.10, **over):
    kw = dict(
        cfg=CFG, market_age_hours=0.1, ratings_age_hours=1.0,
        provenance_ok=True, provenance_reasons=[],
        edge_prob=edge_prob, entry_price_usd=ask, ev_usd=ev, disagreement=0.05,
        n_sims=20000, mc_stderr=0.003,
        spreads_usd=[0.02, 0.02], open_interests=[500, 500],
        event_integrity=(True, "ok"), exposure_after_fraction=0.05,
        units_planned=0.25, units_used_today=0, duplicate_open_order=False,
        demo_only=True, execution_ready=True)
    kw.update(over)
    return evaluate_market_gates(**kw)


def _decide(gates):
    return decision_from_gates(gates, CFG, hard_gates=CFG.market_hard_gates)


def test_audit_case_two_cent_entry_is_rejected_even_at_8_of_10():
    # Signal #81 shape: ask 0.02, model 0.26 -> gap 0.24 (> max 0.20), ask < 0.10.
    gates = _market_gates(edge_prob=0.24, ask=0.02, ev=0.239)
    edge = next(g for g in gates if g["gate_name"] == "EDGE_VS_MARKET")
    assert edge["passed"] is False
    d = _decide(gates)
    assert d["decision"] == "REJECT" and d["hard_ok"] is False


def test_price_floor_alone_blocks_sub_ten_cent_asks():
    assert edge_vs_market_ok(0.08, 0.05, CFG) is False
    assert edge_vs_market_ok(0.08, 0.10, CFG) is True


def test_gap_cap_blocks_implausible_model_disagreement():
    assert edge_vs_market_ok(0.25, 0.40, CFG) is False  # 25pt gap, believable ask
    assert edge_vs_market_ok(0.20, 0.40, CFG) is True   # exactly at cap


def test_minimum_edge_still_enforced():
    assert edge_vs_market_ok(0.01, 0.50, CFG) is False


def test_sane_trades_from_ledger_still_pass():
    # Ledger shapes #82 (ask 0.39, gap ~0.10) and #84 (ask 0.36, gap ~0.10).
    for ask, gap, ev in [(0.39, 0.095, 0.078), (0.36, 0.105, 0.089)]:
        gates = _market_gates(edge_prob=gap, ask=ask, ev=ev)
        assert _decide(gates)["decision"] == "BET", ask


def test_negative_ev_is_hard_even_with_nine_of_ten():
    gates = _market_gates(edge_prob=0.08, ask=0.40, ev=-0.01)
    assert _decide(gates)["decision"] == "REJECT"


def test_pipeline_path_hard_gates_unchanged():
    # The main pipeline must not start requiring EDGE_VS_MARKET as a hard gate:
    # it does not emit that gate row at all.
    assert CFG.hard_gates == ("PROVENANCE", "RISK_LIMITS")
    assert "EDGE_VS_MARKET" in CFG.market_hard_gates


def test_ask_not_supplied_keeps_legacy_behaviour():
    # Callers that do not pass entry_price_usd are not price-floored (back-compat).
    gates = _market_gates(edge_prob=0.08, ask=0.05, entry_price_usd=None)
    edge = next(g for g in gates if g["gate_name"] == "EDGE_VS_MARKET")
    assert edge["passed"] is True
    assert "ask not supplied" in edge["detail"]
