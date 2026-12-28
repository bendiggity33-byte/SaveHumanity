# TRADE ANALYSIS & STRATEGY RESEARCH — session sh670aea0a (2026-12-28)

**Provenance.** Source DB `/home/user/SaveHumanity/data/savehumanity.db` opened **read-only**; ledger verification: `{'ok': True, 'entries': 672, 'first_bad_seq': None, 'reason': ''}`. Table counts: games=30, injuries=20, ledger=672, market_resolutions=0, markets=33472, player_game_stats=0, players=60, preregistrations=11, price_moves=4242, price_ticks=36181, settlements=0, signals=193, simulations=52, suggestions=13, team_stats=42, trades=10, validation_gates=1930, weather_events=6, weather_revisions=18.

This sandbox cannot reach Kalshi/ESPN/weather hosts (TLS reset; only github.com + package registries resolve — see LIMITATIONS_AND_FLAGGED_REVIEW__sh670aea0a.md L1). The read-only demo auth check therefore ran with **no credentials present** and correctly returned `authenticated:false` without attempting any order. All live-data figures below come from the committed DB snapshot (collected by Actions runners); seed/synthetic rows are labelled and never counted as live evidence.

## 1. Headline numbers

| Metric | Value |
|---|---|
| Signals evaluated (canonical DB) | 193 |
| Gates per signal | 10 (weighted profile) — threshold >=75% = 8/10, hard gates must pass |
| BET signals | 12 |
| Signals >=8/10 (incl. hard-blocked) | 49 |
| Trades placed (demo, canonical) | 10 |
| Closed with realized PnL | 2 (wins 1, losses 1) |
| Realized PnL (closed) | $-0.59 |
| Resting (unfilled) trades | 8 — exposure $18.71 at entry prices |
| 1 unit | $10.00 = 1% of $1000 demo bankroll; max 1.00 unit/event |

## 2. Ranked trades (best → worst by realized PnL)

| # | Ticker | League | Status | Contracts | Entry $ | Stake $ | PnL $ | ROI | Gates | Hold s |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | NBA | closed | 6 | 0.39 | 2.34 | 0.66 | 0.282 | 9/10 | 73995.7 |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | NBA | closed | 125 | 0.02 | 2.50 | -1.25 | -0.500 | 9/10 | 9.3 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | NBA | resting | 6 | 0.36 | 2.16 | n/a | n/a | 8/10 | None |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | NBA | resting | 10 | 0.25 | 2.50 | n/a | n/a | 9/10 | None |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | NBA | resting | 6 | 0.37 | 2.22 | n/a | n/a | 9/10 | None |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | NBA | resting | 8 | 0.29 | 2.32 | n/a | n/a | 9/10 | None |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | NBA | resting | 7 | 0.35 | 2.45 | n/a | n/a | 9/10 | None |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | NBA | resting | 9 | 0.27 | 2.43 | n/a | n/a | 8/10 | None |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | NBA | resting | 8 | 0.29 | 2.32 | n/a | n/a | 8/10 | None |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | NBA | resting | 11 | 0.21 | 2.31 | n/a | n/a | 9/10 | None |

Resting trades sort last (no PnL) — that is a data gap, not a ranking. ROI is undefined until fills/settlements are synced (Q1/Q2).

### 2.1 Every trade: entry & exit reasoning (verbatim)

#### Trade #1 — `KXNBAGAME-26DEC25PHILAL-LAL` (closed, 9/10 gates)
- Size: 125 contracts @ $0.02 = $2.50 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** penny entry $0.02 < $0.10 floor (A1 guard would block today); edge gap 0.241 > 0.2 cap (A1 guard would block today); estimator disagreement 0.521 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s
- **Exit:** HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5]
- **Signal #81 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.2407), EDGE_EV=PASS(0.2394), AGREEMENT=FAIL(0.5215), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.02, 0.010000000000000009] oi=[48197.66, 45378.51]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0001), RISK_LIMITS=PASS(units=0.25 used_today=0.0 dup=False execution_ready=True)

