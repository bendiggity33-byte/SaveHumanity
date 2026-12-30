# Controlled gate-threshold study (2026-12-30, session arena/e20c04a8)

Identical settled opportunities for every threshold: all settled
signals from the settlement replay (seed fixtures excluded),
1 contract at the recorded price held to settlement, NET of the
published Kalshi taker fee. CIs resample whole events (games),
so repeated signals on one game cannot manufacture significance.

Universe: **141 settled signals** across **24 events** (1798245921–1798525659 epoch).

## Threshold sweep — require ≥k of 10 gates passed

| k | n | games | win rate | net | staked (incl fees) | ROI | mean-net 95% clustered CI |
|---|---|---|---|---|---|---|---|
| ≥0 | 141 | 24 | 0.496 | $-3.93 | $73.93 | -5.3% | [-0.030, -0.025] |
| ≥1 | 141 | 24 | 0.496 | $-3.93 | $73.93 | -5.3% | [-0.030, -0.025] |
| ≥2 | 141 | 24 | 0.496 | $-3.93 | $73.93 | -5.3% | [-0.030, -0.025] |
| ≥3 | 141 | 24 | 0.496 | $-3.93 | $73.93 | -5.3% | [-0.030, -0.025] |
| ≥4 | 141 | 24 | 0.496 | $-3.93 | $73.93 | -5.3% | [-0.030, -0.025] |
| ≥5 | 141 | 24 | 0.496 | $-3.93 | $73.93 | -5.3% | [-0.030, -0.025] |
| ≥6 | 134 | 24 | 0.500 | $-3.43 | $70.43 | -4.9% | [-0.033, -0.018] |
| ≥7 | 102 | 24 | 0.490 | $-2.76 | $52.76 | -5.2% | [-0.086, +0.023] |
| ≥8 | 43 | 19 | 0.395 | $-1.12 | $18.12 | -6.2% | [-0.140, +0.126] |
| ≥9 | 12 | 11 | 0.333 | $+0.39 | $3.61 | +10.8% | [-0.189, +0.298] |
| ≥10 | 3 | 2 | 0.000 | $-0.79 | $0.79 | -100.0% | [-0.427, -0.180] |

## Stored decision vs threshold

| subset | n | games | win rate | net | staked (incl fees) | ROI | mean-net 95% clustered CI |
|---|---|---|---|---|---|---|---|
| stored BET | 18 | 16 | 0.278 | $-0.43 | $5.43 | -7.8% | [-0.209, +0.188] |

Stored BET count is **not** a pure ≥8-gate rule: 0 BET settled with <8 gates passed and 25 REJECT settled with ≥8 (other gates/overrides bind). The current production floor observed in the DB is ≥8/10 for executed BETs; the sweep above prices every alternative on identical opportunities.

## Chronological walk-forward (by signal ts, at stored-BET-like ≥8 and at ≥0)

| window | threshold | n | games | win rate | net | staked (incl fees) | ROI | mean-net 95% clustered CI |
|---|---|---|---|---|---|---|---|---|
| first half | ≥8 | 21 | 14 | 0.429 | $+1.02 | $7.98 | +12.8% | [-0.180, +0.272] |
| first half | ≥0 | 70 | 23 | 0.500 | $-1.57 | $36.57 | -4.3% | [-0.033, -0.006] |
| second half | ≥8 | 22 | 7 | 0.364 | $-2.14 | $10.14 | -21.1% | [-0.191, -0.002] |
| second half | ≥0 | 71 | 10 | 0.493 | $-2.36 | $37.36 | -6.3% | [-0.054, -0.023] |

## Per-gate contribution (all settled; pass vs fail subsets)

| gate | pass n | pass ROI | fail n | fail ROI |
|---|---|---|---|---|
| agreement | 104 | -5.5% | 37 | -4.8% |
| concentration | 141 | -5.3% | 0 | — |
| edge_ev | 29 | -9.7% | 112 | -4.7% |
| edge_vs_market | 96 | -4.3% | 45 | -7.8% |
| event_integrity | 141 | -5.3% | 0 | — |
| freshness | 141 | -5.3% | 0 | — |
| liquidity | 67 | -4.8% | 74 | -5.8% |
| provenance | 141 | -5.3% | 0 | — |
| risk_limits | 18 | -7.8% | 123 | -5.1% |
| sample_mc | 121 | -5.4% | 20 | -4.6% |

## Verdict

Best-ROI threshold by point estimate: **≥9** (ROI +10.8%, n=12, 11 games) — selected over 11 thresholds, so it carries selection bias by construction. Stored-BET counterfactual ROI is -7.8% (n=18).

Thresholds whose event-clustered 95% CI for mean net excludes zero (positive side): none.

No threshold is promoted on this evidence: the sample is small, thresholds were searched, and walk-forward halves must agree before any gate change is defensible. Actual demo-account ROI (fill-confirmed, fee-net) is reported separately in `reports/ACTUAL_ROI.md`; this study is counterfactual signal ROI, never blended with it.

Probability-basis honesty: legacy `signals.model_prob` is a market-anchored blend and is NOT used as an independent probability anywhere here. Basis-separated scoring lives in `reports/AUTHORITATIVE_RESEARCH_DASHBOARD.md`.

