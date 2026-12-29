# ROI by signal, sport, event, and market

> Synthetic rows are mechanism tests only. Archived-DEMO rows have no verified fills. A blank/`—` ROI means no eligible settled sample; it never means zero percent ROI.

## Sport and event-type ROI

| Strategy | Evidence | Dimension | Signal | Evaluations | Settled | Cost $ | PnL $ | ROI % | Win rate | Max DD $ | Risk/reward | Avg gates | Reliable n≥5 |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | league | NBA | 22 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | league | NCAA Football | 1 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | league | NFL | 11 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | league | NBA | 22 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | league | NCAA Football | 1 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | league | NFL | 11 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | league | NBA | 22 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | league | NCAA Football | 1 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | league | NFL | 11 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NCAA Women's Basketball | 12 | 10 | 35.8677 | 22.1323 | 61.7052 | 90.00% | 4.7296 | 0.6311 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NCAA Men's Basketball | 12 | 11 | 31.2711 | 9.7289 | 31.1114 | 72.73% | 3.2932 | 0.8751 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NFL | 12 | 8 | 36.6907 | -6.6907 | -18.2355 | 50.00% | 15.0248 | 0.6610 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NBA | 12 | 7 | 42.7005 | -13.7005 | -32.0851 | 28.57% | 22.6993 | 1.2608 | 88.33% | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | league | NCAA Football | 12 | 8 | 36.8265 | -14.8265 | -40.2605 | 37.50% | 18.3447 | 0.6648 | 88.33% | yes |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | event_type | full_game_moneyline | 34 | 0 | 0.0000 | 0.0000 | — | — | — | — | 68.53% | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | event_type | full_game_moneyline | 34 | 0 | 0.0000 | 0.0000 | — | — | — | — | 64.41% | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | event_type | full_game_moneyline | 34 | 0 | 0.0000 | 0.0000 | — | — | — | — | 67.65% | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | event_type | full_game_moneyline | 60 | 44 | 183.3566 | -3.3566 | -1.8307 | 59.09% | 22.1712 | 0.6647 | 88.33% | yes |

## Explicit category and market-type fields

The current frozen artifacts do not provide these labels for the non-sports Kalshi categories. No weather, culture, election, politics, mentions, crypto, economics, finance, commodity, company, technology, or science ROI is invented.

| Strategy | Evidence | Dimension | Signal | Evaluations | Settled | ROI % | Reliable n≥5 |
|---|---|---|---|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | category | not_supplied | 60 | 44 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | market_type | not_supplied | 60 | 44 | — | no |

## Gate and execution audit

| Strategy | Evidence | Gates | Avg pass fraction | Failed gates | Entry price fields | Exit price fields | Exit-time fields |
|---|---|---:|---:|---|---:|---:|---:|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 10 | 68.53% | {"EDGE_EV": 6, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 6} | 34/34 | 0/34 | 0/34 |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 10 | 64.41% | {"AGREEMENT": 14, "EDGE_EV": 6, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 6} | 34/34 | 0/34 | 0/34 |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 10 | 67.65% | {"AGREEMENT": 5, "EDGE_EV": 5, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 5} | 34/34 | 0/34 | 0/34 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 10 | 88.33% | {"AGREEMENT": 3, "EDGE_EV": 16, "LUCK_BAND": 35, "RISK_LIMITS": 16} | 60/60 | 0/60 | 0/60 |

## Gate-ablation status

**INSUFFICIENT_SAMPLE**: Only 0 actual settled picks with verified outcomes; 100 required before ablation conclusions or threshold proposals.

Input: {'records': 177, 'picks': 12, 'trade_records': 10, 'provenance_ok': 89, 'settled_picks': 0, 'verified_outcomes': 0, 'synthetic_or_seed_records': 88, 'recorded_pnl_without_settled_pick': 1, 'closed_or_early_exit_without_verified_outcome': 1}; requirements: {'fold_size': 25, 'min_settled_picks': 100, 'min_train': 50}. No new experiment was run.


## Source fingerprints

| Strategy | Evidence | Source | Result SHA-256 | Records SHA-256 | Strategy SHA-256 |
|---|---|---|---|---|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/result.json` | `c0fe90395b4b2e5c4c279eeb4dde7307e00fe9efee4d775a71d518354e19ff74` | `43746cb2497a939cda773748a8b135e64e596dead8e9738506cbeb039631fe96` | `197a5e7e12adeb4726a4081b8c1a6de854b178311344295462b4cb44b6667044` |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/result.json` | `59e490adb0ed85f31ef47c6355154a01190b3dc8d0da7e75127a7e6719a28db3` | `dc27f0528cf98eae792875db8824fe8b7f16749c355ec4ac5f3f12f5ee087db7` | `b33a8806ca949204b737b5ffe70567e2ca39b7d1aba0c17755a6d1ba0b78fb3a` |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/result.json` | `e17771ecdf2ab1ab7eb3db69ff6e09270415e03d4b90585459e3b14c0804c91e` | `f3ff03f8bd1df0fdb68d7b2685c23fa0c72fe8675af5c7d0dfa5387e5ebb5d90` | `14e6802831001cb5e85c171b6523689ac943ae3344a2c8640ae03e5192ced367` |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | `research/arena-4262360a/generated/walkforward_results__sh-21f279a13761fff6.json` | `21f279a13761fff6ff4d60cd61785a343fd95f7e5c4c108c270d585af237d2bd` | `081cd8e6b406eb993ded8d3075dd211fc5b6b84ce291f249bbd8e5011ac3de67` | `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8` |
