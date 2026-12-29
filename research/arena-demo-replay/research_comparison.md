# Multi-dimensional frozen-strategy research comparison

> READ-ONLY / PAPER-ONLY. No orders or verified demo fills. Each ranking is separate; no composite score or profitability claim is made.

Frozen strategies on identical prepared events. Trade rankings require settled paper trades; calibration rankings are post-run diagnostics over pre-event predictions, not verified out-of-sample calibration. No composite score is implied; small samples remain flagged.

## ROI ranking

_No eligible observations; strategy is explicitly unranked for this metric._

## Win-rate ranking

_No eligible observations; strategy is explicitly unranked for this metric._

## Final-probability Brier ranking (lower is better)

| Rank | Strategy | Brier | Settled paper trades | Prediction n | Small n |
|---:|---|---:|---:|---:|---|
| 1 | `SH-REPLAY-DEMO-BASE-V1` | 0.2352 | 0 | 34 | no |
| 2 | `SH-REPLAY-DEMO-CONSERVATIVE-V1` | 0.2618 | 0 | 34 | no |
| 3 | `SH-REPLAY-DEMO-STRICT-V1` | 0.2618 | 0 | 34 | no |

## Final-probability log-loss ranking (lower is better)

| Rank | Strategy | Log loss | Settled paper trades | Prediction n | Small n |
|---:|---|---:|---:|---:|---|
| 1 | `SH-REPLAY-DEMO-BASE-V1` | 0.6620 | 0 | 34 | no |
| 2 | `SH-REPLAY-DEMO-CONSERVATIVE-V1` | 0.7188 | 0 | 34 | no |
| 3 | `SH-REPLAY-DEMO-STRICT-V1` | 0.7188 | 0 | 34 | no |

## Maximum drawdown ranking (lower is better)

_No eligible observations; strategy is explicitly unranked for this metric._

## Average win/loss risk-reward ranking

_No eligible observations; strategy is explicitly unranked for this metric._

## Gate-configuration diagnostic

| Rank | Strategy | Average gates passed | Settled paper trades | Prediction n | Small n |
|---:|---|---:|---:|---:|---|
| 1 | `SH-REPLAY-DEMO-BASE-V1` | 68.53% | 0 | 34 | no |
| 2 | `SH-REPLAY-DEMO-STRICT-V1` | 67.65% | 0 | 34 | no |
| 3 | `SH-REPLAY-DEMO-CONSERVATIVE-V1` | 64.41% | 0 | 34 | no |

## Sport/category comparison (paper trades only)

| Strategy | League | Evaluations | Settled | Win rate | ROI % | Max DD $ | Risk/reward | Reliable n>=5 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `SH-REPLAY-DEMO-BASE-V1` | NBA | 22 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | NCAA Football | 1 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-BASE-V1` | NFL | 11 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | NBA | 22 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | NCAA Football | 1 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | NFL | 11 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | NBA | 22 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | NCAA Football | 1 | 0 | — | — | — | — | no |
| `SH-REPLAY-DEMO-STRICT-V1` | NFL | 11 | 0 | — | — | — | — | no |

## Timing and gate configuration

| Strategy | Median seconds to close | Median quote age hours | Average gates passed |
|---|---:|---:|---:|
| `SH-REPLAY-DEMO-BASE-V1` | 3440.0 | 0.001 | 68.53% |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | 3440.0 | 0.001 | 64.41% |
| `SH-REPLAY-DEMO-STRICT-V1` | 3440.0 | 0.001 | 67.65% |

## Execution evidence

| Strategy | Record class | Decisions | Evidence classes | Orders | Verified demo trades | Demo flags |
|---|---|---|---|---:|---:|---:|
| `SH-REPLAY-DEMO-BASE-V1` | paper | {'REJECT': 34} | kalshi_demo_archive | 0 | 0 | 0 |
| `SH-REPLAY-DEMO-CONSERVATIVE-V1` | paper | {'REJECT': 34} | kalshi_demo_archive | 0 | 0 | 0 |
| `SH-REPLAY-DEMO-STRICT-V1` | paper | {'REJECT': 34} | kalshi_demo_archive | 0 | 0 | 0 |

Calibration values are post-run diagnostics only. Archived DEMO quotes and official finals remain distinct; rejected counterfactuals never contribute trade PnL.
