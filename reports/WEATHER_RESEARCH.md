# WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES

_Generated 2026-12-25 21:11:21Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

> NOTE: 6 revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).

### KXHIGH-SEED-DEMO
- Revisions: 6; usable event windows: 5
- Δprice per unit forecast revision (beta): None
- Correlation(Δforecast, Δprice): None
| Revision ts | Δforecast | Δprice (15m) |
|---|---|---|
| 1798225880.7891154 | 0.0 | 0.0 |
| 1798229478.5686402 | 2.5 | 0.0 |
| 1798229480.7891154 | 0.0 | 0.0 |
| 1798233068.5686402 | -0.7999999999999972 | 0.0 |
| 1798233070.7891154 | 0.0 | 0.0 |
- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation (candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold contracts non-linearly — always price P(actual>threshold) from the forecast distribution (weather.threshold_prob), never a point forecast.

## Method
Event study: Δprice over [revision, +15min] minus pre-revision drift; regression beta across revisions. Unexpected weather = |actual - forecast| in the tail of the historical station distribution; those revisions produce the largest jumps and the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.
