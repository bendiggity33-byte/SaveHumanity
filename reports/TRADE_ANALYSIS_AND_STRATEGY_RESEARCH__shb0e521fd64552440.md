# TRADE ANALYSIS & STRATEGY RESEARCH REPORT

Generated: 2026-12-29T04:24:37.073077+00:00  |  Trades in audit log: 0 (EXECUTED_DEMO=0, PAPER/dry-run=0)  |  Rejected/no-trade evaluations: 0

> DEMO ONLY. Paper records are simulations, never presented as executed trades. Limitations & unverified items: docs/limitations_and_flagged_review__sh511671696d86147b.md

## 1. Rankings — best/worst trades and event types (simple tables)

### Roi by event type
| Event type | n | Win rate | ROI | Profit USD |
|---|---|---|---|---|

### Best settled trades by ROI
| Ticker | Type | Entry USD | ROI | Result |
|---|---|---|---|---|

### Worst settled trades by ROI
| Ticker | Type | Entry USD | ROI | Result |
|---|---|---|---|---|

## 2. Validation-gate performance (out-of-sample)
| Gate | PASS n | PASS precision | FAIL n | FAIL win rate | Lift |
|---|---|---|---|---|---|
| — | 0 | — | 0 | — | No settled trades yet |

Walk-forward threshold check: `{'evaluated_on_n': 0, 'candidates': {0.6: {'n': 0, 'profit_usd': 0}, 0.7: {'n': 0, 'profit_usd': 0}, 0.75: {'n': 0, 'profit_usd': 0}, 0.8: {'n': 0, 'profit_usd': 0}, 0.9: {'n': 0, 'profit_usd': 0}}, 'best_threshold_oos': 0.6, 'warning': 'Descriptive only until n is large; promote via new preregistration + walk-forward, never in-sample.'}`

## 3. Every trade — reasoning (entries, exits, accept/reject)

_No evaluations recorded yet in this run. The pipeline writes one audit record per evaluated opportunity (accepted OR rejected) to data/processed/audit_log__*.jsonl._

## 4. Rejected opportunities — why we did NOT trade (kept for strategy testing)

## 5. Correlations & lessons learned
- Gate lift table (§2) is the primary correlation evidence: gates with PASS precision barely above FAIL win-rate add no information and are flagged by the self-improvement engine.
- Estimator disagreement vs outcome, rest/travel vs margin residual, and weather-revision latency are tracked in the price-time archive; see open questions.

## 6. Questions to answer to significantly increase performance
- Does estimator disagreement predict losses better than gate pass-rate alone? (needs >=100 settled demo trades)
- What is the measured rho between same-game player-prop legs, and does copula pricing beat naive-product pricing OOS?
- How many seconds after an NWS forecast revision does the Kalshi weather price reach its new level (reaction latency)?
- Is the 75% gate threshold optimal OOS, or does walk-forward evidence favour 70%/80%?
- Does pinning HCA to the measured home-win rate beat freely-fitted HCA out-of-sample (log-loss)?
- How large is the weather forecast-error sd by city/season, and does calibrating it improve weather-contract log-loss vs market?
- Do back-to-back / 3-in-4 / travel-distance adjustments improve estimator B log-loss, or are they already in the market price?
- Which injury-status changes (OUT->DOUBTFUL etc.) move prices >=$0.10, and how fast?
- For NFL/NCAAF, does player-prop empirical hit-rate (last-10) beat the normal-model probability OOS?
- Are sharp >=$0.10 jumps followed by reversal or continuation in the next hour? (price-time momentum vs overreaction)

## 7. Limitations
- See docs/limitations_and_flagged_review__sh511671696d86147b.md (tool limits, unverified endpoints/fees, demo-liquidity caveats). Flagged items do not block publication but block *staking* confidence until resolved.
