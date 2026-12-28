# TRADE ANALYSIS & STRATEGY RESEARCH — SESSION 2026-12-28 (sh2b67ba44)

_Generated 2026-12-28T07:20:41Z UTC by `savehumanity/session_analysis__sh2b67ba44.py` (session arena/2b67ba44-savehumanity, claim https://github.com/bendiggity33-byte/SaveHumanity/issues/201). Sources: canonical DB `data/savehumanity.db` (opened read-only), hash-chained ledger `data/h8bfe51cf408__trade_ledger.json`, Kalshi DEMO public snapshot `data/session_snapshot_2026-12-28__sh2b67ba44.json`. **Demo account only — no real-money orders.**_

> **Two books, never blended.** (A) The DB/demo book: 10 Kalshi-demo orders with real demo `kalshi_order_id`s. (B) The hash-chained ledger book: pick_hash/trade/settlement entries settled from ESPN finals. They are reported side by side; any future merge needs an explicit reconciliation.

> **Provenance warning.** Seed-synthetic games/players are fictional (projections only, provenance gate fails by design). Kalshi-demo-sourced rows are real market quotes/orders on the demo host.

## 1. Portfolio headline (DB/demo book)

- Trades placed (demo): **10** · closed: **5** · resting: 5
- Realized PnL (closed only): **$+1.69** on $12.04 staked → ROI **14.0%** (n=5 — small-n, do not annualize)
- Open exposure at entry cost: **$11.51** · All stakes are the standardized 0.25-unit Low tier (1 unit = $10 = 1% of $1,000 demo bankroll; max 1.0 unit/event)
- ⚠️ **4 resting trade(s) are past their game date** (settlement/exit sweep overdue in this DB snapshot): KXNBAGAME-26DEC26PHXDAL-PHX, KXNBAGAME-26DEC26MEMLAC-LAC, KXNBAGAME-26DEC26CHAATL-CHA, KXNBAGAME-26DEC27OKCHOU-OKC. These must be settled from verified finals or exited via the guarded path — never blind-sold while resting/unfilled.
- ⚠️ **Estimator disagreement was the binding concern on every trade:** 10/10 trades failed the AGREEMENT gate (entry disagreement 0.167–0.522) yet were allowed at 8–9/10 under the ≥75% rule. The headline confidence signal (disagreement) and the trade decision currently point in opposite directions — Q3/Q10 must decide whether AGREEMENT becomes a hard gate in a pre-registered v3 or the staking tier (already Low/0.25) is the intended mitigation.
- Ledger book (separate): 16 settlements, PnL $-0.98, 5/16 profitable.

## 2. Every placed trade — reasoning, gates, exit

| # | Ticker | Side | Ctr | Entry $ | Units | Status | PnL $ | ROI | Gates | Placed (UTC) | Held (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | $0.02 | 0.25 | closed | $-1.25 | -50.0% | 9/10 | 2026-12-26T00:45:21Z | 9 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | $0.39 | 0.25 | closed | $+0.66 | 28.2% | 9/10 | 2026-12-26T00:45:21Z | 73996 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | $0.36 | 0.25 | resting | — | — | 8/10 | 2026-12-26T00:45:21Z | open |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | $0.25 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | $0.37 | 0.25 | resting | — | — | 9/10 | 2026-12-26T00:45:21Z | open |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | $0.29 | 0.25 | closed | $-0.84 | -36.2% | 9/10 | 2026-12-26T00:45:21Z | 195235 |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | $0.35 | 0.25 | closed | $+1.05 | 42.9% | 9/10 | 2026-12-26T00:45:21Z | 195235 |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | $0.27 | 0.25 | closed | $+2.07 | 85.2% | 8/10 | 2026-12-26T00:45:21Z | 195234 |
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

### Trade #6 — KXNBAGAME-26DEC27PHILAC-LAC (closed)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** STOP_LOSS: adverse move >= $0.10 sharp-move threshold (entry=$0.29 now=$0.18 adverse=$0.10 gain=$-0.10 EV_now=$0.186) [exit_coid=sh-d9ce6c65912021bf01e3dbb1]
- **Sizing:** 8 contracts × $0.29 = $2.32 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-19ed91a3972192bf1e23af77` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7cef-b25c-723c5dc9e442`.

### Trade #7 — KXNBAGAME-26DEC27CHAMIA-CHA (closed)
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Failed gates:** AGREEMENT — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.35 now=$0.50 adverse=$-0.15 gain=$0.15 EV_now=$-0.108) [exit_coid=sh-0c8d3a19922adc76afda8497]
- **Sizing:** 7 contracts × $0.35 = $2.45 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-dcf7b31af62214c959ddb09c` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-7e94-8007-39a9caa6a790`.

