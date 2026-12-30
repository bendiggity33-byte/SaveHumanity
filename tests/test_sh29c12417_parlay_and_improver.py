"""Tests for sh_29c12417 parlay_analyzer and self_improver."""

from pathlib import Path

from sh_29c12417.parlay_analyzer import analyze_parlays_file, price_parlay_naive_and_rho
from sh_29c12417.self_improver import simulate_gate_recalibration

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "savehumanity.db"
PARLAYS_PATH = ROOT / "data" / "hb4cfa73aef9__parlays.json"


def test_price_parlay_naive_and_rho():
    res = price_parlay_naive_and_rho([0.9, 0.9, 0.9], rho=0.2)
    assert res["naive_prob"] == 0.729
    assert res["rho_adjusted_prob"] > res["naive_prob"]
    assert res["edge_multiplier"] > 1.0


def test_analyze_parlays_file():
    out = analyze_parlays_file(PARLAYS_PATH)
    assert "parlay_count" in out
    assert isinstance(out["parlays"], list)


def test_simulate_gate_recalibration():
    res = simulate_gate_recalibration(DB_PATH)
    assert res["total_signals"] >= 193
    assert len(res["redundant_100pct_gates"]) >= 1
    assert res["strict_discriminating_ge_75pct_signals"] <= res["baseline_ge_75pct_signals"]
