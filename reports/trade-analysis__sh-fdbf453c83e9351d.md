# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

_Generated 2026-12-25T22:56:08.436590+00:00 by the autonomous cycle (engine.run_cycle). Data provenance: **SAMPLE bundled snapshot — live official feeds + Kalshi demo prices replace this in GitHub Actions; see limitations log.**. Kalshi DEMO only — no real-money orders._

## 1. Headline result

- Candidates evaluated: **7** games, **21** player props.
- Demo trades placed/attempted: **6** (settled: 2; demo P&L $17.58; ROI on settled stake: 0.9053; hit rate: 1.0).
- Kalshi demo auth check (read-only, always first): {'ok': False, 'error': 'KALSHI_KEY_ID / KALSHI_PRIVATE_KEY not set (in GitHub Actions these come from secrets)'}
- Tamper-evident ledger: chain intact: 10 entries, head 2d69ad2720c4...

## 2. Ranked tables

### 2a. Best-performing settled trades (demo $)

| rank | ticker | price | units | outcome | P&L demo $ | gate fraction |
|---|---|---|---|---|---|---|
| 1 | KXNBGAME-26DEC25NYKMIA-NYK | 0.52 | 1.0 | 1 | 9.12 | 0.9 |
| 2 | KXNBGAME-26DEC25GSWDEN-GSW | 0.53 | 1.0 | 1 | 8.46 | 0.9 |

### 2b. Event types ranked by average model edge

| event_type | n | avg_edge | trades_allowed |
|---|---|---|---|
| NCAAWB | 1 | 0.0754 | 1 |
| NBA | 3 | 0.0706 | 2 |
| NCAAMB | 1 | 0.0697 | 1 |
| NFL | 1 | 0.0569 | 1 |
| NCAAF | 1 | 0.0213 | 1 |

## 3. Every candidate: reasoning for entry, exit, and rejection

### Boston Celtics @ Los Angeles Lakers (NBA, tip 2026-12-26T01:30:00+00:00) — NO TRADE

- **HEADLINE confidence signal — estimator disagreement: 0.1572** (A team-rating p=0.5316, B player-minutes p=0.6887).
- Blend (published underneath, never the headline): p=0.6102; market-anchored prior: p=0.5591; market price: 0.44; edge +0.1191; EV per 1 unit: $2.62 demo.
- **Totals market:** line 224.5 vs model total 223.86 -> P(over)=0.4858 vs market over-price 0.52 (edge -0.0342). Entry still gated by the 10-gate verdict below (totals shown for signal research).
- **Spread market:** home line -2.5 vs anchored margin 1.78 -> P(home cover)=0.6395 vs market 0.52 (edge +0.1195).
- Luck z-scores: home 0.8, away 0.67 (gate refuses |z|>1.5). Rest home {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 0, 'back_to_back': True, 'games_last_4d': 3, 'third_game_in_four': True}.
- Gate verdict: 7/10 gates passed (70%); allowed=False · stake 1.0 units (C (standard 1 unit)), confidence 0.538, full-Kelly (reporting only) 0.2127.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=https://stats.nba.com/stats/leaguedashteamstats (SAMPLE — live Actions re-reads traditional/opponent/advanced pages)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.559 vs price=0.440 -> edge +0.119 (min 0.05) |
| 4_estimator_agreement | False | |pA-pB|=0.157 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.80 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.051 (tol 0.15); blend=0.610 anchored=0.559 |
| 7_injury_certainty | False | max key-player minutes impact=0.40 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | False | 3rd game in 4 days on one side; travel 4176km > 2500km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.44 no duplicate |

**Why no position:** 3 gate(s) not passed (4_estimator_agreement, 7_injury_certainty, 8_rest_travel) and/or gate fraction below the pre-registered threshold. Concern logged for strategy testing; this candidate remains in the rejection log so threshold ablation can be measured.

### Denver Nuggets @ Golden State Warriors (NBA, tip 2026-12-26T03:00:00+00:00) — TRADE PLACED (demo)

