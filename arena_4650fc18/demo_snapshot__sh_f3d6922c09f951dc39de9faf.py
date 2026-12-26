"""Collect a read-only Kalshi DEMO market and portfolio snapshot.

This module deliberately has no order, cancel, replace, or account-mutation
path.  It uses the canonical demo-only client, records every request as GET,
and preserves raw API responses in the Actions artifact.  Compact JSONL issue
comments are provided for reviewers who cannot download Actions artifacts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Iterable
from urllib.parse import quote, urlencode

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SCHEMA_VERSION = 2
PRICE_FIELDS = (
    "yes_bid_dollars", "yes_ask_dollars", "no_bid_dollars", "no_ask_dollars",
    "last_price_dollars", "previous_yes_bid_dollars", "previous_yes_ask_dollars",
    "previous_price_dollars", "notional_value_dollars", "settlement_value_dollars",
)
QUOTE_SIZE_FIELDS = (
    "yes_bid_size_fp", "yes_ask_size_fp", "no_bid_size_fp", "no_ask_size_fp",
    "volume_fp", "volume_24h_fp", "open_interest_fp",
)
MARKET_TIME_FIELDS = (
    "created_time", "updated_time", "open_time", "close_time",
    "latest_expiration_time", "occurrence_datetime", "settlement_ts",
)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def _decimal(value: Any) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = Decimal(str(value).strip())
    except (InvalidOperation, TypeError, ValueError):
        return None
    return result if result.is_finite() else None


def _money(value: Decimal | None) -> str | None:
    return None if value is None else f"{value:.6f}"


def _compact_json(value: Any) -> str:
    # Keep Unicode as UTF-8 in issue bodies.  GitHub's comment transport can
    # otherwise turn a JSON \uXXXX escape into an invalid backslash escape.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str, ensure_ascii=False)


def _new_snapshot(now: datetime) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "snapshot_id": "demo-" + now.strftime("%Y%m%dT%H%M%SZ"),
        "collected_at_utc": _iso(now),
        "source": "Kalshi DEMO REST via canonical demo-only client",
        "demo_only": True,
        "orders_placed": 0,
        "authenticated": False,
        "api_calls": [],
        "warnings": [],
        "exchange_status": None,
        "portfolio": {
            "balance": None,
            "current_positions": {"event_positions": [], "market_positions": [], "pages": [], "truncated": False},
            "traded_positions": {"event_positions": [], "market_positions": [], "pages": [], "truncated": False},
            "resting_orders": {"rows": [], "pages": [], "truncated": False},
            "executed_orders": {"rows": [], "pages": [], "truncated": False},
            "canceled_orders": {"rows": [], "pages": [], "truncated": False},
            "settlements": {"rows": [], "pages": [], "truncated": False},
        },
        "markets": {
            "rows": [], "pages": [], "count": 0, "truncated": False, "by_category": {},
            "position_details": [], "position_detail_pages": [], "position_details_truncated": False,
        },
        "summary": {},
    }


def _warn(snapshot: dict[str, Any], warning: dict[str, Any]) -> None:
    snapshot["warnings"].append(warning)


def _safe_error(exc: Exception, secrets: tuple[str, ...]) -> dict[str, Any]:
    text = f"{type(exc).__name__}: {exc}"[:500]
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[redacted]")
    # Defense in depth: never emit PEM armor or authentication headers even if
    # an transport exception accidentally includes them.
    for marker in ("-----BEGIN", "KALSHI-ACCESS-SIGNATURE", "KALSHI-ACCESS-KEY"):
        if marker in text:
            text = text.split(marker, 1)[0] + "[redacted authentication material]"
    status = getattr(exc, "status", None)
    return {
        "error_type": type(exc).__name__,
        "http_status": status if isinstance(status, int) else None,
        "error": text,
    }


def _get(client: Any, path: str, *, signed: bool, snapshot: dict[str, Any],
         secrets: tuple[str, ...]) -> dict[str, Any] | None:
    """Issue one explicitly GET request; never accept a caller-supplied method."""
    snapshot["api_calls"].append({"method": "GET", "path": path, "signed": signed})
    try:
        payload = client.request("GET", path, signed=signed)
    except Exception as exc:
        _warn(snapshot, {
            "type": "endpoint_error", "endpoint": path.split("?", 1)[0],
            **_safe_error(exc, secrets),
        })
        return None
    if not isinstance(payload, dict):
        _warn(snapshot, {"type": "invalid_response", "endpoint": path.split("?", 1)[0]})
        return None
    return payload


def _page_path(base: str, params: dict[str, Any]) -> str:
    clean = {key: value for key, value in params.items() if value is not None and value != ""}
    query = urlencode(clean)
    return base + (("?" + query) if query else "")


def _category(market: dict[str, Any]) -> str:
    """Heuristic grouping only; never treat it as official event provenance."""
    supplied = market.get("category") or market.get("league")
    if supplied:
        return str(supplied)
    value = " ".join(str(market.get(key) or "") for key in ("series_ticker", "event_ticker", "ticker")).upper()
    prefixes = [
        ("KXNCAAM", "NCAA Men's Basketball"), ("KXNCAAW", "NCAA Women's Basketball"),
        ("KXNCAAF", "NCAA Football"), ("KXNBA", "NBA"), ("KXNRA", "NBA"),
        ("KXNFL", "NFL"), ("KXMVE", "Multivariate"),
        ("KXPRECIP", "Weather"), ("KXHIGH", "Weather"), ("KXLOW", "Weather"),
        ("KXWIND", "Weather"), ("KXTEMP", "Weather"), ("KXWEATHER", "Weather"),
        ("KXBTC", "Crypto"), ("KXETH", "Crypto"), ("KXCRYPTO", "Crypto"),
        ("KXPRES", "Elections/Politics"), ("KXPRIM", "Elections/Politics"),
        ("KXGOV", "Elections/Politics"), ("KXCONGRESS", "Elections/Politics"),
        ("KXSEN", "Elections/Politics"), ("KXHOUSE", "Elections/Politics"),
        ("KXGOLD", "Commodities"), ("KXOIL", "Commodities"), ("KXCOMMODITY", "Commodities"),
        ("KXFED", "Economics"), ("KXCPI", "Economics"), ("KXJOBS", "Economics"),
        ("KXGDP", "Economics"), ("KXNFP", "Economics"), ("KXECON", "Economics"),
        ("KXSPX", "Finance"), ("KXINX", "Finance"), ("KXSP500", "Finance"),
        ("KX10Y", "Finance"), ("KXTREASURY", "Finance"), ("KXFINANCE", "Finance"),
        ("KXAIM", "Tech/Science"), ("KXTECH", "Tech/Science"), ("KXSCI", "Tech/Science"),
        ("KXAI", "Tech/Science"), ("KXPERP", "Perps"), ("KXINVEST", "Invest"),
    ]
    for prefix, category in prefixes:
        if prefix in value:
            return category
    return "Other"


def _seconds_to_close(close_time: Any, now: datetime) -> int | None:
    if close_time is None:
        return None
    try:
        if isinstance(close_time, (int, float)):
            close = datetime.fromtimestamp(float(close_time), tz=timezone.utc)
        else:
            close = datetime.fromisoformat(str(close_time).replace("Z", "+00:00"))
            if close.tzinfo is None:
                close = close.replace(tzinfo=timezone.utc)
        return round((close - now).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return None


def _market_row(market: dict[str, Any], now: datetime, snapshot: dict[str, Any]) -> dict[str, Any]:
    row: dict[str, Any] = {
        "ticker": market.get("ticker"),
        "event_ticker": market.get("event_ticker"),
        "series_ticker": market.get("series_ticker"),
        "market_type": market.get("market_type"),
        "title": market.get("title"),
        "subtitle": market.get("subtitle"),
        "yes_sub_title": market.get("yes_sub_title"),
        "no_sub_title": market.get("no_sub_title"),
        "status": market.get("status"),
        "result": market.get("result"),
        "can_close_early": market.get("can_close_early"),
        "category": _category(market),
        "category_basis": "heuristic ticker/event title; not official provenance",
        "exchange_index": market.get("exchange_index"),
        "source": "position_detail" if market.get("_snapshot_position_detail") else "open_list",
    }
    for field in PRICE_FIELDS + QUOTE_SIZE_FIELDS + MARKET_TIME_FIELDS:
        row[field] = market.get(field)
    row["seconds_to_close"] = _seconds_to_close(market.get("close_time"), now)
    # The current API's suffixed fields are authoritative dollar strings.  Do
    # not guess the units of legacy unsuffixed numeric fields.
    for field in ("yes_bid_dollars", "yes_ask_dollars", "no_bid_dollars", "no_ask_dollars", "last_price_dollars"):
        value = _decimal(market.get(field))
        if market.get(field) is not None and (value is None or not Decimal(0) <= value <= Decimal(1)):
            _warn(snapshot, {"type": "invalid_price", "ticker": row["ticker"], "field": field,
                             "value": str(market.get(field))[:80]})
    bid = _decimal(market.get("yes_bid_dollars"))
    ask = _decimal(market.get("yes_ask_dollars"))
    if bid is not None and ask is not None and Decimal(0) <= bid <= ask <= Decimal(1):
        row["mid_usd"] = f"{(bid + ask) / Decimal(2):.4f}"
    else:
        row["mid_usd"] = None
    return row


def _dedupe(rows: list[dict[str, Any]], key_fn: Callable[[dict[str, Any]], Any],
            label: str, snapshot: dict[str, Any]) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    seen: dict[Any, dict[str, Any]] = {}
    for row in rows:
        key = key_fn(row)
        if key in seen:
            if seen[key] != row:
                _warn(snapshot, {"type": "conflicting_duplicate", "dataset": label, "key": str(key)[:200]})
            continue
        seen[key] = row
        output.append(row)
    return output


def _row_identity(row: dict[str, Any]) -> str:
    return _compact_json(row)


def _collect_markets(client: Any, snapshot: dict[str, Any], *, page_size: int,
                     max_pages: int, max_markets: int, secrets: tuple[str, ...], now: datetime) -> None:
    cursor: str | None = None
    seen_cursors: set[str] = set()
    pages: list[dict[str, Any]] = []
    raw_rows: list[dict[str, Any]] = []
    truncated = False
    for page_number in range(max_pages):
        path = _page_path("/markets", {
            "status": "open", "limit": page_size, "cursor": cursor, "mve_filter": "exclude",
        })
        payload = _get(client, path, signed=False, snapshot=snapshot, secrets=secrets)
        if payload is None:
            truncated = True
            break
        pages.append({"path": path, "payload": payload})
        page_rows = payload.get("markets")
        if not isinstance(page_rows, list):
            _warn(snapshot, {"type": "invalid_response", "endpoint": "GET /markets"})
            truncated = True
            break
        raw_rows.extend(row for row in page_rows if isinstance(row, dict))
        next_cursor = payload.get("cursor") or payload.get("next_cursor") or ""
        if not next_cursor:
            cursor = ""
            break
        if next_cursor in seen_cursors or next_cursor == cursor:
            _warn(snapshot, {"type": "pagination_loop", "endpoint": "GET /markets"})
            truncated = True
            break
        seen_cursors.add(next_cursor)
        cursor = str(next_cursor)
        if len(raw_rows) >= max_markets:
            truncated = True
            break
    else:
        truncated = bool(cursor)
    raw_rows = raw_rows[:max_markets]
    rows = _dedupe(raw_rows, lambda row: row.get("ticker") or _row_identity(row), "market", snapshot)
    normalized = [_market_row(row, now, snapshot) for row in rows]
    snapshot["markets"].update({
        "rows": normalized, "pages": pages, "count": len(normalized), "truncated": truncated,
        "by_category": {},
    })
    for row in normalized:
        category = row["category"]
        snapshot["markets"]["by_category"][category] = snapshot["markets"]["by_category"].get(category, 0) + 1


def _collect_position_pages(client: Any, snapshot: dict[str, Any], *, label: str,
                            count_filter: str, settlement_status: str, limit: int,
                            max_pages: int, secrets: tuple[str, ...]) -> dict[str, Any]:
    cursor: str | None = None
    seen_cursors: set[str] = set()
    pages: list[dict[str, Any]] = []
    event_rows: list[dict[str, Any]] = []
    market_rows: list[dict[str, Any]] = []
    truncated = False
    for _ in range(max_pages):
        path = _page_path("/portfolio/positions", {
            "count_filter": count_filter, "settlement_status": settlement_status,
            "limit": limit, "cursor": cursor,
        })
        payload = _get(client, path, signed=True, snapshot=snapshot, secrets=secrets)
        if payload is None:
            truncated = True
            break
        pages.append({"path": path, "payload": payload})
        event_page = payload.get("event_positions", [])
        market_page = payload.get("market_positions", [])
        if not isinstance(event_page, list) or not isinstance(market_page, list):
            _warn(snapshot, {"type": "invalid_response", "endpoint": "GET /portfolio/positions"})
            truncated = True
            break
        event_rows.extend(row for row in event_page if isinstance(row, dict))
        market_rows.extend(row for row in market_page if isinstance(row, dict))
        next_cursor = payload.get("cursor") or ""
        if not next_cursor:
            cursor = ""
            break
        if next_cursor in seen_cursors or next_cursor == cursor:
            _warn(snapshot, {"type": "pagination_loop", "endpoint": "GET /portfolio/positions"})
            truncated = True
            break
        seen_cursors.add(next_cursor)
        cursor = str(next_cursor)
    else:
        truncated = bool(cursor)
    event_rows = _dedupe(
        event_rows,
        lambda row: row.get("event_ticker") or _row_identity(row),
        label + ".event_positions", snapshot,
    )
    market_rows = _dedupe(
        market_rows,
        lambda row: (row.get("ticker"), row.get("exchange_index"), row.get("subaccount_number"))
        if row.get("ticker") else _row_identity(row),
        label + ".market_positions", snapshot,
    )
    return {"event_positions": event_rows, "market_positions": market_rows,
            "pages": pages, "truncated": truncated}


def _collect_simple_pages(client: Any, snapshot: dict[str, Any], *, label: str,
                          base: str, params: dict[str, Any], rows_key: str,
                          limit: int, max_pages: int, secrets: tuple[str, ...],
                          key_fn: Callable[[dict[str, Any]], Any]) -> dict[str, Any]:
    cursor: str | None = None
    seen_cursors: set[str] = set()
    pages: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    truncated = False
    for _ in range(max_pages):
        query = dict(params)
        query.update({"limit": limit, "cursor": cursor})
        path = _page_path(base, query)
        payload = _get(client, path, signed=True, snapshot=snapshot, secrets=secrets)
        if payload is None:
            truncated = True
            break
        pages.append({"path": path, "payload": payload})
        page_rows = payload.get(rows_key)
        if not isinstance(page_rows, list):
            _warn(snapshot, {"type": "invalid_response", "endpoint": base})
            truncated = True
            break
        rows.extend(row for row in page_rows if isinstance(row, dict))
        next_cursor = payload.get("cursor") or ""
        if not next_cursor:
            cursor = ""
            break
        if next_cursor in seen_cursors or next_cursor == cursor:
            _warn(snapshot, {"type": "pagination_loop", "endpoint": base})
            truncated = True
            break
        seen_cursors.add(next_cursor)
        cursor = str(next_cursor)
    else:
        truncated = bool(cursor)
    return {"rows": _dedupe(rows, key_fn, label, snapshot), "pages": pages, "truncated": truncated}


def _collect_position_details(client: Any, snapshot: dict[str, Any], *, tickers: Iterable[str],
                              max_details: int, secrets: tuple[str, ...], now: datetime,
                              delay_s: float = 0.05) -> None:
    unique_tickers = list(dict.fromkeys(ticker for ticker in tickers if ticker))
    details: list[dict[str, Any]] = []
    pages: list[dict[str, Any]] = []
    truncated = len(unique_tickers) > max_details
    for ticker in unique_tickers[:max_details]:
        path = "/markets/" + quote(str(ticker), safe="")
        payload = _get(client, path, signed=False, snapshot=snapshot, secrets=secrets)
        if payload is not None:
            pages.append({"path": path, "payload": payload})
            market = payload.get("market")
            if isinstance(market, dict):
                market = dict(market)
                market["_snapshot_position_detail"] = True
                details.append(_market_row(market, now, snapshot))
            else:
                _warn(snapshot, {"type": "invalid_response", "endpoint": "GET /markets/{ticker}", "ticker": ticker})
                truncated = True
        else:
            truncated = True
        if delay_s:
            time.sleep(delay_s)
    snapshot["markets"].update({
        "position_details": details, "position_detail_pages": pages,
        "position_details_truncated": truncated,
        "position_detail_ticker_count": len(unique_tickers),
        "position_detail_attempted_count": min(len(unique_tickers), max_details),
    })


def _money_total(rows: Iterable[dict[str, Any]], field: str) -> str | None:
    values = [_decimal(row.get(field)) for row in rows]
    values = [value for value in values if value is not None]
    if not values:
        return None
    return _money(sum(values, Decimal(0)))


def _balance_summary(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        return {"status": "unavailable"}
    result: dict[str, Any] = {"status": "unverified", "subcent_tolerance_dollars": "0.010000"}
    pair_statuses: list[str] = []
    available_pairs = 0
    for prefix in ("balance", "portfolio_value"):
        cents = _decimal(raw.get(prefix))
        dollars = _decimal(raw.get(prefix + "_dollars"))
        result[prefix + "_cents"] = raw.get(prefix)
        result[prefix + "_dollars"] = raw.get(prefix + "_dollars")
        derived = cents / Decimal(100) if cents is not None else None
        result[prefix + "_from_cents_dollars"] = _money(derived)
        if derived is not None and dollars is not None:
            available_pairs += 1
            difference = dollars - derived
            result[prefix + "_difference_dollars"] = _money(difference)
            if difference == 0:
                pair_statuses.append("consistent")
            elif abs(difference) < Decimal("0.010000"):
                pair_statuses.append("subcent_rounding_difference")
            else:
                pair_statuses.append("inconsistent")
        elif derived is not None or dollars is not None:
            pair_statuses.append("unverified")
    if "inconsistent" in pair_statuses:
        result["status"] = "inconsistent"
    elif "subcent_rounding_difference" in pair_statuses:
        result["status"] = "subcent_rounding_difference"
    elif available_pairs and all(status == "consistent" for status in pair_statuses):
        result["status"] = "consistent"
    return result


def _coverage(rows: list[dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {
        "count": len(rows),
        "unique_tickers": len({row.get("ticker") for row in rows if row.get("ticker")}),
    }
    for field in ("yes_bid_dollars", "yes_ask_dollars", "last_price_dollars", "mid_usd", "close_time"):
        result[field + "_present"] = sum(row.get(field) is not None for row in rows)
    valid_bid = 0
    for row in rows:
        value = _decimal(row.get("yes_bid_dollars"))
        if value is not None and Decimal(0) <= value <= Decimal(1):
            valid_bid += 1
    result["valid_yes_bid"] = valid_bid
    return result


def _finalize(snapshot: dict[str, Any]) -> None:
    portfolio = snapshot["portfolio"]
    current = portfolio["current_positions"]
    traded = portfolio["traded_positions"]
    markets = snapshot["markets"]
    details = markets["position_details"]
    category_coverage: dict[str, dict[str, Any]] = {}
    status_counts: dict[str, int] = {}
    settlement_results: dict[str, int] = {}
    for row in markets["rows"]:
        category = row.get("category") or "Other"
        category_coverage.setdefault(category, []).append(row)
        status = str(row.get("status") or "unknown")
        status_counts[status] = status_counts.get(status, 0) + 1
    for row in portfolio["settlements"]["rows"]:
        result = str(row.get("market_result") or "unknown")
        settlement_results[result] = settlement_results.get(result, 0) + 1
    current_tickers = {row.get("ticker") for row in current["market_positions"] if row.get("ticker")}
    detail_tickers = {row.get("ticker") for row in details if row.get("ticker")}
    close_times = sorted(row["close_time"] for row in markets["rows"] if row.get("close_time"))
    orders = portfolio["resting_orders"]["rows"]
    client_ids = [str(row.get("client_order_id")).strip() for row in orders if row.get("client_order_id") is not None and str(row.get("client_order_id")).strip()]
    order_ids = [str(row.get("order_id")).strip() for row in orders if row.get("order_id") is not None and str(row.get("order_id")).strip()]
    position_signs = {"positive": 0, "negative": 0, "zero": 0, "missing": 0}
    for row in current["market_positions"]:
        value = _decimal(row.get("position_fp"))
        if value is None:
            position_signs["missing"] += 1
        elif value > 0:
            position_signs["positive"] += 1
        elif value < 0:
            position_signs["negative"] += 1
        else:
            position_signs["zero"] += 1
    summary = {
        "market_count": markets["count"],
        "position_detail_count": len(details),
        "position_detail_ticker_count": markets.get("position_detail_ticker_count", 0),
        "position_detail_attempted_count": markets.get("position_detail_attempted_count", 0),
        "position_details_truncated": markets["position_details_truncated"],
        "current_event_position_count": len(current["event_positions"]),
        "current_market_position_count": len(current["market_positions"]),
        "traded_event_position_count": len(traded["event_positions"]),
        "traded_market_position_count": len(traded["market_positions"]),
        "resting_order_count": len(orders),
        "resting_orders_missing_client_id_count": len(orders) - len(client_ids),
        "resting_orders_duplicate_client_id_count": len(client_ids) - len(set(client_ids)),
        "resting_orders_missing_order_id_count": len(orders) - len(order_ids),
        "resting_orders_duplicate_order_id_count": len(order_ids) - len(set(order_ids)),
        "executed_order_count": len(portfolio["executed_orders"]["rows"]),
        "canceled_order_count": len(portfolio["canceled_orders"]["rows"]),
        "current_position_sign_counts": position_signs,
        "settlement_count": len(portfolio["settlements"]["rows"]),
        "current_event_exposure_dollars": _money_total(current["event_positions"], "event_exposure_dollars"),
        "current_market_exposure_dollars": _money_total(current["market_positions"], "market_exposure_dollars"),
        "traded_event_realized_pnl_dollars": _money_total(traded["event_positions"], "realized_pnl_dollars"),
        "traded_market_realized_pnl_dollars": _money_total(traded["market_positions"], "realized_pnl_dollars"),
        "categories": markets["by_category"],
        "market_quote_coverage": _coverage(markets["rows"]),
        "category_quote_coverage": {key: _coverage(value) for key, value in category_coverage.items()},
        "position_detail_quote_coverage": _coverage(details),
        "current_position_detail_coverage": {
            "current_tickers": len(current_tickers),
            "with_details": len(current_tickers & detail_tickers),
            "missing_details": len(current_tickers - detail_tickers),
        },
        "market_status_counts": status_counts,
        "close_time_min": close_times[0] if close_times else None,
        "close_time_max": close_times[-1] if close_times else None,
        "settlement_result_counts": settlement_results,
        "api_call_count": len(snapshot["api_calls"]),
        "get_only": all(call.get("method") == "GET" for call in snapshot["api_calls"]),
        "warnings_count": len(snapshot["warnings"]),
        "balance": _balance_summary(portfolio["balance"]),
    }
    collection_parts = [markets["truncated"], markets["position_details_truncated"],
                        current["truncated"], traded["truncated"],
                        portfolio["resting_orders"]["truncated"], portfolio["executed_orders"]["truncated"],
                        portfolio["canceled_orders"]["truncated"], portfolio["settlements"]["truncated"]]
    endpoint_errors = [warning for warning in snapshot["warnings"]
                       if warning.get("type") in {"endpoint_error", "client_error", "invalid_response", "pagination_loop"}]
    summary["endpoint_error_count"] = len(endpoint_errors)
    summary["collection_complete"] = not any(collection_parts) and not endpoint_errors
    snapshot["summary"] = summary


def collect_snapshot(client: Any, *, page_size: int = 1000, max_pages: int = 20,
                     max_markets: int = 5000, portfolio_limit: int = 1000,
                     max_portfolio_pages: int = 10, max_held_details: int = 300,
                     secrets: tuple[str, ...] = (), now: datetime | None = None,
                     request_delay_s: float = 0.05, include_traded_details: bool = False,
                     include_order_history: bool = False) -> dict[str, Any]:
    """Collect independent read-only endpoints and return a JSON-safe snapshot."""
    now = now or _now()
    snapshot = _new_snapshot(now)

    status = _get(client, "/exchange/status", signed=False, snapshot=snapshot, secrets=secrets)
    snapshot["exchange_status"] = status
    balance = _get(client, "/portfolio/balance", signed=True, snapshot=snapshot, secrets=secrets)
    if balance is not None:
        snapshot["authenticated"] = True
        snapshot["portfolio"]["balance"] = balance

    snapshot["portfolio"]["current_positions"] = _collect_position_pages(
        client, snapshot, label="current_positions", count_filter="position",
        settlement_status="unsettled", limit=portfolio_limit,
        max_pages=max_portfolio_pages, secrets=secrets,
    )
    snapshot["portfolio"]["traded_positions"] = _collect_position_pages(
        client, snapshot, label="traded_positions", count_filter="total_traded",
        settlement_status="all", limit=portfolio_limit,
        max_pages=max_portfolio_pages, secrets=secrets,
    )
    snapshot["portfolio"]["resting_orders"] = _collect_simple_pages(
        client, snapshot, label="resting_orders", base="/portfolio/orders",
        params={"status": "resting"}, rows_key="orders", limit=portfolio_limit,
        max_pages=max_portfolio_pages, secrets=secrets,
        key_fn=lambda row: row.get("order_id") or _row_identity(row),
    )
    if include_order_history:
        for status, key in (("executed", "executed_orders"), ("canceled", "canceled_orders")):
            snapshot["portfolio"][key] = _collect_simple_pages(
                client, snapshot, label=key, base="/portfolio/orders", params={"status": status},
                rows_key="orders", limit=portfolio_limit, max_pages=max_portfolio_pages,
                secrets=secrets, key_fn=lambda row: row.get("order_id") or _row_identity(row),
            )
    snapshot["portfolio"]["settlements"] = _collect_simple_pages(
        client, snapshot, label="settlements", base="/portfolio/settlements", params={},
        rows_key="settlements", limit=portfolio_limit, max_pages=max_portfolio_pages,
        secrets=secrets, key_fn=lambda row: (row.get("ticker"), row.get("settled_time"))
        if row.get("ticker") else _row_identity(row),
    )

    _collect_markets(client, snapshot, page_size=page_size, max_pages=max_pages,
                     max_markets=max_markets, secrets=secrets, now=now)
    current = snapshot["portfolio"]["current_positions"]
    traded = snapshot["portfolio"]["traded_positions"]
    orders = snapshot["portfolio"]["resting_orders"]["rows"]
    tickers = ([row.get("ticker") for row in current["market_positions"]]
               + [row.get("ticker") for row in orders])
    if include_traded_details:
        tickers += [row.get("ticker") for row in traded["market_positions"]]
    _collect_position_details(client, snapshot, tickers=tickers, max_details=max_held_details,
                              secrets=secrets, now=now, delay_s=request_delay_s)
    _finalize(snapshot)
    return snapshot


def _chunks(lines: list[str], limit: int = 35000) -> list[str]:
    chunks: list[str] = []
    current = ""
    for line in lines:
        if len(line) > limit:
            raise ValueError("compact JSONL row exceeds comment chunk limit")
        addition = line if not current else "\n" + line
        if current and len(current) + len(addition) > limit:
            chunks.append(current)
            current = line
        else:
            current += addition
    if current:
        chunks.append(current)
    return chunks or [""]


def _compact_market(row: dict[str, Any]) -> dict[str, Any]:
    fields = (
        "ticker", "event_ticker", "series_ticker", "market_type", "title", "status", "result",
        "category", "close_time", "seconds_to_close", "updated_time", "source",
        *PRICE_FIELDS, *QUOTE_SIZE_FIELDS, "mid_usd",
    )
    result = {field: row.get(field) for field in fields if row.get(field) is not None}
    if row.get("title") and len(str(row["title"])) > 400:
        result["title"] = str(row["title"])[:400] + "..."
    return result


def _compact_position(row: dict[str, Any]) -> dict[str, Any]:
    fields = (
        "ticker", "event_ticker", "exchange_index", "subaccount_number", "position_fp",
        "total_traded_dollars", "market_exposure_dollars", "realized_pnl_dollars", "fees_paid_dollars",
        "last_updated_ts", "total_cost_dollars", "total_cost_shares_fp", "event_exposure_dollars",
    )
    return {field: row.get(field) for field in fields if row.get(field) is not None}


def _hash_id(value: Any) -> str | None:
    if value is None or not str(value).strip():
        return None
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()


def _compact_order(row: dict[str, Any]) -> dict[str, Any]:
    fields = (
        "ticker", "status", "action", "side", "outcome_side", "book_side", "type",
        "yes_price_dollars", "no_price_dollars", "fill_count_fp", "remaining_count_fp", "initial_count_fp",
        "taker_fill_cost_dollars", "maker_fill_cost_dollars", "taker_fees_dollars", "maker_fees_dollars",
        "created_time", "last_update_time", "expiration_time", "exchange_index", "subaccount_number",
    )
    result = {field: row.get(field) for field in fields if row.get(field) is not None}
    result["order_id_sha256"] = _hash_id(row.get("order_id"))
    result["client_order_id_sha256"] = _hash_id(row.get("client_order_id"))
    result["order_id_present"] = bool(row.get("order_id"))
    result["client_order_id_present"] = bool(row.get("client_order_id"))
    return {key: value for key, value in result.items() if value is not None}


def _compact_settlement(row: dict[str, Any]) -> dict[str, Any]:
    fields = (
        "ticker", "event_ticker", "exchange_index", "market_result", "yes_count_fp", "no_count_fp",
        "yes_total_cost_dollars", "no_total_cost_dollars", "revenue", "settled_time", "fee_cost", "value",
    )
    return {field: row.get(field) for field in fields if row.get(field) is not None}


def _summary_body(snapshot: dict[str, Any]) -> str:
    s = snapshot["summary"]
    balance = s.get("balance", {})
    lines = [
        f"## Kalshi DEMO read-only snapshot `{snapshot['snapshot_id']}`",
        "",
        f"Collected: `{snapshot['collected_at_utc']}`  ",
        f"Authenticated: **{snapshot['authenticated']}**; orders placed: **{snapshot['orders_placed']}**  ",
        f"Open markets: **{s.get('market_count', 0)}**; position details: **{s.get('position_detail_count', 0)}**  ",
        f"Current event/market positions: **{s.get('current_event_position_count', 0)}/{s.get('current_market_position_count', 0)}**; "
        f"traded event/market positions: **{s.get('traded_event_position_count', 0)}/{s.get('traded_market_position_count', 0)}**  ",
        f"Resting orders: **{s.get('resting_order_count', 0)}**; executed/canceled: **{s.get('executed_order_count', 0)}/{s.get('canceled_order_count', 0)}**; settlements: **{s.get('settlement_count', 0)}**  ",
        f"Collection complete: **{s.get('collection_complete', False)}**  ",
        "",
        "DEMO values only. Current-holdings and all-traded position views are separate; "
        "no combined PnL or order authorization is inferred. Sub-cent balance differences are review flags, not settlement evidence.",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Balance USD (API field) | {balance.get('balance_dollars')} |",
        f"| Balance integer cents (API field) | {balance.get('balance_cents')} |",
        f"| Balance cents -> USD | {balance.get('balance_from_cents_dollars')} |",
        f"| Balance cents/dollars difference | {balance.get('balance_difference_dollars')} |",
        f"| Portfolio value USD (API field) | {balance.get('portfolio_value_dollars')} |",
        f"| Portfolio integer cents (API field) | {balance.get('portfolio_value_cents')} |",
        f"| Portfolio cents -> USD | {balance.get('portfolio_value_from_cents_dollars')} |",
        f"| Portfolio cents/dollars difference | {balance.get('portfolio_value_difference_dollars')} |",
        f"| Balance cents/dollars consistency | {balance.get('status')} |",
        f"| Open-market quote coverage (bid/ask/last) | {s.get('market_quote_coverage', {}).get('yes_bid_dollars_present', 0)}/{s.get('market_quote_coverage', {}).get('yes_ask_dollars_present', 0)}/{s.get('market_quote_coverage', {}).get('last_price_dollars_present', 0)} of {s.get('market_count', 0)} |",
        f"| Current position details missing | {s.get('current_position_detail_coverage', {}).get('missing_details', 0)} |",
        f"| Resting orders missing/duplicate client IDs | {s.get('resting_orders_missing_client_id_count', 0)}/{s.get('resting_orders_duplicate_client_id_count', 0)} |",
        f"| Current event exposure USD | {s.get('current_event_exposure_dollars')} |",
        f"| Current market exposure USD | {s.get('current_market_exposure_dollars')} |",
        f"| Traded event realized PnL USD | {s.get('traded_event_realized_pnl_dollars')} |",
        f"| Traded market realized PnL USD | {s.get('traded_market_realized_pnl_dollars')} |",
        "",
        "### Markets by heuristic category",
        "",
        "```json",
        json.dumps(s.get("categories", {}), sort_keys=True, ensure_ascii=False),
        "```",
        "",
        "### Quote coverage by heuristic category",
        "",
        "```json",
        json.dumps(s.get("category_quote_coverage", {}), sort_keys=True, ensure_ascii=False),
        "```",
        "",
        "Full raw responses are in the Actions artifact. JSONL comments contain compact normalized rows; "
        "order account/client identifiers are hashed or omitted. Price fields ending `_dollars` are fixed-point dollar strings.",
    ]
    if snapshot.get("workflow_run_url"):
        lines.extend(["", f"Workflow: {snapshot['workflow_run_url']}"])
    return "\n".join(lines) + "\n"


def issue_bodies(snapshot: dict[str, Any], *, mode: str = "summary", row_limit: int = 100) -> list[str]:
    """Return self-contained, size-bounded comments with valid JSONL fences.

    ``summary`` is the default for routine Actions runs: it includes aggregate
    market coverage, all current positions/orders, and bounded detail/settlement
    samples.  ``all`` explicitly includes every normalized row for authorized
    deep dives; the full raw response remains in the artifact in either mode.
    """
    if mode not in {"summary", "all"}:
        raise ValueError("issue mode must be summary or all")
    row_limit = max(1, int(row_limit))
    bodies = [_summary_body(snapshot)]
    if snapshot["warnings"]:
        # Keep the accessible comment bounded; the artifact retains every warning.
        warning_rows = snapshot["warnings"][:50]
        bodies.append("### Collection warnings (first 50; full artifact has all)\n\n```json\n"
                      + json.dumps(warning_rows, separators=(",", ":"), default=str, ensure_ascii=False)
                      + "\n```\n")

    def add_rows(label: str, rows: list[dict[str, Any]], compact: Callable[[dict[str, Any]], dict[str, Any]],
                 max_rows: int | None = None) -> None:
        if not rows:
            return
        total = len(rows)
        selected = rows if max_rows is None else rows[:max_rows]
        if max_rows is not None and total > max_rows:
            label += f" (first {len(selected)} of {total})"
        lines = [_compact_json(compact(row)) for row in selected]
        chunks = _chunks(lines)
        for index, chunk in enumerate(chunks, 1):
            bodies.append(
                f"## `{snapshot['snapshot_id']}` — {label} JSONL part {index}/{len(chunks)}\n\n"
                f"Snapshot: `{snapshot['snapshot_id']}`  \n"
                f"Orders placed: **{snapshot['orders_placed']}**  \n"
                f"Rows in this dataset: **{len(selected)} of {total}**\n\n"
                "```jsonl\n" + chunk + "\n```\n"
            )

    if mode == "all":
        add_rows("open markets", snapshot["markets"]["rows"], _compact_market)
        add_rows("position market details", snapshot["markets"]["position_details"], _compact_market)
        for label, group in (("current", "current_positions"), ("traded", "traded_positions")):
            positions = snapshot["portfolio"][group]
            add_rows(label + " event positions", positions["event_positions"], _compact_position)
            add_rows(label + " market positions", positions["market_positions"], _compact_position)
        add_rows("resting orders", snapshot["portfolio"]["resting_orders"]["rows"], _compact_order)
        add_rows("executed orders", snapshot["portfolio"]["executed_orders"]["rows"], _compact_order)
        add_rows("canceled orders", snapshot["portfolio"]["canceled_orders"]["rows"], _compact_order)
        add_rows("settlements", snapshot["portfolio"]["settlements"]["rows"], _compact_settlement)
    else:
        current_tickers = {row.get("ticker") for row in snapshot["portfolio"]["current_positions"]["market_positions"]}
        current_details = [row for row in snapshot["markets"]["position_details"] if row.get("ticker") in current_tickers]
        add_rows("current position market details", current_details, _compact_market, max_rows=row_limit)
        current = snapshot["portfolio"]["current_positions"]
        add_rows("current event positions", current["event_positions"], _compact_position)
        add_rows("current market positions", current["market_positions"], _compact_position)
        add_rows("resting orders", snapshot["portfolio"]["resting_orders"]["rows"], _compact_order)
        add_rows("executed orders", snapshot["portfolio"]["executed_orders"]["rows"], _compact_order, max_rows=row_limit)
        add_rows("canceled orders", snapshot["portfolio"]["canceled_orders"]["rows"], _compact_order, max_rows=row_limit)
        add_rows("settlements", snapshot["portfolio"]["settlements"]["rows"], _compact_settlement, max_rows=row_limit)
    if any(len(body) > 60000 for body in bodies):
        raise ValueError("issue comment exceeds safe size")
    return bodies


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--output", required=True)
    parser.add_argument("--issue", type=int, default=10, help="coordination issue for compact JSONL comments")
    parser.add_argument("--log-issue", action="store_true")
    parser.add_argument("--issue-mode", choices=("summary", "all"), default="summary")
    parser.add_argument("--issue-row-limit", type=int, default=100)
    parser.add_argument("--page-size", type=int, default=1000)
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--max-markets", type=int, default=5000)
    parser.add_argument("--portfolio-limit", type=int, default=1000)
    parser.add_argument("--max-portfolio-pages", type=int, default=10)
    parser.add_argument("--max-held-details", type=int, default=300)
    parser.add_argument("--include-traded-details", action="store_true")
    parser.add_argument("--include-order-history", action="store_true")
    parser.add_argument("--request-delay-s", type=float, default=0.05)
    args = parser.parse_args(argv)
    key_id = os.environ.get("KALSHI_KEY_ID")
    private_key = os.environ.get("KALSHI_PRIVATE_KEY")
    secrets = (key_id or "", private_key or "")
    try:
        from savehumanity.kalshi_client import KalshiClient
        client = KalshiClient(key_id=key_id, private_key_pem=private_key)
        snapshot = collect_snapshot(
            client, page_size=args.page_size, max_pages=args.max_pages, max_markets=args.max_markets,
            portfolio_limit=args.portfolio_limit, max_portfolio_pages=args.max_portfolio_pages,
            max_held_details=args.max_held_details, secrets=secrets, request_delay_s=args.request_delay_s,
            include_traded_details=args.include_traded_details,
            include_order_history=args.include_order_history,
        )
    except Exception as exc:
        snapshot = _new_snapshot(_now())
        _warn(snapshot, {"type": "client_error", **_safe_error(exc, secrets)})
        _finalize(snapshot)
    if os.environ.get("GITHUB_RUN_ID"):
        snapshot["workflow_run_url"] = (
            f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/"
            f"{os.environ.get('GITHUB_REPOSITORY', 'bendiggity33-byte/SaveHumanity')}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
        )
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    if args.log_issue:
        import subprocess
        comment_dir = path.parent / "issue_comments"
        comment_dir.mkdir(parents=True, exist_ok=True)
        for index, body in enumerate(issue_bodies(snapshot, mode=args.issue_mode, row_limit=args.issue_row_limit), 1):
            body_path = comment_dir / f"snapshot-{index:03d}.md"
            body_path.write_text(body, encoding="utf-8")
            subprocess.run(["gh", "issue", "comment", str(args.issue), "--repo",
                            "bendiggity33-byte/SaveHumanity", "--body-file", str(body_path)], check=True)
    print(json.dumps({
        "snapshot_id": snapshot["snapshot_id"], "authenticated": snapshot["authenticated"],
        "orders_placed": snapshot["orders_placed"], "markets": snapshot["markets"]["count"],
        "current_event_positions": len(snapshot["portfolio"]["current_positions"]["event_positions"]),
        "current_market_positions": len(snapshot["portfolio"]["current_positions"]["market_positions"]),
        "traded_event_positions": len(snapshot["portfolio"]["traded_positions"]["event_positions"]),
        "traded_market_positions": len(snapshot["portfolio"]["traded_positions"]["market_positions"]),
        "resting_orders": len(snapshot["portfolio"]["resting_orders"]["rows"]),
        "settlements": len(snapshot["portfolio"]["settlements"]["rows"]),
        "warnings": len(snapshot["warnings"]), "output": str(path),
    }, indent=2))
    return 0 if snapshot["authenticated"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
