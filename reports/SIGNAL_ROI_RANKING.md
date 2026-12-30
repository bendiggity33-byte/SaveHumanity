# SIGNAL ROI RANKING — the simple version

**Bottom line.** Across 63 signals with a verified outcome (16 unique games; signals repeat within a game), one contract each held to settlement lost **$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%; game-clustered p=3.5e-08, naive signal-level p=0.65). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 160 more signal(s) are pending settlement and will enter this ranking automatically.

_Generated 2026-12-30T06:58:21Z by `savehumanity/signal_roi.py` (signal-roi-v1). Inputs: `/home/user/SaveHumanity/data/savehumanity.db` SHA-256 `a831d04885894e46…`, opened **read-only (mode=ro)**. Result fingerprint `6a5e466ccee802f9…`._

## 1. How to read this in 60 seconds

| Term | What it means on this page |
|---|---|
| **Signal** | One stored model recommendation: a ticker, a side, a price, a model probability, and the 10 validation-gate results. |
| **ROI** | Net P&L ÷ money staked, for **one contract at the recorded price, held to verified settlement, net of the published taker fee**. Same rule for every row, so rows are comparable. |
| **n** | Resolved signals in the row. `n` is never hidden and never guessed. |
| **p** | Two-sided p-value. p<0.05 means the result is unlikely to be pure luck *if* the sample is the only evidence. |
| **q (FDR)** | The same p-value after Benjamini-Hochberg correction within its own table. This is the one that survives the number of tables on the page, so it is what the verdict uses. |
| **Verdict** | Plain-English label. `NO EVIDENCE` = too few resolved signals to say anything. `DIRECTIONAL` = hint only. `RANKED` = ≥30 resolved signals. |
| **PENDING** | The event has not settled yet. These are a queue, not a zero. |

One-line intuition: **a win pays `1 − price`, a loss costs `price`, and the fee is `0.07 × price × (1 − price)` per contract.** Everything below is that arithmetic, grouped different ways.

## 2. The book, in one row

| Resolved signals | W / L | Win rate | Net P&L | Staked | ROI | p | Max drawdown | Verdict |
|---|---|---|---|---|---|---|---|---|
| 63 | 31/32 | 49.2% | $-1.65 | $32.65 | -5.1% | 3.55e-08 | $2.24 | DIRECTIONAL (small n, negative) |

Universe: **351 stored signals** → **63 resolved** (scored), **160 pending** (waiting on events), **128 excluded as synthetic fixtures**, **0 excluded for lookahead**, **0 excluded for bad data**.

### 2.1 Did the model beat the price?

_The model's probability and the market's probability, both scored against what actually happened. `Edge vs market` = realized win rate minus mean market-implied probability; positive means the disagreement with the price was right._

| Resolved n | Mean model prob | Mean market prob | Realized win rate | Edge vs market | Brier model | Brier market | Log-loss model | Log-loss market | Blend beat market? (product, not independent) |
|---|---|---|---|---|---|---|---|---|---|
| 63 | 49.0% | 48.1% | 49.2% | +1.1 pts | 0.2069 | 0.2121 | 0.6041 | 0.6089 | YES |

### 2.2 One position per game (counterfactual, not realized trading)

_The table above counts every signal, including both sides of the same game. A book holds at most one position per game, so these rows keep ONE signal per event, chosen without looking at the outcome: `first` = earliest signal; `max_edge` = largest ex-ante `model_prob − price` at signal time._

| Policy | Unique games | Net PnL (1 contract) | ROI | ROI 95% CI (game bootstrap) | p (game t-test) |
|---|---|---|---|---|---|
| first signal per game | 16 | $+0.45 | +5.9% | [-41.4%, +50.6%] | 0.812 |
| largest ex-ante edge per game | 16 | $+1.39 | +24.7% | [-42.5%, +84.7%] | 0.4657 |

> Too long? `reports/ROI_BOTTOM_LINE.md` is the same answer in 20 lines.

## 3. Strategies ranked by ROI

_Ranked rows first (n ≥ 30). Everything else is a hint, not a ranking._

| Rank | Strategy | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | [37–62%] | $-1.58 | $30.58 | -5.1% | 7.11e-09 | 0 | DIRECTIONAL (small n, negative) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | [15–85%] | $-0.08 | $2.08 | -3.7% | 0.0544 | 0.0544 | NO EVIDENCE |

## 4. Do the validation gates help? (ROI by gates passed)

_If gates work, ROI should rise with the number passed. This table is the test._

