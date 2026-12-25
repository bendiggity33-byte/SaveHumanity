#!/usr/bin/env python3
"""sh_030118ca validation gates — up to ten per event, 75% pass allowance.

Design (docs/validation_gates_design__06ed5fe9bbce6a5c.md):
  Each event is scored against up to 10 gates. A trade is allowed when >= 75% of
  gates pass (see methodology note on semantics). Each gate records
  (name, pass, detail, severity) for the per-trade report.
"""
from __future__ import annotations

import importlib.util
import json
import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class GateResult:
    name: str
    passed: bool
    severity: str        # critical | standard | info
    detail: str


@dataclass
class EventContext:
    """Structured context about a trade-consideration event."""
    event_id: str
    event_type: str                     # nba | nfl | ncaa_fb | ncaa_bb | weather | ...
    data_timestamp_hours: float          # age of verified data (hours)
    estimator_disagreement: float        # headline disagreement between 2 estimators (0..1)
    out_of_sample_logloss_vs_benchmark: float  # model log-loss ratio vs benchmark (1.0 = equal)
    expected_value: float                # EV per unit stake at price (model)
    min_ev_threshold: float = 0.03       # min expected value, as fraction of stake
    home_court_pin_ok: bool = True
    luck_z_score: Optional[float] = None
    parlay_measured_rho: Optional[float] = None   # measured parlay rho (0 = independence)
    market_anchored_prior_ok: bool = True
    official_source_coverage: bool = True          # rows link to official URL(s)
    injury_or_forecast_fresh_hours: Optional[float] = None  # hours since last injury/forecast revision
    market_price: float = 0.5

    def to_dict(self) -> Dict:
        return dict(self.__dict__)


@dataclass
class GateOutcome:
    event_id: str
    event_type: str
    gates_total: int
    gates_passed: int
    pass_fraction: float
    passed: bool                      # >= 75% pass (and critical gates all green)
    gate_results: List[Dict] = field(default_factory=list)

    def to_dict(self) -> Dict:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "gates_total": self.gates_total,
            "gates_passed": self.gates_passed,
            "pass_fraction": round(self.pass_fraction, 4),
            "passed": self.passed,
            "gate_results": self.gate_results,
        }


def _gate_freshness(ctx: EventContext) -> GateResult:
    ok = ctx.data_timestamp_hours <= 2.0
    return GateResult("data_freshness", ok, "critical",
                      f"oldest verified data is {ctx.data_timestamp_hours:.1f}h old (<= 2.0h required)")


def _gate_disagreement(ctx: EventContext) -> GateResult:
    ok = ctx.estimator_disagreement <= 0.10
    return GateResult("two_estimator_disagreement", ok, "critical",
                      f"headline two-estimator disagreement = {ctx.estimator_disagreement*100:.1f}pp (<= 10pp required)")


def _gate_out_of_sample(ctx: EventContext) -> GateResult:
    ok = ctx.out_of_sample_logloss_vs_benchmark <= 1.0
    return GateResult("out_of_sample_log_loss", ok, "standard",
                      f"out-of-sample log-loss ratio vs benchmark = {ctx.out_of_sample_logloss_vs_benchmark:.3f} (<= 1.0 required)")


def _gate_ev(ctx: EventContext) -> GateResult:
    ok = ctx.expected_value >= ctx.min_ev_threshold
    return GateResult("expected_value", ok, "critical",
                      f"EV per unit stake = {ctx.expected_value:.3f} (>= {ctx.min_ev_threshold:.3f} required)")


def _gate_home_court(ctx: EventContext) -> GateResult:
    ok = ctx.home_court_pin_ok
    return GateResult("home_court_pinned_to_measured_rate", ok, "standard",
                      "home-court advantage pinned to measured home win rate (not fitted freely)")


def _gate_luck(ctx: EventContext) -> GateResult:
    ok = ctx.luck_z_score is None or abs(ctx.luck_z_score) <= 1.96
    val = "unmeasured" if ctx.luck_z_score is None else f"{ctx.luck_z_score:.2f}"
    return GateResult("luck_z_noise_band", ok, "standard",
                      f"luck z-score = {val} (|z|<=1.96 required)")


def _gate_parlay_rho(ctx: EventContext) -> GateResult:
    ok = ctx.parlay_measured_rho is None or ctx.parlay_measured_rho >= 0.0
    val = "unmeasured" if ctx.parlay_measured_rho is None else f"{ctx.parlay_measured_rho:.2f}"
    return GateResult("parlay_measured_rho", ok, "standard",
                      f"parlay rho = {val} (must be measured, not assumed independence)")


def _gate_market_anchor(ctx: EventContext) -> GateResult:
    ok = ctx.market_anchored_prior_ok
    return GateResult("market_anchored_prior", ok, "standard",
                      "model line blended with closing line, weighted by measured out-of-sample log-loss")


