# Kalshi 4.0 Research — session shd41d9813 (2026-12-29)

> **DEMO ONLY.** Read-only analysis of `data/savehumanity.db` plus the
> in-session Kalshi demo read-API snapshot (`Kalshi DEMO public read API (no credentials): https://external-api-read.demo.kalshi.co/trade-api/v2/markets/{ticker}`, retrieved: 2026-12-29 (Arena session; fetch_page tool)).
> The canonical DB is **not** mutated: trade statuses flip to settled only
> behind owner flag `Config.settle_from_kalshi_resolutions` (default False).
> Fee math: `kalshi_fees__sh22b68fa5.net_binary_pnl` (taker 0.07·C·P·(1−P), centicent round-up; no settlement fee).

## P0 — read-host breakage fixed (why settlement was stuck)

- Last Actions cycle (2026-12-29T02:29Z) logged: `HTTP 410 GET /markets… read_endpoint_moved — Use https://external-api-read.demo.kalshi.co`.
- Kalshi docs (API Environments and Endpoints): demo GETs moved to the `external-api-read` host 2026-12-28; POST/PUT/DELETE stay on the trading host; paths/signing unchanged. SDKs route reads automatically.
- Fix: `KalshiClient` now resolves a READ base and a TRADE base from any configured demo host (`resolve_read_base_url` / `resolve_trade_base_url` in `kalshi_client.py`), routes per-method on every attempt, keeps the exact-host allowlist (production read host refused), and the GET-only collectors (`settled_history`, market-ingest provenance URL, maxexec probe, `arena_d6aa` client) prefer the read host. Tests: `tests/test_kalshi_read_host_shd41d9813.py`.
- Consequence in the DB: `market_resolutions` (600 rows, retrieved in one 2026-12-28 batch) contains **zero** of the traded NBA legs — resolutions ingest died with the same 410. The snapshot below re-collects them.

## 1. Demo trade settlement — now measurable

- Executed trades with a finalized Kalshi result: **7** (wins 3, losses 4).
- Cost basis $16.4, gross PnL $4.6, taker entry fees $0.7926, **net PnL $3.8074 (ROI net 0.2322)**, max drawdown $4.8881 on the settlement-ordered curve.
- Plus early-closed trades (stored, net of their exit fills): $-0.59 → **realized incl. closed $3.2174** on settled+closed cost (demo bankroll baseline $1,000; ROI on settled cost only above).
- Still-active executed positions MTM at fetched bid (net of entry+exit taker fees, as if exited at the bid now): **$-3.8772** across 8 trades. Resting trades are excluded from settled/MTM totals until a fill is confirmed.

| # | Ticker | Side | Ctr | Entry | Units | Kind | Won | Gross $ | Fees $ | Net $ | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNBAGAME-26DEC25PHILAL-LAL | yes | 125 | 0.02 | 0.25 | closed_early |  |  |  | -1.25 | hold-to-settlement would net $-2.6715 (exit penalty $1.4215) |
| 2 | KXNBAGAME-26DEC25OKCMIN-OKC | yes | 6 | 0.39 | 0.25 | closed_early |  |  |  | 0.66 | hold-to-settlement would net $3.56 (exit penalty $-2.9) |
| 3 | KXNBAGAME-26DEC26PHXDAL-PHX | yes | 6 | 0.36 | 0.25 | settled_implied | False | -2.16 | 0.0968 | -2.2568 |  |
| 4 | KXNBAGAME-26DEC26MEMLAC-LAC | yes | 10 | 0.25 | 0.25 | settled_implied | False | -2.5 | 0.1313 | -2.6313 |  |
| 5 | KXNBAGAME-26DEC26CHAATL-CHA | yes | 6 | 0.37 | 0.25 | settled_implied | True | 3.78 | 0.098 | 3.682 |  |
| 6 | KXNBAGAME-26DEC27PHILAC-LAC | yes | 8 | 0.29 | 0.25 | settled_implied | False | -2.32 | 0.1154 | -2.4354 |  |
| 7 | KXNBAGAME-26DEC27CHAMIA-CHA | yes | 7 | 0.35 | 0.25 | settled_implied | True | 4.55 | 0.1115 | 4.4385 |  |
| 8 | KXNBAGAME-26DEC27MILORL-MIL | yes | 9 | 0.27 | 0.25 | settled_implied | False | -2.43 | 0.1242 | -2.5542 |  |
| 9 | KXNBAGAME-26DEC27OKCHOU-OKC | yes | 8 | 0.29 | 0.25 | settled_implied | True | 5.68 | 0.1154 | 5.5646 |  |
| 10 | KXNBAGAME-26DEC28CLEBOS-CLE | yes | 11 | 0.21 | 0.25 | active_executed |  |  |  |  | bid 0.21, MTM net $-0.2556 |
| 11 | KXNBAGAME-26DEC28MINDEN-MIN | yes | 14 | 0.35 | 0.5 | active_executed |  |  |  |  | bid 0.31, MTM net $-0.9927 |
| 12 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 10 | 0.47 | 0.5 | active_executed |  |  |  |  | bid 0.52, MTM net $0.1508 |
| 13 | KXNBAGAME-26DEC29PHISAC-SAC | yes | 20 | 0.24 | 0.5 | active_executed |  |  |  |  | bid 0.27, MTM net $0.0686 |
| 14 | KXNBAGAME-26DEC29LACIND-LAC | yes | 40 | 0.25 | 1 | active_executed |  |  |  |  | bid 0.28, MTM net $0.1105 |
| 15 | KXNBAGAME-26DEC31MILATL-MIL | yes | 17 | 0.28 | 0.5 | active_executed |  |  |  |  | bid 0.25, MTM net $-0.9732 |
| 16 | KXNBAGAME-26DEC31ORLIND-ORL | yes | 10 | 0.5 | 0.5 | active_executed |  |  |  |  | bid 0.48, MTM net $-0.5498 |
| 17 | KXNBAGAME-26DEC31LACCLE-LAC | yes | 40 | 0.25 | 1 | active_executed |  |  |  |  | bid 0.24, MTM net $-1.4358 |
| 18 | KXNBAGAME-26DEC29MIADAL-DAL | no | 5 | 0.45 | 0.25 | resting_unfilled_or_pending |  |  |  |  | fill status unverified in DB |
| 19 | KXNBAGAME-26DEC29MIADAL-MIA | yes | 5 | 0.47 | 0.25 | resting_unfilled_or_pending |  |  |  |  | fill status unverified in DB |

