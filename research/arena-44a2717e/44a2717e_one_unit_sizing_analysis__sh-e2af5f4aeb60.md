# 1-unit confidence sizing — standardization analysis — session 44a2717e

_Generated 2026-12-25 22:52:19Z. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._

## Current ladder (code: `staking.py`)
```
edge_pct = (p_final - price) / price
units = clamp(1 + floor(edge_pct * 20) - floor(disagreement * 10), 0, max_units=5)
1 unit = 1% of bankroll ($10 at $1000 bankroll)
daily cap: 20 units ($200 bankroll)
```

## Math check
- Edge 1.0% (0.01) → 1 + floor(0.2) = 1 unit. Edge 5.0% → 1 + floor(1.0) = 2 units. Edge 20% → 1 + floor(4) = 5 units. Edge 50% → clamped to 5.
- Disagreement 0.10 → -1 unit; 0.15 → -1 unit; 0.20 → -2 units; 0.30 → -3 units; 0.40 → -4 units.
- Kelly cross-check is logged but does NOT govern; the 1-unit ladder governs.
- **EV floor zeroing (code: pipeline line 371)**: if EV < $0.03/contract, the ladder keeps its raw units but the pipeline sets units = 0 before gates run. That is why signals 1, 2, 4, 6, 8 show raw > 0 but units = 0.

## Ladder outcomes per signal (seed, synthetic)
| Signal | Ticker | edge_pct | disagreement | raw units | clamped | EV $/ctr | Kelly |
|---|---|---|---|---|---|---|---|
| 1 | KXNRA-SEED-AUREMP-AUR | -0.011 | 0.108 | 0 | 0 | -0.0236 | 0.000 |
| 2 | KXNRA-SEEDP001-PROP | -0.614 | 0.108 | 0 | 0 | -0.3306 | 0.000 |
| 3 | KXNRA-SEEDP002-PROP | +0.237 | 0.108 | 4 | 4 | +0.1036 | 0.247 |
| 4 | KXNRA-SEEDP025-PROP | -0.998 | 0.108 | 0 | 0 | -0.5263 | 0.000 |
| 5 | KXNRA-SEEDP026-PROP | +0.519 | 0.108 | 10 | 5 | +0.2473 | 0.540 |
| 6 | KXNFL-SEED-MTNSUM-MTN | -0.095 | 0.386 | 0 | 0 | -0.0747 | 0.000 |
| 7 | KXNRA-SEED-HARLAK-HAR | +0.145 | 0.163 | 2 | 2 | +0.0508 | 0.129 |
| 8 | KXNCAAM-SEED-GLKPA | +0.029 | 0.078 | 1 | 0 (zeroed by EV floor) | +0.0037 | 0.057 |

- Today's projected units (all signals): 11 / max_daily_units 20 (55%)
- Note: seed signals at 4-5 units are all REJECTED (provenance + liquidity gates), so nothing would actually trade. Units are a pre-decision ladder, not a live allocation.

## Standardization proposal (for pre-registration v2)
1. **Keep 1 unit = 1% bankroll** ($10 at $1000) — clear, auditable, scales with bankroll.
2. **Keep max 5 units/trade** but require the trade to clear the $0.03/contract EV floor AND pass hard gates before the ladder is read at all (currently units are computed BEFORE hard-gate fail-safe; the decision gate then blocks the trade — that is correct behavior but ladder-units could mislead a reader; print units only for BET-passing signals).
3. **Keep max 20 units/day** — recommend hard-stop at 12-15 units/day until n>=30 settled trades.
4. **Add fee-fit v2**: re-fit fee_rate from demo fills; current 7% assumption is unverified.
5. **Kelly as a logged cross-check only** (current behavior) — do NOT let Kelly govern units until n>=30 settled; ladder wins.
6. **De-stake on disagreement** (current behavior) — keep; this is the anti-overfitting feature that matters most in this system.