### Trade #8 — KXNBAGAME-26DEC27MILORL-MIL (closed)
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Failed gates:** AGREEMENT, LIQUIDITY — trade allowed because ≥8/10 (75%) passed **including hard gates** PROVENANCE + RISK_LIMITS.
- **Exit reasoning:** THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.27 now=$0.50 adverse=$-0.23 gain=$0.23 EV_now=$-0.182) [exit_coid=sh-b8f41d264b300d3da01a35ef]
- **Sizing:** 9 contracts × $0.27 = $2.43 cost; 0.25 standardized units (Low tier unless entry text says otherwise). Client order id `sh-2918e4c046e838504fcdd474` (duplicate-order guard key); Kalshi demo order id `01a2afcf-30e8-791f-957d-695e76ff02b6`.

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
| KXNFLGAME-26DEC27TENLV-TEN | 0.425 | no | 16-10 | $-2.12 | 2026-12-28T00:41:11Z via espn |
| KXNFLGAME-26DEC27SFKC-SF | 0.535 | no | 20-9 | $-1.60 | 2026-12-28T00:41:11Z via espn |
| KXNBAGAME-26DEC27MILORL-ORL | 0.755 | yes | 113-92 | $+0.49 | 2026-12-28T02:00:09Z via espn |
| KXNBAGAME-26DEC27CHAMIA-MIA | 0.605 | no | 123-129 | $-1.21 | 2026-12-28T02:00:09Z via espn |

## 3. Rankings — best trades & best event types

### Best closed trades (DB book, by PnL)

| Ticker | Event type | Ctr | Entry $ | PnL $ | ROI |
|---|---|---|---|---|---|
| KXNBAGAME-26DEC27MILORL-MIL | NBA | 9 | $0.27 | $+2.07 | 85.2% |
| KXNBAGAME-26DEC27CHAMIA-CHA | NBA | 7 | $0.35 | $+1.05 | 42.9% |
| KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 6 | $0.39 | $+0.66 | 28.2% |
| KXNBAGAME-26DEC27PHILAC-LAC | NBA | 8 | $0.29 | $-0.84 | -36.2% |
| KXNBAGAME-26DEC25PHILAL-LAL | NBA | 125 | $0.02 | $-1.25 | -50.0% |

### Event types (DB book realized + signal layer)

| Event type | Closed | Open | PnL $ | ROI | Reliable (n≥5)? |
|---|---|---|---|---|---|
| NBA | 5 | 5 | $+1.69 | 14.0% | yes |

Signal layer by league (selection ranking, not profit):

| League | Signals | BETs | Mean EV $/ctr |
|---|---|---|---|
| NBA | 179 | 12 | -0.0582 |
| NFL | 15 | 0 | -0.0747 |
| NCAA Men's Basketball | 15 | 0 | 0.0037 |

Signals total: 209 · BETs: 12 · REJECTs: 197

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

Gate funnel (gates passed → signal count): {5: 10, 6: 66, 7: 80, 8: 45, 9: 7, 10: 1}
Hard-gate blocks: {'PROVENANCE': 120, 'RISK_LIMITS': 167} (a hard-gate failure is a block doing its job, not a bug to loosen — repair only via better data/execution conditions).

## 5. Correlations & calibration checks (signal layer)

