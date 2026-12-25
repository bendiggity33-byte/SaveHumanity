# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

- Generated: `2026-12-25T23:33:04Z`
- Provenance: `{"enrichment": {"historical_finals": 2, "injury_rows": 113, "markets_seen": 92, "mode": "espn_fallback", "note": "ESPN unofficial (stats.nba.com unreachable from runners). Demo execution stays blocked by G04; projections/paper only.", "prop_diag": {"attached": 567, "markets_seen": 889, "parsed": 868, "series_counts": {"KXNBA3PT": 183, "KXNBAAST": 140, "KXNBABLK": 28, "KXNBAPRA": 122, "KXNBAPTS": 165, "KXNBAREB": 177, "KXNBASTL": 74}, "unmatched": 301}, "slate_meta": {"games_built": 10, "note": "schedule_dates left empty in live slate (rest computed downstream only when schedule history supplied); player props require per-market parsing and are added only via matched Kalshi prop markets (not invented).", "skipped": [{"game": "POR@WSH", "reason": "no Kalshi demo market matched both teams"}]}, "teams_rated": 30, "weather_diag": {"built": 28, "forecasts_ok": 7, "markets_seen": 84}, "weather_markets": 28}, "http_status": 200, "retrieved_at": "2026-12-25T23:33:04Z", "sha256": "53175579406787b7a4ea19788457417edc34bdb72354439018178837bef7bc52", "source_class": "UNOFFICIAL_FLAGGED_ESPN", "source_url": "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings"}`
- Ledger: `{"entries": 171, "message": "chain intact: 171 entries", "valid": true}`
- Mode note: trades are labelled PAPER / DEMO_API / MOCK in every row. Paper fills assume the quoted price; they are not evidence of executable edge.

## 1. Executive summary
- Decisions recorded: 116 (0 placed, 116 rejected/considered).
- Settled trades: 0; total realised PnL (gross of fees): $0.00.

## 2. Strategy scorecard (self-improvement input)
_No rows._

### Suggestions generated this cycle (see docs/SUGGESTIONS_AND_CHANGES.md)
- **SUG-2026-12-25-NONE** [NO_CHANGE] ALL: No thresholds crossed this cycle. Expected: Keep collecting settlements. Test: Next cycle after new settlements arrive.

## 3. Ranking — best performing event types
_No rows._

## 4. Ranking — best placed trades (settled)
_No rows._

