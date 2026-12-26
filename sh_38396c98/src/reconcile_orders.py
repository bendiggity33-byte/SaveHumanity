"""Read-only Kalshi DEMO order/position reconciliation (incident #182, claim #189).

The canonical live cycle lost its artifact push after the trading step on
runs 52010688607 and 52013461482 (2026-12-26): demo orders may exist on the
Kalshi DEMO account that the repository does not record. This tool NEVER
places/cancels orders and NEVER writes canonical state — it only:

  1. queries the demo account read-only (balance, positions, orders across
     statuses) through the canonical `savehumanity.kalshi_client.KalshiClient`
     (demo base URL enforced in code, GETs only, no POST paths reachable);
  2. reads the repo-recorded trades (data/savehumanity.db, read-only URI);
  3. diffs Kalshi orders against recorded trades by client_order_id and
     kalshi_order_id, and attributes unrecorded orders to the incident run
     windows by creation timestamp;
  4. writes hash-suffixed evidence JSON + markdown under sh_38396c98/.

The workflow that runs this is dispatch-only (manual reconciliation), and its
commit step rebuilds file_registry.json (defect #183 pattern).

Field robustness: Kalshi V2 order objects are handled defensively — missing
keys become None instead of raising, since the exact response schema is not
pinned by any offline test.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

REPORT_DIR = "sh_38396c98/report"
EVIDENCE_DIR = "sh_38396c98/data/reconcile"
DB_PATH = "data/savehumanity.db"

# Order statuses queried on GET /portfolio/orders (invalid ones are tolerated
# and logged, not fatal — the reconciliation must not fail closed on a status
# the demo API no longer accepts).
ORDER_STATUSES = ("resting", "filled", "canceled")

# Incident #182 windows = the EXACT "Canonical cycle" step intervals from
# the Actions jobs API (2026-12-26): only during that step can orders be
# placed. Run 52010688607's cycle step lasted 24s; 52013461482's ran
# 21:48:05Z->21:57:48Z (the lost order was created 21:57:46.5Z, 1.5s before
# the step ended).
INCIDENT_WINDOWS = (
    {"run_id": 52010688607, "start": "2026-12-26T21:25:24Z",
     "end": "2026-12-26T21:25:48Z"},
    {"run_id": 52013461482, "start": "2026-12-26T21:48:05Z",
     "end": "2026-12-26T21:57:48Z"},
)


def hashed_name(prefix: str, ext: str, payload: str) -> str:
    return "%s__%s.%s" % (prefix, hashlib.sha256(
        payload.encode("utf-8")).hexdigest()[:12], ext)


# ------------------------------------------------------------ live collection

def _get_orders_page(client, status: str, cursor=None, limit: int = 100):
    """One signed GET page of /portfolio/orders (V2 cursor pagination)."""
    q = "/portfolio/orders?status=%s&limit=%d" % (status, limit)
    if cursor:
        q += "&cursor=%s" % cursor
    return client.request("GET", q)


def collect_kalshi(client) -> dict:
    """Read-only demo account state. Only GETs; POST raises in the client."""
    state = {"balance": None, "positions": [], "orders": [],
             "status_queries_ok": [], "status_queries_failed": []}
    try:
        state["balance"] = client.get_balance()
    except Exception as e:
        state["status_queries_failed"].append(
            {"status": "balance", "error": "%s: %s" % (type(e).__name__, e)})
    try:
        pos = client.get_positions()
        state["positions"] = pos.get("positions", []) if isinstance(pos, dict) else []
    except Exception as e:
        state["status_queries_failed"].append(
            {"status": "positions", "error": "%s: %s" % (type(e).__name__, e)})
    for status in ORDER_STATUSES:
        try:
            page = _get_orders_page(client, status)
        except Exception as e:  # tolerated: unknown/renamed status
            state["status_queries_failed"].append(
                {"status": status, "error": "%s: %s" % (type(e).__name__, e)})
            continue
        state["status_queries_ok"].append(status)
        # cursor pagination: V2 pages the order list; stop on a falsy cursor
        cursor = None
        guard = 0
        while True:
            resp = page if guard == 0 else _get_orders_page(
                client, status, cursor=cursor)
            orders = resp.get("orders", []) if isinstance(resp, dict) else []
            for o in orders:
                o = dict(o)
                o["_queried_status"] = status
                state["orders"].append(o)
            cursor = (resp or {}).get("cursor") if isinstance(resp, dict) else None
            guard += 1
            if not cursor or guard > 50:
                break
    # de-duplicate by order_id across overlapping status queries
    seen = {}
    for o in state["orders"]:
        oid = o.get("order_id")
        key = oid if oid is not None else json.dumps(o, sort_keys=True)
        seen.setdefault(key, o)
    state["orders"] = list(seen.values())
    return state


# --------------------------------------------------------- repo-recorded state

def load_recorded(db_path: Path) -> list:
    """Trades recorded in the canonical DB (read-only URI, no writes)."""
    if not db_path.exists():
        return []
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(
            "SELECT id, client_order_id, kalshi_order_id, ticker, side, "
            "contracts, price_usd, status, placed_at, outcome, pnl_usd "
            "FROM trades")]
    finally:
        con.close()


# ------------------------------------------------------------------ reconcile

def _order_ts(order: dict):
    """Creation timestamp as (epoch_seconds, iso) or (None, None) — robust
    to epoch-seconds, epoch-ms, or ISO strings in V2 responses."""
    v = order.get("created_time") or order.get("creation_time") or \
        order.get("created_at") or order.get("create_time")
    if v is None:
        return None, None
    if isinstance(v, (int, float)):
        secs = v / 1000.0 if v > 10**11 else float(v)
        import datetime as _dt
        iso = _dt.datetime.fromtimestamp(
            secs, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return secs, iso
    s = str(v)
    import datetime as _dt
    try:
        iso = s.replace("+00:00", "Z").replace(" ", "T")
        if not iso.endswith("Z"):
            iso += "Z"
        d = _dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return d.timestamp(), iso
    except ValueError:
        return None, s


def _window_secs(window: dict):
    import datetime as _dt
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    start = _dt.datetime.strptime(window["start"], fmt).replace(
        tzinfo=_dt.timezone.utc).timestamp()
    end = _dt.datetime.strptime(window["end"], fmt).replace(
        tzinfo=_dt.timezone.utc).timestamp()
    return start, end


def attribute_runs(order: dict, windows=INCIDENT_WINDOWS) -> list:
    """Incident run ids whose window contains this order's creation time."""
    secs, _ = _order_ts(order)
    if secs is None:
        return []
    runs = []
    for w in windows:
        start, end = _window_secs(w)
        if start <= secs <= end:
            runs.append(w["run_id"])
    return runs