| Pair | Pearson r | n |
|---|---|---|
| EV vs gates passed | 0.538 | 209 |
| EV vs price | -0.226 | 209 |
| EV vs estimator disagreement | 0.223 | 62 |
| EV vs seconds to close at signal | -0.187 | 89 |
| abs(model-market) vs disagreement | 0.288 | 62 |

Closed-trade n is too small for ROI correlation claims; the honest test is calibration on settled ledger+DB trades once n≥30 (Q2).

## 6. Price vs time — today's slate (USD + seconds to close)

Stored ticks: 37063 across 26733 tickers, 2026-12-26T01:15:13Z → 2026-12-28T07:20:27Z. ≥$0.10 moves on file: 4242.

Top sports markets by open interest whose **game date (from ticker) is today or later** and close_time ≥ report time (DB snapshot; seconds-to-close computed at generation; past-date/decided games excluded despite their late Kalshi expiration deadlines):

| Ticker | Title | Yes bid $ | Yes ask $ | Last $ | Open int. | Sec to close |
|---|---|---|---|---|---|---|
| KXNCAAMBGAME-26DEC28FITFGCU-FGCU | Florida Gulf Coast wins | 0.98 | 0.99 | 0.98 | 66240.8 | 214758 |
| KXNCAAMBGAME-26DEC28FITFGCU-FIT | Florida Tech wins | 0.01 | 0.02 | 0.01 | 60781.46 | 214758 |
| KXNCAAFGAME-27JAN01BYUUGA-UGA | Georgia wins | 0.86 | 0.87 | 0.86 | 48734.52 | 567558 |
| KXNCAAFGAME-27JAN01BYUUGA-BYU | BYU wins | 0.13 | 0.14 | 0.13 | 47006.54 | 567558 |
| KXNFLGAME-26DEC28NYGDET-NYG | New York G wins | 0.26 | 0.27 | 0.27 | 16018.83 | 237258 |
| KXNFLGAME-26DEC28NYGDET-DET | Detroit wins | 0.73 | 0.74 | 0.73 | 14956.83 | 237258 |
| KXNCAAFGAME-26DEC28ARMYVT-VT | Virginia Tech wins | 0.38 | 0.39 | 0.38 | 7224.8 | 214758 |
| KXNCAAFGAME-26DEC28ARMYVT-ARMY | Army wins | 0.61 | 0.62 | 0.61 | 6878.67 | 214758 |
| KXNCAAFGAME-26DEC28DUKEARIZ-ARIZ | Arizona wins | 0.75 | 0.76 | 0.75 | 5831.03 | 225558 |
| KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | Duke wins | 0.23 | 0.24 | 0.24 | 5619.86 | 225558 |
| KXNCAAFGAME-27JAN01IOWAND-ND | Notre Dame wins | 0.76 | 0.77 | 0.77 | 5449.69 | 553158 |
| KXNFLGAME-27JAN03BUFMIA-MIA | Miami wins | 0.09 | 0.1 | 0.1 | 5402.05 | 729558 |
| KXNCAAFGAME-27JAN01TEXWAKE-WAKE | Wake Forest wins | 0.37 | 1.0 | 0.38 | 5278.69 | 581958 |
| KXNCAAFGAME-27JAN01IOWAND-IOWA | Iowa wins | 0.23 | 0.24 | 0.24 | 3549.33 | 553158 |
| KXNCAAMBGAME-26DEC30CVSTWIU-CVST | Culver-Stockton wins | 0.01 | 0.02 | 0.01 | 3047.38 | 387558 |
| KXNFLGAME-27JAN03BUFMIA-BUF | Buffalo wins | 0.9 | 0.91 | 0.91 | 3041.2 | 729558 |
| KXNFLGAME-27JAN03PHISF-SF | San Francisco wins | 0.91 | 0.92 | 0.92 | 2353.22 | 755958 |
| KXNCAAFGAME-27JAN01TEXWAKE-TEX | Texas wins | 0.6 | 0.63 | 0.61 | 2285.61 | 581958 |
| KXNFLGAME-27JAN03PHISF-PHI | Philadelphia wins | 0.09 | 0.1 | 0.1 | 1938.05 | 755958 |
| KXNCAAMBGAME-26DEC30CVSTWIU-WIU | Western Illinois wins | 0.98 | 0.99 | 0.98 | 1917.65 | 387558 |
| KXNFLGAME-26DEC31BALCIN-BAL | Baltimore wins | 0.22 | 0.23 | 0.23 | 1648.3 | 496458 |
| KXNFLGAME-26DEC31BALCIN-CIN | Cincinnati wins | 0.77 | 0.78 | 0.78 | 1558.97 | 496458 |
| KXNCAAFGAME-26DEC30MIAUTAH-MIA | Miami (FL) wins | 0.5 | 0.51 | 0.51 | 1551.76 | 407358 |
| KXNCAAFGAME-26DEC30MIAUTAH-UTAH | Utah wins | 0.49 | 0.5 | 0.49 | 1447.16 | 407358 |
| KXNFLGAME-27JAN03DENNE-DEN | Denver wins | 0.61 | 0.63 | 0.67 | 1323.26 | 755958 |
| KXNFLGAME-27JAN03PITTEN-TEN | Tennessee wins | 0.45 | 0.46 | 0.46 | 1262.22 | 729558 |
| KXNBAGAME-26DEC28CLEBOS-CLE | Cleveland wins | 0.22 | 0.23 | 0.23 | 1164.94 | 236358 |
| KXNBAGAME-26DEC28GSWPHX-GSW | Golden State wins | 0.22 | 0.24 | 0.23 | 1056.69 | 239958 |
| KXNBAGAME-26DEC28CLEBOS-BOS | Boston wins | 0.77 | 0.78 | 0.78 | 978.02 | 236358 |
| KXNFLGAME-27JAN03PITTEN-PIT | Pittsburgh wins | 0.55 | 0.56 | 0.56 | 706.65 | 729558 |

