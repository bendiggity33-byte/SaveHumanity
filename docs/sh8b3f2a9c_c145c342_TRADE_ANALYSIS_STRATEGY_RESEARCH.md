# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-29T07:06:12.213611+00:00. Demo/paper only — no real-money trades. Ledger chain: OK (n=76, head=bcff6cad6fa387e4…). Settlement stamp: no settlements this run (awaiting verified finals)_

## Injury report banner

- Revision/retrieval: retrieval=2026-12-29T07:05:19.035485+00:00 ok=False; pdfs_stored=0; diff_vs_previous=None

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
| SA @ NY | 0.5854 | 0.4814 | 0.104 | 0.4419 | 0.4 | MEDIUM |
| GB @ CHI | 0.5772 | 0.4617 | 0.1155 | 0.5497 | 0.58 | MEDIUM |
| ECU @ SC | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| OKST @ CLEM | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| HOU @ ORE | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| LOU @ AUB | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| PSU @ UK | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| MIA @ UTAH | 0.6042 | 0.5893 | 0.0149 | 0.5484 | 0.5 | HIGH |
| FLA @ NEB | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| SMU @ UCLA | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| USC @ MISS | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| BAY @ MIZ | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| IOWA @ ND | 0.6002 | 0.6007 | 0.0005 | 0.5502 | 0.5 | HIGH |
| BYU @ UGA | 0.6032 | 0.4962 | 0.1071 | 0.5249 | 0.5 | MEDIUM |
| TEX @ WAKE | 0.6026 | 0.3156 | 0.2871 | 0.4795 | 0.5 | LOW |
| OU @ WIS | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| MEM @ LT | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| OHIO @ NDSU | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| ISU @ LSU | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| SDST @ MTST | 0.6115 | 0.4727 | 0.1388 | 0.5211 | 0.5 | LOW |
| TBD @ TBD | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| TBD @ TBD | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |
| TBD @ TBD | 0.612 | 0.612 | 0.0 | 0.556 | 0.5 | HIGH |

## Every candidate: reasoning for entry, exit, and rejection

### SA @ NY — KXNBAGAME-SYNTH-NYSA (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: PASS value=0.0419 evidence=EV/contract $0.0419 vs model p=0.4419 price=0.4 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.104 evidence=disagreement=0.104 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.03 evidence=spread=0.03 volume24h=5000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 10, 'recent_games': 10} evidence=games=10 recent=10 threshold=>= 5
  - G06 luck_band: PASS value=0.529 evidence=max |luck z| among involved teams = 0.529 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: PASS value=30.0 evidence=injury report age=30.0h unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': True, 'duplicate': True, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.25, 'kelly': 0.0699, 'agreement_scaler': 0.7, 'ev_per_contract': 0.0419, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G03:data_freshness', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=0.0419; disagreement=0.104; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 5} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.4419316543105074, 'delta_pts': -0.75, 'flags': ['Synthetic Wing D (NY) Questionable — partial adjustment, minutes risk remains'], 'synthetic_impact': True}
