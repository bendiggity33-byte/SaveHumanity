# ROI & strategy research — reproducible leaderboard

> OFFLINE / READ-ONLY. No orders or verified demo fills are created by this report. ROI is calculated only from explicitly settled records with positive stake and valid evidence.

## Bottom line

| Ranking scope | Ranked strategies (n≥5) | Settled trades | Interpretation |
|---|---:|---:|---|
| Archived-DEMO paper | 0 | 0 | No strategy meets the eligible-settled n≥5 ranking rule. |
| Official / generic paper | 0 | 0 | No strategy meets the eligible-settled n≥5 ranking rule. |
| Synthetic mechanism test | 1 | 44 | Ranked only where at least five eligible settled trades exist. |
| Verified DEMO fills | 0 | 0 | No strategy meets the eligible-settled n≥5 ranking rule. |

## Archived-DEMO paper ROI

_No archived-demo paper roi strategy meets the eligible-settled n≥5 ranking rule._

### Descriptive / unranked rows

| Strategy | Evidence | Evaluations | Settled | Descriptive ROI % | Reason |
|---|---|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 34 | 0 | — | no eligible settled records |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 34 | 0 | — | no eligible settled records |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 34 | 0 | — | no eligible settled records |

## Official / generic paper ROI

_No official / generic paper roi strategy meets the eligible-settled n≥5 ranking rule._

## Synthetic mechanism-test ROI — not a trading claim

These rows use synthetic fixtures and paper execution only. They must not be interpreted as verified market, DEMO-fill, or official-settlement performance.

| Rank | Strategy | Evidence | Settled | Cost $ | PnL $ | ROI % | Win rate (95% CI) | Mean EV/contract | Max DD $ | Risk/reward | Small n |
|---:|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| 1 | `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 44 | 183.3566 | -3.3566 | -1.8307 | 59.09% (44.41%–72.31%) | 0.1109 | 22.1712 | 0.6647 | no |

## Verified DEMO fills

_Verified DEMO fills in the canonical frozen ROI inputs: 0. No verified-demo ROI ranking is available._

## Risk, EV, and prediction diagnostics

EV intervals and calibration values are descriptive diagnostics, not proof of profitability.

| Strategy | Evidence | Settled | Max DD $ | Risk/reward | Mean EV/contract | EV 95% CI | Realized return 95% CI | EV CI > 0 | Prediction field | Brier | Log loss | Prediction n |
|---|---|---:|---:|---:|---:|---|---|---|---|---:|---:|---:|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 0 | — | — | — | — | — | no | p_final | 0.2352 | 0.6620 | 34 |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 0 | — | — | — | — | — | no | p_final | 0.2618 | 0.7188 | 34 |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 0 | — | — | — | — | — | no | p_final | 0.2618 | 0.7188 | 34 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 44 | 22.1712 | 0.6647 | 0.1109 | 0.0908–0.1311 | -20.03%–34.58% | yes | p_model | 0.2127 | 0.6153 | 60 |

## Performance by league and event type

Only settled records contribute PnL/ROI; evaluations and rejected records remain visible.

| Strategy | Evidence | League | Evaluations | Settled | ROI % | Win rate | Max DD $ | Reliable n≥5 |
|---|---|---|---:|---:|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | NBA | 22 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | NCAA Football | 1 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | NFL | 11 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | NBA | 22 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | NCAA Football | 1 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | NFL | 11 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | NBA | 22 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | NCAA Football | 1 | 0 | — | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | NFL | 11 | 0 | — | — | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | NCAA Women's Basketball | 12 | 10 | 61.7052 | 90.00% | 4.7296 | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | NCAA Men's Basketball | 12 | 11 | 31.1114 | 72.73% | 3.2932 | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | NFL | 12 | 8 | -18.2355 | 50.00% | 15.0248 | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | NBA | 12 | 7 | -32.0851 | 28.57% | 22.6993 | yes |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | NCAA Football | 12 | 8 | -40.2605 | 37.50% | 18.3447 | yes |

### Event type

| Strategy | Evidence | Event type | Evaluations | Settled | ROI % | Win rate | Reliable n≥5 |
|---|---|---|---:|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | full_game_moneyline | 34 | 0 | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | full_game_moneyline | 34 | 0 | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | full_game_moneyline | 34 | 0 | — | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | full_game_moneyline | 60 | 44 | -1.8307 | 59.09% | yes |

### Category and market-type coverage

`not_supplied` means the frozen artifact did not contain an explicit category/market-type field; no category is inferred from a ticker.

| Strategy | Evidence | Dimension | Value | Evaluations | Settled | ROI % | Reliable n≥5 |
|---|---|---|---|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | category | not_supplied | 34 | 0 | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | market_type | not_supplied | 34 | 0 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | category | not_supplied | 60 | 44 | — | no |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | market_type | not_supplied | 60 | 44 | — | no |

## Gate-configuration diagnostics

Gate pass rates describe decisions, not proof of profitability. Threshold changes require a new frozen strategy ID.

| Strategy | Evidence | Gates total | Average pass fraction | Failed gates |
|---|---|---|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 10 | 68.53% | {"EDGE_EV": 6, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 6} |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 10 | 64.41% | {"AGREEMENT": 14, "EDGE_EV": 6, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 6} |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 10 | 67.65% | {"AGREEMENT": 5, "EDGE_EV": 5, "INJURY_RISK": 34, "LIQUIDITY": 1, "LUCK_BAND": 34, "PROVENANCE": 26, "RISK_LIMITS": 5} |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 10 | 88.33% | {"AGREEMENT": 3, "EDGE_EV": 16, "LUCK_BAND": 35, "RISK_LIMITS": 16} |

## Source and execution-field audit

Missing exit/category/market fields are not inferred. `result_available_at` is settlement availability, not an exit fill.

| Strategy | Evidence | Evaluations | Entry price | Exit price | Exit time | Category | Market type |
|---|---|---:|---:|---:|---:|---:|---:|
| `SH-REPLAY-DEMO-BASE-V1` | kalshi_demo_archive | 34 | 34 | 0 | 0 | 0 | 0 |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | kalshi_demo_archive | 34 | 34 | 0 | 0 | 0 | 0 |
| `SH-REPLAY-DEMO-STRICT-V1` | kalshi_demo_archive | 34 | 34 | 0 | 0 | 0 | 0 |
| `SH-STRAT-005-walkforward-calibration-v1` | synthetic_fixture | 60 | 60 | 0 | 0 | 0 | 0 |

### Source timestamp review

Reference date for this frozen audit: `2026-12-28`.

| Source | Data through | Generated at | Status | Flags |
|---|---|---|---|---|
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/walkforward_results__sh-2e8d1b3cbbc0f872.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/result.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/walkforward_results__sh-8d51d1d7b9bdf1e6.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/walkforward_results__sh-47f167f82914f6b4.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/walkforward_results__sh-dc1136a545168378.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/result.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/walkforward_results__sh-353487865ce8dbbc.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/walkforward_results__sh-b9eca87eaa33d153.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/walkforward_results__sh-0924ebb0327102a0.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/walkforward_results__sh-5eb48db96013ca40.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/walkforward_results__sh-24bfe87f6d557406.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/result.json` | 2026-12-28T01:44:53Z | 1798422293.0 | OK | — |
| `research/arena-4262360a/generated/walkforward_results__sh-21f279a13761fff6.json` | 2027-02-27T19:00:00Z | 1803754800.0 | FLAGGED_FOR_REVIEW | data_through_after_research_reference_date, generated_at_after_research_reference_date |

