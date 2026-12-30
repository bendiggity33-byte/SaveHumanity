"""Fail-closed order preflight: the single gate every order must pass.

Session arena/d814528d, Priority 3. Before this module the safety checks were
scattered across the emitting paths, and at least one of them FAILED OPEN:

* ``sports_coverage.position_block_reason`` returned ``None`` ("no block")
  when the ``trades`` table could not be read — a database error or a missing
  table therefore *permitted* a new order;
* duplicate/opposing protection existed only as an OR of ad-hoc queries in
  ``market_slate`` and ``pipeline``, so a third path (``cycle``, ``maxexec``)
  could submit without any of them;
* nothing refused an order whose linked signal was a REJECT, or whose signal
  row had disappeared between evaluation and submission.

The rule enforced here is simple and conservative: an order is allowed only
when every relevant fact is *positively known*. Missing tables, unreadable
rows, unknown events, unknown exposure and unknown submission state all block.

Design notes
------------
* Read-only: this module never writes. The caller records the block.
* Pure-ish: the decision function :func:`evaluate_preflight` takes plain rows
  so it can be unit-tested exhaustively without a database; :func:`preflight`
  is the thin DB wrapper that collects those rows and fails closed on any
  SQLite error.
* Every refusal carries a stable ``code`` (machine-readable) plus a human
  ``reason``; callers log both so an unexpected block is diagnosable.
"""
from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field

#: Tables that must exist and be readable before ANY order may be sent. A DB
#: missing one of these is not a DB in which we are willing to trade.
REQUIRED_TABLES: tuple[str, ...] = ("trades", "signals", "markets", "games")

#: Trade statuses that represent a live, still-held (or still-working) position.
#: Duplicated from db.OPEN_TRADE_STATUSES on purpose: importing db here would
#: make this module depend on the DB layer it is supposed to guard.
OPEN_STATUSES: tuple[str, ...] = (
    "pending", "accepted", "open", "resting", "matched", "executed",
    "filled", "placed", "placed_local",
)

#: Submission states that are NOT resolved by the exchange's answer. A trade
#: row stuck in one of these may or may not exist at the exchange, so a second
#: submission could double the position: block until reconciliation resolves it.
UNKNOWN_SUBMISSION_STATUSES: tuple[str, ...] = ("unknown", "submitted_unknown",
                                               "submission_timeout", "timeout")


@dataclass(frozen=True)
class PreflightDecision:
    """Outcome of a preflight check."""

    allowed: bool
    code: str
    reason: str
    detail: dict = field(default_factory=dict)

    def __bool__(self) -> bool:  # convenience: `if preflight(...)`
        return self.allowed


class OrderBlocked(RuntimeError):
    """Raised by :func:`preflight` when an order must not be sent."""

    def __init__(self, decision: PreflightDecision):
        super().__init__(f"{decision.code}: {decision.reason}")
        self.decision = decision
        self.code = decision.code
        self.reason = decision.reason
        self.detail = decision.detail


def _allow(detail: dict | None = None) -> PreflightDecision:
    return PreflightDecision(True, "ok", "all preflight checks passed", detail or {})


def _block(code: str, reason: str, **detail) -> PreflightDecision:
    return PreflightDecision(False, code, reason, detail)


