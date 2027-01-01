# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2027-01-01T06:58:38.153272+00:00. Demo/paper only — no real-money trades. Ledger chain: OK (n=206, head=897459e4c28cde82…). Settlement stamp: no settlements this run (awaiting verified finals)_

## Injury report banner

- Revision/retrieval: retrieval=2027-01-01T06:57:41.910804+00:00 ok=False; pdfs_stored=0; diff_vs_previous=None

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
| SA @ NY | 0.508 | 0.3267 | 0.1813 | 0.3846 | 0.4 | LOW |
| GB @ CHI | 0.6437 | 0.5337 | 0.1101 | 0.5844 | 0.58 | MEDIUM |
| WSH @ JAX | 0.624 | 0.624 | 0.0 | 0.562 | 0.5 | HIGH |
| KC @ LAC | 0.624 | 0.624 | 0.0 | 0.422 | 0.22 | HIGH |
| NO @ ATL | 0.624 | 0.624 | 0.0 | 0.592 | 0.56 | HIGH |
| IND @ CLE | 0.624 | 0.624 | 0.0 | 0.447 | 0.27 | HIGH |
| NYG @ DAL | 0.6423 | 0.6654 | 0.0231 | 0.5319 | 0.41 | HIGH |
| PIT @ TEN | 0.624 | 0.624 | 0.0 | 0.532 | 0.44 | HIGH |
| BUF @ MIA | 0.624 | 0.624 | 0.0 | 0.357 | 0.09 | HIGH |
| MIN @ NYJ | 0.624 | 0.624 | 0.0 | 0.487 | 0.35 | HIGH |
| LAR @ TB | 0.624 | 0.624 | 0.0 | 0.492 | 0.36 | HIGH |
| SEA @ CAR | 0.624 | 0.624 | 0.0 | 0.642 | 0.66 | HIGH |
| LV @ ARI | 0.624 | 0.624 | 0.0 | 0.662 | 0.7 | HIGH |
| DET @ CHI | 0.6247 | 0.5667 | 0.0581 | 0.4578 | 0.32 | MEDIUM |
| PHI @ SF | 0.624 | 0.624 | 0.0 | 0.772 | 0.92 | HIGH |
| DEN @ NE | 0.624 | 0.624 | 0.0 | 0.517 | 0.41 | HIGH |
| HOU @ GB | 0.6047 | 0.6552 | 0.0505 | 0.5 | 0.37 | MEDIUM |
| IOWA @ ND | 0.6313 | 0.6323 | 0.0011 | 0.5659 | 0.5 | HIGH |
| BYU @ UGA | 0.6355 | 0.5292 | 0.1063 | 0.5412 | 0.5 | MEDIUM |
| TEX @ WAKE | 0.6349 | 0.3456 | 0.2893 | 0.4951 | 0.5 | LOW |
| OU @ WIS | 0.6433 | 0.6433 | 0.0 | 0.5717 | 0.5 | HIGH |
| MEM @ LT | 0.6433 | 0.6433 | 0.0 | 0.5717 | 0.5 | HIGH |
| OHIO @ NDSU | 0.6433 | 0.6433 | 0.0 | 0.5717 | 0.5 | HIGH |
| ISU @ LSU | 0.6433 | 0.6433 | 0.0 | 0.5717 | 0.5 | HIGH |
| SDST @ MTST | 0.6429 | 0.5058 | 0.1372 | 0.5372 | 0.5 | LOW |
| TBD @ TBD | 0.6433 | 0.6433 | 0.0 | 0.5717 | 0.5 | HIGH |
| TBD @ UTAH | 0.6555 | 0.8071 | 0.1517 | 0.6157 | 0.5 | LOW |
| TBD @ TBD | 0.6433 | 0.6433 | 0.0 | 0.5717 | 0.5 | HIGH |

## Every candidate: reasoning for entry, exit, and rejection

