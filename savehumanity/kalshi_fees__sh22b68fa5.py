"""Kalshi trading-fee schedule, implemented from the PRIMARY source (sh22b68fa5).

Source (retrieved 2026-12-28 UTC):
    https://kalshi.com/docs/kalshi-fee-schedule.pdf
    "Last updated and effective: July 7, 2026"

Published formulas (verbatim semantics):

    taker fee = round_up( M  x 0.07   x C x P x (1 - P) )
    maker fee = round_up( M  x 0.0175 x C x P x (1 - P) )

    P = price of one contract in dollars (50 cents is 0.5)
    C = number of contracts traded
    M = series multiplier: 1 for the general taker formula unless a series
        says otherwise; for the MAKER formula the default is 0 (no maker fee)
        unless the series lists a maker multiplier.
    round_up = rounds up so that fee + position cost lands on a centicent
        ($0.0001). The PDF's printed table rounds to whole cents, so the
        table and the formula differ only in presentation.

Fees are charged only when an order is matched immediately (taker) or when a
resting order later fills (maker). Cancelling a resting order is free. There
is no settlement fee.

This module is ADDITIVE. It does not change settlement, exit, or sizing
rules. Those rules are frozen pre-registrations; see
``reports/FEE_PNL_AUDIT__sh22b68fa5.md`` for the measured effect and the
proposed (not applied) versioned settlement rule.

Pure functions, Decimal arithmetic, no network, no secrets.
"""
from __future__ import annotations

from decimal import ROUND_CEILING, Decimal
from typing import Optional, Union

Number = Union[int, float, str, Decimal]

TAKER_RATE = Decimal("0.07")
MAKER_RATE = Decimal("0.0175")
CENTICENT = Decimal("0.0001")
CENT = Decimal("0.01")
SOURCE_URL = "https://kalshi.com/docs/kalshi-fee-schedule.pdf"
SOURCE_EFFECTIVE = "2026-07-07"


def _d(x: Number) -> Decimal:
    # str() first so float literals such as 0.1 do not leak binary noise.
    return x if isinstance(x, Decimal) else Decimal(str(x))


def _validate(price: Decimal, contracts: Decimal) -> None:
    if not (Decimal(0) < price < Decimal(1)):
        raise ValueError(f"price must be in (0, 1) dollars, got {price}")
    if contracts <= 0:
        raise ValueError(f"contracts must be positive, got {contracts}")


def _round_up(value: Decimal, step: Decimal) -> Decimal:
    return value.quantize(step, rounding=ROUND_CEILING)


def taker_fee_usd(price: Number, contracts: Number,
                  multiplier: Number = 1) -> Decimal:
    """Taker fee in dollars, rounded up to the centicent.

    >>> str(taker_fee_usd("0.50", 100))
    '1.7500'
    >>> str(taker_fee_usd("0.33", 7))
    '0.1084'
    """
    p, c, m = _d(price), _d(contracts), _d(multiplier)
    _validate(p, c)
    if m == 0:
        return Decimal("0.0000")
    raw = m * TAKER_RATE * c * p * (Decimal(1) - p)
    return _round_up(raw, CENTICENT)


def maker_fee_usd(price: Number, contracts: Number,
                  multiplier: Number = 0) -> Decimal:
    """Maker fee in dollars, charged only when the resting order fills.

    The schedule's default maker multiplier is 0 (no maker fee). Pass the
    series' listed multiplier explicitly; never assume it.
    """
    p, c, m = _d(price), _d(contracts), _d(multiplier)
    _validate(p, c)
    if m == 0:
        return Decimal("0.0000")
    raw = m * MAKER_RATE * c * p * (Decimal(1) - p)
    return _round_up(raw, CENTICENT)


def fill_fee_usd(price: Number, contracts: Number, *, maker: bool,
                 multiplier: Optional[Number] = None) -> Decimal:
    """Fee for one fill. ``multiplier=None`` means the schedule default
    (1 for taker, 0 for maker)."""
    if maker:
        return maker_fee_usd(price, contracts,
                             0 if multiplier is None else multiplier)
    return taker_fee_usd(price, contracts, 1 if multiplier is None else multiplier)


def ceil_to_cent(amount: Number) -> Decimal:
    """Whole-cent round-up, matching the PDF's printed table convention."""
    return _round_up(_d(amount), CENT)


def net_binary_pnl(*, entry_price: Number, contracts: Number, won: bool,
                   exit_price: Optional[Number] = None,
                   entry_maker: bool = False, exit_maker: bool = False,
                   multiplier: Optional[Number] = None) -> dict:
    """Gross and fee-adjusted P&L for one long binary position.

    Held to settlement (``exit_price is None``): gross = (1 - p) x C if the
    side won, else -p x C. Only the entry fill carries a fee; there is no
    settlement fee.

    Exited before settlement at ``exit_price``: gross = (exit - entry) x C.
    Both the entry fill and the exit fill carry fees.

    Returns Decimal fields so callers can round explicitly.
    """
    p = _d(entry_price)
    c = _d(contracts)
    if exit_price is None:
        gross = (Decimal(1) - p) * c if won else -p * c
        exit_fee = Decimal("0.0000")
    else:
        q = _d(exit_price)
        gross = (q - p) * c
        exit_fee = fill_fee_usd(q, c, maker=exit_maker, multiplier=multiplier)
    entry_fee = fill_fee_usd(p, c, maker=entry_maker, multiplier=multiplier)
    fees = entry_fee + exit_fee
    cost = p * c
    net = gross - fees
    roi_gross = (gross / cost) if cost > 0 else None
    roi_net = (net / cost) if cost > 0 else None
    return {
        "gross_pnl_usd": gross,
        "fees_usd": fees,
        "net_pnl_usd": net,
        "cost_usd": cost,
        "roi_gross": roi_gross,
        "roi_net": roi_net,
    }
