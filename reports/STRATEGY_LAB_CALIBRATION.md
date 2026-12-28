# STRATEGY LAB — POINT-IN-TIME PROBABILITY CALIBRATION

_Run generated 2026-12-28T21:04:26.325308Z · PAPER_RESEARCH_ONLY_NO_ORDERS_

> **PAPER RESEARCH ONLY — NO ORDERS PLACED.** These metrics use archived Kalshi DEMO quotes and verified resolutions. They are not live fills, realized ROI, or proof of future profitability. Model probabilities are constructed only from quotes strictly before the resolution observation timestamp.

## Scope and provenance

- Resolved markets: **58**; development **40**, holdout **18**
- Archive SHA-256: `7e86b98498dae546e1f9ec0b15567bf39d73f63e5fd59eb15d3df904793b5fce`
- Resolutions SHA-256: `f43b58a343e07deb94fe3de6a48e289324d571356f27afaf79e1ed9fbc02cf99`
- Method: latest valid quote strictly before resolution; fixed probability bins; paired ticker bootstrap

## Calibration metrics

Brier and log loss are lower-is-better. Bias is mean predicted probability minus mean outcome. ECE uses fixed 0.1 bins.

| Model | Scope | n | Brier | Log loss | Accuracy | Bias | ECE |
|---|---|---:|---:|---:|---:|---:|---:|
| market_baseline | development | 40 | 0.2018 | 0.5907 | 0.7500 | -0.0005 | 0.1060 |
| market_baseline | holdout | 18 | 0.1722 | 0.5211 | 0.8333 | 0.0392 | 0.2086 |
| momentum_blend | development | 40 | 0.2007 | 0.5866 | 0.7500 | -0.0011 | 0.1016 |
| momentum_blend | holdout | 17 | 0.1789 | 0.5435 | 0.8235 | 0.0399 | 0.2175 |
| momentum_short | development | 40 | 0.2018 | 0.5907 | 0.7500 | -0.0005 | 0.1061 |
| momentum_short | holdout | 17 | 0.1819 | 0.5503 | 0.8235 | 0.0409 | 0.2197 |
| reversion_blend | development | 40 | 0.2033 | 0.5953 | 0.7500 | 0.0001 | 0.1091 |
| reversion_blend | holdout | 17 | 0.1861 | 0.5601 | 0.8235 | 0.0436 | 0.2236 |
| reversion_short | development | 40 | 0.2018 | 0.5908 | 0.7500 | -0.0005 | 0.1059 |
| reversion_short | holdout | 17 | 0.1828 | 0.5525 | 0.8235 | 0.0426 | 0.2215 |

## Paired holdout comparisons

Negative deltas favor the model. Bootstrap intervals are not claimed; probabilities are seeded paired-ticker bootstrap diagnostics.

| Model | Paired n | Log-loss delta | Brier delta | P(log loss improves) | P(Brier improves) |
|---|---:|---:|---:|---:|---:|
| momentum_short | 17 | -0.0011 | -0.0004 | 0.6140 | 0.6360 |
| momentum_blend | 17 | -0.0079 | -0.0035 | 0.9000 | 0.9440 |
| reversion_short | 17 | 0.0011 | 0.0005 | 0.2730 | 0.2510 |
| reversion_blend | 17 | 0.0087 | 0.0037 | 0.0900 | 0.0530 |

## Limitations

Archived DEMO quotes and small chronological samples; not live fills or realized ROI.

The holdout is chronological and small. Do not select a live strategy from calibration alone; require independent out-of-sample and authorized DEMO reconciliation.
