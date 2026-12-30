"""Fail-closed, read-only Kalshi DEMO order/fill/position reconciliation.

Session arena/831347c0 (issue #412).  This module deliberately has no order,
cancel, offset, or hedge capability.  Its only network choke point issues a
literal ``GET`` through an existing demo-validated client.  SQLite access is
read-only and report rows contain allowlisted fields, never credentials,
balance details, user IDs, or raw account payloads.

A resting order is NOT a filled position.  Correlation therefore uses three
independent evidence layers:

* local trade -> exact BET signal (ticker, side, and strategy);
* local order identity -> remote order_id/client_order_id and targeted fills;
* filled quantity/direction -> signed market position (positive YES, negative
  NO), with resting and filled quantities kept distinct.

The demo account is shared by concurrent agents.  Unknown remote exposure and
quantity mismatches are flagged for human attribution; they are never treated
as permission to cancel or hedge.  Only same-ticker opposition is classified
here.  Cross-ticker event equivalence requires verified market rules and is
intentionally left to the rules-aware event guards.

Official field references (retrieved 2026-12-30):
https://docs.kalshi.com/api-reference/orders/get-orders
https://docs.kalshi.com/api-reference/portfolio/get-fills
https://docs.kalshi.com/api-reference/portfolio/get-positions
https://docs.kalshi.com/openapi.yaml (direction and signed position_fp).
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlencode

from .db import OPEN_TRADE_STATUSES, connect_readonly, sha256_file

SCHEMA = "exchange_reconciliation__sh831347c0.v1"
ORDER_STATUSES = ("resting", "executed", "canceled")
FILLED_LOCAL_STATUSES = frozenset({"executed", "filled"})
HISTORICAL_FILLED_LOCAL_STATUSES = frozenset({"closed", "settled"})
WORKING_REMOTE_STATUSES = frozenset({"resting", "pending", "accepted", "open", "matched"})
FILLED_REMOTE_STATUSES = frozenset({"executed", "filled"})
CANCELED_REMOTE_STATUSES = frozenset({"canceled", "cancelled", "expired", "rejected"})

_ORDER_FIELDS = (
    "order_id", "client_order_id", "ticker", "outcome_side", "book_side",
    "side", "action", "status", "fill_count_fp", "fill_count",
    "remaining_count_fp", "remaining_count", "initial_count_fp",
    "initial_count", "exchange_index", "created_time", "last_update_time",
)
_FILL_FIELDS = (
    "fill_id", "trade_id", "order_id", "ticker", "market_ticker",
    "outcome_side", "book_side", "side", "action", "count_fp", "count",
    "exchange_index", "created_time", "ts",
)
_POSITION_FIELDS = ("ticker", "position_fp", "position", "exchange_index", "last_updated_ts")


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _allowlist(row: dict, fields: tuple[str, ...]) -> dict:
    return {key: row.get(key) for key in fields if key in row}


def _error_view(exc: Exception) -> dict:
    """Return a useful error type/status without echoing exception text.

    Transport exceptions can contain URLs or, in a misconfigured caller,
    sensitive material.  Paths are recorded separately by the fetch caller;
    exception messages and payloads are deliberately not copied to reports.
    """
    status = getattr(exc, "status", getattr(exc, "status_code", None))
    try:
        status = int(status) if status is not None else None
    except (TypeError, ValueError):
        status = None
    return {"type": type(exc).__name__, "http_status": status}


def _get(client, path: str) -> dict:
    """Single network choke point: literal GET, exact demo host every call."""
    if hasattr(client, "base_url"):
        from .kalshi_client import _assert_demo_base_url

        _assert_demo_base_url(client.base_url)
        # KalshiClient also revalidates its read anchor in request().  Validate
        # it here for compatible clients that expose the split-host field.
        if hasattr(client, "read_base_url"):
            _assert_demo_base_url(client.read_base_url)
    response = client.request("GET", path)
    if not isinstance(response, dict):
        raise ValueError("exchange response must be a JSON object")
    return response


def _fetch_pages(client, *, path: str, key: str, fields: tuple[str, ...],
                 max_pages: int, page_limit: int) -> tuple[list[dict], dict]:
    """Fetch every cursor page, retaining partial evidence but failing closed.

    An empty page with a non-empty cursor is followed; stopping there could
    hide fills/positions on a later page.  Repeated cursors and page-cap
    truncation both make the result incomplete.
    """
    rows: list[dict] = []
    meta = {"key": key, "pages": 0, "rows": 0, "complete": False, "errors": []}
    cursor = None
    seen_cursors: set[str] = set()
    for _ in range(max_pages):
        query = {"limit": page_limit}
        if cursor:
            query["cursor"] = cursor
        separator = "&" if "?" in path else "?"
        request_path = f"{path}{separator}{urlencode(query)}"
        try:
            response = _get(client, request_path)
        except Exception as exc:  # noqa: BLE001 - evidence is returned, never raised as clean
            meta["errors"].append({"path": path, **_error_view(exc)})
            return rows, meta
        meta["pages"] += 1
        batch = response.get(key)
        if not isinstance(batch, list):
            meta["errors"].append({"path": path, "type": "InvalidResponse",
                                   "detail": f"{key} is not a list"})
            return rows, meta
        for row in batch:
            if not isinstance(row, dict):
                meta["errors"].append({"path": path, "type": "InvalidRow",
                                       "detail": "non-object row omitted"})
                meta["complete"] = False
                continue
            rows.append(_allowlist(row, fields))
        meta["rows"] = len(rows)
        next_cursor = response.get("cursor") or None
        if not next_cursor:
            meta["complete"] = not meta["errors"]
            return rows, meta
        cursor = str(next_cursor)
        if cursor in seen_cursors:
            meta["errors"].append({"path": path, "type": "RepeatedCursor"})
            return rows, meta
        seen_cursors.add(cursor)
    meta["errors"].append({"path": path, "type": "PageLimitExceeded"})
    return rows, meta


def fetch_snapshot(client, *, local_order_ids=(), max_pages: int = 25,
                   page_limit: int = 200, max_targeted_orders: int = 200,
                   check_consistency: bool = True) -> dict:
    """Fetch sanitized DEMO balance/auth, orders, targeted fills, and positions.

    Fills are requested by ``order_id`` so a busy account cannot crowd out the
    exact orders being reconciled.  Every local and remote order ID is targeted
    up to ``max_targeted_orders``; any excess is explicit and makes the snapshot
    incomplete.  No global fill listing is mistaken for complete coverage.
    Before/after ``/exchange/user_data_timestamp`` reads must match; concurrent
    account activity makes the snapshot inconclusive instead of seemingly clean.
    """
    if max_pages < 1 or not 1 <= page_limit <= 1000 or max_targeted_orders < 0:
        raise ValueError("invalid pagination bounds")
    snapshot = {
        "schema": SCHEMA,
        "read_only": True,
        "started_at": _utc_now(),
        "completed_at": None,
        "account_snapshot_consistent": None,
        "orders": [],
        "fills": [],
        "positions": [],
        "fetch": {},
        "fill_coverage": {},
        "untargeted_order_ids": [],
        "errors": [],
        "complete": False,
    }

    consistency = {"complete": True, "consistent": None, "errors": []}
    timestamp_before = None
    if check_consistency:
        try:
            timestamp_before = _get(client, "/exchange/user_data_timestamp")
            if not timestamp_before:
                raise ValueError("empty user-data timestamp")
        except Exception as exc:  # noqa: BLE001
            consistency["complete"] = False
            consistency["errors"].append(_error_view(exc))

    try:
        _get(client, "/portfolio/balance")
        snapshot["fetch"]["balance"] = {"complete": True, "authenticated": True}
    except Exception as exc:  # noqa: BLE001
        snapshot["fetch"]["balance"] = {"complete": False, "authenticated": False,
                                        "errors": [_error_view(exc)]}

    for status in ORDER_STATUSES:
        path = f"/portfolio/orders?{urlencode({'status': status})}"
        rows, meta = _fetch_pages(client, path=path, key="orders", fields=_ORDER_FIELDS,
                                  max_pages=max_pages, page_limit=page_limit)
        snapshot["orders"].extend(rows)
        snapshot["fetch"][f"orders:{status}"] = meta

    position_path = "/portfolio/positions?" + urlencode({
        "settlement_status": "all", "count_filter": "position",
    })
    positions, position_meta = _fetch_pages(
        client, path=position_path, key="market_positions", fields=_POSITION_FIELDS,
        max_pages=max_pages, page_limit=page_limit)
    snapshot["positions"].extend(positions)
    snapshot["fetch"]["positions"] = position_meta

    remote_ids = [str(o.get("order_id")) for o in snapshot["orders"] if o.get("order_id")]
    local_ids = [str(o) for o in local_order_ids if o]
    ordered_ids = list(dict.fromkeys(local_ids + sorted(set(remote_ids))))
    targeted = ordered_ids[:max_targeted_orders]
    snapshot["untargeted_order_ids"] = ordered_ids[max_targeted_orders:]
    for order_id in targeted:
        path = f"/portfolio/fills?{urlencode({'order_id': order_id})}"
        rows, meta = _fetch_pages(client, path=path, key="fills", fields=_FILL_FIELDS,
                                  max_pages=max_pages, page_limit=page_limit)
        snapshot["fills"].extend(rows)
        snapshot["fill_coverage"][order_id] = "complete" if meta["complete"] else "incomplete"
        snapshot["fetch"][f"fills:{order_id}"] = meta
    for order_id in snapshot["untargeted_order_ids"]:
        snapshot["fill_coverage"][order_id] = "not_requested"

    if check_consistency:
        timestamp_after = None
        try:
            timestamp_after = _get(client, "/exchange/user_data_timestamp")
            if not timestamp_after:
                raise ValueError("empty user-data timestamp")
        except Exception as exc:  # noqa: BLE001
            consistency["complete"] = False
            consistency["errors"].append(_error_view(exc))
        if timestamp_before is not None and timestamp_after is not None:
            # Compare in memory only; raw account metadata is not published.
            consistency["consistent"] = timestamp_before == timestamp_after
            if not consistency["consistent"]:
                consistency["complete"] = False
                consistency["errors"].append({"type": "AccountChangedDuringFetch"})
        else:
            consistency["complete"] = False
        snapshot["account_snapshot_consistent"] = consistency["consistent"]
        snapshot["fetch"]["user_data_timestamp"] = consistency

    metas = list(snapshot["fetch"].values())
    snapshot["complete"] = bool(
        all(m.get("complete") for m in metas)
        and not snapshot["untargeted_order_ids"]
        and all(v == "complete" for v in snapshot["fill_coverage"].values())
    )
    snapshot["completed_at"] = _utc_now()
    return snapshot


def _decimal_view(row: dict, fields: tuple[str, ...], *, signed: bool = False) -> tuple[Decimal | None, str | None]:
    """Parse fixed-point fields exactly and reject conflicting duplicate fields."""
    values: list[Decimal] = []
    for field in fields:
        value = row.get(field)
        if value in (None, ""):
            continue
        if isinstance(value, bool):
            return None, "INVALID_QUANTITY"
        try:
            parsed = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            return None, "INVALID_QUANTITY"
        if not parsed.is_finite():
            return None, "INVALID_QUANTITY"
        values.append(parsed)
    if not values:
        return None, "QUANTITY_MISSING"
    if any(value != values[0] for value in values[1:]):
        return None, "CONFLICTING_QUANTITY_FIELDS"
    value = values[0]
    if not signed and value < 0:
        return None, "NEGATIVE_QUANTITY"
    return value, None


def _side(value) -> str | None:
    side = str(value or "").strip().lower()
    return side if side in ("yes", "no") else None


def direction_view(row: dict) -> tuple[str | None, str | None]:
    """Return canonical directional exposure (YES/NO), not book-side shorthand.

    Kalshi defines buy-YES and sell-NO as YES exposure; buy-NO and sell-YES as
    NO exposure.  ``outcome_side``/``book_side`` are canonical.  Legacy
    action+side is accepted only when it implies the same direction.  Unknown
    or conflicting fields fail closed rather than guessing from ticker count.
    """
    observations: list[tuple[str, str]] = []
    errors: list[str] = []

    def add(source: str, value) -> None:
        side = _side(value)
        if side:
            observations.append((source, side))
        else:
            errors.append(f"INVALID_{source}")

    if row.get("outcome_side") not in (None, ""):
        add("OUTCOME_SIDE", row.get("outcome_side"))
    book = str(row.get("book_side") or "").strip().lower()
    if book:
        if book in ("bid", "ask"):
            observations.append(("BOOK_SIDE", "yes" if book == "bid" else "no"))
        else:
            errors.append("INVALID_BOOK_SIDE")
    legacy_side = str(row.get("side") or "").strip().lower()
    action = str(row.get("action") or "").strip().lower()
    if legacy_side in ("bid", "ask"):
        observations.append(("LEGACY_BOOK_SIDE", "yes" if legacy_side == "bid" else "no"))
    elif legacy_side or action:
        side = _side(legacy_side)
        if side is None or action not in ("buy", "sell"):
            errors.append("INVALID_LEGACY_DIRECTION")
        else:
            exposure = side if action == "buy" else ("no" if side == "yes" else "yes")
            observations.append(("LEGACY_ACTION_SIDE", exposure))
    distinct = {value for _source, value in observations}
    if len(distinct) > 1:
        return None, "CONFLICTING_DIRECTION_FIELDS"
    if errors:
        return None, "INVALID_DIRECTION_FIELDS"
    if not distinct:
        return None, "DIRECTION_UNKNOWN"
    return next(iter(distinct)), None


def _finding(code: str, severity: str, message: str, **context) -> dict:
    allowed = ("trade_id", "order_id", "client_order_id", "ticker", "exchange_index", "endpoint")
    out = {"code": code, "severity": severity, "message": message}
    out.update({key: value for key, value in context.items() if key in allowed and value is not None})
    return out


def _text(value) -> str | None:
    return str(value) if value not in (None, "") else None


def _quantity_text(value: Decimal | None) -> str | None:
    if value is None:
        return None
    text = format(value, "f")
    whole, dot, fraction = text.partition(".")
    if len(fraction) < 2:
        fraction = fraction.ljust(2, "0")
    return f"{whole}{dot or '.'}{fraction}"


def _position_key(ticker: str | None, exchange_index) -> tuple[str, str] | None:
    if not ticker:
        return None
    return str(ticker), str(exchange_index if exchange_index is not None else "unknown")


def _same_exchange_index(left, right) -> bool:
    if left is None or right is None:
        return left is None and right is None
    return str(left) == str(right)


def _is_local_only_source(source: str) -> bool:
    """Only explicit synthetic/paper sources are exempt from remote proof."""
    value = (source or "").upper()
    return any(token in value for token in ("MOCK", "SEED", "SYNTHETIC", "PAPER", "DRY_RUN"))


def load_local_trades(conn: sqlite3.Connection) -> list[dict]:
    """SELECT-only local trade + exact signal join; never writes the connection."""
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT t.id,t.signal_id,t.client_order_id,t.ticker,t.side,t.contracts,"
        "t.strategy_id,t.status,t.kalshi_order_id,t.source,"
        "s.decision AS signal_decision,s.ticker AS signal_ticker,"
        "s.side AS signal_side,s.strategy_id AS signal_strategy "
        "FROM trades t LEFT JOIN signals s ON s.id=t.signal_id ORDER BY t.id"
    ).fetchall()
    return [dict(row) for row in rows]


def reconcile_snapshot(local_trades: list[dict], snapshot: dict, *, include_closed: bool = True) -> dict:
    """Classify local and remote evidence without performing any mutation.

    ``include_closed=False`` limits compliance requirements to currently open
    local trades.  Closed rows are still used for order Identity attribution so
    they cannot become false 'unrecorded remote' findings, but they can never
    satisfy another row's position requirement.
    """
    findings: list[dict] = []
    trade_reports: list[dict] = []

    for endpoint, meta in (snapshot.get("fetch") or {}).items():
        if not meta.get("complete", False):
            findings.append(_finding(
                "FETCH_INCOMPLETE", "inconclusive",
                "requested exchange evidence is incomplete; no clean verdict is possible",
                endpoint=endpoint))
    for order_id in snapshot.get("untargeted_order_ids") or []:
        findings.append(_finding(
            "FILLS_NOT_FETCHED", "inconclusive",
            "targeted fill coverage exceeded its bound", order_id=order_id))

    # Normalize and deduplicate remote orders.  Conflicting copies are not
    # silently resolved by listing order (the account may be changing mid-read).
    orders: list[dict] = []
    for raw in snapshot.get("orders") or []:
        direction, direction_error = direction_view(raw)
        fill_qty, fill_error = _decimal_view(raw, ("fill_count_fp", "fill_count"))
        initial_qty, initial_error = _decimal_view(raw, ("initial_count_fp", "initial_count"))
        remaining_qty, remaining_error = _decimal_view(raw, ("remaining_count_fp", "remaining_count"))
        view = {
            "raw": raw,
            "order_id": _text(raw.get("order_id")),
            "client_order_id": _text(raw.get("client_order_id")),
            "ticker": _text(raw.get("ticker")),
            "status": str(raw.get("status") or "").strip().lower(),
            "direction": direction,
            "fill_qty": fill_qty,
            "initial_qty": initial_qty,
            "remaining_qty": remaining_qty,
            "exchange_index": raw.get("exchange_index"),
        }
        orders.append(view)
        if not view["order_id"]:
            findings.append(_finding("REMOTE_ORDER_ID_MISSING", "critical",
                                     "remote order has no order_id", ticker=view["ticker"]))
        for error, code in ((direction_error, "ORDER_DIRECTION_INVALID"),
                            (fill_error, "ORDER_FILL_COUNT_INVALID"),
                            (initial_error, "ORDER_INITIAL_COUNT_INVALID"),
                            (remaining_error, "ORDER_REMAINING_COUNT_INVALID")):
            if error and error != "QUANTITY_MISSING":
                findings.append(_finding(code, "inconclusive", error,
                                         order_id=view["order_id"], ticker=view["ticker"]))

    def dedupe(rows: list[dict], key_fn, id_label: str) -> list[dict]:
        grouped: dict[str, list[dict]] = {}
        for row in rows:
            key = key_fn(row)
            if key:
                grouped.setdefault(str(key), []).append(row)
        out: list[dict] = []
        for key, copies in grouped.items():
            first = copies[0]
            out.append(first)
            if len(copies) > 1:
                comparable = [
                    json.dumps({k: v for k, v in copy.items() if k != "raw"},
                               sort_keys=True, default=str) for copy in copies
                ]
                if len(set(comparable)) > 1:
                    findings.append(_finding(
                        "CONFLICTING_REMOTE_COPIES", "inconclusive",
                        f"conflicting {id_label} copies require a fresh consistent read",
                        order_id=first.get("order_id"), ticker=first.get("ticker")))
        return out

    orders = dedupe(orders, lambda o: o["order_id"], "order")
    by_oid = {o["order_id"]: o for o in orders if o["order_id"]}
    by_coid: dict[str, list[dict]] = {}
    for order in orders:
        if order["client_order_id"]:
            by_coid.setdefault(order["client_order_id"], []).append(order)
    for coid, copies in by_coid.items():
        if len({o["order_id"] for o in copies}) > 1:
            findings.append(_finding("DUPLICATE_CLIENT_ORDER_ID", "critical",
                                     "one client_order_id maps to multiple remote order IDs",
                                     client_order_id=coid))

    fills: list[dict] = []
    for raw in snapshot.get("fills") or []:
        direction, direction_error = direction_view(raw)
        qty, qty_error = _decimal_view(raw, ("count_fp", "count"))
        fill_id = _text(raw.get("fill_id") or raw.get("trade_id"))
        view = {
            "raw": raw, "fill_id": fill_id, "order_id": _text(raw.get("order_id")),
            "ticker": _text(raw.get("ticker") or raw.get("market_ticker")),
            "direction": direction, "qty": qty,
            "exchange_index": raw.get("exchange_index"),
        }
        if not fill_id or not view["order_id"]:
            findings.append(_finding("FILL_IDENTITY_MISSING", "inconclusive",
                                     "fill lacks fill_id/trade_id or order_id",
                                     order_id=view["order_id"], ticker=view["ticker"]))
            continue
        if direction_error or qty_error or qty is None or qty <= 0:
            findings.append(_finding("FILL_INVALID", "inconclusive",
                                     direction_error or qty_error or "fill quantity must be positive",
                                     order_id=view["order_id"], ticker=view["ticker"]))
            continue
        fills.append(view)
    fills = dedupe(fills, lambda f: f["fill_id"], "fill")
    fills_by_order: dict[str, list[dict]] = {}
    for fill in fills:
        fills_by_order.setdefault(fill["order_id"], []).append(fill)

    positions: list[dict] = []
    for raw in snapshot.get("positions") or []:
        qty, qty_error = _decimal_view(raw, ("position_fp", "position"), signed=True)
        view = {"raw": raw, "ticker": _text(raw.get("ticker")), "qty": qty,
                "exchange_index": raw.get("exchange_index")}
        if not view["ticker"] or qty_error or qty is None or qty == 0:
            findings.append(_finding("POSITION_INVALID", "inconclusive",
                                     qty_error or "position requires ticker and non-zero signed quantity",
                                     ticker=view["ticker"]))
            continue
        view["direction"] = "yes" if qty > 0 else "no"
        view["key"] = _position_key(view["ticker"], view["exchange_index"])
        positions.append(view)
    positions = dedupe(positions, lambda p: p.get("key"), "position")
    positions_by_ticker: dict[str, list[dict]] = {}
    for position in positions:
        positions_by_ticker.setdefault(position["ticker"], []).append(position)

    def fill_evidence(order: dict) -> tuple[Decimal | None, bool, list[dict]]:
        oid = order["order_id"]
        coverage = (snapshot.get("fill_coverage") or {}).get(oid, "not_requested")
        order_fills = fills_by_order.get(oid) or []
        complete = coverage == "complete"
        if not complete:
            findings.append(_finding("FILLS_NOT_FETCHED", "inconclusive",
                                     "targeted fill evidence is absent or incomplete",
                                     order_id=oid, ticker=order["ticker"]))
        total = sum((f["qty"] for f in order_fills), Decimal("0"))
        for fill in order_fills:
            if fill["ticker"] != order["ticker"] or fill["direction"] != order["direction"]:
                findings.append(_finding("FILL_ORDER_MISMATCH", "critical",
                                         "fill ticker/direction does not match its order",
                                         order_id=oid, ticker=order["ticker"]))
        if complete and order["fill_qty"] is not None and total != order["fill_qty"]:
            findings.append(_finding("ORDER_FILL_COUNT_MISMATCH", "critical",
                                     "summed targeted fills differ from remote fill_count",
                                     order_id=oid, ticker=order["ticker"]))
        evidenced = total if complete else order["fill_qty"]
        return evidenced, complete, order_fills

    def select_position(order: dict, expected_direction: str) -> tuple[dict | None, list[dict]]:
        candidates = positions_by_ticker.get(order["ticker"]) or []
        idx = order["exchange_index"]
        if idx is not None:
            candidates = [p for p in candidates if _same_exchange_index(p["exchange_index"], idx)]
        elif len(candidates) > 1:
            findings.append(_finding("POSITION_SHARD_AMBIGUOUS", "inconclusive",
                                     "order lacks exchange_index and multiple position shards exist",
                                     order_id=order["order_id"], ticker=order["ticker"]))
            return None, candidates
        if not candidates:
            return None, []
        if len(candidates) > 1:
            findings.append(_finding("POSITION_DUPLICATE_SHARD", "inconclusive",
                                     "multiple position rows match one order shard",
                                     order_id=order["order_id"], ticker=order["ticker"]))
            return None, candidates
        position = candidates[0]
        if position["direction"] != expected_direction:
            findings.append(_finding("POSITION_DIRECTION_MISMATCH", "critical",
                                     "signed remote position opposes the expected direction",
                                     order_id=order["order_id"], ticker=order["ticker"],
                                     exchange_index=position["exchange_index"]))
        return position, candidates

    order_to_local: dict[str, list[int]] = {}
    used_position_keys: set[tuple[str, str]] = set()
    exposure_claims: list[dict] = []

    # A remote order can corroborate exactly one local trade.  In particular,
    # a closed duplicate row must never lend its fills/position to an open row.
    for field, code in (("kalshi_order_id", "DUPLICATE_LOCAL_ORDER_ID"),
                        ("client_order_id", "DUPLICATE_LOCAL_CLIENT_ORDER_ID")):
        identities: dict[str, list[int]] = {}
        for local in local_trades:
            identity = _text(local.get(field))
            if identity:
                identities.setdefault(identity, []).append(local.get("id"))
        for identity, trade_ids in identities.items():
            if len(set(trade_ids)) > 1:
                findings.append(_finding(
                    code, "critical", "multiple local trades share one order identity",
                    order_id=identity if field == "kalshi_order_id" else None,
                    client_order_id=identity if field == "client_order_id" else None,
                    ticker=next((t.get("ticker") for t in local_trades if t.get("id") == trade_ids[0]), None)))

    def check_position(order: dict, expected_direction: str, filled_qty: Decimal | None,
                       *, require_current: bool) -> dict | None:
        if not require_current:
            return None
        position, candidates = select_position(order, expected_direction)
        for candidate in candidates:
            if candidate.get("key"):
                used_position_keys.add(candidate["key"])
        if filled_qty is None:
            findings.append(_finding("FILLED_QUANTITY_UNKNOWN", "inconclusive",
                                     "cannot prove position quantity without complete fill evidence",
                                     order_id=order["order_id"], ticker=order["ticker"]))
            return position
        if filled_qty == 0:
            if position is not None:
                findings.append(_finding("POSITION_WITHOUT_FILLS", "critical",
                                         "non-zero position exists although targeted fills sum to zero",
                                         order_id=order["order_id"], ticker=order["ticker"]))
            return position
        if position is None:
            findings.append(_finding("POSITION_MISSING", "critical",
                                     "filled order has no correlating signed remote position",
                                     order_id=order["order_id"], ticker=order["ticker"]))
            return None
        if abs(position["qty"]) != filled_qty:
            findings.append(_finding("POSITION_QUANTITY_MISMATCH", "critical",
                                     "remote net quantity differs from attributed fills; shared-account activity requires human attribution",
                                     order_id=order["order_id"], ticker=order["ticker"],
                                     exchange_index=position["exchange_index"]))
        return position

    for local in local_trades:
        status = str(local.get("status") or "").strip().lower()
        is_open = status in OPEN_TRADE_STATUSES
        in_scope = is_open or include_closed
        source = str(local.get("source") or "")
        local_oid = _text(local.get("kalshi_order_id"))
        coid = _text(local.get("client_order_id"))
        # Unknown/legacy sources fail closed; explicit paper/synthetic rows
        # are exempt even when a mock transport assigned them a mock order ID.
        expects_remote = not _is_local_only_source(source)
        report = {
            "trade_id": local.get("id"), "ticker": local.get("ticker"),
            "side": _side(local.get("side")), "local_status": status,
            "scope": "open" if is_open else ("closed" if include_closed else "attribution_only"),
            "order_id": local_oid, "client_order_id": coid,
            "filled_contracts": None, "position_contracts": None,
            "classification": "OUT_OF_SCOPE", "finding_codes": [],
        }
        before = len(findings)
        order = None
        if expects_remote and in_scope:
            if _side(local.get("side")) is None:
                findings.append(_finding("LOCAL_SIDE_INVALID", "critical",
                                         "local trade side must be YES or NO",
                                         trade_id=local.get("id"), ticker=local.get("ticker")))
            if not local.get("signal_id"):
                findings.append(_finding("ORPHAN_TRADE", "critical", "trade has no correlating signal",
                                         trade_id=local.get("id"), ticker=local.get("ticker")))
            else:
                if str(local.get("signal_decision") or "").upper() != "BET":
                    findings.append(_finding("NON_BET_SIGNAL", "critical",
                                             "trade is not linked to an exact BET decision",
                                             trade_id=local.get("id"), ticker=local.get("ticker")))
                if _text(local.get("ticker")) != _text(local.get("signal_ticker")):
                    findings.append(_finding("SIGNAL_TICKER_MISMATCH", "critical",
                                             "trade and signal tickers differ",
                                             trade_id=local.get("id"), ticker=local.get("ticker")))
                if _side(local.get("side")) != _side(local.get("signal_side")):
                    findings.append(_finding("SIGNAL_SIDE_MISMATCH", "critical",
                                             "trade and signal sides differ",
                                             trade_id=local.get("id"), ticker=local.get("ticker")))
                if (_text(local.get("strategy_id")) and _text(local.get("signal_strategy"))
                        and local.get("strategy_id") != local.get("signal_strategy")):
                    findings.append(_finding("STRATEGY_MISMATCH", "critical",
                                             "trade and signal strategy IDs differ",
                                             trade_id=local.get("id"), ticker=local.get("ticker")))

        if expects_remote:
            by_id = by_oid.get(local_oid) if local_oid else None
            coid_matches = by_coid.get(coid) or [] if coid else []
            by_client = coid_matches[0] if len(coid_matches) == 1 else None
            if by_id and by_client and by_id["order_id"] != by_client["order_id"]:
                findings.append(_finding("ORDER_IDENTITY_CONFLICT", "critical",
                                         "order_id and client_order_id identify different remote orders",
                                         trade_id=local.get("id"), order_id=local_oid,
                                         client_order_id=coid, ticker=local.get("ticker")))
            order = by_id or by_client
            if order and local_oid and order["order_id"] != local_oid:
                findings.append(_finding("ORDER_ID_MISMATCH", "critical",
                                         "local kalshi_order_id differs from the client-ID match",
                                         trade_id=local.get("id"), order_id=local_oid,
                                         ticker=local.get("ticker")))
            if order and coid and order["client_order_id"] != coid:
                findings.append(_finding("CLIENT_ORDER_ID_MISMATCH", "critical",
                                         "remote and local client_order_id values differ",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         client_order_id=coid, ticker=local.get("ticker")))
            if order and not local_oid and in_scope:
                findings.append(_finding("LOCAL_ORDER_ID_MISSING", "critical",
                                         "local trade lacks the remote order_id needed for fill correlation",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         client_order_id=coid, ticker=local.get("ticker")))
            if order:
                order_to_local.setdefault(order["order_id"], []).append(local.get("id"))
                if order["ticker"] != local.get("ticker"):
                    findings.append(_finding("ORDER_TICKER_MISMATCH", "critical",
                                             "remote order ticker differs from local trade",
                                             trade_id=local.get("id"), order_id=order["order_id"],
                                             ticker=local.get("ticker")))
                if order["direction"] != _side(local.get("side")):
                    findings.append(_finding("ORDER_DIRECTION_MISMATCH", "critical",
                                             "remote order direction differs from local trade side",
                                             trade_id=local.get("id"), order_id=order["order_id"],
                                             ticker=local.get("ticker")))
            elif in_scope:
                code = "REMOTE_ORDER_MISSING" if is_open else "HISTORICAL_ORDER_MISSING"
                severity = "critical" if is_open else "inconclusive"
                findings.append(_finding(code, severity,
                                         "local demo trade has no corroborating remote order",
                                         trade_id=local.get("id"), order_id=local_oid,
                                         client_order_id=coid, ticker=local.get("ticker")))

        position = None
        filled_qty = None
        if order and in_scope:
            filled_qty, fills_complete, _order_fills = fill_evidence(order)
            report["filled_contracts"] = _quantity_text(filled_qty)
            local_qty, local_qty_error = _decimal_view(
                {"contracts": local.get("contracts")}, ("contracts",))
            if local_qty_error or local_qty is None or local_qty <= 0:
                findings.append(_finding("LOCAL_QUANTITY_INVALID", "critical",
                                         "local contracts must be a positive fixed-point quantity",
                                         trade_id=local.get("id"), ticker=local.get("ticker")))
                local_qty = None
            remote_size = order["initial_qty"]
            if remote_size is None and order["fill_qty"] is not None and order["remaining_qty"] is not None:
                remote_size = order["fill_qty"] + order["remaining_qty"]
            if local_qty is not None and remote_size is not None and local_qty != remote_size:
                findings.append(_finding("ORDER_SIZE_MISMATCH", "critical",
                                         "remote initial order size differs from local contracts",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         ticker=local.get("ticker")))
            elif local_qty is not None and remote_size is None:
                findings.append(_finding("ORDER_SIZE_UNKNOWN", "inconclusive",
                                         "remote initial size cannot be derived",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         ticker=local.get("ticker")))
            if status in FILLED_LOCAL_STATUSES or (
                    status in HISTORICAL_FILLED_LOCAL_STATUSES and include_closed):
                if filled_qty is None:
                    findings.append(_finding("FILLED_QUANTITY_UNKNOWN", "inconclusive",
                                             "filled local trade lacks complete quantity evidence",
                                             trade_id=local.get("id"), order_id=order["order_id"],
                                             ticker=local.get("ticker")))
                elif local_qty is not None and filled_qty != local_qty:
                    findings.append(_finding("FILL_QUANTITY_MISMATCH", "critical",
                                             "attributed fills differ from local executed contracts",
                                             trade_id=local.get("id"), order_id=order["order_id"],
                                             ticker=local.get("ticker")))
            if status in FILLED_LOCAL_STATUSES and order["status"] not in FILLED_REMOTE_STATUSES:
                findings.append(_finding("STATUS_MISMATCH", "critical",
                                         "local executed trade is not executed remotely",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         ticker=local.get("ticker")))
            elif status == "resting" and order["status"] in FILLED_REMOTE_STATUSES | CANCELED_REMOTE_STATUSES:
                findings.append(_finding("LOCAL_STATUS_STALE", "inconclusive",
                                         "local resting status is stale against remote order status",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         ticker=local.get("ticker")))
            if is_open and order["status"] in CANCELED_REMOTE_STATUSES:
                findings.append(_finding("REMOTE_ORDER_CANCELED", "critical",
                                         "local open trade is canceled remotely",
                                         trade_id=local.get("id"), order_id=order["order_id"],
                                         ticker=local.get("ticker")))
            position = check_position(order, _side(local.get("side")) or "unknown", filled_qty,
                                      require_current=is_open)
            if position:
                report["position_contracts"] = _quantity_text(position["qty"])
            if is_open:
                exposure_claims.append({
                    "ticker": order["ticker"], "exchange_index": order["exchange_index"],
                    "direction": _side(local.get("side")), "order_id": order["order_id"],
                    "qty": filled_qty, "working": filled_qty == 0,
                })
                if filled_qty and position and fills_complete:
                    if position["direction"] != _side(local.get("side")):
                        report["classification"] = "POSITION_DIRECTION_MISMATCH"
                    elif abs(position["qty"]) != filled_qty:
                        report["classification"] = "POSITION_QUANTITY_MISMATCH"
                    else:
                        report["classification"] = "POSITION_CORROBORATED"
                elif filled_qty == 0 and order["status"] in WORKING_REMOTE_STATUSES:
                    report["classification"] = "WORKING_ORDER_ONLY"
                else:
                    report["classification"] = "POSITION_UNPROVEN"
            else:
                exact_historical_fill = bool(
                    fills_complete and filled_qty is not None and local_qty is not None
                    and status in HISTORICAL_FILLED_LOCAL_STATUSES
                    and filled_qty == local_qty)
                if exact_historical_fill:
                    report["classification"] = "HISTORICAL_FILLS_CORROBORATED"
                elif fills_complete and filled_qty is not None:
                    report["classification"] = "HISTORICAL_ORDER_CORROBORATED"
                else:
                    report["classification"] = "HISTORICAL_EVIDENCE_UNPROVEN"
        elif order and not in_scope:
            # Attribution only: deliberately no signal, fill, or position check.
            report["classification"] = "CLOSED_ATTRIBUTION_ONLY"
        elif in_scope and expects_remote:
            report["classification"] = ("POSITION_UNPROVEN" if is_open
                                        else "HISTORICAL_EVIDENCE_MISSING")
        report["finding_codes"] = [f["code"] for f in findings[before:]]
        trade_reports.append(report)

    for oid, trade_ids in order_to_local.items():
        if len(set(trade_ids)) > 1:
            findings.append(_finding("REMOTE_ORDER_MULTIPLE_LOCAL_TRADES", "critical",
                                     "one remote order is claimed by multiple local trades",
                                     order_id=oid))

    # Remote active orders not attributable to ANY local row (including closed
    # attribution rows) are shared-account unknowns.  They block a clean verdict.
    for order in orders:
        oid = order["order_id"]
        if not oid or order_to_local.get(oid):
            continue
        filled_qty, _complete, _fills = fill_evidence(order)
        status = order["status"]
        active = status in WORKING_REMOTE_STATUSES or status in FILLED_REMOTE_STATUSES or bool(filled_qty)
        if not active:
            continue
        findings.append(_finding("UNRECORDED_REMOTE_ORDER", "critical",
                                 "active remote order has no local trade attribution; do not auto-offset",
                                 order_id=oid, client_order_id=order["client_order_id"],
                                 ticker=order["ticker"]))
        position = check_position(order, order["direction"] or "unknown", filled_qty,
                                  require_current=True)
        if position and position.get("key"):
            used_position_keys.add(position["key"])
        exposure_claims.append({
            "ticker": order["ticker"], "exchange_index": order["exchange_index"],
            "direction": order["direction"], "order_id": oid,
            "qty": filled_qty, "working": filled_qty == 0,
        })

    for position in positions:
        if position.get("key") not in used_position_keys:
            findings.append(_finding("UNATTRIBUTED_REMOTE_POSITION", "critical",
                                     "remote position has no attributed order; shared-account review required",
                                     ticker=position["ticker"], exchange_index=position["exchange_index"]))

    # Only exact same-ticker+shard opposition is unambiguous.  NO-A == YES-B is
    # never inferred across tickers without verified event rules.
    groups: dict[tuple[str, str], list[dict]] = {}
    for claim in exposure_claims:
        if claim["ticker"] and claim["direction"]:
            key = (claim["ticker"], str(claim["exchange_index"] if claim["exchange_index"] is not None else "unknown"))
            groups.setdefault(key, []).append(claim)
    for (ticker, idx), claims in groups.items():
        filled_directions = {c["direction"] for c in claims if c["qty"] is not None and c["qty"] > 0}
        working_directions = {c["direction"] for c in claims if c["qty"] == 0}
        if len(filled_directions) > 1:
            findings.append(_finding("OPPOSING_FILLED_DIRECTION", "critical",
                                     "same-ticker filled directions oppose; review only, never auto-hedge",
                                     ticker=ticker, exchange_index=idx))
        if len(working_directions) > 1:
            findings.append(_finding("OPPOSING_WORKING_ORDERS", "critical",
                                     "same-ticker resting directions oppose; review before any fill",
                                     ticker=ticker, exchange_index=idx))

    severity_counts = {level: sum(1 for f in findings if f["severity"] == level)
                       for level in ("info", "inconclusive", "critical")}
    if severity_counts["critical"]:
        status = "CRITICAL"
    elif severity_counts["inconclusive"] or not snapshot.get("complete", False):
        status = "INCONCLUSIVE"
    else:
        status = "COMPLETE"
    code_counts: dict[str, int] = {}
    for finding in findings:
        code_counts[finding["code"]] = code_counts.get(finding["code"], 0) + 1
    return {
        "schema": SCHEMA,
        "status": status,
        "read_only": True,
        "scope": "all_local_trades" if include_closed else "open_local_trades",
        "evidence_complete": bool(snapshot.get("complete")) and not severity_counts["inconclusive"],
        "summary": {
            "local_trades": len(local_trades),
            "remote_orders": len(orders), "remote_fills": len(fills),
            "remote_positions": len(positions), "findings": len(findings),
            "by_severity": severity_counts, "by_code": dict(sorted(code_counts.items())),
        },
        "findings": findings,
        "trades": trade_reports,
        "orders_emitted": 0,
        "cancel_orders_emitted": 0,
        "hedge_orders_emitted": 0,
        "db_writes": 0,
    }


def reconcile_account(client, db_path: str | Path, *, include_closed: bool = True,
                      max_pages: int = 25, page_limit: int = 200,
                      max_targeted_orders: int = 200,
                      check_consistency: bool = True) -> dict:
    """Open the DB mode=ro, hash it before/after, fetch GET-only evidence."""
    path = Path(db_path)
    before = sha256_file(path)
    conn = connect_readonly(path)
    try:
        local_trades = load_local_trades(conn)
    finally:
        conn.close()
    local_ids = [t.get("kalshi_order_id") for t in local_trades
                 if t.get("kalshi_order_id")
                 and not _is_local_only_source(str(t.get("source") or ""))]
    snapshot = fetch_snapshot(client, local_order_ids=local_ids, max_pages=max_pages,
                              page_limit=page_limit, max_targeted_orders=max_targeted_orders,
                              check_consistency=check_consistency)
    report = reconcile_snapshot(local_trades, snapshot, include_closed=include_closed)
    report["generated_at"] = _utc_now()
    report["exchange_snapshot_started_at"] = snapshot.get("started_at")
    report["exchange_snapshot_completed_at"] = snapshot.get("completed_at")
    report["account_snapshot_consistent"] = snapshot.get("account_snapshot_consistent")
    after = sha256_file(path)
    report["db"] = {"path": str(path.resolve()), "sha256_before": before,
                    "sha256_after": after, "unchanged": before == after}
    if before != after:
        report["status"] = "CRITICAL"
        report["findings"].append(_finding("DB_CHANGED_DURING_AUDIT", "critical",
                                           "read-only DB hash changed during reconciliation"))
        report["evidence_complete"] = False
        report["summary"]["findings"] += 1
        report["summary"]["by_severity"]["critical"] += 1
        code_counts = report["summary"]["by_code"]
        code_counts["DB_CHANGED_DURING_AUDIT"] = code_counts.get("DB_CHANGED_DURING_AUDIT", 0) + 1
    return report


def exit_code(report: dict) -> int:
    """0 only for COMPLETE; 1 for CRITICAL; 2 for INCONCLUSIVE."""
    return {"COMPLETE": 0, "CRITICAL": 1, "INCONCLUSIVE": 2}.get(report.get("status"), 2)