def evaluate_preflight(*, ticker: str, side: str, contracts: float,
                       signal: dict | None, signal_id: int | None,
                       client_order_id: str | None,
                       open_trades: list[dict] | None,
                       event_key: str | None,
                       open_exposure_usd: float | None,
                       new_cost_usd: float | None,
                       bankroll_usd: float | None,
                       max_open_exposure_fraction: float | None,
                       db_error: str | None = None,
                       missing_tables: tuple[str, ...] = (),
                       existing_order_ids: set[str] | None = None) -> PreflightDecision:
    """Pure decision function — every input is a plain value.

    Returns an ALLOW decision only when each check has positive evidence.
    """
    # 0. Database health first: nothing else can be trusted if the DB is sick.
    if db_error:
        return _block("db_error", f"database not readable ({db_error}); refusing to trade blind",
                      db_error=db_error)
    if missing_tables:
        return _block("db_missing_tables",
                      f"required tables missing ({', '.join(sorted(missing_tables))}); "
                      "a schema problem must never be interpreted as 'no open positions'",
                      missing=list(missing_tables))

    # 1. Basic shape.
    if not ticker or not str(ticker).strip():
        return _block("invalid_ticker", "empty ticker")
    side_n = str(side or "").strip().lower()
    if side_n not in ("yes", "no"):
        return _block("invalid_side", f"side must be yes/no, got {side!r}")
    if contracts is None or float(contracts) <= 0:
        return _block("invalid_size", f"contracts must be > 0, got {contracts!r}")

    # 2. Signal eligibility — BET only, and the row must exist.
    if signal_id is None:
        return _block("no_signal_link",
                      "order has no linked signal; every order must trace to an evaluated signal")
    if signal is None:
        return _block("signal_missing",
                      f"signal {signal_id} not found; cannot prove the decision was BET",
                      signal_id=signal_id)
    decision = str(signal.get("decision") or "").strip().upper()
    if decision != "BET":
        return _block("signal_not_bet",
                      f"signal {signal_id} decision is {decision or 'MISSING'!r}, not BET",
                      decision=decision, signal_id=signal_id)
    if str(signal.get("status") or "").upper() == "REJECT":
        return _block("signal_rejected", f"signal {signal_id} is rejected", signal_id=signal_id)

    # 3. Idempotency: the deterministic client order id must not already exist,
    #    and no unresolved submission may be outstanding for it.
    if client_order_id:
        if existing_order_ids and client_order_id in existing_order_ids:
            return _block("duplicate_order",
                          f"client_order_id {client_order_id} already recorded",
                          client_order_id=client_order_id)

    trades = list(open_trades or [])
    # A row stuck in an unknown submission state blocks everything on that
    # ticker until reconciliation says whether it exists.
    unresolved = [t for t in trades
                  if str(t.get("status") or "").strip().lower() in UNKNOWN_SUBMISSION_STATUSES]
    if unresolved:
        return _block("unresolved_submission",
                      f"{len(unresolved)} order(s) on {ticker} have an unknown submission "
                      "state; reconcile before submitting again",
                      ticker=ticker, unresolved=[t.get("client_order_id") for t in unresolved])

    # 4. Duplicate or opposing position on the same market.
    for t in trades:
        if str(t.get("ticker") or "") != str(ticker):
            continue
        held_side = str(t.get("side") or "yes").lower()
        if held_side == side_n:
            return _block("duplicate_position",
                          f"already {t.get('status')} on {ticker} {side_n} "
                          f"(trade {t.get('id')}); refusing a second identical position",
                          trade_id=t.get("id"))
        return _block("opposing_position",
                      f"already {t.get('status')} on {ticker} {held_side} (trade {t.get('id')}); "
                      f"refusing to hold both sides of the same market",
                      trade_id=t.get("id"))

    # 5. One position per event (correlated legs / hedging).
    if event_key:
        for t in trades:
            if str(t.get("event_key") or "") == str(event_key) and str(t.get("ticker")) != str(ticker):
                return _block("event_already_open",
                              f"event {event_key} already has an open position "
                              f"({t.get('ticker')}, trade {t.get('id')})",
                              event_key=event_key, trade_id=t.get("id"))
    else:
        return _block("unknown_event",
                      f"event identity for {ticker} is unknown; refusing to order without it")

    # 6. Exposure must be KNOWABLE and within the cap.
    if open_exposure_usd is None:
        return _block("unknown_exposure", "open exposure is unknown; refusing to order")
    if new_cost_usd is None or float(new_cost_usd) <= 0:
        return _block("unknown_cost", f"new order cost is unknown ({new_cost_usd!r})")
    if not bankroll_usd or float(bankroll_usd) <= 0:
        return _block("unknown_bankroll", "bankroll is unknown/zero; refusing to size exposure")
    if max_open_exposure_fraction is None:
        return _block("unknown_exposure_cap", "no exposure cap configured; refusing to order")
    after = (float(open_exposure_usd) + float(new_cost_usd)) / float(bankroll_usd)
    if after > float(max_open_exposure_fraction) + 1e-12:
        return _block("exposure_cap",
                      f"open exposure would reach {after:.1%} of bankroll, above the "
                      f"{float(max_open_exposure_fraction):.1%} cap",
                      exposure_after_fraction=round(after, 6))
    return _allow({"exposure_after_fraction": round(after, 6)})


