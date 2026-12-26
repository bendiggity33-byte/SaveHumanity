# WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES

_Generated 2026-12-26 00:16:43Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

> NOTE: 15 revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).

### KXHIGH-SEED-DEMO
- Revisions: 15; usable event windows: 14
- Δprice per unit forecast revision (beta): None
- Correlation(Δforecast, Δprice): None
| Revision ts | Δforecast | Δprice (15m) |
|---|---|---|
| 1798225880.7891154 | 0.0 | 0.0 |
| 1798225926.4921389 | 0.0 | 0.0 |
| 1798229478.5686402 | 2.5 | 0.0 |
| 1798229480.7891154 | 0.0 | 0.0 |
| 1798229526.4921389 | 0.0 | 0.0 |
| 1798233068.5686402 | -0.7999999999999972 | 0.0 |
| 1798233070.7891154 | 0.0 | 0.0 |
| 1798233116.4921389 | 0.0 | 0.0 |
| 1798236901.3880396 | -1.7000000000000028 | 0.0 |
| 1798236993.707085 | 0.0 | 0.0 |
| 1798240501.3880396 | 2.5 | 0.0 |
| 1798240593.707085 | 0.0 | 0.0 |
| 1798244091.3880396 | -0.7999999999999972 | 0.0 |
| 1798244183.707085 | 0.0 | 0.0 |
- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation (candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold contracts non-linearly — always price P(actual>threshold) from the forecast distribution (weather.threshold_prob), never a point forecast.

## Method
Event study: Δprice over [revision, +15min] minus pre-revision drift; regression beta across revisions. Unexpected weather = |actual - forecast| in the tail of the historical station distribution; those revisions produce the largest jumps and the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.
