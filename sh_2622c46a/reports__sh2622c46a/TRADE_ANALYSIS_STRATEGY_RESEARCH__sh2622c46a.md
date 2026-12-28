# TRADE ANALYSIS & STRATEGY RESEARCH — sh2622c46a

- Session: `sh2622c46a` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): 2026-12-28T00:37:13.048220+00:00 | Today (user tz): 2026-12-28
- Source DB (read-only): `data/savehumanity.db` sha256 `58740ad5eca7995e8145797b…` | Ledger verify: `{'ok': True, 'entries': 647, 'first_bad_seq': None, 'reason': ''}`
- Kalshi: DEMO only. Live probe present: False (sandbox egress blocked; see Limitations)
- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot


## Executive verdict (read this first)

- Verified OOS outcomes in DB: settlements=0, market_resolutions=0. **No strategy ROI claim is possible yet.**
- Real DEMO trades: 10 placed, 2 closed (PnL $-0.59 on $4.84 stake, ROI -0.122), 8 still resting/unfilled.
- Gate compliance recomputation: 0 mismatches / 193 signals.
- Stored >=$0.10 jump alerts: 4231 total, of which 3186 start at $0.00 (phantom). Clean re-derived jumps: 339.

## Every DEMO trade (entry + exit reasoning verbatim)

| # | Ticker | Status | Contracts@Price | Stake $ | PnL $ | ROI | Gates | Game |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | closed | 125@0.02 | $2.50 | -1.25 | -0.500 | 9/10 | 2026-12-25 Philadelphia 76ers @ Los Angeles Lakers |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | closed | 6@0.39 | $2.34 | 0.66 | 0.282 | 9/10 | 2026-12-25 Oklahoma City Thunder @ Minnesota Timberwolves |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | resting | 6@0.36 | $2.16 | n/a | n/a | 8/10 | 2026-12-26 Phoenix Suns @ Dallas Mavericks |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | resting | 10@0.25 | $2.50 | n/a | n/a | 9/10 | 2026-12-26 Memphis Grizzlies @ LA Clippers |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | resting | 6@0.37 | $2.22 | n/a | n/a | 9/10 | 2026-12-26 Charlotte Hornets @ Atlanta Hawks |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | resting | 8@0.29 | $2.32 | n/a | n/a | 9/10 | 2026-12-27 Philadelphia 76ers @ LA Clippers |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | resting | 7@0.35 | $2.45 | n/a | n/a | 9/10 | 2026-12-27 Charlotte Hornets @ Miami Heat |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | resting | 9@0.27 | $2.43 | n/a | n/a | 8/10 | 2026-12-27 Milwaukee Bucks @ Orlando Magic |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | resting | 8@0.29 | $2.32 | n/a | n/a | 8/10 | 2026-12-27 Oklahoma City Thunder @ Houston Rockets |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | resting | 11@0.21 | $2.31 | n/a | n/a | 9/10 | 2026-12-28 Cleveland Cavaliers @ Boston Celtics |

### Per-trade reasoning

#### Trade #1 — KXNBAGAME-26DEC25PHILAL-LAL (closed)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.239/contract at ask $0.02; tier=Low Low tier: disagreement=0.5215 EV=$0.2394/contract edge_pct=12.037 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.246; kelly=0.246; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 162878s
- Exit: HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.01 EV_now=$0.250) [exit_coid=sh-8c1364ac6a9f33001ae618e5]
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-789f-b2f1-be0806be0863

#### Trade #2 — KXNBAGAME-26DEC25OKCMIN-OKC (closed)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.39; tier=Low Low tier: disagreement=0.2101 EV=$0.0784/contract edge_pct=0.244 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.156; kelly=0.156; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 173678s
- Exit: THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports the position (entry=$0.39 now=$0.50 adverse=$-0.11 gain=$0.11 EV_now=$-0.032) [exit_coid=sh-fc11038f9d4eb4f23c7768b1]
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-7d64-9403-a2857c637592

#### Trade #3 — KXNBAGAME-26DEC26PHXDAL-PHX (resting)
- Entry: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.089/contract at ask $0.36; tier=Low Low tier: disagreement=0.2308 EV=$0.0893/contract edge_pct=0.293 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.165; kelly=0.165; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 260078s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-7550-a24e-027982ff1c8e

#### Trade #4 — KXNBAGAME-26DEC26MEMLAC-LAC (resting)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.138/contract at ask $0.25; tier=Low Low tier: disagreement=0.3626 EV=$0.1382/contract edge_pct=0.605 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.202; kelly=0.202; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 269078s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-76ab-90c1-b37d380d7f03

#### Trade #5 — KXNBAGAME-26DEC26CHAATL-CHA (resting)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.057/contract at ask $0.37; tier=Low Low tier: disagreement=0.1671 EV=$0.0572/contract edge_pct=0.199 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.117; kelly=0.117; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 243878s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-7bfc-8b08-1c29b31fa0c2

#### Trade #6 — KXNBAGAME-26DEC27PHILAC-LAC (resting)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.078/contract at ask $0.29; tier=Low Low tier: disagreement=0.2641 EV=$0.0776/contract edge_pct=0.317 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.130; kelly=0.130; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 350078s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-7cef-b25c-723c5dc9e442

#### Trade #7 — KXNBAGAME-26DEC27CHAMIA-CHA (resting)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.063/contract at ask $0.35; tier=Low Low tier: disagreement=0.1981 EV=$0.0631/contract edge_pct=0.226 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.122; kelly=0.122; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-7e94-8007-39a9caa6a790

