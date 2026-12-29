# ROI at a glance — the simple, reproducible front page

_Session `arena/7e6ad29c-savehumanity`, 2026-12-29. Every table on this page is
recomputed from committed files by the commands in §8 — nothing is copied by
hand. **Kalshi DEMO only; real money is hard-disabled.** Fees: tables A–G use
the published Kalshi taker schedule (`ceil(0.07·p·(1−p))`) or are labeled
ASSUMED where the parallel tool uses a flat 7% instead. All numbers are
§-linked to their full reports._

**The one honest sentence:** across every method we use, the resolved sample
(63 signals / 16 games) is indistinguishable from break-even — **nothing on
this page is a statistically significant edge yet.** The model *did* beat the
price on calibration (Brier 0.2069 vs 0.2121), but after fees the book is
−$1.65 on $32.65 staked (−5.1%). The value of this page is that you can verify
that sentence yourself in under a minute.

---

## 1. The book at a glance (one row per method — do not blend them)

| # | Method (rule) | n | Net P&L | Staked | ROI | Verdict | Source |
|---|---|---:|---:|---:|---:|---|---|
| R5 | One contract per signal, held to verified settlement, net of published taker fee | 63 settled | −$1.65 | $32.65 | **−5.1%** | RANKED, not significant (p=0.654) | `reports/SIGNAL_ROI_RANKING.md` §2 |
| R5 | Same rule, frozen flat-stake snapshot | 51 settled | — | $25.55 | **−5.2%** | 0 of 23 groups Bonferroni-significant | `reports/ROI_RANKING.md` |
| R3 | Stored-BET signals replayed with the 1-unit confidence staking ladder | 12 bets | +$8.57 | $30.91 | **+27.7%** | Provisional (n=12; p≈0.83 in frozen v2 replay) | `reports/ROI_ANALYSIS.md` §2 |
| R4 | All settled signals replayed with the staking ladder | 24 bets | +$7.34 | $61.73 | **+11.9%** | Diagnostic, not a strategy | `reports/ROI_ANALYSIS.md` §2 |
| R1 | Actual closed Kalshi-demo trades with recorded PnL | 5 trades | +$5.95 | $14.71 | **+40.5%** | Realized, but n=5 — ranks nothing | `reports/ROI_ANALYSIS.md` §2 |
| R6 | Model-implied (frozen probabilities × EV; no outcomes) | 144 configs | — | — | grid: 120/144 net-positive | **Hypothesis ranking only — not profit** | `reports/ROI_ANALYSIS.md` §0 |

Universe: **351 stored signals → 63 resolved · 160 pending · 128 synthetic
fixtures excluded · 0 lookahead · 0 bad data.** Pending signals are a queue,
never scored as zero. (The flat-stake snapshot in `reports/ROI_RANKING.md` was
exported earlier the same day — 2026-12-29T06:09Z — from 297 stored signals →
51 settled / 126 pending / 120 seed-excluded; same resolution rules.)

## 2. Did the model beat the price? (yes, barely — and it didn't pay)

| n | Model prob | Market prob | Realized | Edge vs market | Brier model | Brier market | Log-loss model | Log-loss market | Beat market? |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 63 | 49.0% | 48.1% | 49.2% | +1.1 pts | 0.2069 | 0.2121 | 0.6041 | 0.6089 | **YES** |

## 3. Strategies ranked by ROI (one-contract rule)

| Rank | Strategy | Signals | W/L | Win rate | 95% CI | Net P&L | ROI | Verdict |
|---:|---|---:|---|---:|---|---:|---:|---|
| 1 | `SH-STRAT-005-market-slate-neutral-fullgame-v1` | 59 | 29/30 | 49.1% | [37–62%] | −$1.58 | −5.1% | RANKED (not significant) |
| 2 | `SH-STRAT-005-market-slate-neutral-fullgame-v2` | 4 | 2/2 | 50.0% | [15–85%] | −$0.08 | −3.7% | NO EVIDENCE |

Ladder-weighted demo book (all trade types): 10 trades, 2 settled, −12.2% ROI —
every strategy PROVISIONAL (`reports/STRATEGY_LEADERBOARD.md`).

## 4. Performance by validation-gate count

