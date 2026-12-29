# ROI BOOTSTRAP — independent uncertainty simulation

> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** This is a pre-registered nonparametric bootstrap of existing settled paper rows. It does not create outcomes, positions, trades, or live evidence. `ALL` overlaps category rows and scopes overlap one another; never sum them.

- Source run: `ec038bc622af0c43` · dataset `category4_expanded`
- Preregistration SHA-256: `86618341edc2a0c87ff9f37538f5482885ae8c85deea04e78a2b87d97003e835`
- Iterations: **2000** · seed: **20261228**
- Verification: **ok** · 386/386 groups match source metrics · orders placed: **0**

## Holdout ROI uncertainty — ALL categories

| Rank | Strategy | n | Observed ROI | Bootstrap mean ROI | Bootstrap ROI 95% CI | P(ROI > 0) | P(PnL > 0) | P(win rate > 50%) | Tickers | Evidence | Source check |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SL2-REVERSION_SHORT-G4-T75-V1 | 15 | 31.8% | 22.5% | -1.052 to 2.552 | 62.6% | 62.6% | 0.0% | 15 | provisional_n_lt_30 | match |
| 2 | SL2-REVERSION_SHORT-G5-T75-V1 | 15 | 31.8% | 24.9% | -1.052 to 2.541 | 64.1% | 64.1% | 0.1% | 15 | provisional_n_lt_30 | match |
| 3 | SL2-REVERSION_BLEND-G4-T75-V1 | 14 | 23.8% | 20.2% | -1.055 to 2.563 | 64.2% | 64.2% | 0.0% | 14 | provisional_n_lt_30 | match |
| 4 | SL2-REVERSION_BLEND-G5-T75-V1 | 14 | 23.8% | 16.0% | -1.054 to 2.559 | 64.5% | 64.5% | 0.0% | 14 | provisional_n_lt_30 | match |
| 5 | SL2-REVERSION_SHORT-G10-T75-V1 | 15 | 22.2% | 14.0% | -1.052 to 2.441 | 63.3% | 63.3% | 0.1% | 15 | provisional_n_lt_30 | match |
| 6 | SL2-REVERSION_SHORT-G6-T75-V1 | 15 | 22.2% | 16.3% | -1.052 to 2.447 | 63.6% | 63.6% | 0.1% | 15 | provisional_n_lt_30 | match |
| 7 | SL2-REVERSION_SHORT-G7-T75-V1 | 15 | 22.2% | 16.1% | -1.053 to 2.439 | 63.3% | 63.3% | 0.1% | 15 | provisional_n_lt_30 | match |
| 8 | SL2-REVERSION_SHORT-G8-T75-V1 | 15 | 22.2% | 17.6% | -1.052 to 2.426 | 65.0% | 65.0% | 0.0% | 15 | provisional_n_lt_30 | match |
| 9 | SL2-REVERSION_SHORT-G9-T75-V1 | 15 | 22.2% | 15.4% | -1.052 to 2.435 | 64.5% | 64.5% | 0.0% | 15 | provisional_n_lt_30 | match |
| 10 | SL2-REVERSION_BLEND-G10-T75-V1 | 14 | 14.9% | 12.1% | -1.054 to 2.523 | 63.9% | 63.9% | 0.0% | 14 | provisional_n_lt_30 | match |
| 11 | SL2-REVERSION_BLEND-G6-T75-V1 | 14 | 14.9% | 7.0% | -1.054 to 2.521 | 63.0% | 63.0% | 0.0% | 14 | provisional_n_lt_30 | match |
| 12 | SL2-REVERSION_BLEND-G7-T75-V1 | 14 | 14.9% | 7.1% | -1.055 to 2.346 | 61.5% | 61.5% | 0.0% | 14 | provisional_n_lt_30 | match |
| 13 | SL2-REVERSION_BLEND-G8-T75-V1 | 14 | 14.9% | 10.6% | -1.054 to 2.348 | 63.0% | 63.0% | 0.0% | 14 | provisional_n_lt_30 | match |
| 14 | SL2-REVERSION_BLEND-G9-T75-V1 | 14 | 14.9% | 11.3% | -1.055 to 2.518 | 63.4% | 63.4% | 0.0% | 14 | provisional_n_lt_30 | match |
| 15 | SL2-MOMENTUM_BLEND-G10-T75-V1 | 15 | 0.4% | 1.7% | -0.347 to 0.329 | 54.4% | 54.4% | 100.0% | 15 | provisional_n_lt_30 | match |

