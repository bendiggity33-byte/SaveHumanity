# ROI — start here (simple, ranked, reproducible)

> Across 63 signals with a verified outcome, one contract each held to settlement lost **$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%, p=0.653766). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 160 more signal(s) are pending settlement and will enter this ranking automatically.

_Canonical rule for every table on this page: **1 contract at the recorded price, held to verified settlement, net of the published Kalshi taker fee.** One rule, so every row is comparable. Demo only — no real money, ever._

## Reproduce it yourself (60 seconds, no keys, no network)

```bash
python3 -m savehumanity.signal_roi --verify   # recompute from the DB; prints REPRODUCTION MATCH
python3 -m savehumanity.roi_frontpage --check # this page + the README tables still match
python3 -m savehumanity.signal_roi --explain 106   # trace any one signal by hand
```

- Input fingerprint: `935eb82c83516a5a…` · Result fingerprint: `21c2dc8ea498d416…` · Generated 2026-12-29T15:50:31Z from `data/savehumanity.db` (opened read-only).
- Spreadsheet version (no Python needed): `data/roi/signal_roi_latest.csv` — the same 63 rows, one per line.
- Full detail: `reports/SIGNAL_ROI_RANKING.md` · 20-line brief: `reports/ROI_BOTTOM_LINE.md` · Independent cross-check: `reports/ROI_RANKING.md` (`data/roi_dataset/`).

## How the ROI arithmetic works

A win pays `1 − price`, a loss costs `price`, and the fee is the published taker schedule on top. `ROI = net P&L ÷ staked`.

|  | You paid | Fee | Staked | If it wins | If it loses |
|---|---|---|---|---|---|
| Per contract | price | fee(price) | price + fee | (1 − price) − fee | −price − fee |

**Worked example — best signal #106** `KXNBAGAME-26DEC27OKCHOU-OKC` at $0.29: fee $0.0145, stake $0.3045, won → **$+0.70, ROI +228.4%** (formula: (1 − 0.29) − 0.0145). Recompute it: `python3 -m savehumanity.signal_roi --explain 106`.

**Same arithmetic, a loss — signal #84** `KXNBAGAME-26DEC26PHXDAL-PHX` at $0.36: **$-0.38, ROI -100.0%** (you lose the whole stake, fee included). Every losing row is −100% per contract by construction — that is why cheap longshots need many wins to break even.

## 1 · The book in one row

| Resolved | Pending | Excluded (synthetic) | W/L | Win rate (95% CI) | Net P&L | Staked | ROI | p-value | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 63 | 160 | 128 | 31/32 | 49.2% [37–61%] | $-1.65 | $32.65 | -5.1% | 0.654 | RANKED (not significant) |

Universe: **351 stored signals** → 63 resolved (scored), 160 pending (events not settled yet — never scored as zero), 128 synthetic fixtures excluded by rule. Only **28.3%** of the scoreable universe has resolved, which is why the sample size — not gate tuning — is the binding constraint.

**How to read the verdict:** `RANKED` = n ≥ 30 (worth a look, not proof). `DIRECTIONAL` = 10 ≤ n < 30 (hint only). `NO EVIDENCE` = n < 10 — sorted below every ranked row so one lucky longshot can never top the board.

## 2 · Strategies ranked by ROI

_Ranked rows (n ≥ 30) first. There is exactly one such strategy, and it is negative and not significant — so there is **no defensible "best strategy" yet**._

| # | Group | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | [37–62%] | $-1.58 | $30.58 | -5.1% | 0.657 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | [15–85%] | $-0.08 | $2.08 | -3.7% | 0.946 | NO EVIDENCE |

## 3 · Best individual signals by ROI (per contract)

_Per-dollar return on a single contract. A $0.29 winner shows +228% because the stake was small — always read it with the stake column in the CSV._

| # | Signal | Ticker | Strategy | Gates | Entry | Outcome | Net $ | ROI |
|---|---|---|---|---|---|---|---|---|
| 1 | #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8/10 | $0.29 | WIN | $+0.70 | +228.4% |
| 2 | #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8/10 | $0.30 | WIN | $+0.69 | +217.8% |
| 3 | #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | $0.30 | WIN | $+0.69 | +217.8% |
| 4 | #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 9/10 | $0.35 | WIN | $+0.63 | +173.2% |
| 5 | #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 8/10 | $0.35 | WIN | $+0.63 | +173.2% |
| 6 | #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | SH-STRAT-005-market-slate-neutral-fullgame-v2 | 9/10 | $0.35 | WIN | $+0.63 | +173.2% |
| 7 | #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 9/10 | $0.37 | WIN | $+0.61 | +158.8% |
| 8 | #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 9/10 | $0.39 | WIN | $+0.59 | +145.9% |
| 9 | #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | $0.44 | WIN | $+0.54 | +118.7% |
| 10 | #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | SH-STRAT-005-market-slate-neutral-fullgame-v1 | 7/10 | $0.47 | WIN | $+0.51 | +105.1% |

