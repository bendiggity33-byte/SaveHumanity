# DEEP ANALYSIS - gate ablation, rankings, calibration, time x price
_Generated 2026-12-28T07:20:41Z UTC by session `arena/3907b619-savehumanity` (read-only over `/home/user/SaveHumanity/data/savehumanity.db`). Kalshi DEMO only; no orders placed by this analysis._
## Executive summary
- Signals evaluated: **209**; near-miss rejects (>=7/10 gates): **121**.
- Settled trades available for ROI/calibration: **0** (calibration status: `INSUFFICIENT_DATA`). Rankings below label small-n rows explicitly.
- Demo markets categorised 'Other': **34.37% stored** -> **2.84%** under the extended prefix mapping.
- Price ticks analysed: **37,063** across 26,733 tickers.
- Signaled-ticker convergence: mean |mid - model| 0.084 (first tick) -> 0.1181 (last tick), n=88 tickers.

## 1. Gate ablation (every rejection has a reason - this makes them usable)
| Gate | Evaluated | Failed | Fail % | Failed on +EV signals | Failed units=0 | Failed float-threshold |
|---|---|---|---|---|---|---|
| RISK_LIMITS | 209 | 167 | 79.9 | 44 | 167 | 0 |
| EDGE_EV | 209 | 144 | 68.9 | 21 | 0 | 0 |
| PROVENANCE | 209 | 120 | 57.4 | 60 | 0 | 0 |
| LIQUIDITY | 209 | 102 | 48.8 | 38 | 0 | 52 |
| AGREEMENT | 209 | 67 | 32.1 | 34 | 0 | 0 |
| FRESHNESS | 209 | 29 | 13.9 | 18 | 0 | 0 |
| EDGE_VS_MARKET | 89 | 22 | 24.7 | 4 | 0 | 0 |
| LUCK_BAND | 120 | 0 | 0.0 | 0 | 0 | 0 |
| SAMPLE_MC | 209 | 0 | 0.0 | 0 | 0 | 0 |
| INJURY_RISK | 120 | 0 | 0.0 | 0 | 0 | 0 |
| CONCENTRATION | 209 | 0 | 0.0 | 0 | 0 | 0 |
| EVENT_INTEGRITY | 89 | 0 | 0.0 | 0 | 0 | 0 |
- RISK_LIMITS failed 167 time(s), of which 167 had units=0 planned (the 1-unit ladder prices no stake when EV is below its first tier, and the gate requires units_planned > 0). 44 of those still showed positive raw EV (sub-tier EVs, mostly repeated seed rows). The same root cause therefore often fails both EDGE_EV and the hard RISK_LIMITS gate: correct REJECT, double-counted reason. Any semantics change needs a new pre-registration (see Questions).
- LIQUIDITY 'float threshold' failures are cent spreads computed as ask-bid floats (0.06000000000000005 > 0.06). Fixed 2026-12-26 with a 1e-9 epsilon in validation.evaluate_gates/evaluate_market_gates; historical rows keep the old verdicts as audit evidence.

