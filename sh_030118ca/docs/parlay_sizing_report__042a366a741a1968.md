# sh_030118ca — Parlay pricing & 1-unit confidence sizing

**Session:** arena-030118ca-savehumanity · **Date:** 2026-12-25 (UTC)

## Parlays with measured rho (not independence)
- Standard parlay pricing assumes leg independence: `P(parlay) = prod(p_i)`. Live reality: legs on the same game correlate (shared margin/total/outcome factors).
- This session prices 2-leg parlays as `P(A ∩ B) = Φ_2(z_A, z_B; rho)` with **measured** rho from the shared-factor Monte Carlo engine (see `simulation__faf309a8b0db03af.py::parlay_probability(...)`).
- **Naive product is printed next to it for every parlay** (so the reader can see the miss); the parlay price should be funded from the rho-adjusted value.
- Sample (illustrative default): 2-leg at p_a=0.65, p_b=0.60, rho=0.40 → naive=0.390; rho-adjusted≈0.43 (measured in simulation with correlated latents).
- Parlays are **only published as projection**; bet gating remains at ≥75% gates.

## 1-unit confidence-level betting system (standardized)
- Sizing rule: **1 unit stake iff confidence >= 0.75**, else **0 unit stake** (no bet). No fractional stakes, no position sizing by EV (avoids over-leveraged signal weight).
- 1 unit = **1% of virtual bankroll** (default; `max(1, 0.01 * bankroll)` cap). Never more than a hard cap regardless of confidence.
- Confidence = gate-pass fraction (gates_passed / gates_total). The 75% allowance is from the locked design (see `docs/validation_gates_design__06ed5fe9bbce6a5c.md`).
- Rationale: standardizing to a 1-unit system removes the circular "bigger edge → bigger stake" bias; it makes performance measurable per-event (not per-bet-size); it keeps risk bounded while a ledger of events accumulates the out-of-sample evidence.

## Other sizing considerations flagged
- FIXED_FRACTIONAL (flat 0.5–1 unit per event) is a rejected comparison; if we ever want it, it must be pre-registered as a strategy variant.
- Confidence-weighted scaling (stake ∝ confidence) rejected: it re-introduces signal-weight bias.
- Closing-line anchor: model line blended with closing line; measured out-of-sample log-loss weights the blend.

## Pre-registration (frozen BEFORE first bet)
- Signal: gates pass ≥ 75% AND critical gates pass.
- Thresholds: EV ≥ 3% per-unit stake; two-estimator disagreement ≤ 10pp; data ≤ 2h; injury/forecast fresh ≤ 12h (≤4h weather).
- Universe: sports markets for NBA/NFL/NCAAF/NCAAB (+weather + non-sports where applicable); all events under pre-registration.
- Settlement rule: official final / the specific source rule (see `docs/weather_markets_investigation__da20b9939e370228.md` for weather).
- Roll-forward: quarterly ledger audit; settlement re-check vs official finals.
