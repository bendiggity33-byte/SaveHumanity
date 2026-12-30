# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-30T16:10:35.744513+00:00 · Mode: **LIVE**

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: None°F (retrieved 2026-12-30T16:10:35.466230+00:00, https://api.weather.gov/points/40.7128,-74.0060)

### Chicago (KXHIGHCHI)
- NWS forecast high: None°F (retrieved 2026-12-30T16:10:35.538281+00:00, https://api.weather.gov/points/41.8781,-87.6298)

### Denver (KXHIGHDEN)
- NWS forecast high: None°F (retrieved 2026-12-30T16:10:35.612984+00:00, https://api.weather.gov/points/39.7392,-104.9903)


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: (none configured).

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
