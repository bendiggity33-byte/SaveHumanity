# file-uid: 0c0d983edacdb54a (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Ten standardized validation gates per event. A demo trade may be placed
only when >= 75% of gates pass (8 of 10) AND no HARD gate fails AND there is
positive expected value at the traded price. Every gate result — pass, fail
or unknown — is persisted with reasoning (journal + report).

Gate list (fixed names; strategies may tighten thresholds via pre-registration
but may not delete gates):
  G01_EDGE            model prob - market price >= strategy edge floor
  G02_AGREEMENT       |pA - pB| <= strategy max disagreement
  G03_SAMPLE          games/observations behind the estimate >= floor
  G04_FRESHNESS       all inputs fresh & provenance-verified within TTL
  G05_LIQUIDITY       spread/volume adequate for the intended size
  G06_INJURY          no unresolved material injury uncertainty (or priced in)
  G07_OOS_SKILL       strategy OOS log-loss beats the market baseline (or unknown pre-first-bet)
  G08_LUCK_BAND       no involved team outside the luck-noise band (|z| bound) when bet leans on it
  G09_REST_TRAVEL     rest/back-to-back/travel disadvantage within limits (or adjusted)
  G10_RISK_STALE      exposure/correlation caps ok AND line not stale (no >=$0.10 move in last N min unmodelled)
Hard gates (any failure blocks regardless of fraction): G04 freshness/provenance,
plus system-level: demo-only host, duplicate-order check, pre-registration exists.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

PASS_FRACTION_REQUIRED = 0.75


@dataclass
class GateResult:
    gate: str
    status: str            # PASS | FAIL | UNKNOWN
    value: object
    threshold: object
    reasoning: str

    def to_dict(self):
        return asdict(self)


def _g(name, ok, value, threshold, reasoning):
    status = "UNKNOWN" if ok is None else ("PASS" if ok else "FAIL")
    return GateResult(name, status, value, threshold, reasoning)


