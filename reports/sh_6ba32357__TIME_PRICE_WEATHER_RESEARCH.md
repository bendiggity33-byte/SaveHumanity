# Time×Price Microstructure, Weather Forecast Study & Ledger Audit (`sh_6ba32357`)

- **Generated (UTC):** `2026-12-28T00:32:59.823755+00:00`
- **Session / Branch:** `arena/6ba32357-savehumanity`
- **Claim Issue:** [#208](https://github.com/bendiggity33-byte/SaveHumanity/issues/208)
- **Data mode:** Strictly read-only against verified workspace archives (`data/savehumanity.db`, `data/sh8b3f2a9c_*.jsonl`).

## 1. Canonical Database Snapshot

- **Markets:** 26,227
- **Price Ticks:** 35,217
- **Price Moves (≥$0.10):** 4,231
- **Signals / Validation Gate Rows:** 193 / 1,930
- **Simulations:** 52
- **Trades (demo):** 10
- **Ledger Entries:** 640 (`chain_links_ok=639`, `chain_links_broken=0`)

## 2. Markets Ranked by Volume & Count (by Category)

| Category | Markets | Avg Spread (USD) | Total Volume | Open Interest |
|---|---:|---:|---:|---:|
| Other | 10,686 | 0.3556 | 211,436 | 192,265 |
| NBA | 9,796 | 0.2131 | 4,670,756 | 581,036 |
| NFL | 4,569 | 0.0883 | 23,085,463 | 1,419,469 |
| NCAA Football | 368 | 0.1648 | 10,155,138 | 159,450 |
| NCAA Men's Basketball | 333 | 0.0811 | 1,297,331 | 88,893 |
| Crypto | 255 | 0.0000 | 0 | 0 |
| Weather | 120 | 0.0000 | 0 | 0 |
| NCAA Women's Basketball | 100 | 0.0400 | 46 | 0 |

## 3. Price-USD vs Seconds-to-Close Curve

| Time-to-Close Bucket | Ticks | Avg Price (USD) | Avg Spread (USD) |
|---|---:|---:|---:|
| <=1h (0-3600s) | 75 | 0.5163 | 0.4008 |
| 1h-6h | 383 | 0.0923 | 0.1572 |
| 6h-24h | 1,327 | 0.0077 | 0.0147 |
| 1d-7d | 28,894 | 0.1847 | 0.2454 |
| >7d | 4,510 | 0.3101 | 0.5328 |

## 4. Sharp Price Jumps (≥$0.10 in Either Direction)

- **Total jumps:** 4,231 (`up=3,677`, `down=554`)
- **Mean |move|:** $0.4409 | **Max |move|:** $0.995
- **News-link status breakdown:** `{"NO_NEWS_FOUND": 3793, "LINKED": 21, "NEWS_FETCH_FAILED: HTTP Error 429: Too Many Requests": 27, "PENDING_NEWS_LOOKUP": 3, "NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable": 387}`

| Ticker | Timestamp | From (USD) | To (USD) | Move (USD) | News Status |
|---|---|---:|---:|---:|---|
| `KXNFLRRYDS-26DEC25BUFDEN-DENJCOLEMAN20-45` | 1798242271.0185595 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNBATOTAL-26DEC25PHILAL-208` | 1798243173.9639394 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNFLREC-26DEC25BUFDEN-BUFKCOLEMAN0-1` | 1798243173.944116 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNFLRRYDS-26DEC25BUFDEN-BUFJCOOK4-75` | 1798243173.9563541 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-1` | 1798248883.814558 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-2` | 1798250974.1344354 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-3` | 1798251821.7883728 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNFLRRYDS-26DEC25LARSEA-SEAEWILSON23-56` | 1798251822.1134374 | 0.0 | 0.995 | 0.995 | NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable |
| `KXNFLRECYDS-26DEC25LARSEA-LARKWILLIAMS23-5` | 1798253815.3927875 | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| `KXNBATOTAL-26DEC25PHILAL-208` | 1798243352.8154824 | 0.0 | 0.99 | 0.99 | NO_NEWS_FOUND |

## 5. Validation Gate Pass Rates (10-Gate Architecture)

| Gate | Passed | Total | Pass Rate |
|---|---:|---:|---:|
| `CONCENTRATION` | 193 | 193 | 100.0% |
| `EVENT_INTEGRITY` | 89 | 89 | 100.0% |
| `INJURY_RISK` | 104 | 104 | 100.0% |
| `LUCK_BAND` | 104 | 104 | 100.0% |
| `SAMPLE_MC` | 193 | 193 | 100.0% |
| `FRESHNESS` | 170 | 193 | 88.1% |
| `EDGE_VS_MARKET` | 67 | 89 | 75.3% |
| `AGREEMENT` | 130 | 193 | 67.4% |
| `LIQUIDITY` | 91 | 193 | 47.1% |
| `PROVENANCE` | 89 | 193 | 46.1% |
| `EDGE_EV` | 59 | 193 | 30.6% |
| `RISK_LIMITS` | 42 | 193 | 21.8% |

- **Signal decisions:** `{"BET": 12, "REJECT": 181}`

## 6. Two-Estimator Disagreement Summary

- **Simulations:** 52
- **Mean |A − B| disagreement:** 0.1838
- **Std dev disagreement:** 0.1217
- **Max disagreement:** 0.3857

## 7. Kalshi Resolutions Archive (`sh8b3f2a9c_74c494d2_resolutions.jsonl`)

- **Total resolved markets:** 314
- **Result counts:** `{"no": 267, "yes": 47}`

| Series Prefix | Total | YES | NO |
|---|---:|---:|---:|
| `KXBTC` | 160 | 0 | 160 |
| `KXRAIN` | 84 | 16 | 68 |
| `KXNBAGAME` | 22 | 11 | 11 |
| `KXNFLGAME` | 20 | 10 | 10 |
| `KXDOGE15M` | 16 | 8 | 8 |
| `KXHIGHNY` | 12 | 2 | 10 |

## 8. Weather Forecast vs Observation Archive Audit

- **DB weather rows:** `events=6`, `revisions=18`, `actuals=0`
- **Observations JSONL:** total=25, ok=17, failed=8
- **Forecasts JSONL:** total=24, ok=16, failed=8

## 9. High-Priority Questions to Increase Performance

1. Which of the 10 validation gates drives the largest out-of-sample Brier-score improvement when ablated individually?
2. For sharp ≥$0.10 jumps, what fraction occur in the final 3,600 seconds before close vs earlier, and which news sources arrive fastest?
3. How does Kalshi weather forecast-revision magnitude correlate with contract price moves once `weather_actuals` are populated by GitHub Actions?
4. At what Estimator A vs B disagreement threshold does 1-unit standardized betting maximize risk-adjusted ROI?
5. Do short-duration crypto contracts (`KXDOGE15M`, etc.) exhibit systematic YES/NO resolution bias near close?

## 10. Flagged for Review / Limitations

- Sandbox direct TLS to `api.weather.gov` and live Kalshi hosts is blocked; `ok=false` forecast rows reflect sandbox transport limits rather than missing NWS data. Scheduled GitHub Actions runs remain the canonical collector.
- `weather_actuals`, `settlements`, and `market_resolutions` in `data/savehumanity.db` currently have 0 rows; resolution analysis above uses the separately collected `data/sh8b3f2a9c_74c494d2_resolutions.jsonl` archive.
- This study made zero live or demo POST orders.
