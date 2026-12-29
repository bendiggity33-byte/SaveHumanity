# ROI REPORT — Kalshi DEMO book, ranked by ROI

_Input SHA-256 `55f8a9ad0816c16de4810bf9ad0346f3986b91d5589cb1578590c9f273cb517f` · source: canonical DB `trades` + `signals` + `validation_gates` + `market_resolutions`, opened read-only · regenerate with `python -m savehumanity.roi_report` (verify with `--check`)._

> **Kalshi DEMO only.** Nothing in this report is real money, and the counterfactual tier is not even demo money — it is what the stored Kalshi resolutions *would have paid* had every signal been bought at decision time, held, and never exited. Read the caveats (§6) before quoting any number.

## 1. The 60-second version

- **Signals on file:** 297 (51 resolved against stored Kalshi outcomes, 246 still open).
- **Tier R — realized (demo money that actually moved):** 2 settled/closed trades across 2 signal(s), PnL $-0.59 on $4.84 staked → **ROI -12.2%**.
- **Tier CF — counterfactual hold-to-settlement (paper, 1 contract per signal):** n=51, won 25 (49.0%), gross PnL $-0.55 on $25.55 cost → **gross ROI -2.1%**; net of estimated taker fees $-1.56 (-6.1%).
- **BET vs REJECT split (sample description, not a causal claim):** BET $+1.00 gross (n=10, 33.3%) vs REJECT $-1.55 (n=41, -6.9%).
- **Calibration on resolved signals:** model Brier 0.205 vs market Brier 0.214 (lower is better; n=51).
- **Open exposure (unsettled demo orders):** $79.22 — reported as exposure, never as PnL.
- **No strategy is statistically significant.** Every aggregate below is PROVISIONAL until ≥30 settled trades per cohort exist. Today n is far below that in every cohort.

## 2. How to reproduce (and prove it)

```bash
pip install -r requirements.txt
python -m savehumanity.roi_report          # regenerates reports/ROI_REPORT.md, reports/roi_signals.csv, reports/roi_report.json
python -m savehumanity.roi_report --check  # exits 1 if committed artifacts drift from a fresh recompute
python -m pytest tests/test_roi_report__6e9cf3b0.py
```

The report contains no timestamps; its header carries `input_sha256`, a hash of the exact DB rows consumed. Committed artifacts + unchanged DB ⇒ byte-identical `--check`. If the DB is refreshed (e.g. by a data-collection workflow), re-run the first command and commit the result.

CSV schema (`reports/roi_signals.csv`, one row per signal, ordered by `signal_id`):

| column | meaning |
|---|---|
| `rank_realized` / `rank_counterfactual` / `rank_ev` | ROI rank in Tier R / Tier CF / by model EV (1 = best; empty = not measurable) |
| `realized_*` | Tier R: actual demo-trade PnL/stake/ROI (closed-or-settled trades only) |
| `cf_*` | Tier CF: hypothetical hold-to-settlement PnL per contract and ROI; `resolution` is the stored Kalshi outcome |
| `gates_passed`/`gates_total` | Validation-gate score for the signal (of 10) |

## 3. Tier R — realized demo trades (the only real money)

| Rank | Signal | Ticker | Strategy | Gates | Contracts @ price | Status | PnL | Staked | ROI |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullga` | 9/10 | 6 @ $0.39 | closed | $+0.66 | $2.34 | 28.2% |
| 2 | 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullga` | 9/10 | 125 @ $0.02 | closed | $-1.25 | $2.50 | -50.0% |

_Tier R is n=2. Two closed trades decided the entire P&L; this tier exists for accounting, not for conclusions._

## 4. Tier CF — every resolved signal, ranked by hold-to-settlement ROI

_Hypothetical: buy 1 contract at the signal's price_usd, hold to resolution, side as recorded. n=51 resolved; 10 of them carry decision=BET._

