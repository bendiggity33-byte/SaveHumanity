# WEATHER RESEARCH — FORECASTS, REVISIONS, ACTUALS → PRICES

<<<<<<<< HEAD:reports/snapshots/WEATHER_RESEARCH__sh-d9a1929f4aa0e822.md
_Generated 2026-12-25 22:53:48Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
========
_Generated 2026-12-25 22:53:24Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
>>>>>>>> origin/main:reports/snapshots/WEATHER_RESEARCH__sh-e019fbc440375d52.md

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

> NOTE: 3 revision(s) below are SYNTHETIC_SEED demo data (method demonstration only, rows labeled in DB source).

### KXHIGH-SEED-DEMO
- Revisions: 3; usable event windows: 2
- Δprice per unit forecast revision (beta): None
- Correlation(Δforecast, Δprice): None
| Revision ts | Δforecast | Δprice (15m) |
|---|---|---|
<<<<<<<< HEAD:reports/snapshots/WEATHER_RESEARCH__sh-d9a1929f4aa0e822.md
| 1798235628.8062208 | 2.5 | 0.0 |
| 1798239218.8062208 | -0.7999999999999972 | 0.0 |
========
| 1798235604.1989493 | 2.5 | 0.0 |
| 1798239194.1989493 | -0.7999999999999972 | 0.0 |
>>>>>>>> origin/main:reports/snapshots/WEATHER_RESEARCH__sh-e019fbc440375d52.md
- Interpretation: beta>0 with lag vs forecast timestamps implies slow incorporation (candidate drift signal SH-STRAT-004). Actual-vs-forecast misses resolve threshold contracts non-linearly — always price P(actual>threshold) from the forecast distribution (weather.threshold_prob), never a point forecast.

## Method
Event study: Δprice over [revision, +15min] minus pre-revision drift; regression beta across revisions. Unexpected weather = |actual - forecast| in the tail of the historical station distribution; those revisions produce the largest jumps and the clearest news-attribution cases in PRICE_TIME_RESEARCH.md.
