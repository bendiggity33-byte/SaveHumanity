# TRADE ANALYSIS & STRATEGY RESEARCH — SESSION 2026-12-28 (sh2b67ba44)

_Generated 2026-12-28T00:32:15Z UTC by `savehumanity/session_analysis__sh2b67ba44.py` (session arena/2b67ba44-savehumanity, claim https://github.com/bendiggity33-byte/SaveHumanity/issues/201). Sources: canonical DB `data/savehumanity.db` (opened read-only), hash-chained ledger `data/h8bfe51cf408__trade_ledger.json`, Kalshi DEMO public snapshot `data/session_snapshot_2026-12-28__sh2b67ba44.json`. **Demo account only — no real-money orders.**_

> **Two books, never blended.** (A) The DB/demo book: 10 Kalshi-demo orders with real demo `kalshi_order_id`s. (B) The hash-chained ledger book: pick_hash/trade/settlement entries settled from ESPN finals. They are reported side by side; any future merge needs an explicit reconciliation.

> **Provenance warning.** Seed-synthetic games/players are fictional (projections only, provenance gate fails by design). Kalshi-demo-sourced rows are real market quotes/orders on the demo host.

## 1. Portfolio headline (DB/demo book)

- Trades placed (demo): **10** · closed: **2** · resting: 8
- Realized PnL (closed only): **$-0.59** on $4.84 staked → ROI **-12.2%** (n=2 — small-n, do not annualize)
- Open exposure at entry cost: **$18.71** · All stakes are the standardized 0.25-unit Low tier (1 unit = $10 = 1% of $1,000 demo bankroll; max 1.0 unit/event)
- ⚠️ **7 resting trade(s) are past their game date** (settlement/exit sweep overdue in this DB snapshot): KXNBAGAME-26DEC26PHXDAL-PHX, KXNBAGAME-26DEC26MEMLAC-LAC, KXNBAGAME-26DEC26CHAATL-CHA, KXNBAGAME-26DEC27PHILAC-LAC, KXNBAGAME-26DEC27CHAMIA-CHA, KXNBAGAME-26DEC27MILORL-MIL, KXNBAGAME-26DEC27OKCHOU-OKC. These must be settled from verified finals or exited via the guarded path — never blind-sold while resting/unfilled.
- ⚠️ **Estimator disagreement was the binding concern on every trade:** 10/10 trades failed the AGREEMENT gate (entry disagreement 0.167–0.522) yet were allowed at 8–9/10 under the ≥75% rule. The headline confidence signal (disagreement) and the trade decision currently point in opposite directions — Q3/Q10 must decide whether AGREEMENT becomes a hard gate in a pre-registered v3 or the staking tier (already Low/0.25) is the intended mitigation.
- Ledger book (separate): 12 settlements, PnL $+3.46, 4/12 profitable.

## 2. Every placed trade — reasoning, gates, exit

| # | Ticker | Side | Ctr | Entry $ | Units | Status | PnL $ | ROI | Gates | Placed (UTC) | Held (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | $0.02 | 0.25 | closed | $-1.25 | -50.0% | 9/10 | 2026-12-26T00:45:21Z | 9 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | $0.39 | 0.25 | closed | $+0.66 | 28.2% | 9/10 | 2026-12-26T00:45:21Z | 73996 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | $0.36 | 0.25 | resting | — | — | 8/10 | 2026-12-26T00:45:21Z | open |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | $0.25 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | $0.37 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | $0.29 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | $0.35 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | $0.27 | 0.25 | resting | — | — | 8/10 | 2026-12-26T00:45:21Z | open |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | $0.29 | 0.25 | resting | — | — | 8/10 | 2026-12-26T00:45:21Z | open |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | $0.21 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |

### Trade #1 — KXNBAGAME-26DEC25PHILAL-LAL (closed)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5]
- **Sizing:** 125 contracts × $0.02 = $2.50 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-5e14d7c1bae11646714fbfae` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-789f-b2f1-be0806be0863`.

### Trade #2 — KXNBAGAME-26DEC25OKCMIN-OKC (closed)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1]
- **Sizing:** 6 contracts × $0.39 = $2.34 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-78ca707081117fa91fa9edb3` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7d64-9403-a2857c637592`.

### Trade #3 — KXNBAGAME-26DEC26PHXDAL-PHX (resting)
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s
- **Failed gates:** AGREEMENT, LIQUIDITY — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 6 contracts × $0.36 = $2.16 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-0fd08e05026618ad6ffa1f96` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7550-a24e-027982ff1c8e`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #4 — KXNBAGAME-26DEC26MEMLAC-LAC (resting)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 10 contracts × $0.25 = $2.50 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-e687a5be1caee52bcd76577a` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-76ab-90c1-b37d380d7f03`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #5 — KXNBAGAME-26DEC26CHAATL-CHA (resting)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 6 contracts × $0.37 = $2.22 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-35beec44562110abff47efd0` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7bfc-8b08-1c29b31fa0c2`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #6 — KXNBAGAME-26DEC27PHILAC-LAC (resting)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 8 contracts × $0.29 = $2.32 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-19ed91a3972192bf1e23af77` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7cef-b25c-723c5dc9e442`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #7 — KXNBAGAME-26DEC27CHAMIA-CHA (resting)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 7 contracts × $0.35 = $2.45 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-dcf7b31af62214c959ddb09c` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7e94-8007-39a9caa6a790`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #8 — KXNBAGAME-26DEC27MILORL-MIL (resting)
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Failed gates:** AGREEMENT, LIQUIDITY — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 9 contracts × $0.27 = $2.43 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-2918e4c046e838504fcdd474` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-791f-957d-695e76ff02b6`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #9 — KXNBAGAME-26DEC27OKCHOU-OKC (resting)
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s
- **Failed gates:** AGREEMENT, LIQUIDITY — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 8 contracts × $0.29 = $2.32 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-ae4027725c9ac5930180364c` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-73d9-bade-be3ef2181605`.
- **Concern / next action:** game date has passed but status is still `resting` — reconcile against Kalshi demo order status + verified final before any exit order (see Open Questions Q1).

### Trade #10 — KXNBAGAME-26DEC28CLEBOS-CLE (resting)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** no exit yet — position resting/open; exit rules: hard-stop, thesis-invalidated (EV<0 at current price), or verified settlement.
- **Sizing:** 11 contracts × $0.21 = $2.31 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-7bea3b1072f2eead5f02db10` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-73b0-8d33-0147394c8039`.

### Ledger book settlements (hash-chained, ESPN finals — separate book)

| Ticker (from pick) | Entry $ | Outcome | Final | PnL $ | Settlement stamp |
|---|---|---|---|---|---|
| KXNFLGAME-26DEC25BUFDEN-DEN | 0.265 | no | 20-24 | $-2.39 | 2026-12-26T01:49:56Z via espn |
| KXNCAAFGAME-26DEC26JMUPITT-PITT | 0.285 | no | 17-31 | $-2.28 | 2026-12-26T23:01:06Z via espn |
| KXNBAGAME-26DEC26CHAATL-CHA | 0.335 | yes | 107-111 | $+3.99 | 2026-12-26T23:01:06Z via espn |
| KXNCAAFGAME-26DEC26ILLUNC-UNC | 0.435 | no | 14-35 | $-2.17 | 2026-12-26T23:58:24Z via espn |
| KXNFLGAME-26DEC26CININD-IND | 0.215 | no | 23-41 | $-2.36 | 2026-12-27T01:39:03Z via espn |
| KXNBAGAME-26DEC26INDUTA-UTA | 0.435 | no | 114-118 | $-2.17 | 2026-12-27T01:39:03Z via espn |
| KXNFLGAME-26DEC27NENYJ-NYJ | 0.88 | yes | 34-0 | $+0.24 | 2026-12-27T21:02:21Z via espn |
| KXNFLGAME-26DEC27CARPIT-PIT | 0.405 | no | 6-16 | $-2.43 | 2026-12-27T21:31:44Z via espn |
| KXNFLGAME-26DEC27LACMIA-MIA | 0.325 | no | 20-22 | $-2.27 | 2026-12-27T21:31:44Z via espn |
| KXNFLGAME-26DEC27ARINO-NO | 0.765 | yes | 41-16 | $+0.47 | 2026-12-27T21:31:44Z via espn |
| KXNFLGAME-26DEC27CLEBAL-CLE | 0.395 | no | 23-20 | $-2.37 | 2026-12-27T22:03:36Z via espn |
| KXNBAGAME-26DEC27OKCHOU-OKC | 0.095 | yes | 102-119 | $+17.20 | 2026-12-27T23:25:20Z via espn |

## 3. Rankings — best trades & best event types

### Best closed trades (DB book, by PnL)

| Ticker | Event type | Ctr | Entry $ | PnL $ | ROI |
|---|---|---|---|---|---|
| KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 6 | $0.39 | $+0.66 | 28.2% |
| KXNBAGAME-26DEC25PHILAL-LAL | NBA | 125 | $0.02 | $-1.25 | -50.0% |

### Event types (DB book realized + signal layer)

| Event type | Closed | Open | PnL $ | ROI | Reliable (n≥5)? |
|---|---|---|---|---|---|
| NBA | 2 | 8 | $-0.59 | -12.2% | NO — small n |

Signal layer by league (selection ranking, not profit):

| League | Signals | BETs | Mean EV $/ctr |
|---|---|---|---|
| NBA | 167 | 12 | -0.0567 |
| NFL | 13 | 0 | -0.0747 |
| NCAA Men's Basketball | 13 | 0 | 0.0037 |

Signals total: 193 · BETs: 12 · REJECTs: 181

## 4. Validation gates — funnel, hard blocks, repair counterfactual

Ten canonical gates per event, **≥75% (8/10) required**, hard gates PROVENANCE + RISK_LIMITS must pass regardless. Sports profile: FRESHNESS, PROVENANCE, EDGE_EV, AGREEMENT, LUCK_BAND, SAMPLE_MC, INJURY_RISK, LIQUIDITY, CONCENTRATION, RISK_LIMITS (rest/travel advisory). Gate pass rates and the single-gate repair counterfactual (signals that would become BETs if only that gate flipped):

| Gate | Signals unlocked if only this gate passed | Repair type |
|---|---|---|
| RISK_LIMITS | 56 | data/execution — repairable by ingestion, proven |
| PROVENANCE | 30 | data/execution — repairable by ingestion, proven |
| AGREEMENT | 0 | edge/geometry — DO NOT loosen |
| CONCENTRATION | 0 | data/execution — repairable by ingestion, proven |
| EDGE_EV | 0 | edge/geometry — DO NOT loosen |
| EDGE_VS_MARKET | 0 | edge/geometry — DO NOT loosen |
| EVENT_INTEGRITY | 0 | data/execution — repairable by ingestion, proven |
| FRESHNESS | 0 | data/execution — repairable by ingestion, proven |
| INJURY_RISK | 0 | data/execution — repairable by ingestion, proven |
| LIQUIDITY | 0 | data/execution — repairable by ingestion, proven |
| LUCK_BAND | 0 | edge/geometry — DO NOT loosen |
| SAMPLE_MC | 0 | edge/geometry — DO NOT loosen |

Gate funnel (gates passed → signal count): {5: 8, 6: 62, 7: 74, 8: 41, 9: 7, 10: 1}
Hard-gate blocks: {'PROVENANCE': 104, 'RISK_LIMITS': 151} (a hard-gate failure is a block doing its job, not a bug to loosen — repair only via better data/execution conditions).

## 5. Correlations & calibration checks (signal layer)

| Pair | Pearson r | n |
|---|---|---|
| EV vs gates passed | 0.579 | 193 |
| EV vs price | -0.246 | 193 |
| EV vs estimator disagreement | 0.265 | 54 |
| EV vs seconds to close at signal | -0.187 | 89 |
| abs(model-market) vs disagreement | 0.33 | 54 |

Closed-trade n is too small for ROI correlation claims; the honest test is calibration on settled ledger+DB trades once n≥30 (Q2).

## 6. Price vs time — today's slate (USD + seconds to close)

Stored ticks: 35217 across 26228 tickers, 2026-12-26T01:15:13Z → 2026-12-26T21:20:02Z. ≥$0.10 moves on file: 4231.

Top sports markets by open interest whose **game date (from ticker) is today or later** and close_time ≥ report time (DB snapshot; seconds-to-close computed at generation; past-date/decided games excluded despite their late Kalshi expiration deadlines):

| Ticker | Title | Yes bid $ | Yes ask $ | Last $ | Open int. | Sec to close |
|---|---|---|---|---|---|---|
| KXNCAAFGAME-27JAN01BYUUGA-UGA | Georgia wins | 0.86 | 0.87 | 0.87 | 47902.63 | 592064 |
| KXNCAAFGAME-27JAN01BYUUGA-BYU | BYU wins | 0.13 | 0.14 | 0.14 | 46285.8 | 592064 |
| KXNCAAMBGAME-26DEC28FITFGCU-FGCU | Florida Gulf Coast wins | 0.97 | 0.99 | 0.98 | 44411.4 | 239264 |
| KXNCAAMBGAME-26DEC28FITFGCU-FIT | Florida Tech wins | 0.01 | 0.02 | 0.01 | 43981.97 | 239264 |
| KXNCAAFGAME-27JAN01IOWAND-ND | Notre Dame wins | 0.76 | 0.77 | 0.76 | 6803.41 | 577664 |
| KXNCAAFGAME-27JAN01TEXWAKE-WAKE | Wake Forest wins | 0.37 | 1.0 | 0.38 | 5278.69 | 606464 |
| KXNCAAFGAME-27JAN01IOWAND-IOWA | Iowa wins | 0.24 | 0.25 | 0.25 | 2748.8 | 577664 |
| KXNCAAFGAME-27JAN01TEXWAKE-TEX | Texas wins | 0.0 | 0.63 | 0.61 | 2285.61 | 606464 |
| KXNFLGAME-27JAN03PHISF-SF | San Francisco wins | 0.91 | 0.92 | 0.91 | 1940.93 | 780464 |
| KXNFLGAME-27JAN03PHISF-PHI | Philadelphia wins | 0.08 | 0.09 | 0.09 | 1802.32 | 780464 |
| KXNFLGAME-27JAN03BUFMIA-BUF | Buffalo wins | 0.9 | 0.91 | 0.9 | 1761.89 | 754064 |
| KXNFLGAME-27JAN03BUFMIA-MIA | Miami wins | 0.09 | 0.1 | 0.1 | 1727.81 | 754064 |
| KXNCAAFGAME-26DEC30MIAUTAH-MIA | Miami (FL) wins | 0.5 | 0.51 | 0.51 | 1600.61 | 431864 |
| KXNCAAFGAME-26DEC30MIAUTAH-UTAH | Utah wins | 0.48 | 0.5 | 0.48 | 1112.67 | 431864 |
| KXNFLGAME-27JAN03MINNYJ-MIN | Minnesota wins | 0.62 | 0.66 | 0.65 | 716.26 | 754064 |
| KXNFLGAME-27JAN03DENNE-DEN | Denver wins | 0.6 | 0.62 | 0.62 | 585.2 | 780464 |
| KXNCAAM-SEED-GLKPA | Great Lakes Whitecaps win (SEED synthetic) | 0.64 | 0.68 | 0.66 | 500 | 84464 |
| KXNBAGAME-26DEC29CHIATL-CHI | Chicago wins | 0.33 | 0.35 | 0.36 | 420 | 343664 |
| KXNBAGAME-26DEC28MINDEN-DEN | Denver wins | 0.56 | 0.58 | 0.53 | 419 | 269864 |
| KXNBAGAME-26DEC29MIADAL-DAL | Dallas wins | 0.48 | 0.52 | 0.5 | 401 | 347264 |
| KXNBAGAME-26DEC28NOPTOR-TOR | Toronto wins | 0.6 | 0.63 | 0.64 | 395 | 259064 |
| KXNFLGAME-27JAN02KCLAC-LAC | Los Angeles C wins | 0.2 | 0.21 | 0.2 | 391.48 | 692864 |
| KXNFLGAME-26DEC28NYGDET-NYG | New York G wins | 0.28 | 0.29 | 0.28 | 388.36 | 261764 |
| KXNFLGAME-27JAN02WASJAC-JAC | Jacksonville wins | 0.76 | 0.78 | 0.77 | 373.6 | 680264 |
| KXNFLGAME-26DEC31BALCIN-CIN | Cincinnati wins | 0.73 | 0.74 | 0.72 | 361.1 | 520964 |
| KXNFLGAME-27JAN03PITTEN-TEN | Tennessee wins | 0.44 | 0.48 | 0.44 | 346.09 | 754064 |
| KXNBAGAME-26DEC28CLEBOS-CLE | Cleveland wins | 0.22 | 0.25 | 0.16 | 321 | 260864 |
| KXNFLGAME-26DEC31BALCIN-BAL | Baltimore wins | 0.26 | 0.28 | 0.27 | 254.57 | 520964 |
| KXNFLGAME-27JAN04HOUGB-HOU | Houston wins | 0.33 | 0.35 | 0.32 | 248.74 | 866564 |
| KXNFLGAME-27JAN03DETCHI-DET | Detroit wins | 0.37 | 0.38 | 0.38 | 202 | 766364 |

Seconds-to-close deciles over all stored ticks (mean mid-price and mean absolute tick-to-tick change per decile — volatility should rise as close approaches if time-price decay is real):

| Decile (low→high sec-to-close) | Ticks | Sec-to-close at decile floor | Mean yes_mid $ | Mean |Δtick| $ |
|---|---|---|---|---|
| 1 | 3521 | -14674 | 0.029 | 0.1394 |
| 2 | 3522 | 125051 | 0.1813 | 0.1268 |
| 3 | 3522 | 172779 | 0.2385 | 0.1571 |
| 4 | 3521 | 206054 | 0.3215 | 0.2071 |
| 5 | 3522 | 220165 | 0.14 | 0.1641 |
| 6 | 3522 | 228775 | 0.2 | 0.0825 |
| 7 | 3521 | 244948 | 0.1759 | 0.0849 |
| 8 | 3522 | 337477 | 0.0818 | 0.2542 |
| 9 | 3522 | 420278 | 0.2485 | 0.0276 |
| 10 | 3522 | 910679 | 0.3233 | 0.1223 |

Interpretation: no monotonic time-to-close decay is visible in the stored tick deciles (decile 1 includes post-close ticks with negative seconds-to-close), and the mean |Δtick| is dominated by sparse pre-game sampling — the convergence test (Q5) needs in-game ticks near close, not this far-from-close sample.

Largest ≥$0.10 jumps (news-status column shows whether a source link was attached at detection). ⚠️ The top rows are `from_price=$0.00` initialization artifacts (first tick of a series), not news jumps — jump detectors must exclude series-initialization ticks before news attribution:
| Ticker | Time (UTC) | From $ | To $ | Move $ | News status |
|---|---|---|---|---|---|
| KXNFLRRYDS-26DEC25BUFDEN-DENJCOLEMAN20-45 | 2026-12-25T23:44:31Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBATOTAL-26DEC25PHILAL-208 | 2026-12-25T23:59:33Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNFLREC-26DEC25BUFDEN-BUFKCOLEMAN0-1 | 2026-12-25T23:59:33Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNFLRRYDS-26DEC25BUFDEN-BUFJCOOK4-75 | 2026-12-25T23:59:33Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-1 | 2026-12-26T01:34:43Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-2 | 2026-12-26T02:09:34Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-3 | 2026-12-26T02:23:41Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNFLRRYDS-26DEC25LARSEA-SEAEWILSON23-56 | 2026-12-26T02:23:42Z | 0.0 | 0.995 | 0.995 | NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable |
| KXNFLRECYDS-26DEC25LARSEA-LARKWILLIAMS23-5 | 2026-12-26T02:56:55Z | 0.0 | 0.995 | 0.995 | NO_NEWS_FOUND |
| KXNBATOTAL-26DEC25PHILAL-208 | 2026-12-26T00:02:32Z | 0.0 | 0.99 | 0.99 | NO_NEWS_FOUND |

Independent live check (fetch_page snapshot 2026-12-28T00:31Z vs DB stored quote):

| Ticker | Snapshot bid/ask $ | DB bid/ask $ | DB retrieved (UTC) |
|---|---|---|---|
| KXNBAGAME-26DEC27BKNNYK-BKN | 0.39/0.40 | 0.25/0.27 | 2026-12-26T11:15:06Z |
| KXNBAGAME-26DEC27BKNNYK-NYK | 0.60/0.61 | 0.74/0.76 | 2026-12-26T11:15:06Z |
| KXNBAGAME-26DEC27CHAMIA-CHA | 0.19/0.20 | 0.28/0.3 | 2026-12-26T11:15:06Z |
| KXNBAGAME-26DEC27CHAMIA-MIA | 0.80/0.81 | 0.72/0.73 | 2026-12-26T11:15:06Z |

Note: snapshot demo-book `updated_time` is 2026-12-23 — demo quotes lag retrieval; treat differences as staleness evidence, not mispricing.

## 7. Player props & daily parlays (9-of-10)

Structured `player_prop` markets in DB: 4; broad prop-series markets (KXNBAPTS/REB/AST, NFL passing-precise): 3513. Full prop coverage requires the series-level ingester in Actions (sandbox egress cannot reach Kalshi demo from bash).

| Ticker | Title | Bid $ | Ask $ | Last $ |
|---|---|---|---|---|
| KXNRA-SEEDP001-PROP | Robin Sample 1 over 24.0 points (SEED synthetic) | 0.48 | 0.54 | 0.51 |
| KXNRA-SEEDP002-PROP | Alex Fiction 2 over 22.0 points (SEED synthetic) | 0.48 | 0.54 | 0.51 |
| KXNRA-SEEDP025-PROP | Jamie Example 25 over 23.0 points (SEED synthetic) | 0.48 | 0.54 | 0.51 |
| KXNRA-SEEDP026-PROP | Casey Armchair 26 over 24.0 points (SEED synthetic) | 0.48 | 0.54 | 0.51 |

Players clearing a line in ≥9 of last 10 (`players.last10_over_counts`): **16** leg(s). **Provenance: synthetic seed players unless `source` says otherwise — projection legs only, never bet-eligible.**

| Player | Team | League | Line | Last-10 hits | Source |
|---|---|---|---|---|---|
| Robin Sample 1 | Aurora Aces | NBA | points_24 | 9/10 | SEED_SYNTHETIC |
| Alex Fiction 2 | Aurora Aces | NBA | points_22 | 9/10 | SEED_SYNTHETIC |
| Jamie Sample 8 | Bay City Mariners | NBA | points_21 | 10/10 | SEED_SYNTHETIC |
| Drew Example 13 | Capital Comets | NBA | points_23 | 9/10 | SEED_SYNTHETIC |
| Jamie Placeholder 14 | Capital Comets | NBA | points_20 | 9/10 | SEED_SYNTHETIC |
| Jamie Synthetic 19 | Desert Vipers | NBA | points_26 | 9/10 | SEED_SYNTHETIC |
| Casey Armchair 20 | Desert Vipers | NBA | points_23 | 9/10 | SEED_SYNTHETIC |
| Jamie Example 25 | Empire Statesmen | NBA | points_23 | 10/10 | SEED_SYNTHETIC |
| Casey Armchair 26 | Empire Statesmen | NBA | points_24 | 10/10 | SEED_SYNTHETIC |
| Jordan Armchair 31 | Harbor City Tides | NBA | points_26 | 9/10 | SEED_SYNTHETIC |
| Alex Demo 37 | Lakeside Otters | NBA | points_23 | 9/10 | SEED_SYNTHETIC |
| Quinn Example 43 | River City Racers | NBA | points_23 | 10/10 | SEED_SYNTHETIC |
| Jordan Seedling 44 | River City Racers | NBA | points_21 | 9/10 | SEED_SYNTHETIC |
| Riley Testman 50 | Great Lakes Whitecaps | NCAA Men's Basketball | points_13 | 9/10 | SEED_SYNTHETIC |
| Morgan Synthetic 55 | Pacific Current | NCAA Men's Basketball | points_16 | 9/10 | SEED_SYNTHETIC |
| Sam Synthetic 56 | Pacific Current | NCAA Men's Basketball | points_12 | 10/10 | SEED_SYNTHETIC |

Naive independent product of hit rates: 0.314. The priced parlay must use the measured joint (rho/copula) price printed next to the naive product — with synthetic legs the honest price is **withheld for betting** and shown only as a simulation exercise (see reports/PARLAYS.md).

Real player game logs (`player_game_stats`) are empty in this DB — the 9-of-10 route stays synthetic until official per-player logs ingest (Q6).

## 8. Weather markets

- Distinct weather event tickers tracked: 1 (all `KXHIGH-SEED-DEMO`, source SEED_SYNTHETIC) · forecast revisions stored: 18 · actuals: 0 · weather-category markets in DB: 120
- Seed forecast revision series (first 18 rows): min 58.5°F, max 61.0°F, last 60.2°F vs threshold 60°F — a synthetic wiring test, **not** evidence about real NWS→price transmission.
- **Finding:** with 0 actuals and only a seed event, Δprice-per-Δforecast cannot be estimated yet. The event-study instrument exists (revisions + ticks join); it needs one real KXHIGH/KXLOW-type event with NWS revisions and demo ticks (Q4). Until then weather trades stay projections.

## 9. Injuries banner (revision vs retrieval)

- NBA · Aurora Aces · Robin Sample 1: **QUESTIONABLE** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T21:21:12Z · seed://synthetic
- NBA · Empire Statesmen · Jamie Example 25: **OUT** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T21:21:12Z · seed://synthetic
- NBA · Aurora Aces · Robin Sample 1: **QUESTIONABLE** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T21:18:10Z · seed://synthetic
- NBA · Empire Statesmen · Jamie Example 25: **OUT** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T21:18:10Z · seed://synthetic
- NBA · Aurora Aces · Robin Sample 1: **QUESTIONABLE** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T00:32:24Z · seed://synthetic
- NBA · Empire Statesmen · Jamie Example 25: **OUT** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T00:32:24Z · seed://synthetic
- Consecutive-report diffs stored: 0. Latest rows above are seed-synthetic (`SYNTHETIC_SEED`) — the banner timestamps are displayed precisely so a stale or synthetic report can never masquerade as current.

## 10. Settlement integrity

- Verified finals by source (DB games): [{'source': 'SEED_SYNTHETIC', 'n': 2}] — both final games are SEED_SYNTHETIC, so DB-book settlement still awaits official finals linkage.
- Ledger book carries settlement stamps (e.g. `settled_at` + `settlement_stamp` via espn) — see §2 ledger table. Kalshi `market_resolutions` rows in DB: see payload (0 at last Actions ingest) — demo-book settlement must reconcile with the ledger book before any PnL claim merges the two.

## 11. Open questions — ranked by expected performance impact

Q1 (P0, money at risk). 8 DB trades are `resting` past their game dates — what does the Kalshi DEMO order book actually say (filled/resting/cancelled), and what were the verified finals? Test: read-only demo order listing + ESPN finals join by event ticker; settle or exit through the guarded path only. No new exposure until resolved.

Q2 (P0, calibration). Do the two estimators + market blend beat market-only log-loss out-of-sample? Test: score every settled signal (DB + ledger books separately) with evaluate_predictions(); promote blend weights only on held-out games. Refuse conclusions below n=30 settled.

Q3 (P0, constraints). RISK_LIMITS and EDGE_EV block the most signals (see §4 counterfactual). Which blocks are data/execution (repairable) vs genuine no-edge (correct)? Test: join REJECT reasons to counterfactual outcomes on settled games; fix ingestion/execution conditions, never loosen edge gates.

Q4 (P1, weather). What is Δprice per unit NWS forecast revision, and does price lag the forecast? Test: revision_event_study beta + lead/lag scan on the first real weather event with ≥20 revisions and demo ticks.

Q5 (P1, time-price). Does |price − model| shrink as seconds_to_close → 0 (decile table §6)? Test: bin settled-market ticks by seconds-to-close decile and regress gap on log(seconds). A lagged convergence is a tradable drift candidate only if it survives OOS.

Q6 (P1, props). Is last-10 hit rate persistent or multiple-testing noise? Test: permutation test across all players with real game logs (currently empty — ingest official logs first); Bonferroni/BH before any parlay promotion; price parlays with measured rho next to the naive product.

Q7 (P1, injuries). Do QUESTIONABLE→OUT flips move win probability by the simulated injury swing? Test: injury_diffs timestamps vs price_ticks jumps within 15 min of revision; re-fit swing minutes from official reports.

Q8 (P2, fees). Is the 7%·p(1−p) fee assumption right vs actual demo fills (e.g. Trade #2: +$0.11×6 = +$0.66 exactly — implying zero realized fee on that exit)? Test: predicted vs realized fees across all closed demo trades; refit fee_rate from fills.

Q9 (P2, home edge). Does the pinned home-court edge (measured home-win rate) stay calibrated as official finals accumulate beyond the 2 seed finals? Test: re-pin per slate; drift >2pp triggers review. Market-slate v2 prices neutral-venue (HCA=0) — quantify the EV cost once venues link.

Q10 (P2, gates). CONCENTRATION and SAMPLE_MC pass 193/193 — are they dead weight or silent guards? Test: ablation on settled trades; a gate that never binds and never discriminates should be replaced via a pre-registered strategy version, not edited in place.

## 12. Suggestions — implemented this session · queued

- **Implemented (this session):** (1) brittle hard-coded-count tests replaced with input invariants (staking records, deep-analysis settlements, registry volatile paths) so the suite tracks data growth instead of freezing a moment in time; (2) this read-only session report generator (two-book separation, stale-resting detector, repair counterfactual, decile time-price table) as a reusable instrument; (3) fetch_page live-snapshot method for environments where bash egress to the demo host is blocked, with staleness labelled from the book's own `updated_time`.
- **Queued (needs owner/pre-registration):** tick rotation before the committed DB re-crosses 100 MB; RISK_LIMITS 0-unit semantics replay (already tracked S17 in SUGGESTIONS_AND_CHANGES.md); real player-log ingestion; first real weather event study; DB↔ledger reconciliation job (Q1). Full log: `SUGGESTIONS_AND_CHANGES.md`, `reports/OPEN_QUESTIONS.md`.

## 13. Limitations & flagged for review

- Open limitations in DB by area: `kalshi` ×42 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `pipeline` ×30 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `sports_data` ×7 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `market_slate` ×4 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `exits` ×1 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Sandbox bash egress: TLS to `demo-api.kalshi.co` fails (`SSL_ERROR_SYSCALL`) — live collection from this sandbox uses fetch_page snapshots; full-fidelity collection runs in GitHub Actions. Connection failures are logged and work continues, per spec.
- Kalshi DEMO book quotes in the snapshot carry `updated_time` 2026-12-23 while retrieval was 2026-12-28 — demo liquidity/prices lag; do not treat demo mid as a live fair price without the timestamp check.
- `gh project` is unavailable in this environment (no project subcommand) — coordination uses GitHub Issues + `PROJECT_BOARD.md` + the JSON coordination board.
- GitHub secrets (`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`) cannot be listed from this sandbox token (HTTP 403 on the secrets API) — presence is verified by the read-only auth-check workflow in Actions, which runs before any trading step.
- Recent ingestions (DB): seed_slate/SEED_SYNTHETIC ×6 @2026-12-26T21:21:12Z; seed_slate/SEED_SYNTHETIC ×6 @2026-12-26T21:18:10Z; kalshi_demo_markets/kalshi_demo ×4466 @2026-12-26T11:15:06Z; kalshi_demo_markets/kalshi_demo ×4466 @2026-12-26T11:03:41Z; kalshi_demo_markets/kalshi_demo ×4466 @2026-12-26T10:45:02Z.

## 14. Hypothesis & scientific method (testing frame)

Hypothesis: full-game simulation results (dual estimators, disagreement as headline confidence) identify +EV Kalshi demo positions after fees. Method: pre-register each strategy (signal, thresholds, universe, settlement rule) before its first bet → simulate → 10-gate evaluation (≥75%, hard gates) → 1-unit confidence sizing → demo execution behind duplicate-order guards → settle only from verified finals → score calibration/ROI vs market and vs counterfactual rejects → promote/replace strategies only on held-out evidence. Full documents: `SCIENTIFIC_METHOD.md`, `docs/h11229b90e2a__preregistration.md`, `docs/03_trade_analysis_strategy_development.md`.
