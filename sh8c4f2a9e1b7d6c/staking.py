# SH-UID:unique_id('sh8c4f2a9e1b7d6c/staking.py')
"""Standardised 1-unit confidence-level betting system (simulation-informed).

Every bet is expressed in UNITS where 1.0 unit = StakingConfig.unit_dollars
of DEMO funds. Confidence (estimator agreement, edge size, gate fraction)
maps to 0.5 / 1.0 / 1.5 / 2.0 units. Full Kelly is reported for
comparison but the unit cap binds — this keeps bet sizing comparable
across events, leagues, and the Kalshi category universe.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .config import StakingConfig


@dataclass
class StakeDecision:
    units: float
    dollars: float          # demo dollars at risk = units * unit_dollars
    contracts: int          # Kalshi contracts at the quoted price
    kelly_fraction: float   # uncapped full-Kelly for reporting
    confidence: float       # 0..1 composite
    tier: str


def kelly_fraction(p: float, price: float) -> float:
    """Full Kelly for a binary contract bought at `price` (decimal odds 1/price)."""
    if price <= 0 or price >= 1:
        return 0.0
    b = (1 - price) / price
    q = 1 - p
    return max(0.0, (b * p - q) / b)


def confidence_score(edge: float, disagreement: float, gate_fraction: float) -> float:
    edge_term = min(max(edge / 0.20, 0.0), 1.0) * 0.45
    agree_term = max(0.0, 1.0 - disagreement / 0.25) * 0.35
    gate_term = gate_fraction * 0.20
    return min(max(edge_term + agree_term + gate_term, 0.0), 1.0)


def tier_for(confidence: float) -> tuple[float, str]:
    if confidence >= 0.75:
        return 2.0, "A (highest measured confidence)"
    if confidence >= 0.60:
        return 1.5, "B"
    if confidence >= 0.45:
        return 1.0, "C (standard 1 unit)"
    return 0.5, "D (half unit — minimum standard size)"


def size_bet(p: float, price: float, edge: float, disagreement: float,
             gate_fraction: float, cfg: StakingConfig) -> StakeDecision:
    conf = confidence_score(edge, disagreement, gate_fraction)
    units, tier = tier_for(conf)
    units = min(max(units, cfg.min_units), cfg.max_units)
    dollars = units * cfg.unit_dollars
    contracts = max(1, int(dollars / price)) if price > 0 else 0
    return StakeDecision(units, dollars, contracts, kelly_fraction(p, price), conf, tier)


def expected_value_per_unit(p: float, price: float, units: float,
                            unit_dollars: float) -> float:
    """EV in demo dollars: units*unit_dollars staked at `price`."""
    contracts = max(1, int(units * unit_dollars / price)) if price > 0 else 0
    cost = contracts * price
    payout = contracts * 1.0
    return p * payout - cost
