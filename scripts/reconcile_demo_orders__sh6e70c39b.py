"""INCIDENT #182 reconciliation — read-only Kalshi DEMO order listing.

Live canonical run 52013461482 (dispatched 2026-12-26T21:47:29Z) executed
but its artifacts were LOST on push failure, so demo orders it placed may
exist on Kalshi DEMO without being recorded in data/savehumanity.db.

This script (GET-only; there is deliberately no code path here that can
place an order) lists DEMO orders created in the incident window,
diffs them against trades.kalshi_order_id / client_order_id in the
repo DB, and writes an evidence JSON. Run it via the dispatch-only
workflow reconcile-demo__sh6e70c39b.yml (Actions egress + secrets);
the sandbox cannot reach Kalshi demo (TLS EOF).

Verdicts:
- NO_UNRECORDED_ORDERS_IN_WINDOW: auth + all listings OK, every
  in-window order is recorded in the DB.
- UNRECORDED_DEMO_ORDERS_POSSIBLE: >=1 in-window order not in the DB.
- INCONCLUSIVE: auth/listing failures — see errors[]; do not treat as
  evidence of no orders.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

WINDOW_START_ISO = "2026-12-26T21:47:00Z"  # incident dispatch 21:47:29Z, padded
DEFAULT_DB = Path("data/savehumanity.db")
DEFAULT_OUT = Path("data/reconcile_demo__sh6e70c39b.json")
LIST_STATUSES = ("resting", "executed", "canceled")


def parse_epoch(value) -> float | None:
    """Parse an epoch number or ISO-8601 string to epoch seconds."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) if value > 0 else None
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        try:
            return float(s)
        except ValueError:
            pass
        try:
            dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    return None


def order_view(order: dict) -> dict:
    """Normalize legacy/V2 order payloads to the fields reconciliation needs."""
    created_raw = (order.get("created_time") or order.get("created_at")
                   or order.get("last_update_time") or order.get("updated_at"))
    return {
        "order_id": order.get("order_id") or order.get("id"),
        "client_order_id": order.get("client_order_id"),
        "ticker": order.get("ticker"),
        "status": order.get("status"),
        "side": order.get("side") or order.get("order_side"),
        "action": order.get("action"),
        "created_time_raw": created_raw,
        "created_epoch": parse_epoch(created_raw),
    }


def diff_orders(views, db_order_ids, db_client_ids, window_start_epoch):
    """Partition normalized orders into recorded / unrecorded / unknown-time."""
    recorded, unrecorded, unknown_time = [], [], []
    for v in views:
        ep = v["created_epoch"]
        if ep is None:
            unknown_time.append(v)
            continue
        if ep < window_start_epoch:
            continue
        if (v["order_id"] and v["order_id"] in db_order_ids) or \
           (v["client_order_id"] and v["client_order_id"] in db_client_ids):
            recorded.append(v)
        else:
            unrecorded.append(v)
    return recorded, unrecorded, unknown_time


def load_db_ids(db_path: Path):
    """Read (kalshi_order_id set, client_order_id set, in-window trades)."""
    uri = f"file:{db_path.resolve()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        order_ids, client_ids = set(), set()
        for oid, cid in conn.execute(
                "SELECT kalshi_order_id, client_order_id FROM trades"):
            if oid:
                order_ids.add(oid)
            if cid:
                client_ids.add(cid)
        return order_ids, client_ids
    finally:
        conn.close()


def _extract_orders(resp) -> list:
    if isinstance(resp, list):
        return resp
    if isinstance(resp, dict):
        for key in ("orders", "data", "results"):
            if isinstance(resp.get(key), list):
                return resp[key]
    return []


def _position_tickers(resp) -> list:
    tickers = []
    if isinstance(resp, dict):
        for entry in resp.get("market_positions") or []:
            if isinstance(entry, dict) and entry.get("position"):
                t = entry.get("ticker")
                if t:
                    tickers.append(t)
    return tickers


