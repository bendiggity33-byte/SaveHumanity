# ROI — simple version (front door)

_Generated 2026-12-29T15:49:30Z by `savehumanity/roi_simple__shbd8d5c86.py` from the three published ROI payloads below. Kalshi **demo only** — no real money, no orders from this page._

**Bottom line.** Across 63 signals with a verified outcome, one contract each held to settlement lost **$1.65** on **$32.65** staked — ROI **-5.1%** (win rate 49.2%, p=0.653766). No strategy has both ≥30 settled signals and a positive, statistically significant ROI — so there is no defensible "best strategy" yet, only directional hints ranked below. 160 more signal(s) are pending settlement and will enter this ranking automatically.

| Resolved signals | Pending | Excluded (synthetic) | Net P&L (1-contract) | Staked | ROI | p | Verdict |
|---:|---:|---:|---:|---:|---:|---:|---|
| 63 | 160 | 128 | $-1.65 | $32.65 | -5.1% | 0.654 | RANKED (not significant) |

Universe: **351 stored signals** → 63 resolved (across 16 distinct games / 31 tickers), 160 pending settlement, 128 synthetic fixtures excluded. First-signal-per-ticker de-duplication: n=31, net $-0.86 on $15.86 staked (ROI -5.4%) — the honest independent-evidence count.

### Which "ROI" is which (they are never blended)

| Label | n | Net $ | ROI | What it means |
|---|---:|---:|---:|---|
| Recorded demo trades (R1) | 5 | $+5.95 | +40.5% | Actual closed demo trades with stored exit PnL. Tiny n. |
| Canonical 1-contract replay | 63 | $-1.65 | -5.1% | **The ranking rule below:** 1 contract at the recorded price, held to verified settlement, net of the published taker fee. |
| Stored-BET ladder replay (R3) | 12 | $+8.57 | +27.7% | What the system's own BET picks would have returned under the 1-unit staking ladder. |
| Model-implied (R6) | — | — | — | Frozen model probabilities × EV, **no outcomes. Not profit.** Hypothesis ranking only: `reports/STRATEGY_LEADERBOARD.md`. |

### Strategies ranked by ROI (1 contract per signal)

| # | Strategy | n | W/L | Win rate | 95% CI | Net | Staked | ROI | p | Verdict |
|---:|---|---:|---|---:|---|---|---:|---:|---:|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | [37–62%] | $-1.58 | $30.58 | -5.1% | 0.657 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | [15–85%] | $-0.08 | $2.08 | -3.7% | 0.946 | NO EVIDENCE |

### Best individual signals by ROI

_Highest return per dollar staked. Cheap winning longshots always top this table — read the Net column, not just the ROI column._

| Signal | Ticker | Decision | Gates | Entry | Outcome | Net | ROI |
|---:|---|:---:|---:|---:|---|---:|---:|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | BET | 8/10 | $0.29 | WIN | $+0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | REJECT | 8/10 | $0.30 | WIN | $+0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | REJECT | 7/10 | $0.30 | WIN | $+0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | BET | 9/10 | $0.35 | WIN | $+0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | REJECT | 8/10 | $0.35 | WIN | $+0.63 | +173.2% |
| #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | BET | 9/10 | $0.35 | WIN | $+0.63 | +173.2% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | BET | 9/10 | $0.37 | WIN | $+0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | BET | 9/10 | $0.39 | WIN | $+0.59 | +145.9% |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | REJECT | 7/10 | $0.44 | WIN | $+0.54 | +118.7% |
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | REJECT | 7/10 | $0.47 | WIN | $+0.51 | +105.1% |

### ROI by validation gates passed

_If gates work, ROI should rise with the count. It does not have to — this is the test._

