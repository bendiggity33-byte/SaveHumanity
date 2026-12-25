"""Standardized 1-unit confidence betting system.

1.00 unit is the standard bet size (= UNIT_USD of entry-price risk). Size is
scaled ONLY by measured signal quality, never by gut feel:

    edge_confidence = clip(0.5 + edge/0.10, 0.5, 1.5)     # edge in prob units
    units = clip(1.0 * edge_confidence * (1 - disagreement), MIN_UNITS, MAX_UNITS)

A quarter-Kelly cross-check is reported beside it; if Kelly suggests <0.25u
the signal is flagged 'thin' for gate review. Contracts are floored so the
dollar risk at the entry price never exceeds units*UNIT_USD (+1 contract
minimum only when all gates pass, which is itself disclosed in the report).
"""
import hashlib
import math

import core_config_sh2f3f3f38fcdcc938f as C


def client_order_id(namespace: str, event_ticker: str, side: str, price_usd: float, signal_date: str) -> str:
    """Deterministic idempotency key: same signal can never double-order."""
    raw = f"{namespace}|{event_ticker}|{side}|{price_usd:.2f}|{signal_date}"
    return "sh2-" + hashlib.sha256(raw.encode()).hexdigest()[:24]


def kelly_fraction(p_model: float, price_usd: float) -> float:
    """Full-Kelly fraction of bankroll for a binary contract bought at `price`."""
    if price_usd <= 0 or price_usd >= 1:
        return 0.0
    b = (1.0 - price_usd) / price_usd
    q = 1.0 - p_model
    return max(0.0, (b * p_model - q) / b)


def size_trade(p_model: float, market_price_usd: float, disagreement: float) -> dict:
    edge = p_model - market_price_usd
    edge_factor = min(1.5, max(0.5, 0.5 + edge / 0.10)) if edge > 0 else 0.0
    units = edge_factor * 1.0 * max(0.0, 1.0 - disagreement)
    units = min(C.MAX_UNITS, max(C.MIN_UNITS, units)) if edge > 0 else 0.0
    budget = units * C.UNIT_USD
    contracts = int(math.floor(budget / market_price_usd)) if market_price_usd > 0 else 0
    kelly = kelly_fraction(p_model, market_price_usd)
    return {
        "strategy": "standardized_1unit_confidence_v1",
        "edge_prob_units": round(edge, 4),
        "units": round(units, 4),
        "unit_usd": C.UNIT_USD,
        "budget_usd_at_entry": round(budget, 2),
        "contracts": contracts,
        "actual_risk_usd_at_entry": round(contracts * market_price_usd, 2),
        "kelly_full": round(kelly, 4),
        "kelly_quarter": round(kelly / 4.0, 4),
        "thin_signal": bool(kelly > 0 and kelly / 4.0 * 1000 < C.MIN_UNITS),  # vs $1000 ref bankroll
        "formula": "units=clip(1.0*clip(0.5+edge/0.10,0.5,1.5)*(1-disagreement),0.25,2.0)",
    }
