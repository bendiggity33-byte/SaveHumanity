# SUGGESTIONS & CHANGE LOG

<<<<<<<< HEAD:reports/snapshots/SUGGESTIONS_AND_CHANGES__sh-42fb966fc1a9f502.md
_Generated 2026-12-25 22:23:18Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
========
_Generated 2026-12-25 22:19:13Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._
>>>>>>>> origin/main:reports/snapshots/SUGGESTIONS_AND_CHANGES__sh-ebe5548e74799e86.md

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Implemented improvements are pre-registered per strategy; rejected ideas stay here with their experiment result so they are not re-tried blindly.
| ID | Suggestion | Rationale | Status | Experiment result |
|---|---|---|---|---|
| 1 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |

## Implemented in v1
- 10 validation gates/signal, >=75% + hard-gate rule, every rejection logged with failing gates.
- Two independent estimators; disagreement is the headline confidence signal; 1-unit ladder de-stakes on disagreement.
- Pinned HCA from measured home-win rate; luck z-score refusal band; rest/B2B/3-in-4 + travel fatigue.
- Injury minutes redistribution + win-prob swing; injury diffing with revision/retrieval times on the Injuries page.
- Tamper-evident hash-chained ledger; picks hashed before tip; pre-registration frozen per strategy.
- Parlays priced at joint simulated probability with naive product printed beside (measured rho).
- Market-anchored prior weighted by measured OOS log-loss; calibration table tracked.
- Projection vs bet dashboard surfaces physically separated; bets surface shows gated trades only.