Worst rows are all −100% (a loss returns nothing): the 15 shown in `reports/SIGNAL_ROI_RANKING.md` §10 include #204 `KXNBAGAME-26DEC28CLEBOS-CLE` ($-0.25). Full ranked list of all 63 resolved signals: `data/roi/signal_roi_latest.csv`.

## 4 · Do the validation gates help?

_If gates work, ROI should rise with gates passed. It does not: the only positive directional band is 6/10 (+6.9%, n=10); 9/10 shows +71.2% but on n=8, i.e. NO EVIDENCE, sorted below the ranked rows._

| # | Group | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `6/10` | 10 | 7/3 | 70.0% | [40–89%] | $+0.45 | $6.55 | +6.9% | 0.767 | DIRECTIONAL (small n) |
| 2 | `8/10` | 16 | 6/10 | 37.5% | [18–61%] | $-0.72 | $6.72 | -10.7% | 0.705 | DIRECTIONAL (small n) |
| 3 | `7/10` | 28 | 14/14 | 50.0% | [33–67%] | $-2.63 | $16.63 | -15.8% | 0.28 | DIRECTIONAL (small n) |
| 4 | `9/10` | 8 | 4/4 | 50.0% | [22–78%] | $+1.66 | $2.34 | +71.2% | 0.188 | NO EVIDENCE |
| 5 | `10/10` | 1 | 0/1 | 0.0% | [0–79%] | $-0.43 | $0.43 | -100.0% | — | NO EVIDENCE |

_Single-gate diagnostics (ROI edge = ROI when the gate passed − when it failed; positive = the gate discriminates):_

| Gate | Passed n | ROI passed | Failed n | ROI failed | ROI edge | Reading |
|---|---|---|---|---|---|---|
| `risk_limits` | 12 | +34.1% | 51 | -10.1% | +44.2% | helpful: passing it predicts better ROI |
| `edge_ev` | 21 | +22.4% | 42 | -11.9% | +34.3% | helpful: passing it predicts better ROI |
| `liquidity` | 43 | -5.1% | 20 | -5.0% | -0.1% | indistinguishable: adds no measurable information |
| `agreement` | 28 | -5.4% | 35 | -4.8% | -0.6% | indistinguishable: adds no measurable information |
| `sample_mc` | 59 | -5.1% | 4 | -3.7% | -1.4% | indistinguishable: adds no measurable information |
| `edge_vs_market` | 51 | -12.6% | 12 | +26.2% | -38.8% | counter-productive: passing it predicts worse ROI |
| `concentration` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `event_integrity` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `freshness` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `provenance` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |

_Caveat: gate pass/fail sets overlap (e.g. `risk_limits` passed on exactly the 12 BET rows), so the "helpful" labels are not independent observations until the pending queue resolves._

## 5 · Did the trade / no-trade filter make the right calls?

| # | Group | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 51 | 26/25 | 51.0% | [38–64%] | $-2.92 | $28.93 | -10.1% | 0.374 | RANKED (not significant) |
| 2 | `BET` | 12 | 5/7 | 41.7% | [19–68%] | $+1.27 | $3.73 | +34.1% | 0.441 | DIRECTIONAL (small n) |

BET rows (n=12, +34.1%) beat REJECT rows (n=51, -10.1%), but neither is significant (see p/q on the full page). The filter looks directionally right; treat it as unproven.

## 6 · ROI by entry price

_Cheap contracts are lottery tickets; expensive ones are near-coin-flips with tiny payouts. The $0.10–0.30 band lost most of its stake._

| # | Group | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | NO EVIDENCE |
| 2 | `b. $0.10-0.30` | 10 | 1/9 | 10.0% | [2–40%] | $-1.75 | $2.75 | -63.6% | 0.072 | DIRECTIONAL (small n) |
| 3 | `c. $0.30-0.50` | 21 | 9/12 | 42.9% | [24–63%] | $+0.44 | $8.56 | +5.2% | 0.855 | DIRECTIONAL (small n) |
| 4 | `d. $0.50-0.70` | 19 | 12/7 | 63.2% | [41–81%] | $-0.12 | $12.12 | -1.0% | 0.956 | DIRECTIONAL (small n) |
| 5 | `e. $0.70-0.90` | 12 | 9/3 | 75.0% | [47–91%] | $-0.21 | $9.21 | -2.2% | 0.89 | DIRECTIONAL (small n) |

## 7 · Did the model beat the price?

Mean model probability 49.0% vs market 48.1%; realized win rate 49.2% (edge vs market +1.1 pts). Brier model 0.207 vs market 0.212; log-loss model 0.604 vs market 0.609 — **YES, the model scored better than the price** on this sample, yet fees + paying above the model's edge still left the book at −5.1%. Calibration skill ≠ profit after fees.