def evaluate_gates(ctx: dict) -> dict:
    """ctx keys (all optional except where noted):
    edge, min_edge, disagreement, max_disagreement, sample_size, min_sample,
    inputs_fresh (bool), provenance_ok (bool), spread_usd, max_spread, volume,
    min_volume, injury_uncertainty (0..1), max_injury_uncertainty,
    oos_logloss_strategy, oos_logloss_market, luck_z_home, luck_z_away,
    luck_z_max, rest_disadvantage_pts, max_rest_disadvantage,
    exposure_fraction, max_exposure, minutes_since_line_move, stale_minutes,
    preregistration_ok (bool), duplicate_order (bool), demo_only (bool)
    """
    gates: list[GateResult] = []

    def cmp(key, thr_key, gate, fmt):
        v, t = ctx.get(key), ctx.get(thr_key)
        if v is None or t is None:
            return _g(gate, None, v, t, "insufficient data to evaluate")
        return _g(gate, v >= t, round(v, 6) if isinstance(v, float) else v, t, fmt(v, t))

    def cmp_le(key, thr_key, gate, fmt):
        v, t = ctx.get(key), ctx.get(thr_key)
        if v is None or t is None:
            return _g(gate, None, v, t, "insufficient data to evaluate")
        return _g(gate, v <= t, round(v, 6) if isinstance(v, float) else v, t, fmt(v, t))

    gates.append(cmp("edge", "min_edge", "G01_EDGE",
                     lambda v, t: f"edge {v:+.3f} vs floor {t:+.3f}"))
    gates.append(cmp_le("disagreement", "max_disagreement", "G02_AGREEMENT",
                        lambda v, t: f"estimator disagreement {v:.3f} vs max {t:.3f}"))
    gates.append(cmp("sample_size", "min_sample", "G03_SAMPLE",
                     lambda v, t: f"sample {v} vs floor {t}"))
    fresh_ok = ctx.get("inputs_fresh") and ctx.get("provenance_ok")
    gates.append(_g("G04_FRESHNESS", None if ctx.get("inputs_fresh") is None else bool(fresh_ok),
                    {"fresh": ctx.get("inputs_fresh"), "provenance_ok": ctx.get("provenance_ok")},
                    {"fresh": True, "provenance_ok": True},
                    "inputs fresh and provenance-verified" if fresh_ok else
                    "STALE or UNVERIFIED inputs — hard block"))
    liq_vals = [ctx.get("spread_usd") is not None and ctx.get("spread_usd") <= (ctx.get("max_spread") or 9),
                ctx.get("volume") is not None and ctx.get("volume") >= (ctx.get("min_volume") or 0)]
    gates.append(_g("G05_LIQUIDITY", None if ctx.get("spread_usd") is None and ctx.get("volume") is None
                    else all(liq_vals),
                    {"spread": ctx.get("spread_usd"), "volume": ctx.get("volume")},
                    {"max_spread": ctx.get("max_spread"), "min_volume": ctx.get("min_volume")},
                    f"spread={ctx.get('spread_usd')} volume={ctx.get('volume')}"))
    gates.append(cmp_le("injury_uncertainty", "max_injury_uncertainty", "G06_INJURY",
                        lambda v, t: f"injury uncertainty {v:.2f} vs max {t:.2f} (0=priced in)"))
    if ctx.get("oos_logloss_strategy") is None or ctx.get("oos_logloss_market") is None:
        gates.append(_g("G07_OOS_SKILL", None, None, "strategy < market",
                        "no out-of-sample history yet (pre-first-bet); treated as UNKNOWN"))
    else:
        ok = ctx["oos_logloss_strategy"] < ctx["oos_logloss_market"]
        gates.append(_g("G07_OOS_SKILL", ok, round(ctx["oos_logloss_strategy"], 4),
                        f"< market {ctx['oos_logloss_market']:.4f}",
                        "strategy OOS log-loss beats market" if ok else "strategy OOS log-loss does NOT beat market"))
    zs = [z for z in (ctx.get("luck_z_home"), ctx.get("luck_z_away")) if z is not None]
    zmax_thr = ctx.get("luck_z_max") or 2.0
    if not zs:
        gates.append(_g("G08_LUCK_BAND", None, None, f"|z| <= {zmax_thr}", "no luck z available"))
    else:
        mz = max(abs(z) for z in zs)
        gates.append(_g("G08_LUCK_BAND", mz <= zmax_thr, round(mz, 3), f"|z| <= {zmax_thr}",
                        f"max |luck z| {mz:.2f} (refuse to lean on a team outside the noise band)"))
    gates.append(cmp_le("rest_disadvantage_pts", "max_rest_disadvantage", "G09_REST_TRAVEL",
                        lambda v, t: f"unadjusted rest/travel disadvantage {v:+.2f} pts vs max {t:.2f}"))
    stale_bad = (ctx.get("minutes_since_line_move") is not None and ctx.get("stale_minutes") is not None
                 and ctx["minutes_since_line_move"] < ctx["stale_minutes"])
    exp_ok = (ctx.get("exposure_fraction") is None or ctx.get("max_exposure") is None
              or ctx["exposure_fraction"] <= ctx["max_exposure"])
    if ctx.get("minutes_since_line_move") is None and ctx.get("exposure_fraction") is None:
        gates.append(_g("G10_RISK_STALE", None, None, "exposure/staleness bounds",
                        "no exposure or line-move data supplied"))
    elif not exp_ok:
        gates.append(_g("G10_RISK_STALE", False, ctx.get("exposure_fraction"),
                        f"<= {ctx.get('max_exposure')}", "exposure cap exceeded"))
    elif stale_bad:
        gates.append(_g("G10_RISK_STALE", False, ctx.get("minutes_since_line_move"),
                        f">= {ctx.get('stale_minutes')} min since move expected after >=$0.10 jump",
                        "line moved >=$0.10 very recently and the move is not yet modelled — stale-line risk"))
    else:
        gates.append(_g("G10_RISK_STALE", True, {"exposure": ctx.get("exposure_fraction")},
                        "within caps", "exposure within cap and no unmodelled stale line"))

    hard = []
    if gates[3].status != "PASS":
        hard.append("G04_FRESHNESS/provenance not PASS")
    if ctx.get("preregistration_ok") is False:
        hard.append("no valid frozen pre-registration")
    if ctx.get("duplicate_order"):
        hard.append("duplicate client_order_id already submitted")
    if ctx.get("demo_only") is False:
        hard.append("non-demo Kalshi host")

    passed = sum(1 for g in gates if g.status == "PASS")
    frac = passed / len(gates)
    allowed = (frac >= PASS_FRACTION_REQUIRED) and not hard and (ctx.get("edge") or 0) > 0
    return {
        "gates": [g.to_dict() for g in gates],
        "gates_passed": passed, "gates_total": len(gates), "pass_fraction": round(frac, 4),
        "required_fraction": PASS_FRACTION_REQUIRED,
        "hard_failures": hard,
        "decision_allowed": allowed,
        "summary": (f"{passed}/{len(gates)} gates passed ({frac:.0%}); required >=75% with no hard fail"
                    + (" — ALLOWED" if allowed else " — NOT ALLOWED")),
    }
