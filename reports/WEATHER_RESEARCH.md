# WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES

_Generated 2026-12-29 06:27:43Z UTC. Source labels in DB: ['kalshi_demo_event_ticker', 'SEED_SYNTHETIC', 'espn_scoreboard_tierb']._

> **DATA PROVENANCE: MIXED** — `SEED_SYNTHETIC` games below are fictional (projections only; seed rows never authorize orders). **26 demo trade(s) are `kalshi_demo`-sourced** and are identified by ticker/strategy in the tables (SH-STRAT-005 market slate, Kalshi DEMO only).

> NOTE: 18 revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).

### KXHIGH-SEED-DEMO
- Revisions: 18; usable event windows: 6
- Δprice per unit forecast revision (beta): None
- Correlation(Δforecast, Δprice): None
| Revision ts | Δforecast | Δprice (15m) |
|---|---|---|
| 1798312690.970695 | -1.7000000000000028 | 0.0 |
| 1798312872.1352 | 0.0 | 0.0 |
| 1798316290.970695 | 2.5 | 0.0 |
| 1798316472.1352 | 0.0 | 0.0 |
| 1798319880.970695 | -0.7999999999999972 | 0.0 |
| 1798320062.1352 | 0.0 | 0.0 |
- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation (candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold contracts non-linearly — always price P(actual>threshold) from the forecast distribution (weather.threshold_prob), never a point forecast.

## Method
Event study: Δprice over [revision, +15min] minus pre-revision drift; regression beta across revisions. Unexpected weather = |actual - forecast| in the tail of the historical station distribution; those revisions produce the largest jumps and the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.
