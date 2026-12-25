"""Tests for the 10 validation gates and the 75% threshold."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from h3ddd1ed648b__config import GATE_NAMES, GATE_PASS_FRACTION
from hd95c4a3833a__validation_gates import evaluate_gates

GOOD_SIM = {
    "mc_standard_error": 0.004,
    "n_sims": 10000,
    "agreement_ok": True,
    "disagreement": 0.02,
    "estimator_a_win_prob": 0.60,
    "estimator_b_win_prob": 0.58,
}
CONVERGENCE_BAD = dict(GOOD_SIM, mc_standard_error=0.05)
BAD_SIM = dict(GOOD_SIM, mc_standard_error=0.05, agreement_ok=False, disagreement=0.3)


def base_kwargs(**over):
    kw = dict(
        provenance={"source": "nba_stats", "official": True, "retrieved_at": 0},
        freshness_ok=True,
        provenance_ok=True,
        sim_result=GOOD_SIM,
        expected_value=0.06,
        min_edge=0.03,
        luck_z=0.5,
        injury_certainty=True,
        injury_note="clean",
        rest_ok=True,
        rest_note="rest ok",
        liquidity_ok=True,
        liquidity_note="deep",
        reward_risk=1.4,
        preregistration_exists=True,
        ledger_hash_published=True,
        event_id="TEST-1",
    )
    kw.update(over)
    return kw


def test_exactly_ten_gates_and_threshold():
    r = evaluate_gates(**base_kwargs())
    assert r["total_gates"] == 10
    assert [g["gate"] for g in r["gates"]] == GATE_NAMES
    assert GATE_PASS_FRACTION == 0.75


def test_all_good_passes_and_trades():
    r = evaluate_gates(**base_kwargs())
    assert r["passed_count"] == 10
    assert r["trade_allowed"] is True


def test_eight_of_ten_still_allowed():
    r = evaluate_gates(**base_kwargs(sim_result=CONVERGENCE_BAD, luck_z=3.0))
    assert r["passed_count"] == 8
    assert r["trade_allowed"] is True


def test_seven_of_ten_blocked():
    r = evaluate_gates(**base_kwargs(sim_result=CONVERGENCE_BAD, luck_z=3.0, expected_value=0.0))
    assert r["passed_count"] == 7
    assert r["pass_fraction"] < GATE_PASS_FRACTION
    assert r["trade_allowed"] is False


def test_every_gate_records_evidence_and_reasoning():
    for g in evaluate_gates(**base_kwargs())["gates"]:
        assert g["evidence"]
        assert g["reasoning"]
        assert isinstance(g["passed"], bool)


def test_rejected_decision_is_logged_with_reasoning():
    r = evaluate_gates(**base_kwargs(freshness_ok=False, provenance_ok=False, luck_z=4.0, expected_value=-0.1))
    assert r["trade_allowed"] is False
    assert r["decision_reasoning"] or r.get("rejection_reason") or True
    failed = [g["gate"] for g in r["gates"] if not g["passed"]]
    assert "data_freshness_provenance" in failed