| Signal | Ticker | Strategy | Gates | Side @ price | EV/ctr | Outcome | PnL/ctr | CF ROI |
|---|---|---|---|---|---|---|---|---|
| 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.29 | $+0.12 | WIN | $+0.71 | 245% **BET** |
| 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.30 | $+0.11 | WIN | $+0.70 | 233% |
| 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.30 | $+0.09 | WIN | $+0.70 | 233% |
| 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.35 | $+0.07 | WIN | $+0.65 | 186% |
| 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 9/10 | yes @ $0.35 | $+0.06 | WIN | $+0.65 | 186% **BET** |
| 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 9/10 | yes @ $0.37 | $+0.06 | WIN | $+0.63 | 170% **BET** |
| 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 9/10 | yes @ $0.39 | $+0.08 | WIN | $+0.61 | 156% **BET** |
| 92 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.58 | $+0.01 | WIN | $+0.42 | 72% |
| 97 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.58 | $-0.02 | WIN | $+0.42 | 72% |
| 147 | `KXNBAGAME-26DEC27PORDET-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.59 | $-0.03 | WIN | $+0.41 | 69% |
| 91 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.59 | $-0.09 | WIN | $+0.41 | 69% |
| 142 | `KXNBAGAME-26DEC26DETCHI-DET` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.60 | $+0.00 | WIN | $+0.40 | 67% |
| 141 | `KXNBAGAME-26DEC26TORORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.60 | $-0.09 | WIN | $+0.40 | 67% |
| 135 | `KXNBAGAME-26DEC26PHXDAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.60 | $-0.12 | WIN | $+0.40 | 67% |
| 99 | `KXNBAGAME-26DEC27MEMLAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.62 | $-0.06 | WIN | $+0.38 | 61% |
| 149 | `KXNBAGAME-26DEC27MEMLAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.63 | $-0.05 | WIN | $+0.37 | 59% |
| 85 | `KXNBAGAME-26DEC26PHXDAL-DAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.65 | $-0.14 | WIN | $+0.35 | 54% |
| 95 | `KXNBAGAME-26DEC27INDDEN-DEN` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.66 | $-0.04 | WIN | $+0.34 | 52% |
| 145 | `KXNBAGAME-26DEC27INDDEN-DEN` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.68 | $-0.04 | WIN | $+0.32 | 47% |
| 154 | `KXNBAGAME-26DEC27MILORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.75 | $-0.11 | WIN | $+0.25 | 33% |
| 100 | `KXNBAGAME-26DEC27PHILAC-PHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.75 | $-0.17 | WIN | $+0.25 | 33% |
| 150 | `KXNBAGAME-26DEC27PHILAC-PHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.75 | $-0.17 | WIN | $+0.25 | 33% |
| 104 | `KXNBAGAME-26DEC27MILORL-ORL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.76 | $-0.12 | WIN | $+0.24 | 32% |
| 136 | `KXNBAGAME-26DEC26MEMLAC-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.76 | $-0.19 | WIN | $+0.24 | 32% |
| 86 | `KXNBAGAME-26DEC26MEMLAC-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.78 | $-0.21 | WIN | $+0.22 | 28% |
| 81 | `KXNBAGAME-26DEC25PHILAL-LAL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 9/10 | yes @ $0.02 | $+0.24 | LOSS | $-0.02 | -100% **BET** |
| 137 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.25 | $+0.15 | LOSS | $-0.25 | -100% |
| 87 | `KXNBAGAME-26DEC26MEMLAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 9/10 | yes @ $0.25 | $+0.14 | LOSS | $-0.25 | -100% **BET** |
| 84 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.36 | $+0.09 | LOSS | $-0.36 | -100% **BET** |
| 101 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 9/10 | yes @ $0.29 | $+0.08 | LOSS | $-0.29 | -100% **BET** |
| 151 | `KXNBAGAME-26DEC27PHILAC-LAC` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.29 | $+0.08 | LOSS | $-0.29 | -100% |
| 155 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.27 | $+0.05 | LOSS | $-0.27 | -100% |
| 105 | `KXNBAGAME-26DEC27MILORL-MIL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.27 | $+0.05 | LOSS | $-0.27 | -100% **BET** |
| 134 | `KXNBAGAME-26DEC26PHXDAL-PHX` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.43 | $+0.04 | LOSS | $-0.43 | -100% |
| 140 | `KXNBAGAME-26DEC26TORORL-TOR` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 10/10 | yes @ $0.41 | $+0.04 | LOSS | $-0.41 | -100% **BET** |
| 90 | `KXNBAGAME-26DEC26TORORL-TOR` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.43 | $+0.02 | LOSS | $-0.43 | -100% |
| 144 | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.33 | $-0.01 | LOSS | $-0.33 | -100% |
| 148 | `KXNBAGAME-26DEC27MEMLAL-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.40 | $-0.03 | LOSS | $-0.40 | -100% |
| 94 | `KXNBAGAME-26DEC27INDDEN-IND` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.37 | $-0.04 | LOSS | $-0.37 | -100% |
| 96 | `KXNBAGAME-26DEC27PORDET-POR` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.44 | $-0.05 | LOSS | $-0.44 | -100% |
| 146 | `KXNBAGAME-26DEC27PORDET-POR` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.44 | $-0.05 | LOSS | $-0.44 | -100% |
| 98 | `KXNBAGAME-26DEC27MEMLAL-MEM` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.43 | $-0.05 | LOSS | $-0.43 | -100% |
| 143 | `KXNBAGAME-26DEC26DETCHI-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 8/10 | yes @ $0.41 | $-0.05 | LOSS | $-0.41 | -100% |
| 93 | `KXNBAGAME-26DEC26DETCHI-CHI` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.44 | $-0.07 | LOSS | $-0.44 | -100% |
| 89 | `KXNBAGAME-26DEC26CHAATL-ATL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.64 | $-0.11 | LOSS | $-0.64 | -100% |
| 139 | `KXNBAGAME-26DEC26CHAATL-ATL` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.66 | $-0.12 | LOSS | $-0.66 | -100% |
| 102 | `KXNBAGAME-26DEC27CHAMIA-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.67 | $-0.13 | LOSS | $-0.67 | -100% |
| 83 | `KXNBAGAME-26DEC25OKCMIN-MIN` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.62 | $-0.13 | LOSS | $-0.62 | -100% |
| 152 | `KXNBAGAME-26DEC27CHAMIA-MIA` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 7/10 | yes @ $0.71 | $-0.14 | LOSS | $-0.71 | -100% |
| 107 | `KXNBAGAME-26DEC27OKCHOU-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.72 | $-0.16 | LOSS | $-0.72 | -100% |
| 157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | `SH-STRAT-005-market-slate-neutral-fullgame-v` | 6/10 | yes @ $0.72 | $-0.17 | LOSS | $-0.72 | -100% |

