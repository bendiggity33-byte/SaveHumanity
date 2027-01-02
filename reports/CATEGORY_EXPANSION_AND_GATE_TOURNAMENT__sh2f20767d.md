# Category expansion & gate tournament — session arena/2f20767d (2026-12-29)

Frozen spec: `strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json` sha256=`11ebbfd3e1ed0ab7…` sidecar_ok=True. DEMO research only; no orders were placed by this sweep.

> **Evidence tiers are never blended.** REAL = canonical DB. SYNTHETIC_STUDY = seeded simulation whose DGP deliberately differs from the fitted models; it validates mechanics only and **cannot promote any configuration**. Cells below n=30 are INSUFFICIENT_DATA.

## 1. REAL tier — stored-universe coverage by category

| Category | Markets | Series | Live books now | Ticks | Resolutions | Res. with ticks |
|---|---:|---:|---:|---:|---:|---:|
| Baseball | 277 | 6 | 0 | 70 | 0 | 0 |
| Boxing | 12 | 2 | 0 | 0 | 0 | 0 |
| Commodities | 2693 | 72 | 215 | 2604 | 0 | 0 |
| Cricket | 120 | 4 | 2 | 60 | 0 | 0 |
| Crypto | 13633 | 54 | 4 | 3759 | 137 | 0 |
| Culture | 444 | 5 | 0 | 284 | 0 | 0 |
| Economics | 16232 | 68 | 55 | 750 | 868 | 1 |
| Elections/Politics | 5 | 2 | 0 | 0 | 0 | 0 |
| Esports | 8288 | 10 | 255 | 5304 | 89 | 0 |
| Finance | 8813 | 9 | 475 | 5746 | 0 | 0 |
| Intl Basketball | 2756 | 43 | 57 | 1633 | 0 | 0 |
| Intl Hockey | 190 | 5 | 0 | 52 | 0 | 0 |
| Mentions | 82 | 3 | 12 | 98 | 0 | 0 |
| Multivariate (MVE) | 1959 | 3 | 0 | 1959 | 0 | 0 |
| NBA | 50812 | 53 | 3553 | 44816 | 681 | 91 |
| NCAA Football | 3190 | 32 | 47 | 1322 | 565 | 14 |
| NCAA Men's Basketball | 12396 | 12 | 483 | 3814 | 622 | 48 |
| NCAA Women's Basketball | 7569 | 8 | 56 | 395 | 634 | 48 |
| NFL | 24430 | 89 | 618 | 12082 | 635 | 30 |
| NHL | 8061 | 20 | 63 | 896 | 35 | 0 |
| Other | 20007 | 558 | 420 | 3239 | 494 | 6 |
| Perps/Futures | 90 | 1 | 5 | 31 | 9 | 0 |
| Politics | 129 | 11 | 13 | 125 | 0 | 0 |
| Rugby | 8 | 1 | 0 | 0 | 0 | 0 |
| Soccer | 6851 | 173 | 135 | 2062 | 0 | 0 |
| Tech/Science | 45 | 1 | 0 | 9 | 0 | 0 |
| Tennis | 666 | 6 | 74 | 864 | 0 | 0 |
| Weather | 2453 | 148 | 261 | 2490 | 40 | 0 |

## 2. REAL tier — market-price calibration (resolved + ticked)

| Category | n | Market Brier | Market log-loss | Buy-YES@last-tick EV/contract* | Status |
|---|---:|---:|---:|---:|---|
| Economics | 1 | 0.2862 | 0.7657 | 0.5350 | INSUFFICIENT_DATA |
| NBA | 91 | 0.1378 | 0.4474 | -0.0140 | RANKED |
| NCAA Football | 13 | 0.1831 | 0.5547 | 0.0185 | INSUFFICIENT_DATA |
| NCAA Men's Basketball | 4 | 0.0002 | 0.0151 | 0.0000 | INSUFFICIENT_DATA |
| NCAA Women's Basketball | 1 | 0.2116 | 0.6162 | 0.4600 | INSUFFICIENT_DATA |
| NFL | 30 | 0.1526 | 0.4623 | 0.0303 | RANKED |
| Other | 6 | 0.2500 | 0.6931 | 0.0000 | INSUFFICIENT_DATA |

\*Counterfactual at the last usable live-book tick before close. This is a market-efficiency baseline, **not** a strategy result.