- Injury scenario (Synthetic Wing D (NY), Questionable, impact 2.5 pts): p_home if OUT = 0.3615 (swing -0.0804); teammate prop-mean multiplier 1.075
### GB @ CHI — KXNFLGAME-SYNTH-CHIGB (sim_edge_1unit)
- Gates: 5/10 gates passed (50%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G03:data_freshness', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0303 evidence=EV/contract $-0.0303 vs model p=0.5497 price=0.58 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.1155 evidence=disagreement=0.1155 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: FAIL value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=True threshold=<= 72h and not fixture-only
  - G04 liquidity: PASS value=0.04 evidence=spread=0.04 volume24h=3000 threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 19, 'recent_games': 19} evidence=games=19 recent=19 threshold=>= 5
  - G06 luck_band: PASS value=0.329 evidence=max |luck z| among involved teams = 0.329 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': True, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.7, 'ev_per_contract': -0.0303, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G03:data_freshness', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0303; disagreement=0.1155; fixture_only=True
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 3} · away: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': 0.0, 'n_prior': 4}
- Injury adjustment: {'p_home_adjusted': 0.5497243865027488, 'delta_pts': 0.0, 'flags': []}
### ECU @ SC — SYNTH-NCAAF-ECU@SC (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### OKST @ CLEM — SYNTH-NCAAF-OKST@CLEM (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### HOU @ ORE — SYNTH-NCAAF-HOU@ORE (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 4, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### LOU @ AUB — SYNTH-NCAAF-LOU@AUB (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### PSU @ UK — SYNTH-NCAAF-PSU@UK (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': True, 'games_in_prior_4_days': 3, 'travel_miles': None, 'n_prior': 2} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### MIA @ UTAH — SYNTH-NCAAF-MIA@UTAH (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.0484 evidence=EV/contract $0.0484 vs model p=0.5484 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0149 evidence=disagreement=0.0149 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.724 evidence=max |luck z| among involved teams = 0.724 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0967, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0484, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.0484; disagreement=0.0149; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.5483632006542732, 'delta_pts': 0.0, 'flags': []}
### FLA @ NEB — SYNTH-NCAAF-FLA@NEB (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### SMU @ UCLA — SYNTH-NCAAF-SMU@UCLA (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### USC @ MISS — SYNTH-NCAAF-USC@MISS (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 1, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### BAY @ MIZ — SYNTH-NCAAF-BAY@MIZ (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### IOWA @ ND — SYNTH-NCAAF-IOWA@ND (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.0502 evidence=EV/contract $0.0502 vs model p=0.5502 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0005 evidence=disagreement=0.0005 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=1.198 evidence=max |luck z| among involved teams = 1.198 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.1004, 'agreement_scaler': 1.0, 'ev_per_contract': 0.0502, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.0502; disagreement=0.0005; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 2, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 12, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5502212381836715, 'delta_pts': 0.0, 'flags': []}
### BYU @ UGA — SYNTH-NCAAF-BYU@UGA (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.0249 evidence=EV/contract $0.0249 vs model p=0.5249 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.1071 evidence=disagreement=0.1071 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.487 evidence=max |luck z| among involved teams = 0.487 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0497, 'agreement_scaler': 0.7, 'ev_per_contract': 0.0249, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.0249; disagreement=0.1071; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 12, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5248557187393423, 'delta_pts': 0.0, 'flags': []}
### TEX @ WAKE — SYNTH-NCAAF-TEX@WAKE (sim_edge_1unit)
- Gates: 4/10 gates passed (40%); threshold 75% -> BLOCK · failed: ['G01:edge_ev', 'G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']
  - G01 edge_ev: FAIL value=-0.0205 evidence=EV/contract $-0.0205 vs model p=0.4795 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.2871 evidence=disagreement=0.2871 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.19 evidence=max |luck z| among involved teams = 0.19 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: FAIL value={'risk_ok': False, 'duplicate': False, 'units': 0.0, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.0, 'risk_usd': 0.0, 'contracts_at_price': 0.0, 'kelly': 0.0, 'agreement_scaler': 0.4, 'ev_per_contract': -0.0205, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G01:edge_ev', 'G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill', 'G10:risk_and_dedup']; EV=-0.0205; disagreement=0.2871; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': 3, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.4795406291654486, 'delta_pts': 0.0, 'flags': []}