## 8 · Where signals exist vs where settled markets exist

_Only NBA has scoreable signals so far. Every other category is a coverage gap, not a proven no-edge — see `reports/SIGNAL_ROI_RANKING.md` §13.2 for the pre-close-quote readiness test._

| Category | Settled markets in DB | Stored signals | Resolved | Pending | Excluded | State |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 0 | 0 | 0 | 0 | no signals |
| `NBA` | 649 | 319 | 63 | 160 | 96 | scored |
| `NFL` | 635 | 16 | 0 | 0 | 16 | excluded only |
| `NCAA Women's Basketball` | 634 | 0 | 0 | 0 | 0 | no signals |
| `NCAA Men's Basketball` | 622 | 16 | 0 | 0 | 16 | excluded only |
| `NCAA Football` | 565 | 0 | 0 | 0 | 0 | no signals |
| `Other` | 494 | 0 | 0 | 0 | 0 | no signals |
| `Crypto` | 137 | 0 | 0 | 0 | 0 | no signals |
| `Esports` | 89 | 0 | 0 | 0 | 0 | no signals |
| `Weather` | 40 | 0 | 0 | 0 | 0 | no signals |
| `NHL` | 35 | 0 | 0 | 0 | 0 | no signals |
| `Perps/Futures` | 9 | 0 | 0 | 0 | 0 | no signals |

## 9 · Why you will see other ROI numbers — reconciliation

Every other ROI in this repo is a *different question*, not a contradiction. Same 63 settled signals unless stated:

| Number | n | Cost $ | Net $ | ROI | What it answers |
|---|---|---|---|---|---|
| **Canonical (this page)** — 1 contract, published fee | 63 | 32.65 | -1.65 | -5.1% | Is there edge per dollar? **Use this to rank signals.** |
| Cross-check (`roi_rank`) — 1 contract, assumed 0.07 fee | 63 | 31.70 | -1.65 | -5.2% | Independent second implementation. −5.2% vs −5.1% = fee treatment only. |
| Staking-ladder replay of stored BETs | 12 | 30.91 | +8.57 | +27.7% | What would the 1-unit confidence ladder have made? (`reports/ROI_ANALYSIS.md` R3) |
| Staking-ladder replay, all settled signals | 63 | 61.73 | +7.34 | +11.9% | Same ladder over every signal, BET or not. (R4) |
| Recorded demo trades (closed, PnL stored) | 5 | 14.71 | +5.95 | +40.5% | Actual Kalshi-demo account history. The only literal "profit" — and n=5. (R1) |
| Model-implied leaderboard | — | — | — | — | Frozen model probabilities × EV, **no outcomes**. Not profit — hypothesis ranking only. (`reports/STRATEGY_LEADERBOARD.md`) |

Gate-grid note: of 144 frozen gate configurations replayed on the same settlements, 0 are STABLE and 0 are Bonferroni-significant — no configuration is promotable at this sample size (`reports/ROI_ANALYSIS.md` §4).

## Limits (read before quoting any number above)

- **Sample size is the constraint.** 63 resolved signals across 16 games / 31 tickers: signals from the same game are not independent bets, so effective n is smaller than 63.
- Nothing is statistically significant after multiple-testing correction (canonical p≈0.65 overall; cross-check: 0 of 26 groups Bonferroni-significant).
- 1-contract sizing measures edge, not bankroll growth; the ladder answer is R3/R4 above.
- Pending signals (160) are a queue, not zeros. They enter this ranking automatically as events settle — rerun the verify command above after any backfill.
- Fees here are the published taker schedule (canonical) or an assumed 0.07 (cross-check/ladder); maker fills would be cheaper.

## Every ROI artefact in the repo

| File | What |
|---|---|
| `reports/ROI.md` | **This page** — simple front door |
| `reports/SIGNAL_ROI_RANKING.md` | Canonical full ranking (all tables, exclusions, readiness) |
| `reports/ROI_BOTTOM_LINE.md` | Same answer in ~20 lines |
| `data/roi/signal_roi_latest.csv` | All resolved signals, spreadsheet-ready |
| `reports/ROI_RANKING.md` + `data/roi_dataset/` | Independent cross-check (frozen snapshot, Bonferroni) |
| `reports/ROI_ANALYSIS.md` | R1–R6 ladder/recorded-trade analysis |
| `tests/test_roi_rank__sh214a4f89.py`, `tests/test_roi_rank.py`, `tests/test_roi_rank__sh30c6f5bf.py` | Arithmetic, universe and drift tests |

---
_Generated by `savehumanity/roi_frontpage.py` from the canonical payload — do not edit by hand. Regenerate (after regenerating the canonical ranking): `python3 scripts/h8c1d4f7a92b__roi_rank.py && python3 -m savehumanity.roi_frontpage`._
