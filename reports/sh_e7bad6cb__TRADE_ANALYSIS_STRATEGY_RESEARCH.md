# TRADE ANALYSIS & STRATEGY RESEARCH — sh_e7bad6cb deep-analysis cycle

Generated 2026-12-30T20:54:34.034511+00:00 · demo only · live-refresh probe: Kalshi demo public = {'ok': False, 'error': 'HTTPError: HTTP Error 410: Gone'}; ESPN = {'ok': True, 'http': 200, 'events': 8}

## Coverage (honest denominators)
| artifact | n |
|---|---|
| live_gate_evals | 6 |
| sim_results | 6 |
| backtest_evals | 26 |
| ledger_records | 63 |
| live_trades | 22 |
| live_settled | 19 |
| backtest_trades | 12 |
| finals_rows | 124 |
| jump_events | 468 |

Ledger chain audit: {'ok': True, 'records': 63, 'linkage_breaks': [], 'method': 'prev_hash continuity in file order (full re-hash in savehumanity.ledger)'} · Portfolio snapshot: {'bankroll': 116.76, 'realized_pnl_usd': -15.04, 'open_positions': 3, 'win_rate': 0.2632, 'order_mode': 'demo_api'}

## Best performing trades (settled, ranked)
| rank | game | league | ticker | PnL $ | won | gates |
|---|---|---|---|---|---|---|
| 1 | ESPN-401910195 | NBA | KXNBAGAME-26DEC27OKCHOU-OKC | 17.2 | True | 9 |
| 2 | ESPN-401910188 | NBA | KXNBAGAME-26DEC26CHAATL-CHA | 3.99 | True | 9 |
| 3 | ESPN-401910199 | NBA | KXNBAGAME-26DEC27MILORL-ORL | 0.49 | True | 8 |
| 4 | ESPN-401873148 | NFL | KXNFLGAME-26DEC27ARINO-NO | 0.47 | True | 8 |
| 5 | ESPN-401873151 | NFL | KXNFLGAME-26DEC27NENYJ-NYJ | 0.24 | True | 8 |
| 6 | ESPN-401910197 | NBA | KXNBAGAME-26DEC27CHAMIA-MIA | -1.21 | False | 8 |
| 7 | ESPN-401873153 | NFL | KXNFLGAME-26DEC27SFKC-SF | -1.6 | False | 8 |
| 8 | ESPN-401873152 | NFL | KXNFLGAME-26DEC27TENLV-TEN | -2.12 | False | 9 |
| 9 | ESPN-401874427 | NCAA_FOOTBALL | KXNCAAFGAME-26DEC30LOUAUB-LOU | -2.17 | False | 9 |
| 10 | ESPN-401910189 | NBA | KXNBAGAME-26DEC26INDUTA-UTA | -2.17 | False | 8 |
| 11 | ESPN-401874419 | NCAA_FOOTBALL | KXNCAAFGAME-26DEC26ILLUNC-UNC | -2.17 | False | 8 |
| 12 | ESPN-401873150 | NFL | KXNFLGAME-26DEC27LACMIA-MIA | -2.27 | False | 9 |
| 13 | ESPN-401874418 | NCAA_FOOTBALL | KXNCAAFGAME-26DEC26JMUPITT-PITT | -2.28 | False | 9 |
| 14 | ESPN-401874423 | NCAA_FOOTBALL | KXNCAAFGAME-26DEC28ARMYVT-VT | -2.32 | False | 8 |
| 15 | ESPN-401873145 | NFL | KXNFLGAME-26DEC26CININD-IND | -2.36 | False | 9 |
| 16 | ESPN-401873149 | NFL | KXNFLGAME-26DEC27CLEBAL-CLE | -2.37 | False | 9 |
| 17 | ESPN-401873142 | NFL | KXNFLGAME-26DEC25BUFDEN-DEN | -2.39 | False | 9 |
| 18 | ESPN-401873144 | NFL | KXNFLGAME-26DEC27CARPIT-PIT | -2.43 | False | 9 |
| 19 | ESPN-401915453 | NCAA_FOOTBALL | KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | -9.57 | False | 10 |

