# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-30T06:52:43.138753+00:00. Demo/paper only — no real-money trades. Ledger chain: OK (n=149, head=c638533b8ffff590…). Settlement stamp: no settlements this run (awaiting verified finals)_

## Injury report banner

- Revision/retrieval: retrieval=2026-12-30T06:51:49.978542+00:00 ok=False; pdfs_stored=0; diff_vs_previous=None

## Portfolio performance (Kalshi demo account tracking)

- Placed (demo/paper): 1 · Settled: 0 · Rejected candidates: 0
- Settled PnL: $0 on $0 staked · ROI: None
- Correlation(model p, outcome) on settled: None

### Performance by strategy

| Strategy | n | win% | PnL $ | ROI |
|---|---|---|---|---|
| — | no settled trades yet |  |  |  |

### Performance by league / event type

| Event type | n | win% | PnL $ | ROI |
|---|---|---|---|---|
| — | no settled trades yet |  |  |  |

## Calibration & disagreement performance (settled trades only — Q1)

_No settled trades yet (n=0) — calibration tables activate automatically as settlements accrue. Disagreement is now stored on every placed trade record for this analysis._

## Estimator disagreement = headline confidence (blend underneath)

| Event | Elo p(home) | Stats p(home) | DISAGREEMENT (headline) | Blend p(home) | Market $ | Confidence |
|---|---|---|---|---|---|---|
| SA @ NY | 0.6065 | 0.4663 | 0.1402 | 0.4434 | 0.4 | LOW |
| GB @ CHI | 0.6021 | 0.4882 | 0.1139 | 0.5626 | 0.58 | MEDIUM |
| BAL @ CIN | 0.58 | 0.58 | 0.0 | 0.71 | 0.84 | HIGH |
| WSH @ JAX | 0.58 | 0.58 | 0.0 | 0.54 | 0.5 | HIGH |
| KC @ LAC | 0.58 | 0.58 | 0.0 | 0.405 | 0.23 | HIGH |
| NO @ ATL | 0.58 | 0.58 | 0.0 | 0.595 | 0.61 | HIGH |
| IND @ CLE | 0.58 | 0.58 | 0.0 | 0.455 | 0.33 | HIGH |
| NYG @ DAL | 0.5995 | 0.6229 | 0.0233 | 0.5006 | 0.39 | HIGH |
| PIT @ TEN | 0.58 | 0.58 | 0.0 | 0.515 | 0.45 | HIGH |
| BUF @ MIA | 0.58 | 0.58 | 0.0 | 0.335 | 0.09 | HIGH |
| MIN @ NYJ | 0.58 | 0.58 | 0.0 | 0.465 | 0.35 | HIGH |
| LAR @ TB | 0.58 | 0.58 | 0.0 | 0.47 | 0.36 | HIGH |
| SEA @ CAR | 0.58 | 0.58 | 0.0 | 0.61 | 0.64 | HIGH |
| LV @ ARI | 0.58 | 0.58 | 0.0 | 0.645 | 0.71 | HIGH |
| DET @ CHI | 0.5813 | 0.5214 | 0.0599 | 0.4457 | 0.34 | MEDIUM |
| PHI @ SF | 0.58 | 0.58 | 0.0 | 0.755 | 0.93 | HIGH |
| DEN @ NE | 0.58 | 0.58 | 0.0 | 0.505 | 0.43 | HIGH |
| HOU @ GB | 0.559 | 0.6123 | 0.0533 | 0.4828 | 0.38 | MEDIUM |
| LOU @ AUB | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| PSU @ UK | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| MIA @ UTAH | 0.6073 | 0.5924 | 0.0149 | 0.5499 | 0.5 | HIGH |
| FLA @ NEB | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| SMU @ UCLA | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| USC @ MISS | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| BAY @ MIZ | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| IOWA @ ND | 0.6033 | 0.6038 | 0.0005 | 0.5518 | 0.5 | HIGH |
| BYU @ UGA | 0.6064 | 0.4994 | 0.107 | 0.5265 | 0.5 | MEDIUM |
| TEX @ WAKE | 0.6058 | 0.3184 | 0.2874 | 0.4811 | 0.5 | LOW |
| OU @ WIS | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| MEM @ LT | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| OHIO @ NDSU | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| ISU @ LSU | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| SDST @ MTST | 0.6146 | 0.476 | 0.1387 | 0.5226 | 0.5 | LOW |
| TBD @ TBD | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| TBD @ TBD | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |
| TBD @ TBD | 0.6151 | 0.6151 | 0.0 | 0.5575 | 0.5 | HIGH |

