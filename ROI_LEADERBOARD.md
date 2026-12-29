# ROI LEADERBOARD — Kalshi DEMO paper research

> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** ROI below is historical paper PnL / settled paper cost, not realized exchange ROI, live-demo ROI, or a recommendation to trade. NO-side entries use the labelled implied-NO complement assumption; fees are approximate. Small samples are provisional. Rows overlap across scopes, models, and categories—never sum them.

Evidence timestamp: `2026-12-29T02:59:31.961810Z` · basis: `latest source evidence timestamp` · schema `roi.leaderboard.v1` · ranking: holdout ROI descending, then settled n.

## Run provenance

| Dataset | Run | Markets | Development | Holdout | Resolution SHA-256 |
|---|---|---|---|---|---|
| category4_expanded | ec038bc622af0c43 | 372 | 260 | 112 | 089c355973921cc1 |
| strategy_lab_v2_frozen | 0d7db9a19e44b34d | 58 | 40 | 18 | f43b58a343e07deb |

Input audit (paths are repository-relative; full hashes are also in JSON):

- `category4_expanded`: `data/category4/replay/category4_replay__sh-41423375f664d163.json` · run SHA-256 `41423375f664d163d66a44a5baf0f1ff0f7221f91b920cfdb44e6ed0e7685286` · archive SHA-256 `7e86b98498dae546e1f9ec0b15567bf39d73f63e5fd59eb15d3df904793b5fce` · resolutions SHA-256 `089c355973921cc164bf084030325080b3ea7e900287f5825067527d1eb41ee8` · evidence timestamp `2026-12-29T02:59:31.961810Z`.
- `strategy_lab_v2_frozen`: `data/strategy_lab_v2/strategy_lab_v2_run__sh-406dbd6da4fcf9da.json` · run SHA-256 `89868fe7b1e417632330e805c9be0fa6306b8b33f0ee2605174667f05a460ae8` · archive SHA-256 `7e86b98498dae546e1f9ec0b15567bf39d73f63e5fd59eb15d3df904793b5fce` · resolutions SHA-256 `f43b58a343e07deb94fe3de6a48e289324d571356f27afaf79e1ed9fbc02cf99` · evidence timestamp `2026-12-28T21:12:24.531780Z`.
- Category 4 retrieval/verification details: [CATEGORY4_RESEARCH.md](reports/category4/CATEGORY4_RESEARCH.md); strict resolution evidence is in the cited JSONL artifact.
- Frozen v2 specifications and run details: [STRATEGY_LAB_V2_LEADERBOARD.md](reports/STRATEGY_LAB_V2_LEADERBOARD.md); specifications remain under `strategies_prereg/strategy_lab_v2/`.

- Live DEMO evidence is not inferred from these historical runs; see [trade analysis](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md) for the separate DEMO ledger/report.


Ledger verification: **ok**; 386 linked metric rows, 0 mismatches; 5112 matched-event pair rows.

## Best signals by holdout ROI

### category4_expanded · `ec038bc622af0c43`

