# SUGGESTIONS & CHANGE LOG

Suggestions are generated from trade history, tested in-sample, and marked keep/prune.
Out-of-sample confirmation runs in the scheduled workflow before a change is promoted.

| Suggestion | Status | Rationale | Test verdict |
|------------|--------|-----------|--------------|
| Tighten or re-threshold gate 'market_liquidity' (fails most often: 27x) | implemented-candidate | Most-failed gate is the binding constraint on trade flow. | keep |

## Implemented changes

- Tighten or re-threshold gate 'market_liquidity' (fails most often: 27x) — promoted for out-of-sample validation.