## ROI ranking by league × event type (live settled)
| league | event_type | n | PnL $ | ROI/1u stake | maxDD $ | win% |
|---|---|---|---|---|---|---|
| NBA | sports_full_game | 5 | 18.3 | 0.366 | 2.17 | 0.6 |
| NFL | sports_full_game | 9 | -14.83 | -0.1648 | 14.83 | 0.2222 |
| NCAA_FOOTBALL | sports_full_game | 5 | -18.51 | -0.3702 | 18.51 | 0.0 |

## ROI ranking by league × event type (backtest replay — labelled, not live)
| league | event_type | n | PnL $ | ROI/1u stake | maxDD $ | win% |
|---|---|---|---|---|---|---|
| NBA | sports_full_game_backtest | 10 | 23.55 | 0.2355 | 4.8 | 0.7 |
| NFL | sports_full_game_backtest | 2 | 14.7 | 0.735 | 0.0 | 1.0 |

## Calibration (Brier / log-loss; lower is better)
Coverage: {'settled_with_prob': 12, 'live': 0, 'replay': 12}
- model: {'n': 12, 'brier': 0.2172, 'log_loss': 0.6254}
- market: {'n': 12, 'brier': 0.2332, 'log_loss': 0.658}
- disagreement on live slate: {'n': 6, 'mean': 0.0793, 'median': 0.0657, 'frac_over_0.10_gate': 0.3333, 'corr_disagreement_vs_abs_blend_minus_market': -0.8311}
- estimator means: {'A': 0.6461, 'B': 0.5689, 'mc_se_mean': 0.006205}

## Gate ablation (10 gates; trade allowed at >=75% = 8/10)
| gate | n | pass_rate | win%|pass | win%|fail | n_outcome_joined |
|---|---|---|---|---|---|
| data_freshness_provenance | 32 | 0.0 | None | None | 0 |
| estimator_agreement | 32 | 0.4375 | None | None | 0 |
| expected_value_edge | 32 | 0.5312 | None | None | 0 |
| injury_certainty | 32 | 0.6875 | None | None | 0 |
| luck_band | 32 | 0.25 | None | None | 0 |
| market_liquidity | 32 | 0.1562 | None | None | 0 |
| preregistration_ledger | 32 | 1.0 | None | None | 0 |
| rest_travel_sanity | 32 | 1.0 | None | None | 0 |
| risk_reward | 32 | 0.4375 | None | None | 0 |
| simulation_convergence | 32 | 1.0 | None | None | 0 |

Live gate evaluations lack joined official outcomes for most events; win-rate columns populate only where a settlement joins. Backtest (replay) evaluations are counted in pass rates and labelled replay in the report.

## 1-unit confidence staking standardization
{
  "n_usable": 31,
  "unit_usd": 10.0,
  "flat_1unit": {
    "n": 31,
    "pnl_usd": 44.92,
    "max_drawdown_usd": 110.0,
    "win_rate": 0.4516,
    "roi_on_flat_stake": 0.1449
  },
  "tiered_confidence": {
    "n": 31,
    "pnl_usd": 35.22,
    "max_drawdown_usd": 27.5,
    "win_rate": 0.4516,
    "roi_on_flat_stake": 0.1136
  },
  "quarter_kelly_capped_1unit": {
    "n": 31,
    "pnl_usd": 5.24,
    "max_drawdown_usd": 2.31,
    "win_rate": 0.2258,
    "roi_on_flat_stake": 0.0169
  },
  "best_system": "flat_1unit",
  "recommendation": "Standardized staking: 1 unit = $10 (1% bankroll), max 1.0 unit/event. On n=31 usable settled/replay trades, 'flat_1unit' has the highest PnL ($44.92, maxDD $110.0); tiered confidence placement (PnL $35.22, maxDD $27.5) halves drawdown. Adopt: flat-to-tiered 1-unit system \u2014 1.0u only when disagreement<=0.03 & EV>=0.05, 0.5u when <=0.08 & EV>=0.02, else 0.25u; Kelly fraction capped at 1 unit. Re-rank once live settled n>=100 (replay n is small; treat as provisional)."
}