## Every candidate: reasoning for entry, exit, and rejection

### SA @ NY — KXNBAGAME-SYNTH-NYSA (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G02:estimator_agree', 'G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0434 evidence=EV/contract $0.0434 vs model p=0.4434 price=0.4 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.1402 evidence=disagreement=0.1402 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.03 evidence=spread=0.03 volume24h=5000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 15, 'recent_games': 15} evidence=games=15 recent=15 threshold=>= 5
  - G06 luck_band: PASS value=0.595 evidence=max |luck z| among involved teams = 0.595 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: PASS value=30.0 evidence=injury report age=30.0h unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.25, 'kelly': 0.0724, 'agreement_scaler': 0.4, 'ev_per_contract': 0.0434, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G02:estimator_agree', 'G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0434; disagreement=0.1402; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 5} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.44343654667466187, 'delta_pts': -0.75, 'flags': ['Synthetic Wing D (NY) Questionable — partial adjustment, minutes risk remains'], 'synthetic_impact': True}
- Injury scenario (Synthetic Wing D (NY), Questionable, impact 2.5 pts): p_home if OUT = 0.3629 (swing -0.0805); teammate prop-mean multiplier 1.075
### GB @ CHI — KXNFLGAME-SYNTH-CHIGB (sim_edge_1unit)
- Gates: 4/10 gates passed (40%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G03:data_freshness', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0174 evidence=EV/contract $-0.0174 vs model p=0.5626 price=0.58 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.1139 evidence=disagreement=0.1139 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.04 evidence=spread=0.04 volume24h=3000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.363 evidence=max |luck z| among involved teams = 0.363 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.7, 'ev_per_contract': -0.0174, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G03:data_freshness', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0174; disagreement=0.1139; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 3} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.5625695530756258, 'delta_pts': 0.0, 'flags': []}
### BAL @ CIN — KXNFLGAME-26DEC31BALCIN-CIN (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.13 evidence=EV/contract $-0.1300 vs model p=0.71 price=0.84 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=766227.12 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': False, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.13, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.13; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 13, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.7099999999703488, 'delta_pts': 0.0, 'flags': []}
### WSH @ JAX — SYNTH-NFL-WSH@JAX (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.04 evidence=EV/contract $0.0400 vs model p=0.54 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.08, 'agreement_scaler': 1.0, 'ev_per_contract': 0.04, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.04; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5399999999703489, 'delta_pts': 0.0, 'flags': []}
### KC @ LAC — KXNFLGAME-27JAN02KCLAC-LAC (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.175 evidence=EV/contract $0.1750 vs model p=0.405 price=0.23 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.020000000000000018 evidence=spread=0.020000000000000018 volume24h=17085.39 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.568, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.568, 'risk_usd': 0.57, 'contracts_at_price': 2.47, 'kelly': 0.2273, 'agreement_scaler': 1.0, 'ev_per_contract': 0.175, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.175; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.40499999997034886, 'delta_pts': 0.0, 'flags': []}
### NO @ ATL — KXNFLGAME-27JAN03NOATL-NO (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.015 evidence=EV/contract $-0.0150 vs model p=0.595 price=0.61 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=5.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': False, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.015, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.015; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5949999999703488, 'delta_pts': 0.0, 'flags': []}
### IND @ CLE — KXNFLGAME-27JAN03INDCLE-IND (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.125 evidence=EV/contract $0.1250 vs model p=0.455 price=0.33 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.020000000000000018 evidence=spread=0.020000000000000018 volume24h=74.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.52, 'kelly': 0.1866, 'agreement_scaler': 1.0, 'ev_per_contract': 0.125, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.125; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.4549999999703489, 'delta_pts': 0.0, 'flags': []}
### NYG @ DAL — KXNFLGAME-27JAN03NYGDAL-NYG (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.1106 evidence=EV/contract $0.1106 vs model p=0.5006 price=0.39 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0233 evidence=disagreement=0.0233 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.020000000000000018 evidence=spread=0.020000000000000018 volume24h=262348.72 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.832 evidence=max |luck z| among involved teams = 0.832 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.28, 'kelly': 0.1813, 'agreement_scaler': 1.0, 'ev_per_contract': 0.1106, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.1106; disagreement=0.0233; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': 0.0, 'n_prior': 2} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5005950084993258, 'delta_pts': 0.0, 'flags': []}
### PIT @ TEN — KXNFLGAME-27JAN03PITTEN-TEN (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.065 evidence=EV/contract $0.0650 vs model p=0.515 price=0.45 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=130059.85 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.11, 'kelly': 0.1182, 'agreement_scaler': 1.0, 'ev_per_contract': 0.065, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.065; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5149999999703488, 'delta_pts': 0.0, 'flags': []}
### BUF @ MIA — KXNFLGAME-27JAN03BUFMIA-MIA (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.245 evidence=EV/contract $0.2450 vs model p=0.335 price=0.09 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.009999999999999995 evidence=spread=0.009999999999999995 volume24h=688227.43 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.673, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.673, 'risk_usd': 0.67, 'contracts_at_price': 7.48, 'kelly': 0.2692, 'agreement_scaler': 1.0, 'ev_per_contract': 0.245, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.245; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 4} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.33499999997034885, 'delta_pts': 0.0, 'flags': []}
### MIN @ NYJ — KXNFLGAME-27JAN03MINNYJ-NYJ (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.115 evidence=EV/contract $0.1150 vs model p=0.465 price=0.35 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.009999999999999953 evidence=spread=0.009999999999999953 volume24h=5.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.43, 'kelly': 0.1769, 'agreement_scaler': 1.0, 'ev_per_contract': 0.115, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.115; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.46499999997034885, 'delta_pts': 0.0, 'flags': []}
### LAR @ TB — KXNFLGAME-27JAN03LARTB-TB (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.11 evidence=EV/contract $0.1100 vs model p=0.47 price=0.36 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=5.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.39, 'kelly': 0.1719, 'agreement_scaler': 1.0, 'ev_per_contract': 0.11, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.11; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.46999999997034886, 'delta_pts': 0.0, 'flags': []}
### SEA @ CAR — KXNFLGAME-27JAN03SEACAR-SEA (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.03 evidence=EV/contract $-0.0300 vs model p=0.61 price=0.64 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=5.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': False, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.03, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.03; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.6099999999703489, 'delta_pts': 0.0, 'flags': []}
### LV @ ARI — KXNFLGAME-27JAN03LVARI-LV (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.065 evidence=EV/contract $-0.0650 vs model p=0.645 price=0.71 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': False, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.065, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.065; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.6449999999703488, 'delta_pts': 0.0, 'flags': []}
### DET @ CHI — KXNFLGAME-27JAN03DETCHI-DET (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.1057 evidence=EV/contract $0.1057 vs model p=0.4457 price=0.34 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0599 evidence=disagreement=0.0599 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=100016.36 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.363 evidence=max |luck z| among involved teams = 0.363 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.47, 'kelly': 0.1601, 'agreement_scaler': 0.7, 'ev_per_contract': 0.1057, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.1057; disagreement=0.0599; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 5} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.44568179811383457, 'delta_pts': 0.0, 'flags': []}
### PHI @ SF — KXNFLGAME-27JAN03PHISF-SF (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.175 evidence=EV/contract $-0.1750 vs model p=0.755 price=0.93 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.020000000000000018 evidence=spread=0.020000000000000018 volume24h=746260.71 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': False, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.175, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.175; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.754999999970349, 'delta_pts': 0.0, 'flags': []}
### DEN @ NE — KXNBAGAME-27JAN02NYKDEN-NYK (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.075 evidence=EV/contract $0.0750 vs model p=0.505 price=0.43 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.04999999999999999 evidence=spread=0.04999999999999999 volume24h=139.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.16, 'kelly': 0.1316, 'agreement_scaler': 1.0, 'ev_per_contract': 0.075, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.075; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5049999999703488, 'delta_pts': 0.0, 'flags': []}
### HOU @ GB — KXNFLGAME-27JAN04HOUGB-HOU (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.1028 evidence=EV/contract $0.1028 vs model p=0.4828 price=0.38 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0533 evidence=disagreement=0.0533 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.020000000000000018 evidence=spread=0.020000000000000018 volume24h=6.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: FAIL value={'historical_games': 4, 'recent_games': 4} evidence=games=4 recent=4 threshold=>= 5
  - G06 luck_band: PASS value=0.102 evidence=max |luck z| among involved teams = 0.102 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.32, 'kelly': 0.1658, 'agreement_scaler': 0.7, 'ev_per_contract': 0.1028, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G05:sample_size', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.1028; disagreement=0.0533; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 8, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': 183.68021154848907, 'n_prior': 5} · away: {'rest_days': 5, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.48280970540983026, 'delta_pts': 0.0, 'flags': []}
