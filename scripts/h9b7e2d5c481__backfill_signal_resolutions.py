#!/usr/bin/env python3
"""Backfill exchange resolutions for the exact tickers the model signalled.

Session ``arena/214a4f89-savehumanity`` ("Kalshi github 4.0").

**Why this exists.** ``reports/SIGNAL_ROI_RANKING.md`` can only rank signals
that have a verified outcome. On 2026-12-29 that was 51 resolved of 297 stored
signals: 120 were synthetic fixtures (never settle, excluded by rule) and 126
were waiting on events that had not finished. As events finish, the generic
``ingest_resolutions`` sweep has to *page past* everything else in the settled
list before it reaches a particular old ticker, so a signalled market can sit
unresolved long after the exchange settled it. This script asks the demo API
for each signalled ticker **by name** (``GET /markets/{ticker}``), which is
one request per ticker and cannot be crowded out.

**Safety.**

* READ-ONLY on the exchange: ``GET /markets/{ticker}`` and nothing else. There
  is no order path in this file — no ``place_order`` call, no order id.
* DEMO only: the client refuses a non-demo base URL (``kalshi_client`` asserts
  this), and credentials come from the ``KALSHI_KEY_ID`` / ``KALSHI_PRIVATE_KEY``
  Actions secrets. Nothing is printed that could contain the key.
* ``--dry-run`` is the default. Writing requires ``--apply``.
* Rows are written through the SAME upsert the ingest path uses
  (``kalshi_markets._upsert_resolution_row``), labelled ``source='kalshi_demo'``,
  so provenance stays identical to every other resolution row.
* Synthetic ``-SEED-`` tickers are skipped: they are fictional, so asking the
  exchange about them would only pollute the log.

Usage (Actions sets the secrets; locally this is a dry run with no client)::

    python3 scripts/h9b7e2d5c481__backfill_signal_resolutions.py --dry-run
    python3 scripts/h9b7e2d5c481__backfill_signal_resolutions.py --apply --limit 50
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity.config import Config                      # noqa: E402
from savehumanity.kalshi_markets import _upsert_resolution_row  # noqa: E402
from savehumanity.db import log_limitation                   # noqa: E402

DEFAULT_DB = ROOT / "data" / "savehumanity.db"
OUT_JSON = ROOT / "data" / "roi" / "resolution_backfill_latest.json"


def candidate_tickers(conn, *, include_synthetic: bool = False,
                      include_settled: bool = False) -> list[dict]:
    """Signalled tickers with no resolution row yet, newest signal first."""
    # n_signals counts only signals the resolver could ever score: a signal
    # whose game is SEED_SYNTHETIC is excluded by rule upstream, so buying a
    # resolution for it would cost a request and change nothing.
    sql = """
        SELECT s.ticker,
               SUM(CASE WHEN COALESCE(g.source,'') = 'SEED_SYNTHETIC' THEN 0 ELSE 1 END)
                                       AS n_signals,
               MAX(s.ts)               AS last_signal_ts,
               MIN(s.ts)               AS first_signal_ts,
               MAX(m.close_time)       AS close_time,
               MAX(m.series_ticker)    AS series_ticker
          FROM signals s
          LEFT JOIN games g   ON g.game_id   = s.game_id
          LEFT JOIN markets m ON m.ticker    = s.ticker
         WHERE s.ticker IS NOT NULL
        """
    params: list = []
    if not include_settled:
        sql += (" AND NOT EXISTS (SELECT 1 FROM market_resolutions r "
                "WHERE r.ticker = s.ticker)")
    if not include_synthetic:
        sql += " AND UPPER(s.ticker) NOT LIKE '%-SEED-%'"
    sql += (" GROUP BY s.ticker "
            "HAVING SUM(CASE WHEN COALESCE(g.source,'') = 'SEED_SYNTHETIC' "
            "THEN 0 ELSE 1 END) > 0 "
            "ORDER BY last_signal_ts DESC, s.ticker")
    conn.row_factory = sqlite3.Row
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def _result_of(market_payload: dict) -> tuple[str | None, dict]:
    """Extract (result, market) from a GET /markets/{ticker} response."""
    m = (market_payload or {}).get("market") or {}
    result = str(m.get("result") or "").strip().lower()
    status = str(m.get("status") or "").strip().lower()
    if result in ("yes", "no"):
        return result, m
    if status in ("settled", "finalized") and result in ("", "void", "cancelled"):
        return None, m
    return None, m


def _write_summary(summary: dict, out_path: str | Path | None) -> None:
    if not out_path:
        return
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run(db_path: str | Path = DEFAULT_DB, *, apply: bool = False, limit: int | None = None,
        client=None, sleep_s: float = 0.0, out_path: str | Path | None = OUT_JSON) -> dict:
    db_path = Path(db_path)
    started = time.time()
    summary: dict = {
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started)),
        "db": str(db_path), "apply": bool(apply), "dry_run": not apply,
        "mode": "no-client", "candidates": 0, "queried": 0, "resolved": 0,
        "already_settled_exchange_but_no_result": 0, "still_open": 0, "errors": [],
        "written": [], "skipped": [],
    }
    conn = sqlite3.connect(str(db_path))
    try:
        cands = candidate_tickers(conn)
        summary["candidates"] = len(cands)
        summary["signals_covered"] = sum(int(c["n_signals"] or 0) for c in cands)
        if limit is not None:
            cands = cands[:limit]
        if client is None:
            key_id = os.environ.get("KALSHI_KEY_ID")
            pem = os.environ.get("KALSHI_PRIVATE_KEY")
            if not key_id or not pem:
                summary["errors"].append(
                    "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set — nothing queried "
                    "(this script never falls back to an unauthenticated sweep)")
                log_limitation(conn, "roi_ranking",
                               "resolution backfill skipped: demo credentials absent",
                               "signalled tickers stay PENDING; ROI ranking sample does not grow",
                               "run in GitHub Actions where the secrets exist", status="open")
                summary["signals_newly_scoreable"] = 0
                _write_summary(summary, out_path)
                return summary
            from savehumanity.kalshi_client import KalshiClient
            client = KalshiClient(key_id=key_id, private_key_pem=pem)
        summary["mode"] = "kalshi_demo_read_only"
        cfg = Config()
        now = time.time()
        for c in cands:
            ticker = c["ticker"]
            try:
                payload = client.get_market(ticker)
                summary["queried"] += 1
                result, market = _result_of(payload)
                if result is None:
                    status = str(market.get("status") or "unknown")
                    if status in ("settled", "finalized"):
                        summary["already_settled_exchange_but_no_result"] += 1
                        summary["skipped"].append({"ticker": ticker, "why": f"settled:{status}"})
                    else:
                        summary["still_open"] += 1
                        summary["skipped"].append({"ticker": ticker, "why": status})
                    continue
                market.setdefault("ticker", ticker)
                if apply:
                    _upsert_resolution_row(conn, market, cfg, now)
                    summary["written"].append({"ticker": ticker, "result": result,
                                               "n_signals": c["n_signals"]})
                else:
                    summary["written"].append({"ticker": ticker, "result": result,
                                               "n_signals": c["n_signals"],
                                               "would_write": True})
                summary["resolved"] += 1
                if sleep_s:
                    time.sleep(sleep_s)
            except Exception as e:  # network/API errors never abort the sweep
                summary["errors"].append(f"{ticker}: {type(e).__name__}: {e}")
        if apply and summary["resolved"]:
            conn.commit()
            from savehumanity.ledger import append_entry
            append_entry(conn, "resolution_backfill", {
                "tickers_resolved": summary["resolved"],
                "applied": True,
                "dry_run": False,
                "queried": summary["queried"],
            })
            conn.commit()
        summary["signals_newly_scoreable"] = sum(w["n_signals"] for w in summary["written"])
        summary["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time()))
        _write_summary(summary, out_path)
        return summary
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--apply", action="store_true", help="write resolutions (default: dry run)")
    ap.add_argument("--dry-run", action="store_true", help="explicit no-write (default)")
    ap.add_argument("--limit", type=int, default=None, help="max tickers to query")
    ap.add_argument("--sleep", type=float, default=0.0, help="seconds between requests")
    ap.add_argument("--out", default=str(OUT_JSON))
    args = ap.parse_args(argv)
    apply = bool(args.apply and not args.dry_run)
    summary = run(args.db, apply=apply, limit=args.limit, sleep_s=args.sleep,
                  out_path=args.out)
    keys = ("dry_run", "mode", "candidates", "signals_covered", "queried", "resolved",
            "still_open", "already_settled_exchange_but_no_result",
            "signals_newly_scoreable")
    print(json.dumps({k: summary.get(k) for k in keys}, indent=2))
    for e in summary["errors"][:10]:
        print(f"error: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
