# Methodology — hypothesis, scientific method, simulation design

Session: arena-3c53ee4a · Branch: `arena/3c53ee4a-savehumanity` · Claim: issue #9

## Hypothesis (falsifiable)
Full-game Monte Carlo simulation from official team/player statistics —
re-cut from the three official NBA stat pages (traditional, opponent,
advanced), official schedule rest/travel, and official injury minutes —
produces probabilities that (a) disagree with an independent
market-anchored estimator by a small, measurable amount, and (b) beat the
de-vigged market prior out-of-sample (log-loss) when only candidates
passing ≥75% of 10 validation gates (plus mandatory gates) are traded.

**Falsification rule:** if, after n≥100 settled trades, walk-forward OOS
log-loss ≥ market log-loss, or mean closing-line value ≤ 0, the hypothesis
is rejected for that strategy version and it is demoted to projection-only.

## Two independent estimators (disagreement = headline confidence)
- **A — pace-adjusted ratings:** expected margin from off/def ratings
  rescaled by expected possessions. Home-court advantage is **pinned** to
  the measured league home-win rate: `HC = sd · Φ⁻¹(home_win_rate)`.
  Freely-fitted HC values are refused in code.
- **B — market-anchored:** luck-shrunk net ratings + rest/back-to-back/
  3-in-4 (from the official schedule) + travel (sourced arena coords) +
  injury availability → feature probability, blended with the de-vigged
  market probability at a weight **measured by OOS log-loss grid search**.
  No OOS sample ⇒ B is labelled UNMEASURED and gate G5 fails.
- **Luck z-score:** `z = (win% − pythagorean%(diff)) / √(p(1−p)/n)`.
  Strategies leaning on a team with |z|>2 are refused (regression risk).
- The published headline is always `|pA − pB|`; any blend sits underneath.

## Simulation
Possession-based Monte Carlo (seeded, reproducible): shared possessions
draw, team scores Normal(PPP·P/100, sd·√(P/pace)), Dirichlet-like quarter
splits for in-game win-probability curves. Player props: minutes ~
Normal from the player's official game log (cut by injury status; a
teammate's vacated minutes redistribute), points-per-minute Normal.
Injury effect on game flow = difference in quarter-by-quarter WP curves
with vs without the injury scenario. Parlays: Gaussian copula with
**measured ρ** from paired log residuals; naive product always printed
beside the correlated price.

## The 10 validation gates (per event; ≥75% + mandatory)
G1 provenance/freshness ★ · G2 estimator disagreement · G3 edge after
costs (modelled fees + half-spread) · G4 simulation stability (n, SE) ·
G5 OOS track record vs market · G6 liquidity/quote sanity · G7 injuries
current & accounted ★ · G8 luck-noise band · G9 exposure limits ★ ·
G10 preregistration + settlement-rule clarity + market open + demo-only ★.
Every gate returns value, threshold and a plain-language reason; rejects
are logged with the same detail as accepts.

## Staking — 1-unit confidence system
1 unit = 1% of (demo) bankroll. Multiplier 0.5/1.0/1.5/2.0 from a
deterministic ladder over (gate pass fraction, disagreement, EV/$1),
capped at 2 units/event and by 25% of full Kelly. Contracts =
floor(stake/price). Daily exposure cap in units.

## Weather programme
Join NWS hourly forecast **revisions** (temp/PoP diffs per hourpoint,
api.weather.gov) to Kalshi weather ticks (price in USD, time in epoch
seconds). Test IMP-03: reaction lag to revisions; only then preregister
a lag trade (STRAT-WEATHER-REV@v1 already frozen with settlement-rule
clarity required by gate G10).

## Time ↔ price programme
Every tick stores price_usd + ts_epoch_s + ts_iso. Analyses: drift/hour,
horizon-before-expiry behaviour, sharp moves ≥$0.10 (with news-search
links for cause hunting), and per-event resolution tracking until the
market settles yes/no.

## Self-improvement loop
Weekly walk-forward backtest → gate ablation (pass vs fail win-rate/ROI
per gate) + CLV → evidence-backed suggestions (`src/.../self_improve.py`,
docs/SUGGESTIONS_LOG.md). Changes ship only as new preregistration
versions with fresh frozen hashes. Low performers are demoted/retired in
the registry with reasons — never silently edited.
