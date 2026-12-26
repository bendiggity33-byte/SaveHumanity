"""Read-only Kalshi DEMO market and portfolio snapshot collector.

No order, cancel, replace, or account-mutation method is used.  The collector
uses the canonical demo-only client, records API-native values alongside
conservative dollar/seconds conversions, and continues after endpoint errors.
Full JSON is written to an Actions artifact; compact JSONL issue bodies are
provided for environments where artifact blob downloads are unavailable.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SCHEMA_VERSION = 1
PRICE_FIELDS = ("yes_bid", "yes_ask", "yes_mid", "last_price")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _number(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def _dollars(value: Any, field: str, warnings: list[dict[str, Any]]) -> float | None:
    """Parse unambiguous dollar values; never guess that numeric cents are dollars."""
    if value is None:
        return None
    number = _number(value)
    if number is None:
        warnings.append({"type": "invalid_price", "field": field, "value_type": type(value).__name__})
        return None
    if 0.0 <= number <= 1.0:
        return number
    warnings.append({"type": "ambiguous_price_unit", "field": field, "value": str(value)[:80]})
    return None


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


def _category(ticker: str, series: str, supplied: Any) -> str:
    if supplied:
        return str(supplied)
    value = (series or ticker or "").upper()
    prefixes = [
        ("KXNBAGAME", "NBA"), ("KXNRA", "NBA"), ("KXNBA", "NBA"),
        ("KXNFL", "NFL"), ("KXNCAAF", "NCAA Football"),
        ("KXNCAAM", "NCAA Men's Basketball"), ("KXNCAAWB", "NCAA Women's Basketball"),
        ("KXHIGH", "Weather"), ("KXLOW", "Weather"), ("KXPRECIP", "Weather"), ("KXWIND", "Weather"),
        ("KXBTC", "Crypto"), ("KXETH", "Crypto"), ("KXPRES", "Elections/Politics"),
        ("KXPRIM", "Elections/Politics"), ("KXGOLD", "Commodities"), ("KXOIL", "Commodities"),
        ("KXFED", "Economics"), ("KXCPI", "Economics"), ("KXSPX", "Finance"), ("KXINX", "Finance"),
    ]
    for prefix, category in prefixes:
        if value.startswith(prefix):
            return category
    return "Other"


def _market_row(market: dict[str, Any], now: datetime, warnings: list[dict[str, Any]]) -> dict[str, Any]:
    ticker = str(market.get("ticker") or "")
    series = str(market.get("series_ticker") or "")
    row = {
        "ticker": ticker,
        "event_ticker": market.get("event_ticker"),
        "series_ticker": series or None,
        "title": market.get("title"),
        "status": market.get("status"),
        "result": market.get("result"),
        "category": _category(ticker, series, market.get("category")),
        "league": market.get("league"),
        "close_time": market.get("close_time"),
        "open_interest": _number(market.get("open_interest")),
        "volume": _number(market.get("volume")),
        "seconds_to_close": _seconds_to_close(market.get("close_time"), now),
    }
    for field in PRICE_FIELDS:
        raw = market.get(field)
        row[field + "_raw"] = raw
        row[field + "_usd"] = _dollars(raw, field, warnings)
    return row


def _find_rows(payload: Any, keys: Iterable[str]) -> list[dict[str, Any]]:
    """Find a row list in direct, nested, or data-wrapped API responses."""
    keys = tuple(keys)
    if isinstance(payload, list):
        return [dict(row) for row in payload if isinstance(row, dict)]
    if not isinstance(payload, dict):
        return []
    for key in keys:
        value = payload.get(key)
        if isinstance(value, list) and value:
            return [dict(row) for row in value if isinstance(row, dict)]
    for value in payload.values():
        if isinstance(value, (dict, list)):
            found = _find_rows(value, keys)
            if found:
                return found
    return []


def _sum(rows: Iterable[dict[str, Any]], fields: Iterable[str]) -> float:
    total = 0.0
    for row in rows:
        for field in fields:
            value = _number(row.get(field))
            if value is not None:
                total += value
    return total


def _safe_error(exc: Exception, secrets: tuple[str, ...]) -> dict[str, Any]:
    text = f"{type(exc).__name__}: {exc}"[:500]
    for secret in secrets:
        if secret:
            text = text.replace(secret, "[redacted]")
    return {"error_type": type(exc).__name__, "http_status": getattr(exc, "status", None), "error": text}


def _market_pages(client: Any, *, page_size: int, max_pages: int, max_markets: int,
                  warnings: list[dict[str, Any]], secrets: tuple[str, ...]) -> tuple[list[dict[str, Any]], bool]:
    markets: list[dict[str, Any]] = []
    cursor = None
    truncated = False
    for _ in range(max_pages):
        try:
            payload = client.get_markets(status="open", limit=page_size, cursor=cursor)
        except Exception as exc:
            warnings.append({"type": "endpoint_error", "endpoint": "GET /markets", **_safe_error(exc, secrets)})
            truncated = True
            break
        rows = payload.get("markets", []) if isinstance(payload, dict) else []
        if not isinstance(rows, list) or not rows:
            break
        markets.extend(row for row in rows if isinstance(row, dict))
        if len(markets) >= max_markets:
            truncated = True
            break
        next_cursor = payload.get("cursor") or payload.get("next_cursor") if isinstance(payload, dict) else None
        if not next_cursor or next_cursor == cursor:
            break
        cursor = next_cursor
    else:
        truncated = True
    return markets[:max_markets], truncated


def collect_snapshot(client: Any, *, page_size: int = 100, max_pages: int = 5,
                     max_markets: int = 500, secrets: tuple[str, ...] = ()) -> dict[str, Any]:
    """Collect independent read-only endpoints and return a JSON-safe snapshot."""
    now = datetime.now(timezone.utc)
    warnings: list[dict[str, Any]] = []
    snapshot: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "snapshot_id": f"demo-{now.strftime('%Y%m%dT%H%M%SZ')}",
        "collected_at_utc": now.isoformat().replace("+00:00", "Z"),
        "source": "Kalshi DEMO REST via canonical demo-only client",
        "demo_only": True,
        "orders_placed": 0,
        "authenticated": False,
        "warnings": warnings,
        "markets": {"rows": [], "count": 0, "truncated": False},
        "portfolio": {"balance": None, "positions": [], "orders": []},
    }

    balance = None
    try:
        balance = client.get_balance()
        snapshot["authenticated"] = True
        snapshot["portfolio"]["balance"] = balance
    except Exception as exc:
        warnings.append({"type": "endpoint_error", "endpoint": "GET /portfolio/balance", **_safe_error(exc, secrets)})

    for endpoint, method, keys, destination in (
        ("GET /portfolio/positions", "get_positions", ("event_positions", "market_positions"), "positions"),
        ("GET /portfolio/orders?status=resting", "get_orders", ("orders",), "orders"),
    ):
        try:
            payload = getattr(client, method)()
            rows = _find_rows(payload, keys)
            snapshot["portfolio"][destination] = rows
            snapshot["portfolio"][destination + "_response_keys"] = sorted(payload.keys()) if isinstance(payload, dict) else []
        except Exception as exc:
            warnings.append({"type": "endpoint_error", "endpoint": endpoint, **_safe_error(exc, secrets)})

    raw_markets, truncated = _market_pages(client, page_size=page_size, max_pages=max_pages,
                                           max_markets=max_markets, warnings=warnings, secrets=secrets)
    rows = [_market_row(row, now, warnings) for row in raw_markets]
    snapshot["markets"]["rows"] = rows
    snapshot["markets"]["count"] = len(rows)
    snapshot["markets"]["truncated"] = truncated
    snapshot["markets"]["by_category"] = {}
    for row in rows:
        category = row["category"]
        snapshot["markets"]["by_category"][category] = snapshot["markets"]["by_category"].get(category, 0) + 1

    positions = snapshot["portfolio"]["positions"]
    orders = snapshot["portfolio"]["orders"]
    snapshot["summary"] = {
        "market_count": len(rows),
        "position_count": len(positions),
        "resting_order_count": len(orders),
        "event_exposure_usd": round(_sum(positions, ("event_exposure_dollars",)), 6),
        "market_exposure_usd": round(_sum(positions, ("market_exposure_dollars",)), 6),
        "realized_pnl_usd": round(_sum(positions, ("realized_pnl_dollars",)), 6),
        "balance_dollars": _number(balance.get("balance_dollars")) if isinstance(balance, dict) else None,
        "portfolio_value_dollars": _number(balance.get("portfolio_value_dollars")) if isinstance(balance, dict) else None,
        "categories": snapshot["markets"]["by_category"],
    }
    return snapshot


def _compact(row: dict[str, Any]) -> str:
    return json.dumps(row, sort_keys=True, separators=(",", ":"), default=str)


def _chunks(lines: list[str], limit: int = 45000) -> list[str]:
    chunks: list[str] = []
    current = ""
    for line in lines:
        addition = line if not current else "\n" + line
        if current and len(current) + len(addition) > limit:
            chunks.append(current)
            current = line
        else:
            current += addition
    if current:
        chunks.append(current)
    return chunks or [""]


def issue_bodies(snapshot: dict[str, Any]) -> list[str]:
    """Build accessible summary + compact JSONL comments without credentials."""
    summary = snapshot["summary"]
    header = (
        f"## Kalshi DEMO read-only snapshot `{snapshot['snapshot_id']}`\n\n"
        f"Collected: `{snapshot['collected_at_utc']}`  \n"
        f"Authenticated: **{snapshot['authenticated']}**; orders placed: **{snapshot['orders_placed']}**  \n"
        f"Markets: **{summary['market_count']}**; positions: **{summary['position_count']}**; "
        f"resting orders: **{summary['resting_order_count']}**  \n"
        f"Market truncation: **{snapshot['markets']['truncated']}**\n\n"
        "| Metric | Value |\n|---|---:|\n"
        f"| Balance USD | {summary['balance_dollars']} |\n"
        f"| Portfolio value USD | {summary['portfolio_value_dollars']} |\n"
        f"| Event exposure USD | {summary['event_exposure_usd']} |\n"
        f"| Market exposure USD | {summary['market_exposure_usd']} |\n"
        f"| Realized PnL USD | {summary['realized_pnl_usd']} |\n\n"
        "### Markets by category\n\n```json\n"
        + json.dumps(summary["categories"], sort_keys=True) + "\n```\n\n"
        "Full responses are in the Actions artifact. Following comments contain compact JSONL rows; "
        "price fields ending `_raw` are API-native and `_usd` fields are conservative conversions.\n"
    )
    bodies = [header]
    if snapshot["warnings"]:
        bodies.append("### Collection warnings\n\n```json\n"
                      + json.dumps(snapshot["warnings"], indent=2, default=str) + "\n```")
    bodies.append("### Market rows (JSONL)\n\n```jsonl\n" + "\n".join(_compact(row) for row in snapshot["markets"]["rows"]) + "\n```")
    portfolio_rows = []
    for row in snapshot["portfolio"]["positions"]:
        portfolio_rows.append({"type": "position", "row": row})
    for row in snapshot["portfolio"]["orders"]:
        portfolio_rows.append({"type": "order", "row": row})
    if portfolio_rows:
        bodies.append("### Portfolio rows (JSONL)\n\n```jsonl\n" + "\n".join(_compact(row) for row in portfolio_rows) + "\n```")
    # Split any oversized bodies into standalone comments with explicit part
    # markers.  Each JSONL chunk remains independently readable.
    output: list[str] = []
    for body in bodies:
        if len(body) <= 60000:
            output.append(body)
            continue
        marker = "\n\n<!-- snapshot-part -->\n"
        parts = body.split(marker)
        # The common case is a fenced JSONL body; split its lines instead of
        # cutting JSON values or credentials (there are none by design).
        lines = body.splitlines()
        chunks = _chunks(lines, limit=45000)
        output.extend(chunk for chunk in chunks)
    return output


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--output", required=True)
    parser.add_argument("--issue", type=int, default=10, help="coordination issue for compact JSONL comments")
    parser.add_argument("--log-issue", action="store_true")
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=5)
    parser.add_argument("--max-markets", type=int, default=500)
    args = parser.parse_args(argv)
    key_id = os.environ.get("KALSHI_KEY_ID")
    private_key = os.environ.get("KALSHI_PRIVATE_KEY")
    secrets = (key_id or "", private_key or "")
    snapshot = None
    try:
        from savehumanity.kalshi_client import KalshiClient
        client = KalshiClient(key_id=key_id, private_key_pem=private_key)
        snapshot = collect_snapshot(client, page_size=args.page_size, max_pages=args.max_pages,
                                    max_markets=args.max_markets, secrets=secrets)
    except Exception as exc:
        snapshot = {
            "schema_version": SCHEMA_VERSION, "snapshot_id": "demo-error-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
            "collected_at_utc": _now_iso(), "source": "Kalshi DEMO REST", "demo_only": True,
            "orders_placed": 0, "authenticated": False, "warnings": [{"type": "client_error", **_safe_error(exc, secrets)}],
            "markets": {"rows": [], "count": 0, "truncated": True},
            "portfolio": {"balance": None, "positions": [], "orders": []},
            "summary": {"market_count": 0, "position_count": 0, "resting_order_count": 0,
                        "event_exposure_usd": 0, "market_exposure_usd": 0, "realized_pnl_usd": 0,
                        "balance_dollars": None, "portfolio_value_dollars": None, "categories": {}},
        }
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(snapshot, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    if args.log_issue:
        import subprocess
        for index, body in enumerate(issue_bodies(snapshot), 1):
            body_path = path.parent / f"arena-4650fc18-snapshot-{index}.md"
            body_path.write_text(body, encoding="utf-8")
            subprocess.run(["gh", "issue", "comment", str(args.issue), "--repo",
                            "bendiggity33-byte/SaveHumanity", "--body-file", str(body_path)], check=True)
    print(json.dumps({"snapshot_id": snapshot["snapshot_id"], "authenticated": snapshot["authenticated"],
                      "orders_placed": snapshot["orders_placed"], "markets": snapshot["markets"]["count"],
                      "positions": len(snapshot["portfolio"]["positions"]),
                      "orders": len(snapshot["portfolio"]["orders"]), "warnings": len(snapshot["warnings"]),
                      "output": str(path)}, indent=2))
    return 0 if snapshot["authenticated"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
