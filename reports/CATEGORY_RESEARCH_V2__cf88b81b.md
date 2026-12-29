# Non-sports category research — auto tables (cf88b81b)

- Prereg: `PREREG_cf88b81b_category_calibration_v2_series_frame` (frozen before this run; see `strategies_prereg/`)
- Generated (UTC): `2026-12-29T02:59:22Z`
- Stored DB: `data/savehumanity.db` sha256 `50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa`
- Settled entries: rows 2400 sha256 `3d8c4717ea24d2531c338f63fb201d9fb046523e6ddd73d87f58e1f667683455`
- Settled markets: rows 14822 sha256 `b1af647759ca846d5cb74a556448a66671fafb6a35e78961b7fb80233771c118`
- Settled source commit: `d81d96ab7210d401a5c5aad9a783f31eab27f3a0@actions-run-52436416725`
- Settled sampling frame: `v2_series_frame`
- All PnL / returns are gross of fees. Demo venue. No orders placed by this analysis.

## 1. Coverage and tradability by category (DB + settled entries)

| Category | Runner block | Markets (DB) | Tickers w/ ticks | Two-sided tick share | Tight (<=$0.10) share, sensitivity | Median spread $ | Mid jumps >= $0.10 | Moves >= $0.10 | Resolved (DB) | Settled listed (frame) | Usable entries 60m | Two-sided share 60m | Tight share 60m, sensitivity | Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Entertainment | unverified_conservative | 0 | 0 | - | - | - | 0 | 0 | 0 | 8931 | 154 | 0.3484 | 0.8766 | RESEARCH_ONLY |
| Crypto | not_documented | 3822 | 3723 | 0.0024 | 0.0000 | 0.9200 | 0 | 0 | 46 | 0 | 0 | - | - | RESEARCH_ONLY |
| Financials | not_documented | 2792 | 99 | 1.0000 | 0.1515 | 0.9200 | 0 | 0 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Science and Technology | documented_runner_block | 9 | 9 | 0.0000 | 0.0000 | - | 0 | 0 | 0 | 2564 | 11 | 0.2895 | 0.9091 | RESEARCH_ONLY |
| Mentions | documented_runner_block | 29 | 23 | 0.5122 | 0.0000 | 0.8700 | 0 | 4 | 0 | 1960 | 101 | 0.7063 | 0.8317 | RESEARCH_ONLY |
| Economics | not_documented | 1070 | 120 | 0.0083 | 0.0000 | 0.6700 | 0 | 0 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Elections | documented_runner_block | 0 | 0 | - | - | - | 0 | 0 | 0 | 726 | 11 | 0.4074 | 1.0000 | RESEARCH_ONLY |
| Climate and Weather | not_documented | 687 | 608 | 0.1267 | 0.1145 | 0.0400 | 0 | 0 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Politics | documented_runner_block | 47 | 47 | 0.1277 | 0.0000 | 0.9550 | 0 | 2 | 0 | 539 | 35 | 0.3763 | 0.9143 | RESEARCH_ONLY |
| Culture | documented_runner_block | 336 | 283 | 0.0000 | 0.0000 | - | 0 | 1 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Commodities | not_documented | 330 | 315 | 0.0263 | 0.0263 | 0.0100 | 0 | 0 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Other (unclassified) | not_documented | 171 | 139 | 0.4865 | 0.0000 | 0.4000 | 0 | 1 | 454 | 0 | 0 | - | - | RESEARCH_ONLY |
| Companies | not_documented | 0 | 0 | - | - | - | 0 | 0 | 0 | 102 | 29 | 0.5577 | 0.9655 | RESEARCH_ONLY |
| Perps/Futures | not_documented | 17 | 15 | 0.0714 | 0.0357 | 0.2800 | 0 | 8 | 3 | 0 | 0 | - | - | RESEARCH_ONLY |
| Unknown | not_documented | 0 | 1 | 1.0000 | 1.0000 | 0.0400 | 0 | 0 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |

## 2. Pre-registered hypotheses by category

