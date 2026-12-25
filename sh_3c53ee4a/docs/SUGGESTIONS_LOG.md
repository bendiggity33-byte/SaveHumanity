# Suggestions & changes log (self-improvement review surface)

## Standing improvement backlog (each = falsifiable experiment)
Maintained in code at `savehumanity/engine/self_improve.py::STANDING_IDEAS`:
- IMP-01 Calibrate Kalshi fee model vs realised demo fills (≥30 fills, refit if |err|>15%).
- IMP-02 ROI by gate-pass band (8/10 vs 10/10); raise threshold if 8/10 band ≤0 at n≥20.
- IMP-03 Weather revision→price lag measurement joining NWS diffs to ticks.
- IMP-04 Injury minutes redistribution validation (sim vs actual prop means).
- IMP-05 Closing-line value as promotion KPI per strategy.

## Evidence-backed auto-suggestions
Generated weekly by `sh_3c53ee4a_backtest_self_improve.yml` from settled
records (ablation + OOS log-loss). Latest sandbox fixture run:
`data/runtime/last_suggestions.json` (fixture evidence only — labelled).

## Change history (this session, 2026-12-25)
- 21:2xZ Preregistrations frozen (3 strategies) then re-frozen once (pre-first-bet)
  to add G7 to mandatory gates after fixture testing showed an Out-player prop
  could otherwise reach 8/10. Hash-verification tests cover the registry.
- 21:3xZ Parlay copula sign bug found by fixture run (correlated < naive under
  positive ρ) → fixed threshold to Φ⁻¹(1−p) + proper common-factor copula;
  regression-covered by price_parlay test asserting both prices present.
- 21:3xZ Prop disagreement redefined: gated disagreement is now between two
  independent prop estimators (last-10 form vs full-log baseline); sim-vs-market
  gap reported separately as edge info (gating on it would punish edge itself).

## Reviewer actions requested
1. Run `sh_3c53ee4a_auth_check.yml` once; confirm demo keys/secrets exist.
2. Confirm F10 (75% floor interpretation) and F5 mapping approach.
3. Integration agent (#5): fold this pack's verified outputs into canonical
   dashboard/master-links after review; resolve F9 Pages publishing.
