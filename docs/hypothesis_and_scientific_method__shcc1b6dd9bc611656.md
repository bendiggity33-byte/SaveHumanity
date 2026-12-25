# Hypothesis & Scientific Method

## Hypothesis (pre-registered, testable, falsifiable)
**H:** Full-game simulation results (two independent estimators), used as the basis
for entering positions, produce positive expected value net of fees/spread on
Kalshi demo contracts across NBA, NFL, NCAAF, NCAAM and NCAAW — and, by the same
machinery, on weather/economics/politics/crypto demo contracts.

**Null (H0):** Model probabilities have no out-of-sample log-loss advantage over
the market prior; any apparent in-sample edge is noise / overfitting / luck.

## Scientific method (mandatory sequence)
1. **Pre-register** the strategy (signal, thresholds, universe, exact settlement
   rule) in a frozen, hashed file *before* the first bet
   (`data/preregistrations/*_preregistered.json`). Changing anything creates a
   new versioned strategy — never silent edits.
2. **Collect** only verified/official data (ESPN league feeds for
   schedule/scores/standings/stats/injuries; Kalshi demo REST/WS for prices;
   NWS for weather), each snapshot stamped with source URL + retrieved-at.
3. **Simulate** with **two independent estimators**:
   - A: pace × blended off/def ratings; HCA **pinned** to measured home-win rate
     (`HCA = σ_margin · Φ⁻¹(p_home_measured)`), never freely fitted.
   - B: player-distribution Monte Carlo (current-season means shrunk toward
     career means), injuries redistributing minutes/production.
   Headline confidence = **disagreement** |pA−pB|. A single blended rating is
   never the headline.
4. **Date-integrity:** picks are hashed into the tamper-evident ledger
   *publish-before-tip*; settlement only from verified official finals.
5. **Gates:** ten validation gates per event (see catalogue); bet only if
   **≥75% of applicable gates pass and no hard veto fails**.
6. **Stake:** standardized **1-unit confidence system** (≤1.00 unit; quarter-Kelly
   guide scaled by agreement × gate factor, floored to whole contracts).
7. **Test OOS walk-forward:** fit/tune on past, evaluate on future; report
   log-loss/Brier vs market prior, calibration bins, ROI with binomial/exact
   significance vs breakeven. Luck is reported as a per-team Pythagorean
   **z-score**; strategies leaning on |z|>1.96 teams are refused (G06).
8. **Self-improve:** gate precision/lift and estimator leaderboard feed the
   suggestions log; low performers are removed, winners promoted — only via new
   preregistered versions.
9. **Refutation criteria:** if, after ≥200 settled demo trades, blended log-loss
   ≥ market log-loss **or** ROI ≤ 0 with p<0.05 vs breakeven, H is rejected for
   that universe and the strategy is retired to projection-only.

## Inputs (current season + career)
Per player: current-season mean/SD shrunk toward career mean (shrinkage weight
`games/(games+40)`); per team: pace + off/def ratings from the three re-read
ESPN stat views (traditional/opponent/advanced) and verified finals feed.
Rest / back-to-back / 3-in-4 computed from the official schedule; travel
distance from the arena-coordinate table (haversine).

## Edge definition
Edge = model P − entry price − fee − spread cost, **per contract**, in USD.
Standard-deviation based prop edges use the empirical last-10 hit rate and the
normal-model probability side-by-side; disagreement between them is itself a
reported signal.