**Near-close caveat:** stored ticks are sparse (94464 ticks over 33563 tickers — most tickers have a single recorded tick), so the last usable tick is often minutes-to-seconds before settlement when prices have already converged to the outcome. Near-zero Brier on tiny late-tick samples (e.g. NCAA Men's n=4) measures that convergence, not tradable edge. Horizon-controlled entry studies require the denser tick collection the */15 collector now provides.

## 3. REAL tier — category model evaluation status

- **Weather** — `INSUFFICIENT_DATA` (stored resolutions=40, with ticks=0). stored forecasts exist only as seed-synthetic revisions; live refresh defect fixed this session (open-market ordering). Model ROI needs >=30 resolved contracts with stored forecasts.
- **Culture** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). no stored resolutions; trailing view/stream history not yet collected live.
- **Elections/Politics** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). no stored markets reached the DB before this session (discovery collector added); polling inputs not yet collected.
- **Politics** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). count/approval inputs (trailing counts, poll averages) are not yet collected live; zero stored resolutions.
- **Mentions** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). count-model inputs (trailing post counts) are not yet collected live; zero stored resolutions for the category.
- **Crypto** — `INSUFFICIENT_DATA` (stored resolutions=137, with ticks=0). no stored model signals; GBM inputs (spot history) not persisted at signal time. Market calibration only.
- **Economics** — `INSUFFICIENT_DATA` (stored resolutions=868, with ticks=1). no stored model signals; release-calendar inputs not persisted. Market calibration only.
- **Finance** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). no stored model signals; index spot history not persisted at signal time. Market calibration only.
- **Commodities** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). no stored model signals; spot history not persisted. Market calibration only.
- **Tech/Science** — `INSUFFICIENT_DATA` (stored resolutions=0, with ticks=0). single stored series; no resolved sample.
- **NBA** — `SEE_SPORTS_PIPELINE` (stored resolutions=681, with ticks=91). Sports models/signals live in the canonical pipeline (settlement replay: reports/SETTLEMENT_REPLAY__sh5b82e809.md); this sweep does not duplicate that frozen evaluation.
- **NCAA Football** — `SEE_SPORTS_PIPELINE` (stored resolutions=565, with ticks=14). Sports models/signals live in the canonical pipeline (settlement replay: reports/SETTLEMENT_REPLAY__sh5b82e809.md); this sweep does not duplicate that frozen evaluation.
- **NCAA Men's Basketball** — `SEE_SPORTS_PIPELINE` (stored resolutions=622, with ticks=48). Sports models/signals live in the canonical pipeline (settlement replay: reports/SETTLEMENT_REPLAY__sh5b82e809.md); this sweep does not duplicate that frozen evaluation.
- **NCAA Women's Basketball** — `SEE_SPORTS_PIPELINE` (stored resolutions=634, with ticks=48). Sports models/signals live in the canonical pipeline (settlement replay: reports/SETTLEMENT_REPLAY__sh5b82e809.md); this sweep does not duplicate that frozen evaluation.
- **NFL** — `SEE_SPORTS_PIPELINE` (stored resolutions=635, with ticks=30). Sports models/signals live in the canonical pipeline (settlement replay: reports/SETTLEMENT_REPLAY__sh5b82e809.md); this sweep does not duplicate that frozen evaluation.

## 4. SYNTHETIC_STUDY tier — how to read it

DGP ≠ model by construction: weather true σ = 1.3× model table; GBM true drift +5%/yr and vol = 1.15× default; counts drawn Gamma–Poisson (NB) while history comes from a wobbled rate; elections add per-market systematic poll error; culture true trend unshrunk while the model shrinks slope by 0.5. Market quotes = true prob + N(0, 0.04) noise with 1–6¢ spreads. Seed `20261229`, n=400 per category. Staking = canonical 1-unit tiers; fees = canonical 0.07·C·P·(1−P) approximation.

### Best synthetic config per category (any hard set) — INSUFFICIENT for promotion, by design

| Category | Best config | n trades | Win% | ROI% | t-stat | Max DD $ | Brier (all cand.) |
|---|---|---:|---:|---:|---:|---:|---:|
| Weather | k=9, STANDARD | 141 | 62.4 | 0.11 | 0.01 | 31.14 | 0.1779 |
| Culture | k=1, STANDARD | 271 | 72.7 | 2.69 | 0.31 | 47.65 | 0.1367 |
| Elections/Politics | k=1, STANDARD | 301 | 90.7 | -5.40 | -2.51 | 50.81 | 0.0599 |
| Politics | k=10, STRICT | 138 | 55.8 | 19.09 | 1.57 | 20.34 | 0.2135 |
| Mentions | k=1, STRICT | 82 | 57.3 | 2.54 | 0.14 | 34.17 | 0.2587 |
| Crypto | k=9, STRICT | 39 | 76.9 | 12.62 | 1.01 | 15.26 | 0.2122 |
| Economics | k=1, STRICT | 66 | 83.3 | -1.10 | -0.16 | 16.08 | 0.0786 |
| Finance | k=1, STRICT | 78 | 84.6 | 8.84 | 1.24 | 25.88 | 0.1127 |
| Commodities | k=9, STANDARD | 115 | 76.5 | 7.41 | 1.04 | 16.92 | 0.1331 |
| Tech/Science | k=10, STRICT | 82 | 59.8 | 34.12 | 1.66 | 25.11 | 0.2566 |

