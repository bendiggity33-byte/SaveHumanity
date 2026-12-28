# GATE ABLATION & 1-UNIT STAKING — sh2622c46a

- Session: `sh2622c46a` (claim #213, branch `arena/2622c46a-savehumanity`) | Generated (UTC): 2026-12-28T00:37:13.048220+00:00 | Today (user tz): 2026-12-28
- Source DB (read-only): `data/savehumanity.db` sha256 `58740ad5eca7995e8145797b…` | Ledger verify: `{'ok': True, 'entries': 647, 'first_bad_seq': None, 'reason': ''}`
- Kalshi: DEMO only. Live probe present: False (sandbox egress blocked; see Limitations)
- Labels: SEED = synthetic fixture (never performance) · DEMO = Kalshi demo account · PROBE = Actions-fetched live snapshot


## Canonical 10-gate catalogues (per event)
- sports profile: freshness, provenance, edge_ev, agreement, luck_band, sample_mc, injury_risk, liquidity, concentration, risk_limits
- market_slate profile: freshness, provenance, edge_vs_market, edge_ev, agreement, sample_mc, liquidity, event_integrity, concentration, risk_limits
- Rule: exactly 10 weighted gates, ≥75% pass (≥8/10), hard gates PROVENANCE + RISK_LIMITS. NA/incomplete never shrinks the denominator.

## Gate pass rates + blocking power (dropped-gate counterfactual)

| Gate key | Signals evaluated | Passes | Pass rate | Blocking (flips if dropped*) |
| --- | --- | --- | --- | --- |
| risk_limits | 193 | 42 | 0.218 | 56 |
| edge_ev | 193 | 59 | 0.306 | 0 |
| provenance | 193 | 89 | 0.461 | 30 |
| liquidity | 193 | 91 | 0.472 | 0 |
| agreement | 193 | 130 | 0.674 | 0 |
| edge_vs_market | 89 | 67 | 0.753 | 0 |
| freshness | 193 | 170 | 0.881 | 0 |
| luck_band | 104 | 104 | 1.000 | 0 |
| sample_mc | 193 | 193 | 1.000 | 0 |
| injury_risk | 104 | 104 | 1.000 | 0 |
| concentration | 193 | 193 | 1.000 | 0 |
| event_integrity | 89 | 89 | 1.000 | 0 |

_*Counterfactual only: dropping a gate from the denominator of that single signal. Blanket gate removal is NOT recommended — hard gates are never droppable._

## Threshold counterfactual (BET-eligible signals; hard gates always on)

| Threshold | BET-eligible signals |
| --- | --- |
| 75% (≥8/10) | 12 |
| 80% (≥8/10) | 12 |
| 90% (≥9/10) | 8 |
| 100% (10/10) | 1 |

## Compliance recomputation
- Stored decisions: 193 signals; recomputation mismatches: 0.


## Standardized 1-unit confidence staking — distribution on stored signals

- Tier counts (local mirror of canonical ladder, test cross-checked): {'None': 115, 'Low': 78}
- High 1.00u (disagreement≤0.03 & EV≥$0.05) · Medium 0.50u (≤0.08 & EV≥$0.02) · Low 0.25u (EV>0) · None 0u. 1 unit = $10 (1% of $1,000 demo bankroll). Kelly is a cross-check only.

## Staking Monte Carlo (SIZING study — not performance)
Bootstrap resamples of the stored BET signals; outcomes Bernoulli(true_p). `market` mode = model has zero skill (true p = market price) — the honest null. Identical outcome streams across strategies per path; seed=2622; 800 paths × 50 bets.

### true_p = blend50

| Strategy | Mean final $ | Median $ | P5 $ | P95 $ | P(final≤50% bank) | Mean ROI |
| --- | --- | --- | --- | --- | --- | --- |
| tiered | 1066.4 | 1029.81 | 966.51 | 1251.29 | 0.0 | 0.0664 |
| flat025 | 1066.4 | 1029.81 | 966.51 | 1251.29 | 0.0 | 0.0664 |
| flat100 | 1267.68 | 1130.21 | 862.97 | 2009.7 | 0.0 | 0.2677 |
### true_p = market

| Strategy | Mean final $ | Median $ | P5 $ | P95 $ | P(final≤50% bank) | Mean ROI |
| --- | --- | --- | --- | --- | --- | --- |
| tiered | 975.53 | 974.62 | 939.92 | 1015.38 | 0.0 | -0.0245 |
| flat025 | 975.53 | 974.62 | 939.92 | 1015.38 | 0.0 | -0.0245 |
| flat100 | 899.39 | 898.18 | 751.4 | 1065.85 | 0.0 | -0.1006 |
### true_p = model

| Strategy | Mean final $ | Median $ | P5 $ | P95 $ | P(final≤50% bank) | Mean ROI |
| --- | --- | --- | --- | --- | --- | --- |
| tiered | 1161.82 | 1150.19 | 996.71 | 1397.83 | 0.0 | 0.1618 |
| flat025 | 1161.82 | 1150.19 | 996.71 | 1397.83 | 0.0 | 0.1618 |
| flat100 | 1654.15 | 1609.04 | 989.61 | 2599.81 | 0.0 | 0.6541 |

_Reading: under `market` truth every EV-filtered strategy must bleed fees; tiering only changes variance/bleed speed. Under `model`/`blend50` truth, flat-1.00 has the highest mean but the widest left tail (P5), while tiered/flat-0.25 are identical here — see degeneracy note below. Which truth holds is unknowable until verified OOS outcomes exist (n=0). Standardize on the tiered 1-unit ladder as the risk policy; do not tune tiers on this MC._

**Degeneracy finding (important):** all 12 stored BET signals — and in fact all 193 signals — tier as Low (0.25u) or None (0u); zero reach Medium/High. Among EV>0 signals the minimum parsed disagreement is 0.062, and the only 9 signals with disagreement ≤0.08 have EV≈$0.004 (< the $0.02 Medium EV floor). The High/Medium rungs are unreachable with the current estimator pair on this snapshot, so 'standardized 1-unit staking' currently operates as a flat 0.25-unit policy. Either the disagreement thresholds (0.03/0.08) or the estimators must change — with OOS outcomes, not by fiat — before tiering can differentiate._