## Category drill-down (development, holdout, and overlapping full)

| Scope | Category | Highest observed-ROI strategy | n | Observed ROI | Bootstrap ROI 95% CI | P(ROI > 0) | Evidence | Source check |
|---|---|---|---|---|---|---|---|---|
| development | Crypto | SL2-REVERSION_BLEND-G4-T75-V1 | 3 | 26.6% | 0.153 to 0.351 | 100.0% | provisional_n_lt_30 | match |
| development | NBA | SL2-MOMENTUM_SHORT-G10-T75-V1 | 5 | 48.1% | -0.409 to 1.084 | 90.3% | provisional_n_lt_30 | match |
| development | NFL | SL2-REVERSION_BLEND-G10-T75-V1 | 1 | 72.4% | 0.724 to 0.724 | 100.0% | degenerate_n_lt_2 | match |
| development | Weather | SL2-MOMENTUM_SHORT-G4-T75-V1 | 4 | 12.1% | 0.069 to 0.229 | 100.0% | provisional_n_lt_30 | match |
| full | Crypto | SL2-REVERSION_BLEND-G4-T75-V1 | 3 | 26.6% | 0.153 to 0.351 | 100.0% | provisional_n_lt_30 | match |
| full | NBA | SL2-REVERSION_BLEND-G10-T75-V1 | 12 | 61.7% | -1.041 to 3.065 | 64.1% | provisional_n_lt_30 | match |
| full | NFL | SL2-MOMENTUM_SHORT-G4-T75-V1 | 6 | 14.5% | -0.379 to 0.473 | 74.0% | provisional_n_lt_30 | match |
| full | Weather | SL2-MOMENTUM_BLEND-G4-T75-V1 | 8 | 7.8% | -0.232 to 0.330 | 74.8% | provisional_n_lt_30 | match |
| holdout | NBA | SL2-REVERSION_BLEND-G10-T75-V1 | 8 | 121.4% | -1.058 to 4.478 | 65.1% | provisional_n_lt_30 | match |
| holdout | NFL | SL2-MOMENTUM_SHORT-G10-T75-V1 | 4 | 39.7% | 0.257 to 0.491 | 100.0% | provisional_n_lt_30 | match |
| holdout | Weather | SL2-MOMENTUM_BLEND-G4-T75-V1 | 3 | 41.2% | 0.081 to 0.787 | 100.0% | provisional_n_lt_30 | match |

## Reproduce

From the repository root:

```bash
python -m savehumanity.roi_bootstrap --run data/category4/replay/category4_replay__sh-41423375f664d163.json --positions data/category4/replay/category4_position_audit__sh-29e52f3d041ce8ec.jsonl --preregistration data/roi_bootstrap/preregistration.json --out-dir data/roi_bootstrap --report ROI_BOOTSTRAP.md --snapshot-dir reports/snapshots
```

- Machine-readable groups: `data/roi_bootstrap/roi_bootstrap_rows__sh-1fc1029d2144ca45.jsonl`
- Full payload: `data/roi_bootstrap/roi_bootstrap__sh-f5ce1d0e0793d040.json`

## Limitations / review

- Bootstrap resampling measures uncertainty conditional on the archived paper ledger; it does not create an independent out-of-sample event.
- The bootstrap ROI and PnL columns use total resampled PnL and total resampled cost. The frozen leaderboard's `mean_pnl_per_contract` is instead the unweighted mean of position-level `pnl_usd / contracts`. Positive total PnL and a negative frozen mean can coexist when contract counts vary; they are different estimands, not contradictory evidence.
- Small groups remain provisional even when a percentile interval is computed; `degenerate_n_lt_2` intervals/probabilities are not significance evidence. NO-side complement assumptions and approximate fees remain unchanged.
- The source ledger is not a live DEMO fill ledger. See [ROI_LEADERBOARD.md](ROI_LEADERBOARD.md) and [trade analysis](reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md).
