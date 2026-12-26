# TRADE ANALYSIS & STRATEGY RESEARCH

_Session `arena/25d88863-savehumanity` · generated 2026-12-26T21:25:10.217813Z · source database read-only_

> **Evidence boundary:** local SQLite rows are not API-verified fills. API fields appear only when a sanitized Kalshi DEMO capture is supplied. Synthetic SEED rows are labeled and are never bettable. No real-money trade is authorized or placed by this audit.

## Executive summary

| Metric | Value |
|---|---|
| Evidence mode | local_db_only |
| Signals / local trades | 177 / 10 |
| Local open / closed trades | 9 / 1 |
| Local open cost basis | $21.05 |
| Local realized PnL (known rows only) | $-1.25 |
| Local ROI on known closed cost | -50.0% |
| Local win rate (known PnL rows) | 0.0% |
| Gate-eligible BET decisions | 12 |
| API authenticated / orders observed | not captured / not captured |
| API position/event-level realized PnL sum | — |


**ROI warning:** local PnL is reported only where a numeric PnL was already stored. It is not recomputed from guessed outcomes. API position/event-level realized PnL is not allocated to individual trades. Small samples are descriptive, not proof of an edge.

## Integrity findings requiring review

| Severity | Finding | Count | Evidence / required action |
|---|---|---|---|
| high | bet_signal_without_local_trade | 2 | A BET decision has no local trade row; inspect order errors and execution reconciliation. IDs: 140, 176 |
| high | local_closed_without_api_finalized_resolution | 1 | A local closed trade lacks API-finalized yes/no/scalar resolution; local PnL is not verified settlement. IDs: 1 |
| review | invalid_local_trade_book | 2 | A local trade market row has a missing or invalid two-sided book; do not use it for executable-price claims. IDs: 1, 2 |
| review | api_capture_missing | 1 | No sanitized API capture was supplied; all API status/fill/settlement fields remain unverified. |
| high | market_resolution_schema_missing | 1 | The local markets table has no status/result/settlement fields; use API lifecycle reconciliation. |
| review | market_ingest_truncated | 34 | Kalshi market listing was capped/truncated; universe is incomplete. IDs: 49, 48, 47, 46, 45, 44, 43, 42, 41, 40, 37, 36, 35, 34, 33, 32, 31, 30, 29, 28, 27, 26, 25, 24, 23, 22, 21, 20, 17, 15, 14, 13, 10, 9 |
| review | price_jump_without_news_link | 4210 | Stored sharp moves lack a news URL; no causal attribution is made. Counts include invalid zero-book artifacts. IDs: 4155, 4153, 4154, 4151, 4152, 4150, 4219, 4220, 4193, 4192, 4175, 4176, 4177, 4169, 4170, 4171, 4172, 4173, 4218, 4217, 4213, 4214, 4215, 4216, 4204, 4205, 4206, 4207, 4208, 4180, 4181, 4182, 4183, 4184, 4185, 4186, 4187, 4188, 4189, 4190, 4191, 4228, 4229, 4230, 4231, 4197, 4198, 4199, 4200, 4201 |
| review | price_move_zero_book_artifact | 3186 | Stored move rows start or end at zero; exclude these from valid-book jump research. IDs: 4155, 4219, 4220, 4193, 4192, 4175, 4176, 4177, 4169, 4170, 4171, 4172, 4173, 4228, 4229, 4230, 4231, 4197, 4198, 4199, 4200, 4201 |
| review | weather_actuals_missing | 1 | No weather actuals are stored; forecast/price event study cannot be validated against outcomes. |


## Ledger and pre-registration verification

| Check | Result |
|---|---|
| Ledger hash chain | PASS · 596 entries ·  |
| Ledger sequence gaps | 0 |
| Pre-registration hash failures | none |
| Frozen strategies | 9 |


## Every local trade — entry, exit, market conditions and reconciliation

| # | Ticker | Side | Contracts | Entry $ | Units | Local status | API status | Gates | Local PnL | ROI | Resolution |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | $0.02 | 0.25 | closed | not observed | 9/10 | $-1.25 | -50.0% | open_or_not_observed |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | $0.39 | 0.25 | resting | not observed | 9/10 | — | — | open_or_not_observed |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | $0.36 | 0.25 | resting | not observed | 8/10 | — | — | open_or_not_observed |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | $0.25 | 0.25 | resting | not observed | 9/10 | — | — | open_or_not_observed |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | $0.37 | 0.25 | resting | not observed | 9/10 | — | — | open_or_not_observed |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | $0.29 | 0.25 | resting | not observed | 9/10 | — | — | open_or_not_observed |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | $0.35 | 0.25 | resting | not observed | 9/10 | — | — | open_or_not_observed |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | $0.27 | 0.25 | resting | not observed | 8/10 | — | — | open_or_not_observed |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | $0.29 | 0.25 | resting | not observed | 8/10 | — | — | open_or_not_observed |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | $0.21 | 0.25 | resting | not observed | 9/10 | — | — | open_or_not_observed |


### Trade 1 · KXNBAGAME-26DEC25PHILAL-LAL

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-5e14d7c1bae11646714fbfae`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s
- **Exit reasoning:** HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5]
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / $-1.25; cost basis $2.50; ROI -50.0%
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-27T22:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.0/1.0`; API market `not observed`

### Trade 2 · KXNBAGAME-26DEC25OKCMIN-OKC

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-78ca707081117fa91fa9edb3`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / —; cost basis $2.34; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-28T01:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.0/1.0`; API market `not observed`

### Trade 3 · KXNBAGAME-26DEC26PHXDAL-PHX

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-0fd08e05026618ad6ffa1f96`
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 8/10 passed (80.0%); failed: AGREEMENT, LIQUIDITY
- **Local outcome/PnL:** — / —; cost basis $2.16; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-29T01:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.41/0.43`; API market `not observed`

### Trade 4 · KXNBAGAME-26DEC26MEMLAC-LAC

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-e687a5be1caee52bcd76577a`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / —; cost basis $2.50; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-29T03:30:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.23/0.24`; API market `not observed`

### Trade 5 · KXNBAGAME-26DEC26CHAATL-CHA

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-35beec44562110abff47efd0`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / —; cost basis $2.22; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-28T20:30:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.33/0.34`; API market `not observed`

### Trade 6 · KXNBAGAME-26DEC27PHILAC-LAC

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-19ed91a3972192bf1e23af77`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / —; cost basis $2.32; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-30T02:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.26/0.28`; API market `not observed`

### Trade 7 · KXNBAGAME-26DEC27CHAMIA-CHA

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-dcf7b31af62214c959ddb09c`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / —; cost basis $2.45; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-29T23:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.28/0.3`; API market `not observed`

### Trade 8 · KXNBAGAME-26DEC27MILORL-MIL

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-2918e4c046e838504fcdd474`
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 8/10 passed (80.0%); failed: AGREEMENT, LIQUIDITY
- **Local outcome/PnL:** — / —; cost basis $2.43; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-29T23:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.25/0.26`; API market `not observed`

### Trade 9 · KXNBAGAME-26DEC27OKCHOU-OKC

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-ae4027725c9ac5930180364c`
- **Entry reasoning:** gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 8/10 passed (80.0%); failed: AGREEMENT, LIQUIDITY
- **Local outcome/PnL:** — / —; cost basis $2.32; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-29T20:30:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.3/0.31`; API market `not observed`

### Trade 10 · KXNBAGAME-26DEC28CLEBOS-CLE

- **Strategy:** `SH-STRAT-005-market-slate-neutral-fullgame-v1` · **category/league:** NBA / NBA · **client_order_id:** `sh-7bea3b1072f2eead5f02db10`
- **Entry reasoning:** gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s
- **Exit reasoning:** no exit recorded
- **Gate evidence:** 9/10 passed (90.0%); failed: AGREEMENT
- **Local outcome/PnL:** — / —; cost basis $2.31; ROI —
- **API reconciliation:** order `not observed`; fill evidence `False`; mismatches `none`
- **Market/resolution:** local close `2026-12-31T01:00:00Z`; API status/result `—/—`; state `open_or_not_observed`; settlement `—`
- **Market conditions:** local bid/ask `0.22/0.25`; API market `not observed`

## Accepted and rejected opportunities

Every stored signal is listed. `BET` is the stored gate decision, not proof of an executed order. Full machine-readable reasons and gate evidence are in the JSON artifact.