| Gates | n | W/L | Win rate | Net | Staked | ROI | Verdict |
|---|---:|---|---:|---:|---:|---:|---|
| `6/10` | 10 | 7/3 | 70.0% | $+0.45 | $6.55 | +6.9% | DIRECTIONAL (small n) |
| `8/10` | 16 | 6/10 | 37.5% | $-0.72 | $6.72 | -10.7% | DIRECTIONAL (small n) |
| `7/10` | 28 | 14/14 | 50.0% | $-2.63 | $16.63 | -15.8% | DIRECTIONAL (small n) |
| `9/10` | 8 | 4/4 | 50.0% | $+1.66 | $2.34 | +71.2% | NO EVIDENCE |
| `10/10` | 1 | 0/1 | 0.0% | $-0.43 | $0.43 | -100.0% | NO EVIDENCE |

### Which single gates discriminate?

_ROI edge = ROI when the gate passed minus ROI when it failed._

| Gate | Passed n | ROI passed | Failed n | ROI failed | ROI edge | Reading |
|---|---:|---:|---:|---:|---:|---|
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

### Did the trade/no-trade filter help? (BET vs REJECT)

| Decision | n | W/L | Net | Staked | ROI | Verdict |
|---|---:|---|---:|---:|---:|---|---|
| `REJECT` | 51 | 26/25 | $-2.92 | $28.93 | -10.1% | RANKED (not significant) |
| `BET` | 12 | 5/7 | $+1.27 | $3.73 | +34.1% | DIRECTIONAL (small n) |

### Categories: scored vs waiting

| Category | Resolved signals | ROI | Pending | Settled markets in DB | State |
|---|---:|---:|---:|---:|---|
| `Economics` | 0 | — | 0 | 868 | no signals |
| `NBA` | 63 | -5.1% | 160 | 649 | scored |
| `NFL` | 0 | — | 0 | 635 | excluded only |
| `NCAA Women's Basketball` | 0 | — | 0 | 634 | no signals |
| `NCAA Men's Basketball` | 0 | — | 0 | 622 | excluded only |
| `NCAA Football` | 0 | — | 0 | 565 | no signals |
| `Other` | 0 | — | 0 | 494 | no signals |
| `Crypto` | 0 | — | 0 | 137 | no signals |
| `Esports` | 0 | — | 0 | 89 | no signals |
| `Weather` | 0 | — | 0 | 40 | no signals |
| `NHL` | 0 | — | 0 | 35 | no signals |
| `Perps/Futures` | 0 | — | 0 | 9 | no signals |

### Did the model beat the price?

Model Brier 0.2069 vs market 0.2121; log-loss 0.6041 vs 0.6089 on n=63 — the model was marginally better calibrated than the price, yet fees and paying above the model's edge still left net ROI negative.

### Cross-check: three independent implementations agree?

| Check | Values | Agree? |
|---|---|:---:|
| Settled-signal universe (A vs C vs B snapshot) | signal_roi=63; ladder_replay=63; flat_stake_snapshot=63 | YES |
| One-contract net P&L (A vs C) | signal_roi_usd=-1.6524; ladder_replay_usd=-1.65 | YES |
| Flat-stake ROI (A vs B) | signal_roi_pct=-5.06; roi_rank_pct=-5.2 | YES |

**Reproduce everything above with one command** (read-only, no network, no keys):

```bash
python3 -m savehumanity.roi_simple__shbd8d5c86 --check   # this page + all 3 underlying systems
python3 -m savehumanity.signal_roi --explain <signal id>  # trace any single row by hand
```

_Numbers fingerprint `073f6a44d4050af2…` (payload `data/roi_simple__shbd8d5c86.json`; standalone page `reports/ROI_SIMPLE.md`). Full tables, price-band and worst-signal detail: `reports/SIGNAL_ROI_RANKING.md`; ladder economics: `reports/ROI_ANALYSIS.md`; flat-stake snapshot ranking: `reports/ROI_RANKING.md`. Groups under 30 resolved signals are labelled NO EVIDENCE / DIRECTIONAL and never top a ranking — a lucky longshot cannot win this board._

## Inputs (published fingerprints)

- signal_roi result fingerprint: `21c2dc8ea498d416…`
- ladder-replay payload sha256: `6b25a6970cddbbb9…`
- flat-stake snapshot sha256: `c0f4c1a12ddfbdce…`
- front-door payload sha256: `073f6a44d4050af2b39e12cc1877a28b4b2cccfd355925180a3faa885a92610b`
