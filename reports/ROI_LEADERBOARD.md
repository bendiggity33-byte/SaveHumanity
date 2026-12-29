# ROI leaderboard — every signal ranked by ROI (Kalshi 4.0)

> **Read this first, verify it in 10 seconds.** One canonical rule for every realized number: *one contract at the recorded price, held to verified settlement, net of the published Kalshi taker fee*. Groups with fewer than 30 resolved signals are sorted **below** every ranked group, so a lucky longshot can never top this board.

## 0. Bottom line (30 seconds)

- **Canonical ROI: -5.1%** — $-1.65 on $32.65 staked over **63 resolved signals** (31W/32L, 31 tickers, 16 distinct games), p=0.654, verdict **RANKED (not significant)**.
- Universe: **351 stored signals → 63 resolved, 160 pending, 128 synthetic-excluded, 0 lookahead-excluded, 0 bad-data.** Resolved coverage is 28.25% of the eligible universe — sample size, not gate tuning, is the binding constraint.
- Calibration: model Brier 0.2069 vs market 0.2121; log-loss 0.6041 vs 0.6089; realized win rate 49.2% vs mean market prob 48.1% (edge +1.1%). The model slightly beat the price and still lost money after fees.
- Gate grid: **0 of 144 configs STABLE, 0 Bonferroni-significant — no gate configuration is promotable at this n.**

- Minimum-gates sweep (k=1..10, §3): ROI does **not** rise monotonically with stricter gates at this n (k≥8: +5.5% at n=25, directional only; k≥10 is a single losing signal). Gates that discriminate here: `risk_limits`, `edge_ev`. Currently counter-productive: `edge_vs_market`. All directional until n≥30 per group.

**Engine cross-checks:** ✓ settled signal count agrees; ✓ one-contract net agrees (fee-rounding tolerance $0.02)

## 1. Which ROI? — the reconciliation table (never mix these)

