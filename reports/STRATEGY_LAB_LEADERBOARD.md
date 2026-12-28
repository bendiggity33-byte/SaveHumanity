# STRATEGY LAB — VALIDATION-GATE & ROI LEADERBOARD

_Run 514837f7ccb86c4c · generated 2026-12-28T07:13:06.656485Z · schema 1.0_

> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** These are historical counterfactuals on archived Kalshi DEMO quotes and finalized YES/NO resolutions. They are not realized exchange ROI, not live fills, and not a recommendation to trade. NO-side entries use the explicitly labelled implied-NO complement assumption. Fees are approximate and must be verified against each series before any future demo execution.

## Checkpoint & provenance

- Archive: `data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz` · SHA-256 `7e86b98498dae546e1f9ec0b15567bf39d73f63e5fd59eb15d3df904793b5fce`
- Resolutions: `data/strategy_lab/verified_resolutions.jsonl` · SHA-256 `f43b58a343e07deb94fe3de6a48e289324d571356f27afaf79e1ed9fbc02cf99`
- Resolved markets: **58**; development **40**, chronological holdout **18**
- Split rule: sort by resolution detected_at; first 70% development, remaining chronological holdout
- Execution policy: `PAPER_RESEARCH_ONLY_NO_ORDERS`
- Positions ledger: `data/strategy_lab/strategy_lab_positions__sh-3f5f705ae54cf151.jsonl`
- Near-miss ledger: `data/strategy_lab/strategy_lab_near_misses__sh-b8098e45275d31fe.jsonl`

Every specification is frozen by content hash in `strategies_prereg/strategy_lab_v1/`. The full input, spec, split, and output hashes are in the run JSON; the latest checkpoint is `data/strategy_lab/checkpoint.json`.

## Data-quality controls applied

| Control | Result |
|---|---|
| Archive rows scanned | 478565 |
| Selected rows for resolved tickers | 5290 |
| Empty/crossed/missing books excluded | 2494 |
| Ambiguous same-timestamp quotes excluded | 0 |
| Resolution rows accepted | 58 |
| Entries strictly before resolution observation | enforced by signal construction and ENTRY_TIMING |
| Empty-book $0.00 / $0.50 pseudo-prices | excluded |

## Permanent strategy leaderboard

Ranked by **holdout ROI on settled paper cost**, then holdout sample size. Development and full-period results are shown for audit; small samples are explicitly provisional. `n/a` means no settled observations, not zero ROI.

| Strategy | Model | Gates @ threshold | Dev n / ROI | Holdout n / ROI | Holdout win rate | Holdout PnL $ | Max DD | Mean net $/contract | Reliable? |
|---|---|---|---|---|---|---|---|---|---|
| SL-REVERSION-SHORT-FULL10-V1 | reversion_short | 10 @ 0.75 | 6 / -26.9% | 12 / 52.0% | 8.3% | 16.52 | 2.5% | -0.1878 | provisional |
| SL-REVERSION-BLEND-FULL10-V1 | reversion_blend | 10 @ 0.75 | 5 / -17.6% | 12 / 40.2% | 8.3% | 13.83 | 2.7% | -0.1878 | provisional |
| SL-REVERSION-BLEND-CORE8-V1 | reversion_blend | 8 @ 0.75 | 5 / -17.6% | 12 / 40.2% | 8.3% | 13.83 | 2.7% | -0.1878 | provisional |
| SL-MOMENTUM-BLEND-FULL10-V1 | momentum_blend | 10 @ 0.75 | 5 / 7.0% | 12 / -9.7% | 83.3% | -3.17 | 0.9% | 0.0131 | provisional |
| SL-MOMENTUM-BLEND-CORE8-V1 | momentum_blend | 8 @ 0.75 | 5 / 7.0% | 12 / -9.7% | 83.3% | -3.17 | 0.9% | 0.0131 | provisional |
| SL-MOMENTUM-BLEND-CORE6-V1 | momentum_blend | 6 @ 0.67 | 5 / 7.0% | 12 / -9.7% | 83.3% | -3.17 | 0.9% | 0.0131 | provisional |
| SL-MOMENTUM-BLEND-HARD4-V1 | momentum_blend | 4 @ 1.00 | 5 / 7.0% | 12 / -9.7% | 83.3% | -3.17 | 0.9% | 0.0131 | provisional |
| SL-MOMENTUM-BLEND-NOAGR9-V1 | momentum_blend | 9 @ 0.75 | 5 / 7.0% | 12 / -9.7% | 83.3% | -3.17 | 0.9% | 0.0131 | provisional |
| SL-JUMP-MOMENTUM-CORE8-V1 | momentum_blend | 8 @ 0.75 | 5 / 7.0% | 12 / -9.7% | 83.3% | -3.17 | 0.9% | 0.0131 | provisional |
| SL-MOMENTUM-SHORT-FULL10-V1 | momentum_short | 10 @ 0.75 | 6 / 30.2% | 12 / -11.9% | 83.3% | -3.60 | 0.9% | 0.0131 | provisional |
| SL-MOMENTUM-SHORT-CORE8-V1 | momentum_short | 8 @ 0.75 | 7 / 31.8% | 12 / -11.9% | 83.3% | -3.60 | 0.9% | 0.0131 | provisional |
| SL-JUMP-MOMENTUM-FULL10-V1 | momentum_blend | 10 @ 0.75 | 4 / 24.3% | 7 / -23.9% | 71.4% | -5.57 | 0.9% | -0.1099 | provisional |
| SL-MOMENTUM-SHORT-STRICT10-V1 | momentum_short | 10 @ 0.90 | 2 / 82.0% | 3 / -82.2% | 33.3% | -8.92 | 0.9% | -0.5666 | provisional |
| SL-MARKET-FULL10-V1 | market | 10 @ 0.75 | 0 / n/a | 0 / n/a | n/a | 0.00 | 0.0% | n/a | provisional |
| SL-MARKET-HARD4-V1 | market | 4 @ 1.00 | 0 / n/a | 0 / n/a | n/a | 0.00 | 0.0% | n/a | provisional |