| Signal | Ticker | Decision | Model p | Market p | Price $ | EV $/ctr | Units | Gates | Failed gates | Trade | Mismatch |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 2 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 3 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 4 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 4 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 5 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 5 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 6 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 7 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 2 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 8 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 9 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 10 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 11 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 4 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 12 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 13 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 5 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 14 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 15 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 2 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 16 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 17 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 18 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 19 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 4 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 20 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 21 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 5 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 22 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 23 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 2 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 24 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 25 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 26 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 27 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 4 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 28 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 29 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 5 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 30 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 31 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 2 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 32 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 33 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 34 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 35 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 4 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 36 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 37 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 5 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 38 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 39 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 2 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 40 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 41 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 42 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 43 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 4 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 44 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 45 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 5 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 46 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 47 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 2 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 48 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 49 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 50 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 51 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 0.25 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 52 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 53 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 0.25 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 54 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 6/10 | AGREEMENT, EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 55 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 0.25 | 8/10 | AGREEMENT, PROVENANCE | — | no |
| 56 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 57 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 58 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 59 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 0.25 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 60 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 61 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 0.25 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 62 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 63 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 0.25 | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE | — | no |
| 64 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 65 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 66 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 67 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 0.25 | 7/10 | LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 68 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 69 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 0.25 | 7/10 | LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 70 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 71 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 0.25 | 6/10 | AGREEMENT, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 72 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 73 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 7/10 | EDGE_EV, PROVENANCE, RISK_LIMITS | — | no |
| 74 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 75 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 0.25 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 76 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 6/10 | EDGE_EV, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 77 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 0.25 | 8/10 | LIQUIDITY, PROVENANCE | — | no |
| 78 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 79 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 0.25 | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE | — | no |
| 80 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 81 | KXNBAGAME-26DEC25PHILAL-LAL | BET | 0.26075 | 0.0 | $0.02 | $0.239 | 0.25 | 9/10 | AGREEMENT | 1 | no |
| 82 | KXNBAGAME-26DEC25OKCMIN-OKC | BET | 0.48505 | 0.38 | $0.39 | $0.078 | 0.25 | 9/10 | AGREEMENT | 2 | no |
| 83 | KXNBAGAME-26DEC25OKCMIN-MIN | REJECT | 0.50945 | 0.61 | $0.62 | $-0.127 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 84 | KXNBAGAME-26DEC26PHXDAL-PHX | BET | 0.465425 | 0.35 | $0.36 | $0.089 | 0.25 | 8/10 | AGREEMENT, LIQUIDITY | 3 | no |
| 85 | KXNBAGAME-26DEC26PHXDAL-DAL | REJECT | 0.5296000000000001 | 0.64 | $0.65 | $-0.136 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 86 | KXNBAGAME-26DEC26MEMLAC-MEM | REJECT | 0.583525 | 0.75 | $0.78 | $-0.208 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 87 | KXNBAGAME-26DEC26MEMLAC-LAC | BET | 0.4013 | 0.21999999999999997 | $0.25 | $0.138 | 0.25 | 9/10 | AGREEMENT | 4 | no |
| 88 | KXNBAGAME-26DEC26CHAATL-CHA | BET | 0.443525 | 0.36 | $0.37 | $0.057 | 0.25 | 9/10 | AGREEMENT | 5 | no |
| 89 | KXNBAGAME-26DEC26CHAATL-ATL | REJECT | 0.5503 | 0.63 | $0.64 | $-0.106 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 90 | KXNBAGAME-26DEC26TORORL-TOR | REJECT | 0.46725 | 0.41000000000000003 | $0.43 | $0.020 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 91 | KXNBAGAME-26DEC26TORORL-ORL | REJECT | 0.5217750000000001 | 0.5700000000000001 | $0.59 | $-0.085 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 92 | KXNBAGAME-26DEC26DETCHI-DET | REJECT | 0.60595 | 0.56 | $0.58 | $0.009 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 93 | KXNBAGAME-26DEC26DETCHI-CHI | REJECT | 0.383475 | 0.42000000000000004 | $0.44 | $-0.074 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 94 | KXNBAGAME-26DEC27INDDEN-IND | REJECT | 0.3449 | 0.33999999999999997 | $0.37 | $-0.041 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 95 | KXNBAGAME-26DEC27INDDEN-DEN | REJECT | 0.640125 | 0.63 | $0.66 | $-0.036 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 96 | KXNBAGAME-26DEC27PORDET-POR | REJECT | 0.410175 | 0.42000000000000004 | $0.44 | $-0.047 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 97 | KXNBAGAME-26DEC27PORDET-DET | REJECT | 0.578925 | 0.56 | $0.58 | $-0.018 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 98 | KXNBAGAME-26DEC27MEMLAL-MEM | REJECT | 0.3946 | 0.38 | $0.43 | $-0.053 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 99 | KXNBAGAME-26DEC27MEMLAL-LAL | REJECT | 0.579975 | 0.5700000000000001 | $0.62 | $-0.057 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 100 | KXNBAGAME-26DEC27PHILAC-PHI | REJECT | 0.5966 | 0.71 | $0.75 | $-0.167 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 101 | KXNBAGAME-26DEC27PHILAC-LAC | BET | 0.38205 | 0.25 | $0.29 | $0.078 | 0.25 | 9/10 | AGREEMENT | 6 | no |
| 102 | KXNBAGAME-26DEC27CHAMIA-MIA | REJECT | 0.5597 | 0.65 | $0.67 | $-0.126 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 103 | KXNBAGAME-26DEC27CHAMIA-CHA | BET | 0.429025 | 0.32999999999999996 | $0.35 | $0.063 | 0.25 | 9/10 | AGREEMENT | 7 | no |
| 104 | KXNBAGAME-26DEC27MILORL-ORL | REJECT | 0.654525 | 0.73 | $0.76 | $-0.118 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 105 | KXNBAGAME-26DEC27MILORL-MIL | BET | 0.33025 | 0.24 | $0.27 | $0.046 | 0.25 | 8/10 | AGREEMENT, LIQUIDITY | 8 | no |
| 106 | KXNBAGAME-26DEC27OKCHOU-OKC | BET | 0.42412500000000003 | 0.28 | $0.29 | $0.120 | 0.25 | 8/10 | AGREEMENT, LIQUIDITY | 9 | no |
| 107 | KXNBAGAME-26DEC27OKCHOU-HOU | REJECT | 0.5706249999999999 | 0.71 | $0.72 | $-0.163 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 108 | KXNBAGAME-26DEC28MINDEN-MIN | REJECT | 0.44895 | 0.42000000000000004 | $0.47 | $-0.038 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 109 | KXNBAGAME-26DEC28MINDEN-DEN | REJECT | 0.5251 | 0.53 | $0.58 | $-0.072 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 110 | KXNBAGAME-26DEC28CLEBOS-CLE | BET | 0.32357499999999995 | 0.18999999999999995 | $0.21 | $0.102 | 0.25 | 9/10 | AGREEMENT | 10 | no |
| 111 | KXNBAGAME-26DEC28CLEBOS-BOS | REJECT | 0.6656 | 0.79 | $0.81 | $-0.155 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 112 | KXNBAGAME-26DEC29MILOKC-OKC | REJECT | 0.712275 | 0.73 | $0.77 | $-0.070 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 113 | KXNBAGAME-26DEC29MILOKC-MIL | REJECT | 0.266875 | 0.22999999999999998 | $0.27 | $-0.017 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 114 | KXNBAGAME-26DEC29HOULAL-LAL | REJECT | 0.464425 | 0.47 | $0.58 | $-0.133 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 115 | KXNBAGAME-26DEC29HOULAL-HOU | REJECT | 0.479725 | 0.42000000000000004 | $0.53 | $-0.068 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 116 | KXNBAGAME-26DEC29CHIATL-CHI | REJECT | 0.3706 | 0.32999999999999996 | $0.37 | $-0.016 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 117 | KXNBAGAME-26DEC29CHIATL-ATL | REJECT | 0.60905 | 0.63 | $0.67 | $-0.076 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 118 | KXNBAGAME-26DEC29MIADAL-MIA | REJECT | 0.54025 | 0.49 | $0.55 | $-0.027 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 119 | KXNBAGAME-26DEC29MIADAL-DAL | REJECT | 0.429075 | 0.44999999999999996 | $0.51 | $-0.098 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 120 | KXNBAGAME-26DEC29ORLCHA-ORL | REJECT | 0.43005000000000004 | 0.41000000000000003 | $0.47 | $-0.057 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 121 | KXNBAGAME-26DEC29ORLCHA-CHA | REJECT | 0.53925 | 0.53 | $0.59 | $-0.068 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 122 | KXNBAGAME-26DEC29BKNPOR-POR | REJECT | 0.635675 | 0.6599999999999999 | $0.70 | $-0.079 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 123 | KXNBAGAME-26DEC29BKNPOR-BKN | REJECT | 0.34340000000000004 | 0.30000000000000004 | $0.34 | $-0.012 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 124 | KXNBAGAME-26DEC29PHISAC-SAC | REJECT | 0.34287500000000004 | 0.30000000000000004 | $0.38 | $-0.054 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 125 | KXNBAGAME-26DEC29PHISAC-PHI | REJECT | 0.616325 | 0.62 | $0.70 | $-0.098 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 126 | KXNRA-SEED-AUREMP-AUR | REJECT | 0.5734519173919344 | 0.58 | $0.58 | $-0.024 | 0 | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 127 | KXNRA-SEEDP001-PROP | REJECT | 0.19685 | 0.51 | $0.51 | $-0.331 | 0 | 5/10 | EDGE_EV, FRESHNESS, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 128 | KXNRA-SEEDP002-PROP | REJECT | 0.63105 | 0.51 | $0.51 | $0.104 | 0.25 | 7/10 | FRESHNESS, LIQUIDITY, PROVENANCE | — | no |
| 129 | KXNRA-SEEDP025-PROP | REJECT | 0.0012 | 0.51 | $0.51 | $-0.526 | 0 | 5/10 | EDGE_EV, FRESHNESS, LIQUIDITY, PROVENANCE, RISK_LIMITS | — | no |
| 130 | KXNRA-SEEDP026-PROP | REJECT | 0.77475 | 0.51 | $0.51 | $0.247 | 0.25 | 7/10 | FRESHNESS, LIQUIDITY, PROVENANCE | — | no |
| 131 | KXNFL-SEED-MTNSUM-MTN | REJECT | 0.5519856657415272 | 0.61 | $0.61 | $-0.075 | 0 | 5/10 | AGREEMENT, EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 132 | KXNRA-SEED-HARLAK-HAR | REJECT | 0.5382170287040378 | 0.47 | $0.47 | $0.051 | 0.25 | 7/10 | AGREEMENT, FRESHNESS, PROVENANCE | — | no |
| 133 | KXNCAAM-SEED-GLKPA | REJECT | 0.6794376870436926 | 0.66 | $0.66 | $0.004 | 0 | 6/10 | EDGE_EV, FRESHNESS, PROVENANCE, RISK_LIMITS | — | no |
| 134 | KXNBAGAME-26DEC26PHXDAL-PHX | REJECT | 0.490425 | 0.4 | $0.43 | $0.043 | 0.25 | 7/10 | AGREEMENT, LIQUIDITY, RISK_LIMITS | — | no |
| 135 | KXNBAGAME-26DEC26PHXDAL-DAL | REJECT | 0.49460000000000004 | 0.5700000000000001 | $0.60 | $-0.122 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 136 | KXNBAGAME-26DEC26MEMLAC-MEM | REJECT | 0.583525 | 0.75 | $0.76 | $-0.189 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 137 | KXNBAGAME-26DEC26MEMLAC-LAC | REJECT | 0.4113 | 0.24 | $0.25 | $0.148 | 0.25 | 8/10 | AGREEMENT, RISK_LIMITS | — | no |
| 138 | KXNBAGAME-26DEC26CHAATL-CHA | REJECT | 0.433525 | 0.33999999999999997 | $0.35 | $0.068 | 0.25 | 8/10 | AGREEMENT, RISK_LIMITS | — | no |
| 139 | KXNBAGAME-26DEC26CHAATL-ATL | REJECT | 0.5603 | 0.65 | $0.66 | $-0.115 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 140 | KXNBAGAME-26DEC26TORORL-TOR | BET | 0.46225 | 0.4 | $0.41 | $0.035 | 0.25 | 10/10 | none | — | no |
| 141 | KXNBAGAME-26DEC26TORORL-ORL | REJECT | 0.5317750000000001 | 0.5900000000000001 | $0.60 | $-0.085 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 142 | KXNBAGAME-26DEC26DETCHI-DET | REJECT | 0.6209500000000001 | 0.5900000000000001 | $0.60 | $0.004 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 143 | KXNBAGAME-26DEC26DETCHI-CHI | REJECT | 0.373475 | 0.4 | $0.41 | $-0.053 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 144 | KXNBAGAME-26DEC27INDDEN-IND | REJECT | 0.3349 | 0.31999999999999995 | $0.33 | $-0.011 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 145 | KXNBAGAME-26DEC27INDDEN-DEN | REJECT | 0.660125 | 0.6699999999999999 | $0.68 | $-0.035 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 146 | KXNBAGAME-26DEC27PORDET-POR | REJECT | 0.405175 | 0.41000000000000003 | $0.44 | $-0.052 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 147 | KXNBAGAME-26DEC27PORDET-DET | REJECT | 0.578925 | 0.56 | $0.59 | $-0.028 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 148 | KXNBAGAME-26DEC27MEMLAL-MEM | REJECT | 0.3896 | 0.37 | $0.40 | $-0.027 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 149 | KXNBAGAME-26DEC27MEMLAL-LAL | REJECT | 0.594975 | 0.6 | $0.63 | $-0.051 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 150 | KXNBAGAME-26DEC27PHILAC-PHI | REJECT | 0.5966 | 0.71 | $0.75 | $-0.167 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 151 | KXNBAGAME-26DEC27PHILAC-LAC | REJECT | 0.38205 | 0.25 | $0.29 | $0.078 | 0.25 | 8/10 | AGREEMENT, RISK_LIMITS | — | no |
| 152 | KXNBAGAME-26DEC27CHAMIA-MIA | REJECT | 0.5847 | 0.7 | $0.71 | $-0.140 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 153 | KXNBAGAME-26DEC27CHAMIA-CHA | REJECT | 0.409025 | 0.29000000000000004 | $0.30 | $0.094 | 0.25 | 8/10 | AGREEMENT, RISK_LIMITS | — | no |
| 154 | KXNBAGAME-26DEC27MILORL-ORL | REJECT | 0.654525 | 0.73 | $0.75 | $-0.109 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 155 | KXNBAGAME-26DEC27MILORL-MIL | REJECT | 0.33525 | 0.25 | $0.27 | $0.051 | 0.25 | 7/10 | AGREEMENT, LIQUIDITY, RISK_LIMITS | — | no |
| 156 | KXNBAGAME-26DEC27OKCHOU-OKC | REJECT | 0.42412500000000003 | 0.28 | $0.30 | $0.109 | 0.25 | 7/10 | AGREEMENT, LIQUIDITY, RISK_LIMITS | — | no |
| 157 | KXNBAGAME-26DEC27OKCHOU-HOU | REJECT | 0.565625 | 0.7 | $0.72 | $-0.168 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 158 | KXNBAGAME-26DEC28MINDEN-MIN | REJECT | 0.43895 | 0.4 | $0.44 | $-0.018 | 0 | 7/10 | EDGE_EV, EDGE_VS_MARKET, RISK_LIMITS | — | no |
| 159 | KXNBAGAME-26DEC28MINDEN-DEN | REJECT | 0.5401 | 0.56 | $0.60 | $-0.077 | 0 | 8/10 | EDGE_EV, RISK_LIMITS | — | no |
| 160 | KXNBAGAME-26DEC28CLEBOS-CLE | REJECT | 0.34357499999999996 | 0.22999999999999998 | $0.25 | $0.080 | 0.25 | 8/10 | AGREEMENT, RISK_LIMITS | — | no |
| 161 | KXNBAGAME-26DEC28CLEBOS-BOS | REJECT | 0.6456 | 0.75 | $0.77 | $-0.137 | 0 | 7/10 | AGREEMENT, EDGE_EV, RISK_LIMITS | — | no |
| 162 | KXNBAGAME-26DEC29MILOKC-OKC | REJECT | 0.722275 | 0.75 | $0.77 | $-0.060 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 163 | KXNBAGAME-26DEC29MILOKC-MIL | REJECT | 0.266875 | 0.22999999999999998 | $0.25 | $0.004 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 164 | KXNBAGAME-26DEC29HOULAL-LAL | REJECT | 0.439425 | 0.42000000000000004 | $0.46 | $-0.038 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 165 | KXNBAGAME-26DEC29HOULAL-HOU | REJECT | 0.539725 | 0.54 | $0.58 | $-0.057 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 166 | KXNBAGAME-26DEC29CHIATL-CHI | REJECT | 0.36060000000000003 | 0.31000000000000005 | $0.35 | $-0.005 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 167 | KXNBAGAME-26DEC29CHIATL-ATL | REJECT | 0.61905 | 0.65 | $0.69 | $-0.086 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 168 | KXNBAGAME-26DEC29MIADAL-MIA | REJECT | 0.54025 | 0.49 | $0.52 | $0.003 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 169 | KXNBAGAME-26DEC29MIADAL-DAL | REJECT | 0.444075 | 0.48 | $0.51 | $-0.083 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 170 | KXNBAGAME-26DEC29ORLCHA-ORL | REJECT | 0.46004999999999996 | 0.47 | $0.52 | $-0.077 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 171 | KXNBAGAME-26DEC29ORLCHA-CHA | REJECT | 0.51425 | 0.48 | $0.53 | $-0.033 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 172 | KXNBAGAME-26DEC29BKNPOR-POR | REJECT | 0.635675 | 0.6599999999999999 | $0.72 | $-0.098 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 173 | KXNBAGAME-26DEC29BKNPOR-BKN | REJECT | 0.33340000000000003 | 0.28 | $0.34 | $-0.022 | 0 | 6/10 | EDGE_EV, EDGE_VS_MARKET, LIQUIDITY, RISK_LIMITS | — | no |
| 174 | KXNBAGAME-26DEC29PHISAC-SAC | REJECT | 0.312875 | 0.24 | $0.27 | $0.029 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 175 | KXNBAGAME-26DEC29PHISAC-PHI | REJECT | 0.671325 | 0.73 | $0.76 | $-0.101 | 0 | 7/10 | EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |
| 176 | KXNBAGAME-26DEC29LACIND-LAC | BET | 0.447625 | 0.29000000000000004 | $0.32 | $0.112 | 0.25 | 8/10 | AGREEMENT, LIQUIDITY | — | no |
| 177 | KXNBAGAME-26DEC29LACIND-IND | REJECT | 0.536725 | 0.6799999999999999 | $0.71 | $-0.188 | 0 | 6/10 | AGREEMENT, EDGE_EV, LIQUIDITY, RISK_LIMITS | — | no |


