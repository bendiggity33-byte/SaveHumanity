# Suggestions & Changes Log

> Human-reviewable record of improvement ideas, tests, and implemented changes.
> Auto-generated evidence lives in `data/processed/suggestions.json` (weekly
> self-improve workflow regenerates it).

## Implemented 2026-12-25 (v1, preregistered FULLGAME_V1 / PROPS_9OF10_V1 / WEATHER_V1)
- **Two-estimator disagreement as headline** (blend underneath, log-loss weighted,
  market-anchored prior). Tested: unit tests + synthetic backtest harness.
- **HCA pinned** to measured home-win rate (fallback prior flagged when n<20).
- **Luck z-score gate (G06)** refuses strategies leaning on |z|>1.96 teams.
- **Rest/B2B/3-in-4** from official schedule + **travel distance** (arena table).
- **Parlays priced with measured rho** (Gaussian copula) + naive product printed.
- **1-unit confidence staking** (quarter-Kelly guide, disagreement/gate-scaled, capped).
- **Tamper-evident ledger** (publish-before-tip hash chain) + preregistration freeze.
- **Injury diffing** (consecutive reports, status changes) + minutes-redistribution
  win-prob swing simulation; revision+retrieval banner on dashboard.
- **Price-time archive** with ≥$0.10 jump watchlist + news-search aids.
- Hard vetoes demonstrated live: $0.00 demo listings rejected despite 75% pass rate.

## Proposed (awaiting evidence — do not implement silently)
| # | Idea | Evidence needed | Status |
|---|------|-----------------|--------|
| S1 | Tighten G04 to 0.10 if disagreement–loss correlation confirms | ≥100 settled demo trades | PROPOSED |
| S2 | Calibrate weather forecast-error SD per city (replace 2.0°F placeholder) | ≥30 revision cycles/city | PROPOSED |
| S3 | Replace rho prior 0.15 with measured per-pair rho | paired prop logs n≥5/pair | PROPOSED (code ready) |
| S4 | Add NFL/NCAAF player-prop empirical hit-rate estimator as Estimator B variant | gamelog ingestion in Actions | PROPOSED |
| S5 | Retire any gate with PASS precision < breakeven (n≥30) | weekly self-improve | RULE ACTIVE |
| S6 | Walk-forward threshold tuning (70/75/80%) | ≥200 settled trades | PROPOSED |

## Change discipline
Every accepted idea ships as a **new preregistered strategy version** with its
own freeze hash + changelog row here. Low-performing strategies are demoted to
projection-only (never deleted — audit trail is permanent).