| Gates passed | n | Win rate | ROI | Verdict |
|---|---:|---:|---:|---|
| 6/10 | 10 | 70.0% | **+6.9%** | DIRECTIONAL (small n) |
| 9/10 | 8 | 50.0% | **+71.2%** | NO EVIDENCE |
| 8/10 | 16 | 37.5% | −10.7% | DIRECTIONAL (small n) |
| 7/10 | 28 | 50.0% | −15.8% | DIRECTIONAL (small n) |
| 10/10 | 1 | 0.0% | −100.0% | NO EVIDENCE |

Frozen flat-stake snapshot agrees on shape: gates≥8 → +26.7% ROI (n=19,
both-halves-positive); exact 8/10 → +21.1% (n=12); 9/10 → +75.0% (n=6);
7/10 → −29.5% (n=22); 10/10 → −104.1% (n=1). **Gates are the hypothesis under
test, not a proven ranking.**

## 5. Did the BET/REJECT filter add value?

| Decision | n | Win rate | Net P&L | Staked | ROI | Verdict |
|---|---:|---:|---:|---:|---:|---|
| BET (acted on) | 12 | 41.7% | +$1.27 | $3.73 | **+34.1%** | DIRECTIONAL (small n) |
| REJECT (declined) | 51 | 51.0% | −$2.92 | $28.93 | −10.1% | RANKED (not significant) |

Welch t=0.47, p=0.646 — a difference to test out-of-sample, not a proven edge.

## 6. Where the edge lives: ROI by entry price

| Entry price band | n | Win rate | ROI | Verdict |
|---|---:|---:|---:|---|
| <$0.10 (longshot) | 1 | 0.0% | −100.0% | NO EVIDENCE |
| $0.10–0.30 | 10 | 10.0% | −63.6% | DIRECTIONAL (small n) |
| $0.30–0.50 | 21 | 42.9% | **+5.2%** | DIRECTIONAL (small n) |
| $0.50–0.70 | 19 | 63.2% | −1.0% | DIRECTIONAL (small n) |
| $0.70–0.90 | 12 | 75.0% | −2.2% | DIRECTIONAL (small n) |

## 7. Best individual signals by ROI (one-contract rule)

_Cheap winners always top this table — read §1 alongside it. Ladder-weighted
ranking of the system's own BET picks is in `reports/ROI_ANALYSIS.md` §3a._

| Signal | Ticker | Gates | Entry | Outcome | Net P&L | ROI |
|---:|---|---:|---:|---|---:|---:|
| #106 | `KXNBAGAME-26DEC27OKCHOU-OKC` | 8 | $0.29 | WIN | +$0.70 | +228.4% |
| #153 | `KXNBAGAME-26DEC27CHAMIA-CHA` | 8 | $0.30 | WIN | +$0.69 | +217.8% |
| #156 | `KXNBAGAME-26DEC27OKCHOU-OKC` | 7 | $0.30 | WIN | +$0.69 | +217.8% |
| #103 | `KXNBAGAME-26DEC27CHAMIA-CHA` | 9 | $0.35 | WIN | +$0.63 | +173.2% |
| #138 | `KXNBAGAME-26DEC26CHAATL-CHA` | 8 | $0.35 | WIN | +$0.63 | +173.2% |
| #202 | `KXNBAGAME-26DEC28MINDEN-MIN` | 9 | $0.35 | WIN | +$0.63 | +173.2% |
| #88 | `KXNBAGAME-26DEC26CHAATL-CHA` | 9 | $0.37 | WIN | +$0.61 | +158.8% |
| #82 | `KXNBAGAME-26DEC25OKCMIN-OKC` | 9 | $0.39 | WIN | +$0.59 | +145.9% |
| #158 | `KXNBAGAME-26DEC28MINDEN-MIN` | 7 | $0.44 | WIN | +$0.54 | +118.7% |
| #108 | `KXNBAGAME-26DEC28MINDEN-MIN` | 7 | $0.47 | WIN | +$0.51 | +105.1% |

## 7b. Which gates discriminate? (ROI passed − ROI failed)