## Rankings — trades, event types and strategies

ROI is calculated only for rows with stored numeric PnL. Rankings with fewer than three known-PnL trades are explicitly low-sample.

### Best trades by ROI

| Trade | Ticker | Category | PnL $ | ROI | API status | Gates |
|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | NBA | $-1.25 | -50.0% | not observed | 9/10 |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | NBA | — | — | not observed | 9/10 |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | NBA | — | — | not observed | 8/10 |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | NBA | — | — | not observed | 9/10 |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | NBA | — | — | not observed | 9/10 |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | NBA | — | — | not observed | 9/10 |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | NBA | — | — | not observed | 9/10 |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | NBA | — | — | not observed | 8/10 |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | NBA | — | — | not observed | 8/10 |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | NBA | — | — | not observed | 9/10 |


### Event type / league ranking

| League | Trades | Known PnL | PnL $ | ROI | Win rate | Avg gates | Open |
|---|---|---|---|---|---|---|---|
| NBA | 10 | 1 | $-1.25 | -50.0% | 0.0% | 87.0% | 9 |


### Strategy ranking

| Strategy | Trades | Known PnL | PnL $ | ROI | Win rate | Avg gates |
|---|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 10 | 1 | $-1.25 | -50.0% | 0.0% | 87.0% |


## Validation-gate evidence and 75% rule

