# SUGGESTIONS & CHANGE LOG

Suggestions are generated from trade history, tested in-sample, and marked keep/prune.
Out-of-sample confirmation runs in the scheduled workflow before a change is promoted.

| Suggestion | Status | Rationale | Test verdict |
|------------|--------|-----------|--------------|
| Tighten or re-threshold gate 'data_freshness_provenance' (fails most often: 32x) | implemented-candidate | Most-failed gate is the binding constraint on trade flow. | keep |
| Remove or down-weight event type 'sports_full_game' (ROI -20.1%) | implemented-candidate | Negative ROI after fees over >= 3 trades. | keep |

## Implemented changes

- Tighten or re-threshold gate 'data_freshness_provenance' (fails most often: 32x) — promoted for out-of-sample validation.
- Remove or down-weight event type 'sports_full_game' (ROI -20.1%) — promoted for out-of-sample validation.
