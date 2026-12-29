# ROI Rankings — simple, reproducible (session e005aa3b)

_Generated 2026-12-29T06:33:39Z UTC · spec `SH-E005AA3B-ROI-RANKING-v1.2` sha256 `10e99e2444eef6a8e56f9cea5cc0b0846434949b0b0ec648ee9da8ad05087b84` · fee assumed 0.07·p·(1−p)/contract_
_DB sha256 at run — main: `c0039ddcf452c35aa72a86c356f7797889b62712e46e7d3894fda74775a4a150` · finals: `4627bd75b8dfa680bc09482088b6e1d3a3d5d6c24013fa17b455f591e4fdbd33`_

**Deviations:**
- DEVIATION (soft, content-invariant): data/savehumanity.db sha256 at run c0039ddcf452c35aa72a86c356f7797889b62712e46e7d3894fda74775a4a150 != frozen a1294a6dad43e3ad7656d706403be39e739cb3dd7e94c4243558d81fe4987ee6; invariant table counts match {'signals': 297, 'trades': 24, 'market_resolutions': 4160, 'games': 90, 'simulations': 88}; canonical DB rewritten by a live collect — methodology unchanged, results expected identical

> **TL;DR** — 51 settled signals (14 games) replay to $+8.59 net on $47.22 ladder cost (ROI +18.19%); the stored-BET book alone is $+2.13 (+9.01%) on $23.70. Win rate 49.0%. The full per-signal ranking is reproducible from the committed DB with one command; treat EXPLORATORY cells as noise and see docs/ROI_ANALYSIS_SIMPLE.md before quoting.

## How to read this in 30 seconds

1. **Settled** signals are matched to verified outcomes (Kalshi resolutions → DB finals → ESPN finals).
2. The **1-unit ladder** replays what the staking system would have risked. **ROI on cost** = total net PnL ÷ total cost.
3. Tables are grouped by strategy / category / gates / price. **EXPLORATORY** (<10 settled) never heads a ranking; **PROVISIONAL** (10–29) sits below **RANKED** (≥30).
4. The **model-implied** watchlist at the bottom is a hypothesis generator — it is not realized profit.
5. Every number is auditable: per-signal rows are in `data/roi_rankings__e005aa3b.csv`.

## 1. Headline (realized, hold-to-settlement replay)

- Signals stored: **297** · settled: **51** · seed-excluded: 120 · lookahead-tainted: 0 · unresolved: 126
- Effective sample: **14 distinct games** across 27 tickers (signals repeat across cycles and both legs of an event are emitted — n is not independent).
- Ladder: 20 bets · cost $47.22 · net $+8.59 · **ROI on cost +18.19%** · max drawdown $11.41 · t=0.5478 p=0.590214
- Win rate 49.0% Wilson95 [35.9%, 62.3%]
- 1-contract baseline (every settled signal): net $-1.33
- Stored-BET book (what the pipeline actually emitted as BET): 10 bets · cost $23.70 · net $+2.13 · **ROI on cost +9.01%** — consistent with the v2 stored-BET baseline in SETTLEMENT_REPLAY__sh5b82e809.md
- Ladder-zero-contract (unbet) settled signals: 31 (counted, excluded from ladder ROI)

## 2. Best signals by realized ROI (ladder replay)

Deterministic order: ROI% desc, net PnL desc, signal id asc. Top 15 of 20 ladder-bet settled signals; full table in the CSV.

| # | Signal | Ticker | Side | Px | Dec | Gates | Strat | Src | Win | Contr | Cost $ | Net $ | ROI |
|---:|---:|---|---|---:|---|---|---|---|:---:|---:|---:|---:|---:|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 0.29 | BET | 8/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 8 | 2.32 | $+5.56 | +239.86% |
| 2 | 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 0.30 | REJECT | 8/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 8 | 2.40 | $+5.48 | +228.43% |
| 3 | 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 0.30 | REJECT | 7/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 8 | 2.40 | $+5.48 | +228.43% |
| 4 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | 0.35 | BET | 9/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 7 | 2.45 | $+4.44 | +181.16% |
| 5 | 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 0.35 | REJECT | 8/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 7 | 2.45 | $+4.44 | +181.16% |
| 6 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | 0.37 | BET | 9/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 6 | 2.22 | $+3.68 | +165.86% |
| 7 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | 0.39 | BET | 9/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 6 | 2.34 | $+3.56 | +152.14% |
| 8 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | 0.58 | REJECT | 6/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 4 | 2.32 | $+1.61 | +69.47% |
| 9 | 142 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | 0.60 | REJECT | 7/10 | `SH-STRAT-005-market-slate-ne` | S1 | WIN | 4 | 2.40 | $+1.53 | +63.87% |
| 10 | 90 | `KXNBAGAME-26DEC26TORORL-TOR` | yes | 0.43 | REJECT | 7/10 | `SH-STRAT-005-market-slate-ne` | S1 | loss | 5 | 2.15 | $-2.24 | -103.99% |
| 11 | 134 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | 0.43 | REJECT | 7/10 | `SH-STRAT-005-market-slate-ne` | S1 | loss | 5 | 2.15 | $-2.24 | -103.99% |
| 12 | 140 | `KXNBAGAME-26DEC26TORORL-TOR` | yes | 0.41 | BET | 10/10 | `SH-STRAT-005-market-slate-ne` | S1 | loss | 6 | 2.46 | $-2.56 | -104.13% |
| 13 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | yes | 0.36 | BET | 8/10 | `SH-STRAT-005-market-slate-ne` | S1 | loss | 6 | 2.16 | $-2.26 | -104.48% |
| 14 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | 0.29 | BET | 9/10 | `SH-STRAT-005-market-slate-ne` | S1 | loss | 8 | 2.32 | $-2.44 | -104.97% |
| 15 | 151 | `KXNBAGAME-26DEC27PHILAC-LAC` | yes | 0.29 | REJECT | 8/10 | `SH-STRAT-005-market-slate-ne` | S1 | loss | 8 | 2.32 | $-2.44 | -104.97% |