### LOU @ AUB — SYNTH-NCAAF-LOU@AUB (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### PSU @ UK — SYNTH-NCAAF-PSU@UK (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### MIA @ UTAH — SYNTH-NCAAF-MIA@UTAH (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0499 evidence=EV/contract $0.0499 vs model p=0.5499 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0149 evidence=disagreement=0.0149 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.719 evidence=max |luck z| among involved teams = 0.719 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0999, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0499, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0499; disagreement=0.0149; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': None, 'n_prior': 3}
- Injury adjustment: {'p_home_adjusted': 0.5499417616745292, 'delta_pts': 0.0, 'flags': []}
### FLA @ NEB — SYNTH-NCAAF-FLA@NEB (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### SMU @ UCLA — SYNTH-NCAAF-SMU@UCLA (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### USC @ MISS — SYNTH-NCAAF-USC@MISS (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### BAY @ MIZ — SYNTH-NCAAF-BAY@MIZ (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### IOWA @ ND — SYNTH-NCAAF-IOWA@ND (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0518 evidence=EV/contract $0.0518 vs model p=0.5518 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0005 evidence=disagreement=0.0005 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=1.206 evidence=max |luck z| among involved teams = 1.206 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1035, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0518, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0518; disagreement=0.0005; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.551766582847334, 'delta_pts': 0.0, 'flags': []}
### BYU @ UGA — SYNTH-NCAAF-BYU@UGA (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0265 evidence=EV/contract $0.0265 vs model p=0.5265 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.107 evidence=disagreement=0.107 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.483 evidence=max |luck z| among involved teams = 0.483 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0529, 'agreement_scaler': 0.7, 'ev_per_contract': 0.0265, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0265; disagreement=0.107; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 12, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5264575497512656, 'delta_pts': 0.0, 'flags': []}
### TEX @ WAKE — SYNTH-NCAAF-TEX@WAKE (sim_edge_1unit)
- Gates: 4/10 gates passed (40%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0189 evidence=EV/contract $-0.0189 vs model p=0.4811 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.2874 evidence=disagreement=0.2874 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.188 evidence=max |luck z| among involved teams = 0.188 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.4, 'ev_per_contract': -0.0189, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0189; disagreement=0.2874; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.4810576216971534, 'delta_pts': 0.0, 'flags': []}
### OU @ WIS — SYNTH-NCAAF-OU@WIS (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### MEM @ LT — SYNTH-NCAAF-MEM@LT (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### OHIO @ NDSU — SYNTH-NCAAF-OHIO@NDSU (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### ISU @ LSU — SYNTH-NCAAF-ISU@LSU (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### SDST @ MTST — SYNTH-NCAAF-SDST@MTST (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0226 evidence=EV/contract $0.0226 vs model p=0.5226 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.1387 evidence=disagreement=0.1387 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.435 evidence=max |luck z| among involved teams = 0.435 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0453, 'agreement_scaler': 0.4, 'ev_per_contract': 0.0226, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0226; disagreement=0.1387; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 22, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 23, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5226472924807144, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0575 evidence=EV/contract $0.0575 vs model p=0.5575 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016437335 evidence=stats age=0.016437335h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 33, 'recent_games': 33} evidence=games=33 recent=33 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-30T06:51:49.978542+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1151, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0575, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0575; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 9, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2} · away: {'rest_days': 9, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.557547169743849, 'delta_pts': 0.0, 'flags': []}

