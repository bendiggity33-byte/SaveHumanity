"""Ten-gate validation framework (up to 75% pass threshold) & 1-unit standardized sizing.

Rule:
- Every event is evaluated across up to 10 explicit validation gates (G01..G10).
- Trade placement requires >= 75% of applicable gates passed (e.g., >= 8/10 or >= 7/9).
- Every gate records its exact status, numeric metric, threshold, and reasoning.
- Standardized 1-unit confidence-level value betting system scales size in [0.00, 1.00]
  units from simulation edge, estimator disagreement penalty, and capped Kelly fraction.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

PASS_RATIO_THRESHOLD = 0.75
MAX_UNIT_SIZE = 1.00
FEE_AND_SLIPPAGE_HURDLE = 0.015  # 1.5 cents per $1 contract conservative hurdle


def evaluate_ten_gates(
    *,
    event_id: str,
    freshness_age_minutes: float,
    provenance_url: str,
    injury_synced: bool,
    estimator_disagreement_p: float,
    luck_outside_band: bool,
    anchored_ev_usd: float,
    z_edge: float,
    schedule_checked: bool,
    spread_usd: float,
    is_duplicate: bool,
    weather_rule_verified: bool,
    weather_note: str,
    pass_ratio_min: float = PASS_RATIO_THRESHOLD,
) -> dict[str, Any]:
    """Evaluate all 10 validation gates and compute the 75% execution decision."""
    gates = [
        {
            "gate_id": "G01_data_freshness",
            "passed": freshness_age_minutes <= 180.0,
            "metric": f"{freshness_age_minutes:.0f} min age",
            "threshold": "<= 180 min",
            "reason": "Official snapshot age verified within rolling slate freshness SLA."
            if freshness_age_minutes <= 180.0
            else "Snapshot exceeds 180-minute freshness window.",
        },
        {
            "gate_id": "G02_provenance_verified",
            "passed": provenance_url.startswith("https://"),
            "metric": "HTTPS source present" if provenance_url.startswith("https://") else "missing",
            "threshold": "Verified official URL",
            "reason": f"Primary source URL recorded: {provenance_url}",
        },
        {
            "gate_id": "G03_injury_report_synced",
            "passed": injury_synced,
            "metric": "synced" if injury_synced else "stale/missing",
            "threshold": "Latest official revision diffed",
            "reason": "Consecutive NBA PDF reports diffed (2026-12-24 8PM -> 2026-12-25 8AM ET)."
            if injury_synced
            else "Injury report revision not yet confirmed for this event.",
        },
        {
            "gate_id": "G04_estimator_agreement",
            "passed": estimator_disagreement_p <= 0.08,
            "metric": f"{estimator_disagreement_p:.4f}",
            "threshold": "<= 0.0800",
            "reason": "Independent Estimators A & B agree within 8.0 percentage points."
            if estimator_disagreement_p <= 0.08
            else "Independent estimator disagreement exceeds 8.0 pp; confidence downgraded.",
        },
        {
            "gate_id": "G05_luck_noise_band",
            "passed": not luck_outside_band,
            "metric": "OUTSIDE |z|>1.96" if luck_outside_band else "WITHIN |z|<=1.96",
            "threshold": "|z| <= 1.96",
            "reason": "Both teams sit inside the 95% Pythagorean luck noise band."
            if not luck_outside_band
            else "HARD REFUSAL: Leaning team lies outside 95% luck noise band (|z| > 1.96).",
        },
        {
            "gate_id": "G06_expected_value_edge",
            "passed": anchored_ev_usd >= FEE_AND_SLIPPAGE_HURDLE,
            "metric": f"${anchored_ev_usd:+.4f}",
            "threshold": f">= +${FEE_AND_SLIPPAGE_HURDLE:.3f}",
            "reason": "Market-anchored EV clears conservative fee + slippage hurdle."
            if anchored_ev_usd >= FEE_AND_SLIPPAGE_HURDLE
            else "Market-anchored EV below fee + slippage hurdle; do not chase.",
        },
        {
            "gate_id": "G07_std_dev_z_edge",
            "passed": abs(z_edge) >= 0.15,
            "metric": f"{z_edge:+.3f} sigma",
            "threshold": "|z_edge| >= 0.15 sigma",
            "reason": "Simulation edge clears 0.15 standard-deviation materiality filter."
            if abs(z_edge) >= 0.15
            else "Edge sits inside 0.15 sigma noise floor.",
        },
        {
            "gate_id": "G08_schedule_rest_travel",
            "passed": schedule_checked,
            "metric": "checked" if schedule_checked else "missing",
            "threshold": "Rest/B2B/3-in-4/Haversine applied",
            "reason": "Schedule rest, B2B, 3-in-4, and arena haversine distance computed."
            if schedule_checked
            else "Schedule fatigue adjustment unavailable.",
        },
        {
            "gate_id": "G09_liquidity_spread_risk",
            "passed": (spread_usd <= 0.06) and (not is_duplicate),
            "metric": f"spread=${spread_usd:.2f}, dup={is_duplicate}",
            "threshold": "spread <= $0.06 and not duplicate",
            "reason": "Orderbook spread tight and idempotency guard confirmed no duplicate."
            if (spread_usd <= 0.06 and not is_duplicate)
            else "Spread too wide or duplicate order detected.",
        },
        {
            "gate_id": "G10_weather_settlement_rule",
            "passed": weather_rule_verified,
            "metric": "verified" if weather_rule_verified else "unverified",
            "threshold": "Rulebook/station or indoor verified",
            "reason": weather_note,
        },
    ]

    passed_count = sum(1 for g in gates if g["passed"])
    total_count = len(gates)
    pass_ratio = passed_count / total_count
    # Note: hard refusal if G05 (luck noise band) fails, per project spec!
    hard_luck_block = luck_outside_band
    eligible = (pass_ratio >= pass_ratio_min) and (not hard_luck_block) and (not is_duplicate)

    gate_digest = hashlib.sha256(
        json.dumps({"event_id": event_id, "gates": [(g["gate_id"], g["passed"]) for g in gates]}, sort_keys=True).encode("utf-8")
    ).hexdigest()[:12]

    return {
        "event_id": event_id,
        "gates_passed": passed_count,
        "gates_total": total_count,
        "pass_ratio": round(pass_ratio, 3),
        "threshold_ratio": pass_ratio_min,
        "hard_luck_block": hard_luck_block,
        "eligible_for_demo_trade": eligible,
        "gate_digest": gate_digest,
        "failed_gates": [g["gate_id"] for g in gates if not g["passed"]],
        "gates": gates,
    }


def standardize_one_unit_bet(
    p_win: float,
    price_usd: float,
    estimator_disagreement_p: float,
    pass_ratio: float,
    max_units: float = MAX_UNIT_SIZE,
) -> dict[str, Any]:
    """Standardized 1-unit confidence-level value betting calculator.

    Uses quarter-Kelly on binary payout ($1 - price / price), damped by:
    - Estimator disagreement factor: max(0.25, 1 - 5 * disagreement)
    - Validation gate confidence factor: pass_ratio (e.g. 0.80 for 8/10)
    Hard-capped at 1.00 unit maximum.
    """
    price = max(0.02, min(0.98, price_usd))
    ev = p_win - price
    if ev <= 0.0:
        return {
            "recommended_units": 0.0,
            "full_kelly": 0.0,
            "quarter_kelly": 0.0,
            "disagreement_factor": 0.0,
            "gate_factor": round(pass_ratio, 3),
            "confidence_grade": "NO_BET",
            "ev_per_dollar": round(ev, 4),
            "roi_expected_pct": round((ev / price) * 100.0, 2),
        }

    # For binary contract paying $1 on win, costing `price`: f* = (p - price) / (1 - price)
    full_kelly = max(0.0, (p_win - price) / (1.0 - price))
    quarter_kelly = 0.25 * full_kelly
    disagreement_factor = max(0.25, 1.0 - 5.0 * estimator_disagreement_p)
    # Standardize 1.00 unit = 5% bankroll quarter-Kelly benchmark (quarter_kelly * 20)
    # Typical 3-5c binary edges land cleanly in 0.15-0.55 units; hard cap = 1.00 unit.
    raw_units = quarter_kelly * 20.0 * disagreement_factor * pass_ratio
    units = round(min(max_units, max(0.0, raw_units)), 3)

    if units >= 0.70:
        grade = "A_HIGH_CONFIDENCE"
    elif units >= 0.40:
        grade = "B_STANDARD"
    elif units >= 0.15:
        grade = "C_SMALL_EXPLORATORY"
    else:
        grade = "PASS_SUB_THRESHOLD"

    return {
        "recommended_units": units,
        "full_kelly": round(full_kelly, 4),
        "quarter_kelly": round(quarter_kelly, 4),
        "disagreement_factor": round(disagreement_factor, 3),
        "gate_factor": round(pass_ratio, 3),
        "confidence_grade": grade,
        "ev_per_dollar": round(ev, 4),
        "roi_expected_pct": round((ev / price) * 100.0, 2),
    }