### Near-miss cohort (REJECT with >=7/10 gates - research cohort, not trades)
| Signal | Ticker | Strategy | Passes | EV/ctr $ | Price $ | Failed gates |
|---|---|---|---|---|---|---|
| 1 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 3 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 5 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 7 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 8 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 9 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 11 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 13 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 15 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 16 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 17 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 19 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 21 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 23 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 24 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 25 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 27 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 29 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 31 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 32 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 33 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 35 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 37 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 39 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 40 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 41 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 43 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 45 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 47 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 48 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 49 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 51 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 53 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 55 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 8/10 | 0.050780028704037784 | 0.47 | AGREEMENT, PROVENANCE |
| 56 | KXNCAAM-SEED-GLKPA | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | 0.003729687043692531 | 0.66 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 57 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 59 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 61 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 63 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | 0.050780028704037784 | 0.47 | AGREEMENT, FRESHNESS, PROVENANCE |
| 65 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 67 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 7/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 69 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 7/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE, RISK_LIMITS |
| 73 | KXNRA-SEED-AUREMP-AUR | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | -0.023600082608065613 | 0.58 | EDGE_EV, PROVENANCE, RISK_LIMITS |
| 75 | KXNRA-SEEDP002-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8/10 | 0.10355699999999998 | 0.51 | LIQUIDITY, PROVENANCE |
| 77 | KXNRA-SEEDP026-PROP | SH-STRAT-002-player-prop-edge-z-v2 | 8/10 | 0.24725700000000003 | 0.51 | LIQUIDITY, PROVENANCE |
| 79 | KXNRA-SEED-HARLAK-HAR | SH-STRAT-001-fullgame-dual-estimator-v2 | 7/10 | 0.050780028704037784 | 0.47 | AGREEMENT, FRESHNESS, PROVENANCE |
| 83 | KXNBAGAME-26DEC25OKCMIN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.12704200000000004 | 0.62 | AGREEMENT, EDGE_EV, RISK_LIMITS |
| 86 | KXNBAGAME-26DEC26MEMLAC-MEM | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.20848700000000006 | 0.78 | AGREEMENT, EDGE_EV, RISK_LIMITS |
| 89 | KXNBAGAME-26DEC26CHAATL-ATL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.105828 | 0.64 | AGREEMENT, EDGE_EV, RISK_LIMITS |
| 90 | KXNBAGAME-26DEC26TORORL-TOR | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | 0.020093000000000003 | 0.43 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 91 | KXNBAGAME-26DEC26TORORL-ORL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.08515799999999987 | 0.59 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 93 | KXNBAGAME-26DEC26DETCHI-CHI | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.07377299999999999 | 0.44 | EDGE_EV, LIQUIDITY, RISK_LIMITS |
| 94 | KXNBAGAME-26DEC27INDDEN-IND | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.04141700000000001 | 0.37 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 95 | KXNBAGAME-26DEC27INDDEN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.035582999999999976 | 0.66 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 98 | KXNBAGAME-26DEC27MEMLAL-MEM | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8/10 | -0.05255699999999999 | 0.43 | EDGE_EV, RISK_LIMITS |
| 99 | KXNBAGAME-26DEC27MEMLAL-LAL | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8/10 | -0.05651699999999998 | 0.62 | EDGE_EV, RISK_LIMITS |
| 100 | KXNBAGAME-26DEC27PHILAC-PHI | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.16652499999999998 | 0.75 | AGREEMENT, EDGE_EV, RISK_LIMITS |
| 102 | KXNBAGAME-26DEC27CHAMIA-MIA | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.12577700000000006 | 0.67 | AGREEMENT, EDGE_EV, RISK_LIMITS |
| 108 | KXNBAGAME-26DEC28MINDEN-MIN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | -0.03848699999999996 | 0.47 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS |
| 109 | KXNBAGAME-26DEC28MINDEN-DEN | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8/10 | -0.07195199999999996 | 0.58 | EDGE_EV, RISK_LIMITS |

## 2. Rankings
### Best/worst event types by settled-trade ROI (Wilson 95% CI on win rate)
| Event type | Trades | Settled | Wins | Win rate | Win-rate 95% CI | PnL $ | ROI % | Reliable? |
|---|---|---|---|---|---|---|---|---|
| NBA | 10 | 0 | 0 | n/a | 0.000-1.000 | 0.0 | n/a | NO - small n, do not trust |

### Strategies by settled ROI
| Strategy | Trades | Settled | Win rate | Win-rate 95% CI | PnL $ | ROI % | Reliable? |
|---|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 10 | 0 | n/a | 0.000-1.000 | 0.0 | n/a | NO - small n, do not trust |

### Strategies by signal-level EV (pre-settlement signal quality - NOT performance)
| Strategy | Signals | BETs | BET rate | Mean EV/ctr $ | Mean model p | Mean price $ |
|---|---|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator-v2 | 36 | 0 | 0.0 | -0.0109 | 0.5858 | 0.58 |
| SH-STRAT-001-fullgame-dual-estimator | 24 | 0 | 0.0 | -0.0109 | 0.5858 | 0.58 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 12 | 0.1348 | -0.0364 | 0.4892 | 0.5102 |
| SH-STRAT-002-player-prop-edge-z-v2 | 36 | 0 | 0.0 | -0.1265 | 0.401 | 0.51 |
| SH-STRAT-002-player-prop-edge-z | 24 | 0 | 0.0 | -0.1265 | 0.401 | 0.51 |

