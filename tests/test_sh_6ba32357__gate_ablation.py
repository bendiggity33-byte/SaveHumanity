"""Unit tests for sh_6ba32357 10-gate ablation, every-trade reasoning & parlay study."""
from __future__ import annotations

import json

from scripts.sh_6ba32357__gate_ablation_and_parlays import (
    DB_PATH,
    OUT_JSON,
    OUT_MD,
    _correl_adjust_parlay_prob,
    analyze_gates_and_trades,
)


def test_gate_ablation_invariants() -> None:
    res = analyze_gates_and_trades(DB_PATH)
    assert res["signals_total"] == 193
    assert res["eligible_75_pct"] >= res["eligible_strict_100_pct"]
    assert len(res["trades"]) == 10
    assert len(res["gate_ablation"]) >= 10
    for row in res["gate_ablation"]:
        assert row["eligible_75_without_gate"] >= res["eligible_75_pct"]


def test_parlay_correlation_helper() -> None:
    out = _correl_adjust_parlay_prob([0.9, 0.9], rho=0.12)
    assert out["naive_product"] == 0.81
    assert out["corr_adjusted"] > out["naive_product"]
    assert 0.0 <= out["corr_adjusted"] <= 1.0


def test_ablation_outputs_exist() -> None:
    assert OUT_JSON.exists()
    assert OUT_MD.exists()
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert data["signals_total"] == 193
    md = OUT_MD.read_text(encoding="utf-8")
    assert "Single-Gate Ablation" in md
    assert "Every Demo Trade Reasoning Table" in md