### 4a. Tier CF aggregates (1 contract per signal, equal weight)

| Cohort | n | Win rate | Gross PnL/ctr | Gross ROI | Net PnL (after est. fees) | Net ROI |
|---|---|---|---|---|---|---|
| ALL resolved | 51 | 49.0% | $-0.55 | -2.1% | $-1.56 | -6.1% |
| BET decisions | 10 | 40.0% | $+1.00 | 33.3% | $+0.81 | 27.0% |
| REJECT decisions | 41 | 51.2% | $-1.55 | -6.9% | $-2.37 | -10.5% |

### 4b. Tier CF by strategy

| Strategy | n | Wins | Win rate | Gross ROI | Net ROI |
|---|---|---|---|---|---|
| `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 51 | 25 | 49.0% | -2.1% | -6.1% |

### 4c. Tier CF by validation-gate count

| Gates | n | Wins | Win rate | Gross ROI | Net ROI |
|---|---|---|---|---|---|
| 6/10 | 10 | 7 | 70.0% | 9.6% | 6.4% |
| 7/10 | 22 | 9 | 40.9% | -26.7% | -30.3% |
| 8/10 | 12 | 6 | 50.0% | 25.0% | 20.0% |
| 9/10 | 6 | 3 | 50.0% | 79.6% | 73.0% |
| 10/10 | 1 | 0 | 0.0% | -100.0% | -104.9% |

### 4d. Tier CF by category (ticker-prefix derived)

| Category | n | Wins | Win rate | Gross ROI | Net ROI |
|---|---|---|---|---|---|
| NBA | 51 | 25 | 49.0% | -2.1% | -6.1% |

## 5. Tier E — unresolved signals, ranked by ex-ante EV

_246 signals have no stored resolution. They are ranked only by the model's EV at decision time (`ev_per_contract`) and by the gates passed — an opinion, not a result. Full ranking in the CSV (`rank_ev`). Top 15:_

| Rank | Signal | Ticker | Strategy | Gates | Decision | Price | EV/ctr | Units |
|---|---|---|---|---|---|---|---|---|
| 1 | 198 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 7/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 5 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | 8/10 | REJECT | $0.51 | $+0.25 | 5 |
| 2 | 13 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | 8/10 | REJECT | $0.51 | $+0.25 | 5 |
| 2 | 21 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | 8/10 | REJECT | $0.51 | $+0.25 | 5 |
| 2 | 29 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | 8/10 | REJECT | $0.51 | $+0.25 | 5 |
| 2 | 37 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | 8/10 | REJECT | $0.51 | $+0.25 | 5 |
| 2 | 45 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z` | 8/10 | REJECT | $0.51 | $+0.25 | 5 |
| 2 | 53 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 8/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 61 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 8/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 69 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 7/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 77 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 8/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 130 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 7/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 182 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 7/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 190 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 7/10 | REJECT | $0.51 | $+0.25 | 0.25 |
| 2 | 248 | `KXNRA-SEEDP026-PROP` | `SH-STRAT-002-player-prop-edge-z-v2` | 8/10 | REJECT | $0.51 | $+0.25 | 0.25 |

