# SaveHumanity Deep Research Report (`arena/05e83428`, Issue #266)

- **Generated at (UTC):** `2026-12-28T06:55:27.605070+00:00`
- **Live Snapshot Status:** `LIVE 2026-12-28 (2026-12-28T06:52:40.190229+00:00)`
- **Environment Boundary:** Kalshi DEMO (`external-api.demo.kalshi.co`) ONLY — strictly READ-ONLY (`0` `POST /portfolio/orders` calls). Synthetic `SEED_SYNTHETIC` rows excluded from all metrics below.

---

## 1. Evidence & Dataset Inventory

| Store / Source | Tier | Sample Count | Notes |
|---|---|---:|---|
| `data/savehumanity.db` (`markets`) | Live DEMO | 33472 | Historical Dec 25–26 + canonical cycle |
| `data/savehumanity.db` (`price_ticks`) | Live DEMO | 36181 | **5910** genuine two-sided live quotes (`0 < bid <= ask < 1`) |
| Combined `market_resolutions` | Live DEMO | 1353 | DB (`0`) + `sh8b3f2a9c` JSONL + Dec 28 targeted lookups |
| `live_snapshot_20261228` (`markets`) | Live DEMO | 6791 | Two-sided live books: 1612 |
| NWS `api.weather.gov` stations | Tier A Official | 16 | Live forecasts + 16 METAR station feeds |
| ESPN 5-League Scoreboards | Tier B Public | 91 | NBA, NFL, NCAAF, NCAAMB, NCAWB; boxscore player logs=404 |
| NBA Injury PDF (`ak-static.cms.nba.com`) | Tier A Official | 14 | Pure-stdlib FlateDecode `BT..ET` parser; diffs=0 |

---

## 2. Empirical Hypotheses 1–5 (Time-Price, Calibration, Microstructure)

- **H1 & H4 (Calibration & Favourite-Longshot Bias):** On `n=68` finalized tickers matched with live two-sided ticks (`630` total live observations), overall latest-quote **Brier = 0.1789**, **Log-Loss = 0.5283** (`mean_pred = 0.5007` vs `actual_yes_rate = 0.5000`).
  - Longshots (`<$0.10`): `n=3`, `mean_pred=0.0300` vs `actual_yes=0.0000`.
  - Favorites (`>$0.90`): `n=3`, `mean_pred=0.9717` vs `actual_yes=1.0000`.
- **H2 (Jump Detection & News Attribution):** Out of **4242** persisted `price_moves`, **870** are genuine `REAL_MOVE` repricings and **3372** are listing/warmup artifacts (`{'WARMUP': 140, 'OPEN_BOOK_ARTIFACT': 3189, 'NO_BASELINE': 3, 'YOUNG_SERIES': 40, 'REAL_MOVE': 870}`). Replacing raw ticker strings in `pipeline.py` with `price_tracker.build_news_query` + `backfill_move_news` produced live backfill: attempted `30`, linked `29`.
- **H3 & H5 (UTC Liquidity & Expiry Theta Convergence):** Computed across 5 quantile `seconds_to_close` buckets (`time_price_decay`), 24h UTC microstructure (`utc_hour_liquidity`), and 5 resolution horizon buckets (`<1h`, `1-6h`, `6-24h`, `24-72h`, `>72h`).

| Horizon (`seconds_to_close`) | Resolved Tickers | Brier | Log-Loss | Mean Pred | Actual YES |
|---|---:|---:|---:|---:|---:|
| `<1h` | 2 | 0.2500 | 0.6931 | 0.5000 | 0.5000 |
| `1-6h` | 0 | — | — | — | — |
| `6-24h` | 0 | — | — | — | — |
| `24-72h` | 38 | 0.1632 | 0.4825 | 0.5003 | 0.5000 |
| `>72h` | 42 | 0.1756 | 0.5372 | 0.5017 | 0.5000 |

---

## 3. Canonical Fixes Landed in `savehumanity/`

1. **`savehumanity/kalshi_markets.py`:** Added explicit non-sports & player-prop discovery constants (`WEATHER_RESEARCH_SERIES`, `NON_SPORTS_RESEARCH_SERIES`, `SPORTS_PROP_SERIES`), `ingest_research_markets()`, and upgraded `ingest_resolutions()` with per-series settled sweeps + targeted single-market `GET /markets/{ticker}` lookups handling `status="finalized"`.
2. **`savehumanity/weather.py`:** Added 33-series `KALSHI_WEATHER_STATIONS` NWS registry, exact `-B`/`-T` continuity-corrected `parse_weather_contract` & `contract_prob`, NWS daily extrema & METAR parsers, `unexpected_weather_anomalies`, and `evaluate_weather_signals` (10 gates).
3. **`savehumanity/exits.py` & `settlement.py`:** Added `canceled`/`expired` order cleanup in `refresh_open_order_statuses()`, read-only `reconcile_demo_orders()`, and `reconcile_resolved_markets()` (preserving strict `verified=1` sports settlement!).
4. **`savehumanity/price_tracker.py`:** Added `build_news_query`, `cached_news_fetcher`, `backfill_move_news`, `utc_hour_liquidity`, and `calibration_and_convergence_by_resolutions`.
5. **`savehumanity/collectors.py` & `sports_data.py`:** Added 5-league `parse_espn_scoreboard_games`, `parse_espn_boxscore_logs`, `extract_pdf_text_clean`, coordinate-aware `parse_nba_injury_pdf` (verified 34/34 rows on real NBA PDFs), and `compute_last10_over_counts`.