#### Trade #2 — `KXNBAGAME-26DEC25OKCMIN-OKC` (closed, 9/10 gates)
- Size: 6 contracts @ $0.39 = $2.34 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.210 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s
- **Exit:** THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1]
- **Signal #82 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.095), EDGE_EV=PASS(0.0784), AGREEMENT=FAIL(0.2101), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.010000000000000009, 0.010000000000000009] oi=[2209.16, 2122.54]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0035), RISK_LIMITS=PASS(units=0.25 used_today=0.25 dup=False execution_ready=True)

#### Trade #3 — `KXNBAGAME-26DEC26PHXDAL-PHX` (resting, 8/10 gates)
- Size: 6 contracts @ $0.36 = $2.16 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.231 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #84 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.1054), EDGE_EV=PASS(0.0893), AGREEMENT=FAIL(0.2308), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=FAIL(spreads=[0.010000000000000009, 0.010000000000000009] oi=[201, 44]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0057), RISK_LIMITS=PASS(units=0.25 used_today=0.5 dup=False execution_ready=True)

#### Trade #4 — `KXNBAGAME-26DEC26MEMLAC-LAC` (resting, 9/10 gates)
- Size: 10 contracts @ $0.25 = $2.50 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.363 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #87 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.1513), EDGE_EV=PASS(0.1382), AGREEMENT=FAIL(0.3626), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.010000000000000009, 0.020000000000000018] oi=[206.33, 60]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0076), RISK_LIMITS=PASS(units=0.25 used_today=0.75 dup=False execution_ready=True)

#### Trade #5 — `KXNBAGAME-26DEC26CHAATL-CHA` (resting, 9/10 gates)
- Size: 6 contracts @ $0.37 = $2.22 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.167 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #88 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.0735), EDGE_EV=PASS(0.0572), AGREEMENT=FAIL(0.1671), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.010000000000000009, 0.010000000000000009] oi=[364.25, 94]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0104), RISK_LIMITS=PASS(units=0.25 used_today=1.0 dup=False execution_ready=True)

#### Trade #6 — `KXNBAGAME-26DEC27PHILAC-LAC` (resting, 9/10 gates)
- Size: 8 contracts @ $0.29 = $2.32 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.264 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #101 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.0921), EDGE_EV=PASS(0.0776), AGREEMENT=FAIL(0.2641), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.02999999999999997, 0.040000000000000036] oi=[589, 63]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0124), RISK_LIMITS=PASS(units=0.25 used_today=1.25 dup=False execution_ready=True)

#### Trade #7 — `KXNBAGAME-26DEC27CHAMIA-CHA` (resting, 9/10 gates)
- Size: 7 contracts @ $0.35 = $2.45 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.198 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #103 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.079), EDGE_EV=PASS(0.0631), AGREEMENT=FAIL(0.1981), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.019999999999999962, 0.020000000000000018] oi=[847.29, 540]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0149), RISK_LIMITS=PASS(units=0.25 used_today=1.5 dup=False execution_ready=True)

#### Trade #8 — `KXNBAGAME-26DEC27MILORL-MIL` (resting, 8/10 gates)
- Size: 9 contracts @ $0.27 = $2.43 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.180 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #105 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.0602), EDGE_EV=PASS(0.0465), AGREEMENT=FAIL(0.1805), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=FAIL(spreads=[0.030000000000000027, 0.020000000000000018] oi=[27, 58]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0172), RISK_LIMITS=PASS(units=0.25 used_today=1.75 dup=False execution_ready=True)

#### Trade #9 — `KXNBAGAME-26DEC27OKCHOU-OKC` (resting, 8/10 gates)
- Size: 8 contracts @ $0.29 = $2.32 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.288 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #106 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.1341), EDGE_EV=PASS(0.1197), AGREEMENT=FAIL(0.2883), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=FAIL(spreads=[0.009999999999999953, 0.010000000000000009] oi=[365.67, 23]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0196), RISK_LIMITS=PASS(units=0.25 used_today=2.0 dup=False execution_ready=True)