## 3. Calibration (predicted vs realised)
- **INSUFFICIENT_DATA**: No settled trades with linked model probabilities yet; bins/log-loss activate automatically once settlement from verified finals produces outcomes.

## 4. Time x price (price as a function of seconds-to-close)
| Seconds-to-close bucket | Tick pairs | Mean |delta mid| $ | Jump rate >=$0.10 | Jumps | Mean spread $ |
|---|---|---|---|---|---|
| <1h | 22 | 0.0711 | 0.2727 | 6 | 0.4182 |
| 1h-6h | 0 | None | None | 0 | 0.1572 |
| 6h-24h | 11 | 0.1018 | 0.1818 | 2 | 0.0186 |
| 1d-7d | 7964 | 0.1358 | 0.3086 | 2458 | 0.2417 |
| >7d | 2333 | 0.0632 | 0.1312 | 306 | 0.434 |
| unknown | 0 | None | None | 0 | None |

### Signaled tickers: |mid - model p(yes)| first vs last tick (convergence check)
| Ticker | Model p(yes) | |gap| first | |gap| last |
|---|---|---|---|
| KXNRA-SEED-AUREMP-AUR | 0.5735 | 0.0065 | 0.0065 |
| KXNRA-SEEDP001-PROP | 0.1968 | 0.3132 | 0.3132 |
| KXNRA-SEEDP002-PROP | 0.631 | 0.121 | 0.121 |
| KXNRA-SEEDP025-PROP | 0.0012 | 0.5088 | 0.5088 |
| KXNRA-SEEDP026-PROP | 0.7748 | 0.2648 | 0.2648 |
| KXNFL-SEED-MTNSUM-MTN | 0.552 | 0.058 | 0.058 |
| KXNRA-SEED-HARLAK-HAR | 0.5382 | 0.0682 | 0.0682 |
| KXNCAAM-SEED-GLKPA | 0.6794 | 0.0194 | 0.0194 |
| KXNBAGAME-26DEC25PHILAL-LAL | 0.2607 | 0.2393 | 0.2393 |
| KXNBAGAME-26DEC25OKCMIN-OKC | 0.485 | 0.1 | 0.015 |
| KXNBAGAME-26DEC25OKCMIN-MIN | 0.5094 | 0.1106 | 0.4856 |
| KXNBAGAME-26DEC26PHXDAL-PHX | 0.4654 | 0.0904 | 0.0454 |
| KXNBAGAME-26DEC26PHXDAL-DAL | 0.5296 | 0.0954 | 0.0504 |
| KXNBAGAME-26DEC26MEMLAC-MEM | 0.5835 | 0.2015 | 0.1715 |
| KXNBAGAME-26DEC26MEMLAC-LAC | 0.4013 | 0.1763 | 0.1663 |
| KXNBAGAME-26DEC26CHAATL-CHA | 0.4435 | 0.0935 | 0.1085 |
| KXNBAGAME-26DEC26CHAATL-ATL | 0.5503 | 0.0997 | 0.1147 |
| KXNBAGAME-26DEC26TORORL-TOR | 0.4672 | 0.0523 | 0.0722 |
| KXNBAGAME-26DEC26TORORL-ORL | 0.5218 | 0.0732 | 0.0832 |
| KXNBAGAME-26DEC26DETCHI-DET | 0.6059 | 0.004 | 0.016 |
| KXNBAGAME-26DEC26DETCHI-CHI | 0.3835 | 0.0115 | 0.0365 |
| KXNBAGAME-26DEC27INDDEN-IND | 0.3449 | 0.0001 | 0.2299 |
| KXNBAGAME-26DEC27INDDEN-DEN | 0.6401 | 0.0099 | 0.2449 |
| KXNBAGAME-26DEC27PORDET-POR | 0.4102 | 0.0198 | 0.3852 |
| KXNBAGAME-26DEC27PORDET-DET | 0.5789 | 0.0089 | 0.3961 |
| KXNBAGAME-26DEC27MEMLAL-MEM | 0.3946 | 0.0204 | 0.0804 |
| KXNBAGAME-26DEC27MEMLAL-LAL | 0.58 | 0.04 | 0.045 |
| KXNBAGAME-26DEC27PHILAC-PHI | 0.5966 | 0.1434 | 0.2084 |
| KXNBAGAME-26DEC27PHILAC-LAC | 0.3821 | 0.107 | 0.1971 |
| KXNBAGAME-26DEC27CHAMIA-MIA | 0.5597 | 0.1353 | 0.1653 |
| KXNBAGAME-26DEC27CHAMIA-CHA | 0.429 | 0.124 | 0.139 |
| KXNBAGAME-26DEC27MILORL-ORL | 0.6545 | 0.0955 | 0.0855 |
| KXNBAGAME-26DEC27MILORL-MIL | 0.3302 | 0.0752 | 0.0752 |
| KXNBAGAME-26DEC27OKCHOU-OKC | 0.4241 | 0.1341 | 0.1191 |
| KXNBAGAME-26DEC27OKCHOU-HOU | 0.5706 | 0.1344 | 0.1344 |
| KXNBAGAME-26DEC28MINDEN-MIN | 0.449 | 0.001 | 0.084 |
| KXNBAGAME-26DEC28MINDEN-DEN | 0.5251 | 0.0299 | 0.1199 |
| KXNBAGAME-26DEC28CLEBOS-CLE | 0.3236 | 0.1186 | 0.0986 |
| KXNBAGAME-26DEC28CLEBOS-BOS | 0.6656 | 0.1344 | 0.1094 |
| KXNBAGAME-26DEC29MILOKC-OKC | 0.7123 | 0.0277 | 0.0727 |
| KXNBAGAME-26DEC29MILOKC-MIL | 0.2669 | 0.0069 | 0.0419 |
| KXNBAGAME-26DEC29HOULAL-LAL | 0.4644 | 0.0606 | 0.0206 |
| KXNBAGAME-26DEC29HOULAL-HOU | 0.4797 | 0.0147 | 0.0403 |
| KXNBAGAME-26DEC29CHIATL-CHI | 0.3706 | 0.0206 | 0.0356 |
| KXNBAGAME-26DEC29CHIATL-ATL | 0.609 | 0.046 | 0.066 |
| KXNBAGAME-26DEC29MIADAL-MIA | 0.5403 | 0.0252 | 0.0752 |
| KXNBAGAME-26DEC29MIADAL-DAL | 0.4291 | 0.0559 | 0.1159 |
| KXNBAGAME-26DEC29ORLCHA-ORL | 0.4301 | 0.0099 | 0.0051 |
| KXNBAGAME-26DEC29ORLCHA-CHA | 0.5393 | 0.0108 | 0.0557 |
| KXNBAGAME-26DEC29BKNPOR-POR | 0.6357 | 0.0343 | 0.0493 |