### SA @ NY — KXNBAGAME-SYNTH-NYSA (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G02:estimator_agree', 'G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0154 evidence=EV/contract $-0.0154 vs model p=0.3846 price=0.4 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.1813 evidence=disagreement=0.1813 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.03 evidence=spread=0.03 volume24h=5000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 15, 'recent_games': 15} evidence=games=15 recent=15 threshold=>= 5
  - G06 luck_band: PASS value=0.21 evidence=max |luck z| among involved teams = 0.21 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: PASS value=30.0 evidence=injury report age=30.0h unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.4, 'ev_per_contract': -0.0154, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G02:estimator_agree', 'G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0154; disagreement=0.1813; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 5} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.3845814775672187, 'delta_pts': -0.75, 'flags': ['Synthetic Wing D (NY) Questionable — partial adjustment, minutes risk remains'], 'synthetic_impact': True}
- Injury scenario (Synthetic Wing D (NY), Questionable, impact 2.5 pts): p_home if OUT = 0.3079 (swing -0.0767); teammate prop-mean multiplier 1.075
### GB @ CHI — KXNFLGAME-SYNTH-CHIGB (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G03:data_freshness', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=0.0044 evidence=EV/contract $0.0044 vs model p=0.5844 price=0.58 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.1101 evidence=disagreement=0.1101 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.04 evidence=spread=0.04 volume24h=3000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.428 evidence=max |luck z| among involved teams = 0.428 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.018, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.018, 'risk_usd': 0.02, 'contracts_at_price': 0.03, 'kelly': 0.0104, 'agreement_scaler': 0.7, 'ev_per_contract': 0.0044, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G03:data_freshness', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0044; disagreement=0.1101; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 3} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.5843572200347023, 'delta_pts': 0.0, 'flags': []}
### WSH @ JAX — SYNTH-NFL-WSH@JAX (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.062 evidence=EV/contract $0.0620 vs model p=0.562 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.124, 'agreement_scaler': 1.0, 'ev_per_contract': 0.062, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.062; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5619999999297737, 'delta_pts': 0.0, 'flags': []}
### KC @ LAC — KXNFLGAME-27JAN02KCLAC-LAC (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.202 evidence=EV/contract $0.2020 vs model p=0.422 price=0.22 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=28142.89 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.647, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.647, 'risk_usd': 0.65, 'contracts_at_price': 2.94, 'kelly': 0.259, 'agreement_scaler': 1.0, 'ev_per_contract': 0.202, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.202; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.42199999992977366, 'delta_pts': 0.0, 'flags': []}
### NO @ ATL — KXNFLGAME-27JAN03NOATL-NO (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.032 evidence=EV/contract $0.0320 vs model p=0.592 price=0.56 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=718326.15 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 0.89, 'kelly': 0.0727, 'agreement_scaler': 1.0, 'ev_per_contract': 0.032, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.032; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5919999999297737, 'delta_pts': 0.0, 'flags': []}
### IND @ CLE — KXNFLGAME-27JAN03INDCLE-IND (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.177 evidence=EV/contract $0.1770 vs model p=0.447 price=0.27 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=7.01 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.606, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.606, 'risk_usd': 0.61, 'contracts_at_price': 2.25, 'kelly': 0.2425, 'agreement_scaler': 1.0, 'ev_per_contract': 0.177, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.177; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.4469999999297737, 'delta_pts': 0.0, 'flags': []}
### NYG @ DAL — KXNFLGAME-27JAN03NYGDAL-NYG (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.1219 evidence=EV/contract $0.1219 vs model p=0.5319 price=0.41 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0231 evidence=disagreement=0.0231 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.009999999999999953 evidence=spread=0.009999999999999953 volume24h=261983.47 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.759 evidence=max |luck z| among involved teams = 0.759 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.517, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.517, 'risk_usd': 0.52, 'contracts_at_price': 1.26, 'kelly': 0.2066, 'agreement_scaler': 1.0, 'ev_per_contract': 0.1219, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.1219; disagreement=0.0231; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 11, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': 0.0, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.531909483092615, 'delta_pts': 0.0, 'flags': []}
### PIT @ TEN — KXNFLGAME-27JAN03PITTEN-TEN (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.092 evidence=EV/contract $0.0920 vs model p=0.532 price=0.44 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.020000000000000018 evidence=spread=0.020000000000000018 volume24h=55853.59 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.14, 'kelly': 0.1643, 'agreement_scaler': 1.0, 'ev_per_contract': 0.092, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.092; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5319999999297736, 'delta_pts': 0.0, 'flags': []}
### BUF @ MIA — KXNFLGAME-27JAN03BUFMIA-MIA (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.267 evidence=EV/contract $0.2670 vs model p=0.357 price=0.09 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.009999999999999995 evidence=spread=0.009999999999999995 volume24h=1043981.12 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.734, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.734, 'risk_usd': 0.73, 'contracts_at_price': 8.15, 'kelly': 0.2934, 'agreement_scaler': 1.0, 'ev_per_contract': 0.267, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.267; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': None, 'n_prior': 3} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.35699999992977366, 'delta_pts': 0.0, 'flags': []}
### MIN @ NYJ — KXNFLGAME-27JAN03MINNYJ-NYJ (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.137 evidence=EV/contract $0.1370 vs model p=0.487 price=0.35 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.009999999999999953 evidence=spread=0.009999999999999953 volume24h=1.24 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.527, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.527, 'risk_usd': 0.53, 'contracts_at_price': 1.51, 'kelly': 0.2108, 'agreement_scaler': 1.0, 'ev_per_contract': 0.137, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.137; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.48699999992977366, 'delta_pts': 0.0, 'flags': []}
### LAR @ TB — KXNFLGAME-27JAN03LARTB-TB (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.132 evidence=EV/contract $0.1320 vs model p=0.492 price=0.36 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=0.03 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.516, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.516, 'risk_usd': 0.52, 'contracts_at_price': 1.43, 'kelly': 0.2062, 'agreement_scaler': 1.0, 'ev_per_contract': 0.132, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.132; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.49199999992977367, 'delta_pts': 0.0, 'flags': []}
### SEA @ CAR — KXNFLGAME-27JAN03SEACAR-SEA (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.018 evidence=EV/contract $-0.0180 vs model p=0.642 price=0.66 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=247743.74 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.018, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.018; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.6419999999297736, 'delta_pts': 0.0, 'flags': []}
### LV @ ARI — KXNFLGAME-27JAN03LVARI-LV (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.038 evidence=EV/contract $-0.0380 vs model p=0.662 price=0.7 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=0.01 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.038, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.038; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.6619999999297737, 'delta_pts': 0.0, 'flags': []}
### DET @ CHI — KXNFLGAME-27JAN03DETCHI-DET (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.1378 evidence=EV/contract $0.1378 vs model p=0.4578 price=0.32 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0581 evidence=disagreement=0.0581 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=641483.34 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.428 evidence=max |luck z| among involved teams = 0.428 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.56, 'kelly': 0.2027, 'agreement_scaler': 0.7, 'ev_per_contract': 0.1378, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.1378; disagreement=0.0581; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 6, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': 0.0, 'n_prior': 4} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.4578489372089165, 'delta_pts': 0.0, 'flags': []}
### PHI @ SF — KXNFLGAME-27JAN03PHISF-SF (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.148 evidence=EV/contract $-0.1480 vs model p=0.772 price=0.92 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=408786.43 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 1.0, 'ev_per_contract': -0.148, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.148; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.7719999999297738, 'delta_pts': 0.0, 'flags': []}
### DEN @ NE — KXNBAGAME-27JAN02NYKDEN-NYK (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.107 evidence=EV/contract $0.1070 vs model p=0.517 price=0.41 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.009999999999999953 evidence=spread=0.009999999999999953 volume24h=65.0 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.22, 'kelly': 0.1814, 'agreement_scaler': 1.0, 'ev_per_contract': 0.107, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.107; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5169999999297736, 'delta_pts': 0.0, 'flags': []}
### HOU @ GB — KXNFLGAME-27JAN04HOUGB-HOU (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.13 evidence=EV/contract $0.1300 vs model p=0.5 price=0.37 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0505 evidence=disagreement=0.0505 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.010000000000000009 evidence=spread=0.010000000000000009 volume24h=9104.99 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 5, 'recent_games': 5} evidence=games=5 recent=5 threshold=>= 5
  - G06 luck_band: PASS value=0.006 evidence=max |luck z| among involved teams = 0.006 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.35, 'kelly': 0.2063, 'agreement_scaler': 0.7, 'ev_per_contract': 0.13, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.13; disagreement=0.0505; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 8, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': 183.68021154848907, 'n_prior': 5} · away: {'rest_days': 5, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.49996332097888263, 'delta_pts': 0.0, 'flags': []}
