# PRE-REGISTRATION — full-game simulation strategy (v1)

Frozen before the first bet, per the pre-registration gate. The machine-readable copy is
`data/h9375a7ef404__pre_registrations.json`, written by the pipeline on first use and
never edited afterwards.

## Registration

- **Strategy ID:** `full-game-sim-v1::{league}`
- **Signal:** blend of the pace/possession estimator (A) and the market-anchored rating estimator (B)
- **Universe:** full-game moneyline markets for NBA, NFL, NCAA football, NCAA men's and women's basketball
- **Direction:** buy YES on the team the simulation favours, only when the gates allow
- **Entry condition:** ≥ 8 of 10 validation gates pass (≥ 75%)
- **Sizing:** 1-unit confidence system (1 unit = 1% of the demo bankroll), Kelly capped at 25% of a unit
- **Exit condition:** none discretionary — hold to resolution
- **Settlement rule:** settled from the official per-game final-score feed; YES wins if the quoted team wins the game. Ties/abandoned games void the position and are logged.
- **Price convention:** contract price in dollars per $1 payout. Fees use the published schedule, `0.07 × price × (1 − price)` per contract with a 1¢ minimum per order. Contracts priced below **$0.05** are refused: at that price the fee dominates and the book is too thin to exit.

## Parameters that are frozen

| Parameter | Value | Why frozen |
|-----------|-------|------------|
| gate threshold | 0.75 | decided before seeing results |
| min EV edge | 0.03 | must clear fees with margin |
| disagreement max | 0.08 | headline confidence signal |
| luck band | \|z\| < 2 | noise veto |
| home edge | 12 × logit(0.575) | pinned to measured rate, never fitted |
| unit fraction | 1% of bankroll | fixed risk per unit |
| MC simulations | ≥ 2,500 | SE ≤ 0.01 convergence |
| rho for parlays | measured per leg set, 0.10 prior | printed next to naive product |

## Amendments

Amendments are allowed but must be recorded here with a date, the change, and the reason,
**and** they start a new sample. Sample-splitting is the only honest way to change a
frozen parameter mid-flight.

| Date | Change | Reason | New sample starts |
|------|--------|--------|-------------------|
| (none) | — | — | — |

## Deviation log

Automatically recorded deviations (for review):

- **Offline replay waiver** — the provenance gate is waived in replay/backtest runs only, printed on every replay row (`waived_replay: true`). Live runs never waive it.
- **Simulated demo orders** — when Kalshi credentials are absent, orders are recorded as `demo_simulated: true` rather than sent. Performance from those rows is not live performance.
