# TRADE ANALYSIS & STRATEGY RESEARCH — sh9531e0ea

_Generated 2026-12-28T06:31:52.465966+00:00 by `savehumanity/cycle__sh9531e0ea.py`. Kalshi DEMO only; every row below is a demo trade or a logged rejection._

## Cycle summary

- Auth verdict: `NO_CREDENTIALS` (KALSHI_KEY_ID/KALSHI_PRIVATE_KEY unset; DB-state analysis only)
- Live markets fetched: 0; ticks recorded: 0; jumps >= $0.1: 0
- Candidates evaluated: 8; BET decisions: 0; demo orders placed: 0; rejections logged: 8
- Open trades exit-evaluated: 8; settled this cycle: 0

## Performance (settled demo trades)

- Closed trades: 2; realized P&L: $-0.59; cost basis: $4.84; ROI: -12.19%
- Signal decisions in DB: {'BET': 12, 'REJECT': 181}

## Ranking — best performing trades (by realized P&L)

| # | Trade | Ticker | Side | Contracts | Price $ | Units | Status | Outcome | P&L $ | ROI % |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | 0.39 | 0.25 | closed | — | 0.66 | 28.2 |
| 2 | 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | 0.02 | 0.25 | closed | — | -1.25 | -50.0 |
| 3 | 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | 0.21 | 0.25 | resting | — | open | — |
| 4 | 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | 0.29 | 0.25 | resting | — | open | — |
| 5 | 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | 0.27 | 0.25 | resting | — | open | — |
| 6 | 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | 0.35 | 0.25 | resting | — | open | — |
| 7 | 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | 0.29 | 0.25 | resting | — | open | — |
| 8 | 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | 0.37 | 0.25 | resting | — | open | — |
| 9 | 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | 0.25 | 0.25 | resting | — | open | — |
| 10 | 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | 0.36 | 0.25 | resting | — | open | — |

## Ranking — by event type / category

| Category | Trades | Settled wins | Realized P&L $ |
|---|---|---|---|
| NBA | 10 | 1 | -0.59 |

## Ranking — validation-gate pass rates (binding constraints first)

| Gate | Pass | N | Pass % |
|---|---|---|---|
| RISK_LIMITS | 42 | 193 | 21.8% |
| EDGE_EV | 59 | 193 | 30.6% |
| PROVENANCE | 89 | 193 | 46.1% |
| LIQUIDITY | 91 | 193 | 47.2% |
| AGREEMENT | 130 | 193 | 67.4% |
| EDGE_VS_MARKET | 67 | 89 | 75.3% |
| FRESHNESS | 170 | 193 | 88.1% |
| CONCENTRATION | 193 | 193 | 100.0% |
| EVENT_INTEGRITY | 89 | 89 | 100.0% |
| INJURY_RISK | 104 | 104 | 100.0% |
| LUCK_BAND | 104 | 104 | 100.0% |
| SAMPLE_MC | 193 | 193 | 100.0% |

## Every trade — entry & exit reasoning (audit trail)

### Trade 2 — KXNBAGAME-26DEC25OKCMIN-OKC (closed)

- Side/contracts/price/units: yes × 6 @ $0.39 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-7d64-9403-a2857c637592`; client_order_id: `sh-78ca707081117fa91fa9edb3`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s
- Exit reasoning: THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1]
- Outcome/P&L: unresolved / 0.66
- Placed 2026-12-26T00:45:21.520097+00:00; settled 2026-12-26T21:18:37.207054+00:00

### Trade 1 — KXNBAGAME-26DEC25PHILAL-LAL (closed)

- Side/contracts/price/units: yes × 125 @ $0.02 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-789f-b2f1-be0806be0863`; client_order_id: `sh-5e14d7c1bae11646714fbfae`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s
- Exit reasoning: HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5]
- Outcome/P&L: unresolved / -1.25
- Placed 2026-12-26T00:45:21.483585+00:00; settled 2026-12-26T00:45:30.736834+00:00

### Trade 10 — KXNBAGAME-26DEC28CLEBOS-CLE (resting)

- Side/contracts/price/units: yes × 11 @ $0.21 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-73b0-8d33-0147394c8039`; client_order_id: `sh-7bea3b1072f2eead5f02db10`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.870839+00:00; settled —

### Trade 9 — KXNBAGAME-26DEC27OKCHOU-OKC (resting)

- Side/contracts/price/units: yes × 8 @ $0.29 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-73d9-bade-be3ef2181605`; client_order_id: `sh-ae4027725c9ac5930180364c`
- Entry reasoning: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.822031+00:00; settled —

### Trade 8 — KXNBAGAME-26DEC27MILORL-MIL (resting)

- Side/contracts/price/units: yes × 9 @ $0.27 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-791f-957d-695e76ff02b6`; client_order_id: `sh-2918e4c046e838504fcdd474`
- Entry reasoning: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.799224+00:00; settled —

### Trade 7 — KXNBAGAME-26DEC27CHAMIA-CHA (resting)

- Side/contracts/price/units: yes × 7 @ $0.35 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-7e94-8007-39a9caa6a790`; client_order_id: `sh-dcf7b31af62214c959ddb09c`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.770918+00:00; settled —

### Trade 6 — KXNBAGAME-26DEC27PHILAC-LAC (resting)

- Side/contracts/price/units: yes × 8 @ $0.29 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-7cef-b25c-723c5dc9e442`; client_order_id: `sh-19ed91a3972192bf1e23af77`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.739204+00:00; settled —

### Trade 5 — KXNBAGAME-26DEC26CHAATL-CHA (resting)

- Side/contracts/price/units: yes × 6 @ $0.37 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-7bfc-8b08-1c29b31fa0c2`; client_order_id: `sh-35beec44562110abff47efd0`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.614424+00:00; settled —

