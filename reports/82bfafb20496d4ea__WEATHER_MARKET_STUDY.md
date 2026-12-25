# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-25T21:12:25.207462+00:00 · Mode: **SAMPLE**

**SYNTHETIC_FIXTURE weather study** — arithmetic is real, inputs are invented:

| Forecast issued (UTC) | Forecast high °F | Revision Δ °F |
|---|---|---|
| 2026-12-24T06:00:00Z | 44.0 | — |
| 2026-12-24T18:00:00Z | 46.0 | +2.0 |
| 2026-12-25T06:00:00Z | 47.0 | +1.0 |

Price reaction (nearest tick after each revision):

| Revision | Price before | Price after | Δ | Seconds to tick |
|---|---|---|---|---|
| 2026-12-24T18:00:00Z | 0.44 | 0.52 | +0.08 | 43200 |
| 2026-12-25T06:00:00Z | 0.52 | 0.5 | -0.02 | 43200 |
- Mean |price move| after a revision (fixture): 0.05
- Fixture reading: the warmer revisions coincide with the 'above' bracket rising (0.41→0.52) — the *mechanism* the live study tests with real NWS issues + Kalshi demo ticks + settlement actuals. Live runs replace every number above; forecast errors (actual − forecast) accumulate per city.
- Kalshi weather contracts name a specific settlement station/source in their rules (read rules_primary on the market before trading). This module stores the NWS point forecast for the city coordinates the operator configures; matching the exact settlement station is gate G02 provenance work, listed under Flagged for Review until each series' rules are read and recorded.

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