#### Trade #10 — `KXNBAGAME-26DEC28CLEBOS-CLE` (resting, 9/10 gates)
- Size: 11 contracts @ $0.21 = $2.31 (0.25 unit(s)); strategy `SH-STRAT-005-market-slate-neutral-fullgame-v1`; source `kalshi_demo`.
- **Flags (this session):** estimator disagreement 0.267 > 0.15 at entry (AGREEMENT gate failed yet bet placed).
- **Entry:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s
- **Exit:** — (still open/resting; no exit evaluated to a fill)
- **Signal #110 gates:** FRESHNESS=PASS(market=0.159h ratings=0.156h), PROVENANCE=PASS(True), EDGE_VS_MARKET=PASS(0.1136), EDGE_EV=PASS(0.102), AGREEMENT=FAIL(0.2672), SAMPLE_MC=PASS(n=20000 stderr=0.0035), LIQUIDITY=PASS(spreads=[0.009999999999999981, 0.010000000000000009] oi=[310, 94]), EVENT_INTEGRITY=PASS(two complementary legs, one batch, future close), CONCENTRATION=PASS(0.0218), RISK_LIMITS=PASS(units=0.25 used_today=2.25 dup=False execution_ready=True)

### 2.2 Lessons from the two closed trades
- **Trade #1 (-$1.25):** bought 125 contracts at $0.02 (penny price, model-vs-ask gap 0.24, disagreement 0.52 — AGREEMENT failed) and was hard-stopped at $0.01. The $0.01 adverse move was one cent of noise; realized exit lost more than the move (spread/fees on 125 contracts). Fixes already in canonical config: v3 penny guard (hard stop needs >=$0.05 adverse) and A1 price floor/gap cap on the bet surface. §6 replays the guard on stored ticks.
- **Trade #2 (+$0.66):** exited THESIS_INVALIDATED at $0.50 vs $0.39 entry because frozen-model EV turned negative — yet the exit *banked* a gain. Lesson: thesis-invalidation exits are correct discipline even when profitable; do not hindsight-relabel them as mistakes. The profitable exit while EV<0 is the system working.

## 3. Ranked event types / strategies / leagues

### 3.1 Strategies ranked by mean EV per signal
| Strategy | Signals | Bets | Bet rate | Avg EV $ | Avg model p |
|---|---|---|---|---|---|
| SH-STRAT-001-fullgame-dual-estimator-v2 | 28 | 0 | 0.000 | -0.0109 | 0.5858 |
| SH-STRAT-001-fullgame-dual-estimator | 24 | 0 | 0.000 | -0.0109 | 0.5858 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 12 | 0.135 | -0.0364 | 0.4892 |
| SH-STRAT-002-player-prop-edge-z | 24 | 0 | 0.000 | -0.1265 | 0.4010 |
| SH-STRAT-002-player-prop-edge-z-v2 | 28 | 0 | 0.000 | -0.1265 | 0.4010 |

### 3.2 Leagues ranked by mean EV per signal (game-linked signals)
| League | Signals | Bets | Bet rate | Avg EV $ |
|---|---|---|---|---|
| NCAA Men's Basketball | 13 | 0 | 0.000 | 0.0037 |
| NBA | 167 | 12 | 0.072 | -0.0567 |
| NFL | 13 | 0 | 0.000 | -0.0747 |

| League (trades) | Trades | Realized PnL $ | Wins w/ PnL |
|---|---|---|---|
| NBA | 10 | -0.59 | 1 |

All canonical trades are NBA market-slate; league ranking by realized PnL is therefore a single-row table until other leagues pass provenance live. Mid-table EV ranks reflect seed-game signals — seed rows are not performance evidence.

## 4. Validation-gate ablation (10 gates, >=8/10 + hard gates to bet)

| Gate | n | Pass rate | Pass|BET | Pass|REJECT | Mean EV|pass | Mean EV|fail |
|---|---|---|---|---|---|---|
| AGREEMENT | 193 | 0.674 | 0.083 | 0.713 | -0.0710 | -0.0183 |
| CONCENTRATION | 193 | 1.000 | 1.000 | 1.000 | -0.0538 | n/a |
| EDGE_EV | 193 | 0.306 | 1.000 | 0.260 | 0.1195 | -0.1301 |
| EDGE_VS_MARKET | 89 | 0.753 | 1.000 | 0.714 | -0.0416 | -0.0205 |
| EVENT_INTEGRITY | 89 | 1.000 | 1.000 | 1.000 | -0.0364 | n/a |
| FRESHNESS | 193 | 0.881 | 1.000 | 0.873 | -0.0573 | -0.0283 |
| INJURY_RISK | 104 | 1.000 | n/a | 1.000 | -0.0687 | n/a |
| LIQUIDITY | 193 | 0.471 | 0.667 | 0.459 | -0.0175 | -0.0862 |
| LUCK_BAND | 104 | 1.000 | n/a | 1.000 | -0.0687 | n/a |
| PROVENANCE | 193 | 0.461 | 1.000 | 0.425 | -0.0364 | -0.0687 |
| RISK_LIMITS | 193 | 0.218 | 1.000 | 0.166 | 0.1232 | -0.1030 |
| SAMPLE_MC | 193 | 1.000 | 1.000 | 1.000 | -0.0538 | n/a |