## Existing gate-ablation evidence — no new run

**INSUFFICIENT_SAMPLE** — Only 0 actual settled picks with verified outcomes; 100 required before ablation conclusions or threshold proposals.

| Records | Settled picks | Verified outcomes | Synthetic/seed | Required settled picks |
|---:|---:|---:|---:|---:|
| 177 | 0 | 0 | 88 | 100 |

Source: `research/arena-4650fc18-gate-ablation/gate_ablation_result__sh-9fd297b77109ba09212b095c.json`; no threshold or gate was changed.


## Reproduce

```bash
python3 -m sh_4262360a.roi_analysis \
  --output-dir research/arena-demo-replay/roi
```

The command reads only the frozen JSON artifacts, recomputes all metrics, and writes `leaderboard.json`, `leaderboard.md`, and `manifest.json` under the output directory. Input and record hashes are recorded below for audit. Historical artifact inventory (including content-addressed duplicates) is in `manifest.json`; it is not repeated in the main tables.

## Canonical input fingerprints

| Source | Result SHA-256 | Records SHA-256 | Strategy SHA-256 |
|---|---|---|---|
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-BASE-V1/result.json` | `c0fe90395b4b2e5c…` | `43746cb2497a939c…` | `197a5e7e12adeb47…` |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-CONSERVATIVE-V1/result.json` | `59e490adb0ed85f3…` | `dc27f0528cf98eae…` | `b33a8806ca949204…` |
| `research/arena-demo-replay/strategies/SH-REPLAY-DEMO-STRICT-V1/result.json` | `e17771ecdf2ab1ab…` | `f3ff03f8bd1df0fd…` | `14e6802831001cb5…` |
| `research/arena-4262360a/generated/walkforward_results__sh-21f279a13761fff6.json` | `21f279a13761fff6…` | `081cd8e6b406eb99…` | `d8a842ed69743e76…` |

## Interpretation rules

- A zero-trade result is not a zero-ROI result; it is unranked.
- Negative synthetic ROI is retained as an unsuccessful experiment, not hidden or promoted as live evidence.
- Confidence intervals and EV diagnostics are descriptive; small samples do not establish statistical significance.
- No profitability, win-rate, drawdown, ROI, or composite ranking is claimed for verified DEMO trading without verified fills and settlements.