## Placed trades (full detail)

| Time (s-precise UTC) | Ticker | Side | Price $ | Contracts | Units | Model p | EV $ | Outcome | PnL $ | ROI |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-25T21:11:21.285974+00:00 | KXNBAGAME-SYNTH-NYSA | bid_yes_SA | 0.4 | 1.25 | 0.5 | 0.4319 | 0.0319 | None | None | None |

- **KXNBAGAME-SYNTH-NYSA**: entry — Entered 1.25 contracts of KXNBAGAME-SYNTH-NYSA (bid_yes_SA) at $0.4 = 0.5 units (1-unit system). Model p=0.4319 vs market $0.4, EV $0.0319/contract. Estimators: Elo 0.5657 / Stats 0.4607 (home), disagreement 0.105 = HEADLINE confidence MEDIUM. Gates 8/10 gates passed (80%); threshold 75% -> ALLOW. Exit plan: hold to settlement unless sharp adverse move >=$0.10 with sourced news or post-injury disagreement >0.20 — then exit with logged reason.
  exit — Hold to settlement (strategy exit_rule in pre-registration). 

## Best-performing trades ranking

| Rank | Ticker | Event type | PnL $ | ROI | Outcome |
|---|---|---|---|---|---|
| — | no settled trades yet |  |  |  |  |