| Rank | Gates passed | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `6/10` | 10 | 7/3 | 70.0% | [40–89%] | $+0.45 | $6.55 | +6.9% | 0.829 | 0.829 | NO EVIDENCE |
| 2 | `8/10` | 16 | 6/10 | 37.5% | [18–61%] | $-0.72 | $6.72 | -10.7% | 0.733 | 0.829 | DIRECTIONAL (small n) |
| 3 | `7/10` | 28 | 14/14 | 50.0% | [33–67%] | $-2.63 | $16.63 | -15.8% | 0.31 | 0.619 | DIRECTIONAL (small n) |
| 4 | `9/10` | 8 | 4/4 | 50.0% | [22–78%] | $+1.66 | $2.34 | +71.2% | 0.229 | 0.619 | NO EVIDENCE |
| 5 | `10/10` | 1 | 0/1 | 0.0% | [0–79%] | $-0.43 | $0.43 | -100.0% | — | — | NO EVIDENCE |

## 5. Did the trade/no-trade filter make the right calls?

_`BET` rows are signals the system acted on; `REJECT` rows are the ones it declined. Comparing their hypothetical ROI shows whether the filter added value._

| Rank | Decision | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 51 | 26/25 | 51.0% | [38–64%] | $-2.92 | $28.93 | -10.1% | 0.0952 | 0.19 | DIRECTIONAL (small n) |
| 2 | `BET` | 12 | 5/7 | 41.7% | [19–68%] | $+1.27 | $3.73 | +34.1% | 0.457 | 0.457 | DIRECTIONAL (small n) |

## 6. By category

| Rank | Category | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `NBA` | 63 | 31/32 | 49.2% | [37–61%] | $-1.65 | $32.65 | -5.1% | 3.55e-08 | 0 | DIRECTIONAL (small n, negative) |

## 7. Where the edge lives: ROI by entry price

_Cheap contracts are lottery tickets: a winner returns many multiples, a loser costs the whole stake. This splits ROI by what was paid._

| Entry price band | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | — | NO EVIDENCE |
| `b. $0.10-0.30` | 10 | 1/9 | 10.0% | [2–40%] | $-1.75 | $2.75 | -63.6% | 0.256 | 0.971 | NO EVIDENCE |
| `c. $0.30-0.50` | 21 | 9/12 | 42.9% | [24–63%] | $+0.44 | $8.56 | +5.2% | 0.903 | 0.971 | DIRECTIONAL (small n) |
| `d. $0.50-0.70` | 19 | 12/7 | 63.2% | [41–81%] | $-0.12 | $12.12 | -1.0% | 0.971 | 0.971 | DIRECTIONAL (small n) |
| `e. $0.70-0.90` | 12 | 9/3 | 75.0% | [47–91%] | $-0.21 | $9.21 | -2.2% | 0.926 | 0.971 | NO EVIDENCE |

## 8. Side and resolution source

_Side sanity check, plus which resolver produced each outcome (S1 exchange resolution vs S3/S2 finals). If ROI depended on the source, that would be a red flag._

### 8a. Held side

| Rank | Side | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `yes` | 63 | 31/32 | 49.2% | [37–61%] | $-1.65 | $32.65 | -5.1% | 3.55e-08 | 0 | DIRECTIONAL (small n, negative) |

### 8b. Resolution source

| Rank | Source | Signals | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q (FDR) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `S1_kalshi_resolution` | 63 | 31/32 | 49.2% | [37–61%] | $-1.65 | $32.65 | -5.1% | 3.55e-08 | 0 | DIRECTIONAL (small n, negative) |

## 9. Best individual signals by ROI

_Highest return per dollar staked. Note the bias: cheap winning longshots always top this table, so read §2 (P&L) alongside it._

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.29 | WIN | $+0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.30 | WIN | $+0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.30 | WIN | $+0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.35 | WIN | $+0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.35 | WIN | $+0.63 | +173.2% |
| #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 9 | $0.35 | WIN | $+0.63 | +173.2% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.37 | WIN | $+0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 9 | $0.39 | WIN | $+0.59 | +145.9% |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.44 | WIN | $+0.54 | +118.7% |
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.47 | WIN | $+0.51 | +105.1% |
| #92 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.58 | WIN | $+0.40 | +67.5% |
| #97 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.58 | WIN | $+0.40 | +67.5% |
| #91 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.59 | WIN | $+0.39 | +64.7% |
| #147 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.59 | WIN | $+0.39 | +64.7% |
| #135 | `KXNBAGAME-26DEC26PHXDAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.60 | WIN | $+0.38 | +62.1% |

## 10. Worst individual signals by ROI