| Rank | Strategy | Model | Gates | n | PnL $ | ROI | Win rate | Wilson 95 | Max DD $ | Risk/reward | Dev ROI | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SL2-REVERSION_SHORT-G4-T75-V1 | reversion_short | 4 @ 0.75 | 15 | 12.0811 | 31.8% | 13.3% | 3.7%–37.9% | 25.7278 | 1.606 | -29.0% | provisional_n_lt_30 |
| 2 | SL2-REVERSION_SHORT-G5-T75-V1 | reversion_short | 5 @ 0.75 | 15 | 12.0811 | 31.8% | 13.3% | 3.7%–37.9% | 25.7278 | 1.606 | -29.0% | provisional_n_lt_30 |
| 3 | SL2-REVERSION_BLEND-G4-T75-V1 | reversion_blend | 4 @ 0.75 | 14 | 9.2144 | 23.8% | 7.1% | 1.3%–31.5% | 28.4259 | 2.935 | -21.8% | provisional_n_lt_30 |
| 4 | SL2-REVERSION_BLEND-G5-T75-V1 | reversion_blend | 5 @ 0.75 | 14 | 9.2144 | 23.8% | 7.1% | 1.3%–31.5% | 28.4259 | 2.935 | -21.8% | provisional_n_lt_30 |
| 5 | SL2-REVERSION_SHORT-G10-T75-V1 | reversion_short | 10 @ 0.75 | 15 | 9.0766 | 22.2% | 13.3% | 3.7%–37.9% | 25.7278 | 1.665 | -43.7% | provisional_n_lt_30 |
| 6 | SL2-REVERSION_SHORT-G6-T75-V1 | reversion_short | 6 @ 0.75 | 15 | 9.0766 | 22.2% | 13.3% | 3.7%–37.9% | 25.7278 | 1.665 | -29.0% | provisional_n_lt_30 |
| 7 | SL2-REVERSION_SHORT-G7-T75-V1 | reversion_short | 7 @ 0.75 | 15 | 9.0766 | 22.2% | 13.3% | 3.7%–37.9% | 25.7278 | 1.665 | -29.0% | provisional_n_lt_30 |
| 8 | SL2-REVERSION_SHORT-G8-T75-V1 | reversion_short | 8 @ 0.75 | 15 | 9.0766 | 22.2% | 13.3% | 3.7%–37.9% | 25.7278 | 1.665 | -29.0% | provisional_n_lt_30 |
| 9 | SL2-REVERSION_SHORT-G9-T75-V1 | reversion_short | 9 @ 0.75 | 15 | 9.0766 | 22.2% | 13.3% | 3.7%–37.9% | 25.7278 | 1.665 | -29.0% | provisional_n_lt_30 |
| 10 | SL2-REVERSION_BLEND-G10-T75-V1 | reversion_blend | 10 @ 0.75 | 14 | 6.2099 | 14.9% | 7.1% | 1.3%–31.5% | 28.4259 | 3.043 | -43.1% | provisional_n_lt_30 |
| 11 | SL2-REVERSION_BLEND-G6-T75-V1 | reversion_blend | 6 @ 0.75 | 14 | 6.2099 | 14.9% | 7.1% | 1.3%–31.5% | 28.4259 | 3.043 | -21.8% | provisional_n_lt_30 |
| 12 | SL2-REVERSION_BLEND-G7-T75-V1 | reversion_blend | 7 @ 0.75 | 14 | 6.2099 | 14.9% | 7.1% | 1.3%–31.5% | 28.4259 | 3.043 | -21.8% | provisional_n_lt_30 |
| 13 | SL2-REVERSION_BLEND-G8-T75-V1 | reversion_blend | 8 @ 0.75 | 14 | 6.2099 | 14.9% | 7.1% | 1.3%–31.5% | 28.4259 | 3.043 | -21.8% | provisional_n_lt_30 |
| 14 | SL2-REVERSION_BLEND-G9-T75-V1 | reversion_blend | 9 @ 0.75 | 14 | 6.2099 | 14.9% | 7.1% | 1.3%–31.5% | 28.4259 | 3.043 | -21.8% | provisional_n_lt_30 |
| 15 | SL2-MOMENTUM_BLEND-G10-T75-V1 | momentum_blend | 10 @ 0.75 | 15 | 0.1631 | 0.4% | 86.7% | 62.1%–96.3% | 9.2044 | 0.223 | -6.9% | provisional_n_lt_30 |

### strategy_lab_v2_frozen · `0d7db9a19e44b34d`