## Parlay pricing: correlated (rho) vs naive product

- Daily parlay — cleared line 9+ of last 10 (2026-12-30): legs=[{'player': 'Synthetic Guard A (NY)', 'prop': 'points', 'line': 24.5}, {'player': 'Synthetic QB C (CHI)', 'prop': 'passing_yards', 'line': 225.5}] rho=0.3 correlated p=0.48955 (fair $0.4895) vs naive product p=0.43874592 — correlated price printed, never withheld.

## Sharp moves (>= $0.10) & possible news links

- No >=$0.10 moves detected in collected candlestick windows this run (see TIME_PRICE report).

## Luck z-scores (refuse to lean on teams outside noise band)

### NBA
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| ATL | 1 | 1 | 0.68 | 0.69 | False |
| BKN | 1 | 0 | 0.06 | -0.26 | False |
| BOS | 2 | 1 | 1.08 | -0.12 | False |
| CHA | 1 | 1 | 0.99 | 0.11 | False |
| CHI | 1 | 0 | 0.32 | -0.69 | False |
| DAL | 1 | 1 | 0.96 | 0.21 | False |
| HOU | 2 | 0 | 0.28 | -0.6 | False |
| IND | 1 | 1 | 0.71 | 0.65 | False |
| LAC | 1 | 0 | 0.29 | -0.65 | False |
| LAL | 1 | 1 | 0.96 | 0.19 | False |
| MEM | 1 | 0 | 0.22 | -0.53 | False |
| MIA | 1 | 0 | 0.04 | -0.21 | False |
| MIL | 1 | 0 | 0.08 | -0.3 | False |
| NY | 5 | 2 | 2.05 | -0.05 | False |
| OKC | 1 | 1 | 0.92 | 0.3 | False |
| ORL | 1 | 0 | 0.01 | -0.11 | False |
| PHI | 1 | 1 | 1.0 | 0.03 | False |
| POR | 1 | 1 | 0.94 | 0.26 | False |
| SA | 5 | 4 | 3.4 | 0.6 | False |
| SAC | 1 | 0 | 0.0 | -0.03 | False |
### NFL
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| CHI | 3 | 1 | 1.31 | -0.36 | False |
| DAL | 1 | 1 | 0.59 | 0.83 | False |
| GB | 4 | 2 | 2.1 | -0.1 | False |

## Lessons learned & strategy testing

- Gates that most often block: see failed-gate counts in candidates above; G03/G09 block early runs by design (fixture data / no settled history) — that is the system working, not failing.
- Out-of-sample discipline: thresholds may only change via a NEW pre-registration version (hash-freeze), never mid-sample tweaks.
- Weather markets get special attention in WEATHER_MARKET_RESEARCH (forecast vs actual vs revision).

## Collection log (provenance + failures — work continued past each failure)

