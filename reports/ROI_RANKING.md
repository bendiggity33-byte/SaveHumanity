# ROI RANKING — best signals by ROI (simple edition)

_Generated 2026-12-29T06:09:39Z · reproducible: `python -m savehumanity.roi_ranking` · inputs SHA-256 `fe37bcad18389b22…` · payload SHA-256 `f021dca061ffb16c…`_

> **Demo money only. Research report — no orders are placed by this module.**
> Two books, never added together: **(A)** actual demo trades with recorded exits, **B)** hold-to-settlement replay of signals (1 contract each, fees assumed).

## Bottom line (60 seconds)

- **Settled evidence:** 27 deduped settled signals (51 raw, 24 duplicates removed) from 14 distinct games / 27 tickers. Overall tier: **PROVISIONAL**.
- **No strategy is RANKED yet** (needs ≥30 deduped signals across ≥15 games). Highest-ROI group so far is `SH-STRAT-005-market-slate-neutral-fullgame-v1` at -5.5% — **PROVISIONAL**, a hint to investigate, not a result to promote.
- **All deduped settled signals (1 contract each):** net $-0.73 on $13.32 staked = **ROI -5.5%** (gross -2.4% before assumed fees), win rate 48.1%.
- **Did the gates help?** Stored BET signals: ROI 49.7% (n=9). Stored REJECT signals had they been bet: ROI -18.8% (n=18). The emitted BET set outperformed rejects on the settled subset, but neither set is statistically distinguishable from zero ROI yet (p-values in §3).
- **Actual demo book (recorded exits only):** 2 settled/closed of 24 trades, net $-0.59, ROI -12.2% on $4.84 staked (PROVISIONAL). 22 trade(s) resting/executed are exposure, not results.
- ⚠️ Less than half of non-seed signals could be settled; ROI below describes the settled subset only and may not generalize to unresolved signals.
- ⚠️ 24 duplicate settled signal(s) removed by dedup (roi-dedup-v1:first-per-(ticker,side,strategy_id)-earliest-ts-lowest-id); raw-count ROI would double-count those outcomes.
- ⚠️ Overall evidence tier is PROVISIONAL: treat every ROI in this report as provisional until more distinct settled games accumulate.

## How to reproduce (copy-paste)

```bash
python -m savehumanity.roi_ranking
# verify the committed outputs still match the DB (exit 0 = match):
python -m savehumanity.roi_ranking --verify
```

Inputs: DB `data/savehumanity.db` (SHA-256 `dd56cf124df0bd12…`), finals DB `data/savehumanity.sqlite3` (SHA-256 `4627bd75b8dfa680…`), fee rate 0.07 with formula `fee per contract = fee_rate * price * (1-price)  [ASSUMED project-wide]`. The DB is opened read-only; nothing is written to it. Outputs: `reports/ROI_RANKING.md` (this file), `reports/roi_ranking.json`, `reports/roi_signals.csv`.

## How to read this (definitions in plain English)

| Term | Meaning here |
|---|---|
| ROI (net) | Net profit ÷ money staked, after assumed fees. +10% means $1.10 back per $1 staked. |
| 1 contract each | Every deduped settled signal scored as one $price contract held to settlement — signal quality, not stake size. |
| Deduped | First signal per (ticker, side, strategy). Re-emissions of the same leg in later cycles count once. Rule: `roi-dedup-v1:first-per-(ticker,side,strategy_id)-earliest-ts-lowest-id`. |
| RANKED / PROVISIONAL / MICRO | Evidence tier. RANKED needs ≥30 deduped settled signals across ≥15 distinct games; below that a group can look brilliant by luck and is sorted below RANKED groups. |
| Games | Distinct games behind the signals. Both legs of one game are near-mirror bets, so 51 signals from 14 games is ~14 independent outcomes, not 51. |
| t / p | One-sample t-test on per-signal ROI (is mean ROI distinguishable from 0?). Small n ⇒ large p ⇒ 'not proven', whatever the ROI %. |
| Claimed EV | What the model hoped at decision time (model_prob − price − fee). Compared with realized EV/contract in §4 to check calibration. |

## 1. Headline ranking — strategies by realized ROI (deduped, 1 contract each)

| Strategy (ROI-ranked within tier) | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | PROVISIONAL | 27 / 51 | 14 | 48.1% [30.7%–66.0%] | $-0.73 | -5.5% | $-0.0269 | -0.462 | 0.648 | $1.67 |

