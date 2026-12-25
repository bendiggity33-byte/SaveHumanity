# TRADE ANALYSIS & STRATEGY RESEARCH

<<<<<<<< HEAD:reports/snapshots/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh-a693dea1a49e8297.md
_Generated 2026-12-25 22:09:25Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
========
_Generated 2026-12-25 21:58:31Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
>>>>>>>> origin/main:reports/snapshots/TRADE_ANALYSIS_STRATEGY_RESEARCH__sh-96473b8c589fed5b.md

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

## Portfolio summary (Kalshi DEMO)
| Metric | Value |
|---|---|
| Settled trades | 0 |
| Open trades | 0 |
| Cost basis settled ($) | 0 |
| Realized PnL ($) | 0 |
| ROI on settled cost (%) | 0.0 |
| Win rate | 0.0 |
| Bankroll baseline ($) | 1000.0 |
| 1 unit ($) | 10.0 |

## Every trade placed — entry/exit reasoning
No trades placed yet. In seed mode the PROVENANCE hard gate fails by design (synthetic data), so every signal below is a logged projection/rejection — that is correct behavior, not a malfunction.

## Signals considered — accepted vs rejected (with gate reasons)
| Signal | Game | Ticker | Strategy | Model p | Price $ | EV $/ctr | Units | Decision | Gates | Failed gates |
|---|---|---|---|---|---|---|---|---|---|---|
| 8 | SEED-NCAA-20261228-GLK-PAC | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 0.680 | 0.66 | 0.005 | 0 | REJECT | 6/10 | EDGE_EV, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 7 | SEED-NBA-20261227-HAR-LAK | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 0.539 | 0.47 | 0.052 | 2 | REJECT | 7/10 | AGREEMENT, PROVENANCE, SAMPLE_MC |
| 6 | SEED-NFL-20261227-MTN-SUM | KXNFL-SEED-MTNSUM-MTN | SH-STRAT-001-fullgame-dual-estimator | 0.552 | 0.61 | -0.075 | 0 | REJECT | 5/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 5 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 0.779 | 0.51 | 0.251 | 5 | REJECT | 7/10 | LIQUIDITY, PROVENANCE, SAMPLE_MC |
| 4 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP025-PROP | SH-STRAT-002-player-prop-edge-z | 0.001 | 0.51 | -0.526 | 0 | REJECT | 5/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 3 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 0.645 | 0.51 | 0.118 | 5 | REJECT | 7/10 | LIQUIDITY, PROVENANCE, SAMPLE_MC |
| 2 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEEDP001-PROP | SH-STRAT-002-player-prop-edge-z | 0.204 | 0.51 | -0.323 | 0 | REJECT | 5/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS, SAMPLE_MC |
| 1 | SEED-NBA-20261226-AUR-EMP | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 0.574 | 0.58 | -0.023 | 0 | REJECT | 6/10 | EDGE_EV, PROVENANCE, RISK_LIMITS, SAMPLE_MC |

## Signal strength
| Game | Est A | Est B | Disagreement (headline) | Blend | Market | Final | Injury swing |
|---|---|---|---|---|---|---|---|
| SEED-NCAA-20261228-GLK-PAC | 0.738 | 0.664 | 0.074 | 0.701 | 0.66 | 0.68 | 0 |
| SEED-NBA-20261227-HAR-LAK | 0.525 | 0.692 | 0.167 | 0.608 | 0.47 | 0.539 | 0 |
| SEED-NFL-20261227-MTN-SUM | 0.687 | 0.301 | 0.386 | 0.494 | 0.61 | 0.552 | 0 |
| SEED-NBA-20261226-AUR-EMP | 0.621 | 0.516 | 0.105 | 0.568 | 0.58 | 0.574 | 0.081 |
Reading: disagreement is the headline confidence signal. When A and B disagree, the 1-unit ladder automatically stakes less (see staking.py). The blended/final probability is printed underneath, never as the headline.

## Correlations between event categories (settled-trade PnL)
No settled trades yet — correlations require settled history (n>=3 per pair).

## Lessons (auto-derived from rejections)
- Gate `SAMPLE_MC` blocked 8 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `PROVENANCE` blocked 8 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `RISK_LIMITS` blocked 5 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `EDGE_EV` blocked 5 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `LIQUIDITY` blocked 4 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).
- Gate `AGREEMENT` blocked 2 signal(s). Repeated blocks of the same gate indicate either a data-pipeline gap (fix ingestion) or a genuinely thin edge (do not loosen the gate to force trades).

## Weather markets — what to watch
See WEATHER_RESEARCH.md: forecast revisions precede price moves; the event study estimates Δprice per unit forecast revision. Unexpected weather (actuals far from forecast) resolves threshold contracts abruptly — injury-style swing analysis applies: price the contract off the forecast distribution, never off a point forecast.