### Trade 4 — KXNBAGAME-26DEC26MEMLAC-LAC (resting)

- Side/contracts/price/units: yes × 10 @ $0.25 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-76ab-90c1-b37d380d7f03`; client_order_id: `sh-e687a5be1caee52bcd76577a`
- Entry reasoning: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.591608+00:00; settled —

### Trade 3 — KXNBAGAME-26DEC26PHXDAL-PHX (resting)

- Side/contracts/price/units: yes × 6 @ $0.36 (0.25 units, strategy SH-STRAT-005-market-slate-neutral-fullgame-v1)
- Kalshi order id: `01a2afcf-30e8-7550-a24e-027982ff1c8e`; client_order_id: `sh-0fd08e05026618ad6ffa1f96`
- Entry reasoning: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s
- Exit reasoning: still open / no exit rule fired
- Outcome/P&L: unresolved / —
- Placed 2026-12-26T00:45:21.552479+00:00; settled —

## Rejections this cycle (why no position was taken)

- `KXNCAAM-SEED-GLKPA` — 5/10 weighted gates (50%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], EDGE_VS_MARKET [edge_vs_market], EDGE_EV [edge_ev], RISK_LIMITS [risk_limits]
- `KXNRA-SEED-HARLAK-HAR` — 6/10 weighted gates (60%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], AGREEMENT [agreement], RISK_LIMITS [risk_limits]
- `KXNFL-SEED-MTNSUM-MTN` — 4/10 weighted gates (40%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], EDGE_VS_MARKET [edge_vs_market], EDGE_EV [edge_ev], AGREEMENT [agreement], RISK_LIMITS [risk_limits]
- `KXNRA-SEEDP026-PROP` — 6/10 weighted gates (60%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], EDGE_VS_MARKET [edge_vs_market], RISK_LIMITS [risk_limits]
- `KXNRA-SEEDP025-PROP` — 6/10 weighted gates (60%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], EDGE_VS_MARKET [edge_vs_market], RISK_LIMITS [risk_limits]
- `KXNRA-SEEDP002-PROP` — 7/10 weighted gates (70%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], RISK_LIMITS [risk_limits]
- `KXNRA-SEEDP001-PROP` — 6/10 weighted gates (60%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], EDGE_VS_MARKET [edge_vs_market], RISK_LIMITS [risk_limits]
- `KXNRA-SEED-AUREMP-AUR` — 5/10 weighted gates (50%); complete; hard_ok=False; failed: FRESHNESS [freshness], PROVENANCE [provenance], EDGE_VS_MARKET [edge_vs_market], EDGE_EV [edge_ev], RISK_LIMITS [risk_limits]

## Price–time leaders (most-ticked markets in DB)

| Ticker | Ticks | Span (s) | Price range $ |
|---|---|---|---|
| KXNBAGAME-26DEC29HOULAL-HOU | 28 | 189520 | 0.145 |
| KXNBAGAME-26DEC29ORLCHA-CHA | 27 | 189512 | 0.14 |
| KXNBAGAME-26DEC29ORLCHA-ORL | 26 | 189512 | 0.13 |
| KXNBAGAME-26DEC29BKNPOR-POR | 25 | 189512 | 0.035 |
| KXNBAGAME-26DEC30WASTOR-TOR | 24 | 189512 | 0.07 |
| KXNBAGAME-26DEC29HOULAL-LAL | 23 | 189520 | 0.13 |
| KXNFLGAME-27JAN03BUFMIA-MIA | 23 | 189513 | 0.02 |
| KXNBAGAME-26DEC30NYKUTA-UTA | 21 | 189512 | 0.11 |
| KXNCAAFGAME-27JAN01BYUUGA-BYU | 21 | 174600 | 0.005 |
| KXNFLGAME-26DEC27NENYJ-NYJ | 21 | 35322 | 0.01 |

## Jumps >= $0.10 this cycle (news links)

- No >= $0.10 moves between consecutive recorded ticks this cycle.

## Weather markets

Weather evidence lives in `weather_events` / `weather_revisions` / `weather_actuals`. The cycle records forecast revisions with timestamps; a revision that moves a weather contract >= $0.10 appears in the jump list above with news links. See `reports/WEATHER_RESEARCH.md` for the standing forecast-vs-price study; settled weather trades appear in the trade table above with category `Weather`.

## Open questions (ranked by expected performance impact)

1. Which single gate, if repaired (fresh provenance vs liquidity), converts the most REJECTs into BETs without lowering settle-out ROI?
2. Is model-vs-market edge after fees correlated with estimator disagreement, or is disagreement the better veto?
3. Do >= $0.10 jumps precede or follow official news/forecast revisions — i.e. is there a tradable reaction lag?
4. What is the out-of-sample log-loss-optimal blend weight between the two estimators and the market prior?
5. Does the 1-unit tier ladder (High/Med/Low) separate settled ROI, or would a flat 0.25-unit stake dominate after fees?
6. For weather: how many cents per revision-step does price move, and does the move overshoot the eventual actual?
7. Are resting demo orders (8 open) stale-thesis risks — should time-in-force expire signals older than the stats SLA?
8. With player_game_stats empty, can verified official player logs replace synthetic seed props so the 9-of-10 parlay gate can pass provenance?

## Limitations

- Sandbox/Actions egress and secret presence are logged in `LIMITATIONS_AND_FLAGGED_REVIEW.md`; a failed live fetch never fabricates ticks — reports fall back to committed DB state.
- No real-money path exists: `ALLOW_REAL_MONEY=False`, demo-host allowlist enforced in the client, hard gates PROVENANCE + RISK_LIMITS cannot be outvoted by the 75% rule.