## Time ↔ price (REAL Kalshi demo ticks, Actions-collected)
Rows scanned 300001 · tickers 4889 · mean corr(t,p) -0.0307 · mean |corr| 0.3784
| ticker | ticks | span_h | first | last | drift | corr(t,p) | stdev | jumps>=.10 |
|---|---|---|---|---|---|---|---|---|
| KXLIGAPORTUGALGAME-26DEC28CSMBRA-TIE | 55 | 0.98 | 0.28500000000000003 | 0.025 | -0.26 | -0.9991 | 0.1279 | 1 |
| KXNCAAF1HSPREAD-26DEC28DUKEARIZ-ARIZ3 | 51 | 0.7 | 0.645 | 0.93 | 0.285 | 0.9972 | 0.1209 | 1 |
| KXNFLRECYDS-26DEC28NYGDET-DETSLAPORTA87-70 | 97 | 4.8 | 0.265 | 0.025 | -0.24 | -0.993 | 0.0979 | 1 |
| KXNFLRECYDS-26DEC28NYGDET-DETJWILLIAMS1-90 | 90 | 4.8 | 0.34 | 0.18 | -0.16 | -0.9923 | 0.0618 | 1 |
| KXNFLRECYDS-26DEC28NYGDET-DETSLAPORTA87-30 | 92 | 4.8 | 0.71 | 0.22 | -0.49 | -0.9882 | 0.213 | 1 |
| KXNCAAFTEAMTOTAL-26DEC28DUKEARIZ-ARIZ42 | 85 | 5.56 | 0.565 | 0.02 | -0.545 | -0.9875 | 0.1877 | 2 |
| KXNFLRECYDS-26DEC28NYGDET-DETSLAPORTA87-80 | 85 | 4.8 | 0.17 | 0.025 | -0.145 | -0.9863 | 0.0605 | 1 |
| KXNFLRECYDS-26DEC28NYGDET-DETSLAPORTA87-60 | 72 | 4.8 | 0.355 | 0.02 | -0.335 | -0.9842 | 0.1087 | 1 |
| KXNFLRECYDS-26DEC28NYGDET-DETSLAPORTA87-40 | 61 | 4.8 | 0.57 | 0.08499999999999999 | -0.485 | -0.9829 | 0.1928 | 1 |
| KXNFLRECYDS-26DEC28NYGDET-NYGMNABERS1-80 | 67 | 4.8 | 0.46 | 0.13 | -0.33 | -0.9805 | 0.1323 | 1 |

Seed series (simulated_seed labelled): {'source': 'kalshi_demo_ws', 'note': 'Live demo WebSocket ticker snapshots (price vs time, seconds).', 'retrieved_at': 1798513897.9457092}