An executable BET requires exactly ten distinct gates, at least 8/10 passes (75% rounds up), and both hard gates `PROVENANCE` and `RISK_LIMITS`. Incomplete gate sets never improve the ratio by dropping NA gates.

| Gate | Evaluations | Passes | Pass rate |
|---|---|---|---|
| AGREEMENT | 177 | 118 | 66.7% |
| CONCENTRATION | 177 | 177 | 100.0% |
| EDGE_EV | 177 | 53 | 29.9% |
| EDGE_VS_MARKET | 89 | 67 | 75.3% |
| EVENT_INTEGRITY | 89 | 89 | 100.0% |
| FRESHNESS | 177 | 160 | 90.4% |
| INJURY_RISK | 88 | 88 | 100.0% |
| LIQUIDITY | 177 | 83 | 46.9% |
| LUCK_BAND | 88 | 88 | 100.0% |
| PROVENANCE | 177 | 89 | 50.3% |
| RISK_LIMITS | 177 | 42 | 23.7% |
| SAMPLE_MC | 177 | 177 | 100.0% |


## Standardized 1-unit confidence staking audit

The frozen v2 policy is High 1.0u / Medium 0.5u / Low 0.25u / zero for non-positive EV, with one unit defined as 1% of the configured demo bankroll. This audit reports stored units; it does not retroactively rewrite frozen strategies.

| Stored units | Signals | Local trades |
|---|---|---|
| 0 | 124 | 0 |
| 0.25 | 35 | 10 |
| 2 | 6 | 0 |
| 4 | 6 | 0 |
| 5 | 6 | 0 |


## Time ↔ price research

Pearson correlation of Unix timestamp vs valid two-sided YES mid; descriptive only, not a predictive or causal estimate. Jump chains reset on invalid/one-sided books and gaps >3600s. Correlation leaders below require at least 20 valid ticks; longer-series counts are in the JSON artifact.

