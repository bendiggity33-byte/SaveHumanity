# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

- Generated: `2026-12-25T23:06:51Z`
- Provenance: `{"enrichment": {"historical_finals": 2, "injury_rows": 113, "markets_seen": 92, "mode": "espn_fallback", "note": "ESPN unofficial (stats.nba.com unreachable from runners). Demo execution stays blocked by G04; projections/paper only.", "slate_meta": {"games_built": 10, "note": "schedule_dates left empty in live slate (rest computed downstream only when schedule history supplied); player props require per-market parsing and are added only via matched Kalshi prop markets (not invented).", "skipped": [{"game": "POR@WSH", "reason": "no Kalshi demo market matched both teams"}]}, "teams_rated": 30, "weather_diag": {"built": 20, "forecasts_ok": 7, "markets_seen": 60}, "weather_markets": 20}, "http_status": 200, "retrieved_at": "2026-12-25T23:06:51Z", "sha256": "f06f4b1490e1d1e3f9db56f51d78cc22dc8a5ed48bf495bf011fdb64c0c8da43", "source_class": "UNOFFICIAL_FLAGGED_ESPN", "source_url": "https://site.api.espn.com/apis/v2/sports/basketball/nba/standings"}`
- Ledger: `{"entries": 133, "message": "chain intact: 133 entries", "valid": true}`
- Mode note: trades are labelled PAPER / DEMO_API / MOCK in every row. Paper fills assume the quoted price; they are not evidence of executable edge.

## 1. Executive summary
- Decisions recorded: 78 (0 placed, 78 rejected/considered).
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

## 6. Daily parlays (9-of-10 legs; measured-rho price vs naive product)
- _No qualifying 9-of-10 parlays this cycle._

## 7. Weather markets — forecasts, revisions, actuals
- `KXHIGHNY-26DEC26-T51` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0228, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC26-T44` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.6306, market 0.1, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC25-T58` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHNY-26DEC25-T51` (KXHIGHNY, New York City (CLINYC Central Park) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0228, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC26-T48` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0912, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC26-T41` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.8413, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC25-T42` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHCHI-26DEC25-T35` (KXHIGHCHI, Chicago (CLIMDW Midway) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9987, market 0.23, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC26-T74` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.01, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC26-T67` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC25-T74` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0478, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHLAX-26DEC25-T67` (KXHIGHLAX, Los Angeles (CLILAX) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.7475, market 0.6, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC26-T78` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.1587, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC26-T71` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9088, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC25-T68` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9902, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHAUS-26DEC25-T61` (KXHIGHAUS, Austin (CLIAUS Bergstrom) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 1.0, market 0.01, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC26-T51` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.3694, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC26-T44` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.9772, market 0.48, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC25-T57` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.0098, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- `KXHIGHDEN-26DEC25-T50` (KXHIGHDEN, Denver (CLIDEN) — coordinates APPROXIMATE_VERIFY; confirm settlement source in live rules): model YES prob 0.5, market 0.0, decision REJECTED. Revision analysis: {"n_revisions": 3, "n_ticks": 0, "note": "Need >=3 forecast revisions and >=3 price ticks to estimate revision->price transmission.", "status": "INSUFFICIENT_DATA"}
- Settlement caution: settle only from the source named in live market rules (currently The Weather Company); NWS CLI station values are cross-checks.

## 8. Price as a function of time — jumps >= $0.10 and news attribution
- _No >=$0.10 jumps detected in tracked ticks this cycle._

## 9. Lessons learned
- Paper/mock fills do not validate executable liquidity (G05) or fees; promote paper-positive strategies only after demo-API fills confirm prices.
- Estimator disagreement predicts variance better than either estimator: contested events get minimum size or no trade.
- Pre-tip ledger hashes + frozen pre-registrations make post-hoc rationalisation detectable; keep both immutable.

## 10. Limitations (summary — full log in docs/LIMITATIONS_AND_FLAGGED_REVIEW.md)
- Sandbox egress (github/pypi only) blocks live Kalshi/NBA calls locally; GitHub Actions with secrets performs live collection and the read-only auth check.
- Bundled sample fixtures validate code paths end-to-end but are NOT official data; the BET dashboard surface stays empty on sample data.

## 11. Open questions to answer next (ranked by expected performance impact)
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

_Report content hash (sha256-16): 2f766a6f510d9e65_
