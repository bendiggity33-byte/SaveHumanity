"""1-unit confidence-level value betting system.

Every bet is standardized to at most 1 unit, where 1 unit = 1% of
bankroll by default. The fraction of a unit is set by simulation
confidence (estimator disagreement + expected value), capped by a
fractional Kelly bound. Measured risk-reward is reported per trade.
"""
from __future__ import annotations

from h3ddd1ed648b__config import (
    KELLY_CAP,
    MAX_UNITS_PER_EVENT,
    UNIT_FRACTION_OF_BANKROLL,
)


def kelly_fraction(p: float, odds_decimal: float) -> float:
    """Full Kelly fraction for a binary bet at decimal odds."""
    b = odds_decimal - 1.0
    if b <= 0:
        return 0.0
    return max(0.0, (p * b - (1.0 - p)) / b)


def confidence_units(disagreement: float, expected_value: float) -> float:
    """Map simulation confidence to a fraction of 1 unit.

    disagreement <= 0.03 and EV >= 0.05  -> 1.00 unit (High)
    disagreement <= 0.08 and EV >= 0.02  -> 0.50 unit (Medium)
    otherwise                            -> 0.25 unit (Low)
    """
    if disagreement <= 0.03 and expected_value >= 0.05:
        return 1.0
    if disagreement <= 0.08 and expected_value >= 0.02:
        return 0.5
    return 0.25


def size_position(
    *,
    bankroll: float,
    model_prob: float,
    market_price: float,
    disagreement: float,
    expected_value: float,
) -> dict:
    """Size one position in the 1-unit system.

    market_price is the contract price in dollars (0-1). Decimal odds
    for a $1 payout are 1/market_price.
    """
    odds = 1.0 / market_price if market_price > 0 else 1.0
    kelly = kelly_fraction(model_prob, odds)
    kelly_capped = min(kelly, KELLY_CAP)
    conf_units = confidence_units(disagreement, expected_value)
    units = min(conf_units, MAX_UNITS_PER_EVENT)
    unit_size = bankroll * UNIT_FRACTION_OF_BANKROLL
    stake = unit_size * units
    # Kelly bound: never exceed the capped Kelly fraction of bankroll.
    stake = min(stake, bankroll * kelly_capped) if kelly_capped > 0 else stake
    contracts = max(1, int(stake / max(market_price, 0.01)))
    cost = contracts * market_price
    payout = contracts * 1.0
    profit_if_win = payout - cost
    loss_if_lose = cost
    reward_risk = (profit_if_win / loss_if_lose) if loss_if_lose > 0 else 0.0
    return {
        "bankroll": bankroll,
        "unit_size": unit_size,
        "units": units,
        "confidence": "High" if units == 1.0 else ("Medium" if units == 0.5 else "Low"),
        "kelly_fraction": kelly,
        "kelly_capped": kelly_capped,
        "stake_usd": round(cost, 2),
        "contracts": contracts,
        "market_price": market_price,
        "profit_if_win": round(profit_if_win, 2),
        "loss_if_lose": round(loss_if_lose, 2),
        "reward_risk": round(reward_risk, 2),
        "expected_value_per_unit": round(expected_value, 4),
    }
