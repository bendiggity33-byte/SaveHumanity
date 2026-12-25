# 11 — Risk management & the standardized 1-unit system

- **Standardized 1 unit (default):** every gate-accepted trade stakes exactly
  `UNIT_USD` (default $10, env-configurable) — `contracts = floor(unit / entry_price_of_chosen_side)`.
  Equal stakes make ROI, win-rate and per-gate lift comparable across trades/sports.
  NOTE the side-price subtlety (fixed after first sample run): an away-side bet
  sizes off `1 − market_p_home`, never off the home price.
- **Confidence-scaled mode (off by default):** `SIZING_MODE=capped_kelly_1unit_max`
  stakes quarter-Kelly clamped to [0.25, 1.0] units. Enabling it is a strategy
  change: new prereg version + docs/06 row. It can never exceed 1 unit.
- **Portfolio guards (G10, hard):** duplicate `client_order_id` blocked (ledger
  checked first), demo host only, price ∈ [0.01, 0.99] (marketable limit; no
  market orders), exposure flag from pipeline state.
- **Measured risk-reward:** G02 requires EV > 0 after estimated fees for that
  gate to pass; a trade can still pass overall at ≥75% with G02 failing — that
  tolerance is explicit in the preregistrations and its cost is visible in the
  per-gate lift report (docs/06). If lift analysis shows EV-failing trades lose,
  the fix is a preregistered v2 making G02 hard — decided by data, not opinion.
- **No real money, ever:** hosts allowlisted to demo; production host raises
  `KalshiError` in code and in tests.