### IOWA @ ND — SYNTH-NCAAF-IOWA@ND (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0659 evidence=EV/contract $0.0659 vs model p=0.5659 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0011 evidence=disagreement=0.0011 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=1.281 evidence=max |luck z| among involved teams = 1.281 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1318, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0659, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0659; disagreement=0.0011; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 12, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5658906646950133, 'delta_pts': 0.0, 'flags': []}
### BYU @ UGA — SYNTH-NCAAF-BYU@UGA (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0412 evidence=EV/contract $0.0412 vs model p=0.5412 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.1063 evidence=disagreement=0.1063 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.452 evidence=max |luck z| among involved teams = 0.452 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0823, 'agreement_scaler': 0.7, 'ev_per_contract': 0.0412, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0412; disagreement=0.1063; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 12, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5411682778304607, 'delta_pts': 0.0, 'flags': []}
### TEX @ WAKE — SYNTH-NCAAF-TEX@WAKE (sim_edge_1unit)
- Gates: 4/10 gates passed (40%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0049 evidence=EV/contract $-0.0049 vs model p=0.4951 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.2893 evidence=disagreement=0.2893 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.173 evidence=max |luck z| among involved teams = 0.173 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.4, 'ev_per_contract': -0.0049, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0049; disagreement=0.2893; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.49511588448437155, 'delta_pts': 0.0, 'flags': []}
### OU @ WIS — SYNTH-NCAAF-OU@WIS (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0717 evidence=EV/contract $0.0717 vs model p=0.5717 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1433, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0717, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0717; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5716666666006184, 'delta_pts': 0.0, 'flags': []}
### MEM @ LT — SYNTH-NCAAF-MEM@LT (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0717 evidence=EV/contract $0.0717 vs model p=0.5717 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1433, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0717, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0717; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5716666666006184, 'delta_pts': 0.0, 'flags': []}
### OHIO @ NDSU — SYNTH-NCAAF-OHIO@NDSU (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0717 evidence=EV/contract $0.0717 vs model p=0.5717 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1433, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0717, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0717; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5716666666006184, 'delta_pts': 0.0, 'flags': []}
### ISU @ LSU — SYNTH-NCAAF-ISU@LSU (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0717 evidence=EV/contract $0.0717 vs model p=0.5717 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1433, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0717, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0717; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5716666666006184, 'delta_pts': 0.0, 'flags': []}
### SDST @ MTST — SYNTH-NCAAF-SDST@MTST (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0372 evidence=EV/contract $0.0372 vs model p=0.5372 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.1372 evidence=disagreement=0.1372 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.406 evidence=max |luck z| among involved teams = 0.406 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0743, 'agreement_scaler': 0.4, 'ev_per_contract': 0.0372, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0372; disagreement=0.1372; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 22, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 23, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5371703398043014, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0717 evidence=EV/contract $0.0717 vs model p=0.5717 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1433, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0717, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0717; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5716666666006184, 'delta_pts': 0.0, 'flags': []}
### TBD @ UTAH — SYNTH-NCAAF-TBD@UTAH (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.1157 evidence=EV/contract $0.1157 vs model p=0.6157 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.1517 evidence=disagreement=0.1517 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.401 evidence=max |luck z| among involved teams = 0.401 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.2313, 'agreement_scaler': 0.4, 'ev_per_contract': 0.1157, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.1157; disagreement=0.1517; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 15, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.6156524495924476, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0717 evidence=EV/contract $0.0717 vs model p=0.5717 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.016454051666666667 evidence=stats age=0.016454051666666667h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 40, 'recent_games': 40} evidence=games=40 recent=40 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2027-01-01T06:57:41.910804+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1433, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0717, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0717; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 9, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2} · away: {'rest_days': 9, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.5716666666006184, 'delta_pts': 0.0, 'flags': []}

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