Seconds-to-close deciles over all stored ticks (mean mid-price and mean absolute tick-to-tick change per decile — volatility should rise as close approaches if time-price decay is real):

| Decile (low→high sec-to-close) | Ticks | Sec-to-close at decile floor | Mean yes_mid $ | Mean |Δtick| $ |
|---|---|---|---|---|
| 1 | 3706 | -18639 | 0.0323 | 0.0692 |
| 2 | 3706 | 125051 | 0.1737 | 0.1273 |
| 3 | 3706 | 172780 | 0.2889 | 0.1604 |
| 4 | 3707 | 208296 | 0.2679 | 0.2006 |
| 5 | 3706 | 221576 | 0.1398 | 0.137 |
| 6 | 3706 | 232375 | 0.2171 | 0.1013 |
| 7 | 3707 | 251036 | 0.1534 | 0.0539 |
| 8 | 3706 | 337826 | 0.1244 | 0.1889 |
| 9 | 3706 | 435325 | 0.3007 | 0.0117 |
| 10 | 3707 | 844390 | 0.3295 | 0.1139 |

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
| KXNBAGAME-26DEC27BKNNYK-BKN | 0.39/0.40 | 0.0/1.0 | 2026-12-28T01:45:09Z |
| KXNBAGAME-26DEC27BKNNYK-NYK | 0.60/0.61 | 0.0/1.0 | 2026-12-28T01:45:09Z |
| KXNBAGAME-26DEC27CHAMIA-CHA | 0.19/0.20 | 0.0/1.0 | 2026-12-28T01:45:09Z |
| KXNBAGAME-26DEC27CHAMIA-MIA | 0.80/0.81 | 0.0/0.35 | 2026-12-28T01:45:09Z |

Note: snapshot demo-book `updated_time` is 2026-12-23 — demo quotes lag retrieval; treat differences as staleness evidence, not mispricing.

## 7. Player props & daily parlays (9-of-10)

Structured `player_prop` markets in DB: 4; broad prop-series markets (KXNBAPTS/REB/AST, NFL passing-precise): 3586. Full prop coverage requires the series-level ingester in Actions (sandbox egress cannot reach Kalshi demo from bash).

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