#### Trade #8 — KXNBAGAME-26DEC27MILORL-MIL (resting)
- Entry: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.046/contract at ask $0.27; tier=Low Low tier: disagreement=0.1805 EV=$0.0465/contract edge_pct=0.223 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.083; kelly=0.083; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 339278s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-791f-957d-695e76ff02b6

#### Trade #9 — KXNBAGAME-26DEC27OKCHOU-OKC (resting)
- Entry: gates 8/10; 8/10 gates passed (80%) incl. hard gates; EV=$0.120/contract at ask $0.29; tier=Low Low tier: disagreement=0.2883 EV=$0.1197/contract edge_pct=0.463 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.189; kelly=0.189; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 330278s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-73d9-bade-be3ef2181605

#### Trade #10 — KXNBAGAME-26DEC28CLEBOS-CLE (resting)
- Entry: gates 9/10; 9/10 gates passed (90%) incl. hard gates; EV=$0.102/contract at ask $0.21; tier=Low Low tier: disagreement=0.2672 EV=$0.1020/contract edge_pct=0.541 -> 0.25 unit(s) (1 unit = $10.00); kelly_crosscheck=0.144; kelly=0.144; MC n=20000 stderr=0.0035; neutral-venue slate (HCA=0); ratings verified; closes in 432878s
- Exit: still open / resting — no exit reason recorded
- Outcome recorded: None · age_days=1.99 · kalshi_order_id=01a2afcf-30e8-73b0-8d33-0147394c8039

## Ranking — strategies (signals)

| Strategy | Signals | BETs | Mean EV/contract $ | Mean gates /10 |
| --- | --- | --- | --- | --- |
| SH-STRAT-001-fullgame-dual-estimator | 24 | 0 | -0.0109 | 7.00 |
| SH-STRAT-001-fullgame-dual-estimator-v2 | 28 | 0 | -0.0109 | 6.21 |
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 89 | 12 | -0.0364 | 7.13 |
| SH-STRAT-002-player-prop-edge-z | 24 | 0 | -0.1265 | 7.00 |
| SH-STRAT-002-player-prop-edge-z-v2 | 28 | 0 | -0.1265 | 6.64 |

## Ranking — closed trades by PnL

| # | Ticker | PnL $ | ROI | Exit (truncated) |
| --- | --- | --- | --- | --- |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | 0.66 | 0.282 | THESIS_INVALIDATED: model EV at current price is negative; simulation no longer supports t |
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | -1.25 | -0.500 | HARD_STOP: held-side price <= 50% of entry (entry=$0.02 now=$0.01 adverse=$0.01 gain=$-0.0 |

## Correlations (signals, descriptive — not causation)

- gates_passed vs EV/contract: r=0.579 (n=193)
- (model−market) edge vs EV/contract: r=0.994 — mechanically near 1 by construction (EV = edge − fees); do not cite as skill.
- Median per-ticker price-vs-seconds-to-close r (tickers with ≥5 quoted ticks): 0.116 (n_tickers=434). Full table in TIME_PRICE report.

## Estimator disagreement headline (latest sim per game; blend underneath)

| Game | Est A | Est B | |A−B| headline | Blend | Final (model/market blend) |
| --- | --- | --- | --- | --- | --- |
| SEED-NFL-20261227-MTN-SUM | 0.687 | 0.301 | 0.386 | 0.494 | 0.552 |
| SEED-NBA-20261227-HAR-LAK | 0.525 | 0.688 | 0.163 | 0.606 | 0.538 |
| SEED-NBA-20261226-AUR-EMP | 0.621 | 0.513 | 0.108 | 0.567 | 0.573 |
| SEED-NCAA-20261228-GLK-PAC | 0.738 | 0.660 | 0.078 | 0.699 | 0.679 |

_Simulations table contains SEED games only — disagreement for live MK- games comes from signal text, not this table. Flagged._

## Questions that would most increase performance (ranked)

1. What is the verified out-of-sample log-loss/Brier of Estimator A, B, the blend, and the market on FINAL games — per league? (Currently n=0 verified outcomes; this single answer gates every threshold/staking decision.)
2. Which single gate, when failed, predicts the worst realized outcomes? (Ablation on this snapshot is descriptive only until outcomes exist.)
3. Is the 75% (8/10) threshold optimal vs 9/10 or 10/10 once hard gates are held constant? Counterfactual counts are in the gates report.
4. Does estimator disagreement predict error magnitude out-of-sample, or is it mostly propagated input noise (injury/rest/travel assumptions)?
5. What placebo-calibrated true-p should size bets: market-implied, model, or the 50/50 blend? The staking MC shows tiered sizing cannot rescue a zero-skill (market=true-p) world.
6. Why do 8 demo orders remain 'resting' past game date, and what is the demo fill/cancel semantics? (Geo-403 history in Limitations L18.)
7. Can player props be sourced with verified game logs (player_game_stats is empty) so the 9-of-10 rule is measured, not seeded?
8. What live weather ticker→station mapping + forecast-revision cadence exists, and do weather markets quote at all in demo (120 markets, 0 quoted in snapshot)?
9. Does seconds-to-close predict price change beyond expiry gravity (prices →0/1 into settlement)? Per-ticker r is reported; pooled causal claim needs event-time alignment.
10. What fraction of >=$0.10 jumps are followed by news within ±15 min vs phantom placeholder artifacts? (75% of stored alerts start at $0.00.)
11. Are zero-quote Kalshi demo markets tradable placeholders that should be excluded from universe counts and move detection at ingestion?
12. What are the actual Kalshi demo fees/fills vs the 0.07·p·(1−p) approximation used in EV?

## Limitations (short)
See LIMITATIONS report in this pack. Key: no verified outcomes (n=0), seed-only players/simulations/weather, resting orders unsynced, sandbox cannot reach Kalshi/ESPN/NWS directly.