def build_report(client, db_path: Path, window_start_epoch: float) -> dict:
    report = {
        "incident": "#182 lost live run 52013461482",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_start_utc": datetime.fromtimestamp(
            window_start_epoch, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "read_only": True,
        "auth_check": None,
        "fetch": {},
        "positions_tickers": [],
        "orders_in_window_recorded": [],
        "unrecorded_candidates": [],
        "unknown_time_orders": [],
        "errors": [],
    }
    views: list[dict] = []

    try:
        client.get_balance()
        report["auth_check"] = "ok"
    except Exception as e:  # noqa: BLE001 - evidence, never crash the run
        report["auth_check"] = f"failed: {type(e).__name__}: {e}"
        report["errors"].append(f"get_balance: {e}")

    for status in LIST_STATUSES:
        try:
            resp = client.get_orders(status=status)
            orders = _extract_orders(resp)
            report["fetch"][status] = {
                "count": len(orders),
                "cursor_present": bool(isinstance(resp, dict) and resp.get("cursor")),
            }
            views.extend(order_view(o) for o in orders if isinstance(o, dict))
        except Exception as e:  # noqa: BLE001
            report["fetch"][status] = {"error": f"{type(e).__name__}: {e}"}
            report["errors"].append(f"get_orders({status}): {e}")

    try:
        resp = client.request("GET", "/portfolio/orders")
        orders = _extract_orders(resp)
        report["fetch"]["bare_portfolio_orders"] = {
            "count": len(orders),
            "cursor_present": bool(isinstance(resp, dict) and resp.get("cursor")),
        }
        views.extend(order_view(o) for o in orders if isinstance(o, dict))
    except Exception as e:  # noqa: BLE001
        report["fetch"]["bare_portfolio_orders"] = {"error": f"{type(e).__name__}: {e}"}
        report["errors"].append(f"bare /portfolio/orders: {e}")

    try:
        report["positions_tickers"] = _position_tickers(client.get_positions())
    except Exception as e:  # noqa: BLE001
        report["errors"].append(f"get_positions: {e}")

    # de-dup by order_id (same order may appear under two listings)
    seen, unique = set(), []
    for v in views:
        key = v["order_id"] or json.dumps(v, sort_keys=True, default=str)
        if key not in seen:
            seen.add(key)
            unique.append(v)

    try:
        db_order_ids, db_client_ids = load_db_ids(db_path)
        recorded, unrecorded, unknown = diff_orders(
            unique, db_order_ids, db_client_ids, window_start_epoch)
    except Exception as e:  # noqa: BLE001
        report["errors"].append(f"db read: {e}")
        recorded, unrecorded, unknown = [], [], unique

    report["orders_in_window_recorded"] = recorded
    report["unrecorded_candidates"] = unrecorded
    report["unknown_time_orders"] = unknown

    fetch_errors = [k for k, v in report["fetch"].items() if "error" in v]
    if unrecorded:
        report["verdict"] = "UNRECORDED_DEMO_ORDERS_POSSIBLE"
    elif report["auth_check"] == "ok" and not fetch_errors and not report["errors"]:
        report["verdict"] = "NO_UNRECORDED_ORDERS_IN_WINDOW"
    else:
        report["verdict"] = "INCONCLUSIVE"
    return report


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    db_path = Path(argv[0]) if len(argv) > 0 else DEFAULT_DB
    out_path = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUT
    window_start = parse_epoch(WINDOW_START_ISO) or 0.0

    key_id = os.environ.get("KALSHI_KEY_ID")
    pem = os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not pem:
        report = {
            "incident": "#182 lost live run 52013461482",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "auth_check": "missing_secrets",
            "errors": ["KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set"],
            "verdict": "INCONCLUSIVE",
        }
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"wrote {out_path} verdict=INCONCLUSIVE (missing secrets)")
        return 0

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from savehumanity.kalshi_client import KalshiClient

    client = KalshiClient(key_id=key_id, private_key_pem=pem)
    report = build_report(client, db_path, window_start)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"wrote {out_path} verdict={report['verdict']} "
          f"recorded={len(report['orders_in_window_recorded'])} "
          f"unrecorded={len(report['unrecorded_candidates'])} "
          f"unknown_time={len(report['unknown_time_orders'])} errors={len(report['errors'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