| Rank | Strategy | Model | Gates | n | PnL $ | ROI | Win rate | Wilson 95 | Max DD $ | Risk/reward | Dev ROI | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SL2-REVERSION_SHORT-G10-T75-V1 | reversion_short | 10 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -26.9% | provisional_n_lt_30 |
| 2 | SL2-REVERSION_SHORT-G4-T75-V1 | reversion_short | 4 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -35.9% | provisional_n_lt_30 |
| 3 | SL2-REVERSION_SHORT-G5-T75-V1 | reversion_short | 5 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -35.9% | provisional_n_lt_30 |
| 4 | SL2-REVERSION_SHORT-G6-T75-V1 | reversion_short | 6 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -35.9% | provisional_n_lt_30 |
| 5 | SL2-REVERSION_SHORT-G7-T75-V1 | reversion_short | 7 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -35.9% | provisional_n_lt_30 |
| 6 | SL2-REVERSION_SHORT-G8-T75-V1 | reversion_short | 8 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -35.9% | provisional_n_lt_30 |
| 7 | SL2-REVERSION_SHORT-G9-T75-V1 | reversion_short | 9 @ 0.75 | 12 | 16.5236 | 52.0% | 8.3% | 1.5%–35.4% | 25.7278 | 3.123 | -35.9% | provisional_n_lt_30 |
| 8 | SL2-REVERSION_BLEND-G10-T75-V1 | reversion_blend | 10 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 9 | SL2-REVERSION_BLEND-G4-T75-V1 | reversion_blend | 4 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 10 | SL2-REVERSION_BLEND-G5-T75-V1 | reversion_blend | 5 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 11 | SL2-REVERSION_BLEND-G6-T75-V1 | reversion_blend | 6 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 12 | SL2-REVERSION_BLEND-G7-T75-V1 | reversion_blend | 7 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 13 | SL2-REVERSION_BLEND-G8-T75-V1 | reversion_blend | 8 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 14 | SL2-REVERSION_BLEND-G9-T75-V1 | reversion_blend | 9 @ 0.75 | 12 | 13.8255 | 40.2% | 8.3% | 1.5%–35.4% | 28.4259 | 3.123 | -17.6% | provisional_n_lt_30 |
| 15 | SL2-MOMENTUM_BLEND-G10-T75-V1 | momentum_blend | 10 @ 0.75 | 12 | -3.1730 | -9.7% | 83.3% | 55.2%–95.3% | 9.2044 | 0.217 | 7.0% | provisional_n_lt_30 |

## EV and statistical significance — holdout

Mean EV is the frozen model estimate at entry. The frozen `mean_pnl_per_contract` field is the **unweighted mean of each settled position's net PnL divided by that position's contract count**; it is not total PnL divided by total contracts. Normal intervals are descriptive approximations, and a bootstrap result is shown only when the source run actually retained one. Neither is proof of a tradable edge.

**PnL weighting review:** positive total `pnl_usd` and a negative frozen mean PnL/contract can coexist when contract counts differ. The contract-weighted ratio is `sum(pnl_usd) / sum(contracts)`, whereas the frozen field averages `pnl_usd / contracts` across positions. This is a weighting distinction, not a hidden loss or evidence of a tradable edge.

### category4_expanded · `ec038bc622af0c43`

| Strategy | n | Mean EV $/contract | Frozen mean position PnL $/contract | Normal 95% CI $/contract | NO complement n | YES-only n |
|---|---|---|---|---|---|---|
| SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 0.0080 | -0.1987 | -0.3825 to -0.0149 | 7 | 8 |
| SL2-REVERSION_SHORT-G5-T75-V1 | 15 | 0.0080 | -0.1987 | -0.3825 to -0.0149 | 7 | 8 |
| SL2-REVERSION_BLEND-G4-T75-V1 | 14 | 0.0108 | -0.2189 | -0.4117 to -0.0262 | 6 | 8 |
| SL2-REVERSION_BLEND-G5-T75-V1 | 14 | 0.0108 | -0.2189 | -0.4117 to -0.0262 | 6 | 8 |
| SL2-REVERSION_SHORT-G10-T75-V1 | 15 | 0.0104 | -0.1893 | -0.3692 to -0.0094 | 7 | 8 |
| SL2-REVERSION_SHORT-G6-T75-V1 | 15 | 0.0104 | -0.1893 | -0.3692 to -0.0094 | 7 | 8 |
| SL2-REVERSION_SHORT-G7-T75-V1 | 15 | 0.0104 | -0.1893 | -0.3692 to -0.0094 | 7 | 8 |
| SL2-REVERSION_SHORT-G8-T75-V1 | 15 | 0.0104 | -0.1893 | -0.3692 to -0.0094 | 7 | 8 |
| SL2-REVERSION_SHORT-G9-T75-V1 | 15 | 0.0104 | -0.1893 | -0.3692 to -0.0094 | 7 | 8 |
| SL2-REVERSION_BLEND-G10-T75-V1 | 14 | 0.0131 | -0.2089 | -0.3977 to -0.0201 | 6 | 8 |
| SL2-REVERSION_BLEND-G6-T75-V1 | 14 | 0.0131 | -0.2089 | -0.3977 to -0.0201 | 6 | 8 |
| SL2-REVERSION_BLEND-G7-T75-V1 | 14 | 0.0131 | -0.2089 | -0.3977 to -0.0201 | 6 | 8 |
| SL2-REVERSION_BLEND-G8-T75-V1 | 14 | 0.0131 | -0.2089 | -0.3977 to -0.0201 | 6 | 8 |
| SL2-REVERSION_BLEND-G9-T75-V1 | 14 | 0.0131 | -0.2089 | -0.3977 to -0.0201 | 6 | 8 |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | 15 | 0.0150 | 0.0548 | -0.1500 to 0.2596 | 8 | 7 |