def reconcile(kalshi_state: dict, recorded: list) -> dict:
    by_client = {t["client_order_id"]: t for t in recorded
                 if t.get("client_order_id")}
    by_kalshi_id = {t["kalshi_order_id"]: t for t in recorded
                    if t.get("kalshi_order_id")}

    unrecorded, matched = [], []
    for o in kalshi_state["orders"]:
        client_id = o.get("client_order_id") or o.get("client_order")
        kalshi_id = o.get("order_id") or o.get("id")
        rec = by_client.get(client_id) or by_kalshi_id.get(kalshi_id)
        if rec is None:
            unrecorded.append(o)
        else:
            matched.append({"order_id": kalshi_id,
                            "client_order_id": client_id,
                            "db_trade_id": rec.get("id"),
                            "queried_status": o.get("_queried_status")})

    # recorded orders we did NOT see in any Kalshi status query
    seen_client = {o.get("client_order_id") or o.get("client_order")
                   for o in kalshi_state["orders"]}
    seen_kalshi = {o.get("order_id") or o.get("id")
                   for o in kalshi_state["orders"]}
    not_on_kalshi = [t for t in recorded
                     if t.get("client_order_id") not in seen_client
                     and t.get("kalshi_order_id") not in seen_kalshi]

    return {
        "kalshi_order_count": len(kalshi_state["orders"]),
        "kalshi_positions_count": len(kalshi_state["positions"]),
        "recorded_trade_count": len(recorded),
        "matched_count": len(matched),
        "unrecorded_orders": [
            {"order_id": o.get("order_id") or o.get("id"),
             "client_order_id": o.get("client_order_id") or o.get("client_order"),
             "ticker": o.get("ticker") or o.get("market_ticker"),
             "side": o.get("side"), "action": o.get("action"),
             "outcome_side": o.get("outcome_side"),
             "count": o.get("initial_count_fp") or o.get("count")
                      or o.get("original_count"),
             "remaining": o.get("remaining_count_fp"),
             "filled": o.get("fill_count_fp"),
             "price": o.get("yes_price_dollars") or o.get("price")
                      or o.get("yes_price"),
             "queried_status": o.get("_queried_status"),
             "real_status": o.get("status"),
             "created_iso": _order_ts(o)[1],
             "attributed_runs": attribute_runs(o)}
            for o in unrecorded],
        "recorded_not_seen_on_kalshi": [
            {"db_trade_id": t.get("id"), "client_order_id": t.get("client_order_id"),
             "kalshi_order_id": t.get("kalshi_order_id"), "ticker": t.get("ticker"),
             "db_status": t.get("status")} for t in not_on_kalshi],
    }


