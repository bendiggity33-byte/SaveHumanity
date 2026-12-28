"""Unit tests — session arena/5d218550 staking standardization study.

Pure functions of the session module; no network, no writes to repo state.
The module is imported by path so tests work on any branch layout.
"""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "sh_5d218550__staking_standardization.py"

spec = importlib.util.spec_from_file_location("sh_5d218550__staking_standardization", MODULE_PATH)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)


def test_expected_value_after_fee():
    # p=0.6, price=0.5, fee=0.07: 0.6 - 0.5 - 0.07*0.5*0.5
    ev = mod.expected_value_usd(0.6, 0.5)
    assert ev == pytest.approx(0.0825, abs=1e-9)


def test_expected_value_clamps_to_unit_interval():
    assert mod.expected_value_usd(1.5, 0.5) == pytest.approx(mod.expected_value_usd(1.0, 0.5))


def test_expected_value_non_tradable_price():
    assert mod.expected_value_usd(0.7, 0.0) == 0.0
    assert mod.expected_value_usd(0.7, 1.0) == 0.0


def test_kelly_fraction_math():
    # b = (1-0.5)/0.5 = 1.0 ; kelly = (b*p - (1-p))/b = 0.6-0.4 = 0.2
    assert mod.kelly_fraction(0.6, 0.5) == pytest.approx(0.2)


def test_kelly_zero_when_unfavourable():
    assert mod.kelly_fraction(0.2, 0.5) == 0.0


def test_tier_high_requires_low_disagreement_and_ev():
    assert mod.tier_for(0.02, 0.10)["tier"] == "High"
    assert mod.tier_for(0.02, 0.10)["units"] == 1.0
    # disagreement too high even with strong EV
    assert mod.tier_for(0.10, 0.10)["tier"] == "Medium" or mod.tier_for(0.10, 0.10)["tier"] == "Low"


def test_tier_medium_boundary():
    assert mod.tier_for(0.05, 0.03)["tier"] == "Medium"
    assert mod.tier_for(0.05, 0.01)["tier"] == "Low"


def test_tier_low_and_none():
    assert mod.tier_for(0.50, 0.01)["tier"] == "Low"
    assert mod.tier_for(0.50, 0.01)["units"] == 0.25
    assert mod.tier_for(0.50, 0.0)["tier"] == "None"
    assert mod.tier_for(0.50, 0.0)["units"] == 0.0


def test_tier_never_exceeds_one_unit():
    assert mod.tier_for(0.01, 0.01)["units"] <= 1.0


def test_analyze_produces_matches_gate_evaluations():
    out = mod.analyze(ROOT, "2026-12-26T00:00:00Z")
    records = out["records"]
<<<<<<< HEAD
    # Slate counts are time-sensitive: markets delist after resolution (the
    # 2026-12-26 slate had 27 records at authoring, 17 after settlement) —
    # assert a healthy floor + league coverage instead of a frozen count
    # (defect fix, claim #207: the frozen count blocked the consolidated
    # canonical cycle's unit-test step).
    assert len(records) >= 10
=======
    assert len(records) >= 1  # count grows with the live gate log; invariant below
>>>>>>> origin/main
    assert {r["league"] for r in records} >= {"NBA", "NFL", "NCAA_FOOTBALL"}
    # every record has the standardized tier present
    for r in records:
        assert r["tier"] in {"High", "Medium", "Low", "None"}
        assert r["units"] <= 1.0
        assert isinstance(r["kelly_crosscheck"], float)


def test_markdown_report_contains_required_sections():
    out = mod.analyze(ROOT, "2026-12-26T00:00:00Z")
    md = out["markdown"]
    for section in [
        "1-UNIT CONFIDENCE STAKING STANDARDIZATION",
        "Slate totals",
        "Standardized ladder distribution",
        "Gate decision × expected value",
        "Per-league standardization summary",
        "governance finding",
        "Open questions",
        "Limitations",
    ]:
        assert section.lower() in md.lower(), section


def test_json_summary_has_summary_and_records():
    out = mod.analyze(ROOT, "2026-12-26T00:00:00Z")
    summary = out["summary"]
<<<<<<< HEAD
    # summary must agree with the records it summarizes, whatever the slate
    # size is today (frozen count removed — claim #207)
    n = len(out["records"])
    assert n >= 10
    assert summary["total"]["n"] == n
    assert "cross_tab" in summary
    assert summary["cross_tab"]["TRADE_pos"] + summary["cross_tab"]["TRADE_neg"] + \
        summary["cross_tab"]["NO_TRADE_pos"] + summary["cross_tab"]["NO_TRADE_neg"] == n
=======
    assert summary["total"]["n"] == len(out["records"])
    assert "cross_tab" in summary
    assert summary["cross_tab"]["TRADE_pos"] + summary["cross_tab"]["TRADE_neg"] + \
        summary["cross_tab"]["NO_TRADE_pos"] + summary["cross_tab"]["NO_TRADE_neg"] == len(out["records"])
>>>>>>> origin/main


def test_v1_integer_ladder_fields_present():
    out = mod.analyze(ROOT, "2026-12-26T00:00:00Z")
    for r in out["records"]:
        assert 0 <= r["v1_integer_ladder_units"] <= 5
        assert r["decision_hard_ev_gate"] in {"TRADE", "NO_TRADE"}
        assert r["hard_gate_flip"] in {True, False}


def test_hard_gate_counterfactual_consistency():
    out = mod.analyze(ROOT, "2026-12-26T00:00:00Z")
    hf = out["summary"]["hard_gate_counterfactual"]
    assert hf["events_trade_after"] == hf["events_trade_before"] - len(hf["flips"])
    # flipped events are exactly the events whose gate decision is TRADE but EV <= 0
    for ticker in hf["flips"]:
        r = next(r for r in out["records"] if r["market_ticker"] == ticker)
        assert r["gate_decision"] == "TRADE"
        assert (r["stored_expected_value"] or 0.0) <= 0


def test_v1_avg_much_higher_than_v2():
    out = mod.analyze(ROOT, "2026-12-26T00:00:00Z")
    assert out["summary"]["mean_v1_integer_ladder_units"] > out["summary"]["total"]["mean_units"] * 5
