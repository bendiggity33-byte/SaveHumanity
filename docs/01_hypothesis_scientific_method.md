# 01 — Hypothesis & rigorous scientific method

**Hypothesis (H1):** Full-game simulation results (two independent estimators,
below) contain tradeable information about Kalshi demo contract settlement
beyond the market price, *after* fees and spread, out-of-sample.
**Null (H0):** Model probabilities are no better calibrated than market-implied
probabilities (OOS log-loss ≥ market log-loss; ROI ≤ 0 per 1-unit stake).

## Method (pre-registered per strategy in `strategies/prereg/`)
1. **Freeze** signal, thresholds, universe, settlement rule, sizing (sha256
   published via `tools/freeze_prereg.py`) *before* the first bet.
2. **Estimators (independent inputs):**
   - A — adjusted point differential; home-court **pinned** to measured
     home-win rate: `HCA_pt = σ_margin · Φ⁻¹(home_win_rate)`. Never freely fitted.
   - B — efficiency (off/def rating, pace) expected scores + Monte-Carlo game
     flow, with injury minutes/production adjustments.
   - Headline confidence = **disagreement** |pA−pB|. Blend is reported underneath.
   - Market-anchored prior: blend model with market/closing line, weights by
     measured OOS log-loss (`market_anchored_prior`).
3. **Gates:** 10 per event (docs/02). Trade iff ≥75% of *applicable* gates pass
   and hard gates pass. Every rejection is logged with a would-be outcome
   (counterfactual) so gate value can be measured, not assumed.
4. **Sizing:** standardized 1 unit (docs/11) so ROI is comparable.
5. **Ledger:** hash-chain published before tip (docs/02); settlement only from
   verified official finals (one row/game, quarter scores).
6. **Evaluation:** ROI, win-rate, Brier, log-loss vs market, per-event-type
   ranking, per-gate lift. Kill criteria in each preregistration (pause at
   n≥30 if OOS log-loss worse than market or ROI ≤ −20%).
7. **Self-improvement:** docs/06 rules — remove a gate/idea only with n≥20 per
   bucket and negative lift; every change is a new prereg version + log entry.
8. **No peeking:** thresholds are not tuned on the same settled sample used to
   claim performance. Sample/synthetic data in this repo is for pipeline
   verification only and is labelled SYNTHETIC everywhere.

## Falsification examples (from the sample run — pipeline verification, not evidence)
In the deterministic sample run, trade T-001 was accepted at 7/9 gates (78%)
despite disagreement 0.325 (gate fail) and lost its 1 unit. That is the system
working as specified (75% rule), and exactly the kind of event the
counterfactual/gate-lift analysis in docs/06 exists to learn from — it is
*not* evidence for or against H1 (synthetic teams/finals).