### ROI by gate count k (STANDARD hard set), synthetic tier

| k | Weather | Culture | Elections/Politics | Politics | Mentions | Crypto | Economics | Finance | Commodities | Tech/Science |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | -1.0 | 2.7 | -5.4 | 10.5 | -0.2 | -2.2 | -1.6 | 4.0 | 4.2 | 27.5 |
| 2 | -1.0 | 2.7 | -5.4 | 10.5 | -0.2 | -2.2 | -1.6 | 4.0 | 4.2 | 27.5 |
| 3 | -1.0 | 2.7 | -5.4 | 10.5 | -0.2 | -2.2 | -1.6 | 4.0 | 4.2 | 27.5 |
| 4 | -1.0 | 2.7 | -5.4 | 10.5 | -0.2 | -2.2 | -1.6 | 4.0 | 4.2 | 27.5 |
| 5 | -1.0 | 2.7 | -5.4 | 10.5 | -0.2 | -2.2 | -1.6 | 4.0 | 4.2 | 27.5 |
| 6 | -1.0 | 2.7 | -5.4 | 10.5 | -0.2 | -2.2 | -1.6 | 4.0 | 4.2 | 27.5 |
| 7 | -1.0 | 2.7 | -5.6 | 10.5 | -0.2 | 0.4 | -1.6 | 6.1 | 4.2 | 27.5 |
| 8 | -1.1 | 2.7 | -13.6 | 10.4 | 2.2 | -2.9 | -2.2 | 4.9 | 4.7 | 28.4 |
| 9 | 0.1 | -0.7 | -17.0 | 11.3 | -1.0 | 11.7 | -3.6 | 7.9 | 7.4 | 25.0 |
| 10 | -16.3 | -3.8 | — | 19.1 | -7.5 | 2.7 | -4.6 | 14.1 | 4.2 | 34.1 |

## 5. Lessons & next steps

- The binding constraint is **data**, not models: non-sports categories had categories in `config.py` but no collector coverage (Elections: 0 stored markets vs 19,959 live), no tick history on resolved contracts, and no persisted model inputs. Discovery ingest + resolution sweeps landed this session; ROI claims must wait for live signal emission (category pipeline) ≥30 settled/category.
- Geo-blocked categories (Elections/Politics/Culture/Tech/Mentions/Sports on the documented DEMO account) remain research-only in gates (`actionable=False`); owner decision on account region is still open (LIMITATIONS L18).
- Weather live-refresh ordering defect fixed (closed contracts were selected first, so zero live events were ever created); verify event creation on the next Actions live cycle.
- **Winner's curse (397-cell synthetic grid):** the best synthetic config per category has max |t| = 2.51 across 10 categories, and 36 of 400 cells reach |t|≥2 unadjusted — close to the ~5% false-positive count expected under a global null (Bonferroni across 400 cells needs |t|≳3.8). The positive synthetic ROIs above are therefore **not evidence of edge**; they are the expected maxima of noise. Elections/Politics is the honest negative: 91% win rate yet −5.4% ROI (cheap-side wins, expensive losses after fees) with t=−2.5 — the poll model's shrinkage plus frozen systematic-error scale misprices under the DGP, exactly the failure mode the REAL tier must measure before any live category signal is trusted.
- **Gate count k is not the active ingredient in the synthetic tier:** the ROI-by-k curve is flat for k=1..6 in most categories (corr(k, ROI)≈0.01 pooled) because freshness/agreement gates rarely bind on synthetic draws, while EDGE_EV (STRICT) is the only hard set that changes selection at all (STANDARD ≡ PROV_ONLY ≡ NONE_DIAGNOSTIC here because synthetic candidates always supply provenance and within-cap daily risk). On REAL data the binding gates will be liquidity and provenance — the k-curve must be re-measured there, not imported from this study.
- **Pooled brier↔ROI correlation is confounded:** across all 400 cells, model Brier correlates positively with ROI (r≈+0.54) only because diffuse-probability categories (counts) have both high Brier and more quote-noise mispricing to harvest in the DGP. Within-category it does not imply that worse-calibrated models trade better.

_Machine-readable payload: `data/category_sweep__sh2f20767d.json`._
