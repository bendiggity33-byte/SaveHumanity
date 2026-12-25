# WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES

<<<<<<< HEAD
_Generated 2026-12-25 22:49:27Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
=======
_Generated 2026-12-25 22:49:04Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
>>>>>>> origin/main

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

> NOTE: 3 revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).

### KXHIGH-SEED-DEMO
- Revisions: 3; usable event windows: 2
- Δprice per unit forecast revision (beta): None
- Correlation(Δforecast, Δprice): None
| Revision ts | Δforecast | Δprice (15m) |
|---|---|---|
<<<<<<< HEAD
| 1798235367.6153543 | 2.5 | 0.0 |
| 1798238957.6153543 | -0.7999999999999972 | 0.0 |
=======
| 1798235344.5400007 | 2.5 | 0.0 |
| 1798238934.5400007 | -0.7999999999999972 | 0.0 |
>>>>>>> origin/main
- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation (candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold contracts non-linearly — always price P(actual>threshold) from the forecast distribution (weather.threshold_prob), never a point forecast.

## Method
Event study: Δprice over [revision, +15min] minus pre-revision drift; regression beta across revisions. Unexpected weather = |actual - forecast| in the tail of the historical station distribution; those revisions produce the largest jumps and the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.
