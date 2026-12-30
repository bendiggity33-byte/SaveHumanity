# Non-sports category research — auto tables (cf88b81b)

- Prereg: `PREREG_cf88b81b_category_calibration` (frozen before this run; see `strategies_prereg/`)
- Generated (UTC): `2026-12-29T02:51:49Z`
- Stored DB: `data/savehumanity.db` sha256 `50cfeb7240e2d6e426c60284a8df283b91c6115cf6823e96e61389331fcc51fa`
- Settled entries: rows 21855 sha256 `bd978a0026e307a6d1d0fde32cdd48e9c0bf8441f527ae195d5631858f34a1c6`
- Settled markets: rows 93370 sha256 `d6aaf3e646ea17ab62fa3f406124dc761bf4a0c501dc2684489dc9d52d426e81`
- Settled source commit: `5e901ebb8625831a900e558d0dbb65d52ac1c914`
- Settled sampling frame: `v1_listing_capped_1M_volume_sorted (#280 branch arena/04453c81-savehumanity; source run ID NOT verified, do not cite)`
- All PnL / returns are gross of fees. Demo venue. No orders placed by this analysis.

## 1. Coverage and tradability by category (DB + settled entries)

| Category | Runner block | Markets (DB) | Tickers w/ ticks | Two-sided tick share | Tight (<=$0.10) share, sensitivity | Median spread $ | Mid jumps >= $0.10 | Moves >= $0.10 | Resolved (DB) | Settled listed (#280) | Usable entries 60m | Two-sided share 60m | Tight share 60m, sensitivity | Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Unknown | not_documented | 0 | 1 | 1.0000 | 1.0000 | 0.0400 | 0 | 0 | 0 | 48658 | 0 | 0.0000 | - | RESEARCH_ONLY |
| Crypto | not_documented | 3822 | 3723 | 0.0024 | 0.0000 | 0.9200 | 0 | 0 | 46 | 9798 | 68 | 0.2237 | 1.0000 | RESEARCH_ONLY |
| Financials | not_documented | 2792 | 99 | 1.0000 | 0.1515 | 0.9200 | 0 | 0 | 0 | 1768 | 0 | - | - | RESEARCH_ONLY |
| Climate and Weather | not_documented | 687 | 608 | 0.1267 | 0.1145 | 0.0400 | 0 | 0 | 0 | 2031 | 26 | 0.2097 | 1.0000 | RESEARCH_ONLY |
| Science and Technology | documented_runner_block | 9 | 9 | 0.0000 | 0.0000 | - | 0 | 0 | 0 | 1763 | 0 | - | - | RESEARCH_ONLY |
| Economics | not_documented | 1070 | 120 | 0.0083 | 0.0000 | 0.6700 | 0 | 0 | 0 | 136 | 8 | 1.0000 | 1.0000 | RESEARCH_ONLY |
| Commodities | not_documented | 330 | 315 | 0.0263 | 0.0263 | 0.0100 | 0 | 0 | 0 | 691 | 0 | - | - | RESEARCH_ONLY |
| Culture | documented_runner_block | 336 | 283 | 0.0000 | 0.0000 | - | 0 | 1 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Other (unclassified) | not_documented | 171 | 139 | 0.4865 | 0.0000 | 0.4000 | 0 | 1 | 454 | 0 | 0 | - | - | RESEARCH_ONLY |
| Politics | documented_runner_block | 47 | 47 | 0.1277 | 0.0000 | 0.9550 | 0 | 2 | 0 | 74 | 4 | 0.3077 | 0.5000 | RESEARCH_ONLY |
| Mentions | documented_runner_block | 29 | 23 | 0.5122 | 0.0000 | 0.8700 | 0 | 4 | 0 | 0 | 0 | - | - | RESEARCH_ONLY |
| Perps/Futures | not_documented | 17 | 15 | 0.0714 | 0.0357 | 0.2800 | 0 | 8 | 3 | 0 | 0 | - | - | RESEARCH_ONLY |
| Entertainment | unverified_conservative | 0 | 0 | - | - | - | 0 | 0 | 0 | 5 | 0 | - | - | RESEARCH_ONLY |

## 2. Pre-registered hypotheses by category

| Category | n (60m) | H-C1 Brier mid vs 0.5 | H-C2 gap / bins failing | H-C3 Brier 15/60/1440 | H-C4 two-sided share | H-C5 longshot yes-minus-mid |
|---|---:|---|---|---|---|---|
| Unknown | 0 | INSUFFICIENT_N (n=0, need 100) | INSUFFICIENT_N (n=0) | INSUFFICIENT_N (n_common=0) | EVALUATED_FALSIFIED (0.0) | INSUFFICIENT_N (n_band=0) |
| Crypto | 68 | INSUFFICIENT_N (n=68, need 100) | INSUFFICIENT_N (n=68) | INSUFFICIENT_N (n_common=5) | EVALUATED_FALSIFIED (0.2237) | INSUFFICIENT_N (n_band=10) |
| Financials | 0 | INSUFFICIENT_N (n=0, need 100) | INSUFFICIENT_N (n=0) | INSUFFICIENT_N (n_common=0) | NO_DATA (None) | INSUFFICIENT_N (n_band=0) |
| Climate and Weather | 26 | INSUFFICIENT_N (n=26, need 100) | INSUFFICIENT_N (n=26) | INSUFFICIENT_N (n_common=20) | EVALUATED_FALSIFIED (0.2097) | INSUFFICIENT_N (n_band=6) |
| Science and Technology | 0 | INSUFFICIENT_N (n=0, need 100) | INSUFFICIENT_N (n=0) | INSUFFICIENT_N (n_common=0) | NO_DATA (None) | INSUFFICIENT_N (n_band=0) |
| Economics | 8 | INSUFFICIENT_N (n=8, need 100) | INSUFFICIENT_N (n=8) | INSUFFICIENT_N (n_common=0) | EVALUATED_SUPPORTED (1.0) | INSUFFICIENT_N (n_band=2) |
| Commodities | 0 | INSUFFICIENT_N (n=0, need 100) | INSUFFICIENT_N (n=0) | INSUFFICIENT_N (n_common=0) | NO_DATA (None) | INSUFFICIENT_N (n_band=0) |
| Culture | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Other (unclassified) | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Politics | 4 | INSUFFICIENT_N (n=4, need 100) | INSUFFICIENT_N (n=4) | INSUFFICIENT_N (n_common=0) | EVALUATED_SUPPORTED (0.3077) | INSUFFICIENT_N (n_band=1) |
| Mentions | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Perps/Futures | 0 | NO_DATA | NO_DATA | NO_DATA | NO_DATA | NO_DATA |
| Entertainment | 0 | INSUFFICIENT_N (n=0, need 100) | INSUFFICIENT_N (n=0) | INSUFFICIENT_N (n_common=0) | NO_DATA (None) | INSUFFICIENT_N (n_band=0) |

## 3. Eligibility (prereg rule)

| Category | Status | Reasons |
|---|---|---|
| Unknown | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=0.0<0.25 |
| Crypto | RESEARCH_ONLY | n_ok_60m=68<100; two_sided_share=0.2237<0.25 |
| Financials | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Climate and Weather | RESEARCH_ONLY | n_ok_60m=26<100; two_sided_share=0.2097<0.25 |
| Science and Technology | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=0<100; two_sided_share=None<0.25 |
| Economics | RESEARCH_ONLY | n_ok_60m=8<100 |
| Commodities | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Culture | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=0<100; two_sided_share=None<0.25 |
| Other (unclassified) | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Politics | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=4<100 |
| Mentions | RESEARCH_ONLY | runner_block=documented_runner_block; n_ok_60m=0<100; two_sided_share=None<0.25 |
| Perps/Futures | RESEARCH_ONLY | n_ok_60m=0<100; two_sided_share=None<0.25 |
| Entertainment | RESEARCH_ONLY | runner_block=unverified_conservative; n_ok_60m=0<100; two_sided_share=None<0.25 |

## 4. News-link status of >= $0.10 moves (DB)

| Category | Moves >= $0.10 | News status counts |
|---|---:|---|
| Culture | 1 | {"NO_NEWS_FOUND": 1} |
| Other (unclassified) | 1 | {"NO_NEWS_FOUND": 1} |
| Politics | 2 | {"NO_NEWS_FOUND": 2} |
| Mentions | 4 | {"NO_NEWS_FOUND": 4} |
| Perps/Futures | 8 | {"NO_NEWS_FOUND": 8} |

Generated by `python -m savehumanity.category_research__cf88b81b`. Narrative and lessons are in `reports/CATEGORY_RESEARCH_ANALYSIS__cf88b81b.md`.
