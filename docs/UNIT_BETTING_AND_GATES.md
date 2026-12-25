# 1-Unit Betting System & The Ten Validation Gates

## Standardised sizing (1 unit = confidence-denominated risk)

| Concept | Rule |
|---|---|
| 1 unit | Risks **1% of bankroll** (demo bankroll from Kalshi balance when authenticated; labelled default otherwise) |
| Confidence tiers | 0.25 / 0.5 / 1.0 / 1.5 / 2.0 units from edge + estimator agreement |
| Kelly cap | Stake ≤ **quarter-Kelly** equivalent, rounded *down* to the tier grid |
| Per-event cap | 2.0 units |
| Daily cap | 10 units total risk (G10 enforces) |
| Contracts | `floor(units × unit_$ / price)` — actual risk printed on every record |

Tier map: disagreement ≤0.05 → 1.0–1.5u; ≤0.15 → 0.5–1.0u; ≤0.30 → 0.5u;
above → 0.25u (before the Kelly cap). Big edge with conflicting estimators is
still only quarter-unit money — disagreement is the headline signal.

## The ten gates (per event; ≥75% of *applicable* gates must pass)

| Gate | Name | Pass condition (defaults in `RiskConfig`) |
|---|---|---|
| G01 | Data freshness | Inputs retrieved ≤48h ago |
| G02 | Provenance verified | Source URL + content hash + retrieval time recorded |
| G03 | Edge vs market | Model − market ≥ 3¢ probability |
| G04 | EV after fees | EV/contract > 0 net of estimated Kalshi fees (≈0.07·C·P·(1−P), flagged approximate) |
| G05 | Estimator agreement | \|P_A − P_B\| ≤ 0.15 |
| G06 | Luck within noise band | Both teams \|luck z\| ≤ 2.0 |
| G07 | Injury status known | Relevant injuries known & priced into simulation |
| G08 | Rest & travel computed | From official schedule + arena table; no extreme deficit |
| G09 | Liquidity | Spread ≤ $0.10 and open interest > 0 |
| G10 | Risk limits / demo-only / no duplicates | **Hard block**: demo hosts only, no duplicate `client_order_id`, daily risk ≤ cap |

Missing inputs produce **NA**, not a pass: the denominator is applicable
gates, and the reasoning string says exactly what was missing. With 10
applicable gates, ≥75% means **8+** must pass. G10 can never be outvoted by
the percentage — by design.

## Worked example

P_A=0.66, P_B=0.61 (disagreement 0.05 → HIGH/agreement tier), market 0.55,
price $0.55. Edge = +11¢ (G03 ✓), EV ≈ 0.66−0.55−fee ✓. Quarter-Kelly:
b=(1−.55)/.55=0.82, f*=(0.82·0.66−0.34)/0.82 ≈ 0.245 → quarter ≈ 6.1% of
bankroll = 6.1 units-equivalent, capped by tier (1.5u at edge ≥10¢) and by
the 2u event cap → **1.5 units**. On a 1,000-unit demo bankroll: $15 risk →
27 contracts at $0.55.