| Ticker | Valid ticks | Duration s | Start $ → end $ | Total move $ | Max move $ | Time/price r |
|---|---|---|---|---|---|---|
| KXNBATOTAL-26DEC26MEMLAC-239 | 22 | 27312.7 | 0.155 → 0.155 | -0.000 | 0.000 | -0.9533 |
| KXNBATOTAL-26DEC26NOPBKN-240 | 22 | 27312.7 | 0.215 → 0.215 | -0.000 | 0.000 | -0.9533 |
| KXNBATOTAL-26DEC26CHAATL-197 | 22 | 27312.7 | 0.860 → 0.875 | +0.015 | 0.005 | 0.9322 |
| KXNBAGAME-26DEC29ORLCHA-ORL | 32 | 39381.2 | 0.445 → 0.545 | +0.100 | 0.030 | 0.9313 |
| KXNBAGAME-26DEC29ORLCHA-CHA | 32 | 39381.2 | 0.550 → 0.455 | -0.095 | 0.055 | -0.9292 |
| KXNBASPREAD-26DEC26PORWAS-POR7 | 22 | 27312.7 | 0.470 → 0.485 | +0.015 | 0.010 | 0.9227 |
| KXNBAGAME-26DEC29MIADAL-MIA | 35 | 41460.6 | 0.520 → 0.490 | -0.030 | 0.010 | -0.9218 |
| KXNBATOTAL-26DEC26PORWAS-202 | 22 | 27312.7 | 0.890 → 0.905 | +0.015 | 0.005 | 0.9169 |
| KXNBATOTAL-26DEC26PORWAS-200 | 22 | 27312.7 | 0.910 → 0.925 | +0.015 | 0.005 | 0.9169 |
| KXNBATOTAL-26DEC26PHXDAL-247 | 22 | 27312.7 | 0.090 → 0.075 | -0.015 | 0.005 | -0.9168 |
| KXNFLGAME-26DEC27ARINO-ARI | 35 | 41460.7 | 0.285 → 0.275 | -0.010 | 0.010 | -0.9151 |
| KXNBAGAME-26DEC28MINDEN-MIN | 35 | 41460.6 | 0.445 → 0.420 | -0.025 | 0.020 | -0.9123 |
| KXNBAGAME-26DEC26NOPBKN-NOP | 35 | 41460.6 | 0.435 → 0.465 | +0.030 | 0.020 | 0.9091 |
| KXNBAGAME-26DEC26TORORL-TOR | 35 | 41460.6 | 0.420 → 0.395 | -0.025 | 0.010 | -0.9074 |
| KXNBASPREAD-26DEC26PHXDAL-PHX3 | 22 | 27312.7 | 0.340 → 0.370 | +0.030 | 0.010 | 0.9071 |
| KXNFLGAME-27JAN03LARTB-LAR | 35 | 41460.6 | 0.660 → 0.625 | -0.035 | 0.015 | -0.9057 |
| KXNBAGAME-26DEC26CHAATL-CHA | 35 | 41460.6 | 0.370 → 0.335 | -0.035 | 0.015 | -0.9048 |
| KXNBAGAME-26DEC26CHAATL-ATL | 35 | 41460.6 | 0.625 → 0.665 | +0.040 | 0.015 | 0.9020 |
| KXNBASPREAD-26DEC26PORWAS-POR30 | 22 | 27312.7 | 0.035 → 0.045 | +0.010 | 0.005 | 0.9018 |
| KXNBATOTAL-26DEC26PORWAS-216 | 22 | 27312.7 | 0.650 → 0.665 | +0.015 | 0.005 | 0.8988 |
| KXNBATOTAL-26DEC26CHAATL-205 | 22 | 27312.7 | 0.730 → 0.750 | +0.020 | 0.005 | 0.8984 |
| KXNFLGAME-27JAN03LARTB-TB | 35 | 41460.6 | 0.340 → 0.375 | +0.035 | 0.015 | 0.8978 |
| KXNBASPREAD-26DEC26MEMLAC-MEM8 | 22 | 27312.7 | 0.540 → 0.555 | +0.015 | 0.010 | 0.8976 |
| KXNBAGAME-26DEC26PHXDAL-PHX | 35 | 41460.6 | 0.355 → 0.420 | +0.065 | 0.020 | 0.8967 |
| KXNBASPREAD-26DEC26TORORL-TOR2 | 22 | 27312.7 | 0.385 → 0.375 | -0.010 | 0.005 | -0.8946 |
| KXNBASPREAD-26DEC26TORORL-ORL9 | 22 | 27312.7 | 0.345 → 0.355 | +0.010 | 0.005 | 0.8946 |
| KXNBATOTAL-26DEC26PORWAS-244 | 22 | 27312.7 | 0.140 → 0.125 | -0.015 | 0.010 | -0.8943 |
| KXNBATOTAL-26DEC26MEMLAC-249 | 22 | 27312.7 | 0.070 → 0.055 | -0.015 | 0.010 | -0.8928 |
| KXNBATOTAL-26DEC26PHXDAL-229 | 22 | 27312.7 | 0.360 → 0.335 | -0.025 | 0.015 | -0.8905 |
| KXNBAGAME-26DEC26NOPBKN-BKN | 35 | 41460.6 | 0.580 → 0.535 | -0.045 | 0.030 | -0.8905 |
| KXNBATOTAL-26DEC26MEMLAC-221 | 22 | 27312.7 | 0.485 → 0.475 | -0.010 | 0.005 | -0.8903 |
| KXNBASPREAD-26DEC26PHXDAL-PHX2 | 22 | 27312.7 | 0.375 → 0.395 | +0.020 | 0.010 | 0.8903 |
| KXNBASPREAD-26DEC26MEMLAC-MEM29 | 22 | 27312.8 | 0.045 → 0.070 | +0.025 | 0.020 | 0.8885 |
| KXNBASPREAD-26DEC26PHXDAL-PHX9 | 22 | 27312.7 | 0.190 → 0.215 | +0.025 | 0.020 | 0.8880 |
| KXNBATOTAL-26DEC26TORORL-198 | 22 | 27312.7 | 0.850 → 0.865 | +0.015 | 0.005 | 0.8874 |
| KXNBASPREAD-26DEC26MEMLAC-MEM6 | 22 | 27312.8 | 0.605 → 0.615 | +0.010 | 0.005 | 0.8866 |
| KXNBASPREAD-26DEC26PHXDAL-PHX5 | 22 | 27312.7 | 0.280 → 0.310 | +0.030 | 0.025 | 0.8862 |
| KXNBAGAME-26DEC26TORORL-ORL | 35 | 41460.6 | 0.580 → 0.605 | +0.025 | 0.015 | 0.8861 |
| KXNBASPREAD-26DEC26MEMLAC-MEM14 | 22 | 27312.7 | 0.335 → 0.355 | +0.020 | 0.015 | 0.8858 |
| KXNBASPREAD-26DEC26NOPBKN-NOP10 | 22 | 27312.7 | 0.205 → 0.235 | +0.030 | 0.010 | 0.8842 |
| KXNBASPREAD-26DEC26PHXDAL-PHX4 | 22 | 27312.7 | 0.315 → 0.340 | +0.025 | 0.015 | 0.8835 |
| KXNBATOTAL-26DEC26TORORL-234 | 22 | 27312.7 | 0.160 → 0.150 | -0.010 | 0.005 | -0.8816 |
| KXNBATOTAL-26DEC26NOPBKN-228 | 22 | 27312.7 | 0.445 → 0.435 | -0.010 | 0.005 | -0.8808 |
| KXNBASPREAD-26DEC26NOPBKN-NOP16 | 22 | 27312.7 | 0.105 → 0.115 | +0.010 | 0.005 | 0.8807 |
| KXNBASPREAD-26DEC26NOPBKN-NOP14 | 22 | 27312.7 | 0.135 → 0.145 | +0.010 | 0.005 | 0.8807 |
| KXNBASPREAD-26DEC26MEMLAC-MEM35 | 22 | 27312.8 | 0.035 → 0.025 | -0.010 | 0.005 | -0.8807 |
| KXNFLGAME-26DEC26CININD-CIN | 35 | 41460.7 | 0.785 → 0.795 | +0.010 | 0.010 | 0.8785 |
| KXNBATOTAL-26DEC26PORWAS-236 | 22 | 27312.7 | 0.245 → 0.230 | -0.015 | 0.015 | -0.8783 |
| KXNBASPREAD-26DEC26CHAATL-ATL10 | 22 | 27312.7 | 0.345 → 0.365 | +0.020 | 0.010 | 0.8772 |
| KXNBASPREAD-26DEC26MEMLAC-LAC18 | 22 | 27312.7 | 0.030 → 0.020 | -0.010 | 0.010 | -0.8756 |


Valid two-sided jumps found: **348**; stored move rows: **4231**; stored moves from zero: **3186**; stored moves without news URLs: **4210**; stored moves with news URLs: **21**.

| Ticker | Time UTC | From $ | To $ | Move $ | Seconds to close | News |
|---|---|---|---|---|---|---|
| KXNBAGAME-26DEC25OKCMIN-MIN | 2026-12-26T03:40:22.031815Z | 0.045 | 0.995 | +0.950 | 163178 | NO_NEWS_FOUND |
| KXNBAREB-26DEC25PHILAL-PHILJAMES23-12 | 2026-12-26T00:28:04.860551Z | 0.080 | 0.895 | +0.815 | 163915 | NO_NEWS_FOUND |
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-4 | 2026-12-26T06:20:29.895544Z | 0.250 | 0.995 | +0.745 | 162570 | NO_NEWS_FOUND |
| KXNFLREC-26DEC25LARSEA-SEACKUPP10-1 | 2026-12-26T04:28:22.804279Z | 0.285 | 0.995 | +0.710 | 161197 | NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable |
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-4 | 2026-12-26T04:28:22.870272Z | 0.150 | 0.730 | +0.580 | 169297 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-4 | 2026-12-26T03:15:59.923040Z | 0.430 | 0.995 | +0.565 | 164640 | NO_NEWS_FOUND |
| KXEBASKETBALLGAME-26DEC260125WEMBDAVI-WEMB | 2026-12-26T06:51:02.186546Z | 0.505 | 0.995 | +0.490 | 1208038 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25DENGSW-GSWSCURRY30-8 | 2026-12-26T05:22:04.963135Z | 0.505 | 0.015 | -0.490 | 166075 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25OKCMIN-MINDDIVINCENZO0-1 | 2026-12-26T02:09:34.135291Z | 0.995 | 0.505 | -0.490 | 168626 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25DENGSW-GSWBWILLIAMS10-4 | 2026-12-26T02:56:55.425408Z | 0.505 | 0.020 | -0.485 | 174785 | NOT_LOOKED_UP |
| KXNBAREB-26DEC25DENGSW-GSWBPODZIEMSKI2-10 | 2026-12-26T05:22:04.975643Z | 0.505 | 0.020 | -0.485 | 166075 | NO_NEWS_FOUND |
| KXNBAAST-26DEC25DENGSW-GSWCBASSEY28-6 | 2026-12-26T03:40:24.938237Z | 0.505 | 0.025 | -0.480 | 172175 | NOT_LOOKED_UP |
| KXNCAAFGAME-26DEC26ILLUNC-ILL | 2026-12-26T06:20:25.437384Z | 0.755 | 0.275 | -0.480 | 223775 | NO_NEWS_FOUND |
| KXNBAAST-26DEC25DENGSW-GSWYLENDEBORG1-10 | 2026-12-26T05:22:04.966202Z | 0.505 | 0.030 | -0.475 | 166075 | NO_NEWS_FOUND |
| KXNBAAST-26DEC25DENGSW-GSWCBASSEY28-6 | 2026-12-26T03:16:01.149777Z | 0.035 | 0.505 | +0.470 | 173639 | NO_NEWS_FOUND |
| KXNBAAST-26DEC25PHILAL-LALZWILLIAMS11-6 | 2026-12-25T21:41:33.771116Z | 0.505 | 0.035 | -0.470 | 173906 | NO_NEWS_FOUND |
| KXNBATOTAL-26DEC26CHAATL-243 | 2026-12-26T05:15:26.481781Z | 0.060 | 0.530 | +0.470 | 227674 | NO_NEWS_FOUND |
| KXIDNSLTOTAL-26DEC26MALDEW-7 | 2026-12-26T09:50:35.217861Z | 0.505 | 0.035 | -0.470 | 167965 | NOT_LOOKED_UP |
| KXNBAPTS-26DEC25DENGSW-DENJMURRAY27-40 | 2026-12-26T05:22:04.974822Z | 0.505 | 0.035 | -0.470 | 166075 | NO_NEWS_FOUND |
| KXNBAREB-26DEC25DENGSW-GSWBWILLIAMS10-6 | 2026-12-26T03:40:24.989938Z | 0.505 | 0.035 | -0.470 | 172175 | NO_NEWS_FOUND |
| KXNBATOTAL-26DEC26CHAATL-243 | 2026-12-26T05:22:03.370227Z | 0.530 | 0.065 | -0.465 | 227277 | NOT_LOOKED_UP |
| KXNFLRECYDS-26DEC25LARSEA-SEAEWILSON23-5 | 2026-12-26T03:40:24.906327Z | 0.505 | 0.970 | +0.465 | 164075 | NEWS_FETCH_FAILED: HTTP Error 503: Service Unavailable |
| KXNBATEAMTOTAL-26DEC26PORWAS-POR100 | 2026-12-26T07:32:29.785229Z | 0.475 | 0.940 | +0.465 | 210450 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25DENGSW-GSWGSANTOS15-5 | 2026-12-25T23:59:34.017284Z | 0.505 | 0.045 | -0.460 | 185426 | NOT_LOOKED_UP |
| KXNBA4QTOTAL-26DEC26PORWAS-66 | 2026-12-26T08:37:43.776641Z | 0.060 | 0.510 | +0.450 | 206536 | NO_NEWS_FOUND |
| KXNBABLK-26DEC25DENGSW-DENCJOHNSON23-2 | 2026-12-26T02:56:55.414964Z | 0.055 | 0.505 | +0.450 | 174785 | NO_NEWS_FOUND |
| KXNBABLK-26DEC25DENGSW-GSWSCURRY30-2 | 2026-12-26T03:16:01.132500Z | 0.505 | 0.055 | -0.450 | 173639 | NOT_LOOKED_UP |
| KXNFLRECYDS-26DEC25BUFDEN-BUFKCOLEMAN0-5 | 2026-12-25T23:59:33.951810Z | 0.545 | 0.995 | +0.450 | 163826 | NO_NEWS_FOUND |
| KXNBA3PT-26DEC25DENGSW-GSWBWILLIAMS10-3 | 2026-12-26T02:56:55.426047Z | 0.505 | 0.060 | -0.445 | 174785 | NOT_LOOKED_UP |
| KXNBABLK-26DEC25DENGSW-DENCBRAUN0-2 | 2026-12-26T03:16:01.147776Z | 0.500 | 0.055 | -0.445 | 173639 | NOT_LOOKED_UP |


