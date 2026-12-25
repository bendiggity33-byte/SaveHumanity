"""sizing — standardized 1-unit confidence value betting.

Definition (preregistered):
  1 unit  = limits.unit_dollars of demo capital at baseline conditions
            (confidence 0.60, edge 5c), i.e. a value bet sized to the signal,
            not to the bankroll.
  units   = clamp( confidence_scale * edge_scale * calibration_slope,
                   min_units, max_units )
    confidence_scale = (p_model - 0.50) / 0.10        (1.0 at p=0.60)
    edge_scale       = edge_c / 5.0                    (1.0 at 5c edge)
    calibration_slope= per-event-type slope measured from the OOS backtest
                       (starts at 1.0; updated only by the self-improvement
                       loop with recorded evidence)
  contracts = floor(unit_dollars * units / price_dollars), capped by
              limits.max_contracts_per_trade and the daily loss limit.

Only positive-EV, gate-passing signals are ever sized — everything else is 0
units and recorded with its reasoning. 1-unit standardization makes ROI
comparable across event types (per the "standardize bets to a 1 unit
confidence level value betting system" requirement).
"""
from __future__ import annotations

from typing import Any, Dict, Optional

DEFAULT_LIMITS = {
    "unit_dollars": 25.0,          # demo dollars per 1 unit
    "min_units": 0.25,
    "max_units": 2.0,
    "max_contracts_per_trade": 200,
    "max_open_positions": 25,
    "daily_loss_limit_dollars": 150.0,
    "max_price_c": 95,
    "min_price_c": 5,
    "min_edge_c": 3.0,
    "min_gate_pass_ratio": 0.75,
}

CALIBRATION_SLOPES: Dict[str, float] = {"default": 1.0}


def set_calibration_slopes(slopes: Dict[str, float]) -> None:
    CALIBRATION_SLOPES.clear()
    CALIBRATION_SLOPES.update({"default": 1.0})
    CALIBRATION_SLOPES.update(slopes)


def size_position(p_model: float, price_c: int, event_type: str,
                  limits: Optional[Dict[str, Any]] = None,
                  calibration: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    lim = {**DEFAULT_LIMITS, **(limits or {})}
    cal = calibration or CALIBRATION_SLOPES
    slope = float(cal.get(event_type, cal.get("default", 1.0)))
    price_d = price_c / 100.0
    edge_c = (p_model - price_d) * 100.0
    if price_c < lim["min_price_c"] or price_c > lim["max_price_c"]:
        return {"units": 0.0, "contracts": 0, "reason":
                f"price {price_c}c outside tradeable band "
                f"[{lim['min_price_c']},{lim['max_price_c']}]", "edge_c": round(edge_c, 1)}
    if edge_c < float(lim["min_edge_c"]):
        return {"units": 0.0, "contracts": 0,
                "reason": f"edge {edge_c:.1f}c below min {lim['min_edge_c']}c",
                "edge_c": round(edge_c, 1)}
    conf_scale = (p_model - 0.50) / 0.10
    edge_scale = edge_c / 5.0
    raw = conf_scale * edge_scale * slope
    units = max(float(lim["min_units"]), min(float(lim["max_units"]), raw))
    notional = float(lim["unit_dollars"]) * units
    contracts = int(notional / price_d)
    contracts = min(contracts, int(lim["max_contracts_per_trade"]))
    if contracts < 1:
        return {"units": 0.0, "contracts": 0, "reason": "rounded to zero contracts",
                "edge_c": round(edge_c, 1)}
    return {
        "units": round(units, 3), "contracts": contracts,
        "unit_dollars": float(lim["unit_dollars"]),
        "notional_dollars": round(contracts * price_d, 2),
        "calibration_slope": slope,
        "confidence_scale": round(conf_scale, 3), "edge_scale": round(edge_scale, 3),
        "raw_units": round(raw, 3), "edge_c": round(edge_c, 1),
        "reason": (f"1-unit value bet: conf scale {conf_scale:.2f} x edge scale "
                   f"{edge_scale:.2f} x slope {slope:.2f} -> {units:.2f} units "
                   f"(${notional:.0f} notional at {price_c}c)"),
    }


def risk_check(portfolio_state: Dict[str, Any], ticker: str, contracts: int,
               notional_dollars: float, limits: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Risk limits + duplicate-order protection (one open position per market)."""
    lim = {**DEFAULT_LIMITS, **(limits or {})}
    violations = []
    open_positions = portfolio_state.get("open_positions", {})
    if ticker in open_positions:
        violations.append(f"duplicate: open position exists in {ticker}")
    if len(open_positions) >= int(lim["max_open_positions"]):
        violations.append(f"max open positions {lim['max_open_positions']} reached")
    daily_pnl = float(portfolio_state.get("daily_pnl_dollars", 0.0))
    if daily_pnl <= -abs(float(lim["daily_loss_limit_dollars"])):
        violations.append(f"daily loss limit {lim['daily_loss_limit_dollars']} hit "
                          f"(PnL {daily_pnl:.2f})")
    exposure = float(portfolio_state.get("open_exposure_dollars", 0.0)) + notional_dollars
    if exposure > 0.5 * float(portfolio_state.get("balance_dollars", 1e9)):
        violations.append("open exposure would exceed 50% of balance")
    return {"within_limits": not violations, "violations": violations,
            "open_positions": len(open_positions), "daily_pnl_dollars": round(daily_pnl, 2),
            "exposure_after_dollars": round(exposure, 2)}
