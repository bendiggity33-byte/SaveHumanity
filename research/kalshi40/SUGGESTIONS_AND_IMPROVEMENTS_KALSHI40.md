# SUGGESTIONS & IMPROVEMENTS — Kalshi 4.0

**Session:** `arena/e666cf7e-savehumanity`  ·  **Generated:** 2026-12-28T21:11:48Z

Every entry states the proposal, what was measured, and whether it was
implemented. Defects found by measurement are recorded alongside
improvements — a system that hides its own failures cannot improve.

| ID | Area | Proposal | Evidence / result | Status |
|---|---|---|---|---|

| D-40-01 | Fee accounting | Fee must be amortised at a realistic order size | First dry run charged cent-rounded single-contract fees (~$0.02/contract at a 2¢ price, ~20× too high). Fixed: `execution.effective_fee_per_contract` amortises at 100 contracts. | implemented |
| D-40-02 | Horizon definition | An observation count is not a holding period | A nominal '5 quotes later' exit had a median 6,755 s hold. Fixed: every horizon now carries a wall-clock cap (`HORIZON_MAX_HOLD_S`). | implemented |
| D-40-03 | Gate ladder | A single global ladder cannot gate settlement strategies | JUMP_SIZE/JUMP_Z forced settlement strategies to zero trades at k>=3. Fixed: per-family ladders (`gates.LADDERS`). | implemented |
| S-40-01 | Strategy | Maker entries *and exits* priced off printed fills, then stress-tested | Implemented: passive exits rest at the far side and fill only on a print at/through the posted price; the 3 passive round-trip strategies are profitable only at zero cost and fail the canonical fee/adverse stresses, and fail again once a queue gate is paired with one adverse tick (§4d, `stress_fragile`). Remainder: read-only fee probe implemented (`kalshi40/demo_probe.py` + manual-dispatch workflow) aggregating demo orders/fills fee fields; not yet run — needs Actions secrets. Until `research/kalshi40/demo_fee_probe.json` lands, the 0.00 maker fee stays an assumption. | implemented (core); fee verification open |
| S-40-02 | Data | Expand the resolved-market set | Collector implemented (session 4): `kalshi40/live_collect.py` + scheduled workflow `kalshi40-live-collect.yml` append open-market quotes, resolutions and public trades to the loader's existing files. It has not run yet — first Actions dispatch is pending; until collected rows commit back, only 390 markets are resolved and 99 of them have no quotes at all. | collector implemented; awaiting Actions runs |
| S-40-03 | Method | Report a deflated Sharpe for the whole roster | Implemented (§4e): event-level deflated Sharpe over N=366 searched configurations (ladder levels + sweeps). 0 of 21 ranked hypotheses survive DSR>=0.95. | implemented |
| S-40-04 | Method | Queue-position (depth-aware) fill model | Implemented (core, execution x4): passive fills require cumulative volume at/through the posted price to clear an assumed queue ahead (25/100/400 contracts; §4d). Queue is inferred from print volume — the archive has no book depth — and queue rows change the traded set by construction, so they are not trade-for-trade comparable with fee/adverse rows. Remainder: verify against live demo book depth. | implemented (core); live-depth verification open |
| S-40-05 | Method | Retire the horizon families after a larger sample | Both momentum and reversion lose on identical events; only the cost of trading differs. If a larger sample confirms this, they become a permanent negative control rather than active strategies. | proposed |

## Ranking of the improvements still open

| Priority | Proposal | Why it ranks here |
|---|---|---|
| 1 | S-40-02 more resolved markets | Settlement is the only positive family and its sample is the binding constraint |
| 2 | S-40-01 remainder: verify maker fee on the demo API | The whole §4d matrix hinges on an assumed 0.00 maker fee |
| 3 | S-40-04 remainder: verify queue model vs live depth | Queue is inferred from print volume; the archive has no book sizes |
| 4 | S-40-05 retire horizon families | Housekeeping once the sample is large enough |


## Current champion

`K40-MAKER2-REV-H5` — ROI +3.9%, out-of-sample
+4.0%, 720 trades,
p=0.000. Champion status is provisional: it is
recomputed from the leaderboard on every run and the strategy must keep its
sign out-of-sample to hold it.

