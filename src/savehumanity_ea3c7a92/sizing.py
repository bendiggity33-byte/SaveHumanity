"""Standardized 1-unit betting.

Default mode `standardized_1unit`: EVERY accepted trade stakes exactly 1 unit
(UNIT_USD dollars of risk/premium as configured), regardless of edge size, so
ROI/confidence comparisons are apples-to-apples. Contracts = floor(unit/price).

Optional `capped_kelly_1unit_max`: fractional Kelly capped at 1 unit, floored
at 0.25 unit when gates pass. OFF by default; enabling it is a logged strategy
change (see docs/12).
"""
from __future__ import annotations
import math
from .config import UNIT_USD, SIZING_MODE

def contracts_for_unit(unit_usd: float, price: float) -> int:
    if price <= 0 or price >= 1: return 0
    return max(0, int(unit_usd / price))

def size_trade(model_p: float, market_p: float, unit_usd: float = UNIT_USD,
               mode: str = SIZING_MODE, bankroll_usd: float | None = None) -> dict:
    if mode == "standardized_1unit":
        units = 1.0
        return {"units": units, "unit_usd": unit_usd, "stake_usd": round(units*unit_usd,2),
                "contracts": contracts_for_unit(unit_usd, market_p), "mode": mode,
                "reasoning": "Standardized 1-unit stake for every gated trade (comparable ROI)."}
    # capped fractional Kelly, max 1 unit
    if market_p <= 0 or market_p >= 1 or model_p <= market_p:
        units = 0.25
    else:
        b = (1-market_p)/market_p
        kelly = (b*model_p - (1-model_p)) / b
        units = min(1.0, max(0.25, 0.25*kelly*4))  # quarter-Kelly scaled, capped
        units = round(units, 2)
    return {"units": units, "unit_usd": unit_usd, "stake_usd": round(units*unit_usd,2),
            "contracts": contracts_for_unit(units*unit_usd, market_p), "mode": mode,
            "reasoning": "Capped fractional-Kelly confidence sizing (max 1 unit)."}