Bootstrap details (n/a means the source run did not retain a bootstrap estimate):

| Strategy | Iterations | Frozen bootstrap mean-position-PnL 95% CI $/contract | P(mean position PnL > 0) |
|---|---|---|---|
| SL2-REVERSION_SHORT-G4-T75-V1 | 1000 | -0.3525 to -0.0052 | 2.3% |
| SL2-REVERSION_SHORT-G5-T75-V1 | 1000 | -0.3525 to -0.0052 | 2.3% |
| SL2-REVERSION_BLEND-G4-T75-V1 | 1000 | -0.3821 to -0.0120 | 1.7% |
| SL2-REVERSION_BLEND-G5-T75-V1 | 1000 | -0.3821 to -0.0120 | 1.7% |
| SL2-REVERSION_SHORT-G10-T75-V1 | 1000 | -0.3399 to 0.0021 | 2.6% |
| SL2-REVERSION_SHORT-G6-T75-V1 | 1000 | -0.3399 to 0.0021 | 2.6% |
| SL2-REVERSION_SHORT-G7-T75-V1 | 1000 | -0.3399 to 0.0021 | 2.6% |
| SL2-REVERSION_SHORT-G8-T75-V1 | 1000 | -0.3399 to 0.0021 | 2.6% |
| SL2-REVERSION_SHORT-G9-T75-V1 | 1000 | -0.3399 to 0.0021 | 2.6% |
| SL2-REVERSION_BLEND-G10-T75-V1 | 1000 | -0.3662 to -0.0015 | 2.3% |
| SL2-REVERSION_BLEND-G6-T75-V1 | 1000 | -0.3662 to -0.0015 | 2.3% |
| SL2-REVERSION_BLEND-G7-T75-V1 | 1000 | -0.3662 to -0.0015 | 2.3% |
| SL2-REVERSION_BLEND-G8-T75-V1 | 1000 | -0.3662 to -0.0015 | 2.3% |
| SL2-REVERSION_BLEND-G9-T75-V1 | 1000 | -0.3662 to -0.0015 | 2.3% |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | 1000 | -0.1788 to 0.2217 | 69.0% |

### strategy_lab_v2_frozen · `0d7db9a19e44b34d`

| Strategy | n | Mean EV $/contract | Frozen mean position PnL $/contract | Normal 95% CI $/contract | NO complement n | YES-only n |
|---|---|---|---|---|---|---|
| SL2-REVERSION_SHORT-G10-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_SHORT-G4-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_SHORT-G5-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_SHORT-G6-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_SHORT-G7-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_SHORT-G8-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_SHORT-G9-T75-V1 | 12 | 0.0089 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G10-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G4-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G5-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G6-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G7-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G8-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-REVERSION_BLEND-G9-T75-V1 | 12 | 0.0113 | -0.1878 | -0.4066 to 0.0309 | 5 | 7 |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | 12 | 0.0143 | 0.0131 | -0.2370 to 0.2632 | 6 | 6 |