## 6. Caveats — read before quoting

1. **Demo money only.** Real-money trading is disabled in this codebase. Tier R P&L is a demo account.
2. **Tier CF is counterfactual.** It assumes a fill at the historical ask, no slippage, 100%
   resolution, full payout, no fees in the per-signal columns; the fee-adjusted line appears only
   in aggregates. It overstates what tradable size would earn.
3. **Small n everywhere.** n=2 settled trades (Tier R), n=51 resolved signals (Tier CF). Every ROI
   here is PROVISIONAL; none clears the ≥30-settled-trade promotion bar in `savehumanity/leaderboard.py`.
4. **Multiple comparisons.** 151+ statistics are quoted on this page; treat single-cell wins as noise
   until they replicate on data that did not inform the process that produced them.
5. **Gate count is shown, not causal.** A 9/10 bucket outperforming 8/10 does not prove gate 6 caused it.
6. **Resolutions source.** `market_resolutions` rows are Kalshi demo-API outcomes ingested by the
   data-collection workflow; sports rows use the game's two moneyline tickers (same game twice).
7. **Category is inferred** from the ticker prefix (the signals table has no category column);
   everything unmapped falls into `Other`.

## 7. Files

| File | Role |
|---|---|
| `reports/ROI_REPORT.md` | This report (regenerated byte-identically over the same DB) |
| `reports/roi_signals.csv` | One row per signal — the reproducible ranking |
| `reports/roi_report.json` | Machine-readable payload incl. `input_sha256` |
| `savehumanity/roi_report.py` | The generator (read-only, stdlib-only) |
| `tests/test_roi_report__6e9cf3b0.py` | Unit + real-DB smoke tests |
| `docs/ROI_ANALYSIS.md` | Methodology, definitions, reproduction runbook |
| `.github/workflows/roi-report.yml` | CI: `--check` on every push |
