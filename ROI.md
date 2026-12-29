# ROI — best signals by ROI (start here)

_Generated 2026-12-29T15:44:54Z by `python -m savehumanity.roi` · DB sha256 `663416896a0dd410…` · demo only, never real money._

> **One rule for every row below:** 1 contract at the recorded signal price, held to verified settlement, net of fee. ROI = net PnL ÷ cost. Two independent code paths compute it; they must agree (see §1).

## 0. The 30-second answer

- **Actual demo profit so far: $+5.95** on $14.71 deployed across 5 closed trade(s) (+40.5% ROI). 21 trade(s) still open — not counted as profit.
- **Counterfactual (what every settled signal would have returned): $-1.65 on $31.70 cost, ROI -5.2%** across 63 settled signals (31 wins). Cross-check engine: -5.1% on n=63 — AGREES (Δ -0.14pp, fee treatment only).
- **Is it an edge? No.** p=0.524 (Bonferroni-adjusted 1.000), 0 of 26 ranked groups significant. Treat every top row below as a hypothesis, not a promise.
- **Sample:** 63 settled of 351 stored signals (160 pending, 128 synthetic excluded). The sample — not the strategy — is the constraint.

## 1. Did we make money? (the only confusing part, fixed)

| # | What it is | n | Cost $ | Net $ | ROI | Trust it? |
|---|---|---|---|---|---|---|
| R1 | Recorded demo trades (closed, PnL stored) — actual profit | 5 | 14.71 | $+5.95 | +40.5% | Yes — but n is tiny, so it ranks nothing yet |
| R2 | Counterfactual flat-stake (`roi_rank`, assumed fee) | 63 | 31.70 | $-1.65 | -5.2% | Best realized estimate; provisional at this n |
| R3 | Counterfactual flat-stake (`signal_roi`, published fee) | 63 | 32.65 | $-1.65 | -5.1% | Independent cross-check of R2 |
| R4 | Open/resting demo trades (exposure, not profit) | 21 | — | — | — | Never counted as zero or profit |

R1 is what happened. R2/R3 are what the signals would have done. Never add them together.

## 2. Best signals by ROI (individual signals, ranked)

Highest return per dollar staked. Cheap winning longshots always top this table — read the price column before believing any line.

| # | Signal | Ticker | Side | Decision | Gates | Price $ | Outcome | Net $ | ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | BET | 8/10 | $0.29 | WIN | $+0.70 | +228.4% |
| 2 | #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | REJECT | 8/10 | $0.30 | WIN | $+0.69 | +217.8% |
| 3 | #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | yes | REJECT | 7/10 | $0.30 | WIN | $+0.69 | +217.8% |
| 4 | #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | yes | BET | 9/10 | $0.35 | WIN | $+0.63 | +173.2% |
| 5 | #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | REJECT | 8/10 | $0.35 | WIN | $+0.63 | +173.2% |
| 6 | #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | BET | 9/10 | $0.35 | WIN | $+0.63 | +173.2% |
| 7 | #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | yes | BET | 9/10 | $0.37 | WIN | $+0.61 | +158.8% |
| 8 | #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | yes | BET | 9/10 | $0.39 | WIN | $+0.59 | +145.9% |
| 9 | #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | REJECT | 7/10 | $0.44 | WIN | $+0.54 | +118.7% |
| 10 | #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | yes | REJECT | 7/10 | $0.47 | WIN | $+0.51 | +105.1% |
| 11 | #92 | `KXNBAGAME-26DEC26DETCHI-DET` | yes | REJECT | 6/10 | $0.58 | WIN | $+0.40 | +67.5% |
| 12 | #97 | `KXNBAGAME-26DEC27PORDET-DET` | yes | REJECT | 6/10 | $0.58 | WIN | $+0.40 | +67.5% |
| 13 | #91 | `KXNBAGAME-26DEC26TORORL-ORL` | yes | REJECT | 7/10 | $0.59 | WIN | $+0.39 | +64.7% |
| 14 | #147 | `KXNBAGAME-26DEC27PORDET-DET` | yes | REJECT | 6/10 | $0.59 | WIN | $+0.39 | +64.7% |
| 15 | #135 | `KXNBAGAME-26DEC26PHXDAL-DAL` | yes | REJECT | 6/10 | $0.60 | WIN | $+0.38 | +62.1% |

Full ranked list (every settled signal): `data/roi/signal_roi_latest.csv` and `data/roi_dataset/signals_snapshot.csv`.