def render_report(recon: dict, kalshi_state: dict) -> str:
    lines = [
        "# Kalshi DEMO order reconciliation (incident #182)",
        "",
        "Read-only audit: demo account orders vs repo-recorded trades.",
        "No orders placed/cancelled; canonical state untouched.",
        "",
        "- Kalshi orders seen: **%d** (positions: %d; status queries ok: %s)"
        % (recon["kalshi_order_count"], recon["kalshi_positions_count"],
           ",".join(kalshi_state["status_queries_ok"]) or "none"),
        "- Repo-recorded trades: **%d**" % recon["recorded_trade_count"],
        "- Matched (recorded AND on Kalshi): **%d**" % recon["matched_count"],
        "- **UNRECORDED on repo: %d**" % len(recon["unrecorded_orders"]),
        "- Recorded but not seen on Kalshi: %d"
        % len(recon["recorded_not_seen_on_kalshi"]),
        "",
    ]
    if recon["unrecorded_orders"]:
        lines.append("## Unrecorded orders (need persisting by canonical owner)")
        lines.append("")
        for u in recon["unrecorded_orders"]:
            lines.append(
                "- order `%s` (client_order_id `%s`) %s %s %s x%s @ yes %s "
                "(filled %s, remaining %s) — status=%s, created %s, "
                "attributed runs: %s"
                % (u["order_id"], u["client_order_id"], u["action"] or "?",
                   (u.get("outcome_side") or "?") + "-side",
                   u["ticker"] or "?", u["count"] or "?", u["price"] or "?",
                   u.get("filled") or "0", u.get("remaining") or "?",
                   u.get("real_status") or u["queried_status"],
                   u["created_iso"] or "?",
                   ",".join(str(r) for r in u["attributed_runs"]) or "none"))
        lines.append("")
    if recon["recorded_not_seen_on_kalshi"]:
        lines.append("## Recorded trades not returned by Kalshi queries")
        lines.append("")
        for t in recon["recorded_not_seen_on_kalshi"]:
            lines.append(
                "- db trade %s (`%s` / kalshi `%s`) %s status=%s"
                % (t["db_trade_id"], t["client_order_id"],
                   t["kalshi_order_id"], t["ticker"], t["db_status"]))
        lines.append("")
    if kalshi_state.get("status_queries_failed"):
        lines.append("## Tolerated status-query failures")
        lines.append("")
        for f in kalshi_state["status_queries_failed"]:
            lines.append("- status `%s`: %s" % (f["status"], f["error"]))
        lines.append("")
    verdict = ("RECONCILED — no unrecorded orders"
               if not recon["unrecorded_orders"]
               else "DISCREPANCY — %d unrecorded order(s); re-dispatch of live "
                    "mode stays blocked until persisted" %
                    len(recon["unrecorded_orders"]))
    lines.append("## Verdict")
    lines.append("")
    lines.append("**%s**" % verdict)
    lines.append("")
    return "\n".join(lines)


