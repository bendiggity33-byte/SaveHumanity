# file-uid: 6b13d3672141922d (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Standardized 1-unit confidence betting system.

Every bet is expressed in UNITS, never ad-hoc dollars:
  1 unit = UNIT_PCT of demo bankroll (default 1%).
  raw units from capped Kelly: f* = (p*(1-q) - q*p)/(1-q) style binary Kelly
    f = edge / (1 - price) for a binary paying $1 (approx, before fees)
  confidence multiplier tiers the Kelly fraction by estimator agreement,
    sample size and OOS skill, then units are rounded DOWN to 0.25 steps and
  capped at MAX_UNITS (default 3 units). Contracts = floor(units*unit_usd/price).
This standardization is what lets the self-improving loop compare strategies
fairly: identical risk unit, different signals.
"""
from __future__ import annotations

import math

UNIT_PCT_OF_BANKROLL = 0.01
MAX_UNITS = 3.0
UNIT_STEP = 0.25


def kelly_fraction(p_model: float, price: float, fee_per_contract: float = 0.0) -> float:
    """Binary-contract Kelly fraction of bankroll (pays $1, cost=price)."""
    if price <= 0 or price >= 1:
        return 0.0
    b = (1.0 - price - fee_per_contract) / price  # net odds
    if b <= 0:
        return 0.0
    f = (b * p_model - (1 - p_model)) / b
    return max(0.0, f)


def confidence_tier(disagreement: float, sample_size: int, oos_edge: float | None) -> dict:
    """Multipliers in (0,1]; disagreement is the primary confidence signal."""
    if disagreement <= 0.04:
        agree_mult, label = 1.0, "HIGH"
    elif disagreement <= 0.08:
        agree_mult, label = 0.8, "MEDIUM_HIGH"
    elif disagreement <= 0.12:
        agree_mult, label = 0.6, "MEDIUM"
    elif disagreement <= 0.20:
        agree_mult, label = 0.35, "LOW"
    else:
        agree_mult, label = 0.15, "CONTESTED"
    sample_mult = 1.0 if sample_size >= 40 else (0.7 if sample_size >= 20 else 0.45)
    oos_mult = 1.0 if (oos_edge is None or oos_edge >= 0) else 0.4
    return {"tier": label, "agreement_multiplier": agree_mult,
            "sample_multiplier": sample_mult, "oos_multiplier": oos_mult,
            "combined_multiplier": round(agree_mult * sample_mult * oos_mult, 4)}


def size_bet(*, p_model: float, price_usd: float, bankroll_usd: float,
             disagreement: float, sample_size: int, oos_edge: float | None = None,
             unit_pct: float = UNIT_PCT_OF_BANKROLL, max_units: float = MAX_UNITS) -> dict:
    if bankroll_usd <= 0 or price_usd <= 0 or price_usd >= 1 or p_model <= price_usd:
        return {"units": 0.0, "contracts": 0, "unit_usd": round(unit_pct * bankroll_usd, 4),
                "stake_usd": 0.0, "reasoning": "no positive edge / invalid inputs — zero size"}
    unit_usd = unit_pct * bankroll_usd
    f = kelly_fraction(p_model, price_usd)
    tier = confidence_tier(disagreement, sample_size, oos_edge)
    # half-Kelly after confidence scaling, expressed in units
    raw_units = (0.5 * f * bankroll_usd * tier["combined_multiplier"]) / unit_usd if unit_usd else 0.0
    units = min(max_units, math.floor(raw_units / UNIT_STEP) * UNIT_STEP)
    units = max(units, UNIT_STEP if raw_units >= UNIT_STEP else 0.0)
    stake = units * unit_usd
    contracts = int(stake / price_usd) if price_usd > 0 else 0
    # contracts are whole; if rounding to 0 contracts, size is effectively 0
    if contracts == 0:
        units = 0.0
        stake = 0.0
    ev_per_contract = p_model * 1.0 - price_usd
    return {
        "units": round(units, 2), "contracts": contracts,
        "unit_usd": round(unit_usd, 4), "stake_usd": round(stake, 4),
        "kelly_fraction_full": round(f, 4),
        "half_kelly_after_confidence_units_raw": round(raw_units, 3),
        "confidence_tier": tier["tier"], "confidence_multipliers": tier,
        "expected_value_per_contract_usd": round(ev_per_contract, 4),
        "reasoning": (f"1-unit system: unit=${unit_usd:.2f} (1% of bankroll); full Kelly {f:.1%} "
                      f"-> half-Kelly x confidence x{tier['combined_multiplier']} ({tier['tier']}) "
                      f"= {raw_units:.2f} raw units -> capped/rounded {units:.2f} units "
                      f"= {contracts} contracts at ${price_usd:.2f}"),
    }