### Gate-count / configuration view

The grid intentionally includes permissive HARD4 and CORE6 policies as baselines. A high ROI in those configurations is not evidence that removing safety gates is safe; compare the same model family and holdout sample first.

| Configuration | Gate count | Threshold | Holdout settled | Holdout ROI | Win rate | Positions | Open |
|---|---|---|---|---|---|---|---|
| SL-MARKET-FULL10-V1 | 10 | 0.75 | 0 | n/a | n/a | 0 | 0 |
| SL-MARKET-HARD4-V1 | 4 | 1.0 | 0 | n/a | n/a | 0 | 0 |
| SL-MOMENTUM-SHORT-FULL10-V1 | 10 | 0.75 | 12 | -11.9% | 83.3% | 12 | 0 |
| SL-MOMENTUM-SHORT-CORE8-V1 | 8 | 0.75 | 12 | -11.9% | 83.3% | 12 | 0 |
| SL-MOMENTUM-SHORT-STRICT10-V1 | 10 | 0.9 | 3 | -82.2% | 33.3% | 3 | 0 |
| SL-MOMENTUM-BLEND-FULL10-V1 | 10 | 0.75 | 12 | -9.7% | 83.3% | 12 | 0 |
| SL-MOMENTUM-BLEND-CORE8-V1 | 8 | 0.75 | 12 | -9.7% | 83.3% | 12 | 0 |
| SL-MOMENTUM-BLEND-CORE6-V1 | 6 | 0.6666666666666666 | 12 | -9.7% | 83.3% | 12 | 0 |
| SL-MOMENTUM-BLEND-HARD4-V1 | 4 | 1.0 | 12 | -9.7% | 83.3% | 12 | 0 |
| SL-MOMENTUM-BLEND-NOAGR9-V1 | 9 | 0.75 | 12 | -9.7% | 83.3% | 12 | 0 |
| SL-REVERSION-SHORT-FULL10-V1 | 10 | 0.75 | 12 | 52.0% | 8.3% | 12 | 0 |
| SL-REVERSION-BLEND-FULL10-V1 | 10 | 0.75 | 12 | 40.2% | 8.3% | 12 | 0 |
| SL-REVERSION-BLEND-CORE8-V1 | 8 | 0.75 | 12 | 40.2% | 8.3% | 12 | 0 |
| SL-JUMP-MOMENTUM-FULL10-V1 | 10 | 0.75 | 7 | -23.9% | 71.4% | 7 | 0 |
| SL-JUMP-MOMENTUM-CORE8-V1 | 8 | 0.75 | 12 | -9.7% | 83.3% | 12 | 0 |

## Statistical readout

Win-rate intervals are Wilson 95% intervals. Mean net PnL/contract intervals use a normal approximation; the run JSON also contains a seeded position-bootstrap interval and probability of a positive bootstrap mean. These are descriptive diagnostics, especially with fewer than 30 settled positions.

