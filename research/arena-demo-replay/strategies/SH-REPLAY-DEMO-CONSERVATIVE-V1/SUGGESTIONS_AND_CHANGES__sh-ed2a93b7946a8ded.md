# SUGGESTIONS & CHANGE LOG

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests only. Archived Kalshi DEMO quotes are not official statistics or verified fills; official-final paper settlements are reported separately. Verified-demo performance is zero in this harness because it places no orders.

Strategy: `SH-REPLAY-DEMO-CONSERVATIVE-V1`
Pre-registration SHA-256: `b33a8806ca949204b737b5ffe70567e2ca39b7d1aba0c17755a6d1ba0b78fb3a`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 34, 'first_bad_seq': None}**

Frozen strategy specs are never edited in place. A changed threshold requires a new strategy_id and a new pre-registration hash.

| Suggestion | Rationale | Status | Experiment result |
|---|---|---|---|
| Collect more out-of-sample events before changing thresholds | only 0 settled paper trades; threshold tuning now would overfit | proposed | not promoted; frozen specs unchanged |
| Investigate repeated LUCK_BAND rejection before loosening any gate | LUCK_BAND blocked 34 evaluation(s); improve data/calibration or reject the edge | proposed | no gate relaxation applied |

## Implemented in this harness

- Chronological walk-forward evaluation with prior-only market-anchor calibration.
- Two estimators with disagreement as the headline confidence signal and pinned home-win-rate HCA.
- Ten gates per event, ≥75% threshold, provenance/risk hard vetoes, and full rejection reasoning.
- Standardized 1-unit confidence tiers with a hard one-unit cap and contract-notional check.
- Pre-registration hashes, pre-outcome pick hashes, tamper-evident ledger verification, and idempotency keys.
- Separate paper/synthetic and verified-demo performance surfaces; no order-sending code path.
- Rankings, open questions, weather event study, price-time analysis, and manual-review limitations.
