## ROI at a glance

> **Bottom line.** Across **63** signals with a verified outcome, one contract each held to settlement made **-$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%, p = 0.654). No strategy has a statistically significant positive ROI yet. 160 signals are still pending settlement and enter automatically.

### 1. The book

| Resolved | Pending | Excluded (synthetic) | Net P&L | Staked | ROI | Win rate | p-value | Model beat market? |
|---|---|---|---|---|---|---|---|---|
| 63 | 160 | 128 | -$1.65 | $32.65 | -5.1% | 49.2% | 0.654 | YES on Brier (0.2069 vs 0.2121; gap not significance-tested) |

Rule for every row: **1 contract at the recorded signal price, held to verified settlement, net of the published Kalshi taker fee.** A win pays `1 − price`; a loss costs `price`; fee = `0.07 × price × (1 − price)`.

### 2. Strategies ranked by ROI

| Rank | Strategy | n | W/L | Win rate | 95% CI | Net P&L | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | 37–62% | -$1.58 | -5.1% | 0.657 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | 15–85% | -$0.08 | -3.7% | 0.946 | NO EVIDENCE |

### 3. Best individual signals by ROI (top 10)

_Per-dollar ROI. A single signal is one trade, so these are examples, not evidence. Cheap winners always top this list; read section 1 for the money view._

| Signal | Ticker | Side | Entry | Gates | Decision | Outcome | Net P&L | ROI | Resolved by |
|---|---|---|---|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | YES | $0.29 | 8/10 | BET | WIN | +$0.70 | +228.4% | S1_kalshi_resolution |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | YES | $0.30 | 8/10 | REJECT | WIN | +$0.69 | +217.8% | S1_kalshi_resolution |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | YES | $0.30 | 7/10 | REJECT | WIN | +$0.69 | +217.8% | S1_kalshi_resolution |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | YES | $0.35 | 9/10 | BET | WIN | +$0.63 | +173.2% | S1_kalshi_resolution |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | YES | $0.35 | 8/10 | REJECT | WIN | +$0.63 | +173.2% | S1_kalshi_resolution |
| #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | YES | $0.35 | 9/10 | BET | WIN | +$0.63 | +173.2% | S1_kalshi_resolution |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | YES | $0.37 | 9/10 | BET | WIN | +$0.61 | +158.8% | S1_kalshi_resolution |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | YES | $0.39 | 9/10 | BET | WIN | +$0.59 | +145.9% | S1_kalshi_resolution |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | YES | $0.44 | 7/10 | REJECT | WIN | +$0.54 | +118.7% | S1_kalshi_resolution |
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | YES | $0.47 | 7/10 | REJECT | WIN | +$0.51 | +105.1% | S1_kalshi_resolution |

### 4. Do more validation gates help? ROI by gates passed

| Rank | Gates passed | n | W/L | Win rate | Net P&L | ROI | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | `6/10` | 10 | 7/3 | 70.0% | +$0.45 | +6.9% | DIRECTIONAL (small n) |
| 2 | `8/10` | 16 | 6/10 | 37.5% | -$0.72 | -10.7% | DIRECTIONAL (small n) |
| 3 | `7/10` | 28 | 14/14 | 50.0% | -$2.63 | -15.8% | DIRECTIONAL (small n) |
| 4 | `9/10` | 8 | 4/4 | 50.0% | +$1.66 | +71.2% | NO EVIDENCE |
| 5 | `10/10` | 1 | 0/1 | 0.0% | -$0.43 | -100.0% | NO EVIDENCE |

### 5. Where the money comes from: entry price band

| Entry price | n | W/L | Win rate | Net P&L | ROI | Verdict |
|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | -$0.02 | -100.0% | NO EVIDENCE |
| `b. $0.10-0.30` | 10 | 1/9 | 10.0% | -$1.75 | -63.6% | DIRECTIONAL (small n) |
| `c. $0.30-0.50` | 21 | 9/12 | 42.9% | +$0.44 | +5.2% | DIRECTIONAL (small n) |
| `d. $0.50-0.70` | 19 | 12/7 | 63.2% | -$0.12 | -1.0% | DIRECTIONAL (small n) |
| `e. $0.70-0.90` | 12 | 9/3 | 75.0% | -$0.21 | -2.2% | DIRECTIONAL (small n) |

### 6. By category and by decision

| Split | Group | n | ROI | Net P&L | Verdict |
|---|---|---|---|---|---|
| Category | `NBA` | 63 | -5.1% | -$1.65 | RANKED (not significant) |
| Decision | `REJECT` | 51 | -10.1% | -$2.92 | RANKED (not significant) |
| Decision | `BET` | 12 | +34.1% | +$1.27 | DIRECTIONAL (small n) |

### 7. Next step (from the data, not from a wish)

**160 signals are pending versus 63 resolved; coverage is 28.25% of the scoreable universe.** — Run the resolution backfill on a schedule (it is read-only) and do not tune thresholds until resolved n at least doubles — tuning at this n is overfitting.

### Reproduce it (about 1 second, no network, no keys)

```bash
pip install -r requirements.txt
python3 -m savehumanity.signal_roi --verify     # recompute; prints REPRODUCTION MATCH
python3 -m savehumanity.signal_roi --explain 106 # trace one signal by hand
python3 -m savehumanity.roi_glance__kalshi4 --check   # this page matches the data
```

Generated from `data/roi/signal_roi_latest.json` at `2026-12-29T13:18:39Z`. Result fingerprint `21c2dc8ea498d416…`, input fingerprint `935eb82c83516a5a…`.

**Read next:** [`reports/SIGNAL_ROI_RANKING.md`](reports/SIGNAL_ROI_RANKING.md) (full method, every table, exclusions) · [`reports/ROI_BOTTOM_LINE.md`](reports/ROI_BOTTOM_LINE.md) (20 lines) · [`data/roi/signal_roi_latest.csv`](data/roi/signal_roi_latest.csv) (spreadsheet) · [`docs/ROI_IN_60_SECONDS.md`](docs/ROI_IN_60_SECONDS.md) (method)
