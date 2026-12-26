"""Canonical gate identity and non-voting advisory regression tests.

Session arena/a386f1d1.  These tests are offline and never construct a client,
order, credential, or live market connection.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from savehumanity.config import Config
from savehumanity.gates import evaluate_gates as evaluate_legacy_context
from savehumanity.validation import (
    CANONICAL_GATE_ALIASES,
    CONTEXT_PROFILE_GATES,
    EXECUTION_PROFILE_GATES,
    MARKET_PROFILE_GATES,
    PROFILE_GATES,
    SPORT_PROFILE_GATES,
    canonical_gate_key,
    decision_from_gates,
    evaluate_gates,
    evaluate_market_gates,
)


CFG = Config()


def _sports_gates(**overrides):
    kwargs = dict(
        cfg=CFG,
        freshness_hours={"schedule": 1, "stats": 2, "injuries": 1, "market": 0.1},
        provenance_ok=True,
        ev_usd=0.10,
        disagreement=0.05,
        luck_z_abs=0.5,
        n_sims=20_000,
        mc_stderr=0.003,
        injury_swing=0.03,
        relied_player_out_unpriced=False,
        spread_usd=0.04,
        open_interest=500,
        exposure_after_fraction=0.05,
        units_planned=0.25,
        units_used_today=0,
        duplicate_open_order=False,
    )
    kwargs.update(overrides)
    return evaluate_gates(**kwargs)


def _market_gates(**overrides):
    kwargs = dict(
        cfg=CFG,
        market_age_hours=0.1,
        ratings_age_hours=1.0,
        provenance_ok=True,
        provenance_reasons=[],
        edge_prob=0.10,
        ev_usd=0.10,
        disagreement=0.05,
        n_sims=20_000,
        mc_stderr=0.003,
        spreads_usd=[0.02, 0.02],
        open_interests=[500, 500],
        event_integrity=(True, "two complementary legs"),
        exposure_after_fraction=0.05,
        units_planned=0.25,
        units_used_today=0,
        duplicate_open_order=False,
        execution_ready=True,
    )
    kwargs.update(overrides)
    return evaluate_market_gates(**kwargs)


def test_sports_profile_has_ten_weighted_keys_and_rest_is_non_voting():
    plain = _sports_gates()
    assert len(plain) == 10
    assert {row["gate_key"] for row in plain} == set(SPORT_PROFILE_GATES)
    baseline = decision_from_gates(plain, CFG)
    assert baseline["decision"] == "BET"

    with_advisory = _sports_gates(rest_diff_days=0, travel_miles_diff=100)
    assert len(with_advisory) == 11
    advisory = [row for row in with_advisory if row.get("advisory")]
    assert len(advisory) == 1 and advisory[0]["gate_key"] == "rest_travel"
    result = decision_from_gates(with_advisory, CFG)
    assert result["decision"] == baseline["decision"]
    assert result["n_pass"] == baseline["n_pass"]
    assert result["fraction"] == baseline["fraction"] == 1.0
    assert result["advisory_gate_keys"] == ["rest_travel"]


def test_market_profile_uses_canonical_keys_and_advisory_does_not_change_roi_rule():
    plain = _market_gates()
    assert len(plain) == 10
    assert {row["gate_key"] for row in plain} == set(MARKET_PROFILE_GATES)
    baseline = decision_from_gates(plain, CFG)
    assert baseline["decision"] == "BET"

    with_advisory = _market_gates(rest_diff_days=None, travel_miles_diff=250)
    result = decision_from_gates(with_advisory, CFG)
    assert len(with_advisory) == 11
    assert result["decision"] == baseline["decision"]
    assert result["n_pass"] == 10 and result["fraction"] == 1.0
    assert result["advisory_gates"][0]["passed"] is False  # incomplete evidence is visible, not a veto


def test_legacy_context_emits_the_same_canonical_identity_vocabulary():
    now = datetime.now(timezone.utc)
    result = evaluate_legacy_context({
        "retrieved_at_iso": now.isoformat(),
        "provenance_ok": True,
        "edge": 0.08,
        "ev_per_contract": 0.05,
        "estimator_disagreement": 0.05,
        "luck_z_home": 0.5,
        "luck_z_away": -0.4,
        "injury_status_known": True,
        "rest_diff_days": 0,
        "travel_miles_diff": 100.0,
        "spread_dollars": 0.04,
        "open_interest": 100.0,
        "daily_risk_units_after": 2.0,
        "demo_only_confirmed": True,
        "duplicate_client_order_id": False,
    }, now=now)
    assert result["decision"] == "TRADE"
    assert result["profile"] == "legacy_context"
    assert result["canonical_profile_ok"] is True
    assert {row["gate_key"] for row in result["gates"]} == set(CONTEXT_PROFILE_GATES)
    assert all(row["gate_name"] == row["name"] for row in result["gates"])


def test_two_aliases_for_one_concept_cannot_complete_a_decision():
    gates = _sports_gates()
    gates[0] = dict(gates[0], gate_name="PROVENANCE_VERIFIED", gate_key="provenance")
    result = decision_from_gates(gates, CFG)
    assert result["decision"] == "REJECT"
    assert result["hard_ok"] is False
    assert "incomplete" in result["reason"]


def test_checked_in_catalogue_matches_code_and_json_is_valid():
    root = Path(__file__).resolve().parents[1]
    catalog = json.loads((root / "config" / "hafa91b6a7d6__gates.json").read_text())
    assert catalog["threshold"] == CFG.min_gate_fraction
    assert catalog["executable_profiles"] == list(EXECUTION_PROFILE_GATES)
    assert catalog["legacy_catalogue"]["executable"] is False
    assert {gate["name"] for gate in catalog["legacy_catalogue"]["gates"]} >= {
        "risk_reward", "preregistration_ledger",
    }
    assert catalog["profiles"]["sports"]["weighted_gates"] == list(SPORT_PROFILE_GATES)
    assert catalog["profiles"]["market_slate"]["weighted_gates"] == list(MARKET_PROFILE_GATES)
    assert catalog["profiles"]["legacy_context"]["weighted_gates"] == list(CONTEXT_PROFILE_GATES)
    def normalize(value):
        return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")

    catalog_aliases = {
        normalize(alias): key
        for key, aliases in catalog["canonical_keys"].items()
        for alias in aliases
    }
    code_aliases = {normalize(alias): key for alias, key in CANONICAL_GATE_ALIASES.items()}
    assert catalog_aliases == code_aliases
    for name, roster in PROFILE_GATES.items():
        assert catalog["profiles"][name]["weighted_gates"] == list(roster)


def test_ten_distinct_unknown_names_cannot_authorize_a_bet():
    gates = _sports_gates()
    # Keep both hard-gate names but replace one ordinary gate with an unknown
    # name. Distinctness alone must not be enough to complete a profile.
    gates[2] = dict(gates[2], gate_name="UNRELATED_CHECK", gate_key="unrelated_check")
    result = decision_from_gates(gates, CFG)
    assert result["decision"] == "REJECT"
    assert result["profile_ok"] is False
    assert "profile roster mismatch" in result["reason"]


def test_supplied_gate_key_cannot_contradict_the_gate_name():
    gates = _sports_gates()
    gates[1] = dict(gates[1], gate_key="risk_limits")
    result = decision_from_gates(gates, CFG)
    assert result["decision"] == "REJECT"
    assert result["invalid_gate_keys"] == [None]
    assert result["hard_ok"] is False


def test_advisory_metadata_cannot_hide_a_failed_hard_gate():
    gates = _sports_gates(provenance_ok=False)
    provenance = next(row for row in gates if row["gate_key"] == "provenance")
    provenance["advisory"] = True
    result = decision_from_gates(gates, CFG)
    assert result["decision"] == "REJECT"
    assert result["invalid_advisory_gate_keys"] == ["provenance"]
    assert result["hard_ok"] is False


def test_explicit_profile_rejects_a_different_valid_roster():
    result = decision_from_gates(_market_gates(), CFG, profile="sports")
    assert result["decision"] == "REJECT"
    assert result["profile_ok"] is False


def test_truthy_string_pass_flag_is_not_accepted_as_evidence():
    gates = _sports_gates()
    provenance = next(row for row in gates if row["gate_key"] == "provenance")
    provenance["passed"] = "false"
    result = decision_from_gates(gates, CFG)
    assert result["decision"] == "REJECT"
    assert result["invalid_pass_flag_rows"]
    assert result["hard_ok"] is False


def test_legacy_context_roster_is_not_an_execution_profile():
    gates = _sports_gates()
    for row, key in zip(gates, CONTEXT_PROFILE_GATES):
        row.update(gate_name=key, gate_key=key, passed=True)
    result = decision_from_gates(gates, CFG)
    assert result["decision"] == "REJECT"
    assert result["profile_ok"] is False


def test_75_percent_boundary_uses_only_weighted_gates():
    gates = _sports_gates()
    for key in ("edge_ev", "agreement"):
        next(row for row in gates if row["gate_key"] == key)["passed"] = False
    eight = decision_from_gates(gates, CFG)
    assert eight["decision"] == "BET"
    assert eight["n_pass"] == 8 and eight["fraction"] == 0.8

    next(row for row in gates if row["gate_key"] == "luck_band")["passed"] = False
    seven = decision_from_gates(gates, CFG)
    assert seven["decision"] == "REJECT"
    assert seven["n_pass"] == 7 and seven["fraction"] == 0.7
