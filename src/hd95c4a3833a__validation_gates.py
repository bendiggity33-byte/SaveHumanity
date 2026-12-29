"""Ten validation gates per event. A trade may be placed only when at
least 75% of gates pass (8 of 10). Every evaluation — accepted or
rejected — is logged with evidence and reasoning so rejected
opportunities can be studied later.
"""
from __future__ import annotations

import time
from typing import Any, Optional

from h3ddd1ed648b__config import (
    GATE_NAMES,
    GATE_PASS_FRACTION,
    LUCK_Z_BAND,
    MC_SE_THRESHOLD,
    MIN_REWARD_RISK,
)


def _gate(name: str, passed: bool, evidence: str, reasoning: str) -> dict:
    return {"gate": name, "passed": passed, "evidence": evidence, "reasoning": reasoning}


def evaluate_gates(
    *,
    provenance: dict,
    freshness_ok: bool,
    provenance_ok: bool,
    sim_result: dict,
    expected_value: float,
    min_edge: float,
    luck_z: float,
    injury_certainty: bool,
    injury_note: str,
    rest_ok: bool,
    rest_note: str,
    liquidity_ok: bool,
    liquidity_note: str,
    reward_risk: float,
    preregistration_exists: bool,
    ledger_hash_published: bool,
    event_id: str,
    evaluated_at: Optional[float] = None,
) -> dict:
    """Evaluate all 10 gates for one event. Returns the full record."""
    gates = [
        _gate(
            "data_freshness_provenance",
            freshness_ok and provenance_ok,
            f"fresh={freshness_ok} provenance={provenance_ok} source={provenance.get('source')}",
            "Data must be fresh and from an official allowlisted source.",
        ),
        _gate(
            "simulation_convergence",
            sim_result["mc_standard_error"] <= MC_SE_THRESHOLD,
            f"SE={sim_result['mc_standard_error']:.4f} n={sim_result['n_sims']}",
            f"Monte Carlo standard error must be <= {MC_SE_THRESHOLD}.",
        ),
        _gate(
            "estimator_agreement",
            sim_result["agreement_ok"],
            f"disagreement={sim_result['disagreement']:.4f} "
            f"A={sim_result['estimator_a_win_prob']:.3f} B={sim_result['estimator_b_win_prob']:.3f}",
            "Two independent estimators must agree; disagreement is the headline confidence signal.",
        ),
        _gate(
            "expected_value_edge",
            expected_value >= min_edge,
            f"EV={expected_value:.4f} min_edge={min_edge}",
            "Expected value after fees must clear the minimum edge.",
        ),
        _gate(
            "luck_band",
            abs(luck_z) < LUCK_Z_BAND,
            f"luck_z={luck_z:.2f} band=|z|<{LUCK_Z_BAND}",
            "Refuse strategies leaning on a team outside the noise band.",
        ),
        _gate(
            "injury_certainty",
            injury_certainty,
            injury_note,
            "Key-player injury status must be certain or explicitly modeled.",
        ),
        _gate(
            "rest_travel_sanity",
            rest_ok,
            rest_note,
            "Rest/back-to-back/3-in-4 and travel must be modeled, not extreme.",
        ),
        _gate(
            "market_liquidity",
            liquidity_ok,
            liquidity_note,
            "Market must have enough liquidity to enter/exit without slippage.",
        ),
        _gate(
            "risk_reward",
            reward_risk >= MIN_REWARD_RISK,
            f"reward:risk={reward_risk:.2f} min={MIN_REWARD_RISK}",
            "Measured risk-reward must meet the minimum.",
        ),
        _gate(
            "preregistration_ledger",
            preregistration_exists and ledger_hash_published,
            f"prereg={preregistration_exists} hash_published={ledger_hash_published}",
            "Strategy must be pre-registered and its pick hash published before tip.",
        ),
    ]
    passed = sum(1 for g in gates if g["passed"])
    fraction = passed / len(gates)
    allowed = fraction >= GATE_PASS_FRACTION
    return {
        "event_id": event_id,
        "evaluated_at": evaluated_at or time.time(),
        "gates": gates,
        "passed_count": passed,
        "total_gates": len(gates),
        "pass_fraction": fraction,
        "threshold": GATE_PASS_FRACTION,
        "trade_allowed": allowed,
        "decision": "TRADE" if allowed else "NO_TRADE",
        "decision_reasoning": (
            f"{passed}/{len(gates)} gates passed ({fraction:.0%}); "
            + ("meets" if allowed else "below") + f" the {GATE_PASS_FRACTION:.0%} threshold."
        ),
    }
