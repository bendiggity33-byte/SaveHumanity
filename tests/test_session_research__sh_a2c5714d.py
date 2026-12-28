"""Tests for the read-only session research pack (sh_a2c5714d, #262)."""
import pytest

from savehumanity.db import connect
from savehumanity.session_research__sh_a2c5714d import (
    _bucket,
    _classify,
    gate_counterfactuals,
)


def test_bucket_boundaries():
    assert _bucket(-5) == "<=0s (at/after close)"
    assert _bucket(0) == "<=0s (at/after close)"
    assert _bucket(3599) == "0-1h to close"
    assert _bucket(3600) == "1h-1d to close"
    assert _bucket(86400) == "1-7d to close"
    assert _bucket(604800) == ">7d to close"
    assert _bucket(None) == "unknown"


def test_classify_three_classes():
    assert _classify({"title": "Dallas wins", "market_kind": None}) == "moneyline"
    assert _classify({"title": "Jayson Tatum: 40+ points", "market_kind": None}) == "player_prop"
    assert _classify({"title": "Miami over 136.5 points scored", "market_kind": None}) == "other_game"
    assert _classify({"title": "Anything", "market_kind": "moneyline"}) == "moneyline"
    assert _classify({"title": "Anything", "market_kind": "player_prop"}) == "player_prop"


GATES10 = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
           "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]


def _seed(tmp_path, *, bet_failed):
    db = connect(tmp_path / "r.db")
    # signal 1: stored BET passing 9/10 (fails AGREEMENT) — the v1 incident shape
    # signal 2: stored BET passing 10/10
    for sid, failed in ((1, bet_failed), (2, [])):
        db.execute(
            "INSERT INTO signals(id,ts,game_id,ticker,strategy_id,side,model_prob,"
            "market_prob,price_usd,ev_per_contract,units,decision,decision_reason,"
            "created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (sid, 1798000000.0, f"G{sid}", f"KXTEST-{sid}", "S1", "yes",
             0.5, 0.4, 0.4, 0.05, 0.25, "BET", "test", 1798000000.0))
        for name in GATES10:
            passed = 0 if name in failed else 1
            value = "0.30" if name == "AGREEMENT" else ("0.05" if passed else "0.0")
            db.execute(
                "INSERT INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                "VALUES (?,?,?,?,?)", (sid, name, passed, value, "t"))
    db.commit()
    return db


def test_gate_counterfactual_agreement_hard_blocks(tmp_path):
    db = _seed(tmp_path, bet_failed=["AGREEMENT"])
    out = gate_counterfactuals(db)
    rules = out["rules"]
    assert rules["ACTUAL_STORED"]["admitted"] == 2
    assert rules["HARD2_PROV_RISK"]["admitted"] == 2
    # AGREEMENT-hard (slate union) admits only the 10/10 signal
    assert rules["SLATE_UNION_+AGREEMENT"]["signal_ids"] == [2]
    assert rules["STRICT_ALL_GATES"]["signal_ids"] == [2]
    # EDGE-hard does not block an AGREEMENT-failing but edge-passing BET
    assert rules["MARKET_HARD_+EDGE"]["admitted"] == 2
    det = out["bet_signal_detail"][1]
    assert det["failed_gates"] == ["agreement"]
    assert det["disagreement"] == pytest.approx(0.30)
    db.close()


def test_gate_counterfactual_fraction_below_75_blocks(tmp_path):
    db = _seed(tmp_path, bet_failed=["AGREEMENT", "LIQUIDITY", "EDGE_EV"])
    out = gate_counterfactuals(db)
    # 7/10 = 70% < 75%: blocked under every >=75% rule even before hard gates
    assert 1 not in out["rules"]["HARD2_PROV_RISK"]["signal_ids"]
    assert out["bet_signal_detail"][1]["passed_fraction"] == pytest.approx(0.7)
    db.close()