## Weather-market event study

Stored revisions: **12**; actuals: **0**; usable revision/price events: **9**. Sources: `{"SEED_SYNTHETIC": 12}`. Each event uses a 300.0s pre-revision lookback and at most a 900.0s post-revision window.

| Ticker | Revision UTC | Δforecast | Δprice $ | Response s | Source |
|---|---|---|---|---|---|
| KXHIGH-SEED-DEMO | 2026-12-25T20:11:18.568640Z | 2.5 | +0.0800 | 60.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T20:11:20.789115Z | 0.0 | +0.0800 | 57.8 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T20:12:06.492139Z | 0.0 | +0.0800 | 12.1 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T21:11:08.568640Z | -0.7999999999999972 | +0.0800 | 60.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T21:11:10.789115Z | 0.0 | +0.0800 | 57.8 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T21:11:56.492139Z | 0.0 | +0.0800 | 12.1 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T22:32:24.486641Z | -1.7000000000000028 | -0.1600 | 60.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-25T23:32:24.486641Z | 2.5 | +0.0800 | 60.0 | SEED_SYNTHETIC |
| KXHIGH-SEED-DEMO | 2026-12-26T00:32:14.486641Z | -0.7999999999999972 | +0.0800 | 60.0 | SEED_SYNTHETIC |


Exploratory beta (price USD per forecast unit): **0.02772869376104393**; correlation: **0.4954941735371298**. Synthetic SEED revisions are labeled and never presented as live weather evidence. The regression is exploratory; no actual weather outcome is inferred when actuals are absent.

## Daily sports markets and player props (USD · seconds)

Inventory is from stored rows and is not represented as a complete live universe when ingestion was truncated.

| League | Markets | Two-sided | Unpriced | Props |
|---|---|---|---|---|
| NBA | 9796 | 958 | 8838 | 2861 |
| NCAA Football | 368 | 29 | 339 | 0 |
| NCAA Men's Basketball | 333 | 7 | 326 | 0 |
| NCAA Women's Basketball | 100 | 0 | 100 | 0 |
| NFL | 4569 | 160 | 4409 | 3691 |
| Uncategorized | 11061 | 589 | 10472 | 0 |


### Upcoming full-game / sports markets

| Ticker | League | Bid $ | Ask $ | Mid $ | OI | Close UTC | Seconds |
|---|---|---|---|---|---|---|---|
| KXNFLGAME-26DEC25BUFDEN-BUF | NFL | 0.0 | 1.0 | 0.5 | 65594.1 | 2026-12-27T21:30:00Z | 86690 |
| KXNFLGAME-26DEC25BUFDEN-DEN | NFL | 0.0 | 1.0 | 0.5 | 67475.06 | 2026-12-27T21:30:00Z | 86690 |
| KXNBAGAME-26DEC25PHILAL-LAL | NBA | 0.0 | 1.0 | 0.5 | 46586.24 | 2026-12-27T22:00:00Z | 88490 |
| KXNBAGAME-26DEC25PHILAL-PHI | NBA | 0.0 | 1.0 | 0.5 | 45895.62 | 2026-12-27T22:00:00Z | 88490 |
| KXNBAGAME-26DEC25OKCMIN-MIN | NBA | 0.99 | 1.0 | 0.995 | 22805.47 | 2026-12-28T01:00:00Z | 99290 |
| KXNBAGAME-26DEC25OKCMIN-OKC | NBA | 0.0 | 1.0 | 0.5 | 22483 | 2026-12-28T01:00:00Z | 99290 |
| KXNFLGAME-26DEC25LARSEA-LAR | NFL | 0.0 | 1.0 | 0.5 | 146726.98 | 2026-12-28T01:15:00Z | 100190 |
| KXNFLGAME-26DEC25LARSEA-SEA | NFL | 0.0 | 1.0 | 0.5 | 54926.71 | 2026-12-28T01:15:00Z | 100190 |
| KXNBAGAME-26DEC25DENGSW-DEN | NBA | 0.98 | 0.99 | 0.985 | 29409.65 | 2026-12-28T03:30:00Z | 108290 |
| KXNBAGAME-26DEC25DENGSW-GSW | NBA | 0.01 | 0.03 | 0.02 | 25239.9 | 2026-12-28T03:30:00Z | 108290 |
| KXNCAAFGAME-26DEC26UVANW-NW | NCAA Football | 0.56 | 0.58 | 0.57 | 21140.79 | 2026-12-28T17:00:00Z | 156890 |
| KXNCAAFGAME-26DEC26UVANW-UVA | NCAA Football | 0.42 | 0.44 | 0.43 | 21481.63 | 2026-12-28T17:00:00Z | 156890 |
| KXNBAGAME-26DEC26PORWAS-POR | NBA | 0.67 | 0.69 | 0.68 | 68 | 2026-12-28T18:00:00Z | 160490 |
| KXNBAGAME-26DEC26PORWAS-WAS | NBA | 0.32 | 0.33 | 0.325 | 281.6 | 2026-12-28T18:00:00Z | 160490 |
| KXNCAAFGAME-26DEC26JMUPITT-JMU | NCAA Football | 0.72 | 0.73 | 0.725 | 1177.65 | 2026-12-28T19:00:00Z | 164090 |
| KXNCAAFGAME-26DEC26JMUPITT-PITT | NCAA Football | 0.27 | 0.28 | 0.275 | 1234.31 | 2026-12-28T19:00:00Z | 164090 |
| KXNBAGAME-26DEC26CHAATL-ATL | NBA | 0.66 | 0.67 | 0.665 | 136 | 2026-12-28T20:30:00Z | 169490 |
| KXNBAGAME-26DEC26CHAATL-CHA | NBA | 0.33 | 0.34 | 0.335 | 399.25 | 2026-12-28T20:30:00Z | 169490 |
| KXNCAAFGAME-26DEC26ILLUNC-ILL | NCAA Football | 0.27 | 0.28 | 0.275 | 44 | 2026-12-28T20:30:00Z | 169490 |
| KXNCAAFGAME-26DEC26ILLUNC-UNC | NCAA Football | 0.72 | 0.73 | 0.725 | 15 | 2026-12-28T20:30:00Z | 169490 |
| KXNFLGAME-26DEC26CININD-CIN | NFL | 0.79 | 0.8 | 0.795 | 48572.9 | 2026-12-28T21:30:00Z | 173090 |
| KXNFLGAME-26DEC26CININD-IND | NFL | 0.2 | 0.21 | 0.205 | 46834.87 | 2026-12-28T21:30:00Z | 173090 |
| KXNBAGAME-26DEC26INDUTA-IND | NBA | 0.56 | 0.58 | 0.57 | 534.14 | 2026-12-28T22:00:00Z | 174890 |
| KXNBAGAME-26DEC26INDUTA-UTA | NBA | 0.43 | 0.44 | 0.435 | 31 | 2026-12-28T22:00:00Z | 174890 |
| KXNCAAFGAME-26DEC26MRSHCMU-CMU | NCAA Football | 0.0 | 1.0 | 0.5 | 0 | 2026-12-28T22:30:00Z | 176690 |
| KXNCAAFGAME-26DEC26MRSHCMU-MRSH | NCAA Football | 0.0 | 1.0 | 0.5 | 1 | 2026-12-28T22:30:00Z | 176690 |
| KXNBAGAME-26DEC26NOPBKN-BKN | NBA | 0.53 | 0.54 | 0.535 | 62 | 2026-12-28T23:00:00Z | 178490 |
| KXNBAGAME-26DEC26NOPBKN-NOP | NBA | 0.46 | 0.47 | 0.465 | 44 | 2026-12-28T23:00:00Z | 178490 |
| KXNBAGAME-26DEC26TORORL-ORL | NBA | 0.6 | 0.61 | 0.605 | 137.21 | 2026-12-29T00:00:00Z | 182090 |
| KXNBAGAME-26DEC26TORORL-TOR | NBA | 0.39 | 0.4 | 0.395 | 55.07 | 2026-12-29T00:00:00Z | 182090 |
| KXNCAAFGAME-26DEC26MINNUCF-MINN | NCAA Football | 0.0 | 1.0 | 0.5 | 26 | 2026-12-29T00:30:00Z | 183890 |
| KXNCAAFGAME-26DEC26MINNUCF-UCF | NCAA Football | 0.73 | 1.0 | 0.865 | 6 | 2026-12-29T00:30:00Z | 183890 |
| KXNBAGAME-26DEC26DETCHI-CHI | NBA | 0.41 | 0.43 | 0.42 | 284.11 | 2026-12-29T01:00:00Z | 185690 |
| KXNBAGAME-26DEC26DETCHI-DET | NBA | 0.58 | 0.6 | 0.59 | 74 | 2026-12-29T01:00:00Z | 185690 |
| KXNBAGAME-26DEC26PHXDAL-DAL | NBA | 0.57 | 0.59 | 0.58 | 47 | 2026-12-29T01:00:00Z | 185690 |
| KXNBAGAME-26DEC26PHXDAL-PHX | NBA | 0.41 | 0.43 | 0.42 | 251 | 2026-12-29T01:00:00Z | 185690 |
| KXNFLGAME-26DEC26WASMIN-MIN | NFL | 0.75 | 0.76 | 0.755 | 1085.05 | 2026-12-29T01:00:00Z | 185690 |
| KXNFLGAME-26DEC26WASMIN-WAS | NFL | 0.24 | 0.25 | 0.245 | 1307.21 | 2026-12-29T01:00:00Z | 185690 |
| KXNBAGAME-26DEC26MEMLAC-LAC | NBA | 0.23 | 0.24 | 0.235 | 996.07 | 2026-12-29T03:30:00Z | 194690 |
| KXNBAGAME-26DEC26MEMLAC-MEM | NBA | 0.75 | 0.76 | 0.755 | 963 | 2026-12-29T03:30:00Z | 194690 |
| KXNFLGAME-26DEC27ARINO-ARI | NFL | 0.27 | 0.28 | 0.275 | 500 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27ARINO-NO | NFL | 0.72 | 0.73 | 0.725 | 506.88 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27CARPIT-CAR | NFL | 0.59 | 0.6 | 0.595 | 4277.73 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27CARPIT-PIT | NFL | 0.4 | 0.41 | 0.405 | 5006.41 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27CLEBAL-BAL | NFL | 0.6 | 0.61 | 0.605 | 2056.1 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27CLEBAL-CLE | NFL | 0.38 | 0.39 | 0.385 | 2186.48 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27LACMIA-LAC | NFL | 0.66 | 0.67 | 0.665 | 17 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27LACMIA-MIA | NFL | 0.32 | 0.33 | 0.325 | 840.56 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27NENYJ-NE | NFL | 0.41 | 0.43 | 0.42 | 31145.79 | 2026-12-29T18:00:00Z | 246890 |
| KXNFLGAME-26DEC27NENYJ-NYJ | NFL | 0.56 | 0.58 | 0.57 | 30585.51 | 2026-12-29T18:00:00Z | 246890 |


