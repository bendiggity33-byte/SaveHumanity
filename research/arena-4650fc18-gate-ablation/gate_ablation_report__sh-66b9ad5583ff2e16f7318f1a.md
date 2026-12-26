# GATE ABLATION & WALK-FORWARD RESEARCH — PAPER ONLY

**Status: INSUFFICIENT_SAMPLE**  
Source: `sqlite:data/savehumanity.db`  
Generated: 2026-12-26T21:19:20.720815Z  
Input SHA-256: `912a18083ad266ec1be12250c0b09132574321d9e0ca4a8f58eccf30b29ee814`

> **No orders were placed and no shared database was modified.** This report is research evidence, not a live trading signal.

## Evidence inventory

| Metric | Count |
|---|---:|
| Input records | 177 |
| Verified outcomes | 0 |
| Actual settled picks with verified outcomes | 0 |
| Records marked as picks | 12 |
| Provenance-approved records | 89 |
| Synthetic/seed-labelled records | 88 |
| Missing timestamps | 0 |
| Records linked to a trade | 10 |
| Closed/early-exit rows without a verified outcome | 1 |
| Recorded PnL without an actual settled pick | 1 |

**Reason:** Only 0 actual settled picks with verified outcomes; 100 required before ablation conclusions or threshold proposals.

## Method and safety boundaries

- Baseline: exactly ten distinct gates, at least 75% passed, and PROVENANCE + RISK_LIMITS passed.
- Each ablation drops one non-hard gate and requires the remaining nine gates; hard gates cannot be removed.
- Expanding-window folds are chronological. Test rows are never in their own training set.
- Decision log-loss uses model probability for selected records and market probability for non-selected records; it is a counterfactual calibration metric, not realised PnL.
- Paper PnL is separate from actual settled-pick PnL and uses approximate fees when no recorded PnL exists.
- No threshold is auto-applied. Any executable change requires a new frozen strategy ID and pre-registration.

## Result

**Insufficient evidence for a gate-ablation conclusion.** Descriptive diagnostics below are informational only; no trade or event-type ranking is promoted and no threshold is changed.

## Descriptive gate diagnostics (not a tuning result)

| Gate | Hard? | Pass n | Pass win rate | Fail n | Fail win rate | Pass−fail model LL |
|---|---|---:|---:|---:|---:|---:|
| AGREEMENT | False | 0 | None | 0 | None | None |
| CONCENTRATION | False | 0 | None | 0 | None | None |
| EDGE_EV | False | 0 | None | 0 | None | None |
| EDGE_VS_MARKET | False | 0 | None | 0 | None | None |
| EVENT_INTEGRITY | False | 0 | None | 0 | None | None |
| FRESHNESS | False | 0 | None | 0 | None | None |
| INJURY_RISK | False | 0 | None | 0 | None | None |
| LIQUIDITY | False | 0 | None | 0 | None | None |
| LUCK_BAND | False | 0 | None | 0 | None | None |
| PROVENANCE | True | 0 | None | 0 | None | None |
| RISK_LIMITS | True | 0 | None | 0 | None | None |
| SAMPLE_MC | False | 0 | None | 0 | None | None |

## Flagged for review / limitations

- No orders or shared database writes are performed.
- Counterfactual selections are not actual trades and use approximate fees unless recorded PnL is supplied.
- Descriptive gate statistics are not evidence for changing a frozen strategy.
- The repository's duplicate gate taxonomies must be reconciled before comparing G01…G10 labels with the canonical FRESHNESS…RISK_LIMITS names.
- A closed early exit with PnL but no verified outcome is not a settled pick.
- Synthetic fixtures are regression tests only and are never included in a live performance claim.

## Questions to answer before performance can improve

1. Obtain at least 100 actual settled picks with official verified outcomes, separated by strategy and event type.
2. Reconcile gate taxonomies and preserve the exact gate evidence used at decision time.
3. Measure fee and spread at executable fills, then repeat the same chronological folds.
4. Require effects to replicate across at least two folds before proposing a new frozen strategy ID.