| Gate | Passed n | ROI passed | Failed n | ROI failed | Edge | Sample says |
|---|---:|---:|---:|---:|---:|---|
| `risk_limits` | 12 | +34.1% | 51 | −10.1% | **+44.2 pts** | helpful |
| `edge_ev` | 21 | +22.4% | 42 | −11.9% | **+34.3 pts** | helpful |
| `edge_vs_market` | 51 | −12.6% | 12 | +26.2% | **−38.8 pts** | counter-productive (redesign candidate) |
| `liquidity` | 43 | −5.1% | 20 | −5.0% | −0.1 pts | indistinguishable |
| `agreement` | 28 | −5.4% | 35 | −4.8% | −0.6 pts | indistinguishable |
| `sample_mc` | 59 | −5.1% | 4 | −3.7% | −1.4 pts | indistinguishable |
| `concentration` `event_integrity` `freshness` `provenance` | 63 | −5.1% | 0 | — | — | never failed on resolved signals (untested) |

## 8. Reproduce it yourself (copy-paste, no keys, no network)

| Command | What it proves | Expected |
|---|---|---|
| `python3 -m savehumanity.signal_roi --verify` | §1–§7 numbers recomputed from the committed DB match the published fingerprints | `REPRODUCTION MATCH` (exit 0) |
| `python3 -m savehumanity.signal_roi --explain 106` | Any single row's arithmetic, gates and resolver evidence, end to end | Human-readable trace |
| `python -m savehumanity.roi_rank rank --check` | Frozen flat-stake ranking re-derived from `data/roi_dataset/signals_snapshot.csv` matches its manifest | `check OK` |
| `python3 -m savehumanity.roi_rank__sh6cae3694 --check` | Ladder-replay report `reports/ROI_ANALYSIS.md` recomputed from the committed DBs matches the committed payload fingerprint | `REPRODUCE OK` |
| `python -m pytest tests/test_roi_rank.py tests/test_roi_rank__sh6cae3694.py -q` | Arithmetic, universe rules, determinism, verify-fails-on-change (66 tests) | all passed |

Fingerprints (2026-12-29): signal_roi result `21c2dc8e…` · ladder payload
`79fa3cdd…` (numbers-only; input-file SHA-256 is informational — the canonical
DB gains ticks every collect commit, which previously broke `--check` without
any number changing) · flat-stake manifest in `data/roi_dataset/ranking_manifest.json`.
CI gates: `.github/workflows/roi-ranking-check.yml`,
`.github/workflows/roi-reproduce__sh6cae3694.yml`,
`.github/workflows/h2f9a7c3d15__roi_ranking.yml` (scheduled backfill → regenerate → verify).

## 9. Read the full reports

| Report | What it is |
|---|---|
| `reports/ROI_BOTTOM_LINE.md` | The same answer in ~20 lines |
| `reports/SIGNAL_ROI_RANKING.md` | One-contract ranking, every table, exclusions, pending queue |
| `reports/ROI_ANALYSIS.md` | Ladder-stake replay, R1–R6 taxonomy, 144-config grid, per-signal CSV pointer |
| `reports/ROI_RANKING.md` | Frozen snapshot flat-stake ranking with walk-forward check |
| `reports/STRATEGY_LEADERBOARD.md` | Ladder-weighted demo book (recorded trades) |
| `docs/ROI_IN_60_SECONDS.md` | Method, worked fee arithmetic, known limits |
| `data/roi/signal_roi_latest.csv` | Every resolved signal as a spreadsheet row |

## 10. What would change this page

Nothing is promotable at n=63 / 16 games. The honest next steps, in order:

1. **Grow the resolved sample** — 160 signals are pending; the scheduled
   read-only backfill (`scripts/h9b7e2d5c481__backfill_signal_resolutions.py`)
   ingests settlement evidence for exactly the signalled tickers. Do not tune
   thresholds until resolved n roughly doubles — tuning at this n is overfitting.
2. **Redesign `edge_vs_market`** — it is the only gate with a large negative
   ROI edge (−38.8 pts). It is a candidate for replacement, not deletion, until
   the sample grows.
3. **Verify the fee assumption** — the ladder/flat-stake tools carry ASSUMED
   7%; replace with the published schedule once confirmed against demo fills.
4. Only then: out-of-sample gate tournament on fresh frozen signals, ranked by
   ROI with Bonferroni correction — the machinery already exists
   (`savehumanity/roi_rank.py`, `savehumanity/gate_tournament.py`).

_If this page and a full report ever disagree, the report's fingerprint wins —
file it in `LIMITATIONS_AND_FLAGGED_REVIEW.md`._