- Distinct weather event tickers tracked: 1 (all `KXHIGH-SEED-DEMO`, source SEED_SYNTHETIC) · forecast revisions stored: 24 · actuals: 0 · weather-category markets in DB: 120
- Seed forecast revision series (first 24 rows): min 58.5°F, max 61.0°F, last 60.2°F vs threshold 60°F — a synthetic wiring test, **not** evidence about real NWS→price transmission.
- **Finding:** with 0 actuals and only a seed event, Δprice-per-Δforecast cannot be estimated yet. The event-study instrument exists (revisions + ticks join); it needs one real KXHIGH/KXLOW-type event with NWS revisions and demo ticks (Q4). Until then weather trades stay projections.

## 9. Injuries banner (revision vs retrieval)

- NBA · Aurora Aces · Robin Sample 1: **QUESTIONABLE** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-28T07:10:37Z · seed://synthetic
- NBA · Empire Statesmen · Jamie Example 25: **OUT** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-28T07:10:37Z · seed://synthetic
- NBA · Aurora Aces · Robin Sample 1: **QUESTIONABLE** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-28T06:59:14Z · seed://synthetic
- NBA · Empire Statesmen · Jamie Example 25: **OUT** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-28T06:59:14Z · seed://synthetic
- NBA · Aurora Aces · Robin Sample 1: **QUESTIONABLE** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T21:21:12Z · seed://synthetic
- NBA · Empire Statesmen · Jamie Example 25: **OUT** · report/revision time `SYNTHETIC_SEED` · retrieved 2026-12-26T21:21:12Z · seed://synthetic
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

- Open limitations in DB by area: `kalshi` ×44 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `pipeline` ×40 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `sports_data` ×7 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `market_slate` ×4 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Open limitations in DB by area: `exits` ×1 (detail: `LIMITATIONS_AND_FLAGGED_REVIEW.md`).
- Sandbox bash egress: TLS to `demo-api.kalshi.co` fails (`SSL_ERROR_SYSCALL`) — live collection from this sandbox uses fetch_page snapshots; full-fidelity collection runs in GitHub Actions. Connection failures are logged and work continues, per spec.
- Kalshi DEMO book quotes in the snapshot carry `updated_time` 2026-12-23 while retrieval was 2026-12-28 — demo liquidity/prices lag; do not treat demo mid as a live fair price without the timestamp check.
- `gh project` is unavailable in this environment (no project subcommand) — coordination uses GitHub Issues + `PROJECT_BOARD.md` + the JSON coordination board.
- GitHub secrets (`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY`) cannot be listed from this sandbox token (HTTP 403 on the secrets API) — presence is verified by the read-only auth-check workflow in Actions, which runs before any trading step.
- Recent ingestions (DB): seed_slate/SEED_SYNTHETIC ×6 @2026-12-28T07:10:37Z; seed_slate/SEED_SYNTHETIC ×6 @2026-12-28T06:59:14Z; kalshi_demo_markets/kalshi_demo ×4806 @2026-12-28T05:53:43Z; kalshi_demo_markets/kalshi_demo ×4798 @2026-12-28T01:45:09Z; seed_slate/SEED_SYNTHETIC ×6 @2026-12-26T21:21:12Z.

## 14. Hypothesis & scientific method (testing frame)

Hypothesis: full-game simulation results (dual estimators, disagreement as headline confidence) identify +EV Kalshi demo positions after fees. Method: pre-register each strategy (signal, thresholds, universe, settlement rule) before its first bet → simulate → 10-gate evaluation (≥75%, hard gates) → 1-unit confidence sizing → demo execution behind duplicate-order guards → settle only from verified finals → score calibration/ROI vs market and vs counterfactual rejects → promote/replace strategies only on held-out evidence. Full documents: `SCIENTIFIC_METHOD.md`, `docs/h11229b90e2a__preregistration.md`, `docs/03_trade_analysis_strategy_development.md`.