## 2. Actual demo trades book (recorded exits — separate book, do not add to §1)

Overall: 2 settled/closed, 22 resting/open, net $-0.59 on $4.84 staked, ROI -12.2%, win rate 50.0% (PROVISIONAL).

| Strategy | Trades | Settled | Resting | Win rate | Net $ | ROI | Status |
|---|---|---|---|---|---|---|---|
| `SH-9531E0EA-integrated-cycle-v1` | 7 | 0 | 7 | — | — | — | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 10 | 2 | 8 | 50.0% | $-0.59 | -12.2% | PROVISIONAL |
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | 0 | 7 | — | — | — | PROVISIONAL |

## 3. Did the validation gates help?

Stored decision (deduped settled signals, 1 contract each):

| Stored decision | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `REJECT` | PROVISIONAL | 18 / 41 | 13 | 50.0% [29.0%–71.0%] | $-2.01 | -18.8% | $-0.1119 | -1.406 | 0.178 | $2.61 |
| `BET` | MICRO | 9 / 10 | 9 | 44.4% [18.9%–73.3%] | $+1.29 | 49.7% | $+0.1431 | 0.458 | 0.659 | $0.64 |

By gates passed (natural order — look for a trend, not a single lucky row):

| Gates passed | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `6 of 10` | MICRO | 6 / 10 | 5 | 66.7% [30.0%–90.3%] | $+0.18 | 4.7% | $+0.0293 | 0.071 | 0.946 | $0.96 |
| `7 of 10` | PROVISIONAL | 10 / 22 | 8 | 40.0% [16.8%–68.7%] | $-2.11 | -35.4% | $-0.2107 | -1.842 | 0.099 | $2.67 |
| `8 of 10` | MICRO | 5 / 12 | 4 | 40.0% [11.8%–76.9%] | $-0.05 | -2.4% | $-0.0096 | -0.044 | 0.967 | $0.73 |
| `9 of 10` | MICRO | 6 / 6 | 6 | 50.0% [18.8%–81.2%] | $+1.25 | 75.0% | $+0.2087 | 0.498 | 0.640 | $0.30 |

Gate-count sweep (only k varies: hard gates provenance+risk always required, no EV/disagreement/price filters; deduped 1-contract economics; Bonferroni over these 6 only):

| Config | Evidence | Dedup / raw | Games | Win rate | Net $ | ROI net | t | p | Bonferroni-sig | Stable halves |
|---|---|---|---|---|---|---|---|---|---|---|
| `k5|prov+risk-only` | MICRO | 9 / 10 | 9 | 44.4% | $+1.29 | 49.7% | 0.458 | 0.659 | no | no |
| `k6|prov+risk-only` | MICRO | 9 / 10 | 9 | 44.4% | $+1.29 | 49.7% | 0.458 | 0.659 | no | no |
| `k7|prov+risk-only` | MICRO | 9 / 10 | 9 | 44.4% | $+1.29 | 49.7% | 0.458 | 0.659 | no | no |
| `k8|prov+risk-only` | MICRO | 9 / 10 | 9 | 44.4% | $+1.29 | 49.7% | 0.458 | 0.659 | no | no |
| `k9|prov+risk-only` | MICRO | 6 / 7 | 6 | 50.0% | $+1.25 | 75.0% | 0.498 | 0.640 | no | yes |
| `k10|prov+risk-only` | NO_EVIDENCE | 0 / 1 | 0 | — | — | — | — | — | no | no |

If consecutive sweep rows are identical, the hard gates — not the count k — are what binds: raising the required count changed nothing until the rows that pass the hard gates ran out. Read the sweep as 'hard gates + count', never as count alone.

## 4. Where did ROI come from? (price, claimed edge, model confidence, league)

By entry price:

| Entry price | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `<$0.10` | MICRO | 1 / 1 | 1 | 0.0% [0.0%–79.3%] | $-0.02 | -107.0% | $-0.0214 | — | — | $0.02 |
| `$0.10-0.30` | MICRO | 4 / 7 | 4 | 25.0% [4.6%–69.9%] | $-0.16 | -14.2% | $-0.0389 | -0.219 | 0.841 | $0.59 |
| `$0.30-0.50` | MICRO | 9 / 18 | 9 | 33.3% [12.1%–64.6%] | $-0.73 | -20.4% | $-0.0811 | -0.309 | 0.765 | $1.94 |
| `$0.50-0.70` | MICRO | 9 / 16 | 9 | 66.7% [35.4%–87.9%] | $+0.24 | 4.3% | $+0.0270 | 0.233 | 0.822 | $1.29 |
| `>$0.70` | MICRO | 4 / 9 | 4 | 75.0% [30.1%–95.4%] | $-0.06 | -2.1% | $-0.0155 | -0.105 | 0.923 | $0.73 |