Bootstrap details (n/a means the source run did not retain a bootstrap estimate):

| Strategy | Iterations | Frozen bootstrap mean-position-PnL 95% CI $/contract | P(mean position PnL > 0) |
|---|---|---|---|
| SL2-REVERSION_SHORT-G10-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_SHORT-G4-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_SHORT-G5-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_SHORT-G6-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_SHORT-G7-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_SHORT-G8-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_SHORT-G9-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G10-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G4-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G5-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G6-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G7-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G8-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-REVERSION_BLEND-G9-T75-V1 | 1000 | -0.3730 to 0.0540 | 5.2% |
| SL2-MOMENTUM_BLEND-G10-T75-V1 | 1000 | -0.2719 to 0.2116 | 60.7% |

## Best category/configuration rows — development and holdout

### category4_expanded

| Category | Best holdout strategy | H n | H ROI | H PnL $ | Best development strategy | D n | D ROI | Gate counts |
|---|---|---|---|---|---|---|---|---|
| Crypto | no settled holdout | 0 | n/a | n/a | SL2-REVERSION_BLEND-G4-T75-V1 | 3 | 26.6% | D G4 |
| NBA | SL2-REVERSION_BLEND-G10-T75-V1 | 8 | 121.4% | 26.7647 | SL2-MOMENTUM_SHORT-G10-T75-V1 | 5 | 48.1% | H G10 / D G10 |
| NFL | SL2-MOMENTUM_SHORT-G10-T75-V1 | 4 | 39.7% | 3.0838 | SL2-REVERSION_BLEND-G10-T75-V1 | 1 | 72.4% | H G10 / D G10 |
| Weather | SL2-MOMENTUM_BLEND-G4-T75-V1 | 3 | 41.2% | 2.5910 | SL2-MOMENTUM_SHORT-G4-T75-V1 | 4 | 12.1% | H G4 / D G4 |

### strategy_lab_v2_frozen

| Category | Best holdout strategy | H n | H ROI | H PnL $ | Best development strategy | D n | D ROI | Gate counts |
|---|---|---|---|---|---|---|---|---|
| NBA | SL2-REVERSION_BLEND-G10-T75-V1 | 8 | 121.4% | 26.7647 | SL2-MOMENTUM_SHORT-G10-T75-V1 | 5 | 48.1% | H G10 / D G10 |
| NFL | SL2-MOMENTUM_SHORT-G10-T75-V1 | 4 | 39.7% | 3.0838 | SL2-REVERSION_BLEND-G10-T75-V1 | 1 | 72.4% | H G10 / D G10 |

## Validation-gate count comparison — holdout settled n / ROI

### category4_expanded

| Model | G4 | G5 | G6 | G7 | G8 | G9 | G10 |
|---|---|---|---|---|---|---|---|
| market | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a |
| momentum_blend | 15 / -1.5% | 15 / -1.5% | 15 / 0.4% | 15 / 0.4% | 15 / 0.4% | 15 / 0.4% | 15 / 0.4% |
| momentum_short | 15 / -10.3% | 15 / -10.3% | 15 / -7.8% | 15 / -7.8% | 15 / -7.8% | 15 / -7.8% | 15 / -7.8% |
| reversion_blend | 14 / 23.8% | 14 / 23.8% | 14 / 14.9% | 14 / 14.9% | 14 / 14.9% | 14 / 14.9% | 14 / 14.9% |
| reversion_short | 15 / 31.8% | 15 / 31.8% | 15 / 22.2% | 15 / 22.2% | 15 / 22.2% | 15 / 22.2% | 15 / 22.2% |

Effective pass rules: G4: 4/4, max failed 0; G5: 4/5, max failed 1; G6: 5/6, max failed 1; G7: 6/7, max failed 1; G8: 6/8, max failed 2; G9: 7/9, max failed 2; G10: 8/10, max failed 2.