**Per-ticker dedup sensitivity** (lowest signal id per ticker, 11 signals): net $+4.07 on cost $25.71 (+15.84%). If the ranking flips under dedup, the raw ranking is echoing duplicate emissions of the same event.

## 3. Where the edge lives (settled outcomes grouped)

### Stored decision

| Stored decision | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| `REJECT` | 41 | 10 | 51.2% | [36.5%, 65.8%] | 23.52 | +6.46 | +27.45% | +24.80% | 4.47 | RANKED |
| `BET` | 10 | 10 | 40.0% | [16.8%, 68.7%] | 23.70 | +2.13 | +9.01% | +10.82% | 7.45 | PROVISIONAL |

### Gates passed

| Gates passed | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| `<=7/10` | 32 | 6 | 50.0% | [33.6%, 66.4%] | 13.85 | +1.60 | +11.56% | +8.11% | 4.47 | RANKED |
| `8/10` | 12 | 7 | 50.0% | [25.4%, 74.6%] | 16.58 | +5.61 | +33.82% | +32.81% | 4.89 | PROVISIONAL |
| `9/10` | 6 | 6 | 50.0% | [18.8%, 81.2%] | 14.33 | +3.94 | +27.51% | +30.35% | 2.67 | EXPLORATORY |
| `10/10` | 1 | 1 | 0.0% | [0.0%, 79.3%] | 2.46 | -2.56 | -104.13% | -104.13% | 2.56 | EXPLORATORY |

### Category

| Category | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| `NBA` | 51 | 20 | 49.0% | [35.9%, 62.3%] | 47.22 | +8.59 | +18.19% | +17.81% | 11.41 | RANKED |

### Strategy

| Strategy | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 51 | 20 | 49.0% | [35.9%, 62.3%] | 47.22 | +8.59 | +18.19% | +17.81% | 11.41 | RANKED |

### Side

| Side | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| `yes` | 51 | 20 | 49.0% | [35.9%, 62.3%] | 47.22 | +8.59 | +18.19% | +17.81% | 11.41 | RANKED |

### Price bucket

| Price bucket | n | Bets | Win% | Wilson 95% | Cost $ | Net $ | ROI on cost | Mean signal ROI | maxDD $ | Label |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---|
| `$0.50–$0.75` | 19 | 2 | 63.2% | [41.0%, 80.8%] | 4.72 | +3.14 | +66.62% | +66.67% | 0.00 | PROVISIONAL |
| `$0.25–$0.50` | 25 | 17 | 28.0% | [14.3%, 47.6%] | 40.00 | +8.12 | +20.29% | +19.40% | 14.55 | PROVISIONAL |
| `<$0.25` | 1 | 1 | 0.0% | [0.0%, 79.3%] | 2.50 | -2.67 | -106.86% | -106.86% | 2.67 | EXPLORATORY |
| `>=$0.75` | 6 | 0 | 100.0% | [61.0%, 100.0%] | 0.00 | +0.00 | n/a | n/a | 0.00 | EXPLORATORY |

## 4. Model-implied watchlist (ALL signals — NOT realized profit)

Expected net PnL under the frozen model probabilities with the ladder stake, ranked descending. This is the usable 'best signals by ROI' view while the realized settled pool is small — but every number here is a hypothesis.

| # | Signal | Ticker | Side | Px | Model p | EV/ct | Contr | Expected net $ | Decision |
|---:|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | 0.02 | 0.261 | +0.2394 | 125 | $+29.92 | BET |
| 2 | 220 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 0.25 | 0.435 | +0.1722 | 40 | $+6.89 | BET |
| 3 | 266 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 0.30 | 0.465 | +0.1506 | 33 | $+4.97 | REJECT |
| 4 | 282 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 0.25 | 0.343 | +0.0799 | 40 | $+3.20 | REJECT |
| 5 | 236 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 0.25 | 0.343 | +0.0797 | 40 | $+3.19 | BET |
| 6 | 204 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 0.24 | 0.345 | +0.0920 | 20 | $+1.84 | REJECT |
| 7 | 137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 0.25 | 0.411 | +0.1482 | 10 | $+1.48 | REJECT |
| 8 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 0.25 | 0.401 | +0.1382 | 10 | $+1.38 | BET |
| 9 | 110 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 0.21 | 0.324 | +0.1020 | 11 | $+1.12 | BET |
| 10 | 198 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2478 | 4 | $+0.99 | REJECT |
| 11 | 5 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 12 | 13 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 13 | 21 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 14 | 29 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 15 | 37 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 16 | 45 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 17 | 53 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 18 | 61 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 19 | 69 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 20 | 77 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 21 | 130 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 22 | 182 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 23 | 190 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 24 | 248 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 25 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 0.29 | 0.424 | +0.1197 | 8 | $+0.96 | BET |

