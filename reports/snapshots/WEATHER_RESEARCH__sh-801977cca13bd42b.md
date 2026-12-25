# WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES

<<<<<<<< HEAD:reports/snapshots/WEATHER_RESEARCH__sh-03561b918f5f9229.md
_Generated 2026-12-25 22:23:18Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
========
_Generated 2026-12-25 22:19:13Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
>>>>>>>> origin/main:reports/snapshots/WEATHER_RESEARCH__sh-801977cca13bd42b.md

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

> NOTE: 3 revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).

### KXHIGH-SEED-DEMO
- Revisions: 3; usable event windows: 2
- Δprice per unit forecast revision (beta): None
- Correlation(Δforecast, Δprice): None
| Revision ts | Δforecast | Δprice (15m) |
|---|---|---|
<<<<<<<< HEAD:reports/snapshots/WEATHER_RESEARCH__sh-03561b918f5f9229.md
| 1798233798.2585585 | 2.5 | 0.0 |
| 1798237388.2585585 | -0.7999999999999972 | 0.0 |
========
| 1798233553.3191826 | 2.5 | 0.0 |
| 1798237143.3191826 | -0.7999999999999972 | 0.0 |
>>>>>>>> origin/main:reports/snapshots/WEATHER_RESEARCH__sh-801977cca13bd42b.md
- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation (candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold contracts non-linearly — always price P(actual>threshold) from the forecast distribution (weather.threshold_prob), never a point forecast.

## Method
Event study: Δprice over [revision, +15min] minus pre-revision drift; regression beta across revisions. Unexpected weather = |actual - forecast| in the tail of the historical station distribution; those revisions produce the largest jumps and the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.
