# file-uid: c9678e8402848cf3 (over content excluding this line; see FILE_IDENTIFIERS.json)
# Methodology — hypothesis, scientific method, falsification

## Hypothesis (testable)
**H1:** Full-game simulation results (Monte Carlo over pace-adjusted team
efficiencies, with player-prop projections feeding game flow) identify
mispriced Kalshi demo contracts: positions entered only when (a) the
market-anchored blended model probability exceeds the contract price by at
least the strategy edge floor, (b) two independent estimators agree within
tolerance, and (c) at least 75% of ten standardized validation gates pass
with no hard-gate failure, have **positive expected value out-of-sample**,
measured per standardized 1-unit stake.

Null: such positions have zero/negative EV once fees and closing-line
movement are accounted.

## Scientific method (the loop this system runs)
1. **Pre-register** each strategy (signal, thresholds, universe, exact
   settlement rule) in an immutable, hashed file *before its first bet*
   (`data/preregistrations/`, `preregistration.py`). Changes require a new
   version — silent edits are refused by code.
2. **Collect** inputs only with provenance envelopes (source URL, retrieval
   time, SHA-256): official NBA schedule CDN, official injury-report PDFs,
   league team-stat pages (traditional/opponent/advanced), official finals.
3. **Pin, don't fit:** home-court advantage is pinned to the measured
   home-win rate of the supplied verified results; rest/back-to-back/3-in-4
   come from schedule dates; travel from an arena-coordinate table.
4. **Simulate** full games (bivariate-normal team scores) and player props
   (minutes/usage redistribution after injuries — a star being Out moves
   teammate projections and win probability; `injury_swing` prices it).
5. **Two independent estimators** (ratings-based vs tempo/opponent-split).
   Their **disagreement is the headline confidence signal**; the blend
   (weighted by measured out-of-sample log-loss, market-anchored) is secondary.
6. **Gate** every candidate through G01–G10 (`gates.py`). ≥75% pass **and**
   no hard failure (freshness/provenance, pre-registration, duplicate order,
   non-demo host) **and** positive edge are all required to trade.
7. **Size** in standardized units: 1 unit = 1% of demo bankroll; half-Kelly
   scaled by a confidence multiplier (agreement × sample × OOS skill),
   rounded to 0.25 units, capped at 3 units (`sizing.py`).
8. **Publish-then-settle:** every pick is hash-chained into the sealed ledger
   before tip; settlement happens only from verified official finals
   (quarter scores must sum to the final; status must be FINAL).
9. **Score honestly:** walk-forward (expanding-window, train-only-on-past)
   log-loss/Brier/ROI vs the market; luck z-scores flag teams outside the
   noise band, and strategies refuse to lean on them (G08).
10. **Self-improve:** per-strategy scorecards trigger retire/demote/review
    suggestions (`self_improve.py`, logged in `docs/SUGGESTIONS_AND_CHANGES.md`).
    A suggestion ships only if it improves the *next* out-of-sample window.

## Falsification criteria
H1 is considered **refuted for a strategy** if, at n ≥ 20 settled 1-unit
trades, ROI per unit (net of estimated fees) is negative **and** walk-forward
log-loss is worse than the market's. That strategy is retired under its
pre-registration; revival requires a new versioned pre-registration.

## Surfaces
- **Projection** (`site/index.html`): publishable now; headline = estimator
  disagreement; no betting controls.
- **Bet** (`site/bet.html`): gated positions only, only on OFFICIAL-provenance
  inputs. On bundled-sample data it is intentionally empty with a banner.

## Demo safety
Kalshi **demo only**, enforced in code (`assert_demo_base` refuses any
non-`demo.kalshi.co` host). Deterministic `client_order_id` + a UNIQUE
journal constraint make duplicate orders structurally impossible. Paper and
mock fills are labelled as such everywhere and never presented as executable.