# ----------------------------------------------------------------------- main

def _write_snapshots(repo_root: Path, ev_json: str, report: str):
    """Self-replacing hash-suffixed evidence snapshots (single latest copy)."""
    (repo_root / REPORT_DIR).mkdir(parents=True, exist_ok=True)
    (repo_root / EVIDENCE_DIR).mkdir(parents=True, exist_ok=True)
    ev_path = repo_root / EVIDENCE_DIR / hashed_name(
        "kalshi-reconcile", "json", ev_json)
    rp_path = repo_root / REPORT_DIR / hashed_name(
        "kalshi-reconcile-report", "md", report)
    for old in (repo_root / EVIDENCE_DIR).glob("kalshi-reconcile__*.json"):
        old.unlink()
    for old in (repo_root / REPORT_DIR).glob("kalshi-reconcile-report__*.md"):
        old.unlink()
    for old in (repo_root / REPORT_DIR).glob("kalshi-reconcile-failed__*.md"):
        old.unlink()
    ev_path.write_text(ev_json + "\n")
    rp_path.write_text(report)
    return rp_path, ev_path


def main(repo_root: Path) -> int:
    # The script runs as `python3 sh_38396c98/src/reconcile_orders.py` —
    # sys.path[0] is the script dir, so the repo root (home of the
    # savehumanity package) must be added explicitly.
    sys.path.insert(0, str(repo_root))
    key_id = os.environ.get("KALSHI_KEY_ID")
    pem = os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not pem:
        print("reconcile: KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set — "
              "nothing to do (offline mode)", file=sys.stderr)
        return 0

    try:
        from savehumanity.kalshi_client import KalshiClient
        client = KalshiClient(key_id=key_id, private_key_pem=pem,
                              allow_live_trading=False)
        kalshi_state = collect_kalshi(client)
        recorded = load_recorded(repo_root / DB_PATH)
        recon = reconcile(kalshi_state, recorded)

        evidence = {"kalshi": {
                        "balance": kalshi_state["balance"],
                        "positions": kalshi_state["positions"],
                        "orders": kalshi_state["orders"]},
                    "recorded_trades": recorded,
                    "reconciliation": recon}
        ev_json = json.dumps(evidence, indent=2, sort_keys=True, default=str)
        report = render_report(recon, kalshi_state)
        rp_path, ev_path = _write_snapshots(repo_root, ev_json, report)
        print("reconcile: %s" % ("RECONCILED (no unrecorded orders)"
                                 if not recon["unrecorded_orders"]
                                 else "DISCREPANCY: %d unrecorded" %
                                 len(recon["unrecorded_orders"])))
        print("report: %s" % rp_path.relative_to(repo_root))
        print("evidence: %s" % ev_path.relative_to(repo_root))
        return 0
    except Exception as e:
        # Failure evidence in-repo: Actions log blobs are not reachable from
        # the agent sandbox, so a failed run must still leave a readable
        # trace in the repo (claim #189).
        import traceback
        err = traceback.format_exc()
        print(err, file=sys.stderr)
        fail_md = ("# Kalshi DEMO order reconciliation — FAILED\n\n"
                   "Read-only audit did not complete; nothing was placed, "
                   "cancelled, or written to canonical state.\n\n"
                   "```\n%s\n```\n" % err[:4000])
        try:
            rp_path, _ = _write_snapshots(
                repo_root, json.dumps({"failure": err[:8000]}, indent=2),
                fail_md)
            print("failure evidence: %s" % rp_path.relative_to(repo_root))
        except Exception:
            pass
        return 1


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")))
