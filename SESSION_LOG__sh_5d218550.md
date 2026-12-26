# SESSION LOG — arena/5d218550-savehumanity (2026-12-26)

Session: arena/5d218550-savehumanity (branch arena/5d218550-savehumanity, base 6469fa1)
Claim issue: #130 ([CLAIM] 1-unit confidence staking standardization study, read-only)
Scope discipline: READ-ONLY session-scoped files; no shared outputs (master links, registry,
dashboard, DB, canonical package, reports/ other sessions' trees, workflows) were modified.

## Task (this session)
Look into standardizing bets to a "1 unit confidence level" betting system based on simulation
results per event: the v2 standardized ladder (High/Medium/Low/None), its behavior across the
current slate of 27 events (NBA/NFL/NCAAF/NCAA-WB), per-league summaries, gate-vs-EV
divergence governance finding, rankings, and open questions for the owner.

## Verification performed
- Ran the analysis script against the committed artifacts; 12/12 unit tests pass
  (`python3 -m pytest tests/sh_5d218550__test_staking_standardization.py` in an ephemeral venv;
  pytest is not in the system pip for this image — see LIMITATIONS note L2).
- Cross-checked EV math: `p - c - fee·c·(1-c)` with fee=0.07 matches the stored
  `gate_evaluations.json` EV to ~2 decimals (e.g. ESPN-401910189: stored -0.0574 vs
  recomputed -0.0574 with price $0.43; sim JSON expected_value == gate expected_value).
- Cross-checked kelly math vs the staking module formula (fees only affect EV, not Kelly).
- Identical totals reproduced across two runs; JSON sidecar is deterministic per input.

## Findings (see report)
1. The v2 1-unit ladder is conservative by design: High tier fires for 2/27 events
   (NCAAF-26DEC26JMUPITT-PITT with disagreement 0.022, NCAAF-26DEC28DUKEARIZ-DUKE with 0.001);
   Medium tier never fires (0/27); Low tier 9/27 (33%); None 16/27 (59%).
2. Slate-wide metrics: mean EV $-0.0135/contract, median $-0.0364, 11/27 EV>0,
   mean disagreement 0.186, 48.1% TRADE decision, mean gate fraction 0.748 (just under the 0.75 bar).
3. Governance finding: 4 of 27 gate-allowed (≥75%) events have EV ≤ $0 (NBA, NFL, NCAAF). With 10
   gates, a single failed expected_value_edge gate passes the 75% fraction rule. Logged with a
   recommended fix (make expected_value_edge a HARD gate) — NOT applied here; the governance
   owner (canonical claims #122/#123) owns the change.
4. Side asymmetry: sim JSON (blend_win_prob on the yes-side) and gate JSON (model_prob on the
   traded side) evaluate opposite sides for some events (e.g. 1 - 0.226 = 0.774). All derived
   numbers use the gate JSON side consistently; flagged for the integration owner.
5. Expected PnL across slate (notional, uncorrelated, 1 unit = $10): $18.40 over 4.25 units at risk.
6. Kelly > 0.35 cross-check fires for 1/27 events only (the LSU NCAA WB event, Kelly 0.739,
   flagged); the standardized cap is by design; the ladder never beats 1.0 unit.
7. Per-league: NBA 100% TRADE rate with 100% TRADE&EV≤0 (0/2 EV>0); NFL 56% TRADE, 11% TRADE&EV≤0;
   NCAAF 40% TRADE, 7% TRADE&EV≤0; NCAA-WB 0% TRADE (Luck band fail).

## Irregularities / notes
- pytest unavailable in system python (PEP 668); used ephemeral venv (removed after run).
- The slate's mean gate fraction is 0.748 (just below the 0.75 hard bar) — 13/27 gate-allowed;
  the median gate fraction is too close to the bar to distinguish confident trades.

## Extension (2026-12-26, same session)
- v1 integer ladder vs v2 standardized ladder per event (mean 1.81 -> 0.157 across the slate; v1 max 5, v2 hard cap 1.0).
- Hard-gate counterfactual: 13 -> 9 TRADE decisions if EV<=0 were a hard no-trade; flipped events carry 0.00 units under the standardized ladder (audit-trail flag, not staked-exposure change).
- 15/15 unit tests pass (ephemeral venv).

## Files touched (all session-scoped; no shared outputs modified)
- sh_5d218550__staking_standardization.py (analysis script)
- reports/sh_5d218550__staking_standardization.md (main report)
- data/sh_5d218550__staking_standardization.json (machine-readable summary)
- tests/sh_5d218550__test_staking_standardization.py (12 tests)
- SESSION_LOG__sh_5d218550.md (this file)

## Suggested next steps (for the owner / future sessions)
1. Apply the governance fix: make expected_value_edge a HARD gate (or require EV > min_edge_prob
   as a precondition to TRADE) — see REPORT Governance finding.
2. Decide on per-league tier thresholds; NFL and NCAAF ladders are both conservative but for
   different reasons (NFL: odds clustering; NCAAF: 15/27 of the slate).
3. Re-run this study nightly after settlement; it currently uses the last committed slate.
4. Owner review: sim-vs-gate side asymmetry handling in the canonical ingest.

## Done / verification
- Tests pass (12/12). Report + JSON generated and committed. Claim issue #130 left open for review.
