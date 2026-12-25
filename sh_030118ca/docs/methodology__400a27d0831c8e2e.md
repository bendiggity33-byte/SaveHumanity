# sh_030118ca — Scientific method for the full-game simulation hypothesis

**Session:** arena-030118ca-savehumanity · **Branch:** arena/030118ca-savehumanity · **Date:** 2026-12-25 (UTC)

**Hypothesis:** It is possible to create and analyze a strategy that uses full-game simulation results as a basis for entering a position in any sports market (NBA, NFL, NCAA college football, NCAA college women's and men's basketball), and the same gated discipline generalizes to non-sports event markets (weather, culture, crypto, elections, politics, tech and science, mentions, economics, commodities, finance, companies, perps, invest).

The method is designed to be **pre-registered**, **rigorous** and **outcome-tracked**:

1. **Pre-register before any trade** — signal, thresholds, universe, exact settlement rule (see `docs/pre_registration_template__7a9d6dcc77e4204e.md`). The pre-registration file is hash-frozen before the first bet.
2. **Two independent estimators.** Estimator A: 2-estimator-style normal-approximation on the game margin/total. Estimator B: Monte Carlo (seeded, replayable). Their **disagreement** is the published headline confidence signal — not a single blended rating. A blend appears underneath for reference.
3. **Out-of-sample test only.** No gate is tuned on the same window it is tested on. Train/test split: no parameter is fitted on test data; the preregistration is frozen before the first bet.
4. **Gates before sizing.** Trades are allowed only when **>= 75% of the validation gates pass** AND critical gates pass (see `docs/validation_gates_design__06ed5fe9bbce6a5c.md`); the 1-unit sizing rule keys off the gates + two-estimator confidence.
5. **Market anchoring.** The model line is blended with the closing line, weighted by measured out-of-sample log-loss (never a hand pick).
6. **Parlays priced with measured rho**, never assumed independence; the naive product is printed next to it.
7. **Ledgering + tamper-evidence.** Every published pick is hashed and the hash is published before tip-off; settlement is verified against the official final.
8. **Auditability.** Every decision — entry, exit, rejection — is logged with reasoning, price, stake, time, gates.

## Why a full-game simulation approach (not single-stat prop models)
- Full-game simulation integrates the entire game model (margin + total + home/away rest + travel) rather than one statistic at the cost of ignoring correlations.
- Simulation makes the two-estimator disagreement observable: normal approximation and Monte Carlo should agree; disagreement flags model uncertainty (e.g. tails near the line).
- It generalizes: the same engine with different Sports parameters re-targets the non-sports event classes where a comparable latent-outcome model exists (weather degrees, crypto levels, election odds).

## Statistical rigor checklist
- Every reported probability has a 95% CI (normal approx + Monte Carlo SE).
- Every estimate is replayable from an explicit seed (`GameParams.seed`).
- Events are ranked by ROI (realized), ROI (expected) and gate-pass fraction.
- Outcome is normalized per-unit-stake (ROI), not by raw dollars.

## Known bias / limitations carried forward
- Current-season stats are not present in this session's environment — **illustrative default parameters only** (see `docs/limitations_log__d6eb2bd909e42f47.md`). This is the dominant open limitation; do not size real-stake trades on these numbers.
- Home-court advantage is pinned to measured home win rates, not fitted freely.
- Luck is a z-score per team; a strategy that leans on a team outside the noise band is refused.

## Entity that owns shared outputs
This session does NOT own shared outputs (SUPREME_MASTER_RESEARCH_LINKS.md, dashboards, shared database) — those are owned by the integration agent and core-build sessions (issues #2, #3, #5). This session produces `sh_030118ca/` artifacts only.
