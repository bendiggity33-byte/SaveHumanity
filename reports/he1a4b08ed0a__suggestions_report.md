# SUGGESTIONS & CHANGE LOG

Suggestions are generated from trade history, tested in-sample, and marked keep/prune.
Out-of-sample confirmation runs in the scheduled workflow before a change is promoted.

| Suggestion | Status | Rationale | Test verdict |
|------------|--------|-----------|--------------|
| Tighten or re-threshold gate 'estimator_agreement' (fails most often: 37x) | implemented-candidate | Most-failed gate is the binding constraint on trade flow. | keep |
| Remove or down-weight event type 'sports_full_game' (ROI -13.6%) | implemented-candidate | Negative ROI after fees over >= 3 trades. | keep |

## Implemented changes

- Tighten or re-threshold gate 'estimator_agreement' (fails most often: 37x) — promoted for out-of-sample validation.
- Remove or down-weight event type 'sports_full_game' (ROI -13.6%) — promoted for out-of-sample validation.