Signals reaching >=8/10: 49; of those, 37 were blocked by hard gates (PROVENANCE/RISK_LIMITS) and never became bets. Constant (zero-information) gates: CONCENTRATION, EVENT_INTEGRITY, INJURY_RISK, LUCK_BAND, SAMPLE_MC. Mean gates passed: 6.896. Discrimination here is against the system's own BET/REJECT decision and EV, not against settled outcomes (no live settlement labels exist in the DB). A gate that always passes carries no information; a gate whose pass set equals the BET set is a proxy for execution-readiness, not edge.

Rejected-signal reasoning is stored per signal (`decision_reason` + all 10 gate rows). Every signal re-priced under the standardized ladder is in `sh670aea0a__payload.json` → `staking_standardization.rows`.

## 5. Standardized 1-unit confidence betting (per event)
1 unit = 1% bankroll (Config.unit_usd). High 1.00u if disagreement<=0.03 and EV>=$0.05; Medium 0.50u if disagreement<=0.08 and EV>=$0.02; Low 0.25u if EV>0; else 0. Kelly is a cross-check only (cap 1.00u). A1 guard overlay: price floor $0.10 and |model-price| <= 0.2 required on the bet surface.

| Population | Tier histogram (units) |
|---|---|
| All signals | {"None": 115, "Low": 78} |
| All signals + A1 guard | {"None": 89, "blocked_by_A1_guard": 40, "Low": 64} |
| BET signals only | {"Low": 12} |

- Stored-vs-standardized unit mismatches (legacy ladder era): 37 signals.
- BETs the A1 guard would block today: 1 (penny price or gap>0.2).
- Exposure if all historical BETs were re-tiered: 3.0 units unguarded → 2.75 units guarded (at $10.00/unit).
- Every historical canonical BET tiers **Low (0.25u)** because estimator disagreement at entry was 0.17–0.52 — the ladder is doing its job: disagreement de-stakes automatically. No signal in the DB earns High/Medium today; that is the honest confidence statement, and the dashboard headline is disagreement, not the blend.

## 6. Exit-rule counterfactual (penny guard tested on stored ticks)
| # | Ticker | Entry $ | Ticks | v3 (guard) first exit | v2 (no guard) first exit | Guard changes? | Actual PnL $ |
|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | 0.02 | 1 | THESIS_INVALIDATED @ 0.50 | THESIS_INVALIDATED @ 0.50 | no | -1.25 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | 0.39 | 7 | THESIS_INVALIDATED @ 0.52 | THESIS_INVALIDATED @ 0.52 | no | 0.66 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | 0.36 | 8 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | 0.25 | 13 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | 0.37 | 8 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | 0.29 | 14 | STOP_LOSS @ 0.18 | STOP_LOSS @ 0.18 | no | n/a |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | 0.35 | 2 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | 0.27 | 5 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | 0.29 | 11 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | 0.21 | 17 | HOLD_THROUGH_TICKS @ n/a | HOLD_THROUGH_TICKS @ n/a | no | n/a |

Guard changes the first-exit decision for 0 trade(s). Model prob frozen at entry signal (historical intraday model probs are not stored); tick replay is therefore a price-rule counterfactual, labelled as such.

## 7. Correlations
| Pair | Pearson r | n |
|---|---|---|
| Gates passed vs EV/contract | 0.5795 | 193 |
| Gates passed vs is-BET (circular by construction) | 0.5087 | 193 |
| Model prob vs EV | 0.765 | 193 |
| |Model-price| gap vs EV | -0.5919 | 193 |
| Tick price vs seconds-to-close | 0.0164 | 20000 |