## 5. Category coverage (Kalshi demo universe)
- Stored: 11500 'Other' of 33464 (34.37%). Under the extended mapping: 951 (2.84%). Stored rows self-heal on the next ingest (upsert refreshes category); no historical rewrite is performed by this analysis.
| Category (remapped) | Markets |
|---|---|
| NBA | 13101 |
| NFL | 5528 |
| Crypto | 3822 |
| Multivariate (MVE) | 1959 |
| Esports | 1525 |
| Soccer | 1339 |
| Other | 951 |
| NHL | 775 |
| Intl Basketball | 745 |
| NCAA Men's Basketball | 663 |
| NCAA Football | 633 |
| NCAA Women's Basketball | 631 |
| Weather | 607 |
| Commodities | 315 |
| Culture | 286 |
| Baseball | 133 |
| Economics | 120 |
| Intl Hockey | 96 |
| Tennis | 80 |
| Cricket | 54 |
| Politics | 47 |
| Mentions | 29 |
| Perps/Futures | 16 |
| Tech/Science | 9 |

Largest prefixes still 'Other' (extend only from title evidence):
| Series prefix | Markets |
|---|---|
| KXQUICKSETTLE | 72 |
| KXUSDSGDAH | 40 |
| KXUSDPHPAH | 40 |
| KXUSDMYRAH | 40 |
| KXUSDZARAH | 40 |
| KXUSDTWDAH | 40 |
| KXUSDHKDAH | 40 |
| KXUSDKRWAH | 40 |
| KXUSDCNHAH | 40 |
| KXUSDTHBAH | 40 |
| KXUSDIDRAH | 40 |
| KXUSDCZKAH | 40 |
| KXUSDHUFAH | 40 |
| KXUSDPLNAH | 40 |
| KXUSDTRYAH | 40 |
| KX2SONGMEXICO | 25 |
| KX1SONGMEXICO | 25 |
| KXUSDCNYAD | 20 |
| KXTEMPCHIHS | 20 |
| KXTEMPLAXHS | 20 |
| KXTEMPNYCHS | 20 |
| KXTEMPMIAH | 20 |
| KXUSDINRAD | 20 |
| KXUSDCNYAH | 20 |
| KXISRNLGAME | 15 |

