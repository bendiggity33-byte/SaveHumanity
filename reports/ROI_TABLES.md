## ROI at a glance

_Generated from [`data/roi/signal_roi_latest.json`](data/roi/signal_roi_latest.json) by `python3 -m savehumanity.roi_tables`. Do not edit by hand._

**The short answer:** Across 63 signals with a verified outcome, one contract each held to settlement lost **$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%, p=0.653766). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 160 more signal(s) are pending settlement and will enter this ranking automatically.


### 1. Bottom line

| Resolved | Pending | Excluded | Net P&L | Staked | ROI | p-value | Verdict |
|---|---|---|---|---|---|---|---|
| 63 | 160 | 128 | -$1.65 | $32.65 | -5.1% | 0.654 | RANKED (not significant) |

_One contract at the recorded price, held to verified settlement, net of the published taker fee. Universe: 351 stored signals → 63 resolved, 160 pending, 128 excluded as synthetic fixtures._

**Did the model beat the market price?**

| Resolved n | Model prob (mean) | Market prob (mean) | Realized win rate | Brier model vs market | Model beat market? |
|---|---|---|---|---|---|
| 63 | 49.0% | 48.1% | 49.2% | 0.2069 vs 0.2121 | YES |

### 2. Strategies ranked by ROI

| Rank | Strategy | Signals | W/L | Win rate | Net P&L | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | -$1.58 | -5.1% | 0.657 | RANKED (not significant) |
| — | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | -$0.08 | -3.7% | 0.946 | NO EVIDENCE |

### 3. ROI by validation-gate count (gates passed out of 10)

| Gates passed | Signals | ROI | Net P&L | Win rate | Verdict |
|---|---|---|---|---|---|
| 9/10 | 8 | +71.2% | +$1.66 | 50.0% | NO EVIDENCE |
| 6/10 | 10 | +6.9% | +$0.45 | 70.0% | DIRECTIONAL (small n) |
| 8/10 | 16 | -10.7% | -$0.72 | 37.5% | DIRECTIONAL (small n) |
| 7/10 | 28 | -15.8% | -$2.63 | 50.0% | DIRECTIONAL (small n) |
| 10/10 | 1 | -100.0% | -$0.43 | 0.0% | NO EVIDENCE |

### 4. Validation gates: does passing each one predict ROI?

_`ROI edge` = ROI when the gate passed minus ROI when it failed. A gate with a near-zero edge is adding no information._

| Gate | Passed n | ROI when passed | Failed n | ROI when failed | ROI edge | What the sample says |
|---|---|---|---|---|---|---|
| `risk_limits` | 12 | +34.1% | 51 | -10.1% | +44.2% | helpful: passing it predicts better ROI |
| `edge_ev` | 21 | +22.4% | 42 | -11.9% | +34.3% | helpful: passing it predicts better ROI |
| `concentration` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `event_integrity` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `freshness` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `provenance` | 63 | -5.1% | 0 | — | — | never failed on resolved signals — untested by this sample |
| `liquidity` | 43 | -5.1% | 20 | -5.0% | -0.1% | indistinguishable: adds no measurable information |
| `sample_mc` | 59 | -5.1% | 4 | -3.7% | -1.4% | indistinguishable: adds no measurable information |
| `agreement` | 28 | -5.4% | 35 | -4.8% | -0.6% | indistinguishable: adds no measurable information |
| `edge_vs_market` | 51 | -12.6% | 12 | +26.2% | -38.8% | counter-productive: passing it predicts worse ROI |

### 5. Trade vs. no-trade filter

_`BET` = signals the system acted on; `REJECT` = signals it declined. If the filter works, `BET` should beat `REJECT`._

| Decision | Signals | ROI | Net P&L | Win rate | p | Verdict |
|---|---|---|---|---|---|---|
| `REJECT` | 51 | -10.1% | -$2.92 | 51.0% | 0.374 | RANKED (not significant) |
| `BET` | 12 | +34.1% | +$1.27 | 41.7% | 0.441 | DIRECTIONAL (small n) |

### 6. Where the edge lives: ROI by entry price

_Cheap contracts pay big when they win and lose the whole stake when they lose. Read ROI together with the sample size._

| Entry price | Signals | Win rate | ROI | Net P&L | Verdict |
|---|---|---|---|---|---|
| <$0.10 (longshot) | 1 | 0.0% | -100.0% | -$0.02 | NO EVIDENCE |
| $0.10-0.30 | 10 | 10.0% | -63.6% | -$1.75 | DIRECTIONAL (small n) |
| $0.30-0.50 | 21 | 42.9% | +5.2% | +$0.44 | DIRECTIONAL (small n) |
| $0.50-0.70 | 19 | 63.2% | -1.0% | -$0.12 | DIRECTIONAL (small n) |
| $0.70-0.90 | 12 | 75.0% | -2.2% | -$0.21 | DIRECTIONAL (small n) |

### 7. By category

