"""Standardised 1-unit confidence staking.

System (per user spec): every bet is sized in UNITS where
    1 unit = Config.unit_fraction x bankroll   (default 1% of demo bankroll)

The confidence multiplier (0.5 / 1.0 / 1.5 / 2.0) is a deterministic
function of the simulation result for that event:
    * gate pass fraction (stronger evidence -> more units)
    * estimator disagreement (headline confidence signal)
    * edge size after costs (EV per $1)
and is additionally capped by a fraction of full Kelly so a large edge
can never produce an absurd size. Multiplier is also capped by
Config.max_units_per_event. Contracts = floor(unit_dollars * multiplier / price).

Kalshi fees: modelled as fee = 0.07 * n_contracts * p * (1-p) USD
(CONFIG ASSUMPTION approximating Kalshi's published fee schedule; the
ledger records realised fees from demo fills so this can be recalibrated
against evidence — see LIMITATIONS). EV is computed net of this fee plus
a slippage buffer of half the quoted spread.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .config import Config
from .stats_math import clamp


@dataclass
class SizedOrder:
    units: float
    confidence_multiplier: float
    stake_usd: float
    price: float
    contracts: int
    est_fee_usd: float
    ev_per_dollar: float
    ev_usd: float
    kelly_fraction: float
    sizing_reason: str


def kalshi_fee_usd(n_contracts: int, price: float) -> float:
    """Modelled taker fee in USD (assumption, see module docstring)."""
    return 0.07 * n_contracts * price * (1.0 - price)


def kelly_fraction(prob_model: float, price: float) -> float:
    """Full-Kelly fraction of bankroll for a binary contract bought at price."""
    p = clamp(prob_model, 1e-9, 1 - 1e-9)
    b = (1.0 - price) / price if price > 0 else 0.0
    if b <= 0:
        return 0.0
    return max(0.0, (b * p - (1 - p)) / b)


def confidence_multiplier(*, pass_fraction: float, disagreement: float,
                          ev_per_dollar: float, prob_model: float, price: float) -> tuple[float, dict]:
    """Deterministic 1-unit confidence ladder. Returns (multiplier, audit)."""
    score = 0
    if pass_fraction >= 0.90:
        score += 2
    elif pass_fraction >= 0.80:
        score += 1
    if disagreement <= 0.04:
        score += 2
    elif disagreement <= 0.08:
        score += 1
    if ev_per_dollar >= 0.15:
        score += 2
    elif ev_per_dollar >= 0.07:
        score += 1
    ladder = {0: 0.5, 1: 0.5, 2: 1.0, 3: 1.0, 4: 1.5, 5: 2.0, 6: 2.0}
    mult = ladder.get(score, 0.5)
    kf = kelly_fraction(prob_model, price)
    audit = {"confidence_score": score, "ladder_multiplier": mult,
             "full_kelly_fraction": round(kf, 6)}
    return mult, audit


def size_order(*, prob_model: float, price: float, pass_fraction: float,
               disagreement: float, spread: float, cfg: Config) -> SizedOrder:
    """Size a 1-contract-side bet. Price is the executable ask for our side."""
    if not 0.0 < price < 1.0:
        raise ValueError("price must be in (0,1)")
    # EV per $1 gross of fees, then net of modelled fee + half-spread slippage
    gross_ev = prob_model * (1.0 - price) / price - (1 - prob_model)
    # per-contract fee as fraction of stake: fee_contract / price
    fee_per_dollar = 0.07 * (1.0 - price)  # 0.07*C*p*(1-p) / (C*p)
    slip_per_dollar = (max(spread, 0.0) / 2.0) / price
    ev_per_dollar = gross_ev - fee_per_dollar - slip_per_dollar

    mult, audit = confidence_multiplier(
        pass_fraction=pass_fraction, disagreement=disagreement,
        ev_per_dollar=ev_per_dollar, prob_model=prob_model, price=price)
    mult = min(mult, cfg.max_units_per_event)
    # Kelly cap: never stake more than 25% of full Kelly (fraction of bankroll)
    # expressed in units: kelly_units = 0.25*kf / cfg.unit_fraction
    kelly_cap_units = 0.25 * audit["full_kelly_fraction"] / cfg.unit_fraction if cfg.unit_fraction else mult
    mult = min(mult, max(kelly_cap_units, 0.0)) if kelly_cap_units > 0 else mult

    stake = cfg.unit_usd * mult
    contracts = int(math.floor(stake / price)) if price > 0 else 0
    if contracts <= 0:
        reason = (f"Computed stake ${stake:.2f} buys 0 contracts at ${price:.4f}; "
                  "no order (raise bankroll/unit or pass).")
        return SizedOrder(units=mult, confidence_multiplier=mult, stake_usd=stake, price=price,
                          contracts=0, est_fee_usd=0.0, ev_per_dollar=ev_per_dollar,
                          ev_usd=0.0, kelly_fraction=audit["full_kelly_fraction"],
                          sizing_reason=reason)
    fee = kalshi_fee_usd(contracts, price)
    ev_usd = contracts * (prob_model * (1 - price) - (1 - prob_model) * price) - fee \
        - contracts * max(spread, 0.0) / 2.0
    reason = (
        f"1 unit = ${cfg.unit_usd:.2f} ({cfg.unit_fraction:.0%} of ${cfg.bankroll_usd:,.0f} demo bankroll). "
        f"Confidence score {audit['confidence_score']}/6 -> {audit['ladder_multiplier']}x ladder, "
        f"Kelly cap {kelly_cap_units:.3f} units -> final {mult:.3f} units = ${stake:.2f} "
        f"-> {contracts} contracts @ ${price:.4f} (modelled fee ${fee:.4f}). "
        f"EV/$1 net of modelled fee+slippage = {ev_per_dollar:.4f}."
    )
    return SizedOrder(units=mult, confidence_multiplier=mult, stake_usd=stake, price=price,
                      contracts=contracts, est_fee_usd=fee, ev_per_dollar=ev_per_dollar,
                      ev_usd=ev_usd, kelly_fraction=audit["full_kelly_fraction"],
                      sizing_reason=reason)
