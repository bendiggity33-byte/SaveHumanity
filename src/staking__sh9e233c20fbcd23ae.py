"""1-unit confidence staking system (standardized across all event types).

UID: staking__sh9e233c20fbcd23ae
Policy (preregistered, see docs): 1 UNIT = UNIT_USD demo dollars.
Stake size in units scales with edge, gate pass-rate and estimator agreement,
is capped at 1.00 unit, floored at 0, and uses quarter-Kelly as an upper guide.
No bet may exceed 1 unit regardless of confidence. Contracts are floored so
actual cost never exceeds the unit budget.
"""
from __future__ import annotations
import math

UNIT_USD = 20.0          # demo dollars per 1.00 unit (configurable, preregistered per strategy)
MAX_UNITS = 1.0
MIN_EDGE = 0.03          # net EV per $1 staked after fees, minimum to consider

def kalshi_fee_per_contract(price, contracts=1, fee_rate=0.07):
    """Approximate Kalshi taker fee (cents, rounded up per order):
    fee = ceil(0.07 * contracts * price * (1-price)) cents. VERIFY current
    schedule at https://kalshi.com/docs/kalshi-fee-schedule.pdf before live use."""
    raw_cents = fee_rate * contracts * price * (1 - price)
    return math.ceil(raw_cents) / 100.0 if contracts > 0 else 0.0

def expected_value(p_model, price):
    """EV per $1 of premium (1 contract costs `price`, pays $1)."""
    return p_model - price

def kelly_fraction(p_model, price):
    """Full Kelly fraction of bankroll for a binary contract bought at `price`."""
    if price <= 0 or price >= 1: return 0.0
    b = (1 - price) / price
    q = 1 - p_model
    f = (b * p_model - q) / b
    return max(0.0, f)

def confidence_units(p_model, price, gate_pass_rate, disagreement, bankroll_usd, unit_usd=UNIT_USD):
    """Return dict with units (<=1.0), contracts, dollar stake, reasoning components."""
    ev = expected_value(p_model, price)
    kelly = kelly_fraction(p_model, price)
    # quarter-Kelly in dollars, converted to units; also scale down by disagreement
    kelly_units = (0.25 * kelly * bankroll_usd) / unit_usd if unit_usd else 0.0
    agree_factor = max(0.0, 1.0 - disagreement)          # disagreement 0 ->1, 1->0
    gate_factor = gate_pass_rate                           # 0.75 floor by gates, 1.0 max
    raw = kelly_units * (0.5 + 0.5 * agree_factor) * gate_factor
    units = min(MAX_UNITS, max(0.0, raw))
    budget = units * unit_usd
    if price <= 0:
        contracts = 0
    else:
        contracts = int(budget // price) if budget >= price else 0
        # never exceed unit budget after approx fee
        while contracts > 0 and contracts * price + kalshi_fee_per_contract(price, contracts) > budget + 1e-9:
            contracts -= 1
    cost = contracts * price + (kalshi_fee_per_contract(price, contracts) if contracts else 0.0)
    return {
        "units": round(units, 4), "budget_usd": round(budget, 2),
        "contracts": contracts, "est_cost_usd": round(cost, 2),
        "ev_per_contract": round(ev, 4), "kelly_fraction": round(kelly, 4),
        "quarter_kelly_units": round(kelly_units, 4),
        "agree_factor": round(agree_factor, 4), "gate_factor": round(gate_factor, 4),
        "unit_usd": unit_usd, "max_units": MAX_UNITS,
        "reasoning": (f"EV/contract={ev:+.3f}; quarter-Kelly={kelly_units:.3f} units; "
                      f"x agreement factor {0.5+0.5*agree_factor:.2f} x gate factor {gate_factor:.2f}; "
                      f"capped at {MAX_UNITS} unit; contracts floored to fit {budget:.2f} USD budget."),
    }