### strategy_lab_v2_frozen

| Model | G4 | G5 | G6 | G7 | G8 | G9 | G10 |
|---|---|---|---|---|---|---|---|
| market | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a | 0 / n/a |
| momentum_blend | 12 / -9.7% | 12 / -9.7% | 12 / -9.7% | 12 / -9.7% | 12 / -9.7% | 12 / -9.7% | 12 / -9.7% |
| momentum_short | 12 / -11.9% | 12 / -11.9% | 12 / -11.9% | 12 / -11.9% | 12 / -11.9% | 12 / -11.9% | 12 / -11.9% |
| reversion_blend | 12 / 40.2% | 12 / 40.2% | 12 / 40.2% | 12 / 40.2% | 12 / 40.2% | 12 / 40.2% | 12 / 40.2% |
| reversion_short | 12 / 52.0% | 12 / 52.0% | 12 / 52.0% | 12 / 52.0% | 12 / 52.0% | 12 / 52.0% | 12 / 52.0% |

Effective pass rules: G4: 4/4, max failed 0; G5: 4/5, max failed 1; G6: 5/6, max failed 1; G7: 6/7, max failed 1; G8: 6/8, max failed 2; G9: 7/9, max failed 2; G10: 8/10, max failed 2.

## Identical-event strategy comparisons

When a position ledger is available, pairs are compared on the same settled ticker within the same run, scope, and category. Entry prices and contract counts can differ; the ticker-match hash and examples are retained in JSON. Aggregate rows alone are not presented as matched-event evidence.

### category4_expanded · `ec038bc622af0c43`

| Strategy A | Strategy B (ROI leader) | Matched events | A ROI | B ROI | Δ ROI A−B | A PnL $ | B PnL $ | A win rate | B win rate |
|---|---|---|---|---|---|---|---|---|---|
| SL2-REVERSION_SHORT-G5-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 31.8% | 31.8% | -0.0% | 12.0811 | 12.0811 | 13.3% | 13.3% |
| SL2-REVERSION_BLEND-G4-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 14 | 23.8% | 32.9% | -9.1% | 9.2144 | 11.9125 | 7.1% | 7.1% |
| SL2-REVERSION_BLEND-G5-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 14 | 23.8% | 32.9% | -9.1% | 9.2144 | 11.9125 | 7.1% | 7.1% |
| SL2-REVERSION_SHORT-G10-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 22.2% | 31.8% | -9.6% | 9.0766 | 12.0811 | 13.3% | 13.3% |
| SL2-REVERSION_SHORT-G6-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 22.2% | 31.8% | -9.6% | 9.0766 | 12.0811 | 13.3% | 13.3% |
| SL2-REVERSION_SHORT-G7-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 22.2% | 31.8% | -9.6% | 9.0766 | 12.0811 | 13.3% | 13.3% |
| SL2-REVERSION_SHORT-G8-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 22.2% | 31.8% | -9.6% | 9.0766 | 12.0811 | 13.3% | 13.3% |
| SL2-REVERSION_SHORT-G9-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 22.2% | 31.8% | -9.6% | 9.0766 | 12.0811 | 13.3% | 13.3% |
| SL2-REVERSION_BLEND-G10-T75-V1 | SL2-REVERSION_SHORT-G4-T75-V1 | 14 | 14.9% | 32.9% | -18.0% | 6.2099 | 11.9125 | 7.1% | 7.1% |

### strategy_lab_v2_frozen · `0d7db9a19e44b34d`

No exact event-level position ledger was supplied for this run; matched-ticker comparisons are not inferred from aggregate ROI.

## Entry / exit evidence

