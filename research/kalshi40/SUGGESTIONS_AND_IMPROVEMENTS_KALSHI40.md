# SUGGESTIONS & IMPROVEMENTS — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T07:29:21Z

Every entry states the proposal, what was measured, and whether it was
implemented. Defects found by measurement are recorded alongside
improvements — a system that hides its own failures cannot improve.

| ID | Area | Proposal | Evidence / result | Status |
|---|---|---|---|---|

| D-40-01 | Fee accounting | Fee must be amortised at a realistic order size | First dry run charged cent-rounded single-contract fees (~$0.02/contract at a 2¢ price, ~20× too high). Fixed: `execution.effective_fee_per_contract` amortises at 100 contracts. | implemented |
| D-40-02 | Horizon definition | An observation count is not a holding period | A nominal '5 quotes later' exit had a median 6,755 s hold. Fixed: every horizon now carries a wall-clock cap (`HORIZON_MAX_HOLD_S`). | implemented |
| D-40-03 | Gate ladder | A single global ladder cannot gate settlement strategies | JUMP_SIZE/JUMP_Z forced settlement strategies to zero trades at k>=3. Fixed: per-family ladders (`gates.LADDERS`). | implemented |
| S-40-01 | Strategy | Maker-only entries priced off printed fills | Would remove half the spread. Not yet modelled: needs a fill rule that only credits a maker fill when a print occurs at or through the posted price. | proposed |
| S-40-02 | Data | Expand the resolved-market set | Settlement is the only family with a positive surface, but only 390 markets are resolved. Every future live cycle should resolve-and-archive more markets. | proposed |
| S-40-03 | Method | Report a deflated Sharpe for the whole roster | With many configurations tested, the leaderboard's adjusted p-value is a first-order guard but not a full multiple-testing correction. A deflated Sharpe across the roster would be stricter. | proposed |
| S-40-04 | Method | Retire the horizon families after a larger sample | Both momentum and reversion lose on identical events; only the cost of trading differs. If a larger sample confirms this, they become a permanent negative control rather than active strategies. | proposed |

## Ranking of the improvements still open

| Priority | Proposal | Why it ranks here |
|---|---|---|
| 1 | S-40-01 maker entries | Directly halves the dominant cost; the only change with a plausible path to a positive horizon strategy |
| 2 | S-40-02 more resolved markets | Settlement is the only positive family and its sample is the binding constraint |
| 3 | S-40-03 deflated Sharpe | Guards against the exact failure mode this project has suffered from (many configs, one lucky winner) |
| 4 | S-40-04 retire horizon families | Housekeeping once the sample is large enough |


## Current champion

`K40-MAKER-FLOW-H5` — ROI -1.8%, out-of-sample
-2.2%, 2670 trades,
p=1.000. Champion status is provisional: it is
recomputed from the leaderboard on every run and the strategy must keep its
sign out-of-sample to hold it.

