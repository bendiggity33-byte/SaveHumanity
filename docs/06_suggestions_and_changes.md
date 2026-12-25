# 06 — Suggestions, experiments & change log (self-improvement)

**Rules:** (1) Every suggestion lists its evidence (n, lift/ROI) or says
INSUFFICIENT_DATA. (2) A gate/idea is removed only with n≥20 settled per bucket
and negative lift. (3) Any threshold/estimator change = new preregistration
version for that strategy + a row below. (4) Rejected-trade counterfactuals are
always tracked — otherwise gate removal debates are unfalsifiable.

## Current proposals (auto-generated each run → `out/suggestions.json`, dashboard)
- **S-001 (refine G05):** evaluate luck z for the team the *trade side* leans
  on, not only the home team. Evidence: sample T-001 leans away while home-team
  luck failed. Status: PROPOSED, implement with next prereg v2.
- **S-002 (G09 calibration):** after 30 settled/event-type, switch market-prior
  from na/50-50 to measured OOS log-loss weights. Status: WAITING_FOR_DATA.
- **S-003 (prop DNP guard):** before STRAT-C first bet, read each series'
  DNP/PROT terms and encode them as a G06 sub-check. Status: REQUIRED_BEFORE_BET.
- **S-004 (weather STRAT-D candidate):** test revision→price lag rule
  (docs/04) on collected ticks before pre-registering. Status: RESEARCH.

## Change log
| Date (UTC) | Change | Evidence | Approved by |
|---|---|---|---|
| 2026-12-25 | Initial system: STRAT-A/B/C preregistered v1 (frozen, sha256 published); 10 gates; 1-unit sizing; hash-chain ledger; sample pipeline verified (17 tests) | tests + sample run | session arena/ea3c7a92-savehumanity |