By claimed edge at decision time (model_prob − entry price) — does claiming more edge pay more?

| Claimed edge | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `edge<0` | PROVISIONAL | 16 / 30 | 13 | 50.0% [28.0%–72.0%] | $-1.97 | -20.3% | $-0.1231 | -1.401 | 0.181 | $2.57 |
| `edge 0-0.03` | MICRO | 1 / 3 | 1 | 100.0% [20.6%–100.0%] | $+0.40 | 69.5% | $+0.4029 | — | — | $0.00 |
| `edge 0.03-0.10` | MICRO | 6 / 11 | 6 | 50.0% [18.8%–81.2%] | $+0.81 | 38.4% | $+0.1343 | 0.508 | 0.633 | $0.73 |
| `edge>0.10` | MICRO | 4 / 7 | 4 | 25.0% [4.6%–69.9%] | $+0.04 | 3.8% | $+0.0088 | -0.222 | 0.838 | $0.66 |

By model probability (calibration view):

| Model prob | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `model<0.30` | MICRO | 1 / 1 | 1 | 0.0% [0.0%–79.3%] | $-0.02 | -107.0% | $-0.0214 | — | — | $0.02 |
| `model 0.30-0.40` | MICRO | 5 / 10 | 5 | 0.0% [0.0%–43.5%] | $-1.88 | -104.4% | $-0.3758 | -427.322 | <0.001 | $1.88 |
| `model 0.40-0.50` | MICRO | 8 / 16 | 8 | 50.0% [21.5%–78.5%] | $+0.99 | 34.5% | $+0.1241 | 0.726 | 0.492 | $1.09 |
| `model 0.50-0.60` | PROVISIONAL | 10 / 18 | 10 | 60.0% [31.3%–83.2%] | $-0.77 | -11.7% | $-0.0774 | -0.414 | 0.688 | $1.78 |
| `model>0.60` | MICRO | 3 / 6 | 3 | 100.0% [43.9%–100.0%] | $+0.95 | 47.7% | $+0.3182 | 4.332 | 0.049 | $0.00 |

By league (ROI-ranked within tier):

| League | Evidence | Settled (dedup / raw) | Games | Win rate [95% CI] | Net $ (1c each) | ROI net | EV/contract | t | p | Max DD $ |
|---|---|---|---|---|---|---|---|---|---|---|
| `NBA` | PROVISIONAL | 27 / 51 | 14 | 48.1% [30.7%–66.0%] | $-0.73 | -5.5% | $-0.0269 | -0.462 | 0.648 | $1.67 |

## 5. Per-signal league table (audit list — winners are luck, not edge)

Top 10 and bottom 5 of the deduped settled signals by single-signal ROI. Every deduped settled signal ranked by its single realized ROI lives in `reports/roi_signals.csv`. The top of that list is mostly cheap contracts that happened to win (a $0.10 winner shows +800% ROI by arithmetic). Use it to audit individual calls, not to pick 'best signals' — §1–§4 group rankings are the ranking.