Exit-discipline counterfactual: the two % -stop/thesis exits (trades 1–2) both closed before settlement; `Note` shows hold-to-settlement net so the cost/benefit of early exits is measured, not assumed (n=2 — directional only).

## 2. Signal calibration vs actual outcomes

- Signals with a known leg outcome: 51 logged; 27 latest-per-ticker (slate cycles re-log the same leg — deduped is the honest denominator).
- Deduped: model Brier 0.2056 vs market Brier 0.2182; log-loss 0.6013 vs 0.6218; model directional accuracy 0.6667; mean realized EV/contract at ask $-0.0096.
- All-signals view: model Brier 0.2048 vs market 0.2138 (n=51).

| Model-prob bin | n | Mean model p | Actual rate |
|---|---|---|---|
| 0.2-0.3 | 1 | 0.2607 | 0.0 |
| 0.3-0.4 | 5 | 0.3631 | 0.0 |
| 0.4-0.5 | 9 | 0.4462 | 0.5556 |
| 0.5-0.6 | 9 | 0.5673 | 0.5556 |
| 0.6-0.7 | 3 | 0.6452 | 1.0 |

## 3. Validation-gate ablation on realized outcomes

Same settled legs, realized EV = actual(0/1) − ask paid, grouped by the gates that were logged at decision time. Small-n: treat as hypothesis generation, not proof. All logged signals are used (not latest-per-ticker): the slate re-evaluates legs each cycle and later cycles often REJECTed legs that early cycles had BET — latest-only would erase the executed bets. Duplicate cycle evaluations of the same leg are not independent samples; counts are logged-signal counts, stated plainly.

### By gates passed (all logged signals with known outcomes)

| Gates | n | Win rate | Mean realized EV | Sum realized EV | Mean model EV |
|---|---|---|---|---|---|
| 10/10 | 1 | 0.0 | -0.41 | -0.41 | 0.0353 |
| 6/10 | 10 | 0.7 | 0.061 | 0.61 | -0.0902 |
| 7/10 | 22 | 0.4091 | -0.1491 | -3.28 | -0.0671 |
| 8/10 | 12 | 0.5 | 0.1 | 1.2 | 0.0287 |
| 9/10 | 6 | 0.5 | 0.2217 | 1.33 | 0.109 |

### By decision (all logged signals)

| Decision | n | Win rate | Mean realized EV | Sum realized EV |
|---|---|---|---|---|
| BET | 10 | 0.4 | 0.1 | 1.0 |
| REJECT | 41 | 0.5122 | -0.0378 | -1.55 |

### Cost of each failed gate (signals failing that gate)

