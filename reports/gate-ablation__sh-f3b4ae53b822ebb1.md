# Gate Ablation Report

_Generated from 7 persisted candidate evaluations and 2 settled trades. Counterfactuals only — live thresholds change solely via a new pre-registration._

## Counterfactual ROI by gate-pass threshold (settled trades only)

| threshold | n_settled | demo_P&L | ROI |
|---|---|---|---|
| 70% | 2 | 17.58 | 0.9053 |
| 75% | 2 | 17.58 | 0.9053 |
| 80% | 2 | 17.58 | 0.9053 |
| 90% | 2 | 17.58 | 0.9053 |
| 100% | 0 | 0 | — |

## Per-gate association with wins (settled trades)

| gate | pass&win | pass&loss | fail&win | fail&loss |
|---|---|---|---|---|
| 1_freshness | 2 | 0 | 0 | 0 |
| 2_provenance_official | 2 | 0 | 0 | 0 |
| 3_simulation_edge | 1 | 0 | 1 | 0 |
| 4_estimator_agreement | 2 | 0 | 0 | 0 |
| 5_luck_band | 2 | 0 | 0 | 0 |
| 6_market_anchor | 2 | 0 | 0 | 0 |
| 7_injury_certainty | 1 | 0 | 1 | 0 |
| 9_correlation | 2 | 0 | 0 | 0 |
| 8_rest_travel | 2 | 0 | 0 | 0 |
| 10_risk_liquidity | 2 | 0 | 0 | 0 |

Candidates persisted: 7 unique games; allowed at 75%: 6.

**Small-n warning:** only 2 settled trades (<100). Ablation conclusions are provisional; do not change thresholds on this evidence.

## Out-of-sample log-loss by probability source (settled picks, home perspective)

| source | n | mean_log_loss (lower=better) |
|---|---|---|
| market | 2 | 0.6444 |
| A_team_rating | 2 | 0.566 |
| B_player_minutes | 2 | 0.4879 |
| blend | 2 | 0.526 |
| anchored | 2 | 0.56 |


## Anchored log-loss by league (settled picks)

| league | n | mean_log_loss |
|---|---|---|
| NBA | 2 | 0.56 |

Mean closing-line value: +3.00c over 2 settled picks (positive = took a better price than the close).
