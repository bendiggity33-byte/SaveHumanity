#!/usr/bin/env python3
"""Price-integrity probe (branch arena/385f96db, read-only).

Runs after a `--mode collect` cycle against the Kalshi DEMO API in GitHub Actions
and prints the numbers that verify the 2026-12-25 dead-book fix on live data:

  * how many ingested markets actually have a two-sided book right now,
  * how many ticks were written vs skipped as dead-book,
  * what the move scan suppressed (open_book / warmup / young_series),
  * the genuine >= $0.10 moves, if any.

Never places an order and never writes to the repository (read-only permissions).
Writes a JSON + Markdown report into the directory passed as argv[1].
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Running as `python scripts/...` puts scripts/ on sys.path, not the repo root.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> int:
    from savehumanity import db as dbmod
    from savehumanity.price_tracker import audit_logged_moves, detect_moves, time_price_decay

    db_path = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/probe.db")
    out_dir = Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/probe_out")
    out_dir.mkdir(parents=True, exist_ok=True)
    conn = dbmod.connect(db_path)

    q = conn.execute(
        "SELECT COUNT(*) n,"
        " SUM(CASE WHEN yes_bid>0 AND yes_ask<1 AND yes_bid<=yes_ask THEN 1 ELSE 0 END) live,"
        " SUM(CASE WHEN yes_bid=0 AND yes_ask=0 THEN 1 ELSE 0 END) zero_zero,"
        " SUM(CASE WHEN yes_bid=0 AND yes_ask>=0.99 THEN 1 ELSE 0 END) zero_one"
        " FROM markets").fetchone()
    ticks = conn.execute(
        "SELECT COUNT(*) n,"
        " SUM(CASE WHEN yes_bid>0 AND yes_ask<1 AND yes_bid<=yes_ask THEN 1 ELSE 0 END) live,"
        " SUM(CASE WHEN yes_mid IS NULL THEN 1 ELSE 0 END) no_mid FROM price_ticks").fetchone()

    diag: dict = {}
    moves = detect_moves(conn, threshold_usd=0.10, lookback_s=3600.0, diag=diag,
                         news_fetcher=None)  # no network: news lookup happens in the pipeline
    audit = audit_logged_moves(conn)
    decay = time_price_decay(conn, buckets=3)

    report = {
        "probe": "price-integrity (arena/385f96db)",
        "markets_total": q["n"], "markets_live_book": q["live"] or 0,
        "markets_dead_book_zero_zero": q["zero_zero"] or 0,
        "markets_dead_book_zero_one": q["zero_one"] or 0,
        "ticks_total": ticks["n"], "ticks_live_book": ticks["live"] or 0,
        "ticks_no_mid": ticks["no_mid"] or 0,
        "move_scan": diag, "moves_logged_now": len(moves),
        "moves_by_class": audit["by_class"], "real_moves": audit["real_moves"],
        "artifacts": audit["artifacts"], "decay_buckets": decay,
    }
    (out_dir / "price_integrity_probe.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    lines = ["# PRICE-INTEGRITY PROBE (live Kalshi DEMO, read-only)", ""]
    lines.append(f"- Markets ingested: {report['markets_total']} "
                 f"({report['markets_live_book']} with a two-sided book, "
                 f"{report['markets_dead_book_zero_zero']} bid0/ask0, "
                 f"{report['markets_dead_book_zero_one']} bid0/ask100)")
    lines.append(f"- Ticks written this cycle: {report['ticks_total']} "
                 f"({report['ticks_live_book']} live-book, {report['ticks_no_mid']} stored without a mid)")
    lines.append(f"- Move scan: {diag}")
    lines.append(f"- Moves logged: {report['moves_logged_now']}; audit classes: {audit['by_class']}")
    lines.append(f"- Time-to-close buckets: {decay}")
    (out_dir / "PRICE_INTEGRITY_PROBE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