## 3. Best strategies by ROI

| Strategy | n | Win% | ROI | Model-implied ROI | p | Note |
|---|---|---|---|---|---|---|
| `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 50% | -3.8% | -4.4% | 0.995 | insufficient_n |
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 49% | -5.3% | -5.6% | 0.506 | - |

## 4. Best gate configurations by ROI

Gate-count thresholds, EV thresholds and gate×EV combos, ranked by ROI. Nested rules are descriptive, not independent tests.

### 4a. Top 10 ranked groups (any dimension)

| # | Dimension | Group | n | Win% | ROI | p_bonf | Flags |
|---|---|---|---|---|---|---|---|
| 1 | ev_per_contract | `d) >=0.05` | 17 | 41% | +41.6% | 1.000 | both_halves_positive,small_n |
| 2 | combo_rule | `gates_passed>=8 & ev>=0.05` | 15 | 40% | +37.7% | 1.000 | both_halves_positive,small_n |
| 3 | price_band | `b) 0.25-0.40` | 18 | 44% | +37.3% | 1.000 | both_halves_positive,small_n |
| 4 | decision | `BET` | 12 | 42% | +35.8% | 1.000 | both_halves_positive,small_n |
| 5 | combo_rule | `gates_passed>=8 & ev>=0.00` | 18 | 39% | +28.8% | 1.000 | both_halves_positive,small_n |
| 6 | edge_vs_market | `b) 0-0.05` | 12 | 67% | +28.5% | 1.000 | both_halves_positive,small_n |
| 7 | ev_rule | `ev_per_contract>=0.03` | 21 | 38% | +23.5% | 1.000 | both_halves_positive |
| 8 | ev_rule | `ev_per_contract>=0.00` | 24 | 42% | +23.0% | 1.000 | both_halves_positive |
| 9 | edge_rule | `model_minus_market>=0.00` | 34 | 47% | +21.6% | 1.000 | both_halves_positive |
| 10 | edge_rule | `model_minus_market>=0.05` | 22 | 36% | +15.2% | 1.000 | both_halves_positive |

### 4b. Gates passed (cumulative)

| Rule | n | Win% | ROI | p | Flags |
|---|---|---|---|---|---|
| `gates_passed>=8` | 25 | 40% | +5.7% | 0.927 | both_halves_positive |
| `gates_passed>=7` | 53 | 45% | -8.3% | 0.453 | - |
| `gates_passed>=9` | 9 | 44% | +46.9% | 0.734 | insufficient_n |
| `gates_passed>=1` | 63 | 49% | -5.2% | 0.524 | duplicate |
| `gates_passed>=2` | 63 | 49% | -5.2% | 0.524 | duplicate |
| `gates_passed>=3` | 63 | 49% | -5.2% | 0.524 | duplicate |
| `gates_passed>=4` | 63 | 49% | -5.2% | 0.524 | duplicate |
| `gates_passed>=5` | 63 | 49% | -5.2% | 0.524 | duplicate |
| `gates_passed>=6` | 63 | 49% | -5.2% | 0.524 | duplicate |
| `gates_passed>=10` | 1 | 0% | -104.1% | – | duplicate |

### 4c. Worst 5 ranked groups (candidates to eliminate)

| # | Dimension | Group | n | Win% | ROI | Flags |
|---|---|---|---|---|---|---|
| 26 | price_band | `d) 0.60-0.75` | 17 | 47% | -30.0% | - |
| 25 | price_band | `c) 0.40-0.60` | 16 | 38% | -25.2% | - |
| 24 | edge_vs_market | `a) <0` | 29 | 52% | -23.2% | - |
| 23 | disagreement | `a) <=0.03 (High)` | 12 | 42% | -22.4% | - |
| 22 | gates_passed | `7/10` | 28 | 50% | -16.2% | - |

## 5. ROI by price band, category and decision

### Entry price

| Group | n | Win% | ROI | Flags |
|---|---|---|---|---|
| `a) <0.25` | 3 | 0% | -105.5% | insufficient_n |
| `b) 0.25-0.40` | 18 | 44% | +37.3% | both_halves_positive,small_n |
| `c) 0.40-0.60` | 16 | 38% | -25.2% | - |
| `d) 0.60-0.75` | 17 | 47% | -30.0% | - |
| `e) >=0.75` | 9 | 100% | +28.8% | insufficient_n |

### League / category

| Group | n | Win% | ROI | Flags |
|---|---|---|---|---|
| `NBA` | 63 | 49% | -5.2% | - |

### System decision (BET vs REJECT)

| Group | n | Win% | ROI | Flags |
|---|---|---|---|---|
| `BET` | 12 | 42% | +35.8% | both_halves_positive,small_n |
| `REJECT` | 51 | 51% | -10.4% | - |

## 6. Worst individual signals by ROI

| Signal | Ticker | Price $ | Outcome | Net $ | ROI |
|---|---|---|---|---|---|
| #204 | `KXNBAGAME-26DEC28CLEBOS-CLE` | $0.24 | loss | $-0.25 | -100.0% |
| #203 | `KXNBAGAME-26DEC28MINDEN-DEN` | $0.66 | loss | $-0.68 | -100.0% |
| #160 | `KXNBAGAME-26DEC28CLEBOS-CLE` | $0.25 | loss | $-0.26 | -100.0% |
| #159 | `KXNBAGAME-26DEC28MINDEN-DEN` | $0.60 | loss | $-0.62 | -100.0% |
| #157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | $0.72 | loss | $-0.73 | -100.0% |
| #155 | `KXNBAGAME-26DEC27MILORL-MIL` | $0.27 | loss | $-0.28 | -100.0% |
| #152 | `KXNBAGAME-26DEC27CHAMIA-MIA` | $0.71 | loss | $-0.72 | -100.0% |
| #151 | `KXNBAGAME-26DEC27PHILAC-LAC` | $0.29 | loss | $-0.30 | -100.0% |
| #148 | `KXNBAGAME-26DEC27MEMLAL-MEM` | $0.40 | loss | $-0.42 | -100.0% |
| #146 | `KXNBAGAME-26DEC27PORDET-POR` | $0.44 | loss | $-0.46 | -100.0% |

## 7. How to reproduce (no keys, no network, ~1 minute)

```bash
pip install -r requirements.txt
python -m savehumanity.roi --check   # verify every number below (CI gate)
python -m savehumanity.roi            # regenerate ROI.md + all ROI artifacts
python3 -m savehumanity.signal_roi --explain <signal_id>  # trace one row by hand
```

`--check` recomputes everything from `data/savehumanity.db` (opened `mode=ro`) and fails if any committed number drifted. The DB is never written by this command.

## 8. Method in plain English

- **Signal** = one stored model recommendation: ticker, side, price, model probability, 10 validation-gate results.
- **Outcome** = verified settlement only: S1 Kalshi exchange resolution > S3 main-DB verified final > S2 ESPN final (frozen resolver, lookahead-guarded). Unresolved = pending queue, never zero.
- **Fee** = `Config.fee_rate × price × (1−price)` per contract (ASSUMED, labelled everywhere). The `signal_roi` cross-check uses the published taker schedule instead — the gap between R2 and R3 is only this choice.
- **Synthetic fixtures** (`-SEED-` tickers) are counted and excluded, never scored.
- **Significance** = one-sample t-test on per-signal returns, Bonferroni over the ranked family; Wilson 95% CI on win rate. Walk-forward: best group on the earlier half is reported on the later half.

## 9. Where to go next

| Need | Go to |
|---|---|
| Full ranked-group detail (every dimension) | `reports/ROI_RANKING.md` |
| Reader page: calibration, gate diagnostics, coverage | `reports/SIGNAL_ROI_RANKING.md` |
| 20-line brief | `reports/ROI_BOTTOM_LINE.md` |
| Ladder-staked replay (R1–R6) | `reports/ROI_ANALYSIS.md` |
| Spreadsheet of every settled signal | `data/roi/signal_roi_latest.csv` |
| Frozen snapshot + ranking CSV/JSON | `data/roi_dataset/` |
| Method, worked fee arithmetic | `docs/ROI_IN_60_SECONDS.md` |

## 10. Provenance

- Spec: `ROI_FRONTDOOR_v1` · snapshot sha256 `c0f4c1a12ddfbdce9718946ea7145eaeb85d7b3812cd68ab8ede449bee1f26e8`
- Snapshot rows: 351 · settle counts: seed_excluded 128, settled 63, unresolved_no_evidence 160
- `signal_roi` fingerprints: input `935eb82c83516a5a…` result `21c2dc8ea498d416…`
- Cross-check R2 vs R3: Δ -0.14pp (AGREES)
- Walk-forward: best early group `combo_rule: gates_passed>=9 & ev>=0.05` early +54.8% (n=7) → late n/a (n=0) — inconclusive (late half n<5)