## >=$0.10 jumps — news attribution sources
- [ESPN official scoreboard/news](https://www.espn.com/nba/)
- [NBA official injury reports](https://official.nba.com/nba-injury-report/)
- [Kalshi demo market page](https://demo.kalshi.co/markets)
- [NOAA/NWS weather (events)](https://www.weather.gov/)
Jump events on file: 468 (see data/hca571eda900__jump_events.json)

## Every live trade — entry/exit reasoning (audit trail)

### SEED-NFL-1001 · NBA · KXNFLGAME-26DEC27SFSFEA-SF · price $0.55 · model None · gates 8/10 · High · contracts 18 · outcome open · PnL None
- Entry: Model blend 0.649 vs market 0.55 (EV +0.089); estimators A=0.646 B=0.652, disagreement 0.007; 1.0 unit (High confidence); pick hash 92c91004e9426ad3 published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.007, EV=+0.089, luck_z=+1.76
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: None · demo_simulated=True

### ESPN-401873145 · NFL · KXNFLGAME-26DEC26CININD-IND · price $0.215 · model None · gates 9/10 · Low · contracts 11 · outcome no · PnL -2.36
- Entry: Buy YES on IND at $0.21: model 0.293 (home 0.293) vs market 0.227 after fees (EV +0.066); estimators A=0.466 B=0.120, disagreement 0.346; luck_z -0.56; 0.25 unit (Low confidence); pick hash 5d4ca41160facc5f published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.346, EV=+0.066, luck_z=-0.56
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T01:39:03Z via espn · demo_simulated=False

### ESPN-401873144 · NFL · KXNFLGAME-26DEC27CARPIT-PIT · price $0.405 · model None · gates 9/10 · Low · contracts 6 · outcome no · PnL -2.43
- Entry: Buy YES on PIT at $0.41: model 0.557 (home 0.557) vs market 0.422 after fees (EV +0.135); estimators A=0.607 B=0.508, disagreement 0.099; luck_z +0.51; 0.25 unit (Low confidence); pick hash a5d997a7d398ddda published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.099, EV=+0.135, luck_z=+0.51
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T21:31:44Z via espn · demo_simulated=False

### ESPN-401873142 · NFL · KXNFLGAME-26DEC25BUFDEN-DEN · price $0.265 · model None · gates 9/10 · Low · contracts 9 · outcome no · PnL -2.39
- Entry: Buy YES on DEN at $0.27: model 0.391 (home 0.391) vs market 0.279 after fees (EV +0.112); estimators A=0.529 B=0.252, disagreement 0.277; luck_z +1.56; 0.25 unit (Low confidence); pick hash bd4a3bca6578825b published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.277, EV=+0.112, luck_z=+1.56
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-26T01:49:56Z via espn · demo_simulated=False

### ESPN-401873149 · NFL · KXNFLGAME-26DEC27CLEBAL-CLE · price $0.395 · model None · gates 9/10 · Low · contracts 6 · outcome no · PnL -2.37
- Entry: Buy YES on CLE at $0.40: model 0.549 (home 0.451) vs market 0.412 after fees (EV +0.137); estimators A=0.563 B=0.339, disagreement 0.224; luck_z +0.73; 0.25 unit (Low confidence); pick hash 1aca5dafbbe89894 published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.224, EV=+0.137, luck_z=+0.73
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T22:03:36Z via espn · demo_simulated=False

### ESPN-401873150 · NFL · KXNFLGAME-26DEC27LACMIA-MIA · price $0.325 · model None · gates 9/10 · Low · contracts 7 · outcome no · PnL -2.27
- Entry: Buy YES on MIA at $0.33: model 0.489 (home 0.489) vs market 0.340 after fees (EV +0.148); estimators A=0.568 B=0.409, disagreement 0.159; luck_z -1.17; 0.25 unit (Low confidence); pick hash 50647086bcb72cc1 published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.159, EV=+0.148, luck_z=-1.17
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T21:31:44Z via espn · demo_simulated=False

### ESPN-401873152 · NFL · KXNFLGAME-26DEC27TENLV-TEN · price $0.425 · model None · gates 9/10 · Low · contracts 5 · outcome no · PnL -2.12
- Entry: Buy YES on TEN at $0.42: model 0.315 (home 0.685) vs market 0.442 after fees (EV -0.127); estimators A=0.653 B=0.716, disagreement 0.063; luck_z -0.63; 0.25 unit (Low confidence); pick hash 98803e6ca423605e published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.063, EV=-0.127, luck_z=-0.63
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-28T00:41:11Z via espn · demo_simulated=False

### ESPN-401915453 · NCAA_FOOTBALL · KXNCAAFGAME-26DEC28DUKEARIZ-DUKE · price $0.33 · model None · gates 10/10 · High · contracts 29 · outcome no · PnL -9.57
- Entry: Buy YES on DUKE at $0.33: model 0.412 (home 0.588) vs market 0.345 after fees (EV +0.067); estimators A=0.587 B=0.588, disagreement 0.001; luck_z +1.13; 1.0 unit (High confidence); pick hash 0fcc2ce9fba500d1 published before tip.
- Decision: 10/10 gates passed (100% vs required 75%); disagreement=0.001, EV=+0.067, luck_z=+1.13
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-29T03:19:15Z via espn · demo_simulated=False

### ESPN-401874423 · NCAA_FOOTBALL · KXNCAAFGAME-26DEC28ARMYVT-VT · price $0.58 · model None · gates 8/10 · Low · contracts 4 · outcome no · PnL -2.32
- Entry: Buy YES on VT at $0.58: model 0.547 (home 0.547) vs market 0.597 after fees (EV -0.050); estimators A=0.552 B=0.542, disagreement 0.011; luck_z +1.67; 0.25 unit (Low confidence); pick hash f924fa62b48375a9 published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.011, EV=-0.050, luck_z=+1.67
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-28T23:08:45Z via espn · demo_simulated=False

### ESPN-401874427 · NCAA_FOOTBALL · KXNCAAFGAME-26DEC30LOUAUB-LOU · price $0.31 · model None · gates 9/10 · Low · contracts 7 · outcome no · PnL -2.17
- Entry: Buy YES on LOU at $0.31: model 0.496 (home 0.504) vs market 0.325 after fees (EV +0.171); estimators A=0.409 B=0.599, disagreement 0.190; luck_z +1.85; 0.25 unit (Low confidence); pick hash 722922f3285c290b published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.190, EV=+0.171, luck_z=+1.85
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-30T20:41:19Z via espn · demo_simulated=False

### ESPN-401874429 · NCAA_FOOTBALL · KXNCAAFGAME-26DEC31FLANEB-NEB · price $0.42 · model None · gates 8/10 · Low · contracts 5 · outcome open · PnL None
- Entry: Buy YES on NEB at $0.42: model 0.610 (home 0.610) vs market 0.437 after fees (EV +0.173); estimators A=0.761 B=0.458, disagreement 0.302; luck_z +1.72; 0.25 unit (Low confidence); pick hash e389c83b2143e6c8 published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.302, EV=+0.173, luck_z=+1.72
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: None · demo_simulated=False

### ESPN-401923399 · NCAA_FOOTBALL · KXNCAAFGAME-27JAN02OHIONDSU-OHIO · price $0.21 · model None · gates 8/10 · Low · contracts 11 · outcome open · PnL None
- Entry: Buy YES on OHIO at $0.21: model 0.297 (home 0.703) vs market 0.222 after fees (EV +0.076); estimators A=0.755 B=0.651, disagreement 0.104; luck_z +1.93; 0.25 unit (Low confidence); pick hash be9ab041859a607c published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.104, EV=+0.076, luck_z=+1.93
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: None · demo_simulated=False

### ESPN-401874418 · NCAA_FOOTBALL · KXNCAAFGAME-26DEC26JMUPITT-PITT · price $0.285 · model None · gates 9/10 · Low · contracts 8 · outcome no · PnL -2.28
- Entry: Buy YES on PITT at $0.28: model 0.347 (home 0.347) vs market 0.299 after fees (EV +0.048); estimators A=0.307 B=0.388, disagreement 0.082; luck_z +1.61; 0.25 unit (Low confidence); pick hash f6824c58ea641e6f published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.082, EV=+0.048, luck_z=+1.61
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-26T23:01:06Z via espn · demo_simulated=False

### ESPN-401910189 · NBA · KXNBAGAME-26DEC26INDUTA-UTA · price $0.435 · model None · gates 8/10 · Low · contracts 5 · outcome no · PnL -2.17
- Entry: Buy YES on UTAH at $0.43: model 0.391 (home 0.391) vs market 0.452 after fees (EV -0.061); estimators A=0.504 B=0.279, disagreement 0.225; luck_z -1.12; 0.25 unit (Low confidence); pick hash c1c9669fe60a062e published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.225, EV=-0.061, luck_z=-1.12
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T01:39:03Z via espn · demo_simulated=False

### ESPN-401910188 · NBA · KXNBAGAME-26DEC26CHAATL-CHA · price $0.335 · model None · gates 9/10 · Low · contracts 6 · outcome yes · PnL 3.99
- Entry: Buy YES on CHA at $0.34: model 0.244 (home 0.756) vs market 0.351 after fees (EV -0.107); estimators A=0.719 B=0.793, disagreement 0.074; luck_z +0.32; 0.25 unit (Low confidence); pick hash 108d11f7d47fd3d0 published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.074, EV=-0.107, luck_z=+0.32
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-26T23:01:06Z via espn · demo_simulated=False

### ESPN-401874419 · NCAA_FOOTBALL · KXNCAAFGAME-26DEC26ILLUNC-UNC · price $0.435 · model None · gates 8/10 · Low · contracts 5 · outcome no · PnL -2.17
- Entry: Buy YES on UNC at $0.43: model 0.591 (home 0.591) vs market 0.452 after fees (EV +0.139); estimators A=0.717 B=0.466, disagreement 0.250; luck_z +2.24; 0.25 unit (Low confidence); pick hash 6a54e5d9ac8d22fb published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.250, EV=+0.139, luck_z=+2.24
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-26T23:58:24Z via espn · demo_simulated=False

### ESPN-401910199 · NBA · KXNBAGAME-26DEC27MILORL-ORL · price $0.755 · model None · gates 8/10 · Low · contracts 2 · outcome yes · PnL 0.49
- Entry: Buy YES on ORL at $0.76: model 0.825 (home 0.825) vs market 0.768 after fees (EV +0.057); estimators A=0.781 B=0.869, disagreement 0.088; luck_z -0.44; 0.25 unit (Low confidence); pick hash 0b0b475c8cca06ff published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.088, EV=+0.057, luck_z=-0.44
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-28T02:00:09Z via espn · demo_simulated=False

### ESPN-401910195 · NBA · KXNBAGAME-26DEC27OKCHOU-OKC · price $0.095 · model None · gates 9/10 · Low · contracts 19 · outcome yes · PnL 17.2
- Entry: Buy YES on OKC at $0.10: model 0.190 (home 0.810) vs market 0.101 after fees (EV +0.089); estimators A=0.719 B=0.902, disagreement 0.183; luck_z -0.59; 0.25 unit (Low confidence); pick hash 39dc1539e1bd4e6c published before tip.
- Decision: 9/10 gates passed (90% vs required 75%); disagreement=0.183, EV=+0.089, luck_z=-0.59
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T23:25:20Z via espn · demo_simulated=False

### ESPN-401873148 · NFL · KXNFLGAME-26DEC27ARINO-NO · price $0.765 · model None · gates 8/10 · Low · contracts 2 · outcome yes · PnL 0.47
- Entry: Buy YES on NO at $0.77: model 0.678 (home 0.678) vs market 0.778 after fees (EV -0.100); estimators A=0.718 B=0.638, disagreement 0.080; luck_z +0.85; 0.25 unit (Low confidence); pick hash fccfa306ae4c176f published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.080, EV=-0.100, luck_z=+0.85
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T21:31:44Z via espn · demo_simulated=False

### ESPN-401873151 · NFL · KXNFLGAME-26DEC27NENYJ-NYJ · price $0.88 · model None · gates 8/10 · Low · contracts 2 · outcome yes · PnL 0.24
- Entry: Buy YES on NYJ at $0.88: model 0.539 (home 0.539) vs market 0.887 after fees (EV -0.348); estimators A=0.579 B=0.500, disagreement 0.079; luck_z -0.65; 0.25 unit (Low confidence); pick hash d27a5199e279a9a5 published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.079, EV=-0.348, luck_z=-0.65
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-27T21:02:21Z via espn · demo_simulated=False

### ESPN-401873153 · NFL · KXNFLGAME-26DEC27SFKC-SF · price $0.535 · model None · gates 8/10 · Low · contracts 3 · outcome no · PnL -1.6
- Entry: Buy YES on SF at $0.54: model 0.587 (home 0.413) vs market 0.552 after fees (EV +0.035); estimators A=0.562 B=0.263, disagreement 0.299; luck_z +1.32; 0.25 unit (Low confidence); pick hash 8a1ad54aa64a87ce published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.299, EV=+0.035, luck_z=+1.32
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-28T00:41:11Z via espn · demo_simulated=False

### ESPN-401910197 · NBA · KXNBAGAME-26DEC27CHAMIA-MIA · price $0.605 · model None · gates 8/10 · Low · contracts 2 · outcome no · PnL -1.21
- Entry: Buy YES on MIA at $0.60: model 0.720 (home 0.720) vs market 0.622 after fees (EV +0.099); estimators A=0.677 B=0.764, disagreement 0.086; luck_z +1.55; 0.25 unit (Low confidence); pick hash 08993b7c93b19a20 published before tip.
- Decision: 8/10 gates passed (80% vs required 75%); disagreement=0.086, EV=+0.099, luck_z=+1.55
- Exit plan/recorded: Hold to resolution; settle from official final score feed. · settlement stamp: 2026-12-28T02:00:09Z via espn · demo_simulated=False

## Questions that would significantly increase performance
1. Only 12 settled trades have model probabilities — how many official-finals settlements are needed before calibration (Brier/log-loss) can rank Estimator A vs B vs market? (target >=100)
2. 10 gates have zero outcome-joined evaluations — does the settlement joiner cover every gate evaluation, or are pass/fail win rates unknowable? Which gates: data_freshness_provenance, estimator_agreement, expected_value_edge, injury_certainty, luck_band
3. Does estimator disagreement predict realized error out-of-sample (quintile test on settled trades), or is the 0.10 agreement gate threshold miscalibrated?
4. In the real tick stream, is corr(time, price) driven by approach-to-resolution information flow or by stale-quote artifacts? Split by hours-to-close and re-test.
5. For >=$0.10 jumps, what fraction have an attributable sourced news event within +/-15 min vs unexplained (liquidity gap)? Link each jump to ESPN/NWS/Kalshi news before trading through it.
6. Does the market-anchored prior (weight by OOS log-loss) beat the raw blend on settled trades once n>=100?
7. Weather markets: do forecast revisions (NWS) lead price moves, or lag them? Measure lead-lag on KXHIGH/KXLOW tick series.
8. Player props: do 9-of-10 hit-rate legs beat their rho-adjusted parlay price out-of-sample after fees?
9. Staking: does tiered confidence sizing beat flat 1-unit net of fees and drawdown at equal turnover?
10. Are backtest (replay) waivers inflating pass fractions vs live gating? Require live-equivalent gate evidence in replay before trusting ablation.

## Limitations (manual review)
- Sandbox egress to Kalshi/ESPN is blocked (probes logged in live_refresh_attempt); GitHub Actions is the canonical live collector and demo executor.
- Live ledger trades are demo_simulated seed-universe picks (15) with 1 settlement; calibration/ROI conclusions are coverage-limited until Actions settles gated demo orders against official finals.
- Seed price series are simulated_seed labelled; real-tick time-price results use the Actions-collected tick file.
- Gate win-rate ablation needs joined official outcomes per evaluated event (settlement joiner is the fix; see open questions).

## Suggestions tested this cycle
- Standardize staking to 1-unit confidence tiers (see staking section; verdict computed from data).
- Treat disagreement as headline confidence; blend underneath (already dashboard policy; ablation above tests it).
- Join official settlements to EVERY gate evaluation before trusting gate win-rates (open question #2).