- Daily parlay — cleared line 9+ of last 10 (2027-01-01): legs=[{'player': 'Synthetic Guard A (NY)', 'prop': 'points', 'line': 24.5}, {'player': 'Synthetic QB C (CHI)', 'prop': 'passing_yards', 'line': 225.5}] rho=0.3 correlated p=0.4699 (fair $0.4699) vs naive product p=0.43874592 — correlated price printed, never withheld.

## Sharp moves (>= $0.10) & possible news links

- No >=$0.10 moves detected in collected candlestick windows this run (see TIME_PRICE report).

## Luck z-scores (refuse to lean on teams outside noise band)

### NBA
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| ATL | 1 | 1 | 0.94 | 0.25 | False |
| BKN | 1 | 1 | 0.97 | 0.18 | False |
| BOS | 2 | 1 | 1.18 | -0.26 | False |
| CHA | 1 | 0 | 0.12 | -0.38 | False |
| CLE | 1 | 1 | 0.88 | 0.38 | False |
| DEN | 1 | 1 | 0.73 | 0.62 | False |
| HOU | 1 | 0 | 0.19 | -0.49 | False |
| IND | 1 | 0 | 0.03 | -0.17 | False |
| LAC | 1 | 0 | 0.12 | -0.38 | False |
| LAL | 1 | 1 | 0.6 | 0.81 | False |
| MIA | 1 | 0 | 0.29 | -0.63 | False |
| MIL | 1 | 0 | 0.06 | -0.25 | False |
| MIN | 1 | 0 | 0.27 | -0.62 | False |
| NO | 1 | 0 | 0.4 | -0.81 | False |
| NY | 6 | 2 | 1.83 | 0.16 | False |
| OKC | 1 | 1 | 0.71 | 0.63 | False |
| ORL | 1 | 1 | 0.97 | 0.17 | False |
| PHX | 1 | 1 | 0.88 | 0.38 | False |
| SA | 5 | 4 | 3.8 | 0.21 | False |
| SAC | 1 | 0 | 0.03 | -0.18 | False |
### NFL
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| BAL | 1 | 0 | 0.2 | -0.5 | False |
| CHI | 3 | 1 | 1.36 | -0.43 | False |
| CIN | 1 | 1 | 0.8 | 0.5 | False |
| DAL | 1 | 1 | 0.63 | 0.76 | False |
| GB | 4 | 2 | 2.01 | -0.01 | False |