| Strategy | n | Win rate | Wilson 95% | Mean net $/ctr | Normal 95% CI | Bootstrap P(mean>0) |
|---|---|---|---|---|---|---|
| SL-MARKET-FULL10-V1 | 0 | n/a | None | n/a | [None, None] | n/a |
| SL-MARKET-HARD4-V1 | 0 | n/a | None | n/a | [None, None] | n/a |
| SL-MOMENTUM-SHORT-FULL10-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-MOMENTUM-SHORT-CORE8-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-MOMENTUM-SHORT-STRICT10-V1 | 3 | 33.3% | [0.061492, 0.79234] | -0.5666 | [-1.2601358318014053, 0.12692916513473862] | 3.1% |
| SL-MOMENTUM-BLEND-FULL10-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-MOMENTUM-BLEND-CORE8-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-MOMENTUM-BLEND-CORE6-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-MOMENTUM-BLEND-HARD4-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-MOMENTUM-BLEND-NOAGR9-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |
| SL-REVERSION-SHORT-FULL10-V1 | 12 | 8.3% | [0.014865, 0.35388] | -0.1878 | [-0.40660276583848687, 0.030911432505153574] | 5.2% |
| SL-REVERSION-BLEND-FULL10-V1 | 12 | 8.3% | [0.014865, 0.35388] | -0.1878 | [-0.40660276583848687, 0.030911432505153574] | 5.2% |
| SL-REVERSION-BLEND-CORE8-V1 | 12 | 8.3% | [0.014865, 0.35388] | -0.1878 | [-0.40660276583848687, 0.030911432505153574] | 5.2% |
| SL-JUMP-MOMENTUM-FULL10-V1 | 7 | 71.4% | [0.358934, 0.917781] | -0.1099 | [-0.5245392402121172, 0.3048032402121172] | 33.2% |
| SL-JUMP-MOMENTUM-CORE8-V1 | 12 | 83.3% | [0.551969, 0.953035] | 0.0131 | [-0.237004659950475, 0.263156659950475] | 60.7% |

## Performance by market category (holdout)

Rows are strategy-category counterfactuals and overlap across competing strategies; do not sum them into a portfolio PnL.

| Strategy | Category | Settled | ROI | PnL $ | Win rate |
|---|---|---|---|---|---|
| SL-JUMP-MOMENTUM-CORE8-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-BLEND-CORE6-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-BLEND-CORE8-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-BLEND-FULL10-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-BLEND-HARD4-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-BLEND-NOAGR9-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-SHORT-CORE8-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-MOMENTUM-SHORT-FULL10-V1 | NBA | 8 | -29.7% | -6.68 | 75.0% |
| SL-REVERSION-BLEND-CORE8-V1 | NBA | 8 | 121.4% | 26.76 | 12.5% |
| SL-REVERSION-BLEND-FULL10-V1 | NBA | 8 | 121.4% | 26.76 | 12.5% |
| SL-REVERSION-SHORT-FULL10-V1 | NBA | 8 | 121.4% | 26.76 | 12.5% |
| SL-JUMP-MOMENTUM-CORE8-V1 | NFL | 4 | 34.0% | 3.51 | 100.0% |
| SL-JUMP-MOMENTUM-FULL10-V1 | NFL | 4 | 26.9% | 3.36 | 100.0% |
| SL-MOMENTUM-BLEND-CORE6-V1 | NFL | 4 | 34.0% | 3.51 | 100.0% |
| SL-MOMENTUM-BLEND-CORE8-V1 | NFL | 4 | 34.0% | 3.51 | 100.0% |
| SL-MOMENTUM-BLEND-FULL10-V1 | NFL | 4 | 34.0% | 3.51 | 100.0% |
| SL-MOMENTUM-BLEND-HARD4-V1 | NFL | 4 | 34.0% | 3.51 | 100.0% |
| SL-MOMENTUM-BLEND-NOAGR9-V1 | NFL | 4 | 34.0% | 3.51 | 100.0% |
| SL-MOMENTUM-SHORT-CORE8-V1 | NFL | 4 | 39.7% | 3.08 | 100.0% |
| SL-MOMENTUM-SHORT-FULL10-V1 | NFL | 4 | 39.7% | 3.08 | 100.0% |
| SL-REVERSION-BLEND-CORE8-V1 | NFL | 4 | -105.1% | -12.94 | 0.0% |
| SL-REVERSION-BLEND-FULL10-V1 | NFL | 4 | -105.1% | -12.94 | 0.0% |
| SL-REVERSION-SHORT-FULL10-V1 | NFL | 4 | -104.9% | -10.24 | 0.0% |
| SL-JUMP-MOMENTUM-FULL10-V1 | NBA | 3 | -82.2% | -8.92 | 33.3% |
| SL-MOMENTUM-SHORT-STRICT10-V1 | NBA | 3 | -82.2% | -8.92 | 33.3% |

## Rejected opportunities and gate diagnostics

Near-miss rows passed the three static hard quote/provenance/timing checks but failed RISK_LIMITS or a soft gate. They are retained separately from accepted paper entries. Full gate values can be regenerated from the frozen specs and immutable inputs.

