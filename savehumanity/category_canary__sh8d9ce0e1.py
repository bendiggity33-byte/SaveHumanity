"""Eligibility canary for Kalshi DEMO (session arena/8d9ce0e1, decision D1).

Pre-registered in ``strategies_prereg/8d9ce0e1a7c3f512__SH-CANARY-ELIG-KXINXU-001_v1.0.0.json``
and sealed in ``data/canary/prereg_seal__sh8d9ce0e1.json``. It answers one question:
can this DEMO account create and cancel a single 1-contract order in a category that is not
on the documented geo-block list, from the GitHub Actions runner?

It is not a strategy. It claims no edge and is never counted in performance.

Safety design (each rule maps to the pre-registration):
  * The prereg file hash must equal the sealed hash. Otherwise the run is refused.
  * Only the listed series (KXINXU) can be selected. Sports and other blocked families are not in the allow-list.
  * The ledger is hash-chained and is written BEFORE the order is sent. If a run ends with an attempt but no result
    (crash, timeout), every later run is refused until a human reconciles it. This is the lesson of incident #182.
  * At most one placement ever, recorded in the ledger. No resting canary order may exist on the chosen ticker.
  * Demo host only (KalshiClient refuses other hosts). Real-money trading is off by project policy.
  * A geo or restriction 403 is recorded as ``rejected_geo``. It is never retried.

Usage:
    python -m savehumanity.category_canary__sh8d9ce0e1 --mode dry-run   # read-only preflight, no order
    python -m savehumanity.category_canary__sh8d9ce0e1 --mode live      # one order + cancel (once ever)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from .config import KALSHI_DEMO_BASE_URLS
from .kalshi_client import GeoRestrictedError, KalshiClient, KalshiError, is_geo_restriction

ROOT = Path(__file__).resolve().parents[1]
STRATEGY_ID = "SH-CANARY-ELIG-KXINXU-001"
ALLOWED_SERIES = ("KXINXU",)  # pre-registered; sports and documented-block families are NOT allowed
SPREAD_CAP = 0.05
MIN_LEAD_S = 2 * 3600
CLIENT_ID_PREFIX = "sh8d9ce0e1-canary"

PREREG_PATH = ROOT / "strategies_prereg" / "8d9ce0e1a7c3f512__SH-CANARY-ELIG-KXINXU-001_v1.0.0.json"
SEAL_PATH = ROOT / "data" / "canary" / "prereg_seal__sh8d9ce0e1.json"
LEDGER_PATH = ROOT / "data" / "canary" / "canary_ledger__sh8d9ce0e1.jsonl"
EVIDENCE_PATH = ROOT / "data" / "canary" / "canary_evidence__sh8d9ce0e1.json"

GENESIS = "0" * 64


class CanaryRefused(Exception):
    """A pre-registered stop rule fired. Nothing was sent."""


# ---------------------------------------------------------------- utilities
def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def verify_prereg_seal(prereg_path: Path = PREREG_PATH, seal_path: Path = SEAL_PATH) -> dict:
    """Refuse unless the prereg file is byte-identical to the sealed hash."""
    if not prereg_path.exists() or not seal_path.exists():
        raise CanaryRefused("prereg or seal file missing")
    seal = json.loads(seal_path.read_text(encoding="utf-8"))
    actual = _sha256_bytes(prereg_path.read_bytes())
    if seal.get("strategy_id") != STRATEGY_ID or seal.get("sha256") != actual:
        raise CanaryRefused(f"prereg hash mismatch: sealed={seal.get('sha256')} actual={actual}")
    return {"strategy_id": STRATEGY_ID, "prereg_sha256": actual}


def _event_hash(seq, ts, event, data, prev_hash) -> str:
    body = json.dumps({"seq": seq, "ts": ts, "event": event, "data": data, "prev_hash": prev_hash},
                      sort_keys=True, separators=(",", ":"))
    return _sha256_bytes(body.encode())


def read_ledger(path: Path = LEDGER_PATH) -> list[dict]:
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    prev = GENESIS
    for i, row in enumerate(rows):
        if row["seq"] != i or row["prev_hash"] != prev:
            raise CanaryRefused(f"ledger chain broken at seq {i}")
        if row["hash"] != _event_hash(row["seq"], row["ts"], row["event"], row["data"], row["prev_hash"]):
            raise CanaryRefused(f"ledger hash mismatch at seq {i}")
        prev = row["hash"]
    return rows


def append_event(event: str, data: dict, path: Path = LEDGER_PATH) -> dict:
    rows = read_ledger(path)
    prev = rows[-1]["hash"] if rows else GENESIS
    seq = len(rows)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    row = {"seq": seq, "ts": ts, "event": event, "data": data, "prev_hash": prev}
    row["hash"] = _event_hash(seq, ts, event, data, prev)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def check_ledger_allows_run(rows: list[dict]) -> None:
    """Stop rules from the prereg: unknown state blocks everything; one placement ever."""
    open_attempts = []
    for row in rows:
        if row["event"] == "order_attempt":
            open_attempts.append(row["data"].get("attempt_id"))
        elif row["event"] in ("order_result", "order_result_geo_rejected"):
            aid = row["data"].get("attempt_id")
            if aid in open_attempts:
                open_attempts.remove(aid)
    if open_attempts:
        raise CanaryRefused(f"unknown state: attempt(s) without a result {open_attempts}; reconcile first")
    if any(r["event"] == "order_result" and r["data"].get("accepted") for r in rows):
        raise CanaryRefused("canary already placed and accepted once; orders_ever=1 is exhausted")


def client_order_id_for(ticker: str, day: str) -> str:
    digest = hashlib.sha256(f"{STRATEGY_ID}|{ticker}|{day}".encode()).hexdigest()[:12]
    return f"{CLIENT_ID_PREFIX}-{digest}"


# ---------------------------------------------------------------- selection
def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def select_market(markets: list[dict], now_s: float) -> dict | None:
    """Pre-registered selection rule (see the prereg 'selection_rule')."""
    candidates = []
    for m in markets:
        if (m.get("status") or "").lower() not in ("open", "active"):
            continue
        if not any((m.get("ticker") or "").startswith(s + "-") for s in ALLOWED_SERIES):
            continue
        bid, ask = _f(m.get("yes_bid_dollars")), _f(m.get("yes_ask_dollars"))
        if bid is None or ask is None or not (0 < bid < ask < 1):
            continue
        if ask - bid > SPREAD_CAP + 1e-12:
            continue
        close = m.get("close_time")
        try:
            close_s = datetime.fromisoformat(close.replace("Z", "+00:00")).timestamp()
        except (AttributeError, ValueError):
            continue
        if close_s - now_s < MIN_LEAD_S:
            continue
        candidates.append((round(ask - bid, 6), close_s, m["ticker"], m))
    if not candidates:
        return None
    candidates.sort(key=lambda t: (t[0], t[1], t[2]))
    best = candidates[0][3]
    return {"ticker": best["ticker"], "series": best["ticker"].split("-")[0],
            "yes_bid_dollars": best["yes_bid_dollars"], "yes_ask_dollars": best["yes_ask_dollars"],
            "close_time": best.get("close_time"), "title": (best.get("title") or "")[:160],
            "price_ranges": best.get("price_ranges"), "candidates_considered": len(candidates)}


def _order_id(resp: dict) -> str | None:
    if not isinstance(resp, dict):
        return None
    inner = resp.get("order") if isinstance(resp.get("order"), dict) else resp
    return inner.get("order_id") or inner.get("id")


# ---------------------------------------------------------------- run
def run(client: KalshiClient, *, mode: str, now_s: float | None = None,
        prereg_path: Path = PREREG_PATH, seal_path: Path = SEAL_PATH,
        ledger_path: Path = LEDGER_PATH, evidence_path: Path = EVIDENCE_PATH) -> dict:
    if mode not in ("dry-run", "live"):
        raise ValueError("mode must be dry-run or live")
    now_s = time.time() if now_s is None else now_s
    run_id = hashlib.sha256(f"{now_s}|{mode}".encode()).hexdigest()[:12]
    record: dict = {"run_id": run_id, "mode": mode, "strategy_id": STRATEGY_ID,
                    "started_utc": datetime.fromtimestamp(now_s, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "base_url": client.base_url, "status": None}
    try:
        record["seal"] = verify_prereg_seal(prereg_path, seal_path)
        rows = read_ledger(ledger_path)
        check_ledger_allows_run(rows)
        record["ledger_events_before"] = len(rows)

        # Preflight: read-only, signed, nothing placed.
        exch = client.request("GET", "/exchange/status", signed=False)
        record["exchange"] = {"trading_active": exch.get("trading_active"),
                              "exchange_active": exch.get("exchange_active")}
        resting = (client.get_orders(status="resting") or {}).get("orders") or []
        record["resting_orders_total"] = len(resting)

        mk = client.get_markets(series_ticker=ALLOWED_SERIES[0], status="open", limit=200)
        markets = mk.get("markets") or []
        record["markets_listed"] = len(markets)
        target = select_market(markets, now_s)
        if target is None:
            record.update(status="no_eligible_market",
                          note="no open market met the selection rule; nothing sent")
            return _finish(record, evidence_path)
        record["target"] = target

        if any(o.get("ticker") == target["ticker"] for o in resting):
            raise CanaryRefused(f"resting order already exists on {target['ticker']}")
        if any(str(o.get("client_order_id", "")).startswith(CLIENT_ID_PREFIX) for o in resting):
            raise CanaryRefused("a resting canary order already exists")

        day = datetime.fromtimestamp(now_s, timezone.utc).strftime("%Y-%m-%d")
        cid = client_order_id_for(target["ticker"], day)
        price = target["yes_bid_dollars"]
        record["order_plan"] = {"action": "buy", "side": "yes", "count": 1,
                                "yes_price_dollars": price, "client_order_id": cid,
                                "time_in_force": "good_till_canceled"}

        if mode == "dry-run":
            record.update(status="dry_run_ok", note="preflight passed; no order sent")
            return _finish(record, evidence_path)

        attempt_id = hashlib.sha256(f"{cid}|{time.time()}".encode()).hexdigest()[:16]
        # Ledger BEFORE send: an attempt without a result blocks later runs (incident #182 lesson).
        append_event("order_attempt", {"attempt_id": attempt_id, "run_id": run_id,
                                       "ticker": target["ticker"], "client_order_id": cid,
                                       "price_dollars": price, "count": 1}, ledger_path)
        try:
            from decimal import Decimal
            resp = client.place_order(ticker=target["ticker"], action="buy", side="yes", count=1,
                                      yes_price_dollars=Decimal(str(price)), client_order_id=cid,
                                      price_ranges=target.get("price_ranges"))
        except GeoRestrictedError as e:
            append_event("order_result_geo_rejected", {"attempt_id": attempt_id, "run_id": run_id,
                                                       "ticker": target["ticker"],
                                                       "error": str(e)[:200]}, ledger_path)
            record.update(status="rejected_geo",
                          note="geo/restriction 403 from the runner; recorded, not retried")
            return _finish(record, evidence_path)
        except KalshiError as e:
            append_event("order_result", {"attempt_id": attempt_id, "run_id": run_id,
                                          "accepted": False, "error": str(e)[:200]}, ledger_path)
            record.update(status="error", note="create failed; not retried in this run",
                          error=str(e)[:200])
            return _finish(record, evidence_path)

        oid = _order_id(resp)
        append_event("order_result", {"attempt_id": attempt_id, "run_id": run_id,
                                      "accepted": bool(oid), "order_id": oid}, ledger_path)
        record["create"] = {"accepted": bool(oid), "order_id": oid, "client_order_id": cid}
        if not oid:
            record.update(status="inconclusive", note="create returned no order id")
            return _finish(record, evidence_path)

        # Cancel immediately; the pre-registered pass needs reduced_by 1.00.
        try:
            # Route by ticker: an order_id alone goes to shard 0 and returns 404 if the order rests elsewhere.
            # The signer strips the query string, so the signature covers the bare path.
            c = client.request("DELETE", f"/portfolio/events/orders/{oid}?market_ticker={target['ticker']}")
            reduced = (c or {}).get("reduced_by")
            append_event("cancel_result", {"attempt_id": attempt_id, "run_id": run_id,
                                           "order_id": oid, "reduced_by": reduced}, ledger_path)
            record["cancel"] = {"ok": True, "reduced_by": reduced}
            record["status"] = "pass" if str(reduced) in ("1.00", "1") else "inconclusive"
            record["note"] = ("eligibility observed: create accepted and cancelled (reduced_by 1.00)"
                              if record["status"] == "pass" else "cancel did not confirm reduced_by 1.00")
        except KalshiError as e:
            append_event("cancel_result", {"attempt_id": attempt_id, "run_id": run_id,
                                           "order_id": oid, "error": str(e)[:200]}, ledger_path)
            record.update(status="inconclusive", note="create accepted but cancel failed: reconcile the resting order",
                          cancel={"ok": False, "error": str(e)[:200]})
        return _finish(record, evidence_path)
    except CanaryRefused as e:
        record.update(status="refused", note=str(e))
        return _finish(record, evidence_path)


def _finish(record: dict, evidence_path: Path) -> dict:
    record["finished_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc = {"schema": "canary_evidence.v1", "strategy_id": STRATEGY_ID, "runs": []}
    if evidence_path.exists():
        doc = json.loads(evidence_path.read_text(encoding="utf-8"))
    doc.setdefault("runs", []).append(record)
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return record


def make_client() -> KalshiClient:
    key_id, pem = os.environ.get("KALSHI_KEY_ID"), os.environ.get("KALSHI_PRIVATE_KEY")
    if not key_id or not pem:
        raise SystemExit("KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set (GitHub Actions secrets)")
    return KalshiClient(key_id=key_id, private_key_pem=pem, base_url=KALSHI_DEMO_BASE_URLS[0])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mode", choices=["dry-run", "live"], required=True)
    args = ap.parse_args(argv)
    rec = run(make_client(), mode=args.mode)
    print(json.dumps({k: rec.get(k) for k in ("run_id", "mode", "status", "note", "target", "create", "cancel")},
                     indent=2, default=str))
    return 0 if rec.get("status") in ("pass", "dry_run_ok", "no_eligible_market", "rejected_geo") else 1


if __name__ == "__main__":
    sys.exit(main())