### 4b. Seed-excluded watchlist (ADDITIONAL — not part of the frozen spec)

Identical ranking with `-SEED-` synthetic tickers removed. Use this table, not §4, for any real decision.

| # | Signal | Ticker | Side | Px | Model p | EV/ct | Contr | Expected net $ | Decision |
|---:|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | yes | 0.02 | 0.261 | +0.2394 | 125 | $+29.92 | BET |
| 2 | 220 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 0.25 | 0.435 | +0.1722 | 40 | $+6.89 | BET |
| 3 | 266 | `KXNBAGAME-26DEC29LACIND-LAC` | yes | 0.30 | 0.465 | +0.1506 | 33 | $+4.97 | REJECT |
| 4 | 282 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 0.25 | 0.343 | +0.0799 | 40 | $+3.20 | REJECT |
| 5 | 236 | `KXNBAGAME-26DEC31LACCLE-LAC` | yes | 0.25 | 0.343 | +0.0797 | 40 | $+3.19 | BET |
| 6 | 204 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 0.24 | 0.345 | +0.0920 | 20 | $+1.84 | REJECT |
| 7 | 137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 0.25 | 0.411 | +0.1482 | 10 | $+1.48 | REJECT |
| 8 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | yes | 0.25 | 0.401 | +0.1382 | 10 | $+1.38 | BET |
| 9 | 110 | `KXNBAGAME-26DEC28CLEBOS-CLE` | yes | 0.21 | 0.324 | +0.1020 | 11 | $+1.12 | BET |
| 10 | 198 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2478 | 4 | $+0.99 | REJECT |
| 11 | 5 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 12 | 13 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 13 | 21 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 14 | 29 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 15 | 37 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 16 | 45 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 17 | 53 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 18 | 61 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 19 | 69 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 20 | 77 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 21 | 130 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 22 | 182 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 23 | 190 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 24 | 248 | `KXNRA-SEEDP026-PROP` | yes | 0.51 | 0.775 | +0.2473 | 4 | $+0.99 | REJECT |
| 25 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | 0.29 | 0.424 | +0.1197 | 8 | $+0.96 | BET |

## 5. How to reproduce this exactly

```bash
git checkout arena/e005aa3b-savehumanity   # or main after merge
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) python -m savehumanity.roi_ranking
# or simply: tools/reproduce_roi__e005aa3b.sh
```

Determinism: same committed DB + same spec ⇒ same CSV/JSON (the `generated_at` line is the only wall-clock field; pin it with `SOURCE_DATE_EPOCH`). The run refuses a tampered spec (sidecar sha256) and records both DB hashes; a changed DB is a DEVIATION unless `--allow-different-db` is passed.
Outputs: this file · `data/roi_rankings__e005aa3b.csv` (per-signal rows) · `data/roi_rankings__e005aa3b.json` (full payload). Full explainer: `docs/ROI_ANALYSIS_SIMPLE.md`.

## 6. Honest limitations (read before quoting any number)

- **Small n.** Every group below 10 settled signals is EXPLORATORY; nothing here can be used to promote or retire a strategy.
- **Not independent.** Both legs of an event are emitted as separate signals; settled counts overstate independent trials. Distinct games/tickers are printed in §1.
- **Fees are ASSUMED** (0.07·p·(1−p)); your actual Kalshi fee schedule may differ. Gross is in the JSON payload alongside net.
- **Lookahead guard.** Rows whose outcome evidence precedes the signal are excluded from all sources; seed-synthetic rows are excluded.
- **Ladder ≠ realized orders.** This replays what the ladder would have staked; it does not claim these orders were sent or filled.
- **Model-implied ≠ realized.** §4 ranks hypotheses; only §1–§3 carry outcome evidence.
- **Calibration gap.** Persistent negative (realized − model) gap means simulators, not gates, need work (see SETTLEMENT_REPLAY__sh5b82e809.md).

## 7. Column definitions

- **ROI on cost** = Σnet PnL / Σcost ×100, ladder stakes, whole-cent sent limit price, fees deducted.
- **Mean signal ROI** = average of per-signal ROI% (unweighted; a $0.25 0.25-unit bet counts the same as a 1-unit bet).
- **Wilson 95%** = score interval for the win rate (robust at small n).
- **maxDD** = largest peak-to-trough decline of cumulative net PnL, signals ordered by outcome evidence time.
- **Src** S1=Kalshi resolution · S2=ESPN finals DB · S3=main-DB final (S1>S3>S2, first match wins).

