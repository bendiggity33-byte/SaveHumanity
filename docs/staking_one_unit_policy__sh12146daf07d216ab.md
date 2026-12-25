# Standardized betting: the 1-unit confidence system

All event types (sports, props, weather, crypto, politics, econ, perps…) bet in
the same currency: **units**, where **1.00 unit = $20 demo bankroll increment**
(preregistered per strategy; change only via new version).

## Sizing formula (`src/staking__sh9e233c20fbcd23ae.py`)
```
kelly_units = 0.25 × Kelly(p_model, price) × bankroll / UNIT_USD
units       = min(1.00, kelly_units × (0.5 + 0.5×(1−disagreement)) × gate_pass_rate)
contracts   = floor(units × UNIT_USD / price), then reduced until
              contracts×price + fee ≤ unit budget
```
- **Hard cap 1.00 unit** regardless of confidence — no martingales, no parlay-chasing.
- Disagreement and gate pass-rate can only shrink stakes, never inflate them.
- Fee estimate: `ceil(0.07 × contracts × p × (1−p))` cents (verify current
  Kalshi schedule before any execute run — flagged).
- Confidence tiers printed on every bet: units, EV/contract, Kelly, factors.

## Interpretation for reviewers
0.10 units = tentative edge; 0.50 = solid; 1.00 = max conviction *within the cap*.
Because contracts are floored, low-price contracts may round to 0 contracts ⇒
no bet (logged, not forced).
