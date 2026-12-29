# DATA AUDIT — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T21:11:48Z

## Coverage

| Metric | Value |
|---|---|
| Markets (tickers) with price data | 49,476 |
| Executable quotes (bid/ask) | 491,799 |
| Trade prints | 152,817 |
| Archive span (hours) | 73.6 |
| Horizon events | 14,368 |
| Settlement decision points | 721 |
| Resolved markets (verified outcomes) | 390 |
| Markets with both a label and price history | 390 |

### Ingest row counts by source

| Source | Rows |
|---|---|
| `db_price_ticks` | 36,181 |
| `market_snapshots` | 17,619 |
| `official_tick_csv` | 119,403 |
| `poll_snapshots` | 300 |
| `rotated_time_price` | 100,419 |
| `ws_time_price_archive` | 471,683 |

### Markets by category

| Category | Markets with events |
|---|---|
| Baseball | 70 |
| Commodities | 420 |
| Cricket | 44 |
| Crypto | 8,531 |
| Culture | 413 |
| Economics | 402 |
| Elections/Politics | 148 |
| Esports | 1,711 |
| Finance | 154 |
| Intl Basketball | 782 |
| Intl Hockey | 53 |
| Mentions | 27 |
| Multivariate (MVE) | 2,113 |
| NBA | 17,188 |
| NCAA Football | 530 |
| NCAA Men's Basketball | 542 |
| NCAA Women's Basketball | 350 |
| NFL | 10,123 |
| NHL | 634 |
| Other | 1,842 |
| Perps/Futures | 24 |
| Politics | 49 |
| Soccer | 2,055 |
| Tech/Science | 9 |
| Tennis | 120 |
| Weather | 1,142 |

## Settlement coverage (S-40-02 diagnosis)

| | Markets |
|---|---|
| Verified labels | 390 |
| …with a price series object | 390 |
| …of which **zero quotes** in the archive | 99 |
| …in the settlement event universe | 157 |
| Excluded from the settlement universe | 233 |

The exclusion is mostly **missing data, not sampling design**: 99
labelled markets have no quotes at all in the committed archive, so no
builder variant can form an event from them. Builder variants measured this
session (offline, against the frozen u2 builder) confirm the ceiling: adding
300s/600s leads gains 1 ticker; lookback=1 gains 15 tickers but degrades the
jump-window statistics every gate consumes; a dense 900s lead grid gains 34
tickers while tripling decision points per market (worse design effect).
S-40-02 therefore cannot be fixed offline — it needs live quote archiving
for markets that will resolve, which only the GitHub Actions cycle can do.
Until then the settlement study rests on the same small independent-event
count, and §4b's intervals stay wide for that reason.


## Verification status

* Prices come from the committed WS archive, polled snapshots, official CSV
  exports and the SQLite store; every quote keeps a source tag.
* Settlement labels come from the resolution log (highest precedence), the
  tracker state, then inline lifecycle events. Conflicts are recorded, never
  merged silently (`labels.label_conflicts()`).
* **Nothing here is a live feed.** The sandbox this session ran in has no
  egress to Kalshi, ESPN or the NWS (TLS terminated at the proxy), so all
  collection is from already-committed data. Fresh collection requires the
  GitHub Actions runner, which does have egress.

