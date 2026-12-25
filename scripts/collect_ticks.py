#!/usr/bin/env python3
"""Price-time collector (24/7-style tracking via frequent Actions cron + optional WS).
Ingests Kalshi demo public markets, stores (price USD, epoch seconds) ticks, flags >=$0.10 jumps.
Safe without credentials (public reads). Never places orders."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings
from savehumanity.db import connect, log_limitation
from savehumanity.kalshi_client import KalshiDemoClient
from savehumanity.pipeline import ingest_kalshi_markets
from savehumanity.analysis import flag_jumps

def main() -> int:
    s = Settings(); c = connect(s.db_path)
    client = KalshiDemoClient()
    ing = ingest_kalshi_markets(c, client)
    jumps = 0
    tickers = [r["ticker"] for r in c.execute("SELECT DISTINCT ticker FROM price_ticks").fetchall()]
    for t in tickers[:200]:
        try: jumps += len(flag_jumps(c, t, s.jump_usd))
        except Exception as e: log_limitation(c, "jump-flag", f"{t}: {e}", "see analysis.flag_jumps")
    out = {"ticks_ingested": ing["ticks"], "jump_flags_total_new": jumps,
           "category_ok": sum(1 for v in ing["categories"].values() if v.get("ok")),
           "errors_sample": ing["errors"][:3]}
    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__": raise SystemExit(main())