| # | Definition | n | Staked $ | Net $ | ROI | How to read it |
|---|---|---|---|---|---|---|
| **R1** | Recorded demo trades (closed, stored PnL) | 5 | $14.71 | $+5.95 | +40.5% | ACTUAL demo result — tiny n, trust the number not the ranking |
| **R2** | Hold-to-settlement counterfactual (same trades) | 12 | — | $+8.52 | — | Counterfactual — recorded exits stand as stored |
| **R3** | Stored-BET ladder replay (system's own picks, 1-unit ladder) | 12 | $30.91 | $+8.57 | +27.7% | DIRECTIONAL (small n) — staking ladder, not 1-contract |
| **R4** | All-settled ladder replay (every settled signal) | 63 | $61.73 | $+7.34 | +11.9% | Diagnostic of the whole signal stream, ladder-staked |
| **R5** | CANONICAL: 1 contract per settled signal | 63 | $32.65 | $-1.65 | -5.1% | RANKED (not significant) |
| **R6** | Frozen flat-stake snapshot (roi_rank, older DB snapshot) | 51 | — | — | -5.2% | Cross-check only — frozen at n=51; superseded by R5 |

Why R3/R1 look 'better' than R5: they bet on a subset (the system's own BETs / closed demo trades) with a staking ladder. R5 is the honest whole-stream baseline. R6 is a frozen older snapshot kept only as an independent cross-check (it agrees with R5 once its smaller n=51 sample is recognised).

## 2. Strategies ranked by canonical ROI

| # | Strategy | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | [37–62%] | $-1.58 | $30.58 | -5.1% | 0.657 | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | [15–85%] | $-0.08 | $2.08 | -3.7% | 0.946 | NO EVIDENCE |

## 3. Do more gates help? — realized ROI by gates passed, and by threshold k

| # | Gates passed | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `9/10` | 8 | 4/4 | 50.0% | [22–78%] | $+1.66 | $2.34 | +71.2% | 0.188 | NO EVIDENCE |
| 2 | `6/10` | 10 | 7/3 | 70.0% | [40–89%] | $+0.45 | $6.55 | +6.9% | 0.767 | DIRECTIONAL (small n) |
| 3 | `8/10` | 16 | 6/10 | 37.5% | [18–61%] | $-0.72 | $6.72 | -10.7% | 0.705 | DIRECTIONAL (small n) |
| 4 | `7/10` | 28 | 14/14 | 50.0% | [33–67%] | $-2.63 | $16.63 | -15.8% | 0.280 | DIRECTIONAL (small n) |
| 5 | `10/10` | 1 | 0/1 | 0.0% | [0–79%] | $-0.43 | $0.43 | -100.0% | — | NO EVIDENCE |

Minimum-gates sweep (canonical, realized): bet only if gates ≥ k.

| k ≥ | n | Wins | Win% | Staked $ | Net $ | ROI | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | 63 | 31 | 49.2% | $32.65 | $-1.65 | -5.1% | RANKED |
| 2 | 63 | 31 | 49.2% | $32.65 | $-1.65 | -5.1% | RANKED |
| 3 | 63 | 31 | 49.2% | $32.65 | $-1.65 | -5.1% | RANKED |
| 4 | 63 | 31 | 49.2% | $32.65 | $-1.65 | -5.1% | RANKED |
| 5 | 63 | 31 | 49.2% | $32.65 | $-1.65 | -5.1% | RANKED |
| 6 | 63 | 31 | 49.2% | $32.65 | $-1.65 | -5.1% | RANKED |
| 7 | 53 | 24 | 45.3% | $26.11 | $-2.11 | -8.1% | RANKED |
| 8 | 25 | 10 | 40.0% | $9.48 | $+0.52 | +5.5% | DIRECTIONAL (small n) |
| 9 | 9 | 4 | 44.4% | $2.76 | $+1.24 | +44.8% | NO EVIDENCE |
| 10 | 1 | 0 | 0.0% | $0.43 | $-0.43 | -100.0% | NO EVIDENCE |

Individual gate diagnostics (ROI when passed minus ROI when failed; positive = the gate discriminated on settled data):

| Gate | n pass | ROI pass | n fail | ROI fail | Edge (pts) | Note |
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

## 4. BET vs REJECT filter, and ROI by entry price

| # | Decision | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `REJECT` | 51 | 26/25 | 51.0% | [38–64%] | $-2.92 | $28.93 | -10.1% | 0.374 | RANKED (not significant) |
| 2 | `BET` | 12 | 5/7 | 41.7% | [19–68%] | $+1.27 | $3.73 | +34.1% | 0.441 | DIRECTIONAL (small n) |

_Price bands in natural price order (not ranked by ROI); every band is small-n, so none may be promoted._

| Entry price band | n | W/L | Win% | 95% CI | Net $ | Staked $ | ROI | p | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| `a. <$0.10 (longshot)` | 1 | 0/1 | 0.0% | [0–79%] | $-0.02 | $0.02 | -100.0% | — | NO EVIDENCE |
| `b. $0.10-0.30` | 10 | 1/9 | 10.0% | [2–40%] | $-1.75 | $2.75 | -63.6% | 0.072 | DIRECTIONAL (small n) |
| `c. $0.30-0.50` | 21 | 9/12 | 42.9% | [24–63%] | $+0.44 | $8.56 | +5.2% | 0.855 | DIRECTIONAL (small n) |
| `d. $0.50-0.70` | 19 | 12/7 | 63.2% | [41–81%] | $-0.12 | $12.12 | -1.0% | 0.956 | DIRECTIONAL (small n) |
| `e. $0.70-0.90` | 12 | 9/3 | 75.0% | [47–91%] | $-0.21 | $9.21 | -2.2% | 0.890 | DIRECTIONAL (small n) |

## 5. Category coverage — where a ranking does not exist yet

Weather, politics, elections, crypto, economics, culture/mentions etc. have settled markets in the DB but **zero scored signals**: their ROI is `INSUFFICIENT_DATA`, not 0%. They enter this table automatically once their collectors/models emit signals that settle.

| Category | Settled mkts in DB | Signals | Resolved | Pending | Excluded | Status |
|---|---|---|---|---|---|---|
| `Economics` | 868 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `NBA` | 649 | 319 | 63 | 160 | 96 | SCORED |
| `NFL` | 635 | 16 | 0 | 0 | 16 | INSUFFICIENT_DATA |
| `NCAA Women's Basketball` | 634 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `NCAA Men's Basketball` | 622 | 16 | 0 | 0 | 16 | INSUFFICIENT_DATA |
| `NCAA Football` | 565 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `Other` | 494 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `Crypto` | 137 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `Esports` | 89 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `Weather` | 40 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `NHL` | 35 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |
| `Perps/Futures` | 9 | 0 | 0 | 0 | 0 | INSUFFICIENT_DATA |

## 6. Best and worst individual signals (canonical, per-dollar ROI)

Warning: multiple signals share one game/ticker, so the top rows are not independent bets. Read `n` and distinct-games before believing any line.

| # | Signal | Ticker | Decision | Gates | Entry $ | Net $ | ROI | Result |
|---|---|---|---|---|---|---|---|---|
| 1 | 106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | BET | 8/10 | 0.29 | $+0.70 | +228.4% | WIN |
| 2 | 153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | REJECT | 8/10 | 0.30 | $+0.69 | +217.8% | WIN |
| 3 | 156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | REJECT | 7/10 | 0.30 | $+0.69 | +217.8% | WIN |
| 4 | 103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | BET | 9/10 | 0.35 | $+0.63 | +173.2% | WIN |
| 5 | 138 | `KXNBAGAME-26DEC26CHAATL-CHA` | REJECT | 8/10 | 0.35 | $+0.63 | +173.2% | WIN |
| 6 | 202 | `KXNBAGAME-26DEC28MINDEN-MIN` | BET | 9/10 | 0.35 | $+0.63 | +173.2% | WIN |
| 7 | 88 | `KXNBAGAME-26DEC26CHAATL-CHA` | BET | 9/10 | 0.37 | $+0.61 | +158.8% | WIN |
| 8 | 82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | BET | 9/10 | 0.39 | $+0.59 | +145.9% | WIN |
| 9 | 158 | `KXNBAGAME-26DEC28MINDEN-MIN` | REJECT | 7/10 | 0.44 | $+0.54 | +118.7% | WIN |
| 10 | 108 | `KXNBAGAME-26DEC28MINDEN-MIN` | REJECT | 7/10 | 0.47 | $+0.51 | +105.1% | WIN |

Worst five:

| Signal | Ticker | Decision | Gates | Entry $ | Net $ | ROI | Result |
|---|---|---|---|---|---|---|---|
| 204 | `KXNBAGAME-26DEC28CLEBOS-CLE` | REJECT | 8/10 | 0.24 | $-0.25 | -100.0% | loss |
| 203 | `KXNBAGAME-26DEC28MINDEN-DEN` | REJECT | 7/10 | 0.66 | $-0.68 | -100.0% | loss |
| 160 | `KXNBAGAME-26DEC28CLEBOS-CLE` | REJECT | 8/10 | 0.25 | $-0.26 | -100.0% | loss |
| 159 | `KXNBAGAME-26DEC28MINDEN-DEN` | REJECT | 8/10 | 0.60 | $-0.62 | -100.0% | loss |
| 157 | `KXNBAGAME-26DEC27OKCHOU-HOU` | REJECT | 6/10 | 0.72 | $-0.73 | -100.0% | loss |

## 7. Frozen gate-config tournament (144 configs, realized settlement)

0 STABLE, 120 net-positive, 0 Bonferroni-significant (alpha=0.00034722222222222224). Top rows are winner's-curse candidates until they survive out of sample:

| # | Config | Bets | Win% | Net $ | ROI | MaxDD $ | p | Stable |
|---|---|---|---|---|---|---|---|---|
| 1 | `k5|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 2 | `k5|prov+risk|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 3 | `k6|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 4 | `k6|prov+risk|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 5 | `k7|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 6 | `k7|prov+risk|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 7 | `k8|prov+risk|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 8 | `k8|prov+risk|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 9 | `k5|market-hard|ev0.0|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |
| 10 | `k5|market-hard|ev0.03|disNone|px0.1` | 11 | 45.5% | $+11.25 | +39.6% | $7.45 | 0.578 | no |

## 8. Independent flat-stake cross-check (frozen snapshot, n=51)

Frozen snapshot (generated 2026-12-29T06:09:29Z, 297 rows) overall NBA ROI -5.2% — agrees with canonical R5 within its smaller sample. Its walk-forward verdict: `inconclusive (late half n<5)`. Top frozen groups (all small-n, all Bonferroni p=1.0 — hypotheses only):

| # | Dimension | Group | n | ROI | p (Bonf) | Flags |
|---|---|---|---|---|---|---|
| 1 | ev_per_contract | `d) >=0.05` | 14 | +66.8% | 1.0 | both_halves_positive,small_n |
| 2 | combo_rule | `gates_passed>=8 & ev>=0.05` | 12 | +66.2% | 1.0 | both_halves_positive,small_n |
| 3 | edge_vs_market | `d) >=0.10` | 10 | +41.1% | 1.0 | both_halves_positive,small_n |
| 4 | combo_rule | `gates_passed>=8 & ev>=0.00` | 14 | +38.5% | 1.0 | both_halves_positive,small_n |
| 5 | price_band | `b) 0.25-0.40` | 16 | +34.4% | 1.0 | both_halves_positive,small_n |

## 9. How to reproduce (one command, offline, read-only)

```bash
pip install -r requirements.txt
python3 -m savehumanity.roi_frontpage            # regenerate every artifact + README block
python3 -m savehumanity.roi_frontpage --check    # REPRODUCTION MATCH (exit 0) or exact drift (exit 1)
python3 -m savehumanity.roi_frontpage --explain 106   # trace one signal end to end
python3 -m savehumanity.signal_roi --verify      # canonical engine alone
python3 -m savehumanity.roi_rank__sh6cae3694 --check   # ladder engine alone
python3 -m savehumanity.roi_rank rank --check    # frozen snapshot engine alone
```

Expected: `REPRODUCTION MATCH`. Front-page fingerprint `9734527e10f4a0ce74026599089e72115a425323ac84d89f3ebf012cbfc618e7` (numbers only; DB file hashes are informational — the DB gains tick rows between runs, the fingerprints over the consumed signal rows are the pass/fail contract).
Engine fingerprints: signal_roi input `935eb82c83516a5a…`, result `21c2dc8ea498d416…`, ladder payload `373940f50e39044c…`.

Spreadsheet version (every group and every settled signal): `data/roi/roi_frontpage_latest.csv`. Machine payload: `data/roi/roi_frontpage_latest.json`.

## 10. Honest limits — what would change this ranking

- **More resolved games.** n=30 groups are the minimum for a RANKED label; ≥30 *distinct settled games* is the knee before trusting any gate config.
- **Fees** use the published taker formula; re-verify against the live demo schedule before sizing real stakes from R3/R4. (Demo only — never real money.)
- **Correlated signals:** many signals share one game; treating them as independent flatters significance. Dedup sensitivities live in `reports/ROI_ANALYSIS.md`.
- **Categories:** only NBA is scored. Weather/politics/elections/mentions rankings do not exist yet — see §5, not a zero.
- Tuning thresholds at this n is overfitting. The next step is scheduled resolution backfill (`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`, read-only) until resolved n at least doubles.

_Generated by `savehumanity/roi_frontpage.py` (roi-frontpage-v1, session sh24deb74c). It recomputes two engines live and cross-checks a third frozen one; it never writes the DB. Detail: `reports/SIGNAL_ROI_RANKING.md`, `reports/ROI_ANALYSIS.md`, `docs/ROI_IN_60_SECONDS.md`._