### OU @ WIS — SYNTH-NCAAF-OU@WIS (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### MEM @ LT — SYNTH-NCAAF-MEM@LT (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### OHIO @ NDSU — SYNTH-NCAAF-OHIO@NDSU (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### ISU @ LSU — SYNTH-NCAAF-ISU@LSU (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 4, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### SDST @ MTST — SYNTH-NCAAF-SDST@MTST (sim_edge_1unit)
- Gates: 6/10 gates passed (60%); threshold 75% -> BLOCK · failed: ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.0211 evidence=EV/contract $0.0211 vs model p=0.5211 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: FAIL value=0.1388 evidence=disagreement=0.1388 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.438 evidence=max |luck z| among involved teams = 0.438 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.0421, 'agreement_scaler': 0.4, 'ev_per_contract': 0.0211, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G02:estimator_agree', 'G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.0211; disagreement=0.1388; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 22, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 23, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5210677475427464, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0} · away: {'rest_days': None, 'back_to_back': False, 'three_in_four': False, 'travel_miles': None, 'n_prior': 0}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1} · away: {'rest_days': 0, 'back_to_back': True, 'three_in_four': False, 'games_in_prior_4_days': 2, 'travel_miles': None, 'n_prior': 1}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}
### TBD @ TBD — SYNTH-NCAAF-TBD@TBD (sim_edge_1unit)
- Gates: 7/10 gates passed (70%); threshold 75% -> BLOCK · failed: ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']
  - G01 edge_ev: PASS value=0.056 evidence=EV/contract $0.0560 vs model p=0.556 price=0.5 threshold=>= 0.02
  - G02 estimator_agree: PASS value=0.0 evidence=disagreement=0.0 (HEADLINE confidence; blend underneath) threshold=<= 0.12
  - G03 data_freshness: PASS value=0.01658327638888889 evidence=stats age=0.01658327638888889h source=live ESPN/Kalshi fixture_only=False threshold=<= 72h and not fixture-only
  - G04 liquidity: FAIL value=None evidence=spread=None volume24h=None threshold=spread <= 0.05 or vol>=100
  - G05 sample_size: PASS value={'historical_games': 30, 'recent_games': 30} evidence=games=30 recent=30 threshold=>= 5
  - G06 luck_band: PASS value=0.0 evidence=max |luck z| among involved teams = 0.0 (strategy leaning on z outside band is refused) threshold=<= 2.0
  - G07 injury_certainty: FAIL value=None evidence=injury report age=Noneh unresolved_high=False revision=2026-12-29T07:05:19.035485+00:00 threshold=<= 36h, none unresolved
  - G08 price_move_sanity: PASS value=0.0 evidence=|move| last 1h=$0.0 news_sourced=False threshold=< 0.1 or sourced news
  - G09 oos_skill: FAIL value=None evidence=out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet) threshold=True
  - G10 risk_and_dedup: PASS value={'risk_ok': True, 'duplicate': False, 'units': 0.5, 'exposure_usd': 0.5} evidence=1-unit sizing caps + deterministic client_order_id dedup + exposure limit threshold=risk_ok and not duplicate
- Sizing (1-unit system): {'units': 0.5, 'risk_usd': 0.5, 'contracts_at_price': 1.0, 'kelly': 0.112, 'agreement_scaler': 1.0, 'ev_per_contract': 0.056, 'unit_usd': 1.0, 'formula': 'units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price'}
- Entry reasoning: n/a
- Rejection reasoning: Rejected: failed gates ['G04:liquidity', 'G07:injury_certainty', 'G09:oos_skill']; EV=0.056; disagreement=0.0; fixture_only=False
- Exit plan: hold to settlement per pre-registration, or exit on >=$0.10 adverse sharp move with sourced news / post-injury disagreement >0.20 (logged).
- Rest/travel home: {'rest_days': 9, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2} · away: {'rest_days': 9, 'back_to_back': False, 'three_in_four': False, 'games_in_prior_4_days': 1, 'travel_miles': None, 'n_prior': 2}
- Injury adjustment: {'p_home_adjusted': 0.5559999999343015, 'delta_pts': 0.0, 'flags': []}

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

- Daily parlay — cleared line 9+ of last 10 (2026-12-29): legs=[{'player': 'Synthetic Guard A (NY)', 'prop': 'points', 'line': 24.5}, {'player': 'Synthetic QB C (CHI)', 'prop': 'passing_yards', 'line': 225.5}] rho=0.3 correlated p=0.4781 (fair $0.4781) vs naive product p=0.43874592 — correlated price printed, never withheld.

## Sharp moves (>= $0.10) & possible news links

- No >=$0.10 moves detected in collected candlestick windows this run (see TIME_PRICE report).

## Luck z-scores (refuse to lean on teams outside noise band)

