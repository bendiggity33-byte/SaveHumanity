"""Expected value + the standardized 1-unit confidence staking ladder.

Kalshi contracts pay $1. Per-contract EV at model probability p and price c
(after an assumed fee on c*(1-c)):

    EV = p*(1-c) - (1-p)*c - fee_rate * c*(1-c)      [== p - c - fee_term]

Staking: 1 unit = unit_fraction (default 1%) of bankroll. Units per trade:

    edge_pct = (p_final - price) / price
    units    = clamp(1 + floor(edge_pct * 20) - floor(disagreement * 10), 0, max_units)

so stronger edges stake more and estimator disagreement automatically
de-stakes the trade. Fractional Kelly is computed as a cross-check and
logged, but the ladder is the governing rule (pre-registered per strategy).
"""
from __future__ import annotations

import math


def ev_per_contract(p: float, price_usd: float, fee_rate: float = 0.07) -> float:
    return p - price_usd - fee_rate * price_usd * (1 - price_usd)


def kelly_fraction(p: float, price_usd: float) -> float:
    if price_usd <= 0 or price_usd >= 1:
        return 0.0
    b = (1.0 - price_usd) / price_usd  # net odds
    return max(0.0, (b * p - (1 - p)) / b)


def units_for_trade(*, p_final: float, price_usd: float, disagreement: float,
                    max_units: int = 5, min_edge_pct: float = 0.0) -> dict:
    if price_usd <= 0:
        return {"units": 0, "reason": "non-positive price"}
    edge_pct = (p_final - price_usd) / price_usd
    if edge_pct <= min_edge_pct:
        return {"units": 0, "reason": f"edge_pct {edge_pct:.3f} <= minimum {min_edge_pct}"}
    raw = 1 + int(math.floor(edge_pct * 20)) - int(math.floor(disagreement * 10))
    units = max(0, min(max_units, raw))
    return {"units": units, "edge_pct": edge_pct,
            "reason": (f"1 + floor({edge_pct:.3f}*20) - floor({disagreement:.3f}*10) "
                       f"= {raw}, clamped [0,{max_units}]")}


def contracts_for_units(units: int, unit_usd: float, price_usd: float) -> int:
    if units <= 0 or price_usd <= 0:
        return 0
    return int(math.floor(units * unit_usd / price_usd))


def client_order_id(strategy_id: str, signal_key: str) -> str:
    """Deterministic idempotency key: the same signal can never double-order."""
    import hashlib
    return "sh-" + hashlib.sha256(f"{strategy_id}|{signal_key}".encode()).hexdigest()[:24]