| Category | n (60m) | H-C1 Brier mid vs 0.5 | H-C2 gap / bins failing | H-C3 Brier 15/60/1440 | H-C4 two-sided share | H-C5 longshot yes-minus-mid |
|---|---:|---|---|---|---|---|
| Entertainment | 154 | EVALUATED_FALSIFIED (diff 0.08086, CI [0.01675, 0.14518]) | EVALUATED_FALSIFIED (gap 0.0525, failing 3) | EVALUATED_FALSIFIED {15: 0.3398, 60: 0.33979, 1440: 0.35001} | EVALUATED_SUPPORTED (0.3484) | EVALUATED_FALSIFIED (n_band 44, 0.4075 CI [0.2535, 0.5624]) |
| Crypto | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Financials | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Science and Technology | 11 | INSUFFICIENT_N (n=11, need 100) | INSUFFICIENT_N (n=11) | INSUFFICIENT_N (n_common=9) | EVALUATED_SUPPORTED (0.2895) | INSUFFICIENT_N (n_band=2) |
| Mentions | 101 | EVALUATED_SUPPORTED (diff -0.16034, CI [-0.18369, -0.13356]) | EVALUATED_FALSIFIED (gap 0.1129, failing 2) | INSUFFICIENT_N (n_common=1) | EVALUATED_SUPPORTED (0.7063) | EVALUATED_SUPPORTED (n_band 38, -0.0662 CI [-0.0984, -0.013]) |
| Economics | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Elections | 11 | INSUFFICIENT_N (n=11, need 100) | INSUFFICIENT_N (n=11) | INSUFFICIENT_N (n_common=9) | EVALUATED_SUPPORTED (0.4074) | INSUFFICIENT_N (n_band=1) |
| Climate and Weather | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Politics | 35 | INSUFFICIENT_N (n=35, need 100) | INSUFFICIENT_N (n=35) | INSUFFICIENT_N (n_common=29) | EVALUATED_SUPPORTED (0.3763) | INSUFFICIENT_N (n_band=7) |
| Culture | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Commodities | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Other (unclassified) | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Companies | 29 | INSUFFICIENT_N (n=29, need 100) | INSUFFICIENT_N (n=29) | INSUFFICIENT_N (n_common=29) | EVALUATED_SUPPORTED (0.5577) | INSUFFICIENT_N (n_band=14) |
| Perps/Futures | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Unknown | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |

## 3. Eligibility (prereg rule)

| Category | Status | Reasons |
|---|---|---|
| Entertainment | RESEARCH_ONLY | runner_block=unverified_conservative |
| Crypto | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Financials | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Science and Technology | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=11<100 |
| Mentions | RESEARCH_ONLY | runner_block=documented_runner_block |
| Economics | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Elections | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=11<100 |
| Climate and Weather | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Politics | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=35<100 |
| Culture | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=0<100; two_sided_share=None<0.25 |
| Commodities | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Other (unclassified) | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Companies | RESEARCH_ONLY | n_ok_60m=29<100 |
| Perps/Futures | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Unknown | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |

## 4. Non-binding diagnostics (do NOT change any frozen verdict above)

| Category | n 60m | Clusters (events) | Largest cluster share | Zero-volume entry share | H-C1 diff Brier, cluster bootstrap | H-C5 band n / clusters | H-C5 yes-minus-mid, cluster bootstrap | H-C5 band, traded-volume only |
|---|---:|---:|---:|---:|---|---|---|---|
| Entertainment | 154 | 41 | 0.0779 | 0.2792 | [0.08086, -0.01506, 0.16799] | 44/23 | [0.4075, 0.1929, 0.5945] | [0.4271, 0.181, 0.6454] |
| Science and Technology | 11 | 6 | 0.3636 | 0.5455 | [-0.14914, -0.24586, 0.10014] | 2/1 | [-0.0725, -0.0725, -0.0725] | [None, None, None] |
| Mentions | 101 | 10 | 0.2178 | 0.5050 | [-0.16034, -0.19948, -0.10933] | 38/9 | [-0.0662, -0.0939, 0.035] | [-0.0878, -0.1, -0.0833] |
| Elections | 11 | 7 | 0.1818 | 0.4545 | [-0.17664, -0.24924, -0.03294] | 1/1 | [-0.045, -0.045, -0.045] | [None, None, None] |
| Politics | 35 | 13 | 0.2286 | 0.7429 | [-0.17297, -0.23484, -0.14217] | 7/7 | [-0.0986, -0.12, -0.0729] | [None, None, None] |
| Companies | 29 | 2 | 0.9655 | 0.9655 | [-0.18567, -0.21263, 0.56903] | 14/2 | [-0.0421, -0.115, 0.905] | [0.905, 0.905, 0.905] |

## 5. News-link status of >= $0.10 moves (DB)

| Category | Moves >= $0.10 | News status counts |
|---|---:|---|
| Mentions | 4 | {"NO_NEWS_FOUND": 4} |
| Politics | 2 | {"NO_NEWS_FOUND": 2} |
| Culture | 1 | {"NO_NEWS_FOUND": 1} |
| Other (unclassified) | 1 | {"NO_NEWS_FOUND": 1} |
| Perps/Futures | 8 | {"NO_NEWS_FOUND": 8} |

Generated by `python -m savehumanity.category_research__cf88b81b`. Narrative and lessons are in `reports/CATEGORY_RESEARCH_ANALYSIS__cf88b81b.md`.