## 5. Every trade & opportunity — reasoning (entries, exits, rejections)
### Decision #1 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.4 | Edge: 0.325 | EV/contract: 0.325
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.40; edge +0.325. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.2% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.17 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.325034 | 0.04 | edge +0.325 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #2 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 260739.21} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=260739.21 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #3 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.42 | Edge: 0.1238 | EV/contract: 0.1238
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.42; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.4% -> half-Kelly x confidence x0.7 (HIGH) = 7.47 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123846 | 0.04 | edge +0.124 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #4 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #5 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #6 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.42 | Edge: 0.2036 | EV/contract: 0.2036
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.42; edge +0.204. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 35.1% -> half-Kelly x confidence x0.7 (HIGH) = 12.29 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.203612 | 0.04 | edge +0.204 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #7 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.040000000000000036, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.040000000000000036 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #8 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #9 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #10 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #11 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.4 | Edge: 0.325 | EV/contract: 0.325
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.40; edge +0.325. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.2% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.17 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.325034 | 0.04 | edge +0.325 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #12 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 261381.04} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=261381.04 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #13 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.42 | Edge: 0.1238 | EV/contract: 0.1238
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.42; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.4% -> half-Kelly x confidence x0.7 (HIGH) = 7.47 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123846 | 0.04 | edge +0.124 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #14 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #15 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #16 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.43 | Edge: 0.1936 | EV/contract: 0.1936
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.43; edge +0.194. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x0.7 (HIGH) = 11.89 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193612 | 0.04 | edge +0.194 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #17 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.040000000000000036, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.040000000000000036 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #18 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #19 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #20 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #21 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #22 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.6306 | Market price (USD): 0.1 | Edge: 0.5306 | EV/contract: 0.5306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.631; market $0.10; edge +0.531. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 59.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.61 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.530559 | 0.06 | edge +0.531 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #23 — KXHIGHNY-26DEC25-T58 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T58`
- Selection: YES above 58.0F (KXHIGHNY) | Model prob: 0.0 | Market price (USD): 0.0 | Edge: 0.0 | EV/contract: 0.0
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 58.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 7e-06 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #24 — KXHIGHNY-26DEC25-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #25 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #26 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #27 — KXHIGHCHI-26DEC25-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #28 — KXHIGHCHI-26DEC25-T35 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T35`
- Selection: YES above 35.0F (KXHIGHCHI) | Model prob: 0.9987 | Market price (USD): 0.23 | Edge: 0.7687 | EV/contract: 0.7687
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 35.0F (sd 3.0F) -> P(YES)=0.999; market $0.23; edge +0.769. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.97 raw units -> capped/rounded 3.00 units = 130 contracts at $0.23
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.76865 | 0.06 | edge +0.769 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #29 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.01 | Edge: 0.0378 | EV/contract: 0.0378
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.01; edge +0.038. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.69 raw units -> capped/rounded 0.50 units = 500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.03779 | 0.06 | edge +0.038 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #30 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #31 — KXHIGHLAX-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #32 — KXHIGHLAX-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.6 | Edge: 0.1475 | EV/contract: 0.1475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.60; edge +0.148. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 36.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 6.64 raw units -> capped/rounded 3.00 units = 50 contracts at $0.60
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147507 | 0.06 | edge +0.148 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #33 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #34 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #35 — KXHIGHAUS-26DEC25-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #36 — KXHIGHAUS-26DEC25-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.01 | Edge: 0.99 | EV/contract: 0.99
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.01; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 100.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 18.00 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.989998 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #37 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.3694 | Market price (USD): 0.0 | Edge: 0.3694 | EV/contract: 0.3694
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.369; market $0.00; edge +0.369. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.369441 | 0.06 | edge +0.369 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #38 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.9772 | Market price (USD): 0.39 | Edge: 0.5872 | EV/contract: 0.5872
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.977; market $0.39; edge +0.587. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 96.3% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.33 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.58725 | 0.06 | edge +0.587 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #39 — KXHIGHDEN-26DEC25-T57 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T57`
- Selection: YES above 57.0F (KXHIGHDEN) | Model prob: 0.0098 | Market price (USD): 0.0 | Edge: 0.0098 | EV/contract: 0.0098
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 57.0F (sd 3.0F) -> P(YES)=0.010; market $0.00; edge +0.010. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.009815 | 0.06 | edge +0.010 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #40 — KXHIGHDEN-26DEC25-T50 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T50`
- Selection: YES above 50.0F (KXHIGHDEN) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 50.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #41 — KXHIGHPHIL-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHPHIL) | Model prob: 0.0478 | Market price (USD): 0.02 | Edge: 0.0278 | EV/contract: 0.0278
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.048; market $0.02; edge +0.028. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 2.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.51 raw units -> capped/rounded 0.50 units = 250 contracts at $0.02
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02779 | 0.06 | edge +0.028 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #42 — KXHIGHPHIL-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHPHIL) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #43 — KXHIGHPHIL-26DEC25-T52 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T52`
- Selection: YES above 52.0F (KXHIGHPHIL) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 52.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #44 — KXHIGHPHIL-26DEC25-T45 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T45`
- Selection: YES above 45.0F (KXHIGHPHIL) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 45.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #45 — KXHIGHMIA-26DEC26-T80 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T80`
- Selection: YES above 80.0F (KXHIGHMIA) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 80.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #46 — KXHIGHMIA-26DEC26-T73 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T73`
- Selection: YES above 73.0F (KXHIGHMIA) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 73.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #47 — KXHIGHMIA-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHMIA) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #48 — KXHIGHMIA-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHMIA) | Model prob: 0.9902 | Market price (USD): 0.01 | Edge: 0.9802 | EV/contract: 0.9802
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.990; market $0.01; edge +0.980. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.82 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.980185 | 0.06 | edge +0.980 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #49 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.4 | Edge: 0.325 | EV/contract: 0.325
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.40; edge +0.325. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.2% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.17 raw units -> capped/rounded 3.00 units = 75 contracts at $0.40 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.325034 | 0.04 | edge +0.325 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.02999999999999997, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.02999999999999997 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #50 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 261691.95} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=261691.95 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #51 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.42 | Edge: 0.1238 | EV/contract: 0.1238
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.42; edge +0.124. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 21.4% -> half-Kelly x confidence x0.7 (HIGH) = 7.47 raw units -> capped/rounded 3.00 units = 71 contracts at $0.42 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.123846 | 0.04 | edge +0.124 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.020000000000000018, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #52 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #53 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #54 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.43 | Edge: 0.1936 | EV/contract: 0.1936
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.43; edge +0.194. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x0.7 (HIGH) = 11.89 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193612 | 0.04 | edge +0.194 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #55 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.35 | Edge: 0.2658 | EV/contract: 0.2658
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.35; edge +0.266. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 40.9% -> half-Kelly x confidence x0.7 (HIGH) = 14.31 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.265766 | 0.04 | edge +0.266 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.040000000000000036, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.040000000000000036 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #56 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #57 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #58 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #59 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #60 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.6306 | Market price (USD): 0.1 | Edge: 0.5306 | EV/contract: 0.5306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.631; market $0.10; edge +0.531. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 59.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.61 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.530559 | 0.06 | edge +0.531 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #61 — KXHIGHNY-26DEC25-T58 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T58`
- Selection: YES above 58.0F (KXHIGHNY) | Model prob: 0.0 | Market price (USD): 0.0 | Edge: 0.0 | EV/contract: 0.0
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 58.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 7e-06 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #62 — KXHIGHNY-26DEC25-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #63 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #64 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #65 — KXHIGHCHI-26DEC25-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #66 — KXHIGHCHI-26DEC25-T35 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T35`
- Selection: YES above 35.0F (KXHIGHCHI) | Model prob: 0.9987 | Market price (USD): 0.23 | Edge: 0.7687 | EV/contract: 0.7687
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 35.0F (sd 3.0F) -> P(YES)=0.999; market $0.23; edge +0.769. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.97 raw units -> capped/rounded 3.00 units = 130 contracts at $0.23
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.76865 | 0.06 | edge +0.769 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #67 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.01 | Edge: 0.0378 | EV/contract: 0.0378
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.01; edge +0.038. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.69 raw units -> capped/rounded 0.50 units = 500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.03779 | 0.06 | edge +0.038 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #68 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #69 — KXHIGHLAX-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #70 — KXHIGHLAX-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.6 | Edge: 0.1475 | EV/contract: 0.1475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.60; edge +0.148. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 36.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 6.64 raw units -> capped/rounded 3.00 units = 50 contracts at $0.60
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147507 | 0.06 | edge +0.148 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #71 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #72 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #73 — KXHIGHAUS-26DEC25-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #74 — KXHIGHAUS-26DEC25-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.01 | Edge: 0.99 | EV/contract: 0.99
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.01; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 100.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 18.00 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.989998 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #75 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.3694 | Market price (USD): 0.0 | Edge: 0.3694 | EV/contract: 0.3694
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.369; market $0.00; edge +0.369. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.369441 | 0.06 | edge +0.369 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #76 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.9772 | Market price (USD): 0.48 | Edge: 0.4972 | EV/contract: 0.4972
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.977; market $0.48; edge +0.497. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 95.6% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.21 raw units -> capped/rounded 3.00 units = 62 contracts at $0.48
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.49725 | 0.06 | edge +0.497 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #77 — KXHIGHDEN-26DEC25-T57 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T57`
- Selection: YES above 57.0F (KXHIGHDEN) | Model prob: 0.0098 | Market price (USD): 0.0 | Edge: 0.0098 | EV/contract: 0.0098
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 57.0F (sd 3.0F) -> P(YES)=0.010; market $0.00; edge +0.010. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.009815 | 0.06 | edge +0.010 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #78 — KXHIGHDEN-26DEC25-T50 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T50`
- Selection: YES above 50.0F (KXHIGHDEN) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 50.0F vs strike 50.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #79 — NBA|2026-12-25|PHI@LAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC27MEMLAL-MEM`
- Selection: Los Angeles Lakers (YES) | Model prob: 0.725 | Market price (USD): 0.39 | Edge: 0.335 | EV/contract: 0.335
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.762 B=0.688 disagreement=0.074 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.659; market-anchored blended=0.725; side price $0.39; edge +0.335. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 54.9% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 15.38 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.335034 | 0.04 | edge +0.335 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.074293 | 0.12 | estimator disagreement 0.074 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.03999999999999998, 'volume': 321.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.03999999999999998 volume=321.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #80 — NBA|2026-12-26|OKC@MIN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC25OKCMIN-OKC`
- Selection: Minnesota Timberwolves (YES) | Model prob: 0.6812 | Market price (USD): 0.38 | Edge: 0.3012 | EV/contract: 0.3012
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.711 B=0.652 disagreement=0.059 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.640; market-anchored blended=0.681; side price $0.38; edge +0.301. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 48.6% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.60 raw units -> capped/rounded 3.00 units = 78 contracts at $0.38 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.301247 | 0.04 | edge +0.301 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.058992 | 0.12 | estimator disagreement 0.059 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 266383.37} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=266383.37 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #81 — NBA|2026-12-26|DEN@GS [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28GSWPHX-GSW`
- Selection: Golden State Warriors (YES) | Model prob: 0.5438 | Market price (USD): 0.43 | Edge: 0.1138 | EV/contract: 0.1138
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.531 B=0.557 disagreement=0.026 (HIGH_AGREEMENT); MonteCarlo home WP=0.561; market-anchored blended=0.544; side price $0.43; edge +0.114. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 20.0% -> half-Kelly x confidence x0.7 (HIGH) = 6.99 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.113846 | 0.04 | edge +0.114 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.025696 | 0.12 | estimator disagreement 0.026 vs max 0.120 |
| G03_SAMPLE | PASS | 28 | 15 | sample 28 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 27.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=27.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #82 — NBA|2026-12-26|CHA@ATL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26CHAATL-CHA`
- Selection: Atlanta Hawks (YES) | Model prob: 0.7172 | Market price (USD): 0.36 | Edge: 0.3572 | EV/contract: 0.3572
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.758 B=0.676 disagreement=0.082 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.665; market-anchored blended=0.717; side price $0.36; edge +0.357. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 55.8% -> half-Kelly x confidence x0.42 (MEDIUM) = 11.72 raw units -> capped/rounded 3.00 units = 83 contracts at $0.36 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357193 | 0.04 | edge +0.357 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.08215 | 0.12 | estimator disagreement 0.082 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.020000000000000018, 'volume': 428.25} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.020000000000000018 volume=428.25 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #83 — NBA|2026-12-26|IND@UTAH [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26INDUTA-UTA`
- Selection: Indiana Pacers (NO) | Model prob: 0.5723 | Market price (USD): 0.54 | Edge: 0.0323 | EV/contract: 0.0323
- Gates: 5/10 passed (0.5); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.377 B=0.479 disagreement=0.102 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.487; market-anchored blended=0.428; side price $0.54; edge +0.032. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 7.0% -> half-Kelly x confidence x0.42 (MEDIUM) = 1.47 raw units -> capped/rounded 1.25 units = 23 contracts at $0.54 Gate verdict: 5/10 gates passed (50%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.032267 | 0.04 | edge +0.032 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.102001 | 0.12 | estimator disagreement 0.102 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.009999999999999953, 'volume': 46.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.009999999999999953 volume=46.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #84 — NBA|2026-12-26|NO@BKN [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26NOPBKN-NOP`
- Selection: Brooklyn Nets (YES) | Model prob: 0.6236 | Market price (USD): 0.43 | Edge: 0.1936 | EV/contract: 0.1936
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.637 B=0.610 disagreement=0.027 (HIGH_AGREEMENT); MonteCarlo home WP=0.602; market-anchored blended=0.624; side price $0.43; edge +0.194. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 34.0% -> half-Kelly x confidence x0.7 (HIGH) = 11.89 raw units -> capped/rounded 3.00 units = 69 contracts at $0.43 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.193612 | 0.04 | edge +0.194 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.02727 | 0.12 | estimator disagreement 0.027 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | FAIL | {'spread': 0.010000000000000009, 'volume': 24.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=24.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #85 — NBA|2026-12-27|TOR@ORL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC28NOPTOR-NOP`
- Selection: Orlando Magic (YES) | Model prob: 0.6158 | Market price (USD): 0.34 | Edge: 0.2758 | EV/contract: 0.2758
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.624 B=0.608 disagreement=0.016 (HIGH_AGREEMENT); MonteCarlo home WP=0.594; market-anchored blended=0.616; side price $0.34; edge +0.276. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 41.8% -> half-Kelly x confidence x0.7 (HIGH) = 14.62 raw units -> capped/rounded 3.00 units = 88 contracts at $0.34 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.275766 | 0.04 | edge +0.276 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.015565 | 0.12 | estimator disagreement 0.016 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.03999999999999998, 'volume': 75.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.03999999999999998 volume=75.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #86 — NBA|2026-12-27|DET@CHI [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26DETCHI-DET`
- Selection: Detroit Pistons (NO) | Model prob: 0.5479 | Market price (USD): 0.44 | Edge: 0.1079 | EV/contract: 0.1079
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.408 B=0.496 disagreement=0.088 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.491; market-anchored blended=0.452; side price $0.44; edge +0.108. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 19.3% -> half-Kelly x confidence x0.42 (MEDIUM) = 4.05 raw units -> capped/rounded 3.00 units = 68 contracts at $0.44 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.107904 | 0.04 | edge +0.108 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.088114 | 0.12 | estimator disagreement 0.088 vs max 0.120 |
| G03_SAMPLE | PASS | 30 | 15 | sample 30 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.019999999999999907, 'volume': 58.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.019999999999999907 volume=58.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #87 — NBA|2026-12-27|PHX@DAL [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26PHXDAL-PHX`
- Selection: Dallas Mavericks (YES) | Model prob: 0.6689 | Market price (USD): 0.35 | Edge: 0.3189 | EV/contract: 0.3189
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.694 B=0.644 disagreement=0.050 (MEDIUM_AGREEMENT); MonteCarlo home WP=0.632; market-anchored blended=0.669; side price $0.35; edge +0.319. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 49.1% -> half-Kelly x confidence x0.56 (MEDIUM_HIGH) = 13.74 raw units -> capped/rounded 3.00 units = 85 contracts at $0.35 Gate verdict: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.318873 | 0.04 | edge +0.319 vs floor +0.040 |
| G02_AGREEMENT | PASS | 0.050385 | 0.12 | estimator disagreement 0.050 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 238.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=238.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #88 — NBA|2026-12-27|MEM@LAC [CONSIDERED_NO_TRADE]
- Strategy `STRAT-FULLGAME-SIM` | League/category: NBA/sports | Ticker: `KXNBAGAME-26DEC26MEMLAC-MEM`
- Selection: Memphis Grizzlies (NO) | Model prob: 0.7098 | Market price (USD): 0.27 | Edge: 0.4398 | EV/contract: 0.4398
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Estimators: A=0.198 B=0.382 disagreement=0.184 (LOW_AGREEMENT_CONTESTED); MonteCarlo home WP=0.407; market-anchored blended=0.290; side price $0.27; edge +0.440. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 60.2% -> half-Kelly x confidence x0.245 (LOW) = 7.38 raw units -> capped/rounded 3.00 units = 111 contracts at $0.27 Gate verdict: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. Home edge 2.8 pts PINNED to measured home-win rate 0.5 (n=2). NOT PLACED: G04_FRESHNESS/provenance not PASS
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.439795 | 0.04 | edge +0.440 vs floor +0.040 |
| G02_AGREEMENT | FAIL | 0.183643 | 0.12 | estimator disagreement 0.184 vs max 0.120 |
| G03_SAMPLE | PASS | 29 | 15 | sample 29 vs floor 15 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.010000000000000009, 'volume': 152.0} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.010000000000000009 volume=152.0 |
| G06_INJURY | PASS | 0.0 | 0.35 | injury uncertainty 0.00 vs max 0.35 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 2.0 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 2.5 | unadjusted rest/travel disadvantage +0.00 pts vs max 2.50 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #89 — KXHIGHNY-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #90 — KXHIGHNY-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHNY) | Model prob: 0.6306 | Market price (USD): 0.1 | Edge: 0.5306 | EV/contract: 0.5306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.631; market $0.10; edge +0.531. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 59.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.61 raw units -> capped/rounded 3.00 units = 300 contracts at $0.10
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.530559 | 0.06 | edge +0.531 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #91 — KXHIGHNY-26DEC25-T58 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T58`
- Selection: YES above 58.0F (KXHIGHNY) | Model prob: 0.0 | Market price (USD): 0.0 | Edge: 0.0 | EV/contract: 0.0
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 58.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 7e-06 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #92 — KXHIGHNY-26DEC25-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHNY-26DEC25-T51`
- Selection: YES above 51.0F (KXHIGHNY) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 45.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #93 — KXHIGHCHI-26DEC26-T48 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T48`
- Selection: YES above 48.0F (KXHIGHCHI) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 48.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #94 — KXHIGHCHI-26DEC26-T41 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC26-T41`
- Selection: YES above 41.0F (KXHIGHCHI) | Model prob: 0.8413 | Market price (USD): 0.0 | Edge: 0.8413 | EV/contract: 0.8413
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 41.0F (sd 3.0F) -> P(YES)=0.841; market $0.00; edge +0.841. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.841345 | 0.06 | edge +0.841 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #95 — KXHIGHCHI-26DEC25-T42 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T42`
- Selection: YES above 42.0F (KXHIGHCHI) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 42.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #96 — KXHIGHCHI-26DEC25-T35 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHCHI-26DEC25-T35`
- Selection: YES above 35.0F (KXHIGHCHI) | Model prob: 0.9987 | Market price (USD): 0.23 | Edge: 0.7687 | EV/contract: 0.7687
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 44.0F vs strike 35.0F (sd 3.0F) -> P(YES)=0.999; market $0.23; edge +0.769. Station/source must be confirmed in live market rules (Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.97 raw units -> capped/rounded 3.00 units = 130 contracts at $0.23
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.76865 | 0.06 | edge +0.769 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #97 — KXHIGHLAX-26DEC26-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.01 | Edge: 0.0378 | EV/contract: 0.0378
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.01; edge +0.038. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 3.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.69 raw units -> capped/rounded 0.50 units = 500 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.03779 | 0.06 | edge +0.038 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #98 — KXHIGHLAX-26DEC26-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC26-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #99 — KXHIGHLAX-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHLAX) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #100 — KXHIGHLAX-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHLAX-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHLAX) | Model prob: 0.7475 | Market price (USD): 0.6 | Edge: 0.1475 | EV/contract: 0.1475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 69.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.748; market $0.60; edge +0.148. Station/source must be confirmed in live market rules (Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 36.9% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 6.64 raw units -> capped/rounded 3.00 units = 50 contracts at $0.60
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.147507 | 0.06 | edge +0.148 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #101 — KXHIGHAUS-26DEC26-T78 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T78`
- Selection: YES above 78.0F (KXHIGHAUS) | Model prob: 0.1587 | Market price (USD): 0.0 | Edge: 0.1587 | EV/contract: 0.1587
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 78.0F (sd 3.0F) -> P(YES)=0.159; market $0.00; edge +0.159. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.158655 | 0.06 | edge +0.159 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #102 — KXHIGHAUS-26DEC26-T71 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC26-T71`
- Selection: YES above 71.0F (KXHIGHAUS) | Model prob: 0.9088 | Market price (USD): 0.0 | Edge: 0.9088 | EV/contract: 0.9088
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 71.0F (sd 3.0F) -> P(YES)=0.909; market $0.00; edge +0.909. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.908789 | 0.06 | edge +0.909 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #103 — KXHIGHAUS-26DEC25-T68 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T68`
- Selection: YES above 68.0F (KXHIGHAUS) | Model prob: 0.9902 | Market price (USD): 0.0 | Edge: 0.9902 | EV/contract: 0.9902
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 68.0F (sd 3.0F) -> P(YES)=0.990; market $0.00; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.990185 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #104 — KXHIGHAUS-26DEC25-T61 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHAUS-26DEC25-T61`
- Selection: YES above 61.0F (KXHIGHAUS) | Model prob: 1.0 | Market price (USD): 0.01 | Edge: 0.99 | EV/contract: 0.99
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 75.0F vs strike 61.0F (sd 3.0F) -> P(YES)=1.000; market $0.01; edge +0.990. Station/source must be confirmed in live market rules (Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 100.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 18.00 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.989998 | 0.06 | edge +0.990 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #105 — KXHIGHDEN-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHDEN) | Model prob: 0.0478 | Market price (USD): 0.0 | Edge: 0.0478 | EV/contract: 0.0478
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.048; market $0.00; edge +0.048. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.04779 | 0.06 | edge +0.048 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #106 — KXHIGHDEN-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHDEN) | Model prob: 0.7475 | Market price (USD): 0.39 | Edge: 0.3575 | EV/contract: 0.3575
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.748; market $0.39; edge +0.358. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 58.6% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 10.55 raw units -> capped/rounded 3.00 units = 76 contracts at $0.39
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.357507 | 0.06 | edge +0.358 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #107 — KXHIGHDEN-26DEC25-T57 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T57`
- Selection: YES above 57.0F (KXHIGHDEN) | Model prob: 0.0001 | Market price (USD): 0.0 | Edge: 0.0001 | EV/contract: 0.0001
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 57.0F (sd 3.0F) -> P(YES)=0.000; market $0.00; edge +0.000. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.000123 | 0.06 | edge +0.000 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #108 — KXHIGHDEN-26DEC25-T50 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHDEN-26DEC25-T50`
- Selection: YES above 50.0F (KXHIGHDEN) | Model prob: 0.0912 | Market price (USD): 0.0 | Edge: 0.0912 | EV/contract: 0.0912
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 50.0F (sd 3.0F) -> P(YES)=0.091; market $0.00; edge +0.091. Station/source must be confirmed in live market rules (Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.091211 | 0.06 | edge +0.091 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #109 — KXHIGHPHIL-26DEC26-T51 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T51`
- Selection: YES above 51.0F (KXHIGHPHIL) | Model prob: 0.0478 | Market price (USD): 0.02 | Edge: 0.0278 | EV/contract: 0.0278
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 51.0F (sd 3.0F) -> P(YES)=0.048; market $0.02; edge +0.028. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 2.8% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 0.51 raw units -> capped/rounded 0.50 units = 250 contracts at $0.02
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02779 | 0.06 | edge +0.028 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #110 — KXHIGHPHIL-26DEC26-T44 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC26-T44`
- Selection: YES above 44.0F (KXHIGHPHIL) | Model prob: 0.7475 | Market price (USD): 0.0 | Edge: 0.7475 | EV/contract: 0.7475
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 44.0F (sd 3.0F) -> P(YES)=0.748; market $0.00; edge +0.748. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.747507 | 0.06 | edge +0.748 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #111 — KXHIGHPHIL-26DEC25-T52 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T52`
- Selection: YES above 52.0F (KXHIGHPHIL) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 52.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #112 — KXHIGHPHIL-26DEC25-T45 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHPHIL-26DEC25-T45`
- Selection: YES above 45.0F (KXHIGHPHIL) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 46.0F vs strike 45.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #113 — KXHIGHMIA-26DEC26-T80 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T80`
- Selection: YES above 80.0F (KXHIGHMIA) | Model prob: 0.0228 | Market price (USD): 0.0 | Edge: 0.0228 | EV/contract: 0.0228
- Gates: 6/10 passed (0.6); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 80.0F (sd 3.0F) -> P(YES)=0.023; market $0.00; edge +0.023. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 6/10: 6/10 gates passed (60%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | FAIL | 0.02275 | 0.06 | edge +0.023 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #114 — KXHIGHMIA-26DEC26-T73 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC26-T73`
- Selection: YES above 73.0F (KXHIGHMIA) | Model prob: 0.6306 | Market price (USD): 0.0 | Edge: 0.6306 | EV/contract: 0.6306
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 73.0F (sd 3.0F) -> P(YES)=0.631; market $0.00; edge +0.631. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.630559 | 0.06 | edge +0.631 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #115 — KXHIGHMIA-26DEC25-T74 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T74`
- Selection: YES above 74.0F (KXHIGHMIA) | Model prob: 0.5 | Market price (USD): 0.0 | Edge: 0.5 | EV/contract: 0.5
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 74.0F (sd 3.0F) -> P(YES)=0.500; market $0.00; edge +0.500. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. no positive edge / invalid inputs — zero size
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.5 | 0.06 | edge +0.500 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

### Decision #116 — KXHIGHMIA-26DEC25-T67 [REJECTED]
- Strategy `STRAT-WEATHER-REV` | League/category: None/weather | Ticker: `KXHIGHMIA-26DEC25-T67`
- Selection: YES above 67.0F (KXHIGHMIA) | Model prob: 0.9902 | Market price (USD): 0.01 | Edge: 0.9802 | EV/contract: 0.9802
- Gates: 7/10 passed (0.7); required >=75% with no hard fail. Hard failures: G04_FRESHNESS/provenance not PASS
- Sizing (1-unit system): 0.0 units, 0.0 contracts, unit $10.0
- Reasoning: Forecast high 74.0F vs strike 67.0F (sd 3.0F) -> P(YES)=0.990; market $0.01; edge +0.980. Station/source must be confirmed in live market rules (Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules). Gates 7/10: 7/10 gates passed (70%); required >=75% with no hard fail — NOT ALLOWED. 1-unit system: unit=$10.00 (1% of bankroll); full Kelly 99.0% -> half-Kelly x confidence x0.36 (MEDIUM_HIGH) = 17.82 raw units -> capped/rounded 3.00 units = 3000 contracts at $0.01
- Exit/settlement rule: settle only from the official/exchange-named source (see strategy pre-registration); exit before settlement only via a new gated decision recorded here.

| Gate | Status | Value | Threshold | Reasoning |
|---|---|---|---|---|
| G01_EDGE | PASS | 0.980185 | 0.06 | edge +0.980 vs floor +0.060 |
| G02_AGREEMENT | PASS | 0.08 | 0.15 | estimator disagreement 0.080 vs max 0.150 |
| G03_SAMPLE | PASS | 12 | 8 | sample 12 vs floor 8 |
| G04_FRESHNESS | FAIL | {'fresh': True, 'provenance_ok': False} | {'fresh': True, 'provenance_ok': True} | STALE or UNVERIFIED inputs — hard block |
| G05_LIQUIDITY | PASS | {'spread': 0.04, 'volume': 800} | {'max_spread': 0.06, 'min_volume': 50} | spread=0.04 volume=800 |
| G06_INJURY | PASS | 0.0 | 0.0 | injury uncertainty 0.00 vs max 0.00 (0=priced in) |
| G07_OOS_SKILL | UNKNOWN | None | strategy < market | no out-of-sample history yet (pre-first-bet); treated as UNKNOWN |
| G08_LUCK_BAND | UNKNOWN | None | |z| <= 99 | no luck z available |
| G09_REST_TRAVEL | PASS | 0.0 | 99 | unadjusted rest/travel disadvantage +0.00 pts vs max 99.00 |
| G10_RISK_STALE | PASS | {'exposure': 0.0} | within caps | exposure within cap and no unmodelled stale line |

## 6. Daily parlays (9-of-10 legs; measured-rho price vs naive product)
- _No qualifying 9-of-10 parlays this cycle._

## 7. Today's player props — every listed market (price USD + retrieval time)
- 567 Kalshi NBA prop listings matched to today's slate games, retrieved 2026-12-25T23:33:04Z. UNPRICED: per-player season/career stat inputs are not yet wired into the live slate (limitation L17), so no model probability is shown — prices below are the market's own YES price at retrieval.
| Game | Ticker | Player (jersey, team) | Stat | Line (YES if >=) | YES price USD |
|---|---|---|---|---|---|
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINADOSUNMU13-1 | ADOSUNMU (#13, MIN) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINADOSUNMU13-2 | ADOSUNMU (#13, MIN) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINADOSUNMU13-3 | ADOSUNMU (#13, MIN) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINADOSUNMU13-4 | ADOSUNMU (#13, MIN) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINADOSUNMU13-5 | ADOSUNMU (#13, MIN) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCBSTIRTZ14-1 | BSTIRTZ (#14, OKC) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCBSTIRTZ14-2 | BSTIRTZ (#14, OKC) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCBSTIRTZ14-3 | BSTIRTZ (#14, OKC) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCBSTIRTZ14-4 | BSTIRTZ (#14, OKC) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCBSTIRTZ14-5 | BSTIRTZ (#14, OKC) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-1 | IHARTENSTEIN (#55, OKC) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-2 | IHARTENSTEIN (#55, OKC) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-3 | IHARTENSTEIN (#55, OKC) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCIHARTENSTEIN55-4 | IHARTENSTEIN (#55, OKC) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJKUMINGA0-1 | JKUMINGA (#0, MIN) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJKUMINGA0-2 | JKUMINGA (#0, MIN) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJKUMINGA0-3 | JKUMINGA (#0, MIN) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJKUMINGA0-4 | JKUMINGA (#0, MIN) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJKUMINGA0-5 | JKUMINGA (#0, MIN) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCJMCCAIN3-1 | JMCCAIN (#3, OKC) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCJMCCAIN3-2 | JMCCAIN (#3, OKC) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCJMCCAIN3-3 | JMCCAIN (#3, OKC) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCJMCCAIN3-4 | JMCCAIN (#3, OKC) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCJMCCAIN3-5 | JMCCAIN (#3, OKC) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJMCDANIELS3-1 | JMCDANIELS (#3, MIN) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJMCDANIELS3-2 | JMCDANIELS (#3, MIN) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJMCDANIELS3-3 | JMCDANIELS (#3, MIN) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJMCDANIELS3-4 | JMCDANIELS (#3, MIN) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINJMCDANIELS3-5 | JMCDANIELS (#3, MIN) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINLBALL1-2 | LBALL (#1, MIN) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINLBALL1-3 | LBALL (#1, MIN) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINLBALL1-4 | LBALL (#1, MIN) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINLBALL1-5 | LBALL (#1, MIN) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINLBALL1-6 | LBALL (#1, MIN) | threes | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINLBALL1-7 | LBALL (#1, MIN) | threes | 7+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-1 | SGILGEOUSALEXANDER (#2, OKC) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-2 | SGILGEOUSALEXANDER (#2, OKC) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-3 | SGILGEOUSALEXANDER (#2, OKC) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-4 | SGILGEOUSALEXANDER (#2, OKC) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-5 | SGILGEOUSALEXANDER (#2, OKC) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINTLYLES41-1 | TLYLES (#41, MIN) | threes | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINTLYLES41-2 | TLYLES (#41, MIN) | threes | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINTLYLES41-3 | TLYLES (#41, MIN) | threes | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINTLYLES41-4 | TLYLES (#41, MIN) | threes | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBA3PT-26DEC25OKCMIN-MINTLYLES41-5 | TLYLES (#41, MIN) | threes | 5+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINADOSUNMU13-2 | ADOSUNMU (#13, MIN) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINADOSUNMU13-4 | ADOSUNMU (#13, MIN) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINADOSUNMU13-6 | ADOSUNMU (#13, MIN) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINADOSUNMU13-8 | ADOSUNMU (#13, MIN) | assists | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCAMARA15-2 | AMARA (#15, OKC) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCAMARA15-4 | AMARA (#15, OKC) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCAMARA15-6 | AMARA (#15, OKC) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCBSTIRTZ14-2 | BSTIRTZ (#14, OKC) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCBSTIRTZ14-4 | BSTIRTZ (#14, OKC) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCBSTIRTZ14-6 | BSTIRTZ (#14, OKC) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCIHARTENSTEIN55-2 | IHARTENSTEIN (#55, OKC) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCIHARTENSTEIN55-4 | IHARTENSTEIN (#55, OKC) | assists | 4+ | $0.51 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCIHARTENSTEIN55-6 | IHARTENSTEIN (#55, OKC) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCIHARTENSTEIN55-8 | IHARTENSTEIN (#55, OKC) | assists | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJKUMINGA0-2 | JKUMINGA (#0, MIN) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJKUMINGA0-4 | JKUMINGA (#0, MIN) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJKUMINGA0-6 | JKUMINGA (#0, MIN) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCJMCCAIN3-2 | JMCCAIN (#3, OKC) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCJMCCAIN3-4 | JMCCAIN (#3, OKC) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCJMCCAIN3-6 | JMCCAIN (#3, OKC) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJMCDANIELS3-2 | JMCDANIELS (#3, MIN) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJMCDANIELS3-4 | JMCDANIELS (#3, MIN) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJMCDANIELS3-6 | JMCDANIELS (#3, MIN) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINJMCDANIELS3-8 | JMCDANIELS (#3, MIN) | assists | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINLBALL1-4 | LBALL (#1, MIN) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINLBALL1-6 | LBALL (#1, MIN) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINLBALL1-8 | LBALL (#1, MIN) | assists | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINLBALL1-10 | LBALL (#1, MIN) | assists | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINLBALL1-12 | LBALL (#1, MIN) | assists | 12+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINRGOBERT27-2 | RGOBERT (#27, MIN) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINRGOBERT27-4 | RGOBERT (#27, MIN) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-MINRGOBERT27-6 | RGOBERT (#27, MIN) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-2 | SGILGEOUSALEXANDER (#2, OKC) | assists | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-4 | SGILGEOUSALEXANDER (#2, OKC) | assists | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-6 | SGILGEOUSALEXANDER (#2, OKC) | assists | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAAST-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-8 | SGILGEOUSALEXANDER (#2, OKC) | assists | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-OKCAMARA15-1 | AMARA (#15, OKC) | blocks | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-OKCAMARA15-2 | AMARA (#15, OKC) | blocks | 2+ | $0.50 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-OKCAMARA15-3 | AMARA (#15, OKC) | blocks | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-OKCIHARTENSTEIN55-1 | IHARTENSTEIN (#55, OKC) | blocks | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-OKCIHARTENSTEIN55-2 | IHARTENSTEIN (#55, OKC) | blocks | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-MINRGOBERT27-1 | RGOBERT (#27, MIN) | blocks | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-MINRGOBERT27-2 | RGOBERT (#27, MIN) | blocks | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBABLK-26DEC25OKCMIN-MINRGOBERT27-3 | RGOBERT (#27, MIN) | blocks | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINADOSUNMU13-20 | ADOSUNMU (#13, MIN) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINADOSUNMU13-25 | ADOSUNMU (#13, MIN) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINADOSUNMU13-30 | ADOSUNMU (#13, MIN) | points+rebounds+assists | 30+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINADOSUNMU13-35 | ADOSUNMU (#13, MIN) | points+rebounds+assists | 35+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCAMARA15-20 | AMARA (#15, OKC) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCAMARA15-25 | AMARA (#15, OKC) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCAMARA15-30 | AMARA (#15, OKC) | points+rebounds+assists | 30+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCBSTIRTZ14-10 | BSTIRTZ (#14, OKC) | points+rebounds+assists | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCBSTIRTZ14-15 | BSTIRTZ (#14, OKC) | points+rebounds+assists | 15+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCBSTIRTZ14-20 | BSTIRTZ (#14, OKC) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCIHARTENSTEIN55-20 | IHARTENSTEIN (#55, OKC) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCIHARTENSTEIN55-25 | IHARTENSTEIN (#55, OKC) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCIHARTENSTEIN55-30 | IHARTENSTEIN (#55, OKC) | points+rebounds+assists | 30+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINJKUMINGA0-20 | JKUMINGA (#0, MIN) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINJKUMINGA0-25 | JKUMINGA (#0, MIN) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINJKUMINGA0-30 | JKUMINGA (#0, MIN) | points+rebounds+assists | 30+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCJMCCAIN3-15 | JMCCAIN (#3, OKC) | points+rebounds+assists | 15+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCJMCCAIN3-20 | JMCCAIN (#3, OKC) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCJMCCAIN3-25 | JMCCAIN (#3, OKC) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINJMCDANIELS3-25 | JMCDANIELS (#3, MIN) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINJMCDANIELS3-30 | JMCDANIELS (#3, MIN) | points+rebounds+assists | 30+ | $0.44 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINJMCDANIELS3-35 | JMCDANIELS (#3, MIN) | points+rebounds+assists | 35+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINLBALL1-30 | LBALL (#1, MIN) | points+rebounds+assists | 30+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINLBALL1-35 | LBALL (#1, MIN) | points+rebounds+assists | 35+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINLBALL1-40 | LBALL (#1, MIN) | points+rebounds+assists | 40+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINRGOBERT27-20 | RGOBERT (#27, MIN) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINRGOBERT27-25 | RGOBERT (#27, MIN) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINRGOBERT27-30 | RGOBERT (#27, MIN) | points+rebounds+assists | 30+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-35 | SGILGEOUSALEXANDER (#2, OKC) | points+rebounds+assists | 35+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-40 | SGILGEOUSALEXANDER (#2, OKC) | points+rebounds+assists | 40+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-45 | SGILGEOUSALEXANDER (#2, OKC) | points+rebounds+assists | 45+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-50 | SGILGEOUSALEXANDER (#2, OKC) | points+rebounds+assists | 50+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINTLYLES41-15 | TLYLES (#41, MIN) | points+rebounds+assists | 15+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINTLYLES41-20 | TLYLES (#41, MIN) | points+rebounds+assists | 20+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPRA-26DEC25OKCMIN-MINTLYLES41-25 | TLYLES (#41, MIN) | points+rebounds+assists | 25+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-10 | ADOSUNMU (#13, MIN) | points | 10+ | $0.90 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-15 | ADOSUNMU (#13, MIN) | points | 15+ | $0.72 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-20 | ADOSUNMU (#13, MIN) | points | 20+ | $0.46 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-25 | ADOSUNMU (#13, MIN) | points | 25+ | $0.20 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINADOSUNMU13-30 | ADOSUNMU (#13, MIN) | points | 30+ | $0.08 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-10 | AMARA (#15, OKC) | points | 10+ | $0.72 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-15 | AMARA (#15, OKC) | points | 15+ | $0.36 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCAMARA15-20 | AMARA (#15, OKC) | points | 20+ | $0.13 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-5 | BSTIRTZ (#14, OKC) | points | 5+ | $0.77 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-10 | BSTIRTZ (#14, OKC) | points | 10+ | $0.37 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-15 | BSTIRTZ (#14, OKC) | points | 15+ | $0.13 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCBSTIRTZ14-20 | BSTIRTZ (#14, OKC) | points | 20+ | $0.03 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCIHARTENSTEIN55-5 | IHARTENSTEIN (#55, OKC) | points | 5+ | $0.84 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCIHARTENSTEIN55-10 | IHARTENSTEIN (#55, OKC) | points | 10+ | $0.50 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCIHARTENSTEIN55-15 | IHARTENSTEIN (#55, OKC) | points | 15+ | $0.16 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCIHARTENSTEIN55-20 | IHARTENSTEIN (#55, OKC) | points | 20+ | $0.03 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJKUMINGA0-10 | JKUMINGA (#0, MIN) | points | 10+ | $0.84 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJKUMINGA0-15 | JKUMINGA (#0, MIN) | points | 15+ | $0.56 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJKUMINGA0-20 | JKUMINGA (#0, MIN) | points | 20+ | $0.28 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJKUMINGA0-25 | JKUMINGA (#0, MIN) | points | 25+ | $0.10 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCJMCCAIN3-10 | JMCCAIN (#3, OKC) | points | 10+ | $0.83 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCJMCCAIN3-15 | JMCCAIN (#3, OKC) | points | 15+ | $0.56 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCJMCCAIN3-20 | JMCCAIN (#3, OKC) | points | 20+ | $0.30 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCJMCCAIN3-25 | JMCCAIN (#3, OKC) | points | 25+ | $0.10 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJMCDANIELS3-10 | JMCDANIELS (#3, MIN) | points | 10+ | $0.90 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJMCDANIELS3-15 | JMCDANIELS (#3, MIN) | points | 15+ | $0.72 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJMCDANIELS3-20 | JMCDANIELS (#3, MIN) | points | 20+ | $0.47 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINJMCDANIELS3-25 | JMCDANIELS (#3, MIN) | points | 25+ | $0.21 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINLBALL1-15 | LBALL (#1, MIN) | points | 15+ | $0.84 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINLBALL1-20 | LBALL (#1, MIN) | points | 20+ | $0.64 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINLBALL1-25 | LBALL (#1, MIN) | points | 25+ | $0.37 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINLBALL1-30 | LBALL (#1, MIN) | points | 30+ | $0.20 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINLBALL1-35 | LBALL (#1, MIN) | points | 35+ | $0.07 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-5 | NCLIFFORD (#10, OKC) | points | 5+ | $0.45 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-10 | NCLIFFORD (#10, OKC) | points | 10+ | $0.17 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCNCLIFFORD10-15 | NCLIFFORD (#10, OKC) | points | 15+ | $0.03 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINRGOBERT27-10 | RGOBERT (#27, MIN) | points | 10+ | $0.59 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINRGOBERT27-15 | RGOBERT (#27, MIN) | points | 15+ | $0.23 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINRGOBERT27-20 | RGOBERT (#27, MIN) | points | 20+ | $0.05 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-25 | SGILGEOUSALEXANDER (#2, OKC) | points | 25+ | $0.80 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-30 | SGILGEOUSALEXANDER (#2, OKC) | points | 30+ | $0.63 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-35 | SGILGEOUSALEXANDER (#2, OKC) | points | 35+ | $0.36 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-40 | SGILGEOUSALEXANDER (#2, OKC) | points | 40+ | $0.19 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-5 | TLYLES (#41, MIN) | points | 5+ | $0.86 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-10 | TLYLES (#41, MIN) | points | 10+ | $0.55 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-15 | TLYLES (#41, MIN) | points | 15+ | $0.23 |
| OKC@MIN 2026-12-25 | KXNBAPTS-26DEC25OKCMIN-MINTLYLES41-20 | TLYLES (#41, MIN) | points | 20+ | $0.06 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINADOSUNMU13-2 | ADOSUNMU (#13, MIN) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINADOSUNMU13-4 | ADOSUNMU (#13, MIN) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINADOSUNMU13-6 | ADOSUNMU (#13, MIN) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINADOSUNMU13-8 | ADOSUNMU (#13, MIN) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCAMARA15-4 | AMARA (#15, OKC) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCAMARA15-6 | AMARA (#15, OKC) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCAMARA15-8 | AMARA (#15, OKC) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCAMARA15-10 | AMARA (#15, OKC) | rebounds | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCAMARA15-12 | AMARA (#15, OKC) | rebounds | 12+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCBSTIRTZ14-2 | BSTIRTZ (#14, OKC) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCBSTIRTZ14-4 | BSTIRTZ (#14, OKC) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCBSTIRTZ14-6 | BSTIRTZ (#14, OKC) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-6 | IHARTENSTEIN (#55, OKC) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-8 | IHARTENSTEIN (#55, OKC) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-10 | IHARTENSTEIN (#55, OKC) | rebounds | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-12 | IHARTENSTEIN (#55, OKC) | rebounds | 12+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-14 | IHARTENSTEIN (#55, OKC) | rebounds | 14+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCIHARTENSTEIN55-16 | IHARTENSTEIN (#55, OKC) | rebounds | 16+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJKUMINGA0-4 | JKUMINGA (#0, MIN) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJKUMINGA0-6 | JKUMINGA (#0, MIN) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJKUMINGA0-8 | JKUMINGA (#0, MIN) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJKUMINGA0-10 | JKUMINGA (#0, MIN) | rebounds | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCJMCCAIN3-2 | JMCCAIN (#3, OKC) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCJMCCAIN3-4 | JMCCAIN (#3, OKC) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCJMCCAIN3-6 | JMCCAIN (#3, OKC) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCJMCCAIN3-8 | JMCCAIN (#3, OKC) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJMCDANIELS3-2 | JMCDANIELS (#3, MIN) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJMCDANIELS3-4 | JMCDANIELS (#3, MIN) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJMCDANIELS3-6 | JMCDANIELS (#3, MIN) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJMCDANIELS3-8 | JMCDANIELS (#3, MIN) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINJMCDANIELS3-10 | JMCDANIELS (#3, MIN) | rebounds | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINLBALL1-2 | LBALL (#1, MIN) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINLBALL1-4 | LBALL (#1, MIN) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINLBALL1-6 | LBALL (#1, MIN) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINLBALL1-8 | LBALL (#1, MIN) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCNCLIFFORD10-2 | NCLIFFORD (#10, OKC) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCNCLIFFORD10-4 | NCLIFFORD (#10, OKC) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCNCLIFFORD10-6 | NCLIFFORD (#10, OKC) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCNCLIFFORD10-8 | NCLIFFORD (#10, OKC) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINRGOBERT27-8 | RGOBERT (#27, MIN) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINRGOBERT27-10 | RGOBERT (#27, MIN) | rebounds | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINRGOBERT27-12 | RGOBERT (#27, MIN) | rebounds | 12+ | $0.43 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINRGOBERT27-14 | RGOBERT (#27, MIN) | rebounds | 14+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINRGOBERT27-16 | RGOBERT (#27, MIN) | rebounds | 16+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-2 | SGILGEOUSALEXANDER (#2, OKC) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-4 | SGILGEOUSALEXANDER (#2, OKC) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-6 | SGILGEOUSALEXANDER (#2, OKC) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-8 | SGILGEOUSALEXANDER (#2, OKC) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINTLYLES41-2 | TLYLES (#41, MIN) | rebounds | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINTLYLES41-4 | TLYLES (#41, MIN) | rebounds | 4+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINTLYLES41-6 | TLYLES (#41, MIN) | rebounds | 6+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINTLYLES41-8 | TLYLES (#41, MIN) | rebounds | 8+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBAREB-26DEC25OKCMIN-MINTLYLES41-10 | TLYLES (#41, MIN) | rebounds | 10+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINADOSUNMU13-1 | ADOSUNMU (#13, MIN) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINADOSUNMU13-2 | ADOSUNMU (#13, MIN) | steals | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINADOSUNMU13-3 | ADOSUNMU (#13, MIN) | steals | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCAMARA15-1 | AMARA (#15, OKC) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCAMARA15-2 | AMARA (#15, OKC) | steals | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCIHARTENSTEIN55-1 | IHARTENSTEIN (#55, OKC) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCIHARTENSTEIN55-2 | IHARTENSTEIN (#55, OKC) | steals | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCJMCCAIN3-1 | JMCCAIN (#3, OKC) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCJMCCAIN3-2 | JMCCAIN (#3, OKC) | steals | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINJMCDANIELS3-1 | JMCDANIELS (#3, MIN) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINJMCDANIELS3-2 | JMCDANIELS (#3, MIN) | steals | 2+ | $0.33 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINJMCDANIELS3-3 | JMCDANIELS (#3, MIN) | steals | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINLBALL1-1 | LBALL (#1, MIN) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINLBALL1-2 | LBALL (#1, MIN) | steals | 2+ | $0.32 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-MINLBALL1-3 | LBALL (#1, MIN) | steals | 3+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-1 | SGILGEOUSALEXANDER (#2, OKC) | steals | 1+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-2 | SGILGEOUSALEXANDER (#2, OKC) | steals | 2+ | $0.00 |
| OKC@MIN 2026-12-25 | KXNBASTL-26DEC25OKCMIN-OKCSGILGEOUSALEXANDER2-3 | SGILGEOUSALEXANDER (#2, OKC) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALAREAVES15-1 | AREAVES (#15, LAL) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALAREAVES15-2 | AREAVES (#15, LAL) | threes | 2+ | $0.73 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALAREAVES15-3 | AREAVES (#15, LAL) | threes | 3+ | $0.40 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALAREAVES15-4 | AREAVES (#15, LAL) | threes | 4+ | $0.17 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALAREAVES15-5 | AREAVES (#15, LAL) | threes | 5+ | $0.05 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIASIMONS5-1 | ASIMONS (#5, PHI) | threes | 1+ | $0.38 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIASIMONS5-2 | ASIMONS (#5, PHI) | threes | 2+ | $0.13 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIASIMONS5-3 | ASIMONS (#5, PHI) | threes | 3+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIASIMONS5-4 | ASIMONS (#5, PHI) | threes | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIASIMONS5-5 | ASIMONS (#5, PHI) | threes | 5+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALCSEXTON10-1 | CSEXTON (#10, LAL) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALCSEXTON10-2 | CSEXTON (#10, LAL) | threes | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALCSEXTON10-3 | CSEXTON (#10, LAL) | threes | 3+ | $0.44 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALCSEXTON10-4 | CSEXTON (#10, LAL) | threes | 4+ | $0.14 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALCSEXTON10-5 | CSEXTON (#10, LAL) | threes | 5+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIDWADE45-1 | DWADE (#45, PHI) | threes | 1+ | $0.31 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIDWADE45-2 | DWADE (#45, PHI) | threes | 2+ | $0.07 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIDWADE45-3 | DWADE (#45, PHI) | threes | 3+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIDWADE45-4 | DWADE (#45, PHI) | threes | 4+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIDWADE45-5 | DWADE (#45, PHI) | threes | 5+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIJBROWN7-1 | JBROWN (#7, PHI) | threes | 1+ | $0.50 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIJBROWN7-2 | JBROWN (#7, PHI) | threes | 2+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIJBROWN7-3 | JBROWN (#7, PHI) | threes | 3+ | $0.05 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIJBROWN7-4 | JBROWN (#7, PHI) | threes | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIJBROWN7-5 | JBROWN (#7, PHI) | threes | 5+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALJLARAVIA12-1 | JLARAVIA (#12, LAL) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALJLARAVIA12-2 | JLARAVIA (#12, LAL) | threes | 2+ | $0.41 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALJLARAVIA12-3 | JLARAVIA (#12, LAL) | threes | 3+ | $0.11 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALJLARAVIA12-4 | JLARAVIA (#12, LAL) | threes | 4+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALJLARAVIA12-5 | JLARAVIA (#12, LAL) | threes | 5+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-1 | KCALDWELLPOPE (#1, PHI) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-2 | KCALDWELLPOPE (#1, PHI) | threes | 2+ | $0.40 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-3 | KCALDWELLPOPE (#1, PHI) | threes | 3+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-4 | KCALDWELLPOPE (#1, PHI) | threes | 4+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIKCALDWELLPOPE1-5 | KCALDWELLPOPE (#1, PHI) | threes | 5+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHILJAMES23-1 | LJAMES (#23, PHI) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHILJAMES23-2 | LJAMES (#23, PHI) | threes | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHILJAMES23-3 | LJAMES (#23, PHI) | threes | 3+ | $0.62 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHILJAMES23-4 | LJAMES (#23, PHI) | threes | 4+ | $0.28 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHILJAMES23-5 | LJAMES (#23, PHI) | threes | 5+ | $0.09 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALMTHYBULLE26-1 | MTHYBULLE (#26, LAL) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALMTHYBULLE26-2 | MTHYBULLE (#26, LAL) | threes | 2+ | $0.45 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALMTHYBULLE26-3 | MTHYBULLE (#26, LAL) | threes | 3+ | $0.15 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALMTHYBULLE26-4 | MTHYBULLE (#26, LAL) | threes | 4+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALMTHYBULLE26-5 | MTHYBULLE (#26, LAL) | threes | 5+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALQGRIMES5-2 | QGRIMES (#5, LAL) | threes | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALQGRIMES5-3 | QGRIMES (#5, LAL) | threes | 3+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALQGRIMES5-4 | QGRIMES (#5, LAL) | threes | 4+ | $0.68 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALQGRIMES5-5 | QGRIMES (#5, LAL) | threes | 5+ | $0.35 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALQGRIMES5-6 | QGRIMES (#5, LAL) | threes | 6+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-1 | SMAMUKELASHVILI (#54, LAL) | threes | 1+ | $0.30 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-2 | SMAMUKELASHVILI (#54, LAL) | threes | 2+ | $0.07 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-3 | SMAMUKELASHVILI (#54, LAL) | threes | 3+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALSMAMUKELASHVILI54-4 | SMAMUKELASHVILI (#54, LAL) | threes | 4+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHITMAXEY0-1 | TMAXEY (#0, PHI) | threes | 1+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHITMAXEY0-2 | TMAXEY (#0, PHI) | threes | 2+ | $0.64 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHITMAXEY0-3 | TMAXEY (#0, PHI) | threes | 3+ | $0.31 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHITMAXEY0-4 | TMAXEY (#0, PHI) | threes | 4+ | $0.11 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHITMAXEY0-5 | TMAXEY (#0, PHI) | threes | 5+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIVEDGECOMBE77-1 | VEDGECOMBE (#77, PHI) | threes | 1+ | $0.51 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIVEDGECOMBE77-2 | VEDGECOMBE (#77, PHI) | threes | 2+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIVEDGECOMBE77-3 | VEDGECOMBE (#77, PHI) | threes | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIVEDGECOMBE77-4 | VEDGECOMBE (#77, PHI) | threes | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-PHIVEDGECOMBE77-5 | VEDGECOMBE (#77, PHI) | threes | 5+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALZWILLIAMS11-1 | ZWILLIAMS (#11, LAL) | threes | 1+ | $0.45 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALZWILLIAMS11-2 | ZWILLIAMS (#11, LAL) | threes | 2+ | $0.14 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALZWILLIAMS11-3 | ZWILLIAMS (#11, LAL) | threes | 3+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALZWILLIAMS11-4 | ZWILLIAMS (#11, LAL) | threes | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBA3PT-26DEC25PHILAL-LALZWILLIAMS11-5 | ZWILLIAMS (#11, LAL) | threes | 5+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIABONA30-2 | ABONA (#30, PHI) | assists | 2+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIABONA30-4 | ABONA (#30, PHI) | assists | 4+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIABONA30-6 | ABONA (#30, PHI) | assists | 6+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALAREAVES15-4 | AREAVES (#15, LAL) | assists | 4+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALAREAVES15-6 | AREAVES (#15, LAL) | assists | 6+ | $0.86 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALAREAVES15-8 | AREAVES (#15, LAL) | assists | 8+ | $0.42 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALAREAVES15-10 | AREAVES (#15, LAL) | assists | 10+ | $0.12 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALCSEXTON10-2 | CSEXTON (#10, LAL) | assists | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALCSEXTON10-4 | CSEXTON (#10, LAL) | assists | 4+ | $0.37 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALCSEXTON10-6 | CSEXTON (#10, LAL) | assists | 6+ | $0.05 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIDWADE45-2 | DWADE (#45, PHI) | assists | 2+ | $0.31 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIDWADE45-4 | DWADE (#45, PHI) | assists | 4+ | $0.14 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIDWADE45-6 | DWADE (#45, PHI) | assists | 6+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIJBROWN7-2 | JBROWN (#7, PHI) | assists | 2+ | $0.75 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIJBROWN7-4 | JBROWN (#7, PHI) | assists | 4+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIJBROWN7-6 | JBROWN (#7, PHI) | assists | 6+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIJBROWN7-8 | JBROWN (#7, PHI) | assists | 8+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALJLARAVIA12-2 | JLARAVIA (#12, LAL) | assists | 2+ | $0.62 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALJLARAVIA12-4 | JLARAVIA (#12, LAL) | assists | 4+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALJLARAVIA12-6 | JLARAVIA (#12, LAL) | assists | 6+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIKCALDWELLPOPE1-2 | KCALDWELLPOPE (#1, PHI) | assists | 2+ | $0.14 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIKCALDWELLPOPE1-4 | KCALDWELLPOPE (#1, PHI) | assists | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIKCALDWELLPOPE1-6 | KCALDWELLPOPE (#1, PHI) | assists | 6+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHILJAMES23-4 | LJAMES (#23, PHI) | assists | 4+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHILJAMES23-6 | LJAMES (#23, PHI) | assists | 6+ | $0.59 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHILJAMES23-8 | LJAMES (#23, PHI) | assists | 8+ | $0.27 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHILJAMES23-10 | LJAMES (#23, PHI) | assists | 10+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHILJAMES23-12 | LJAMES (#23, PHI) | assists | 12+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALMTHYBULLE26-2 | MTHYBULLE (#26, LAL) | assists | 2+ | $0.11 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALMTHYBULLE26-4 | MTHYBULLE (#26, LAL) | assists | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALMTHYBULLE26-6 | MTHYBULLE (#26, LAL) | assists | 6+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALQGRIMES5-2 | QGRIMES (#5, LAL) | assists | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALQGRIMES5-4 | QGRIMES (#5, LAL) | assists | 4+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALQGRIMES5-6 | QGRIMES (#5, LAL) | assists | 6+ | $0.57 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALQGRIMES5-8 | QGRIMES (#5, LAL) | assists | 8+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALSMAMUKELASHVILI54-2 | SMAMUKELASHVILI (#54, LAL) | assists | 2+ | $0.12 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALSMAMUKELASHVILI54-4 | SMAMUKELASHVILI (#54, LAL) | assists | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALSMAMUKELASHVILI54-6 | SMAMUKELASHVILI (#54, LAL) | assists | 6+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHITMAXEY0-2 | TMAXEY (#0, PHI) | assists | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHITMAXEY0-4 | TMAXEY (#0, PHI) | assists | 4+ | $0.90 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHITMAXEY0-6 | TMAXEY (#0, PHI) | assists | 6+ | $0.43 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHITMAXEY0-8 | TMAXEY (#0, PHI) | assists | 8+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIVEDGECOMBE77-2 | VEDGECOMBE (#77, PHI) | assists | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIVEDGECOMBE77-4 | VEDGECOMBE (#77, PHI) | assists | 4+ | $0.55 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIVEDGECOMBE77-6 | VEDGECOMBE (#77, PHI) | assists | 6+ | $0.14 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-PHIVEDGECOMBE77-8 | VEDGECOMBE (#77, PHI) | assists | 8+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALWKESSLER14-2 | WKESSLER (#14, LAL) | assists | 2+ | $0.63 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALWKESSLER14-4 | WKESSLER (#14, LAL) | assists | 4+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALWKESSLER14-6 | WKESSLER (#14, LAL) | assists | 6+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-2 | ZWILLIAMS (#11, LAL) | assists | 2+ | $0.12 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-4 | ZWILLIAMS (#11, LAL) | assists | 4+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-6 | ZWILLIAMS (#11, LAL) | assists | 6+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHIABONA30-1 | ABONA (#30, PHI) | blocks | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHIABONA30-2 | ABONA (#30, PHI) | blocks | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHIABONA30-3 | ABONA (#30, PHI) | blocks | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALAREAVES15-1 | AREAVES (#15, LAL) | blocks | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALAREAVES15-2 | AREAVES (#15, LAL) | blocks | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALJLARAVIA12-1 | JLARAVIA (#12, LAL) | blocks | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALJLARAVIA12-2 | JLARAVIA (#12, LAL) | blocks | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHILJAMES23-1 | LJAMES (#23, PHI) | blocks | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHILJAMES23-2 | LJAMES (#23, PHI) | blocks | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALMTHYBULLE26-1 | MTHYBULLE (#26, LAL) | blocks | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALMTHYBULLE26-2 | MTHYBULLE (#26, LAL) | blocks | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHITMAXEY0-1 | TMAXEY (#0, PHI) | blocks | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-PHITMAXEY0-2 | TMAXEY (#0, PHI) | blocks | 2+ | $0.34 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALWKESSLER14-2 | WKESSLER (#14, LAL) | blocks | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALWKESSLER14-3 | WKESSLER (#14, LAL) | blocks | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBABLK-26DEC25PHILAL-LALWKESSLER14-4 | WKESSLER (#14, LAL) | blocks | 4+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIABONA30-10 | ABONA (#30, PHI) | points+rebounds+assists | 10+ | $0.45 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIABONA30-15 | ABONA (#30, PHI) | points+rebounds+assists | 15+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALAREAVES15-35 | AREAVES (#15, LAL) | points+rebounds+assists | 35+ | $0.82 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALAREAVES15-40 | AREAVES (#15, LAL) | points+rebounds+assists | 40+ | $0.60 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALAREAVES15-45 | AREAVES (#15, LAL) | points+rebounds+assists | 45+ | $0.31 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALCSEXTON10-15 | CSEXTON (#10, LAL) | points+rebounds+assists | 15+ | $0.91 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALCSEXTON10-20 | CSEXTON (#10, LAL) | points+rebounds+assists | 20+ | $0.51 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALCSEXTON10-25 | CSEXTON (#10, LAL) | points+rebounds+assists | 25+ | $0.24 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIDWADE45-10 | DWADE (#45, PHI) | points+rebounds+assists | 10+ | $0.30 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIDWADE45-15 | DWADE (#45, PHI) | points+rebounds+assists | 15+ | $0.05 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIJBROWN7-25 | JBROWN (#7, PHI) | points+rebounds+assists | 25+ | $0.57 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIJBROWN7-30 | JBROWN (#7, PHI) | points+rebounds+assists | 30+ | $0.34 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIJBROWN7-35 | JBROWN (#7, PHI) | points+rebounds+assists | 35+ | $0.11 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIJBROWN7-40 | JBROWN (#7, PHI) | points+rebounds+assists | 40+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALJLARAVIA12-10 | JLARAVIA (#12, LAL) | points+rebounds+assists | 10+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALJLARAVIA12-15 | JLARAVIA (#12, LAL) | points+rebounds+assists | 15+ | $0.78 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALJLARAVIA12-20 | JLARAVIA (#12, LAL) | points+rebounds+assists | 20+ | $0.33 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIKCALDWELLPOPE1-10 | KCALDWELLPOPE (#1, PHI) | points+rebounds+assists | 10+ | $0.38 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIKCALDWELLPOPE1-15 | KCALDWELLPOPE (#1, PHI) | points+rebounds+assists | 15+ | $0.09 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHILJAMES23-30 | LJAMES (#23, PHI) | points+rebounds+assists | 30+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHILJAMES23-35 | LJAMES (#23, PHI) | points+rebounds+assists | 35+ | $0.76 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHILJAMES23-40 | LJAMES (#23, PHI) | points+rebounds+assists | 40+ | $0.23 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALMTHYBULLE26-10 | MTHYBULLE (#26, LAL) | points+rebounds+assists | 10+ | $0.75 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALMTHYBULLE26-15 | MTHYBULLE (#26, LAL) | points+rebounds+assists | 15+ | $0.21 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALQGRIMES5-20 | QGRIMES (#5, LAL) | points+rebounds+assists | 20+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALQGRIMES5-25 | QGRIMES (#5, LAL) | points+rebounds+assists | 25+ | $0.97 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALQGRIMES5-30 | QGRIMES (#5, LAL) | points+rebounds+assists | 30+ | $0.82 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALSMAMUKELASHVILI54-10 | SMAMUKELASHVILI (#54, LAL) | points+rebounds+assists | 10+ | $0.36 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALSMAMUKELASHVILI54-15 | SMAMUKELASHVILI (#54, LAL) | points+rebounds+assists | 15+ | $0.10 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALSMAMUKELASHVILI54-20 | SMAMUKELASHVILI (#54, LAL) | points+rebounds+assists | 20+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHITMAXEY0-30 | TMAXEY (#0, PHI) | points+rebounds+assists | 30+ | $0.93 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHITMAXEY0-35 | TMAXEY (#0, PHI) | points+rebounds+assists | 35+ | $0.77 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHITMAXEY0-40 | TMAXEY (#0, PHI) | points+rebounds+assists | 40+ | $0.50 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIVEDGECOMBE77-20 | VEDGECOMBE (#77, PHI) | points+rebounds+assists | 20+ | $0.88 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIVEDGECOMBE77-25 | VEDGECOMBE (#77, PHI) | points+rebounds+assists | 25+ | $0.56 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-PHIVEDGECOMBE77-30 | VEDGECOMBE (#77, PHI) | points+rebounds+assists | 30+ | $0.19 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALWKESSLER14-20 | WKESSLER (#14, LAL) | points+rebounds+assists | 20+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALWKESSLER14-25 | WKESSLER (#14, LAL) | points+rebounds+assists | 25+ | $0.95 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALWKESSLER14-30 | WKESSLER (#14, LAL) | points+rebounds+assists | 30+ | $0.75 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALWKESSLER14-35 | WKESSLER (#14, LAL) | points+rebounds+assists | 35+ | $0.42 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALZWILLIAMS11-10 | ZWILLIAMS (#11, LAL) | points+rebounds+assists | 10+ | $0.62 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALZWILLIAMS11-15 | ZWILLIAMS (#11, LAL) | points+rebounds+assists | 15+ | $0.23 |
| PHI@LAL 2026-12-25 | KXNBAPRA-26DEC25PHILAL-LALZWILLIAMS11-20 | ZWILLIAMS (#11, LAL) | points+rebounds+assists | 20+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIABONA30-5 | ABONA (#30, PHI) | points | 5+ | $0.61 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIABONA30-10 | ABONA (#30, PHI) | points | 10+ | $0.09 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIABONA30-15 | ABONA (#30, PHI) | points | 15+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALAREAVES15-20 | AREAVES (#15, LAL) | points | 20+ | $0.91 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALAREAVES15-25 | AREAVES (#15, LAL) | points | 25+ | $0.71 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALAREAVES15-30 | AREAVES (#15, LAL) | points | 30+ | $0.41 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALAREAVES15-35 | AREAVES (#15, LAL) | points | 35+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALAREAVES15-40 | AREAVES (#15, LAL) | points | 40+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIASIMONS5-5 | ASIMONS (#5, PHI) | points | 5+ | $0.22 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIASIMONS5-10 | ASIMONS (#5, PHI) | points | 10+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIASIMONS5-15 | ASIMONS (#5, PHI) | points | 15+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALCSEXTON10-10 | CSEXTON (#10, LAL) | points | 10+ | $0.84 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALCSEXTON10-15 | CSEXTON (#10, LAL) | points | 15+ | $0.39 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALCSEXTON10-20 | CSEXTON (#10, LAL) | points | 20+ | $0.11 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIDBARLOW25-5 | DBARLOW (#25, PHI) | points | 5+ | $0.98 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIDBARLOW25-10 | DBARLOW (#25, PHI) | points | 10+ | $0.41 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIDBARLOW25-15 | DBARLOW (#25, PHI) | points | 15+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIDWADE45-5 | DWADE (#45, PHI) | points | 5+ | $0.13 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIDWADE45-10 | DWADE (#45, PHI) | points | 10+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIJBROWN7-15 | JBROWN (#7, PHI) | points | 15+ | $0.75 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIJBROWN7-20 | JBROWN (#7, PHI) | points | 20+ | $0.41 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIJBROWN7-25 | JBROWN (#7, PHI) | points | 25+ | $0.13 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIJBROWN7-30 | JBROWN (#7, PHI) | points | 30+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALJLARAVIA12-5 | JLARAVIA (#12, LAL) | points | 5+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALJLARAVIA12-10 | JLARAVIA (#12, LAL) | points | 10+ | $0.41 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALJLARAVIA12-15 | JLARAVIA (#12, LAL) | points | 15+ | $0.07 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIKCALDWELLPOPE1-5 | KCALDWELLPOPE (#1, PHI) | points | 5+ | $0.57 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIKCALDWELLPOPE1-10 | KCALDWELLPOPE (#1, PHI) | points | 10+ | $0.07 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIKCALDWELLPOPE1-15 | KCALDWELLPOPE (#1, PHI) | points | 15+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHILJAMES23-15 | LJAMES (#23, PHI) | points | 15+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHILJAMES23-20 | LJAMES (#23, PHI) | points | 20+ | $0.81 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHILJAMES23-25 | LJAMES (#23, PHI) | points | 25+ | $0.44 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHILJAMES23-30 | LJAMES (#23, PHI) | points | 30+ | $0.14 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALMTHYBULLE26-5 | MTHYBULLE (#26, LAL) | points | 5+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALMTHYBULLE26-10 | MTHYBULLE (#26, LAL) | points | 10+ | $0.53 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALMTHYBULLE26-15 | MTHYBULLE (#26, LAL) | points | 15+ | $0.08 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALQGRIMES5-15 | QGRIMES (#5, LAL) | points | 15+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALQGRIMES5-20 | QGRIMES (#5, LAL) | points | 20+ | $0.87 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALQGRIMES5-25 | QGRIMES (#5, LAL) | points | 25+ | $0.55 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALQGRIMES5-30 | QGRIMES (#5, LAL) | points | 30+ | $0.22 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALQGRIMES5-35 | QGRIMES (#5, LAL) | points | 35+ | $0.06 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALSMAMUKELASHVILI54-5 | SMAMUKELASHVILI (#54, LAL) | points | 5+ | $0.49 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALSMAMUKELASHVILI54-10 | SMAMUKELASHVILI (#54, LAL) | points | 10+ | $0.08 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALSMAMUKELASHVILI54-15 | SMAMUKELASHVILI (#54, LAL) | points | 15+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHITMAXEY0-20 | TMAXEY (#0, PHI) | points | 20+ | $0.98 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHITMAXEY0-25 | TMAXEY (#0, PHI) | points | 25+ | $0.92 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHITMAXEY0-30 | TMAXEY (#0, PHI) | points | 30+ | $0.65 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHITMAXEY0-35 | TMAXEY (#0, PHI) | points | 35+ | $0.32 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIVEDGECOMBE77-10 | VEDGECOMBE (#77, PHI) | points | 10+ | $0.93 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIVEDGECOMBE77-15 | VEDGECOMBE (#77, PHI) | points | 15+ | $0.55 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-PHIVEDGECOMBE77-20 | VEDGECOMBE (#77, PHI) | points | 20+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALWKESSLER14-10 | WKESSLER (#14, LAL) | points | 10+ | $0.73 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALWKESSLER14-15 | WKESSLER (#14, LAL) | points | 15+ | $0.24 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALWKESSLER14-20 | WKESSLER (#14, LAL) | points | 20+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALZWILLIAMS11-5 | ZWILLIAMS (#11, LAL) | points | 5+ | $0.77 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALZWILLIAMS11-10 | ZWILLIAMS (#11, LAL) | points | 10+ | $0.27 |
| PHI@LAL 2026-12-25 | KXNBAPTS-26DEC25PHILAL-LALZWILLIAMS11-15 | ZWILLIAMS (#11, LAL) | points | 15+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIABONA30-2 | ABONA (#30, PHI) | rebounds | 2+ | $0.85 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIABONA30-4 | ABONA (#30, PHI) | rebounds | 4+ | $0.41 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIABONA30-6 | ABONA (#30, PHI) | rebounds | 6+ | $0.13 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIABONA30-8 | ABONA (#30, PHI) | rebounds | 8+ | $0.03 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALAREAVES15-2 | AREAVES (#15, LAL) | rebounds | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALAREAVES15-4 | AREAVES (#15, LAL) | rebounds | 4+ | $0.91 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALAREAVES15-6 | AREAVES (#15, LAL) | rebounds | 6+ | $0.43 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALAREAVES15-8 | AREAVES (#15, LAL) | rebounds | 8+ | $0.08 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALCSEXTON10-2 | CSEXTON (#10, LAL) | rebounds | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALCSEXTON10-4 | CSEXTON (#10, LAL) | rebounds | 4+ | $0.57 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALCSEXTON10-6 | CSEXTON (#10, LAL) | rebounds | 6+ | $0.09 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-2 | DBARLOW (#25, PHI) | rebounds | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-4 | DBARLOW (#25, PHI) | rebounds | 4+ | $0.80 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-6 | DBARLOW (#25, PHI) | rebounds | 6+ | $0.31 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDBARLOW25-8 | DBARLOW (#25, PHI) | rebounds | 8+ | $0.08 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDWADE45-2 | DWADE (#45, PHI) | rebounds | 2+ | $0.96 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDWADE45-4 | DWADE (#45, PHI) | rebounds | 4+ | $0.47 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDWADE45-6 | DWADE (#45, PHI) | rebounds | 6+ | $0.11 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIDWADE45-8 | DWADE (#45, PHI) | rebounds | 8+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIJBROWN7-2 | JBROWN (#7, PHI) | rebounds | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIJBROWN7-4 | JBROWN (#7, PHI) | rebounds | 4+ | $0.89 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIJBROWN7-6 | JBROWN (#7, PHI) | rebounds | 6+ | $0.48 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIJBROWN7-8 | JBROWN (#7, PHI) | rebounds | 8+ | $0.16 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALJLARAVIA12-2 | JLARAVIA (#12, LAL) | rebounds | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALJLARAVIA12-4 | JLARAVIA (#12, LAL) | rebounds | 4+ | $0.97 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALJLARAVIA12-6 | JLARAVIA (#12, LAL) | rebounds | 6+ | $0.66 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALJLARAVIA12-8 | JLARAVIA (#12, LAL) | rebounds | 8+ | $0.24 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIKCALDWELLPOPE1-2 | KCALDWELLPOPE (#1, PHI) | rebounds | 2+ | $0.95 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIKCALDWELLPOPE1-4 | KCALDWELLPOPE (#1, PHI) | rebounds | 4+ | $0.22 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIKCALDWELLPOPE1-6 | KCALDWELLPOPE (#1, PHI) | rebounds | 6+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHILJAMES23-4 | LJAMES (#23, PHI) | rebounds | 4+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHILJAMES23-6 | LJAMES (#23, PHI) | rebounds | 6+ | $0.93 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHILJAMES23-8 | LJAMES (#23, PHI) | rebounds | 8+ | $0.54 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHILJAMES23-10 | LJAMES (#23, PHI) | rebounds | 10+ | $0.21 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALMTHYBULLE26-2 | MTHYBULLE (#26, LAL) | rebounds | 2+ | $0.35 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALMTHYBULLE26-4 | MTHYBULLE (#26, LAL) | rebounds | 4+ | $0.09 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALMTHYBULLE26-6 | MTHYBULLE (#26, LAL) | rebounds | 6+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALQGRIMES5-2 | QGRIMES (#5, LAL) | rebounds | 2+ | $0.96 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALQGRIMES5-4 | QGRIMES (#5, LAL) | rebounds | 4+ | $0.61 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALQGRIMES5-6 | QGRIMES (#5, LAL) | rebounds | 6+ | $0.06 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALQGRIMES5-8 | QGRIMES (#5, LAL) | rebounds | 8+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALSMAMUKELASHVILI54-2 | SMAMUKELASHVILI (#54, LAL) | rebounds | 2+ | $0.72 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALSMAMUKELASHVILI54-4 | SMAMUKELASHVILI (#54, LAL) | rebounds | 4+ | $0.25 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALSMAMUKELASHVILI54-6 | SMAMUKELASHVILI (#54, LAL) | rebounds | 6+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALSMAMUKELASHVILI54-8 | SMAMUKELASHVILI (#54, LAL) | rebounds | 8+ | $0.01 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHITMAXEY0-2 | TMAXEY (#0, PHI) | rebounds | 2+ | $0.78 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHITMAXEY0-4 | TMAXEY (#0, PHI) | rebounds | 4+ | $0.24 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHITMAXEY0-6 | TMAXEY (#0, PHI) | rebounds | 6+ | $0.04 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHITMAXEY0-8 | TMAXEY (#0, PHI) | rebounds | 8+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIVEDGECOMBE77-2 | VEDGECOMBE (#77, PHI) | rebounds | 2+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIVEDGECOMBE77-4 | VEDGECOMBE (#77, PHI) | rebounds | 4+ | $0.92 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIVEDGECOMBE77-6 | VEDGECOMBE (#77, PHI) | rebounds | 6+ | $0.51 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-PHIVEDGECOMBE77-8 | VEDGECOMBE (#77, PHI) | rebounds | 8+ | $0.17 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALWKESSLER14-8 | WKESSLER (#14, LAL) | rebounds | 8+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALWKESSLER14-10 | WKESSLER (#14, LAL) | rebounds | 10+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALWKESSLER14-12 | WKESSLER (#14, LAL) | rebounds | 12+ | $0.99 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALWKESSLER14-14 | WKESSLER (#14, LAL) | rebounds | 14+ | $0.97 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALWKESSLER14-16 | WKESSLER (#14, LAL) | rebounds | 16+ | $0.91 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALZWILLIAMS11-2 | ZWILLIAMS (#11, LAL) | rebounds | 2+ | $0.72 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALZWILLIAMS11-4 | ZWILLIAMS (#11, LAL) | rebounds | 4+ | $0.18 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALZWILLIAMS11-6 | ZWILLIAMS (#11, LAL) | rebounds | 6+ | $0.02 |
| PHI@LAL 2026-12-25 | KXNBAREB-26DEC25PHILAL-LALZWILLIAMS11-8 | ZWILLIAMS (#11, LAL) | rebounds | 8+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALAREAVES15-1 | AREAVES (#15, LAL) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALAREAVES15-2 | AREAVES (#15, LAL) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIDWADE45-1 | DWADE (#45, PHI) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIDWADE45-2 | DWADE (#45, PHI) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIJBROWN7-1 | JBROWN (#7, PHI) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIJBROWN7-2 | JBROWN (#7, PHI) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIJBROWN7-3 | JBROWN (#7, PHI) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALJLARAVIA12-1 | JLARAVIA (#12, LAL) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALJLARAVIA12-2 | JLARAVIA (#12, LAL) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALJLARAVIA12-3 | JLARAVIA (#12, LAL) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHILJAMES23-1 | LJAMES (#23, PHI) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHILJAMES23-2 | LJAMES (#23, PHI) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHILJAMES23-3 | LJAMES (#23, PHI) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALMTHYBULLE26-2 | MTHYBULLE (#26, LAL) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALMTHYBULLE26-3 | MTHYBULLE (#26, LAL) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALMTHYBULLE26-4 | MTHYBULLE (#26, LAL) | steals | 4+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALQGRIMES5-1 | QGRIMES (#5, LAL) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALQGRIMES5-2 | QGRIMES (#5, LAL) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHITMAXEY0-1 | TMAXEY (#0, PHI) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHITMAXEY0-2 | TMAXEY (#0, PHI) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHITMAXEY0-3 | TMAXEY (#0, PHI) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIVEDGECOMBE77-1 | VEDGECOMBE (#77, PHI) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIVEDGECOMBE77-2 | VEDGECOMBE (#77, PHI) | steals | 2+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-PHIVEDGECOMBE77-3 | VEDGECOMBE (#77, PHI) | steals | 3+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALWKESSLER14-1 | WKESSLER (#14, LAL) | steals | 1+ | $0.00 |
| PHI@LAL 2026-12-25 | KXNBASTL-26DEC25PHILAL-LALWKESSLER14-2 | WKESSLER (#14, LAL) | steals | 2+ | $0.00 |

## 8. Weather markets — forecasts, revisions, actuals
- `KXHIGHNY-26DEC26-T51` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0228, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC26-T44` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.6306, market 0.1, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC25-T58` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC25-T51` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0228, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC26-T48` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0912, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC26-T41` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.8413, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC25-T42` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC25-T35` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9987, market 0.23, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC26-T74` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.01, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC26-T67` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC25-T74` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC25-T67` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.6, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC26-T78` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.1587, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC26-T71` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9088, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC25-T68` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9902, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC25-T61` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 1.0, market 0.01, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC26-T51` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC26-T44` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.39, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC25-T57` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0001, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC25-T50` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0912, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC26-T51` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.02, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC26-T44` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC25-T52` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0228, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHPHIL-26DEC25-T45` (KXHIGHPHIL, Philadelphia (CLIPHL) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.6306, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC26-T80` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0228, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC26-T73` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.6306, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC25-T74` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.5, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHMIA-26DEC25-T67` (KXHIGHMIA, Miami (verify station in rules) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9902, market 0.01, decision REJECTED. Revision analysis: {"n_revisions": 4, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- Settlement caution: settle only from the source named in live market rules (currently The Weather Company); NWS CLI station values are cross-checks.

## 9. Price as a function of time — jumps >= $0.10 and news attribution
- _No >=$0.10 jumps detected in tracked ticks this cycle._

## 10. Lessons learned
- Paper/mock fills do not validate executable liquidity (G05) or fees; promote paper-positive strategies only after demo-API fills confirm prices.
- Estimator disagreement predicts variance better than either estimator: contested events get minimum size or no trade.
- Pre-tip ledger hashes + frozen pre-registrations make post-hoc rationalisation detectable; keep both immutable.

## 11. Limitations (summary — full log in docs/LIMITATIONS_AND_FLAGGED_REVIEW.md)
- Sandbox egress (github/pypi only) blocks live Kalshi/NBA calls locally; GitHub Actions with secrets performs live collection and the read-only auth check.
- Bundled sample fixtures validate code paths end-to-end but are NOT official data; the BET dashboard surface stays empty on sample data.

## 12. Open questions to answer next (ranked by expected performance impact)
1. Does the blended model beat the Kalshi closing line out-of-sample (log-loss)? If not, which estimator/input is dragging?
2. What is ROI net of Kalshi fees (~2c/contract at standard rates) — gross ROI in this report overstates edge by roughly that amount per contract?
3. How much of the edge is closing-line value (price at entry vs close) vs final outcome luck? (Requires recording closing prices per event.)
4. Are 9-of-10 prop clearers persistent skill or hot-streak noise? Test: next-10 hit rate of 9-of-10 cohorts out-of-sample.
5. Does measured rho for parlays stay stable across weeks, or does the naive product beat copula pricing net of leg correlation spikes in blowouts?
6. For weather: what is the median minutes between a >=2F forecast revision and the contract repricing >=$0.05? (Needs revision-stamped forecast feed.)
7. For >=$0.10 jumps: what share are news-explained within 15 minutes (links attached) vs unexplained/overreaction?
8. Which gates block eventual winners most often? (GateHealth table below; tune thresholds only via new pre-registration versions.)
9. Injury handling: does the minutes-redistribution model over/understate teammate prop moves when a star is Out (compare projected vs actual usage)?
10. Rest/travel: is the 1.8pt back-to-back penalty calibrated per league, or should NBA/NCAAM differ?
11. Luck band: are strategies refusing to lean on |z|>2 teams losing value on genuinely strong teams mid-season?
12. Sample sizes per league (NFL/NCAAF props history is thin): minimum n before each strategy's thresholds can be trusted?
13. Correlation between simultaneous positions (same game/team exposure): is the 4%-of-bankroll exposure cap binding in practice?
14. Demo-vs-live behaviour: do Kalshi demo books have enough volume for G05 liquidity to pass honestly, or is paper trading inflating fill assumptions?
15. No settled trades yet in this journal: which upcoming events will provide the first settlement-grade evidence, and are their pre-tip ledger hashes published?

_Report content hash (sha256-16): 7e80c85088f9c0c8_
