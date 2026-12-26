"""Legacy context adapter for the canonical gate catalogue.

The execution pipeline uses ``validation.py``.  This module retains its public
context API for compatibility, but every result now carries a stable
``gate_key`` and an explicit ``legacy_context`` profile roster.  The canonical
keys are shared with sports/market reports; no gate is hidden from an audit.

Rule (per project spec): a trade may be placed when **>=75% of applicable
gates pass**. With 10 applicable gates that means >=8 must pass (75% of 10
is 7.5). For an executable decision this implementation is deliberately
stricter: all ten gates must be evaluated, and NA is not silently removed
from the denominator. Thus an incomplete context is NO_TRADE even if the
remaining fraction is high. Provenance (G02) and risk/demo/duplicate controls
(G10) are hard gates above the percentage rule; a percentage can never
authorise a real-money order, an unverified input, or a duplicate.

Every gate returns pass/fail/na with a human-readable reason. Rejections are
logged with the full gate table: they are tomorrow's strategy research data.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from .validation import (CONTEXT_PROFILE_GATES, canonical_gate_key)


@dataclass(frozen=True)
class RiskConfig:
    """Frozen thresholds for the standalone ten-gate context API.

    The pipeline's ``Config`` remains the governing execution configuration.
    Keeping this small value object here avoids mutable safety thresholds and
    keeps this module independent of the pipeline configuration schema.
    """

    max_data_age_hours: float = 48.0
    min_edge_vs_market: float = 0.03
    min_ev_per_contract: float = 0.0
    max_estimator_disagreement: float = 0.15
    max_luck_z: float = 2.0
    max_spread_dollars: float = 0.10
    max_daily_risk_units: float = 20.0
    gate_pass_threshold: float = 0.75
    unit_is_bankroll_fraction: float = 0.01
    max_units_per_event: float = 1.0


@dataclass(frozen=True)
class GateResult:
    gate_id: str
    name: str
    status: str  # PASS | FAIL | NA
    value: Any
    threshold: Any
    reasoning: str

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    @property
    def gate_key(self) -> str:
        """Stable canonical identity shared with ``validation.py`` reports."""
        return canonical_gate_key(self.name)


def _hours_between(then_iso: str, now: datetime) -> float | None:
    try:
        t = datetime.fromisoformat(then_iso.replace("Z", "+00:00"))
    except Exception:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (now - t).total_seconds() / 3600.0


def evaluate_gates(ctx: dict[str, Any], risk: RiskConfig | None = None,
                   now: datetime | None = None) -> dict:
    """Evaluate all 10 gates for one opportunity context.

    ctx keys (all optional; missing => NA rather than a fabricated pass):
      retrieved_at_iso, provenance_ok, edge, ev_per_contract,
      estimator_disagreement, luck_z_home, luck_z_away,
      injury_status_known, rest_diff_days, travel_miles_diff,
      spread_dollars, open_interest, market_prob_is_real,
      demo_only_confirmed, duplicate_client_order_id, daily_risk_units_after
    """
    risk = risk or RiskConfig()
    now = now or datetime.now(timezone.utc)
    gates: list[GateResult] = []

    age = _hours_between(ctx["retrieved_at_iso"], now) if ctx.get("retrieved_at_iso") else None
    if age is None:
        gates.append(GateResult("G01", "DATA_FRESHNESS", "NA", None, f"<={risk.max_data_age_hours}h",
                                "No retrieval timestamp supplied; freshness cannot be verified."))
    else:
        ok = 0 <= age <= risk.max_data_age_hours
        gates.append(GateResult("G01", "DATA_FRESHNESS", "PASS" if ok else "FAIL",
                                round(age, 2), f"<={risk.max_data_age_hours}h",
                                f"Inputs retrieved {age:.1f}h ago (limit {risk.max_data_age_hours}h)."))

    if "provenance_ok" not in ctx:
        gates.append(GateResult("G02", "PROVENANCE_VERIFIED", "NA", None, True,
                                "No provenance record supplied (URL + hash + retrieval time)."))
    else:
        ok = bool(ctx["provenance_ok"])
        gates.append(GateResult("G02", "PROVENANCE_VERIFIED", "PASS" if ok else "FAIL",
                                ok, True,
                                "Source URL, content hash and retrieval time recorded." if ok
                                else "Inputs lack verified provenance (missing URL/hash/time)."))

    if "edge" not in ctx:
        gates.append(GateResult("G03", "EDGE_VS_MARKET", "NA", None, f">={risk.min_edge_vs_market}",
                                "No model-vs-market edge supplied."))
    else:
        ok = ctx["edge"] >= risk.min_edge_vs_market
        gates.append(GateResult("G03", "EDGE_VS_MARKET", "PASS" if ok else "FAIL",
                                round(ctx["edge"], 4), f">={risk.min_edge_vs_market}",
                                f"Model edge {ctx['edge']:+.1%} vs market (min {risk.min_edge_vs_market:.0%})."))

    if "ev_per_contract" not in ctx:
        gates.append(GateResult("G04", "EXPECTED_VALUE_AFTER_FEES", "NA", None, f">{risk.min_ev_per_contract}",
                                "No EV estimate supplied."))
    else:
        ok = ctx["ev_per_contract"] > risk.min_ev_per_contract
        gates.append(GateResult("G04", "EXPECTED_VALUE_AFTER_FEES", "PASS" if ok else "FAIL",
                                round(ctx["ev_per_contract"], 4), f">{risk.min_ev_per_contract}",
                                f"EV/contract ${ctx['ev_per_contract']:+.4f} after estimated fees."))

    if "estimator_disagreement" not in ctx:
        gates.append(GateResult("G05", "ESTIMATOR_AGREEMENT", "NA", None, f"<={risk.max_estimator_disagreement}",
                                "Only one estimator supplied; disagreement unknown."))
    else:
        ok = ctx["estimator_disagreement"] <= risk.max_estimator_disagreement
        gates.append(GateResult("G05", "ESTIMATOR_AGREEMENT", "PASS" if ok else "FAIL",
                                round(ctx["estimator_disagreement"], 4),
                                f"<={risk.max_estimator_disagreement}",
                                f"|P_A - P_B| = {ctx['estimator_disagreement']:.3f} (headline confidence)."))

    zc = [ctx.get(k) for k in ("luck_z_home", "luck_z_away") if ctx.get(k) is not None]
    if len(zc) != 2:
        gates.append(GateResult("G06", "LUCK_WITHIN_NOISE_BAND", "NA", None, f"|z|<={risk.max_luck_z}",
                                "Both home and away luck z-scores are required; one team is insufficient."))
    else:
        worst = max(abs(z) for z in zc)
        ok = worst <= risk.max_luck_z
        gates.append(GateResult("G06", "LUCK_WITHIN_NOISE_BAND", "PASS" if ok else "FAIL",
                                round(worst, 3), f"|z|<={risk.max_luck_z}",
                                f"Worst |luck z| = {worst:.2f}; refuse to lean on teams outside the noise band."))

    if "injury_status_known" not in ctx:
        gates.append(GateResult("G07", "INJURY_STATUS_KNOWN", "NA", None, True,
                                "No injury-report status supplied for relevant players."))
    else:
        ok = bool(ctx["injury_status_known"])
        gates.append(GateResult("G07", "INJURY_STATUS_KNOWN", "PASS" if ok else "FAIL",
                                ok, True,
                                "Injury status known and priced into simulation." if ok
                                else "Material injury status unknown/unpriced — do not bet blind."))

    rd, td = ctx.get("rest_diff_days"), ctx.get("travel_miles_diff")
    if rd is None or td is None:
        gates.append(GateResult("G08", "REST_AND_TRAVEL_COMPUTED", "NA", None, "computed",
                                "Both rest and travel values are required from the official schedule + arena table."))
    else:
        # Fail only on extreme, documented imbalances against our side.
        bad = rd <= -2 or td <= -2000
        gates.append(GateResult("G08", "REST_AND_TRAVEL_COMPUTED", "FAIL" if bad else "PASS",
                                {"rest_diff_days": rd, "travel_miles_diff": td}, "no extreme deficit",
                                "Rest diff / travel diff within modelled tolerance." if not bad
                                else "Extreme rest/travel deficit vs opponent."))

    spread, oi = ctx.get("spread_dollars"), ctx.get("open_interest")
    if spread is None and oi is None:
        gates.append(GateResult("G09", "LIQUIDITY", "NA", None, f"spread<={risk.max_spread_dollars}",
                                "No market liquidity data supplied (offline/synthetic context)."))
    elif spread is None or oi is None:
        gates.append(GateResult("G09", "LIQUIDITY", "FAIL", {"spread": spread, "open_interest": oi},
                                f"spread<={risk.max_spread_dollars} & OI>0",
                                "Both spread and open interest are required for a liquidity pass."))
    else:
        ok = spread <= risk.max_spread_dollars and oi > 0
        gates.append(GateResult("G09", "LIQUIDITY", "PASS" if ok else "FAIL",
                                {"spread": spread, "open_interest": oi},
                                f"spread<={risk.max_spread_dollars} & OI>0",
                                "Spread/OI acceptable for exit." if ok else "Spread too wide or no open interest."))

    demo_ok = ctx.get("demo_only_confirmed", False)
    dup = ctx.get("duplicate_client_order_id", False)
    daily_ok = (ctx.get("daily_risk_units_after") is not None
                and ctx["daily_risk_units_after"] <= risk.max_daily_risk_units)
    ok10 = bool(demo_ok) and not dup and daily_ok
    gates.append(GateResult("G10", "RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES", "PASS" if ok10 else "FAIL",
                            {"demo_only": demo_ok, "duplicate": dup,
                             "daily_risk_units_after": ctx.get("daily_risk_units_after")},
                            f"demo_only & !duplicate & daily<={risk.max_daily_risk_units}u",
                            "Demo-only confirmed; no duplicate client_order_id; daily risk within cap."
                            if ok10 else
                            "BLOCKED: non-demo risk, duplicate order id, or daily risk cap exceeded."))

    applicable = [g for g in gates if g.status != "NA"]
    passed = [g for g in applicable if g.passed]
    frac = (len(passed) / len(applicable)) if applicable else 0.0
    # NA is not a pass and cannot be omitted to improve the ratio. An
    # executable decision requires all ten gates to have been evaluated and
    # the exact legacy-context canonical roster (not merely ten row labels).
    canonical_keys = [g.gate_key for g in gates]
    canonical_profile_ok = (len(canonical_keys) == 10
                            and len(set(canonical_keys)) == 10
                            and set(canonical_keys) == set(CONTEXT_PROFILE_GATES))
    complete = len(applicable) == 10 and len(gates) == 10 and canonical_profile_ok
    threshold_ok = complete and frac >= risk.gate_pass_threshold
    by_id = {g.gate_id: g for g in gates}
    hard_block = any(g.gate_id == "G10" and not g.passed for g in gates)
    hard_block_provenance = any(g.gate_id == "G02" and not g.passed for g in gates)
    hard_ok = (by_id.get("G02") is not None and by_id["G02"].passed
               and by_id.get("G10") is not None and by_id["G10"].passed)
    serialized = [asdict_safe(g) for g in gates]
    return {
        "gates": serialized,
        # This is the legacy context profile.  Its weighted roster is explicit
        # so a caller never has to infer which checks affect the decision.
        "profile": "legacy_context",
        "weighted_gate_keys": list(CONTEXT_PROFILE_GATES),
        "canonical_gate_keys": [g["gate_key"] for g in serialized],
        "canonical_profile_ok": canonical_profile_ok,
        "applicable_gates": len(applicable),
        "passed_gates": len(passed),
        "pass_fraction": round(frac, 4),
        "threshold": risk.gate_pass_threshold,
        "threshold_met": threshold_ok,
        "complete_gate_set": complete,
        "hard_ok": hard_ok,
        "hard_block_g10": hard_block,
        "hard_block_provenance": hard_block_provenance,
        "decision": "TRADE" if (threshold_ok and hard_ok) else "NO_TRADE",
        "reasoning_summary": [
            f"{g.gate_id} {g.name}: {g.status} — {g.reasoning}" for g in gates],
    }


def asdict_safe(g: GateResult) -> dict:
    return {"gate_id": g.gate_id, "name": g.name, "gate_name": g.name,
            "gate_key": g.gate_key, "status": g.status,
            "passed": g.passed, "value": g.value, "threshold": g.threshold,
            "reasoning": g.reasoning}


def fee_estimate(price: float, contracts: float, fee_rate: float = 0.07) -> float:
    """Kalshi trading-fee approximation: rate * C * P * (1-P) dollars.

    Kalshi's published schedule is ``ceil(0.07 * contracts * price * (1-price))``
    rounded up to whole cents (trade fees). We use the un-rounded value here
    and flag it as APPROXIMATE in every report — verify against the live
    fee schedule before treating EV pennies as exact.
    """
    if price <= 0 or price >= 1 or contracts <= 0:
        return 0.0
    return fee_rate * contracts * price * (1 - price)