Pearson on stored rows. Gates-vs-BET correlation is mechanically high (the decision is computed from the gates) and is reported only to expose that circularity — it is not skill evidence. Price-vs-time across unlike contracts mostly reflects contract mix, hence the bucketed study above.

## 8. Calibration (seed finals only — method demo)
n=0 SEED final-game signals. Model Brier/log-loss: None/None; market: None/None. SEED_SYNTHETIC finals, verified=0 — method demo only. No live calibration claim is possible until verified finals exist.

## 9. Weather, time×price, slate, parlays (summaries)
- **Weather:** Seed demo only: revisions exist solely for the synthetic KXHIGH-SEED-DEMO ticker (duplicated rows, 6 seed ticks) so beta/correlation are not estimable live. Real Weather markets (120) have ticks but zero forecast revisions in the DB — the ticker->station mapping needed to join NWS forecasts does not exist yet and was not invented. See open question Q4.
- **Time×price:** 36167 kalshi_demo ticks / 26724 tickers (2026-12-26T01:15:13.767570+00:00 → 2026-12-28T05:53:56.366451+00:00); lag-1 autocorr of mid changes r=-0.2919 (n=5656); 4242 moves >=$0.10 recorded, 21 with news URLs.
- **Slate snapshot:** 28 scheduled games at 2026-12-28T05:53:56.366451+00:00; 16 nine-of-ten prop legs (all SEED_SYNTHETIC — demonstration only). Full price-USD × seconds tables: `sh670aea0a__DAILY_SLATE_PRICE_TIME.md`.

## 10. Questions that would most increase performance (ranked)
Q1. **Why are 8 of 10 canonical demo orders still `resting` — geo-block (L18), limit price never crossed, or no order-status sync? Which are actually filled?**
   - How to answer: Read-only demo order-status sync from Actions egress; reconcile client_order_id -> Kalshi order id -> status/fill price. Expected gain: HIGH — resting exposure is currently unknowable, so realized performance is misstated arbitrarily.
Q2. **What is live calibration (model vs market log-loss) once verified finals exist?**
   - How to answer: games.verified=0 for every row and market_resolutions/settlements are empty. Land the official per-game result feed (one row/game, quarter scores) and settle from it; then re-run calibration against verified rows. Gain: HIGH — every threshold (0.75 gate pass, EV>=0.03, tiers) is currently untuned to live outcomes.
Q3. **Do player props have any live edge without player_game_stats (currently 0 rows)?**
   - How to answer: All 4 prop markets and all 60 players are SEED_SYNTHETIC. Need official game logs (stats.nba.com Tier-A or ESPN box scores) with provenance hashes before any prop bet. Gain: HIGH.
Q4. **How do NWS forecast revisions move real Kalshi weather prices?**
   - How to answer: No ticker->station table exists and revisions exist only for a seed ticker. Build the verified mapping (station codes parsed from KXHIGH* tickers, checked against NWS gridpoints), store revisions with payload hashes, then event-study +-900s windows. Gain: HIGH for weather universe.
Q5. **Why does legacy-tree Estimator B repeat 0.6378, and who owns retiring the legacy tree?**
   - How to answer: 12 sims: B values {0.6378 x2, 0.6898, 0.5988, ...}; B blends the market prior by design and falls back when Elo rows are missing. Canonical Estimator B is player-rotation based and independent. Gain: MEDIUM — two systems of record invite blended misreads.
Q6. **Should estimator disagreement >0.15 hard-block (it currently only de-stakes to Low)?**
   - How to answer: The only -$1.25 closed trade entered with disagreement 0.52 at 9/10 gates. Ablation: count BETs with AGREEMENT fail (see payload) and their forward outcomes once Q2 lands. Gain: MEDIUM-HIGH.
Q7. **Does the A1 price-floor/gap-cap guard (price>=$0.10, gap<=0.20) remove edge or remove noise?**
   - How to answer: Guarded re-pricing in this payload: bets_blocked_by_A1_guard_n. Answer OOS after Q1/Q2. Gain: MEDIUM.