| ROI rank | Signal | Ticker (side) | Strategy | Price | Model p | Claimed EV/ctr | Gates | Outcome | Net/ctr | ROI |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.29 | 0.424 | $+0.1197 | 8/10 | WIN | $+0.6956 | 239.9% |
| 2 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.35 | 0.429 | $+0.0631 | 9/10 | WIN | $+0.6341 | 181.2% |
| 3 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.37 | 0.444 | $+0.0572 | 9/10 | WIN | $+0.6137 | 165.9% |
| 4 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.39 | 0.485 | $+0.0784 | 9/10 | WIN | $+0.5933 | 152.1% |
| 5 | 92 | `KXNBAGAME-26DEC26DETCHI-DET` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.58 | 0.606 | $+0.0089 | 6/10 | WIN | $+0.4029 | 69.5% |
| 6 | 97 | `KXNBAGAME-26DEC27PORDET-DET` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.58 | 0.579 | $-0.0181 | 6/10 | WIN | $+0.4029 | 69.5% |
| 7 | 91 | `KXNBAGAME-26DEC26TORORL-ORL` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.59 | 0.522 | $-0.0852 | 7/10 | WIN | $+0.3931 | 66.6% |
| 8 | 99 | `KXNBAGAME-26DEC27MEMLAL-LAL` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.62 | 0.580 | $-0.0565 | 8/10 | WIN | $+0.3635 | 58.6% |
| 9 | 85 | `KXNBAGAME-26DEC26PHXDAL-DAL` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.65 | 0.530 | $-0.1363 | 6/10 | WIN | $+0.3341 | 51.4% |
| 10 | 95 | `KXNBAGAME-26DEC27INDDEN-DEN` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.66 | 0.640 | $-0.0356 | 7/10 | WIN | $+0.3243 | 49.1% |
| … | … | … | … | … | … | … | … | … | … | … |
| 23 | 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.36 | 0.465 | $+0.0893 | 8/10 | LOSS | $-0.3761 | -104.5% |
| 24 | 101 | `KXNBAGAME-26DEC27PHILAC-LAC` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.29 | 0.382 | $+0.0776 | 9/10 | LOSS | $-0.3044 | -105.0% |
| 25 | 105 | `KXNBAGAME-26DEC27MILORL-MIL` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.27 | 0.330 | $+0.0465 | 8/10 | LOSS | $-0.2838 | -105.1% |
| 26 | 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.25 | 0.401 | $+0.1382 | 9/10 | LOSS | $-0.2631 | -105.2% |
| 27 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` (yes) | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | $0.02 | 0.261 | $+0.2394 | 9/10 | LOSS | $-0.0214 | -106.9% |

## 6. Coverage & honesty checks

| Funnel step | Count |
|---|---:|
| signals_total | 297 |
| seed_excluded | 120 |
| settled_raw_signals | 51 |
| duplicate_signals_removed | 24 |
| settled_deduped_signals | 27 |
| distinct_games_settled_deduped | 14 |
| distinct_tickers_settled_deduped | 27 |
| unresolved_no_evidence | 126 |
| settled share of non-seed signals | 0.288 |

- Settlements come from the frozen resolver (Kalshi resolution first, then verified finals); seed-synthetic signals are excluded and lookahead-tainted matches are dropped, counted above.
- ROI is computed only on the settled subset. If unresolved signals differ systematically (e.g. voided or unrecorded games), settled ROI is a biased estimate — the share above shows how much was settled.
- Fees are ASSUMED at the project-wide rate in the header, not read from fill receipts; gross ROI is shown alongside net.
- The 144-configuration grid with staking-ladder economics and Bonferroni correction lives in `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (regenerated by `savehumanity.settlement_replay__sh5b82e809`). This report deliberately does not re-rank 144 configs: with few settled games, the top of such a grid is noise.
- Walk-forward check: each group's two time halves are in `roi_ranking.json` (`halves`); `stable_both_halves` requires both halves to have n≥3 and positive net.

## Reproducibility block

- Command: `python -m savehumanity.roi_ranking` (append `--verify` to check committed outputs match the DB).
- DB: `data/savehumanity.db` SHA-256 `dd56cf124df0bd120a28f2bedb849831054994aa1612ae94c5e2eb269fb3a24c` (read-only open).
- Finals DB: `data/savehumanity.sqlite3` SHA-256 `4627bd75b8dfa680bc09482088b6e1d3a3d5d6c24013fa17b455f591e4fdbd33`.
- Inputs SHA-256: `fe37bcad18389b22cab50e1912f9e5d098f7b99ecb6b15dea6b3163eb5a4fcf6` (signals+gates, resolutions, games, demo trades, finals hash, fee, dedup rule).
- Payload SHA-256: `f021dca061ffb16c58580e3bb36f7456d0f8bef4af5077909da0d1aeb9d901a5` (all numbers above; excludes only the timestamp/command).
- Fee assumption: 0.07 × price×(1−price) per contract (ASSUMED). Dedup: `roi-dedup-v1:first-per-(ticker,side,strategy_id)-earliest-ts-lowest-id`.
- Settlement priority: S1 Kalshi resolution > S3 main-DB final > S2 ESPN final (frozen resolver). Python 3.11.2.

_Previous ROI views (kept, superseded as the headline): `reports/STRATEGY_LEADERBOARD.md` (demo trades only), `reports/SETTLEMENT_REPLAY__sh5b82e809.md` (144-config replay), `reports/RANKINGS.md` (claimed-EV ranking)._
