# Hypothesis & Scientific Method — Full-Game Simulation as a Trade-Entry Basis

**Session:** arena-c3c1f71f-savehumanity · **Coordination:** issue #35 · **Pack:** `sh_c3c1f71f/`

## 1. Hypothesis (pre-registered)

> **H1.** A Monte Carlo full-game simulation, combined with two independent
> estimators and a market-anchored prior, produces win-probability estimates
> whose disagreement with the market price identifies positive-expected-value
> entries in sports (and structurally similar) prediction markets that survive
> fees, out-of-sample.

**Null (H0):** simulation-derived probabilities carry no incremental
information beyond the market price; any gated trading rule built on them has
non-positive OOS ROI after fees.

## 2. Design

Independent variable: the blended model probability `p_blend`
(power-estimator A, market-anchored estimator B, weights from measured OOS
log-loss). Dependent variable: realized settlement P&L and OOS Brier/log-loss.

**Walk-forward protocol** (no peeking — enforced in
`backtest.walk_forward`):
1. For each historical game day *d*, train estimator A **only** on games with
   `date < d`.
2. Estimator B anchors to that day's recorded market close.
3. Compute disagreement `|A−B|` (the headline signal), the blend, the edge
   after Kalshi-style fees (`0.07·p·(1−p)`).
4. Run the SAME 10-gate validation and 1-unit sizing rule used live.
5. Settle against verified finals; aggregate Brier, log-loss, calibration
   bins, ROI per league.

**Acceptance criteria (pre-registered before any bet):**
- H1 supported iff, over ≥ 150 OOS games: `brier_blend < 0.25` (beats both
  coin-flip 0.25 and market-only baseline within 0.005), AND gated OOS ROI
  > 0 with ≥ 30 gated trades.
- H1 rejected iff gated OOS ROI < 0 over ≥ 30 trades or `brier_blend ≥ 0.25`.
- Ambiguous in between → strategy stays in research-only mode (no orders).

Current fixture-universe result (deterministic, labeled `status=fixture`):
Brier ≈ 0.23–0.25, gated ROI small and positive overall, mixed by league —
reported per run in the TRADE ANALYSIS report §3. **Live** acceptance is
measured only from Actions runs against the demo exchange.

## 3. Confounds and controls

| Confound | Control |
|---|---|
| Overfitting ratings to noise | walk-forward training cutoff; EWMA half-life 14 games |
| Home advantage fitted to the sample | HCA **pinned** to the measured league home-win rate (converted to points via margin sigma), never fitted per team |
| Luck mistaken for skill | per-team win z-scores; refuse to publish strategies leaning on any team with \|z\| > 2 |
| Market already efficient | estimator B IS the de-vigged market — the edge measured is incremental, not price-blind |
| Selection on noise | 10 validation gates incl. calibration, sample size, stability, disagreement caps |
| Inflation by correlated parlays | parlay probability priced with measured rho; naive product printed next to it, never substituted |
| Data leakage in fixtures | fixture markets priced from `Φ(margin/σ)` of TRUE strengths + noise — the same quantity the estimators must recover, never the estimator output itself |

## 4. Reproducibility

Every simulation records `n_sims`, `seed`, and inputs; the ledger is
hash-chained; pre-registrations are frozen before first bets; the whole
universe is deterministic (`rng_seed` fixtures) so any agent can re-run
`python -m sh_c3c1f71f cycle --backend mock` and obtain byte-identical
analytics (timestamps differ).

## 5. Decision rule for the demo account

Trades execute ONLY when: gates pass ratio ≥ 0.75 with all critical gates
green (provenance, risk), edge ≥ threshold after fees, sizing ≥ 0.25 units,
risk limits clear, pick sealed pre-close. Every rejection is logged with its
concerns (report §4) — rejected candidates are the training set for the
self-improvement loop, not discarded noise.