| Failed gate | n | Win rate | Mean realized EV |
|---|---|---|---|
| AGREEMENT | 31 | 0.4839 | -0.0103 |
| EDGE_EV | 34 | 0.5294 | -0.0694 |
| EDGE_VS_MARKET | 10 | 0.6 | 0.077 |
| LIQUIDITY | 20 | 0.5 | -0.0105 |
| RISK_LIMITS | 41 | 0.5122 | -0.0378 |

## 4. Strategy leaderboard (realized, this snapshot)

| Strategy | Settled signals | BET signals | BET win rate | BET mean realized EV | Realized trade net $ |
|---|---|---|---|---|---|
| SH-STRAT-005-market-slate-neutral-fullgame-v1 | 51 | 10 | 0.4 | 0.1 | 3.2174 |
| SH-9531E0EA-integrated-cycle-v1 | 0 | 0 |  |  | 0.0 |
| SH-STRAT-005-market-slate-neutral-fullgame-v2 | 0 | 0 |  |  | 0.0 |

Strategies with no finalized leg yet (all their trades still active) show 0 settled signals; their live MTM is in §1. The model-implied gate-configuration tournament (432 configs, walk-forward halves) was also regenerated this session: `reports/STRATEGY_LEADERBOARD__shd41d9813.md` — emitting config `k>=8/10 hard[provenance+risk_limits] EV>=0.03` admits 8 counterfactual bets with stable halves; its ROI is model-implied (tournament header's settled_n counter reads the DB, which this session deliberately did not mutate), while §3 above is the realized-outcome counterpart. Prior independent session sh726d6842's settlement bridge reached the same 3W/4L conclusion on these trades (net +$3.77 on its fee treatment).

## 5. Time-vs-price on settled legs

- Stored ticks on settled legs: 123; $0.10+ move alerts on those legs: 12, of which toward the eventual winner: 10.
- Per-leg first/last stored mid and tick counts are in the JSON payload. Move alerts include empty-book artifacts from first ticks (mid 0.065→0.50 class), so the 10/12 toward-winner share is directional only. Tick coverage is pre-game REST polling (the 15-min collector); in-game WS ticks are not in this DB, so 'price converges to outcome by close' cannot be tested here — flagged, not faked.

## 6. Universe & injury audit (honest nulls)

- Kalshi demo markets stored: 37464 across 25 categories; empty-book rows 6107 (0.163). Stored ticks: 39966 on 26836 tickers; move alerts 4244; signals 243; trades 19 (settled in DB: 0 — see §1 for implied).
- Injuries table sources: {'seed://synthetic': 20} — i.e. **no real injury rows linked to traded games**; simulations exist only for seed games (0 non-seed sim rows), so the injury→minutes→win-probability hypothesis remains untested on real data until official injury ingest lands in the live cycle.

## 7. Lessons & next hypotheses (frozen for the next test)

1. **Host routing is now a hard gate for data freshness**: any future 410/`read_endpoint_moved` in Actions must page the runbook, not silently freeze settlement. The auth-check-first v4 workflow already surfaces it.
2. **Settlement lag destroys ROI measurement**: trades sat 'executed' for days after finalization. Next live cycle should ingest resolutions via the read host and run the dry-run planner; flipping `settle_from_kalshi_resolutions` remains an owner decision, but the planner output (§1 equivalent) must be reviewed every cycle.
3. **Gate-count ROI is now testable on realized legs** (§3): ≥8/10-gate signals realized EV 0.1 (8/10, n=12) and 0.2217 (9/10, n=6) per contract; 7/10 realized -0.1491 (n=22) and 6/10 0.061 (n=10); signals failing EDGE_EV realized -0.0694 (n=34, win rate 0.5294). Frozen candidate for the next test (no cherry-picking per cycle): keep ≥8/10 with EDGE_EV/EDGE_VS_MARKET hard and the 1-unit tier ladder unchanged; re-judge only after ≥30 newly settled signals. Model Brier vs market Brier on this snapshot: 0.2056 vs 0.2182 (deduped), 0.2048 vs 0.2138 (all-signals) — directionally favorable but reliability bins are small-n; calibration improvement is a hypothesis, not a result.
4. **Early-exit counterfactuals** (§1) must accumulate n≥20 before exit thresholds change.
5. **Injury hypothesis still has zero real-data n.** Prioritize official injury ingest (NBA) + ESPN/multi-league finals linkage in Actions; sandbox egress to those hosts is blocked, Actions is the collector.

_Generated by `savehumanity/kalshi4_research__shd41d9813.py` (2026-12-29). Machine-readable payload: `data/kalshi4_0_research__shd41d9813.json`; leaderboard CSV: `data/kalshi4_0_strategy_leaderboard__shd41d9813.csv`._
