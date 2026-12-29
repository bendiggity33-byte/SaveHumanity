"""Execution and cost model — the part every strategy must share.

A backtest is only as honest as its fill assumptions.  Kalshi is a binary
order book: you cross the spread to enter, you cross again to exit, and the
exchange charges a taker fee on the notional.  This module implements exactly
that, once, so no strategy can quietly invent a better price.

Price convention
----------------
* ``yes_bid`` / ``yes_ask`` are the executable quotes for the YES contract.
* The NO contract always has ``no_bid = 1 - yes_ask`` and
  ``no_ask = 1 - yes_bid`` (Kalshi is fully collateralised: a NO share is the
  complement of a YES share).
* The *held side* price is what a position is marked at: a YES position is
  worth ``yes_bid`` when selling, a NO position is worth ``1 - yes_ask``.

Fee model
---------
Kalshi's published taker fee is ``fees = ceil(0.07 * C * P * (1-P))`` in
dollars, charged on the traded price ``P``.  We model the per-contract fee as
``0.07 * P * (1-P)`` and charge the cent-rounded total per order, which is
what the schedule does.  The 0.07 coefficient is configurable because fee
schedules change; it is flagged VERIFY in the limitations report.

All arithmetic is in dollars per contract.  Nothing here places an order.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

#: Published taker coefficient (fee = ceiled 0.07 * C * P * (1-P)).
DEFAULT_FEE_RATE = 0.07

#: Adverse-selection charge applied to each *maker* leg.  A resting order is
#: filled preferentially when the market is moving against it, so a fill is
#: worth less than the quoted price.  The base case charges nothing (documented
#: optimism); the stress cases charge 1 and 2 ticks per leg, which is the
#: standard way to bound this bias without an L2 order book.
DEFAULT_MAKER_ADVERSE_SELECTION_USD = 0.0

#: Maker (passive) fee.  Kalshi's published schedule charges no maker fee on
#: most series, but this is **VERIFY**: if a maker fee is introduced every
#: maker result in the reports shifts by 2 * this value per contract.
DEFAULT_MAKER_FEE_RATE = 0.0

#: A quote older than this is not tradable: the market moved without us.
DEFAULT_MAX_QUOTE_AGE_S = 900.0

#: Fallback half-spread when a source only carries a mid/last price.
DEFAULT_SYNTHETIC_HALF_SPREAD = 0.01


def fee_per_contract(price: float, fee_rate: float = DEFAULT_FEE_RATE) -> float:
    """Per-contract taker fee at ``price`` (float dollars, unrounded)."""
    p = min(max(float(price), 0.0), 1.0)
    return fee_rate * p * (1.0 - p)


def order_fee(price: float, contracts: float, fee_rate: float = DEFAULT_FEE_RATE) -> float:
    """Total fee for an order, cent-rounded the way the exchange rounds it."""
    raw = fee_per_contract(price, fee_rate) * max(float(contracts), 0.0)
    return math.ceil(round(raw * 100.0, 9)) / 100.0 if raw > 0 else 0.0


#: Order size used to amortise the cent rounding of the fee schedule.
#: Kalshi rounds the *order* fee up to the next cent; at 1 contract that
#: rounding dominates the whole fee (a $0.02 contract would be charged
#: $0.01 instead of $0.0014).  Comparing strategies per contract therefore
#: requires a realistic order size.  100 contracts is the project's
#: reference unit ($2-$50 of risk at typical prices) and keeps the
#: rounded-vs-exact fee difference below a tenth of a cent per contract.
REFERENCE_CONTRACTS = 100.0


def effective_fee_per_contract(price: float, fee_rate: float = DEFAULT_FEE_RATE) -> float:
    """Per-contract fee at the reference order size (rounding amortised)."""
    return round(order_fee(price, REFERENCE_CONTRACTS, fee_rate) / REFERENCE_CONTRACTS, 6)


@dataclass(frozen=True, slots=True)
class Quote:
    """An executable two-sided quote."""

    ts: float
    yes_bid: float
    yes_ask: float
    source: str = ""

    @property
    def spread(self) -> float:
        return round(self.yes_ask - self.yes_bid, 4)

    @property
    def mid(self) -> float:
        return round((self.yes_bid + self.yes_ask) / 2.0, 4)

    def is_sane(self) -> bool:
        """Reject crossed / out-of-range / degenerate books."""
        return (
            0.0 <= self.yes_bid <= 1.0
            and 0.0 <= self.yes_ask <= 1.0
            and self.yes_ask >= self.yes_bid
            and self.yes_ask - self.yes_bid <= 0.95
        )

    def has_liquidity(self) -> bool:
        """A 0/0 book is a placeholder, not a market."""
        return self.yes_ask > 0.0 or self.yes_bid > 0.0


def entry_price(side: str, quote: Quote, slippage: float = 0.0) -> float | None:
    """Price paid to open a position on ``side`` ('yes'|'no')."""
    if not quote.is_sane() or not quote.has_liquidity():
        return None
    if side == "yes":
        price = quote.yes_ask
    elif side == "no":
        price = 1.0 - quote.yes_bid
    else:
        raise ValueError(f"side must be 'yes' or 'no', got {side!r}")
    price = min(1.0, max(0.0, price + slippage))
    return round(price, 4)


def exit_price(side: str, quote: Quote, slippage: float = 0.0) -> float | None:
    """Price received to close a position on ``side`` (crossing the book)."""
    if not quote.is_sane() or not quote.has_liquidity():
        return None
    if side == "yes":
        price = quote.yes_bid
    elif side == "no":
        price = 1.0 - quote.yes_ask
    else:
        raise ValueError(f"side must be 'yes' or 'no', got {side!r}")
    price = min(1.0, max(0.0, price - slippage))
    return round(price, 4)


def maker_entry_price(side: str, quote: Quote) -> float | None:
    """Price of a passive order posted inside the spread.

    A maker buys YES at the current bid (or NO at ``1 - yes_ask``).  The
    position is only opened if a print later trades at or through that price,
    which is checked by `maker_fill`.
    """
    if not quote.is_sane() or not quote.has_liquidity():
        return None
    if side == "yes":
        price = quote.yes_bid
    elif side == "no":
        price = 1.0 - quote.yes_ask
    else:
        raise ValueError(f"side must be 'yes' or 'no', got {side!r}")
    if price <= 0.0:
        return None
    return round(min(1.0, max(0.0, price)), 4)


def maker_fill(
    side: str,
    posted_price: float,
    quote: Quote,
    prints: tuple,
    *,
    min_volume_through: float = 0.0,
) -> tuple[bool, float | None]:
    """Conservative fill rule for a passive entry.

    A maker order is credited with a fill **only** when the tape proves it:
    a print at or below the posted YES bid (we were the resting bid), or at or
    above the posted YES ask for a NO order (the mirror).  Price improvement
    is never assumed.  Returns ``(filled, fill_price)``.

    ``min_volume_through`` (S-40-04 queue model): the fill is credited only
    once the *cumulative* size of prints at/through the posted price reaches
    that many contracts — i.e. the traded volume first has to clear the
    assumed queue queued ahead of us. The default 0.0 reproduces the
    original any-print rule exactly. Archive quotes carry no book sizes, so
    queue position can only be inferred from print volume like this; it is
    an approximation, labelled as one wherever it is used.
    """
    if posted_price is None or posted_price <= 0.0:
        return False, None
    volume_through = 0.0
    for _ts, price, size in prints:
        if size <= 0:
            continue
        qualifies = ((side == "yes" and price <= posted_price + 1e-9)
                     or (side == "no" and price >= quote.yes_ask - 1e-9))
        if not qualifies:
            continue
        volume_through += size
        if volume_through >= max(min_volume_through, 1e-12):
            return True, posted_price
    return False, None


def maker_exit_price(side: str, quote: Quote) -> float | None:
    """Price of a passive *exit* posted at the far side of the book.

    Selling YES passively means resting at the ``yes_ask``; the mirror for a NO
    position is resting at ``1 - yes_bid``.  The fill is only credited when the
    tape proves it (`maker_exit_fill`).
    """
    if not quote.is_sane() or not quote.has_liquidity():
        return None
    if side == "yes":
        price = quote.yes_ask
    elif side == "no":
        price = 1.0 - quote.yes_bid
    else:
        raise ValueError(f"side must be 'yes' or 'no', got {side!r}")
    if price <= 0.0:
        return None
    return round(min(1.0, max(0.0, price)), 4)


def maker_exit_fill(
    side: str,
    posted_price: float,
    quote: Quote,
    prints: tuple,
    *,
    min_volume_through: float = 0.0,
) -> tuple[bool, float | None]:
    """Conservative fill rule for a passive exit.

    A resting ask is filled when a buyer crosses into it: a print at or above
    the posted YES ask (selling YES), or at or below the posted YES bid (the
    mirror for selling NO).  Price improvement is never assumed.
    ``min_volume_through`` applies the same queue-ahead volume gate as
    `maker_fill` (S-40-04); default 0.0 is the original any-print rule.
    """
    if posted_price is None or posted_price <= 0.0:
        return False, None
    volume_through = 0.0
    for _ts, price, size in prints:
        if size <= 0:
            continue
        qualifies = ((side == "yes" and price >= posted_price - 1e-9)
                     or (side == "no" and price <= quote.yes_bid + 1e-9))
        if not qualifies:
            continue
        volume_through += size
        if volume_through >= max(min_volume_through, 1e-12):
            return True, posted_price
    return False, None


def held_side_price(side: str, quote: Quote) -> float | None:
    """Mark-to-market value of one held contract (no slippage)."""
    return exit_price(side, quote, 0.0)


def round_trip_pnl(
    *,
    side: str,
    entry: float,
    exit_: float,
    contracts: float = 1.0,
    fee_rate: float = DEFAULT_FEE_RATE,
) -> dict:
    """Net PnL in dollars for a completed round trip.

    Both legs pay the taker fee: an entry and an exit are two separate orders.
    """
    gross = (exit_ - entry) * contracts
    # fee per leg at the reference order size, scaled to `contracts`
    fees = (effective_fee_per_contract(entry, fee_rate)
            + effective_fee_per_contract(exit_, fee_rate)) * contracts
    net = gross - fees
    return {
        "contracts": contracts,
        "entry_price": entry,
        "exit_price": exit_,
        "gross_usd": round(gross, 4),
        "fees_usd": round(fees, 4),
        "net_usd": round(net, 4),
        "net_per_contract": round(net / contracts, 6) if contracts else 0.0,
        "cost_basis_usd": round(entry * contracts, 4),
    }


def settlement_pnl(
    *,
    side: str,
    entry: float,
    outcome: str,
    contracts: float = 1.0,
    fee_rate: float = DEFAULT_FEE_RATE,
) -> dict:
    """Net PnL when a position is held to settlement.

    Settlement itself carries no exit fee; only the entry order does.  A
    winning binary contract pays $1.00, a loser pays $0.00.
    """
    if outcome not in ("yes", "no"):
        raise ValueError(f"outcome must be 'yes'/'no', got {outcome!r}")
    payoff = 1.0 if outcome == side else 0.0
    gross = (payoff - entry) * contracts
    fees = effective_fee_per_contract(entry, fee_rate) * contracts
    net = gross - fees
    return {
        "contracts": contracts,
        "entry_price": entry,
        "exit_price": payoff,
        "gross_usd": round(gross, 4),
        "fees_usd": round(fees, 4),
        "net_usd": round(net, 4),
        "net_per_contract": round(net / contracts, 6) if contracts else 0.0,
        "cost_basis_usd": round(entry * contracts, 4),
        "won": bool(payoff > 0),
    }
