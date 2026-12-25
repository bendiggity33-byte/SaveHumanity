# SUGGESTIONS & CHANGE LOG

_Generated 2026-12-25 21:41:38Z UTC. Source labels in DB: ['SEED_SYNTHETIC']._

> **DATA PROVENANCE: SYNTHETIC SEED** — fictional teams/players/prices. Projections only; never bettable.

Implemented improvements are pre-registered per strategy; rejected ideas stay here with their experiment result so they are not re-tried blindly.
| ID | Suggestion | Rationale | Status | Experiment result |
|---|---|---|---|---|
| 1 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 2 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 3 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 4 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 5 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |
| 6 | Collect more out-of-sample games before tuning thresholds | only n=0 OOS predictions; tuning now would overfit | proposed | — |

## Implemented in v1
- 10 validation gates/signal, >=75% + hard-gate rule, every rejection logged with failing gates.
- Two independent estimators; disagreement is the headline confidence signal; 1-unit ladder de-stakes on disagreement.
- Pinned HCA from measured home-win rate; luck z-score refusal band; rest/B2B/3-in-4 + travel fatigue.
- Injury minutes redistribution + win-prob swing; injury diffing with revision/retrieval times on the Injuries page.
- Tamper-evident hash-chained ledger; picks hashed before tip; pre-registration frozen per strategy.
- Parlays priced at joint simulated probability with naive product printed beside (measured rho).
- Market-anchored prior weighted by measured OOS log-loss; calibration table tracked.
- Projection vs bet dashboard surfaces physically separated; bets surface shows gated trades only.
