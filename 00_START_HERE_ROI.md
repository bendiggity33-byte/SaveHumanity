# ROI at a glance — Kalshi signal analysis

> Kalshi **DEMO** only. This page is generated from `data/roi/signal_roi_latest.json`; every number can be recomputed from the committed database with the command at the bottom.

## 1. Bottom line

**63 settled signals**, one contract each held to Kalshi settlement, net of the taker fee: net P&L **-$1.65** on **$32.65** staked → ROI **-5.1%** (win rate 49.2%, p = 0.654).

**No strategy yet has ≥30 settled signals AND a positive, significant ROI.** Treat every ranking below as a hypothesis, not a result.

Still pending settlement: **160** signals (they enter the ranking automatically when they settle). Excluded as synthetic test fixtures: **128**.

## 2. The whole book

| Settled | W/L | Win rate | Net P&L | Staked | ROI | p | Max drawdown | Verdict |
|---|---|---|---|---|---|---|---|---|
| 63 | 31/32 | 49.2% | -$1.65 | $32.65 | -5.1% | 0.654 | $2.24 | RANKED (not significant) |

Universe: **351** stored signals → **63** settled (scored), **160** pending, **128** excluded as synthetic fixtures, 0 excluded for lookahead, 0 for bad data.

## 3. Strategies ranked by ROI

Rank = position by ROI within evidence tier: groups with n ≥ 30 rank first, then n ≥ 10 (directional), then smaller groups (no evidence) — a small lucky group cannot rank above a larger one.

| Rank | Strategy | n | W/L | Win rate | 95% CI | Net P&L | Staked | ROI | p | q | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | 37–62% | -$1.58 | $30.58 | -5.1% | 0.657 | 0.946 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | 15–85% | -$0.08 | $2.08 | -3.7% | 0.946 | 0.946 | NO EVIDENCE |

## 4. Do the validation gates help? ROI by gates passed

If the gates work, ROI should rise with the number passed. This is the test.

| ROI rank | Validation gates passed | n | W/L | Win rate | Net P&L | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | `6/10` | 10 | 7/3 | 70.0% | +$0.45 | +6.9% | 0.767 | DIRECTIONAL (small n) |
| 2 | `8/10` | 16 | 6/10 | 37.5% | -$0.72 | -10.7% | 0.705 | DIRECTIONAL (small n) |
| 3 | `7/10` | 28 | 14/14 | 50.0% | -$2.63 | -15.8% | 0.280 | DIRECTIONAL (small n) |
| 4 | `9/10` | 8 | 4/4 | 50.0% | +$1.66 | +71.2% | 0.188 | NO EVIDENCE |
| 5 | `10/10` | 1 | 0/1 | 0.0% | -$0.43 | -100.0% | — | NO EVIDENCE |

## 5. Did the BET / REJECT filter add value?

| ROI rank | Decision (BET = acted on, REJECT = declined) | n | W/L | Win rate | Net P&L | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 51 | 26/25 | 51.0% | -$2.92 | -10.1% | 0.374 | RANKED (not significant) |
| 2 | `BET` | 12 | 5/7 | 41.7% | +$1.27 | +34.1% | 0.441 | DIRECTIONAL (small n) |

## 6. By category and entry price

**Category**

| ROI rank | Category | n | W/L | Win rate | Net P&L | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | `NBA` | 63 | 31/32 | 49.2% | -$1.65 | -5.1% | 0.654 | RANKED (not significant) |

**Entry price** — cheap contracts pay many multiples when they win and lose the whole stake when they lose.

| ROI rank | Entry price band | n | W/L | Win rate | Net P&L | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|
| 5 | `<$0.10 (longshot)` | 1 | 0/1 | 0.0% | -$0.02 | -100.0% | — | NO EVIDENCE |
| 4 | `$0.10-0.30` | 10 | 1/9 | 10.0% | -$1.75 | -63.6% | 0.072 | DIRECTIONAL (small n) |
| 1 | `$0.30-0.50` | 21 | 9/12 | 42.9% | +$0.44 | +5.2% | 0.855 | DIRECTIONAL (small n) |
| 2 | `$0.50-0.70` | 19 | 12/7 | 63.2% | -$0.12 | -1.0% | 0.956 | DIRECTIONAL (small n) |
| 3 | `$0.70-0.90` | 12 | 9/3 | 75.0% | -$0.21 | -2.2% | 0.890 | DIRECTIONAL (small n) |