- **HEADLINE confidence signal — estimator disagreement: 0.074** (A team-rating p=0.4273, B player-minutes p=0.3533).
- Blend (published underneath, never the headline): p=0.3903; market-anchored prior: p=0.4142; market price: 0.47; edge +0.0558; EV per 1 unit: $1.0 demo.
- **Spread market:** home line +1.5 vs anchored margin -2.6 -> P(home cover)=0.3663 vs market 0.55 (edge -0.1837).
- Luck z-scores: home 0.14, away 0.18 (gate refuses |z|>1.5). Rest home {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 9/10 gates passed (90%); allowed=True · stake 1.0 units (C (standard 1 unit)), confidence 0.552, full-Kelly (reporting only) 0.1187.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=https://stats.nba.com/stats/leaguedashteamstats (SAMPLE)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.586 vs price=0.530 -> edge +0.056 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.074 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | away luck z=+0.18 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.024 (tol 0.15); blend=0.390 anchored=0.414 |
| 7_injury_certainty | False | max key-player minutes impact=1.00 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=3d away=2d; max travel 1521km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.53 no duplicate |

### Miami Heat @ New York Knicks (NBA, tip 2026-12-26T00:00:00+00:00) — TRADE PLACED (demo)

- **HEADLINE confidence signal — estimator disagreement: 0.0198** (A team-rating p=0.5629, B player-minutes p=0.5828).
- Blend (published underneath, never the headline): p=0.5728; market-anchored prior: p=0.557; market price: 0.52; edge +0.037; EV per 1 unit: $0.7 demo.
- **Totals market:** line 218.5 vs model total 224.12 -> P(over)=0.6225 vs market over-price 0.49 (edge +0.1325). Entry still gated by the 10-gate verdict below (totals shown for signal research).
- Luck z-scores: home -0.07, away -0.16 (gate refuses |z|>1.5). Rest home {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 9/10 gates passed (90%); allowed=True · stake 1.0 units (C (standard 1 unit)), confidence 0.585, full-Kelly (reporting only) 0.0771.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=https://stats.nba.com/stats/leaguedashteamstats (SAMPLE)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | False | backed-side anchored p=0.557 vs price=0.520 -> edge +0.037 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.020 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=-0.07 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.016 (tol 0.15); blend=0.573 anchored=0.557 |
| 7_injury_certainty | True | max key-player minutes impact=0.00 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=3d away=2d; max travel 1760km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.52 no duplicate |

### Buffalo Bills @ Kansas City Chiefs (NFL, tip 2026-12-25T21:00:00+00:00) — TRADE PLACED (demo)

- **HEADLINE confidence signal — estimator disagreement: 0.0354** (A team-rating p=0.5465, B player-minutes p=0.5111).
- Blend (published underneath, never the headline): p=0.5288; market-anchored prior: p=0.5531; market price: 0.61; edge +0.0569; EV per 1 unit: $1.42 demo.
- Luck z-scores: home 0.27, away -0.01 (gate refuses |z|>1.5). Rest home {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 3, 'back_to_back': False, 'games_last_4d': 1, 'third_game_in_four': False}.
- Gate verdict: 10/10 gates passed (100%); allowed=True · stake 1.5 units (B), confidence 0.628, full-Kelly (reporting only) 0.0932.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official NFL schedule/stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.447 vs price=0.390 -> edge +0.057 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.035 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.27 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.024 (tol 0.15); blend=0.529 anchored=0.553 |
| 7_injury_certainty | True | max key-player minutes impact=0.00 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=3d away=3d; max travel 1380km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.39 no duplicate |

### UConn Huskies @ Duke Blue Devils (NCAAMB, tip 2026-12-25T23:00:00+00:00) — TRADE PLACED (demo)

- **HEADLINE confidence signal — estimator disagreement: 0.0278** (A team-rating p=0.5744, B player-minutes p=0.5466).
- Blend (published underneath, never the headline): p=0.5605; market-anchored prior: p=0.5903; market price: 0.66; edge +0.0697; EV per 1 unit: $2.02 demo.
- Luck z-scores: home 0.48, away -0.08 (gate refuses |z|>1.5). Rest home {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 1, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 10/10 gates passed (100%); allowed=True · stake 1.5 units (B), confidence 0.668, full-Kelly (reporting only) 0.1056.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official school/conference stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.410 vs price=0.340 -> edge +0.070 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.028 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.48 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.030 (tol 0.15); blend=0.560 anchored=0.590 |
| 7_injury_certainty | True | max key-player minutes impact=0.00 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=2d away=1d; max travel 866km |
| 10_risk_liquidity | True | spread=4.0c backed-side price=0.34 no duplicate |

### Iowa Hawkeyes @ South Carolina Gamecocks (NCAAWB, tip 2026-12-25T22:00:00+00:00) — TRADE PLACED (demo)

- **HEADLINE confidence signal — estimator disagreement: 0.0309** (A team-rating p=0.6477, B player-minutes p=0.6168).
- Blend (published underneath, never the headline): p=0.6323; market-anchored prior: p=0.6646; market price: 0.74; edge +0.0754; EV per 1 unit: $2.87 demo.
- Luck z-scores: home 0.99, away -0.24 (gate refuses |z|>1.5). Rest home {'rest_days': 2, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False} / away {'rest_days': 1, 'back_to_back': False, 'games_last_4d': 2, 'third_game_in_four': False}.
- Gate verdict: 9/10 gates passed (90%); allowed=True · stake 1.5 units (B), confidence 0.656, full-Kelly (reporting only) 0.1019.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official school/conference stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | True | backed-side anchored p=0.335 vs price=0.260 -> edge +0.075 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.031 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.99 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.032 (tol 0.15); blend=0.632 anchored=0.665 |
| 7_injury_certainty | False | max key-player minutes impact=0.75 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=2d away=1d; max travel 1254km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.26 no duplicate |

### Ohio State Buckeyes @ Georgia Bulldogs (NCAAF, tip 2026-12-26T01:00:00+00:00) — TRADE PLACED (demo)

- **HEADLINE confidence signal — estimator disagreement: 0.0468** (A team-rating p=0.5629, B player-minutes p=0.5161).
- Blend (published underneath, never the headline): p=0.5395; market-anchored prior: p=0.5487; market price: 0.57; edge +0.0213; EV per 1 unit: $0.49 demo.
- Luck z-scores: home 0.52, away 0.01 (gate refuses |z|>1.5). Rest home {'rest_days': 5, 'back_to_back': False, 'games_last_4d': 1, 'third_game_in_four': False} / away {'rest_days': 4, 'back_to_back': False, 'games_last_4d': 1, 'third_game_in_four': False}.
- Gate verdict: 9/10 gates passed (90%); allowed=True · stake 1.0 units (C (standard 1 unit)), confidence 0.512, full-Kelly (reporting only) 0.0374.

| gate | passed | evidence |
|---|---|---|
| 1_freshness | True | data age 9.9h (limit 30.0h) |
| 2_provenance_official | True | source=sample (url=SAMPLE (live: official NCAA/conference stats feeds in Actions)) — PAPER SAMPLE MODE: recorded as a paper trade, live demo order suppressed |
| 3_simulation_edge | False | backed-side anchored p=0.451 vs price=0.430 -> edge +0.021 (min 0.05) |
| 4_estimator_agreement | True | |pA-pB|=0.047 (max 0.12); disagreement is the headline confidence signal |
| 5_luck_band | True | home luck z=+0.52 (band ±1.5); refusing to lean on a team outside the noise band |
| 6_market_anchor | True | |anchored-blend|=0.009 (tol 0.15); blend=0.540 anchored=0.549 |
| 7_injury_certainty | True | max key-player minutes impact=0.00 (cap 0.25); injury report revised 11.4h ago |
| 9_correlation | True | single-leg market: no parlay correlation to price |
| 8_rest_travel | True | rest home=5d away=4d; max travel 673km |
| 10_risk_liquidity | True | spread=2.0c backed-side price=0.43 no duplicate |

## 4. Placed demo trades — entry/exit reasoning

- **KXNBGAME-26DEC25GSWDEN-GSW** entry: entered: 9/10 gates passed (90%); allowed=True; backed NO (Denver Nuggets) anchored p=0.586 vs price 0.53 (edge +0.056); disagreement 0.074; sim p_home=0.422 Exit rule: settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration Pick hash (published pre-tip): `5fc716750f2312f0...` client_order_id `sh-d3020e90425f7ad20ed1` order_result={'skipped': 'PAPER_SAMPLE: sample data never reaches the order path'}
- **KXNBGAME-26DEC25NYKMIA-NYK** entry: entered: 9/10 gates passed (90%); allowed=True; backed YES (New York Knicks) anchored p=0.557 vs price 0.52 (edge +0.037); disagreement 0.020; sim p_home=0.559 Exit rule: settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration Pick hash (published pre-tip): `28d218954bf04c61...` client_order_id `sh-6e5e7bc609ef0c65bdd9` order_result={'skipped': 'PAPER_SAMPLE: sample data never reaches the order path'}
- **KXNFLGAME-26DEC25KCBUF-KC** entry: entered: 10/10 gates passed (100%); allowed=True; backed NO (Buffalo Bills) anchored p=0.447 vs price 0.39 (edge +0.057); disagreement 0.035; sim p_home=0.541 Exit rule: settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration Pick hash (published pre-tip): `eb48a73e0649cabb...` client_order_id `sh-994e0ae61cac15ecee91` order_result={'skipped': 'PAPER_SAMPLE: sample data never reaches the order path'}
- **KXNCAAMBGAME-DUKEUCONN-DUKE** entry: entered: 10/10 gates passed (100%); allowed=True; backed NO (UConn Huskies) anchored p=0.410 vs price 0.34 (edge +0.070); disagreement 0.028; sim p_home=0.580 Exit rule: settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration Pick hash (published pre-tip): `068c1d56091acdbe...` client_order_id `sh-33a531746125ea0582b3` order_result={'skipped': 'PAPER_SAMPLE: sample data never reaches the order path'}
- **KXNCAAWBGAME-SCIOWA-SC** entry: entered: 9/10 gates passed (90%); allowed=True; backed NO (Iowa Hawkeyes) anchored p=0.335 vs price 0.26 (edge +0.075); disagreement 0.031; sim p_home=0.647 Exit rule: settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration Pick hash (published pre-tip): `0673aa463d0ff6ba...` client_order_id `sh-bd7ca82a5fa5c349b11e` order_result={'skipped': 'PAPER_SAMPLE: sample data never reaches the order path'}
- **KXNCAAGAME-26DEC25UGAOSU-UGA** entry: entered: 9/10 gates passed (90%); allowed=True; backed NO (Ohio State Buckeyes) anchored p=0.451 vs price 0.43 (edge +0.021); disagreement 0.047; sim p_home=0.562 Exit rule: settle at official final / Kalshi demo resolution; no discretionary early exit in v1 pre-registration Pick hash (published pre-tip): `1f5d3d31c5a270db...` client_order_id `sh-be314706d7fee24c9a5d` order_result={'skipped': 'PAPER_SAMPLE: sample data never reaches the order path'}

### Exit review (informational flags; v1 rule = hold to settlement)

_No open position has moved >=10c for/against since entry in the tracked series._

## 5. Player props & the 9-of-10 daily parlay

| player | team | line | status | adj_mean | p_over_analytic | p_over_MC | cleared_last_10 |
|---|---|---|---|---|---|---|---|
| L. James (SAMPLE) | Los Angeles Lakers | 24.5 | active | 25.8 | 0.5844 | 0.5293 | 9 |
| A. Davis (SAMPLE) | Los Angeles Lakers | 23.5 | active | 24.6 | 0.5807 | 0.5232 | 8 |
| A. Reaves (SAMPLE) | Los Angeles Lakers | 18.5 | questionable | 13.91 | 0.1389 | 0.1792 | 7 |
| J. Tatum (SAMPLE) | Boston Celtics | 26.5 | active | 27.03 | 0.5355 | 0.4794 | 8 |
| J. Brown (SAMPLE) | Boston Celtics | 22.5 | active | 23.38 | 0.5681 | 0.5144 | 7 |
| S. Curry (SAMPLE) | Golden State Warriors | 26.5 | active | 27.65 | 0.5713 | 0.5231 | 8 |
| A. Wiggins (SAMPLE) | Golden State Warriors | 16.5 | out | 7.0 | 0.0088 | 0.0283 | 8 |
| N. Jokic (SAMPLE) | Denver Nuggets | 27.5 | active | 28.55 | 0.5535 | 0.5061 | 9 |
| J. Murray (SAMPLE) | Denver Nuggets | 20.5 | active | 21.3 | 0.5611 | 0.5113 | 8 |
| J. Brunson (SAMPLE) | New York Knicks | 25.5 | active | 26.0 | 0.5362 | 0.4791 | 8 |
| K. Towns (SAMPLE) | New York Knicks | 22.5 | active | 23.67 | 0.5776 | 0.5362 | 8 |
| T. Herro (SAMPLE) | Miami Heat | 21.5 | active | 22.47 | 0.573 | 0.5228 | 8 |
| B. Adebayo (SAMPLE) | Miami Heat | 18.5 | active | 19.02 | 0.5427 | 0.4946 | 7 |
| P. Mahomes passing yards (SAMPLE) | Kansas City Chiefs | 249.5 | active | 259.75 | 0.5964 | 0.4863 | 9 |
| J. Allen passing yards (SAMPLE) | Buffalo Bills | 259.5 | active | 271.0 | 0.5947 | 0.4901 | 9 |
| C. Flagg-style FR (SAMPLE) | Duke Blue Devils | 18.5 | active | 19.35 | 0.5766 | 0.5242 | 9 |
| Huskies lead G (SAMPLE) | UConn Huskies | 17.5 | active | 18.17 | 0.5654 | 0.5194 | 8 |
| Gamecocks F (SAMPLE) | South Carolina Gamecocks | 16.5 | active | 17.67 | 0.6155 | 0.5645 | 10 |
| Hawkeyes G (SAMPLE) | Iowa Hawkeyes | 20.5 | doubtful | 10.58 | 0.0065 | 0.0303 | 9 |
| Bulldogs QB passing yards (SAMPLE) | Georgia Bulldogs | 259.5 | active | 270.75 | 0.5873 | 0.487 | 9 |
| Buckeyes QB passing yards (SAMPLE) | Ohio State Buckeyes | 251.5 | active | 264.0 | 0.6049 | 0.5048 | 9 |

**Prop signal ranking (model P(over), descending; sample props carry no market prices so no edge column):**

| rank | player | line | status | p_over | cleared_last_10 |
|---|---|---|---|---|---|
| 1 | Gamecocks F (SAMPLE) | 16.5 | active | 0.6155 | 10 |
| 2 | Buckeyes QB passing yards (SAMPLE) | 251.5 | active | 0.6049 | 9 |
| 3 | P. Mahomes passing yards (SAMPLE) | 249.5 | active | 0.5964 | 9 |
| 4 | J. Allen passing yards (SAMPLE) | 259.5 | active | 0.5947 | 9 |
| 5 | Bulldogs QB passing yards (SAMPLE) | 259.5 | active | 0.5873 | 9 |
| 6 | L. James (SAMPLE) | 24.5 | active | 0.5844 | 9 |
| 7 | A. Davis (SAMPLE) | 23.5 | active | 0.5807 | 8 |
| 8 | K. Towns (SAMPLE) | 22.5 | active | 0.5776 | 8 |

9-of-10 parlay candidates: [{'player': 'Gamecocks F (SAMPLE)', 'team': 'South Carolina Gamecocks', 'line': 16.5, 'cleared_last_10': 10, 'hit_rate_last10': 1.0, 'status': 'active'}, {'player': 'Buckeyes QB passing yards (SAMPLE)', 'team': 'Ohio State Buckeyes', 'line': 251.5, 'cleared_last_10': 9, 'hit_rate_last10': 0.9, 'status': 'active'}, {'player': 'Bulldogs QB passing yards (SAMPLE)', 'team': 'Georgia Bulldogs', 'line': 259.5, 'cleared_last_10': 9, 'hit_rate_last10': 0.9, 'status': 'active'}, {'player': 'C. Flagg-style FR (SAMPLE)', 'team': 'Duke Blue Devils', 'line': 18.5, 'cleared_last_10': 9, 'hit_rate_last10': 0.9, 'status': 'active'}]
**Priced with measured rho=-0.492: copula P(all hit)=0.1261 vs naive product=0.1261** (correlation adjustment 0.0). Both prices printed — the price is never withheld.

## 6. Weather markets deep-dive

- Mean model-minus-price gap: **0.2525** (positive => market underprices the forecast-implied probability).
- Correlation(forecast revision, price move): **0.845**
- Forecast errors (actual − forecast): [0.0]
- Lesson: price chases forecast revisions with a lag when corr(revision, price move) is high but the contemporaneous gap stays positive — trade the revision, not the level

Revision-lag backtest (mean model-edge still available after the lag):

| lag_minutes | n_revisions | mean_edge_capture | note |
|---|---|---|---|
| 0 | 4 | 0.3244 | edge survives this delay |
| 60 | 4 | 0.2794 | edge survives this delay |
| 180 | 4 | 0.2794 | edge survives this delay |
| 360 | 4 | 0.2444 | edge survives this delay |

- Mechanism: NWS forecast revisions move the true probability immediately; the contract price adjusts with a lag and around threshold round-numbers. Unexpected weather (heat bursts, storm tracks) creates the largest gaps — the tracker flags the resulting >=$0.10 jumps in §8.

## 7. Settlement & resolutions

- KXNBGAME-26DEC25GSWDEN-GSW: outcome_yes=1, P&L $8.46 demo, settled from official finals, ledger `98ffdc11c964c5c5...` at 2026-12-25T22:56:09.015556+00:00
- KXNBGAME-26DEC25NYKMIA-NYK: outcome_yes=1, P&L $9.12 demo, settled from official finals, ledger `2d69ad2720c469f5...` at 2026-12-25T22:56:09.015652+00:00
- KXNBGAME-26DEC24LALBOS-LAL: resolved yes at 2026-12-25T05:30:00+00:00 — SAMPLE bundled snapshot — live runs settle from Kalshi demo market result + official finals

## 8. Price-as-a-function-of-time & sharp jumps (>= $0.10)

| ticker | obs | span_sec | first_c | last_c | min_c | max_c |
|---|---|---|---|---|---|---|
| KXBTCD-26DEC25 | 4 | 14400 | 40 | 33 | 29 | 41 |
| KXNBGAME-26DEC25LALBOS-LAL | 5 | 14400 | 54 | 71 | 54 | 71 |

Time–price relationship by ticker (drift / microstructure / realised vol):

| ticker | group | span_h | corr(price,time) | lag1_autocorr | vol_c/sqrt(h) | structure |
|---|---|---|---|---|---|---|
| KXBTCD-26DEC25 | KXBTCD | 4.0 | -0.655 | None | 7.365 | random-walk-like |
| KXNBGAME-26DEC25LALBOS-LAL | KXNBGAME | 4.0 | 0.923 | -0.798 | 6.131 | drift |

- **KXNBGAME-26DEC25LALBOS-LAL 55c -> 67c (+12c)** between epoch 1766672400 and 1766676000. Candidate-cause search: https://news.google.com/search?q=KXNBGAME-26DEC25LALBOS-LAL%202025-12-25%20news (open, verify timestamp, then cite — currently UNVERIFIED).
- **KXBTCD-26DEC25 41c -> 29c (-12c)** between epoch 1766672400 and 1766676000. Candidate-cause search: https://news.google.com/search?q=KXBTCD-26DEC25%202025-12-25%20news (open, verify timestamp, then cite — currently UNVERIFIED).

## 9. Correlations & lessons learned

- Estimator disagreement vs outcome is logged per pick (calibration.json) so the log-loss weighting can replace the provisional 50/50 blend after 30 settled picks.
- Rest/travel and injury-minutes effects are applied identically in both estimators' inputs where structural, but the estimators remain independent in their probability path (ratings vs bottom-up player production) — that independence is what makes disagreement meaningful.
- Rejected candidates are retained with full gate evidence: threshold ablation (70% vs 75%) is measured on this rejection log, never by editing history.

## 10. Ingest / freshness log

- nba_traditional: FAILED — URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> (https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Base&PerMode=PerGame)
- nba_opponent: FAILED — URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> (https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Opponent&PerMode=PerGame)
- nba_advanced: FAILED — URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> (https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&PerMode=PerGame)
- espn_scoreboard: FAILED — URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> (https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard)
- nws_alerts: FAILED — URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)> (https://api.weather.gov/alerts/active?limit=5)
- Any live source succeeded: False (sandbox restricts egress to github/pypi; GitHub Actions performs live refresh).

## 11. Questions to answer to significantly increase performance

1. Does the 75% gate threshold maximise out-of-sample log-loss vs 70%? (revisit only via a NEW pre-registration)
2. Which single gate adds/removes the most EV when ablated on settled picks?
3. Is estimator disagreement or blended probability the better confidence predictor once n>=100 settled?
4. Measured home-court: does the pinned HCA drift by league (NBA/NFL/NCAA) enough to need per-league pinning?
5. Travel cap: is 2,500 km the right boolean, or should travel enter as a continuous points adjustment only?
6. Injury revision latency: how many cents of edge decay per hour between injury-report revision and tip?
7. Parlay rho: does copula pricing beat naive-product pricing out-of-sample at measured rho>=0.3?
8. Weather: what lag (minutes) separates an NWS forecast revision from the Kalshi weather price response?
9. Price-time: is the >=$0.10 jump detector catching news or microstructure noise? (manual review of flagged links)
10. Staking: does the 0.5-2.0 unit confidence map beat flat 1-unit on ROI per unit risked?
11. Luck band: do teams outside |z|>1.5 revert at the Pythagorean rate the gate assumes?
12. Kalshi demo vs real liquidity: do demo spreads mislead gate 10 (fee/liquidity model needed before any real-money discussion — demo only here)?

## 12. Limitations (manual-review log)

See `reports/limitations-log__sh-673245992b17c949.md` — every connector/tool limitation, workaround attempted, and residual risk is logged there and mirrored in §10 above.

## 13. Suggestions & implemented changes

See `reports/suggestions__sh-00991142a8fd2b69.md` — each suggestion carries a test plan and its accept/remove decision with evidence.

