"""gates — validation-gate engine (up to 10 gates per event).

A gate is a named check over a rich context dict assembled by the pipeline:
  data_freshness, provenance, estimator_agreement, edge_positive,
  price_band, liquidity_spread, calibration, sample_size, injury_stability,
  risk_limits, signal_stability, market_pinned (weather), forecast_revision.

Rules (preregistered, see research/methodology):
  - at most 10 gates evaluated per event ("create up to ten different
    validation gates per event");
  - a trade may be placed when the pass ratio is >= 0.75
    (configurable min_gate_pass_ratio; "allow up to 75% validation gates
    passed to place trade" — interpreted as a minimum pass threshold of 75%);
  - gates marked critical must additionally pass (provenance + risk_limits),
    because no ratio of soft checks can excuse unverifiable inputs or a
    breached risk limit;
  - every gate result carries machine evidence and human reasoning text —
    these feed the per-trade report and the self-improvement loop.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

MAX_GATES = 10
DEFAULT_MIN_PASS_RATIO = 0.75


class GateResult:
    __slots__ = ("gate_id", "label", "passed", "critical", "evidence", "reason")

    def __init__(self, gate_id: str, label: str, passed: bool, critical: bool,
                 evidence: Dict[str, Any], reason: str):
        self.gate_id = gate_id
        self.label = label
        self.passed = passed
        self.critical = critical
        self.evidence = evidence
        self.reason = reason

    def to_dict(self) -> Dict[str, Any]:
        return {"gate": self.gate_id, "label": self.label, "passed": self.passed,
                "critical": self.critical, "evidence": self.evidence,
                "reason": self.reason}


# ------------------------------------------------------------- gate checks
def check_data_freshness(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    max_age_s = int(params.get("max_age_s", 6 * 3600))
    fresh = ctx.get("freshness_ok", True)
    detail = ctx.get("freshness_detail", [])
    oldest = max((d.get("age_s", 0) for d in detail), default=0)
    passed = bool(fresh) and oldest <= max_age_s
    return GateResult("data_freshness", "Inputs fresh (schedule/stats/injury/forecast)", passed,
                      critical=False, evidence={"max_age_s": max_age_s, "oldest_age_s": oldest,
                                                "detail": detail},
                      reason=(f"oldest live input is {oldest}s old vs limit {max_age_s}s"
                              if passed else f"stale inputs: oldest {oldest}s > {max_age_s}s; "
                              "rebuild deferred until freshness gate passes"))


def check_provenance(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    sources = ctx.get("sources", [])
    bad = [s.get("source_id") or s.get("source") for s in sources
           if s.get("status") not in ("ok", "fixture")]
    fixture_only = bool(sources) and all(s.get("status") == "fixture" for s in sources)
    passed = not bad
    return GateResult("provenance", "All inputs from registered sources", passed,
                      critical=True, evidence={"n_sources": len(sources), "failed": bad,
                                               "fixture_only": fixture_only},
                      reason="every input traceable to the source catalog" if passed
                      else f"unverifiable inputs: {bad}")


def check_estimator_agreement(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    max_dis = float(params.get("max_disagreement", 0.08))
    dis = float(ctx.get("estimator_disagreement", 1.0))
    passed = dis <= max_dis
    return GateResult("estimator_agreement", "Two independent estimators agree", passed,
                      critical=False, evidence={"disagreement": round(dis, 4),
                                                "max": max_dis,
                                                "p_power": ctx.get("p_power"),
                                                "p_market_anchored": ctx.get("p_market_anchored")},
                      reason=(f"|A-B| = {dis:.3f} <= {max_dis}" if passed else
                              f"estimators disagree by {dis:.3f} (> {max_dis}); disagreement is "
                              "the headline confidence signal — no trade while unresolved"))


def check_edge_positive(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    min_edge_c = float(params.get("min_edge_c", 3.0))
    ev = ctx.get("value", {})
    edge_c = float(ev.get("edge_c", -100))
    passed = edge_c >= min_edge_c
    return GateResult("edge_positive", "Positive expected value after fees", passed,
                      critical=False, evidence={"edge_c": edge_c, "ev": ev.get("ev"),
                                                "min_edge_c": min_edge_c},
                      reason=(f"edge {edge_c:.1f}c >= {min_edge_c}c after fees" if passed else
                              f"edge {edge_c:.1f}c below {min_edge_c}c threshold"))


def check_price_band(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    lo, hi = int(params.get("min_price_c", 5)), int(params.get("max_price_c", 95))
    price = int(ctx.get("price_c", 0))
    passed = lo <= price <= hi
    return GateResult("price_band", "Tradeable price band", passed, critical=False,
                      evidence={"price_c": price, "band": [lo, hi]},
                      reason=f"price {price}c in [{lo},{hi}]" if passed else
                      f"price {price}c outside [{lo},{hi}]; payout/liquidity risk")


def check_liquidity_spread(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    max_spread = int(params.get("max_spread_c", 5))
    spread = int(ctx.get("spread_c", 99))
    passed = spread <= max_spread
    return GateResult("liquidity_spread", "Order book spread acceptable", passed, critical=False,
                      evidence={"spread_c": spread, "max_spread_c": max_spread},
                      reason=f"spread {spread}c <= {max_spread}c" if passed else
                      f"spread {spread}c too wide — crossing costs destroy the edge")


def check_calibration(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    max_brier = float(params.get("max_brier", 0.30))
    cal = ctx.get("calibration", {})
    brier = float(cal.get("brier", 1.0))
    n = int(cal.get("n", 0))
    min_n = int(params.get("min_observations", 20))
    passed = brier <= max_brier and n >= min_n
    return GateResult("calibration", "Event-type calibration in bounds", passed, critical=False,
                      evidence={"brier": brier, "n": n, "max_brier": max_brier,
                                "min_n": min_n},
                      reason=(f"OOS Brier {brier:.3f} over {n} events" if passed else
                              f"calibration weak (Brier {brier:.3f}, n={n}) — event type not "
                              "tradeable yet"))


def check_sample_size(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    min_sims = int(params.get("min_sims", 2000))
    min_history = int(params.get("min_history_games", 10))
    sims = int(ctx.get("n_sims", 0))
    hist = int(ctx.get("history_games", 0))
    passed = sims >= min_sims and hist >= min_history
    return GateResult("sample_size", "Simulation and history sample sizes", passed,
                      critical=False,
                      evidence={"n_sims": sims, "min_sims": min_sims,
                                "history_games": hist, "min_history": min_history},
                      reason=f"{sims} draws, {hist} history games" if passed else
                      f"insufficient sample ({sims} draws, {hist} games)")


def check_injury_stability(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    hours = float(params.get("change_window_h", 12))
    changes = ctx.get("injury_changes", [])
    now_s = int(ctx.get("now_s", 0))
    material = [c for c in changes
                if now_s - int(str(c.get("report_ts_s", 0)) or 0) <= hours * 3600
                and c.get("to") == "out"]
    applied = bool(ctx.get("injury_adjustment_applied", False))
    passed = (not material) or applied
    return GateResult("injury_stability", "Injury report stable or adjustment applied", passed,
                      critical=False,
                      evidence={"recent_out_changes": material, "adjustment_applied": applied},
                      reason="no material recent OUT changes" if not material else
                      ("recent OUT change modeled via minutes/usage adjustment" if applied else
                       "recent OUT change NOT modeled — refuse entry"))


def check_risk_limits(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    risk = ctx.get("risk", {})
    passed = bool(risk.get("within_limits", False))
    reasons = risk.get("violations", [])
    return GateResult("risk_limits", "Portfolio risk limits respected", passed, critical=True,
                      evidence=risk,
                      reason="exposure, duplicates and daily loss within limits" if passed else
                      f"risk violations: {reasons}")


def check_signal_stability(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    flips = int(ctx.get("signal_flips", 99))
    max_flips = int(params.get("max_flips", 0))
    passed = flips <= max_flips
    return GateResult("signal_stability", "Signal stable across consecutive sweeps", passed,
                      critical=False,
                      evidence={"signal_flips": flips, "max_flips": max_flips},
                      reason="side unchanged across sweeps" if passed else
                      f"signal flipped {flips} times recently — wait for stability")


def check_forecast_revision(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    max_rev = float(params.get("max_abs_revision_f", 6.0))
    rev = ctx.get("forecast_revision_f")
    passed = rev is not None and abs(float(rev)) <= max_rev
    return GateResult("forecast_revision", "Weather forecast revision bounded", passed,
                      critical=False,
                      evidence={"revision_f": rev, "max_abs_revision_f": max_rev},
                      reason=f"revision {rev}F within +/-{max_rev}F" if passed else
                      f"forecast moved {rev}F — model vs market dislocation too unstable")


def check_market_pinned(ctx: Dict[str, Any], params: Dict[str, Any]) -> GateResult:
    pinned = bool(ctx.get("market_settlement_source_pinned", False))
    return GateResult("market_pinned", "Settlement source pinned for event", passed=pinned,
                      critical=False, evidence={"pinned": pinned},
                      reason="settlement rule verified against event definition" if pinned else
                      "settlement source unclear — cannot value the contract")


CHECKS = {name.replace("check_", ""): fn for name, fn in list(globals().items())
          if name.startswith("check_") and callable(fn)}


def evaluate(gate_config: List[Dict[str, Any]], ctx: Dict[str, Any],
             min_pass_ratio: float = DEFAULT_MIN_PASS_RATIO,
             require_critical: bool = True) -> Dict[str, Any]:
    """Run up to MAX_GATES gates; returns full results + decision."""
    gates = gate_config[:MAX_GATES]
    if len(gate_config) > MAX_GATES:
        raise ValueError(f"gate config has {len(gate_config)} gates; max is {MAX_GATES}")
    results: List[GateResult] = []
    for g in gates:
        fn = CHECKS.get(g["id"])
        if fn is None:
            results.append(GateResult(g["id"], g.get("label", g["id"]), False, False,
                                       {}, "unknown gate id — counted as failed"))
            continue
        results.append(fn(ctx, g.get("params", {})))
    n_pass = sum(1 for r in results if r.passed)
    n = max(1, len(results))
    ratio = n_pass / n
    critical_fail = [r.gate_id for r in results if r.critical and not r.passed]
    allowed = (ratio >= min_pass_ratio) and (not (require_critical and critical_fail))
    return {
        "n_gates": len(results), "n_passed": n_pass,
        "pass_ratio": round(ratio, 4), "min_pass_ratio": min_pass_ratio,
        "critical_failed": critical_fail,
        "allowed": allowed,
        "decision": "TRADE_ALLOWED" if allowed else "TRADE_REJECTED",
        "gates": [r.to_dict() for r in results],
        "failed": [r.to_dict() for r in results if not r.passed],
    }


def load_gate_config(config_dir: str, event_type: str) -> List[Dict[str, Any]]:
    import json, os
    for fn in sorted(os.listdir(config_dir)):
        if fn.startswith(f"gates-{event_type}__") and fn.endswith(".json"):
            with open(os.path.join(config_dir, fn), "r", encoding="utf-8") as f:
                return json.load(f)
    for fn in sorted(os.listdir(config_dir)):
        if fn.startswith("gates-generic__") and fn.endswith(".json"):
            with open(os.path.join(config_dir, fn), "r", encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError(f"no gate config for event type {event_type}")