| Category | Signals | ROI | Net P&L | Win rate | Verdict |
|---|---|---|---|---|---|
| NBA | 63 | -5.1% | -$1.65 | 49.2% | RANKED (not significant) |

_Coverage: where signals and settled markets exist (categories with no signals yet are the research frontier)._

| Category | Settled markets in DB | Signals | Resolved | Pending | Excluded | State |
|---|---|---|---|---|---|---|
| Economics | 868 | 0 | 0 | 0 | 0 | no signals |
| NBA | 649 | 319 | 63 | 160 | 96 | scored |
| NFL | 635 | 16 | 0 | 0 | 16 | excluded only |
| NCAA Women's Basketball | 634 | 0 | 0 | 0 | 0 | no signals |
| NCAA Men's Basketball | 622 | 16 | 0 | 0 | 16 | excluded only |
| NCAA Football | 565 | 0 | 0 | 0 | 0 | no signals |
| Other | 494 | 0 | 0 | 0 | 0 | no signals |
| Crypto | 137 | 0 | 0 | 0 | 0 | no signals |
| Esports | 89 | 0 | 0 | 0 | 0 | no signals |
| Weather | 40 | 0 | 0 | 0 | 0 | no signals |
| NHL | 35 | 0 | 0 | 0 | 0 | no signals |
| Perps/Futures | 9 | 0 | 0 | 0 | 0 | no signals |

### 8. Individual signals ranked by ROI

> **Read with care:** the 63 resolved signals come from only **31 distinct tickers** across **16 games**. Several rows are the same market, so they are not independent wins. Single-signal ROI is dominated by cheap winning entries. Rank is by ROI for transparency, not as a trading recommendation.

**Top 10 by ROI**

| Signal | Ticker | Strategy | Gates | Decision | Entry | Result | Net P&L | ROI |
|---|---|---|---|---|---|---|---|---|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | v1 | 8/10 | BET | $0.29 | WIN | +$0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | v1 | 8/10 | REJECT | $0.30 | WIN | +$0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | v1 | 7/10 | REJECT | $0.30 | WIN | +$0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | v1 | 9/10 | BET | $0.35 | WIN | +$0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | v1 | 8/10 | REJECT | $0.35 | WIN | +$0.63 | +173.2% |
| #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | v2 | 9/10 | BET | $0.35 | WIN | +$0.63 | +173.2% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | v1 | 9/10 | BET | $0.37 | WIN | +$0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | v1 | 9/10 | BET | $0.39 | WIN | +$0.59 | +145.9% |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | v1 | 7/10 | REJECT | $0.44 | WIN | +$0.54 | +118.7% |
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | v1 | 7/10 | REJECT | $0.47 | WIN | +$0.51 | +105.1% |

**Bottom 5 by ROI**

| Signal | Ticker | Strategy | Gates | Decision | Entry | Result | Net P&L | ROI |
|---|---|---|---|---|---|---|---|---|
| #107 | `KXNBAGAME-26DEC27OKCHOU-HOU` | v1 | 6/10 | REJECT | $0.72 | LOSS | -$0.73 | -100.0% |
| #157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | v1 | 6/10 | REJECT | $0.72 | LOSS | -$0.73 | -100.0% |
| #152 | `KXNBAGAME-26DEC27CHAMIA-MIA` | v1 | 7/10 | REJECT | $0.71 | LOSS | -$0.72 | -100.0% |
| #102 | `KXNBAGAME-26DEC27CHAMIA-MIA` | v1 | 7/10 | REJECT | $0.67 | LOSS | -$0.69 | -100.0% |
| #139 | `KXNBAGAME-26DEC26CHAATL-ATL` | v1 | 7/10 | REJECT | $0.66 | LOSS | -$0.68 | -100.0% |

### 9. Waiting for settlement

_Pending signals are a queue, not a zero. They enter the ranking automatically once the event settles._

| Category | Pending signals | Next close (UTC) |
|---|---|---|
| NBA | 160 | 2027-01-01T00:00:00Z |

### 10. Reproduce these exact numbers

```bash
pip install -r requirements.txt
python3 -m savehumanity.signal_roi --verify     # recompute from the DB; prints REPRODUCTION MATCH
python3 -m savehumanity.signal_roi --explain 106  # trace one signal end to end
python3 -m savehumanity.roi_tables --check       # README tables match the payload
```

| Item | Value |
|---|---|
| Rule | 1 contract at the recorded signal price, held to verified settlement, net of the published Kalshi taker fee |
| Result fingerprint | `21c2dc8ea498d416…` |
| Input fingerprint (rows consumed) | `935eb82c83516a5a…` |
| Source DB (SHA-256, informational) | `857971dcee34dd16…` (read-only, mode=ro) |
| Generated | 2026-12-29T13:18:39Z |
| Full report | [`reports/SIGNAL_ROI_RANKING.md`](reports/SIGNAL_ROI_RANKING.md) |
| Full table of every signal | [`data/roi/signal_roi_latest.csv`](data/roi/signal_roi_latest.csv) |