def preflight(conn, *, ticker: str, side: str = "yes", contracts: float,
              signal_id: int | None, client_order_id: str | None = None,
              event_key: str | None = None, cost_usd: float | None = None,
              bankroll_usd: float | None = None,
              max_open_exposure_fraction: float | None = None,
              raise_on_block: bool = False) -> PreflightDecision:
    """Collect the guard inputs from *conn* and decide. Fails CLOSED.

    Any SQLite error, missing table or unreadable row becomes a block — never
    an implicit allow. Set ``raise_on_block=True`` to get an :class:`OrderBlocked`
    exception instead of a decision object.
    """
    def _decide(**kwargs) -> PreflightDecision:
        return evaluate_preflight(
            ticker=ticker, side=side, contracts=contracts, signal_id=signal_id,
            client_order_id=client_order_id, bankroll_usd=bankroll_usd,
            max_open_exposure_fraction=max_open_exposure_fraction,
            **kwargs)

    def _finish(decision: PreflightDecision) -> PreflightDecision:
        if raise_on_block and not decision.allowed:
            raise OrderBlocked(decision)
        return decision

    # --- table presence ----------------------------------------------------
    try:
        present = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    except sqlite3.Error as exc:
        return _finish(_decide(db_error=str(exc), signal=None, open_trades=None,
                               event_key=None, open_exposure_usd=None, new_cost_usd=None))
    missing = tuple(t for t in REQUIRED_TABLES if t not in present)
    if missing:
        return _finish(_decide(missing_tables=missing, signal=None, open_trades=None,
                               event_key=None, open_exposure_usd=None, new_cost_usd=None))

    try:
        # --- the linked signal --------------------------------------------
        signal = None
        if signal_id is not None:
            row = conn.execute("SELECT * FROM signals WHERE id=?", (signal_id,)).fetchone()
            signal = dict(row) if row is not None else None

        # --- open positions, resolved to their event where possible --------
        # Open positions AND rows whose submission state is unknown: the
        # latter are invisible to the "open" filter but are exactly the rows a
        # second submission could duplicate, so they must be loaded too.
        guard_statuses = tuple(OPEN_STATUSES) + tuple(UNKNOWN_SUBMISSION_STATUSES)
        placeholders = ",".join("?" * len(guard_statuses))
        open_rows = conn.execute(
            "SELECT t.id, t.ticker, t.side, t.status, t.strategy_id, t.client_order_id, "
            "       m.event_ticker AS event_ticker "
            f"FROM trades t LEFT JOIN markets m ON m.ticker = t.ticker "
            f"WHERE t.status IN ({placeholders})", guard_statuses).fetchall()
        open_trades = []
        for r in open_rows:
            d = dict(r)
            d["event_key"] = d.get("event_ticker") or _event_base(d.get("ticker"))
            open_trades.append(d)

        # --- exposure (open statuses only: an unknown submission is not a
        # confirmed position, and counting it twice would understate the cap) --
        open_ph = ",".join("?" * len(OPEN_STATUSES))
        exposure_row = conn.execute(
            "SELECT COALESCE(SUM(contracts*price_usd),0) AS e FROM trades "
            f"WHERE status IN ({open_ph})", OPEN_STATUSES).fetchone()
        open_exposure = float(exposure_row["e"] if exposure_row else 0.0)

        existing = {r[0] for r in conn.execute(
            "SELECT client_order_id FROM trades WHERE client_order_id IS NOT NULL").fetchall()}

        # --- event identity for the proposed order -------------------------
        resolved_event = event_key
        if not resolved_event:
            mk = conn.execute("SELECT event_ticker FROM markets WHERE ticker=?",
                              (ticker,)).fetchone()
            resolved_event = (mk["event_ticker"] if mk and mk["event_ticker"] else
                              _event_base(ticker))
        new_cost = cost_usd
        if new_cost is None:
            mk = conn.execute("SELECT yes_ask FROM markets WHERE ticker=?", (ticker,)).fetchone()
            ask = float(mk["yes_ask"]) if mk and mk["yes_ask"] is not None else None
            if ask is not None and contracts:
                new_cost = ask * float(contracts)
    except sqlite3.Error as exc:
        return _finish(_decide(db_error=str(exc), signal=None, open_trades=None,
                               event_key=None, open_exposure_usd=None, new_cost_usd=None))

    return _finish(_decide(signal=signal, open_trades=open_trades,
                           event_key=resolved_event, open_exposure_usd=open_exposure,
                           new_cost_usd=new_cost, existing_order_ids=existing))


_DATE_SEGMENT = re.compile(r"^(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})",
                           re.IGNORECASE)


def _event_base(ticker: str | None) -> str | None:
    """Derive an event identity from a Kalshi market ticker.

    Kalshi market tickers are ``SERIES-EVENTDATE[CODES][-LEG]`` — e.g.
    ``KXNBAGAME-26DEC29MIADAL-MIA`` (event ``KXNBAGAME-26DEC29MIADAL``) or
    ``KXHIGHNY-26DEC26-T45`` (event ``KXHIGHNY-26DEC26``). The event key is
    therefore the first TWO dash segments, with the date segment validated.

    Anything whose date segment does not parse is NOT a usable identity and
    returns ``None`` so the caller blocks: two unrelated markets must never be
    treated as correlated because both tickers happened to be malformed.
    """
    if not ticker:
        return None
    parts = str(ticker).strip().split("-")
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return None
    if not _DATE_SEGMENT.match(parts[1]):
        return None
    return f"{parts[0]}-{parts[1]}"
