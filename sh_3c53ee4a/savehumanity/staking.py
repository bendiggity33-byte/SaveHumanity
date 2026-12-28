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

Size-aware guard (turn-12): quoted penny prices ($0.01-0.03) on the demo
book are placeholder-thin — EV/$1 and full-Kelly explode there (kf -> p as
price -> 0) and implied contract counts reach five figures, which no
shallow book fills. Sizing therefore uses an effective price floored at
SIZING_PRICE_FLOOR for the EV ladder and Kelly cap, and caps contracts
per order at MAX_CONTRACTS_PER_ORDER (stake recomputed on the cap). True
price EV/fee accounting is unchanged and both values are recorded.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .config import Config
from .stats_math import clamp

# CONFIG ASSUMPTIONS (turn-12 size-aware guard): below this price the
# quoted book is too thin to transact modelled size at the quote.
SIZING_PRICE_FLOOR = 0.10
MAX_CONTRACTS_PER_ORDER = 2000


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
    # Size-aware guard audit (turn-12): EV at the floored sizing price and
    # the effective price actually used for the ladder/Kelly cap.
    ev_per_dollar_sizing: float = 0.0
    price_eff_for_sizing: float = 0.0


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
    def _ev_pd(px: float) -> float:
        # EV per $1 gross of fees, then net of modelled fee + half-spread
        # slippage. Fee per $1: 0.07*C*p*(1-p) / (C*p) = 0.07*(1-p).
        gross = prob_model * (1.0 - px) / px - (1 - prob_model)
        return gross - 0.07 * (1.0 - px) - (max(spread, 0.0) / 2.0) / px
    ev_per_dollar = _ev_pd(price)                      # true-price EV (accounting)
    price_eff = max(price, SIZING_PRICE_FLOOR)         # size-aware guard
    ev_sizing = _ev_pd(price_eff)                      # ladder/Kelly input

    mult, audit = confidence_multiplier(
        pass_fraction=pass_fraction, disagreement=disagreement,
        ev_per_dollar=ev_sizing, prob_model=prob_model, price=price_eff)
    audit["price_eff_for_sizing"] = round(price_eff, 4)
    audit["ev_per_dollar_uncapped"] = round(ev_per_dollar, 4)
    mult = min(mult, cfg.max_units_per_event)
    # Kelly cap: never stake more than 25% of full Kelly (fraction of bankroll)
    # expressed in units: kelly_units = 0.25*kf / cfg.unit_fraction
    kelly_cap_units = 0.25 * audit["full_kelly_fraction"] / cfg.unit_fraction if cfg.unit_fraction else mult
    mult = min(mult, max(kelly_cap_units, 0.0)) if kelly_cap_units > 0 else mult

    stake = cfg.unit_usd * mult
    contracts = int(math.floor(stake / price)) if price > 0 else 0
    contracts_capped = contracts > MAX_CONTRACTS_PER_ORDER
    if contracts_capped:
        # Never request size a thin book cannot fill; stake and units are
        # recomputed from the capped contract count at the true price.
        contracts = MAX_CONTRACTS_PER_ORDER
        stake = contracts * price
        if cfg.unit_usd > 0:
            mult = stake / cfg.unit_usd
    if contracts <= 0:
        reason = (f"Computed stake ${stake:.2f} buys 0 contracts at ${price:.4f}; "
                  "no order (raise bankroll/unit or pass).")
        return SizedOrder(units=mult, confidence_multiplier=mult, stake_usd=stake, price=price,
                          contracts=0, est_fee_usd=0.0, ev_per_dollar=ev_per_dollar,
                          ev_usd=0.0, kelly_fraction=audit["full_kelly_fraction"],
                          sizing_reason=reason,
                          ev_per_dollar_sizing=ev_sizing, price_eff_for_sizing=price_eff)
    fee = kalshi_fee_usd(contracts, price)
    ev_usd = contracts * (prob_model * (1 - price) - (1 - prob_model) * price) - fee \
        - contracts * max(spread, 0.0) / 2.0
    guard_note = ""
    if price_eff != price:
        guard_note += (f" Sizing price floored {price:.4f}->{price_eff:.4f} "
                       f"(thin-book guard; uncapped EV/$1 {ev_per_dollar:.4f}).")
    if contracts_capped:
        guard_note += f" Contracts capped at {MAX_CONTRACTS_PER_ORDER} (stake recomputed)."
    reason = (
        f"1 unit = ${cfg.unit_usd:.2f} ({cfg.unit_fraction:.0%} of ${cfg.bankroll_usd:,.0f} demo bankroll). "
        f"Confidence score {audit['confidence_score']}/6 -> {audit['ladder_multiplier']}x ladder, "
        f"Kelly cap {kelly_cap_units:.3f} units -> final {mult:.3f} units = ${stake:.2f} "
        f"-> {contracts} contracts @ ${price:.4f} (modelled fee ${fee:.4f}). "
        f"EV/$1 net of modelled fee+slippage = {ev_per_dollar:.4f} "
        f"(sizing EV at floored price = {ev_sizing:.4f}).{guard_note}"
    )
    return SizedOrder(units=mult, confidence_multiplier=mult, stake_usd=stake, price=price,
                      contracts=contracts, est_fee_usd=fee, ev_per_dollar=ev_per_dollar,
                      ev_usd=ev_usd, kelly_fraction=audit["full_kelly_fraction"],
                      sizing_reason=reason,
                      ev_per_dollar_sizing=ev_sizing, price_eff_for_sizing=price_eff)
