# Hypothesis & Scientific Method (SH2)

## Hypothesis
Full-game Monte-Carlo simulation results — built from current-season and
career-season team/player inputs (pace, point differential, win rate, rest,
travel, modeled injury absence) — provide a probability estimate whose
difference from the traded Kalshi price ("edge") predicts settlement outcome
better than chance, out of sample, after costs (spread).

## Null hypothesis
Simulated probabilities have no out-of-sample skill beyond the market price
(log-loss_sim ≥ log-loss_market). The system is designed to be able to accept
the null: gate G9 and the self-improvement loop retire strategies that fail it.

## Protocol (pre-registered per strategy in `strategies/`)
1. Freeze signal, thresholds, universe and exact settlement rule before bet #1
   (`core_preregistration`); hash is committed to git.
2. Each cycle: collect official schedule/standings/results/injury data with
   provenance + freshness stamps (ESPN feeds; NBA official injury report PDF
   stored and diffed by hash). Rebuild only if freshness/provenance pass.
3. Estimate win probability two independent ways:
   - **A (fundamentals):** season differential model; home advantage pinned to
     the measured home-win rate (`sigma·Φ⁻¹(rate)`), never freely fitted.
   - **B (market-anchored prior):** regression features blended with the traded
     price, weight from measured out-of-sample log-loss (0.50 prior until n≥20).
   Headline confidence = |A−B| disagreement.
4. Monte-Carlo full-game simulation (10,000 seeded games; bivariate-normal
   scores, margin ρ=0.10 prior; injury minutes/usage impact applied pre-sim;
   reports 25%-game win-prob swing distribution for in-game flow analysis).
5. Luck z-score per team; refuse (G4) any lean outside the ±2.0 noise band.
6. Ten validation gates per event; trade iff ≥75% of applicable gates pass,
   essential gates G2 (edge) and G7 (market quality) positively pass, and hard
   gate G10 (demo-only, no duplicate, exposure caps) passes.
7. Size with the standardized 1-unit confidence system; seal the pick hash in
   the tamper-evident ledger before tip-off; place an idempotent demo order.
8. Settle only from verified official finals (one row per game incl. quarter
   scores); verify sealed-pick hash; compute ROI/correlation; log lessons.
9. Self-improvement: compare model vs market OOS log-loss by strategy/event
   type; propose promotion/retirement in the suggestions log; never edit a
   frozen preregistration (supersede it with a new versioned one).

## Metrics that decide
Out-of-sample log-loss (primary), calibration by probability bucket,
ROI per unit, disagreement-vs-outcome curve, gate fail-rate diagnostics,
weather-lane forecast-revision price reaction, parlay realized vs rho-price.

## Daily prop-parlay sub-hypothesis
Players clearing a line in ≥9 of their last 10 official games repeat at a rate
above their independent hit probability once within-game correlation (rho,
measured on overlapping dates, Gaussian-copula priced) is accounted for.
Both naive and rho-adjusted prices are always printed.
