# Price-as-a-Function-of-Time Research

Implementation: `src/price_time__sh3891f723be76232d.py` + WS ticker/trade handler
in `src/kalshi_client__sh3540e5294dff36ee.py`.

## What is recorded (every snapshot)
ticker, title, bid/ask/last/mid in **USD**, volume/OI, retrieved-at, and clocks:
**seconds since open**, **seconds since created**, seconds to close.

## Studies this enables (futures, forex-style, perps, sports, weather, politics…)
1. **Time-to-resolution convergence:** price vs seconds-to-close buckets.
2. **Listing-age effect:** newly listed contracts (e.g. 2026-12-25 21:06:23Z NBA
   demo listings, $0.00 book) vs aged ones — early prices are placeholders, not signals.
3. **Jump archaeology:** every ≥$0.10 move within 1h is flagged with news-search
   aid links (Google News query + Kalshi market page). Searches are aids, not
   evidence — articles must be opened and cited.
4. **Momentum vs overreaction:** does a ≥$0.10 jump continue or revert next hour?
5. **Event latency:** weather/injury/econ releases → seconds to first big jump.

## Cadence
REST snapshot every run (Actions cron) + WS streaming in the collect workflow
(time-boxed). All rows append to `data/prices/price_time_snapshots.jsonl`.