| Signal | Ticker | Strategy | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|
| #204 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 8 | $0.24 | LOSS | $-0.25 | -100.0% |
| #203 | `KXNBAGAME-26DEC28MINDEN-DEN` | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 7 | $0.66 | LOSS | $-0.68 | -100.0% |
| #160 | `KXNBAGAME-26DEC28CLEBOS-CLE` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.25 | LOSS | $-0.26 | -100.0% |
| #159 | `KXNBAGAME-26DEC28MINDEN-DEN` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.60 | LOSS | $-0.62 | -100.0% |
| #157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 6 | $0.72 | LOSS | $-0.73 | -100.0% |
| #155 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.27 | LOSS | $-0.28 | -100.0% |
| #152 | `KXNBAGAME-26DEC27CHAMIA-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.71 | LOSS | $-0.72 | -100.0% |
| #151 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.29 | LOSS | $-0.30 | -100.0% |
| #148 | `KXNBAGAME-26DEC27MEMLAL-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.40 | LOSS | $-0.42 | -100.0% |
| #146 | `KXNBAGAME-26DEC27PORDET-POR` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.44 | LOSS | $-0.46 | -100.0% |
| #144 | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.33 | LOSS | $-0.35 | -100.0% |
| #143 | `KXNBAGAME-26DEC26DETCHI-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.41 | LOSS | $-0.43 | -100.0% |
| #140 | `KXNBAGAME-26DEC26TORORL-TOR` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 10 | $0.41 | LOSS | $-0.43 | -100.0% |
| #139 | `KXNBAGAME-26DEC26CHAATL-ATL` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 7 | $0.66 | LOSS | $-0.68 | -100.0% |
| #137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 8 | $0.25 | LOSS | $-0.26 | -100.0% |

## 11. Which single gates discriminate?

_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate near zero is not adding information and is a candidate for redesign._

| Gate | Passed n | ROI when passed | Failed n | ROI when failed | ROI edge | What the sample says |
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

## 12. Waiting in the queue (pending settlement)

_These will enter the ranking automatically once their events resolve. Nothing here is scored as zero._

| Category | Pending signals | Next close (UTC) |
|---|---|---|
| `NBA` | 160 | 2027-01-01T00:00:00Z |

Pending reasons: `unresolved_no_evidence` × 160

## 13. What is excluded, and why

| Exclusion reason | Signals |
|---|---|
| `synthetic fixture ticker (-SEED-); never settles` | 128 |

### 13.0 Where signalled markets exist vs where settled markets exist

_`Settled markets in DB` counts exchange resolutions the system has ingested, whatever the category. A category with many settled markets but zero signals is where research could expand next; a category with signals but zero resolved ones is simply waiting on events._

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

### 13.2 Can another category be researched *yet*?

_A category ROI study needs two things per settled market: the verified result **and** a usable quote captured **before** that result existed. Without the second half you are reading the answer off the price, not backtesting. `Pre-close quotes` counts markets where both halves are present — that is the real research threshold._

| Category | Settled markets | With a market row | Usable quote | Pre-close quote | Usable % | Research ready? |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 345 | 1 | 1 | 0.1% | needs price history |
| `NBA` | 649 | 83 | 30 | 30 | 4.6% | marginal (n<100) |
| `NFL` | 635 | 45 | 22 | 22 | 3.5% | needs price history |
| `NCAA Women's Basketball` | 634 | 48 | 0 | 0 | 0.0% | needs price history |
| `NCAA Men's Basketball` | 622 | 48 | 3 | 3 | 0.5% | needs price history |
| `NCAA Football` | 565 | 14 | 10 | 10 | 1.8% | needs price history |
| `Other` | 494 | 21 | 6 | 6 | 1.2% | needs price history |
| `Crypto` | 137 | 0 | 0 | 0 | 0.0% | needs price history |
| `Esports` | 89 | 62 | 0 | 0 | 0.0% | needs price history |
| `Weather` | 40 | 0 | 0 | 0 | 0.0% | needs price history |
| `NHL` | 35 | 4 | 0 | 0 | 0.0% | needs price history |
| `Perps/Futures` | 9 | 3 | 0 | 0 | 0.0% | needs price history |

## 13.1 Change since the previous snapshot

_Previous snapshot 2026-12-30T06:57:58Z._

| Metric | Previous | Now | Change |
|---|---|---|---|
| Resolved signals | 63 | 63 | +0 |
| Net P&L | $-1.65 | $-1.65 | $+0.00 |
| ROI | -5.1% | -5.1% | +0.0% |
| Win rate | 49.2% | 49.2% | — |

## 14. Reproduce these exact numbers

