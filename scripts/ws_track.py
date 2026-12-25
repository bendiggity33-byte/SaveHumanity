#!/usr/bin/env python3
"""Stream Kalshi demo ticker WS for N seconds into the price-time DB.
Usage: python scripts/ws_track.py --seconds 120 --tickers KXHIGHNY-.. (repeatable/comma-sep)
Without credentials it still tries the public subscribe; handshake auth errors are reported, not hidden.
Falls back (with a clear message) to REST polling when the websockets package is absent."""
import argparse, asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings
from savehumanity.ws_tracker import run_stream

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=60)
    ap.add_argument("--tickers", default="", help="comma-separated market tickers (default: latest tickers in DB)")
    a = ap.parse_args()
    s = Settings()
    tickers = [t.strip() for t in a.tickers.split(",") if t.strip()]
    if not tickers:
        from savehumanity.db import connect
        c = connect(s.db_path)
        tickers = [r["ticker"] for r in c.execute("SELECT DISTINCT ticker FROM price_ticks ORDER BY ts_epoch DESC LIMIT 10").fetchall()]
    if not tickers:
        print(json.dumps({"ok": False, "error": "no tickers supplied and none in DB yet — run scripts/collect_ticks.py first"})); return 2
    res = asyncio.run(run_stream(tickers, a.seconds, db_path=s.db_path))
    print(json.dumps(res, indent=2)); return 0 if res.get("ok") else 2

if __name__ == "__main__": raise SystemExit(main())