### NBA
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| BOS | 3 | 2 | 2.09 | -0.12 | False |
| CLE | 1 | 0 | 0.14 | -0.4 | False |
| DEN | 1 | 0 | 0.24 | -0.57 | False |
| GS | 1 | 0 | 0.29 | -0.64 | False |
| HOU | 1 | 0 | 0.28 | -0.63 | False |
| MIN | 1 | 1 | 0.76 | 0.57 | False |
| NO | 1 | 0 | 0.08 | -0.3 | False |
| NY | 5 | 2 | 1.99 | 0.01 | False |
| PHX | 1 | 1 | 0.71 | 0.64 | False |
| SA | 4 | 3 | 2.5 | 0.53 | False |
| TOR | 1 | 1 | 0.92 | 0.3 | False |
### NFL
| Team | n | W | ExpW | luck z | |z|>2? |
|---|---|---|---|---|---|
| ARI | 1 | 0 | 0.02 | -0.15 | False |
| ATL | 1 | 0 | 0.13 | -0.39 | False |
| BAL | 1 | 1 | 0.64 | 0.75 | False |
| BUF | 1 | 1 | 0.56 | 0.88 | False |
| CAR | 1 | 1 | 0.73 | 0.61 | False |
| CHI | 3 | 1 | 1.28 | -0.33 | False |
| CIN | 1 | 1 | 0.88 | 0.36 | False |
| CLE | 1 | 0 | 0.36 | -0.75 | False |
| DAL | 2 | 1 | 0.94 | 0.08 | False |
| DEN | 1 | 0 | 0.44 | -0.88 | False |
| DET | 1 | 1 | 0.74 | 0.59 | False |
| GB | 4 | 2 | 2.22 | -0.22 | False |
| HOU | 1 | 1 | 0.56 | 0.88 | False |
| IND | 1 | 0 | 0.12 | -0.36 | False |
| JAX | 1 | 1 | 0.56 | 0.89 | False |
| KC | 1 | 1 | 0.83 | 0.45 | False |
| LAC | 1 | 1 | 0.51 | 0.99 | False |
| LAR | 1 | 0 | 0.26 | -0.59 | False |
| LV | 1 | 1 | 0.72 | 0.63 | False |
| MIA | 1 | 0 | 0.49 | -0.99 | False |
| MIN | 1 | 0 | 0.35 | -0.74 | False |
| NE | 1 | 0 | 0.0 | -0.06 | False |
| NO | 1 | 1 | 0.98 | 0.15 | False |
| NYG | 1 | 0 | 0.26 | -0.59 | False |
| NYJ | 1 | 1 | 1.0 | 0.06 | False |
| PHI | 1 | 0 | 0.44 | -0.88 | False |
| PIT | 1 | 0 | 0.27 | -0.61 | False |
| SEA | 1 | 1 | 0.74 | 0.59 | False |
| SF | 1 | 0 | 0.17 | -0.45 | False |
| TB | 1 | 1 | 0.87 | 0.39 | False |
| TEN | 1 | 0 | 0.28 | -0.63 | False |
| WSH | 1 | 1 | 0.65 | 0.74 | False |

## Lessons learned & strategy testing

- Gates that most often block: see failed-gate counts in candidates above; G03/G09 block early runs by design (fixture data / no settled history) — that is the system working, not failing.
- Out-of-sample discipline: thresholds may only change via a NEW pre-registration version (hash-freeze), never mid-sample tweaks.
- Weather markets get special attention in WEATHER_MARKET_RESEARCH (forecast vs actual vs revision).

## Collection log (provenance + failures — work continued past each failure)

