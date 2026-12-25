# SH-UID:unique_id('track-prices.py')
"""Price-time poller (24/7 via GitHub Actions cron): reads the Kalshi
DEMO public markets feed, appends (epoch_seconds, price) rows for the
watchlist, reports >=$0.10 jumps. Failures are logged and exit-neutral
so later work continues; unbounded retry loops are avoided by design
(the 5-minute cron is the retry)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sh8c4f2a9e1b7d6c.kalshi import KalshiDemoClient
from sh8c4f2a9e1b7d6c.tracker import append_price_row, detect_jumps, extract_market_rows, load_series

ROOT = Path(__file__).resolve().parent
PRICE_PATH = ROOT / "state" / "price-series__sh-98fac96a54f6fae7.jsonl"
WATCHLIST = [
    "KXNBGAME-26DEC25LALBOS-LAL", "KXNBGAME-26DEC25GSWDEN-GSW",
    "KXNBGAME-26DEC25NYKMIA-NYK", "KXNFLGAME-26DEC25KCBUF-KC",
]


def main() -> int:
    client = KalshiDemoClient()
    appended = 0
    for ticker in WATCHLIST:
        try:
            data = client.get_market(ticker)
            m = data.get("market", {})
            price = m.get("yes_ask") or m.get("yes_bid") or m.get("last_price")
            cents = (price * 100) if isinstance(price, (int, float)) and price > 1 else price
            append_price_row(PRICE_PATH, ticker, cents, "kalshi_demo_public")
            appended += 1
        except Exception as exc:
            print(f"WARN poll failed {ticker}: {type(exc).__name__}: {exc} (logged; continuing)")
    # generic discovery poll: first page of the public demo listing (all categories)
    try:
        listing = client.list_markets(limit=100)
        for ticker, cents in extract_market_rows(listing):
            append_price_row(PRICE_PATH, ticker, cents, "kalshi_demo_listing")
            appended += 1
    except Exception as exc:
        print(f"WARN listing poll failed: {type(exc).__name__}: {exc} (logged; continuing)")
    series = load_series(PRICE_PATH)
    jumps = detect_jumps(series, 10.0)
    print(f"appended={appended} jumps_total={len(jumps)}")
    for j in jumps[-5:]:
        print(json.dumps(j))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