- results history file (0 rows): ok=True at 2026-12-30T06:51:40.775265+00:00 /home/runner/work/SaveHumanity/SaveHumanity/data/sh8b3f2a9c_edecd174_results_history.jsonl
- ESPN NBA scoreboard: ok=True at 2026-12-30T06:51:40.775278+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
- ESPN NFL scoreboard: ok=True at 2026-12-30T06:51:41.042324+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
- ESPN NCAAF scoreboard: ok=True at 2026-12-30T06:51:41.120624+00:00 https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard
- ESPN NCAAM scoreboard: ok=True at 2026-12-30T06:51:41.335470+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard
- ESPN NCAAW scoreboard: ok=True at 2026-12-30T06:51:41.420146+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard
- Kalshi poll KXAAPL: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXAAPL&status=open
- Kalshi poll KXBTC: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXBTC&status=open
- Kalshi poll KXCBB: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCBB&status=open
- Kalshi poll KXCFB: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCFB&status=open
- Kalshi poll KXCONGRESS: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCONGRESS&status=open
- Kalshi poll KXDOGE15M: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXDOGE15M&status=open
- Kalshi poll KXENT: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXENT&status=open
- Kalshi poll KXFED: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXFED&status=open
- Kalshi poll KXHIGH: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGH&status=open
- Kalshi poll KXHIGHNY: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGHNY&status=open
- Kalshi poll KXINX: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXINX&status=open
- Kalshi poll KXMENTION: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXMENTION&status=open
- Kalshi poll KXNBA: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBA&status=open
- Kalshi poll KXNBAGAME: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBAGAME&status=open
- Kalshi poll KXNCAA: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNCAA&status=open
- Kalshi poll KXNFL: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFL&status=open
- Kalshi poll KXNFLGAME: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFLGAME&status=open
- Kalshi poll KXPRES: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXPRES&status=open
- Kalshi poll KXRAIN: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXRAIN&status=open
- Kalshi poll KXWBB: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWBB&status=open
- Kalshi poll KXWTI: ok=True at 2026-12-30T06:51:41.493631+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWTI&status=open
- NBA injury PDFs: ok=False at 2026-12-30T06:51:49.978542+00:00 https://official.nba.com/nba-injury-report/ HTTPError: HTTP Error 403: Forbidden
- NBA stats traditional page: ok=False at 2026-12-30T06:51:50.133722+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Base TimeoutError: The read operation timed out
- NBA stats opponent page: ok=False at 2026-12-30T06:52:05.196854+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Opponent TimeoutError: The read operation timed out
- NBA stats advanced page: ok=False at 2026-12-30T06:52:20.234998+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Advanced TimeoutError: The read operation timed out
- NWS forecast Chicago: ok=True at 2026-12-30T06:52:35.437011+00:00 https://api.weather.gov/gridpoints/LOT/76,73/forecast None
- ESPN NBA standings: ok=False at 2026-12-30T06:52:35.735980+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/standings HTTPError: HTTP Error 404: Not Found
- ESPN NFL standings: ok=False at 2026-12-30T06:52:35.819079+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/standings HTTPError: HTTP Error 404: Not Found
- NWS forecast New York: ok=True at 2026-12-30T06:52:35.962240+00:00 https://api.weather.gov/gridpoints/OKX/33,42/forecast None
- NWS obs KNYC New York: ok=True at 2026-12-30T06:52:36.253326+00:00 https://api.weather.gov/stations/KNYC/observations/latest
- NWS forecast Chicago: ok=True at 2026-12-30T06:52:36.493686+00:00 https://api.weather.gov/gridpoints/LOT/76,73/forecast None
- NWS obs KORD Chicago: ok=True at 2026-12-30T06:52:36.540347+00:00 https://api.weather.gov/stations/KORD/observations/latest
- NWS forecast Los Angeles: ok=True at 2026-12-30T06:52:36.795276+00:00 https://api.weather.gov/gridpoints/LOX/155,45/forecast None
- NWS obs KLAX Los Angeles: ok=True at 2026-12-30T06:52:37.260419+00:00 https://api.weather.gov/stations/KLAX/observations/latest
- NWS forecast Denver: ok=True at 2026-12-30T06:52:37.543097+00:00 https://api.weather.gov/gridpoints/BOU/63,62/forecast None
- NWS obs KDEN Denver: ok=True at 2026-12-30T06:52:37.797944+00:00 https://api.weather.gov/stations/KDEN/observations/latest
- NWS forecast Miami: ok=True at 2026-12-30T06:52:38.032880+00:00 https://api.weather.gov/gridpoints/MFL/110,50/forecast None
- NWS obs KMIA Miami: ok=True at 2026-12-30T06:52:38.272944+00:00 https://api.weather.gov/stations/KMIA/observations/latest
- NWS forecast Dallas: ok=True at 2026-12-30T06:52:38.890041+00:00 https://api.weather.gov/gridpoints/FWD/89,104/forecast None
- NWS obs KDFW Dallas: ok=True at 2026-12-30T06:52:39.219154+00:00 https://api.weather.gov/stations/KDFW/observations/latest
- NWS forecast Houston: ok=True at 2026-12-30T06:52:39.491539+00:00 https://api.weather.gov/gridpoints/HGX/63,95/forecast None
- NWS obs KIAH Houston: ok=True at 2026-12-30T06:52:39.861272+00:00 https://api.weather.gov/stations/KIAH/observations/latest
- NWS forecast San Francisco: ok=True at 2026-12-30T06:52:40.085188+00:00 https://api.weather.gov/gridpoints/MTR/85,105/forecast None
- NWS obs KSFO San Francisco: ok=True at 2026-12-30T06:52:40.352694+00:00 https://api.weather.gov/stations/KSFO/observations/latest