### Player-prop candidates

| Ticker | League | Bid $ | Ask $ | Mid $ | OI | Close UTC | Seconds |
|---|---|---|---|---|---|---|---|
| KXNFLPASSYDS-26DEC25GBCHI-CHICWILLIAMS18-100 | NFL | 0.01 | 1.0 | 0.505 | 0 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLPASSYDS-26DEC25GBCHI-CHICWILLIAMS18-125 | NFL | 0.0 | 1.0 | 0.5 | 17 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLREC-26DEC25GBCHI-GBCBROOKS30-1 | NFL | 0.0 | 1.0 | 0.5 | 14302.56 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLREC-26DEC25GBCHI-GBJSMITH18-7 | NFL | 0.0 | 1.0 | 0.5 | 2 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLREC-26DEC25GBCHI-GBJSMITH18-8 | NFL | 0.0 | 1.0 | 0.5 | 10 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHIDSWIFT4-5 | NFL | 0.0 | 1.0 | 0.5 | 1641.35 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHIKMONANGAI25-5 | NFL | 0.0 | 1.0 | 0.5 | 27990.46 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHIKRAYMOND14-5 | NFL | 0.0 | 1.0 | 0.5 | 399.91 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHILBURDEN10-10 | NFL | 0.01 | 1.0 | 0.505 | 0 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHILBURDEN10-15 | NFL | 0.01 | 1.0 | 0.505 | 0 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHILBURDEN10-20 | NFL | 0.0 | 1.0 | 0.5 | 15 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHIRODUNZE15-15 | NFL | 0.01 | 1.0 | 0.505 | 0 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHIRODUNZE15-20 | NFL | 0.0 | 1.0 | 0.5 | 2 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHISROUSH87-5 | NFL | 0.0 | 1.0 | 0.5 | 1323.84 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-CHIZTHOMAS13-5 | NFL | 0.0 | 1.0 | 0.5 | 14529.45 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-GBCBROOKS30-5 | NFL | 0.0 | 1.0 | 0.5 | 13770.76 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-GBJJACOBS8-5 | NFL | 0.0 | 1.0 | 0.5 | 116.52 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-GBJSMITH18-5 | NFL | 0.0 | 1.0 | 0.5 | 2274.69 | 2026-12-27T18:00:00Z | 74090 |
| KXNFLRECYDS-26DEC25GBCHI-GBMREDMAN86-5 | NFL | 0.0 | 1.0 | 0.5 | 13475.37 | 2026-12-27T18:00:00Z | 74090 |
| KXNBAAST-26DEC25MIABOS-MIAPLARSSON9-2 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAAST-26DEC25MIABOS-MIAPLARSSON9-4 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAAST-26DEC25MIABOS-MIAPLARSSON9-6 | NBA | 0.0 | 1.0 | 0.5 | 5 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAASTPROT-26DEC25MIABOS-MIAPLARSSON9-2 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAASTPROT-26DEC25MIABOS-MIAPLARSSON9-4 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAASTPROT-26DEC25MIABOS-MIAPLARSSON9-6 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBABLK-26DEC25MIABOS-BOSMROBINSON4-1 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBABLK-26DEC25MIABOS-BOSMROBINSON4-2 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBABLK-26DEC25MIABOS-BOSMROBINSON4-3 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBABLKPROT-26DEC25MIABOS-BOSMROBINSON4-1 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBABLKPROT-26DEC25MIABOS-BOSMROBINSON4-2 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBABLKPROT-26DEC25MIABOS-BOSMROBINSON4-3 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPRA-26DEC25MIABOS-BOSPPRITCHARD11-15 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPRA-26DEC25MIABOS-MIAKTHOMPSON11-10 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPRAPROT-26DEC25MIABOS-BOSPPRITCHARD11-15 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPRAPROT-26DEC25MIABOS-MIAKTHOMPSON11-10 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPTS-26DEC25MIABOS-BOSJTATUM0-40 | NBA | 0.01 | 0.02 | 0.015 | 10 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPTS-26DEC25MIABOS-MIAPLARSSON9-5 | NBA | 0.02 | 0.25 | 0.135 | 50 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAPTSPROT-26DEC25MIABOS-MIAPLARSSON9-5 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREB-26DEC25MIABOS-BOSJTATUM0-14 | NBA | 0.01 | 1.0 | 0.505 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREB-26DEC25MIABOS-BOSJWALSH27-10 | NBA | 0.0 | 0.0 | 0.0 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREB-26DEC25MIABOS-BOSJWALSH27-12 | NBA | 0.0 | 0.0 | 0.0 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREB-26DEC25MIABOS-BOSSHAUSER30-2 | NBA | 0.13 | 0.15 | 0.14 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREB-26DEC25MIABOS-BOSSHAUSER30-4 | NBA | 0.0 | 0.02 | 0.01 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREB-26DEC25MIABOS-BOSSHAUSER30-6 | NBA | 0.0 | 0.02 | 0.01 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREBPROT-26DEC25MIABOS-BOSSHAUSER30-2 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREBPROT-26DEC25MIABOS-BOSSHAUSER30-4 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBAREBPROT-26DEC25MIABOS-BOSSHAUSER30-6 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBASTL-26DEC25MIABOS-BOSPPRITCHARD11-1 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBASTL-26DEC25MIABOS-BOSPPRITCHARD11-2 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |
| KXNBASTL-26DEC25MIABOS-MIAPLARSSON9-1 | NBA | 0.0 | 1.0 | 0.5 | 0 | 2026-12-27T19:30:00Z | 79490 |