- results history file (0 rows): ok=True at 2026-12-29T07:05:09.944945+00:00 /home/runner/work/SaveHumanity/SaveHumanity/data/sh8b3f2a9c_edecd174_results_history.jsonl
- ESPN NBA scoreboard: ok=True at 2026-12-29T07:05:09.944958+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard
- ESPN NFL scoreboard: ok=True at 2026-12-29T07:05:10.155873+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard
- ESPN NCAAF scoreboard: ok=True at 2026-12-29T07:05:10.242745+00:00 https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard
- ESPN NCAAM scoreboard: ok=True at 2026-12-29T07:05:10.344064+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard
- ESPN NCAAW scoreboard: ok=True at 2026-12-29T07:05:10.414878+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/womens-college-basketball/scoreboard
- Kalshi poll KXAAPL: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXAAPL&status=open
- Kalshi poll KXBTC: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXBTC&status=open
- Kalshi poll KXCBB: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCBB&status=open
- Kalshi poll KXCFB: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCFB&status=open
- Kalshi poll KXCONGRESS: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXCONGRESS&status=open
- Kalshi poll KXDOGE15M: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXDOGE15M&status=open
- Kalshi poll KXENT: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXENT&status=open
- Kalshi poll KXFED: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXFED&status=open
- Kalshi poll KXHIGH: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGH&status=open
- Kalshi poll KXHIGHNY: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXHIGHNY&status=open
- Kalshi poll KXINX: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXINX&status=open
- Kalshi poll KXMENTION: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXMENTION&status=open
- Kalshi poll KXNBA: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBA&status=open
- Kalshi poll KXNBAGAME: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNBAGAME&status=open
- Kalshi poll KXNCAA: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNCAA&status=open
- Kalshi poll KXNFL: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFL&status=open
- Kalshi poll KXNFLGAME: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXNFLGAME&status=open
- Kalshi poll KXPRES: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXPRES&status=open
- Kalshi poll KXRAIN: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXRAIN&status=open
- Kalshi poll KXWBB: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWBB&status=open
- Kalshi poll KXWTI: ok=True at 2026-12-29T07:05:10.521221+00:00 https://external-api-read.demo.kalshi.co/trade-api/v2/markets?series_ticker=KXWTI&status=open
- NBA injury PDFs: ok=False at 2026-12-29T07:05:19.035485+00:00 https://official.nba.com/nba-injury-report/ HTTPError: HTTP Error 403: Forbidden
- NBA stats traditional page: ok=False at 2026-12-29T07:05:19.187595+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Base TimeoutError: The read operation timed out
- NBA stats opponent page: ok=False at 2026-12-29T07:05:34.280137+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Opponent TimeoutError: The read operation timed out
- NBA stats advanced page: ok=False at 2026-12-29T07:05:49.317474+00:00 https://stats.nba.com/stats/leagueteamstats?LeagueID=00&Season=2026-27&SeasonType=Regular%20Season&PerMode=Totals&MeasureType=Advanced TimeoutError: The read operation timed out
- NWS forecast Chicago: ok=True at 2026-12-29T07:06:04.642935+00:00 https://api.weather.gov/gridpoints/LOT/76,73/forecast None
- ESPN NBA standings: ok=False at 2026-12-29T07:06:04.934103+00:00 https://site.api.espn.com/apis/site/v2/sports/basketball/nba/standings HTTPError: HTTP Error 404: Not Found
- ESPN NFL standings: ok=False at 2026-12-29T07:06:05.033298+00:00 https://site.api.espn.com/apis/site/v2/sports/football/nfl/standings HTTPError: HTTP Error 404: Not Found
- NWS forecast New York: ok=True at 2026-12-29T07:06:05.292809+00:00 https://api.weather.gov/gridpoints/OKX/33,42/forecast None
- NWS obs KNYC New York: ok=True at 2026-12-29T07:06:05.547095+00:00 https://api.weather.gov/stations/KNYC/observations/latest
- NWS forecast Chicago: ok=True at 2026-12-29T07:06:05.805521+00:00 https://api.weather.gov/gridpoints/LOT/76,73/forecast None
- NWS obs KORD Chicago: ok=True at 2026-12-29T07:06:05.856399+00:00 https://api.weather.gov/stations/KORD/observations/latest
- NWS forecast Los Angeles: ok=True at 2026-12-29T07:06:06.229325+00:00 https://api.weather.gov/gridpoints/LOX/155,45/forecast None
- NWS obs KLAX Los Angeles: ok=True at 2026-12-29T07:06:06.499004+00:00 https://api.weather.gov/stations/KLAX/observations/latest
- NWS forecast Denver: ok=True at 2026-12-29T07:06:06.914860+00:00 https://api.weather.gov/gridpoints/BOU/63,62/forecast None
- NWS obs KDEN Denver: ok=True at 2026-12-29T07:06:07.180612+00:00 https://api.weather.gov/stations/KDEN/observations/latest
- NWS forecast Miami: ok=True at 2026-12-29T07:06:07.612385+00:00 https://api.weather.gov/gridpoints/MFL/110,50/forecast None
- NWS obs KMIA Miami: ok=True at 2026-12-29T07:06:07.941604+00:00 https://api.weather.gov/stations/KMIA/observations/latest
- NWS forecast Dallas: ok=True at 2026-12-29T07:06:08.301915+00:00 https://api.weather.gov/gridpoints/FWD/89,104/forecast None
- NWS obs KDFW Dallas: ok=True at 2026-12-29T07:06:08.604293+00:00 https://api.weather.gov/stations/KDFW/observations/latest
- NWS forecast Houston: ok=True at 2026-12-29T07:06:08.976880+00:00 https://api.weather.gov/gridpoints/HGX/63,95/forecast None
- NWS obs KIAH Houston: ok=True at 2026-12-29T07:06:09.228335+00:00 https://api.weather.gov/stations/KIAH/observations/latest
- NWS forecast San Francisco: ok=True at 2026-12-29T07:06:09.652730+00:00 https://api.weather.gov/gridpoints/MTR/85,105/forecast None
- NWS obs KSFO San Francisco: ok=True at 2026-12-29T07:06:09.888805+00:00 https://api.weather.gov/stations/KSFO/observations/latest