| Strategy | Category | Settled | Avg entry | Entry range | Avg payout | Avg move $/contract | Max abs move | Avg hold h | First entry UTC | Last exit UTC | Metric check | NO complement |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SL2-REVERSION_SHORT-G4-T75-V1 | ALL | 15 | 0.3207 | 0.100–0.910 | 0.1333 | -0.1873 | 0.9000 | 11.244 | 2026-12-26T03:21:36Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_SHORT-G5-T75-V1 | ALL | 15 | 0.3207 | 0.100–0.910 | 0.1333 | -0.1873 | 0.9000 | 11.244 | 2026-12-26T03:21:36Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_BLEND-G4-T75-V1 | ALL | 14 | 0.2786 | 0.100–0.800 | 0.0714 | -0.2071 | 0.9000 | 9.769 | 2026-12-26T03:21:36Z | 2026-12-28T02:32:33.527970Z | match | 6 |
| SL2-REVERSION_BLEND-G5-T75-V1 | ALL | 14 | 0.2786 | 0.100–0.800 | 0.0714 | -0.2071 | 0.9000 | 9.769 | 2026-12-26T03:21:36Z | 2026-12-28T02:32:33.527970Z | match | 6 |
| SL2-REVERSION_SHORT-G10-T75-V1 | ALL | 15 | 0.3113 | 0.100–0.910 | 0.1333 | -0.1780 | 0.9000 | 10.469 | 2026-12-26T14:59:09Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_SHORT-G6-T75-V1 | ALL | 15 | 0.3113 | 0.100–0.910 | 0.1333 | -0.1780 | 0.9000 | 10.469 | 2026-12-26T14:59:09Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_SHORT-G7-T75-V1 | ALL | 15 | 0.3113 | 0.100–0.910 | 0.1333 | -0.1780 | 0.9000 | 10.469 | 2026-12-26T14:59:09Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_SHORT-G8-T75-V1 | ALL | 15 | 0.3113 | 0.100–0.910 | 0.1333 | -0.1780 | 0.9000 | 10.469 | 2026-12-26T14:59:09Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_SHORT-G9-T75-V1 | ALL | 15 | 0.3113 | 0.100–0.910 | 0.1333 | -0.1780 | 0.9000 | 10.469 | 2026-12-26T14:59:09Z | 2026-12-28T02:32:33.527970Z | match | 7 |
| SL2-REVERSION_BLEND-G10-T75-V1 | ALL | 14 | 0.2686 | 0.100–0.800 | 0.0714 | -0.1971 | 0.9000 | 8.939 | 2026-12-26T14:59:09Z | 2026-12-28T02:32:33.527970Z | match | 6 |

Prices and payouts are per contract; `entry_bid`/`entry_ask` in the JSON examples are the archived YES book even for an implied-NO entry. `Metric check` compares ledger settled n, wins/losses, cost, PnL, ROI, and win rate with the run metrics.


## Reproduce

Run from the repository root:

```bash
python -m savehumanity.roi_report --run data/category4/replay/category4_replay__sh-41423375f664d163.json --run data/strategy_lab_v2/strategy_lab_v2_run__sh-406dbd6da4fcf9da.json --positions data/category4/replay/category4_position_audit__sh-29e52f3d041ce8ec.jsonl --out-dir data/roi --report ROI_LEADERBOARD.md --snapshot-dir reports/snapshots --top 15
```

- Full machine-readable rows: `data/roi/roi_leaderboard_rows__sh-3571fa6dd9c390ff.jsonl`
- Full run leaderboard JSON: `data/roi/roi_leaderboard__sh-fee29584871f1feb.json`
- Independent pre-registered uncertainty simulation: [ROI_BOOTSTRAP.md](ROI_BOOTSTRAP.md) · `python -m savehumanity.roi_bootstrap`
- The generator reads only the cited run JSON and optional position JSONL; it makes no network requests.

## Limitations / review

- `n/a` means no settled observations or no defined ROI; it is not a zero-ROI result.
- Wilson intervals describe win rate, not ROI. Bootstrap/mean-PnL intervals are retained in the JSON rows.
- Exchange-verified settlements are not independent physical/index cross-checks. Archived quotes and paper fills do not prove live execution quality.
- Freshness is limited to the cited artifact timestamps; this generator performs no real-time collection or authentication check.
- The chronological holdout is small in the frozen benchmark; expanded replay results remain historical paper evidence and require out-of-sample/live validation before execution.