## Correlations and statistical limits

- Known-PnL trades: **1**. Gate-fraction vs PnL Pearson r: **None**. Stored EV vs PnL Pearson r: **None**.
- Category correlations are not estimated when there are fewer than three independent event categories or insufficient settled observations.
- Time/price correlations are descriptive and may be driven by mean reversion, market opening, or stale books; they are not causal news attribution.

## Limitations / connected tools for manual review

- Sandbox egress may block Kalshi and official sports hosts; only a GitHub Actions result can establish live API authentication.
- The local schema lacks Kalshi market `status`, `result`, and `settlement_ts`; lifecycle reconciliation is required before settlement claims.
- Market listing ingestion may be truncated at 20 pages; inventory counts are not complete-universe claims.
- ESPN/Tier-B and synthetic inputs must remain distinguishable from league-official inputs. No provenance gate is relaxed by this audit.
- Price jumps without news URLs are flagged, not assigned a cause. Weather actuals are absent in the current stored data.
- Recent connector limitations from the source database are preserved below for review; duplicates are historical log rows, not new findings.

| ID | Area | Issue | Impact | Workaround | Status |
|---|---|---|---|---|---|
| 74 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 73 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 72 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 71 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 70 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 69 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 68 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 67 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 66 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 65 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 64 | exits | demo SELL failed for trade 2 KXNBAGAME-26DEC25OKCMIN-OKC: HTTP 403 POST /portfolio/events/orders: {"error":{"code":"Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports,_Elections,_Politics,_Culture,_Tech_and_Science,_and_Mentions.","message":"Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions."}} | position remains OPEN; exit will be retried next cycle | check demo balance/position; deterministic exit client_order_id prevents duplicates | open |
| 63 | kalshi | market-slate order failed for KXNBAGAME-26DEC29LACIND-LAC: HTTP 403 POST /portfolio/events/orders: {"error":{"code":"Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports,_Elections,_Politics,_Culture,_Tech_and_Science,_and_Mentions.","message":"Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions."}} | signal logged; no position taken | retry next cycle | open |
| 62 | kalshi | market-slate order failed for KXNBAGAME-26DEC26TORORL-TOR: HTTP 403 POST /portfolio/events/orders: {"error":{"code":"Trading_is_not_currently_allowed_in_Washington_on_markets_in_Sports,_Elections,_Politics,_Culture,_Tech_and_Science,_and_Mentions.","message":"Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions."}} | signal logged; no position taken | retry next cycle | open |
| 61 | market_slate | club-code feed for NCAA Football carried no code field | market slate stays empty for this league | switch to a league-official abbreviation feed | open |
| 60 | market_slate | club-code feed for NFL carried no code field | market slate stays empty for this league | switch to a league-official abbreviation feed | open |
| 59 | pipeline | game SEED-NCAA-20261228-GLK-PAC provenance: no complete official provenance adapter for league "NCAA Men's Basketball"; game source is 'SEED_SYNTHETIC', not verified 'stats.nba.com'; home team stats lack official source/hash; home team stats lack matching nba_stats_opponent ingestion; home team stats lack matching nba_stats_advanced ingestion; away team stats lack official source/hash; away team stats lack matching nba_stats_opponent ingestion; away team stats lack matching nba_stats_advanced ingestion; one or more player rows lack official source/retrieval time; no parsed official injury rows; injury status is unknown | projection/rejection only; no demo order for this game | refresh the missing official inputs before execution | open |
| 58 | pipeline | game SEED-NBA-20261227-HAR-LAK provenance: game source is 'SEED_SYNTHETIC', not verified 'stats.nba.com'; home team stats lack official source/hash; home team stats lack matching nba_stats_opponent ingestion; home team stats lack matching nba_stats_advanced ingestion; away team stats lack official source/hash; away team stats lack matching nba_stats_opponent ingestion; away team stats lack matching nba_stats_advanced ingestion; one or more player rows lack official source/retrieval time; no parsed official injury rows; injury status is unknown | projection/rejection only; no demo order for this game | refresh the missing official inputs before execution | open |
| 57 | pipeline | game SEED-NFL-20261227-MTN-SUM provenance: no complete official provenance adapter for league 'NFL'; game source is 'SEED_SYNTHETIC', not verified 'stats.nba.com'; home team stats lack official source/hash; home team stats lack matching nba_stats_opponent ingestion; home team stats lack matching nba_stats_advanced ingestion; away team stats lack official source/hash; away team stats lack matching nba_stats_opponent ingestion; away team stats lack matching nba_stats_advanced ingestion; both teams need official player-stat rows for estimator B; no parsed official injury rows; injury status is unknown | projection/rejection only; no demo order for this game | refresh the missing official inputs before execution | open |
| 56 | pipeline | game SEED-NBA-20261226-AUR-EMP provenance: game source is 'SEED_SYNTHETIC', not verified 'stats.nba.com'; home team stats lack official source/hash; home team stats lack matching nba_stats_opponent ingestion; home team stats lack matching nba_stats_advanced ingestion; away team stats lack official source/hash; away team stats lack matching nba_stats_opponent ingestion; away team stats lack matching nba_stats_advanced ingestion; one or more player rows lack official source/retrieval time; injury row for 'Jamie Example 25' lacks verified official provenance | projection/rejection only; no demo order for this game | refresh the missing official inputs before execution | open |
| 55 | sports_data | partial official ingest errors: ['nba_stats_traditional: The read operation timed out', 'nba_stats_opponent: The read operation timed out', 'nba_stats_advanced: The read operation timed out', 'player stats: The read operation timed out', 'team abbreviations: no TEAM_ABBREVIATION values in official payloads; Kalshi ticker linker will fall back to title matching only', 'scoreboard 2026-12-26: The read operation timed out', 'scoreboard 2026-12-25: The read operation timed out'] | affected feeds stale this cycle; parsed rows still provenance-valid | check stats.nba.com endpoint responses in Actions logs | open |
| 54 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 53 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 52 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 51 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 50 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 49 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 48 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 47 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 46 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |
| 45 | kalshi | market listing truncated at 20 pages | universe incomplete this run | raise max_pages or filter by series | open |


## Questions to answer to materially improve performance

1. Which local order IDs are confirmed by a fresh signed GET /portfolio/orders response, and which are outside the API historical cutoff or on another shard/subaccount?
2. Why do BET signals without local trade rows have no order record: exchange rejection, duplicate suppression, or a pipeline exception?
3. Which positions are actually finalized yes/no in Kalshi, and when did settlement_ts occur? Do not infer a result from a price or an unverified game row.
4. Can a league-official schedule/statistics feed supply venue and completed-games denominators for every sports universe without weakening the provenance hard gate?
5. Do valid two-sided price series show repeatable time/price or forecast-revision effects out of sample, after excluding book-opening and one-sided-book artifacts?
6. What is the measured out-of-sample log-loss of each estimator and the market anchor before changing the blend weights or gate thresholds?
7. Are the current-season team-stat games_played values completed games or schedule length, and how does that denominator bias per-game ratings?
8. Can weather forecasts, revisions, actual observations, and Kalshi resolutions be joined by station/ticker/timestamp with provenance hashes before weather beta is used operationally?
9. What happened to each BET-without-trade signal listed in the integrity findings, and was the failure logged with a sanitized API error code?

## Integration handoff

This session intentionally did not edit shared `savehumanity/`, `data/`, `reports/`, `docs/`, root master links, or other agents’ claimed files. The integration agent should review the JSON findings, reconcile the API snapshot, and make any canonical schema/workflow changes through the designated owner.

Official API references used for the read-only capture design: [Kalshi Get Orders](https://docs.kalshi.com/api-reference/orders/get-orders), [Get Markets](https://docs.kalshi.com/api-reference/market/get-markets), and [Market Lifecycle](https://docs.kalshi.com/getting_started/market_lifecycle).