## Lessons learned & strategy testing

- Gates that most often block: see failed-gate counts in candidates above; G03/G09 block early runs by design (fixture data / no settled history) — that is the system working, not failing.
- Out-of-sample discipline: thresholds may only change via a NEW pre-registration version (hash-freeze), never mid-sample tweaks.
- Weather markets get special attention in WEATHER_MARKET_RESEARCH (forecast vs actual vs revision).

## Collection log (provenance + failures — work continued past each failure)

- results history file (0 rows): ok=True at 2027-01-01T06:57:33.367618+00:00 /home/runner/work/SaveHumanity/SaveHumanity/data/sh8b3f2a9c_edecd174_results_history.jsonl
- ESPN NBA scoreboard: ok=True at 2027-01-01T06:57:33.367634+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
- ESPN NFL scoreboard: ok=True at 2027-01-01T06:57:33.558621+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
- ESPN NCAAF scoreboard: ok=True at 2027-01-01T06:57:33.625882+00:00 https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard
- ESPN NCAAM scoreboard: ok=True at 2027-01-01T06:57:33.705840+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard
- ESPN NCAAW scoreboard: ok=True at 2027-01-01T06:57:33.770716+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard
- Kalshi poll KXAAPL: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXAAPL&status=open
- Kalshi poll KXBTC: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXBTC&status=open
- Kalshi poll KXCBB: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCBB&status=open
- Kalshi poll KXCFB: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCFB&status=open
- Kalshi poll KXCONGRESS: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCONGRESS&status=open
- Kalshi poll KXDOGE15M: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXDOGE15M&status=open
- Kalshi poll KXENT: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXENT&status=open
- Kalshi poll KXFED: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXFED&status=open
- Kalshi poll KXHIGH: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGH&status=open
- Kalshi poll KXHIGHNY: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGHNY&status=open
- Kalshi poll KXINX: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXINX&status=open
- Kalshi poll KXMENTION: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXMENTION&status=open
- Kalshi poll KXNBA: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBA&status=open
- Kalshi poll KXNBAGAME: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBAGAME&status=open
- Kalshi poll KXNCAA: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNCAA&status=open
- Kalshi poll KXNFL: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFL&status=open
- Kalshi poll KXNFLGAME: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFLGAME&status=open
- Kalshi poll KXPRES: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXPRES&status=open
- Kalshi poll KXRAIN: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXRAIN&status=open
- Kalshi poll KXWBB: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWBB&status=open
- Kalshi poll KXWTI: ok=True at 2027-01-01T06:57:33.858491+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWTI&status=open
- NBA injury PDFs: ok=False at 2027-01-01T06:57:41.910804+00:00 https://official.nba.com/nba-injury-report/ HTTPError: HTTP Error 403: Forbidden
- NBA stats traditional page: ok=False at 2027-01-01T06:57:42.000084+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Base TimeoutError: The read operation timed out
- NBA stats opponent page: ok=False at 2027-01-01T06:57:57.073270+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Opponent TimeoutError: The read operation timed out
- NBA stats advanced page: ok=False at 2027-01-01T06:58:12.105568+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Advanced TimeoutError: The read operation timed out
- NWS forecast Chicago: ok=True at 2027-01-01T06:58:27.392807+00:00 https://api.weather.gov/gridpoints/LOT/76,73/forecast None
- ESPN NBA standings: ok=False at 2027-01-01T06:58:27.621228+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/standings HTTPError: HTTP Error 404: Not Found
- ESPN NFL standings: ok=False at 2027-01-01T06:58:27.750193+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/standings HTTPError: HTTP Error 404: Not Found
- NWS forecast New York: ok=True at 2027-01-01T06:58:28.433920+00:00 https://api.weather.gov/gridpoints/OKX/33,42/forecast None
- NWS obs KNYC New York: ok=True at 2027-01-01T06:58:28.668248+00:00 https://api.weather.gov/stations/KNYC/observations/latest
- NWS forecast Chicago: ok=True at 2027-01-01T06:58:28.883469+00:00 https://api.weather.gov/gridpoints/LOT/76,73/forecast None
- NWS obs KORD Chicago: ok=True at 2027-01-01T06:58:28.952343+00:00 https://api.weather.gov/stations/KORD/observations/latest
- NWS forecast Los Angeles: ok=True at 2027-01-01T06:58:29.520977+00:00 https://api.weather.gov/gridpoints/LOX/155,45/forecast None
- NWS obs KLAX Los Angeles: ok=True at 2027-01-01T06:58:29.751021+00:00 https://api.weather.gov/stations/KLAX/observations/latest
- NWS forecast Denver: ok=True at 2027-01-01T06:58:30.111850+00:00 https://api.weather.gov/gridpoints/BOU/63,62/forecast None
- NWS obs KDEN Denver: ok=True at 2027-01-01T06:58:30.389433+00:00 https://api.weather.gov/stations/KDEN/observations/latest
- NWS forecast Miami: ok=True at 2027-01-01T06:58:30.744313+00:00 https://api.weather.gov/gridpoints/MFL/110,50/forecast None
- NWS obs KMIA Miami: ok=True at 2027-01-01T06:58:31.013668+00:00 https://api.weather.gov/stations/KMIA/observations/latest
- NWS forecast Dallas: ok=True at 2027-01-01T06:58:31.308436+00:00 https://api.weather.gov/gridpoints/FWD/89,104/forecast None
- NWS obs KDFW Dallas: ok=True at 2027-01-01T06:58:31.528677+00:00 https://api.weather.gov/stations/KDFW/observations/latest
- NWS forecast Houston: ok=True at 2027-01-01T06:58:31.948934+00:00 https://api.weather.gov/gridpoints/HGX/63,95/forecast None
- NWS obs KIAH Houston: ok=True at 2027-01-01T06:58:32.201168+00:00 https://api.weather.gov/stations/KIAH/observations/latest
- NWS forecast San Francisco: ok=True at 2027-01-01T06:58:32.637859+00:00 https://api.weather.gov/gridpoints/MTR/85,105/forecast None
- NWS obs KSFO San Francisco: ok=True at 2027-01-01T06:58:32.860971+00:00 https://api.weather.gov/stations/KSFO/observations/latest