## 6. Open questions - answering these most increases performance
1. **RISK_LIMITS failed 167 time(s) solely because the 1-unit ladder planned 0 units (EV below the first priced tier). Should a 0-unit plan pass RISK_LIMITS (no risk taken) while EDGE_EV still rejects, changing pass fractions without changing any decision?**
   - How to test: Pre-register a -v3 semantics change, replay the stored signals through both semantics, and compare decision-by-decision: outcomes must be identical on BET/REJECT, only reason attribution may differ. Requires owner/agents sign-off - never edit a frozen spec in place.
2. **LIQUIDITY failed 52 time(s) on the 0.06000000000000005 float artifact (fixed 2026-12-26, 1e-9 epsilon). Did any live-mode signal lose a BET to this? Re-score stored signal contexts at the corrected threshold and diff decisions; expect moves only on seed rows (PROVENANCE still blocks those) - confirm, then close.**
   - How to test: Offline replay of validation_gates value strings is lossy; definitive check is the per-signal stored spread in gate value text plus decision_reason timestamps around the fix deploy.
3. **Calibration has n=0 settled outcomes. Once n>=30 per strategy, which estimator (A, B, blend, market) has the lowest log-loss - and does the market-anchored prior still earn its weight?**
   - How to test: calibration() bins + per-strategy log-loss on newly settled trades only (never re-fit on betted data). Promote blend-weight changes only on held-out games.
4. **Does estimator disagreement predict calibration error (the headline-confidence hypothesis)?**
   - How to test: Regress |model_p - outcome| on simulations.disagreement over settled games; if |r| is weak, re-weight the 1-unit staking ladder tiers instead of the gate limit.
5. **Near-miss cohort: do 7/10 positive-EV rejects (one soft gate short) win at their model rate? Current cohort size: 121.**
   - How to test: Settle the cohort counterfactually from verified finals (no orders placed); compare realised win rate and EV vs the BET cohort. A cohort that wins at model rate indicts the blocking gate, not the model.
6. **Do >=$0.10 jumps cluster near close (seconds_to_close->0) or around news/revision timestamps?**
   - How to test: jump_rate_ge_10c by TIME_BUCKETS above + join price_moves news_status: persistent news-backed jumps vs reverting noise jumps separate tradable drift (SH-STRAT-004 pattern) from illiquidity spikes.
7. **Has the categorical 'Other' backlog cleared after the 2026-12-26 mapping extension on the next live ingest (stored Other was 34.37% of demo markets)?**
   - How to test: Re-run category_coverage() after one live cycle: stored_other_pct should converge to remapped_other_pct; any gap = series prefixes still unmapped - extend config from title evidence only.
8. **Resting demo trades (2026-12-26 snapshot: 9 resting, 1 closed, 0 settled): does settlement fire from verified official finals for market-slate tickers without a games row, or is a Kalshi resolution poll needed?**
   - How to test: Trace each resting ticker: games linkage -> settlement.settle_ready_trades inputs. Log the exact missing link per ticker in LIMITATIONS; this blocks all calibration above.

## Method & limits
- Read-only snapshot analysis; DB opened `mode=ro`, nothing was written back.
- Gate rows are historical verdicts (pre-epsilon-fix rows stay as audit evidence).
- Signal-level EV rankings measure model-vs-price disagreement at decision time, not realised performance; only settled rows support ROI claims.
- Time-price buckets use consecutive recorded ticks per ticker; poll cadence (Actions */15 + live cycles) bounds temporal resolution - see LIMITATIONS.
- Seed-mode signals repeat identically on every seed run, inflating repeated near-miss rows (synthetic tickers are labelled SEED in the tables).
- Recorded ticks include unpriced strike rows (empty/zero books), concentrated in far seconds-to-close buckets: their spreads/jumps partly measure book emptiness, not tradable price action - filter bid>0 and ask<1 for execution studies.