```bash
python3 -m savehumanity.signal_roi --verify         # recompute and diff fingerprints
python3 -m savehumanity.signal_roi                  # rewrite report + JSON + CSV
python3 -m savehumanity.signal_roi --explain <ID>   # trace one row's arithmetic
```

Every number below can be re-derived by hand from `data/roi/signal_roi_latest.csv` with the formula in §1 and the fee table.

- Input fingerprint: `935eb82c83516a5ab3fcc7d8593bbb61e4c6c122312524d348cb9793394af2ba`
- Result fingerprint: `6a5e466ccee802f9998e6a974f5338fd0efb2e40e053e1091487dac3ff1328ff`
- DB SHA-256: `a831d04885894e46a8997da6d400a35683bbedbdf9dbcc4332b1bb5a6da47d29`
- Resolution sources in force: `resolutions, finals`
- The analysis opens the DB **read-only**, uses no network, and has no random component, so the same signals always yield the same fingerprints.
- `--verify` compares the two **fingerprints** (pass/fail). The DB file hash is reported too but is informational: the canonical DB gains price ticks and ledger rows between runs, so its bytes change while the ranked signals do not.

## 15. Known limits of this page

- Outcomes come from the frozen resolver, so a signal settles here exactly when it settles there. Disagreement between the two would be a bug, not a nuance.
- 1-contract sizing answers "is there edge?", not "what would the bankroll have done?" The staking-ladder answer lives in `reports/STRATEGY_LEADERBOARD.md`.
- Fees use the published taker schedule; maker fills would be cheaper, so net ROI here is conservative for resting orders.
- ≥30 resolved signals is a low bar for significance. Treat `RANKED` as "worth another look", never as a green light to scale.
- Unpaired comparisons (BET vs REJECT) are indicative only; a paired test is on the next-session list.

## 16. What this sample implies — next experiments (auto-generated)

_Each row states the numbers it read and is **PROPOSED only**: no frozen pre-registration, threshold or staking rule is changed by this page. Unsuccessful experiments belong in `SUGGESTIONS_AND_CHANGES.md` with their result._

| # | Rule | What the data says | Proposed next step | Evidence |
|---|---|---|---|---|
| 1 | `sample_is_the_constraint` | 160 signals are pending versus 63 resolved; coverage is 28.25% of the scoreable universe. | Run the resolution backfill on a schedule (it is read-only) and do not tune thresholds until resolved n at least doubles — tuning at this n is overfitting. | structural |
| 2 | `effective_gate` | `risk_limits` shows a +44.2 pt ROI edge across 12 passes / 51 fails. | Keep `risk_limits` as a hard requirement and re-measure at n>=100; if the edge survives, tighten its threshold under a new strategy id. | directional |
| 3 | `effective_gate` | `edge_ev` shows a +34.3 pt ROI edge across 21 passes / 42 fails. | Keep `edge_ev` as a hard requirement and re-measure at n>=100; if the edge survives, tighten its threshold under a new strategy id. | directional |
| 4 | `counterproductive_gate` | `edge_vs_market` passed 51× at ROI -12.6% and failed 12× at ROI +26.2% (edge -38.8 pts). | Pre-register a variant that gates `edge_vs_market` differently (or drops it) as a NEW strategy id — research only, never by editing the frozen spec. | directional |
| 5 | `untested_gate` | `concentration` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 6 | `untested_gate` | `event_integrity` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 7 | `untested_gate` | `freshness` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 8 | `untested_gate` | `provenance` passed on every resolved signal, so its ROI contribution is unmeasured. | Log the gate's raw value alongside its pass/fail so a future run can test the threshold, rather than assuming it protects anything. | structural |
| 9 | `price_history_prerequisite` | No category has 100+ settled markets with a pre-close quote; the best is `NBA` with 30 of 649 settled markets (4.6% usable). | Before adding signals to weather/economics/crypto/culture, fix the prerequisite: snapshot a two-sided quote at a fixed horizon before close for those series and store it with its timestamp. Without that, any category ROI number is lookahead. | structural |
| 10 | `filter_adds_value` | BET ROI +34.1% (n=12) versus REJECT -10.1% (n=51) — a +44.2 pt gap. | Keep the current gate floor; the filter is separating outcomes. Re-run a paired test (same events, both arms) before claiming significance. | directional |
| 11 | `price_floor_candidate` | Entries in `b. $0.10-0.30` returned ROI -63.6% over n=10. | Pre-register a minimum entry price (e.g. $0.10) as a separate strategy variant and compare on the same events; do not edit the live spec. | directional |