## 7. Best individual signals by ROI (top 10)

Single contracts, so one event can dominate. Only 63 signals are settled — read these as examples, not as proof. Full list: `data/roi/signal_roi_latest.csv`.

| # | Signal | Ticker | Side | Decision | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | YES | BET | 8/10 | $0.29 | WIN | +$0.70 | +228.4% |
| 2 | #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | YES | REJECT | 8/10 | $0.30 | WIN | +$0.69 | +217.8% |
| 3 | #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | YES | REJECT | 7/10 | $0.30 | WIN | +$0.69 | +217.8% |
| 4 | #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | YES | BET | 9/10 | $0.35 | WIN | +$0.63 | +173.2% |
| 5 | #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | YES | REJECT | 8/10 | $0.35 | WIN | +$0.63 | +173.2% |
| 6 | #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | YES | BET | 9/10 | $0.35 | WIN | +$0.63 | +173.2% |
| 7 | #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | YES | BET | 9/10 | $0.37 | WIN | +$0.61 | +158.8% |
| 8 | #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | YES | BET | 9/10 | $0.39 | WIN | +$0.59 | +145.9% |
| 9 | #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | YES | REJECT | 7/10 | $0.44 | WIN | +$0.54 | +118.7% |
| 10 | #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | YES | REJECT | 7/10 | $0.47 | WIN | +$0.51 | +105.1% |

## 8. Worst individual signals (bottom 5)

| # | Signal | Ticker | Side | Decision | Gates | Entry | Outcome | Net P&L | ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | #204 | `KXNBAGAME-26DEC28CLEBOS-CLE` | YES | REJECT | 8/10 | $0.24 | LOSS | -$0.25 | -100.0% |
| 2 | #203 | `KXNBAGAME-26DEC28MINDEN-DEN` | YES | REJECT | 7/10 | $0.66 | LOSS | -$0.68 | -100.0% |
| 3 | #160 | `KXNBAGAME-26DEC28CLEBOS-CLE` | YES | REJECT | 8/10 | $0.25 | LOSS | -$0.26 | -100.0% |
| 4 | #159 | `KXNBAGAME-26DEC28MINDEN-DEN` | YES | REJECT | 8/10 | $0.60 | LOSS | -$0.62 | -100.0% |
| 5 | #157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | YES | REJECT | 6/10 | $0.72 | LOSS | -$0.73 | -100.0% |

## 9. Next step

**sample_is_the_constraint** — 160 signals are pending versus 63 resolved; coverage is 28.25% of the scoreable universe.

_Proposed:_ Run the resolution backfill on a schedule (it is read-only) and do not tune thresholds until resolved n at least doubles — tuning at this n is overfitting.

## 10. Method (same rule for every row)

- **Stake and return:** price + taker fee per contract. A win returns `1 − price`; a loss costs `price + fee`.
- **Metric:** total net PnL / total stake (ROI = net P&L ÷ total staked).
- **Significance:** two-sided normal p-value on the per-signal net PnL mean, plus Benjamini-Hochberg q-values within each table.
- **Verdicts:** `RANKED` needs n ≥ 30 settled signals; `DIRECTIONAL` needs n ≥ 10; anything smaller is `NO EVIDENCE` and is sorted below every ranked row.
- **Resolution:** settlement_replay sh5b82e809 (S1 Kalshi resolution > S3 main-DB verified final > S2 ESPN finals DB, lookahead-guarded).
- **Read-only:** the analysis opens the database `mode=ro`; nothing here places an order. Kalshi DEMO only.

## 11. Reproduce it yourself

```bash
# 1. Recompute every number from the committed database and compare fingerprints
python3 -m savehumanity.signal_roi --verify     # prints REPRODUCTION MATCH, exit 0

# 2. Trace any single signal by hand (price, fee, formula, gates, resolver evidence)
python3 -m savehumanity.signal_roi --explain 106

# 3. Rebuild this front page from the published numbers
python3 -m savehumanity.roi_front_page
```

Result fingerprint: `21c2dc8ea498d416…` · input fingerprint: `935eb82c83516a5a…` · generated `2026-12-29T13:18:39Z` by `signal-roi-v1`.

Deeper reports: `reports/SIGNAL_ROI_RANKING.md` (full method, every table, exclusions) · `reports/ROI_BOTTOM_LINE.md` (20 lines) · `data/roi/signal_roi_history.jsonl` (history of snapshots).