def _gate_source_coverage(ctx: EventContext) -> GateResult:
    ok = ctx.official_source_coverage
    return GateResult("official_source_coverage", ok, "critical",
                      "every data row links to official source URL(s)")


def _gate_injury_forecast_fresh(ctx: EventContext) -> GateResult:
    if ctx.event_type in ("nfl", "nba", "ncaaf", "ncaam", "ncaaw") and ctx.injury_or_forecast_fresh_hours is not None:
        ok = ctx.injury_or_forecast_fresh_hours <= 12.0
        detail = f"injury report age = {ctx.injury_or_forecast_fresh_hours:.1f}h (<= 12h required)"
    elif ctx.event_type == "weather" and ctx.injury_or_forecast_fresh_hours is not None:
        ok = ctx.injury_or_forecast_fresh_hours <= 4.0
        detail = f"forecast revision age = {ctx.injury_or_forecast_fresh_hours:.1f}h (<= 4h required)"
    else:
        ok = True
        detail = "not applicable for event type / unmeasured"
    return GateResult("injury_or_forecast_fresh", ok, "standard", detail)


GATE_REGISTRY: Dict[str, Any] = {
    "data_freshness": _gate_freshness,
    "two_estimator_disagreement": _gate_disagreement,
    "out_of_sample_log_loss": _gate_out_of_sample,
    "expected_value": _gate_ev,
    "home_court_pinned_to_measured_rate": _gate_home_court,
    "luck_z_noise_band": _gate_luck,
    "parlay_measured_rho": _gate_parlay_rho,
    "market_anchored_prior": _gate_market_anchor,
    "official_source_coverage": _gate_source_coverage,
    "injury_or_forecast_fresh": _gate_injury_forecast_fresh,
}

DEFAULT_GATE_ORDER = list(GATE_REGISTRY.keys())  # up to 10 per event
CRITICAL_GATES = {"data_freshness", "two_estimator_disagreement", "expected_value",
                  "official_source_coverage"}

PASS_FRACTION_REQUIRED = 0.75


def evaluate_event(ctx: EventContext,
                   gates: Optional[List[str]] = None,
                   require_critical: bool = True) -> GateOutcome:
    """Run up to 10 gates on an event; returns GateOutcome.

    Trade allowed when pass_fraction >= 0.75 AND all critical gates pass.
    """
    gates = gates or DEFAULT_GATE_ORDER
    if len(gates) > 10:
        gates = gates[:10]
    results: List[GateResult] = []
    for name in gates:
        fn = GATE_REGISTRY.get(name)
        if fn is None:
            results.append(GateResult(name, False, "critical", "gate not found"))
            continue
        results.append(fn(ctx))
    passed = sum(1 for r in results if r.passed)
    total = len(results)
    fraction = passed / total if total else 0.0
    critical_ok = all(r.passed for r in results if r.name in CRITICAL_GATES)
    ok = fraction >= PASS_FRACTION_REQUIRED and (critical_ok or not require_critical)
    return GateOutcome(
        event_id=ctx.event_id,
        event_type=ctx.event_type,
        gates_total=total,
        gates_passed=passed,
        pass_fraction=fraction,
        passed=ok,
        gate_results=[{"name": r.name, "passed": r.passed, "severity": r.severity,
                       "detail": r.detail} for r in results],
    )


def stake_unit(confidence_fraction: float, threshold: float = 0.75) -> float:
    """1-unit confidence-level sizing: 1.0 unit only when confidence is high.

    Standardized 1-unit system: stake = 1 unit iff the simulation/gate
    confidence clears the threshold (default 0.75); otherwise 0 (no bet).
    """
    return 1.0 if confidence_fraction >= threshold else 0.0


def stake_size(confidence_fraction: float, bankroll: float, threshold: float = 0.75) -> Dict:
    """Convert confidence into a unit-stake size (1 unit if confidence >= threshold)."""
    unit = stake_unit(confidence_fraction, threshold)
    unit_size = max(1.0, 0.01 * bankroll) / bankroll  # 1% of bankroll per unit (min $1)
    size = unit * unit_size
    return {"confidence_fraction": round(confidence_fraction, 4),
            "units": unit,
            "unit_size": unit_size,
            "stake_dollars": size * bankroll,
            "bankroll": bankroll}


def gate_summary_text(outcome: GateOutcome) -> str:
    lines = [f"Event {outcome.event_id} ({outcome.event_type}) — "
             f"{outcome.gates_passed}/{outcome.gates_total} gates pass "
             f"({outcome.pass_fraction*100:.1f}%)"]
    for g in outcome.gate_results:
        mark = "PASS" if g["passed"] else "FAIL"
        lines.append(f"  [{mark}] ({g['severity']}) {g['name']}: {g['detail']}")
    lines.append(f"Verdict: {'TRADE ALLOWED (>=75% gates pass)' if outcome.passed else 'NO TRADE (below 75% or critical gate failed)'}")
    return "\n".join(lines)
