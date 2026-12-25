# Hypothesis & scientific method

**Hypothesis (pre-registered as SH-SIM-GATE-v1 in the hash ledger):**
Full-game simulation results, when two independent estimators agree within tolerance and at least 75% of ten validation gates pass, identify positive-expected-value entries in any sports market (moneyline and player props), relative to Kalshi DEMO prices.

## Method (falsifiable, step by step)
1. **Pre-register** signal, thresholds, universe, settlement rule; hash-freeze before the first bet (`ledger.freeze_preregistration`). Changing thresholds = new strategy_id.
2. **Collect verified inputs**: current-season team stats (traditional/opponent/advanced pages re-read), player season + career means, official schedule (rest/travel), official injury reports (timestamped, diffed), Kalshi demo prices. Every input carries source URL + retrieval timestamp; freshness/provenance are gates 1–2.
3. **Estimate independently twice**: (A) team-rating path with home-court pinned to the measured home-win rate; (B) bottom-up player-minutes path where injuries cut minutes to replacement level. Publish their **disagreement** as the headline confidence signal; blend underneath.
4. **Simulate** full games (margin/total Monte Carlo) and player props (minutes-uncertain MC). Simulation output is the entry basis under test.
5. **Anchor to market**: blend model with the closing/market line, weights set by measured out-of-sample log-loss (provisional until n≥30).
6. **Gate**: ten validation gates per event (freshness, provenance, simulation edge, estimator agreement, luck band |z|≤1.5, market anchor, injury certainty, rest/travel, correlation, risk/liquidity incl. duplicate prevention). Trade iff ≥75% pass, EV>0, no hard blocker. Rejections are logged with the same evidence as acceptances.
7. **Size** in standardised 1-unit confidence units (0.5–2.0), demo dollars only.
8. **Publish-then-settle**: pick hash chained into the tamper-evident ledger before tip; settle only from verified official finals; verify chain after.
9. **Evaluate**: ROI, hit rate, log-loss per estimator, CLV (once live), gate ablation on the rejection log. **Falsification**: if settled ROI/log-loss does not beat the market anchor over the pre-registered evaluation window (≥100 settled picks), the hypothesis is rejected for that universe and the strategy is retired via a new pre-registration — not silently edited.

## Weather sub-hypothesis
Contract prices lag official forecast **revisions**. Test: correlation between forecast-mean revisions (NWS) and subsequent price moves should be positive with a measurable lag; the model-minus-price gap after a revision is the tradeable object. Sample pipeline result: corr = +0.845 (synthetic series — live test in Actions).

## Parlay sub-hypothesis
Multi-leg prices must use measured correlation (Gaussian copula at measured ρ from paired game logs), printed next to the naive product. Players clearing their line in ≥9 of last 10 form the daily parlay candidate pool; copula price decides.
