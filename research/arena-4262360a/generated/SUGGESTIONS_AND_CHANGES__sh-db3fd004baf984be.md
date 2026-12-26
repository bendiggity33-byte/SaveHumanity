# SUGGESTIONS & CHANGE LOG

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests, not official statistics, live quotes, verified demo fills, or evidence of profitable betting. Verified-demo performance is reported separately and is zero in this harness.

Strategy: `SH-STRAT-005-walkforward-calibration-v1`
Pre-registration SHA-256: `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 104, 'first_bad_seq': None}**

Frozen strategy specs are never edited in place. A changed threshold requires a new strategy_id and a new pre-registration hash.

| Suggestion | Rationale | Status | Experiment result |
|---|---|---|---|
| Investigate repeated EDGE_EV rejection before loosening any gate | EDGE_EV blocked 16 evaluation(s); improve data/calibration or reject the edge | proposed | no gate relaxation applied |
| Prune the losing variant only after a held-out confirmation | paper ROI=-1.83% on 44 trades; synthetic results are not live evidence | proposed | awaiting out-of-sample confirmation |

## Implemented in this harness

- Chronological walk-forward evaluation with prior-only market-anchor calibration.
- Two estimators with disagreement as the headline confidence signal and pinned home-win-rate HCA.
- Ten gates per event, ≥75% threshold, provenance/risk hard vetoes, and full rejection reasoning.
- Standardized 1-unit confidence tiers with a hard one-unit cap and contract-notional check.
- Pre-registration hashes, pre-outcome pick hashes, tamper-evident ledger verification, and idempotency keys.
- Separate paper/synthetic and verified-demo performance surfaces; no order-sending code path.
- Rankings, open questions, weather event study, price-time analysis, and manual-review limitations.