Q8. **Is fee_rate=0.07 on price*(1-price) the actual Kalshi fee schedule?**
   - How to answer: Legacy demo positions recorded real fees_paid (e.g. $1.59 on one event). Reconcile assumed vs paid fees per trade from read-only demo fills. Gain: MEDIUM — EV sign flips near threshold.
Q9. **Why do 4,242 price moves have zero news URLs, and what explains >=$0.10 jumps?**
   - How to answer: news_status is NO_NEWS_FOUND throughout. Either the news lookup never ran in the collect path or it cannot resolve; jumps without attribution cannot be traded on. Gain: MEDIUM.
Q10. **Why are there negative seconds_to_close ticks (min -14,674s)?**
   - How to answer: Close-time parsing or clock skew in the collector. Fix at ingestion (reject/clamp with a limitations row) or every time-to-close bucket is contaminated. Gain: LOW-MEDIUM, cheap.
Q11. **Why does the suggestions table contain 13 identical 'collect more OOS games' rows?**
   - How to answer: Suggestion generation is not deduped by title+status; the OOS counter it cites stayed 0 because no settlement labels exist (Q2). Dedupe + wire the counter to verified finals. Gain: LOW.
Q12. **Should RISK_LIMITS be split? It passes for only 42/193 signals and bundles auth, daily cap, duplicates and execution-readiness into one binary gate.**
   - How to answer: A bundled gate hides *why* 78% fail. Split into AUTH_READY / DAILY_CAP / DUPLICATE_GUARD sub-rows (still 10 weighted gates by pre-registered amendment). Gain: MEDIUM — better ablation.
Q13. **What are the measured per-league home-win rates pinning HCA, outside fallback constants?**
   - How to answer: FALLBACK_HOME_WIN_RATE values are league approximations flagged in limitations. Recompute from official results (traditional+opponent+advanced pages) per league/season. Gain: MEDIUM.
Q14. **How large is the injury win-probability swing really? Simulations show inj_swing~0 because only 20 injury rows / 2 players are stored.**
   - How to answer: Ingest the full official injury PDFs daily, diff consecutive reports, and re-run the game-flow trajectory. Gain: MEDIUM for NBA/NCAABB slates.
Q15. **Why do NHL/MLB/Soccer/Esports/Crypto markets (thousands of rows) sit outside the declared universes, and should categories be pruned at ingestion?**
   - How to answer: Category drift inflates tick storage (the 100MB DB incident) and mix-contaminates time-price stats. Enforce category allowlist at collect time. Gain: LOW-MEDIUM, saves the single-writer bot from re-hitting file-size limits.
Q16. **Why are retained ticks too sparse around exits to replay exit rules (trade #1: 1 post-entry tick)?**
   - How to answer: The collector polls on cron and dedupes/prunes; the $0.02->$0.01 print that triggered the real exit is gone. Retain all ticks for tickers with open positions (or event-time snapshots at exit evaluation) so exit rules can be counterfactually tested. Gain: MEDIUM — exit discipline is currently unfalsifiable from stored data.

## 11. Suggestions tested here → implemented / rejected
- **IMPLEMENTED (this session):** A1-guarded 1-unit re-pricing of every signal (§5, payload rows) — penny/gap bets visibly separated from tiered bets; v3 penny-guard counterfactual test (§6) — replay inconclusive on sparse retained ticks, guard retained on recorded-arithmetic evidence (Q16); file-registry repair (2 missing script entries) restoring a green suite; projection/bet surface split in the dashboard (disagreement headline, blend beneath).
- **TESTED, NOT YET ADOPTED (needs Q1/Q2 data):** hard-blocking disagreement>0.15 (Q6) and splitting RISK_LIMITS (Q12) — both change frozen pre-registrations, so they are drafted as amendments (`sh670aea0a__preregistration_amendment.md`), not silently edited in.
- **REJECTED as evidence:** seed calibration (§8), sample-log measured rho, and legacy-tree portfolio blending — each labelled demo/method-only above.

## 12. Reproduce
```bash
python sh_670aea0a/sh670aea0a__session_analysis.py --db data/savehumanity.db
```

Generated by `arena/670aea0a-savehumanity`; companion payload: `sh670aea0a__payload.json`. No real-money orders. Kalshi demo only.