| Strategy | Candidates | Paper entries | Near misses | Failed-gate counts (holdout) |
|---|---|---|---|---|
| SL-MARKET-FULL10-V1 | 2232 | 0 | 2127 | {'EXPECTED_VALUE': 2232, 'MOVE_Z': 205, 'RISK_LIMITS': 2232, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-MARKET-HARD4-V1 | 2232 | 0 | 2127 | {'RISK_LIMITS': 2232, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-SHORT-FULL10-V1 | 2232 | 12 | 2115 | {'AGREEMENT': 28, 'EXPECTED_VALUE': 2230, 'MOVE_SIZE': 1622, 'MOVE_Z': 205, 'RISK_LIMITS': 2220, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-SHORT-CORE8-V1 | 2232 | 12 | 2115 | {'EXPECTED_VALUE': 2230, 'MOVE_SIZE': 1622, 'RISK_LIMITS': 2220, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-SHORT-STRICT10-V1 | 2232 | 3 | 2124 | {'AGREEMENT': 28, 'EXPECTED_VALUE': 2230, 'MOVE_SIZE': 1622, 'MOVE_Z': 205, 'RISK_LIMITS': 2215, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-BLEND-FULL10-V1 | 2232 | 12 | 2115 | {'AGREEMENT': 28, 'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1622, 'MOVE_Z': 205, 'RISK_LIMITS': 2220, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-BLEND-CORE8-V1 | 2232 | 12 | 2115 | {'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1622, 'RISK_LIMITS': 2220, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-BLEND-CORE6-V1 | 2232 | 12 | 2115 | {'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1622, 'RISK_LIMITS': 2220, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-BLEND-HARD4-V1 | 2232 | 12 | 2115 | {'RISK_LIMITS': 2220, 'QUOTE_VALID': 105} |
| SL-MOMENTUM-BLEND-NOAGR9-V1 | 2232 | 12 | 2115 | {'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1622, 'MOVE_Z': 205, 'RISK_LIMITS': 2220, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-REVERSION-SHORT-FULL10-V1 | 2232 | 12 | 2115 | {'AGREEMENT': 31, 'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1622, 'MOVE_Z': 205, 'RISK_LIMITS': 2219, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-REVERSION-BLEND-FULL10-V1 | 2232 | 12 | 2115 | {'AGREEMENT': 31, 'EXPECTED_VALUE': 2224, 'MOVE_SIZE': 1622, 'MOVE_Z': 205, 'RISK_LIMITS': 2196, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-REVERSION-BLEND-CORE8-V1 | 2232 | 12 | 2115 | {'EXPECTED_VALUE': 2224, 'MOVE_SIZE': 1622, 'RISK_LIMITS': 2196, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-JUMP-MOMENTUM-FULL10-V1 | 2232 | 7 | 2120 | {'AGREEMENT': 28, 'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1848, 'MOVE_Z': 205, 'RISK_LIMITS': 2217, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |
| SL-JUMP-MOMENTUM-CORE8-V1 | 2232 | 12 | 2115 | {'EXPECTED_VALUE': 2229, 'MOVE_SIZE': 1848, 'RISK_LIMITS': 2220, 'SAMPLE_SIZE': 82, 'LIQUIDITY': 14, 'QUOTE_VALID': 105} |

## SUGGESTIONS & IMPROVEMENTS

- **SL-S02** — Verify implied-NO and fee assumptions before any demo execution: NO entries use 1-YES-bid and fees use the approximate price*(1-price) model. Proposed action: Run a read-only demo reconciliation and compare actual NO ask/fill/fee fields; retain YES-only sensitivity until verified.
- **SL-S03** — Preserve unsuccessful configurations: HARD4/CORE6 and strict/full-gate policies are intentionally retained in the leaderboard. Proposed action: Do not delete losing rows; use their failure counts to design a new v2 pre-registration.

## Lessons and unresolved questions

- The holdout is chronological by resolution observation time; it is not a random sample and may contain different market mixes.
- A paper entry is not a fill. Ask/bid execution, implied-NO pricing, fees, geo eligibility, and actual demo settlement remain unverified until an authorized demo run reconciles exchange orders.
- No full-game Monte Carlo or injury model is claimed by this laboratory. It tests price-only hypotheses and complements the existing full-game simulation pipeline.
- Do not select a live strategy from the best holdout row alone. Require adequate settled sample size, stable development/holdout direction, acceptable drawdown, and a new frozen version for any subsequent change.

## Reproduce

```bash
python -m savehumanity.strategy_lab --root /home/user/SaveHumanity --archive data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz --resolutions data/strategy_lab/verified_resolutions.jsonl
```
