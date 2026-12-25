# Weather Markets Protocol (special attention track)

Implementation: `src/weather__shef4ba2d87e9dd91a.py` · Strategy: `WEATHER_V1` preregistered.

## Data chain (official)
NWS `api.weather.gov` gridpoint forecasts (issuance timestamp = revision clock)
→ archived snapshots → per-target-hour **revision series** (how the forecast for
a fixed hour moved) → observed actuals from NWS stations → Kalshi weather
contract prices aligned in **event time (seconds since issuance/revision)**.

## Questions being measured
1. Reaction latency: seconds from a forecast revision to the first ≥$0.10 price
   jump (`price_reaction`).
2. Is the Kalshi price anchoring on the *first* forecast (slow revision uptake)?
3. Measured forecast-error SD by city/metric/season vs the placeholder 2.0°F —
   recalibrating this SD is the single largest expected weather-edge improvement.
4. Unexpected-event effects (heat bursts, storm tracks) vs routine revisions.

## Gates specific to weather
G01 freshness uses **revision time** (must be <6h and displayed); G04 needs a
second independent source; settlement requires the exact station/classifier in
Kalshi `rules_primary`. The Injuries-page-style banner rule applies here too:
forecast issuance + retrieval times are shown wherever a weather price is shown.

## Status 2026-12-25
Protocol implemented and unit-tested; live weather series discovery runs in the
collect workflow (series tickers vary — logged per run). No weather trade has
been executed yet; none will be until G01+G02 pass on live demo prices.
