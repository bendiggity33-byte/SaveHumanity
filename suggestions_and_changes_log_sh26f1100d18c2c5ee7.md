# Suggestions & Changes Log (self-improvement record)

## How to use
The engine appends a suggestion every cycle to the trade-analysis report.
Humans/agents review here: accept (implement + bump preregistration version),
reject (note why), or keep collecting data. Low performers are retired only
on settled evidence (n≥20, OOS log-loss worse than market) — never on vibes.

## Change history
| Date (UTC) | Change | Evidence | Status |
|---|---|---|---|
| 2026-12-25 | Initial system: 10-gate validation (≥75% + essential G2/G7 + hard G10), 1-unit confidence sizing, two estimators with disagreement headline, HA pinned to measured home-win rate, luck-z refusal band, sealed-pick ledger, preregistrations, rho-priced parlays, projection/bet dashboard split. | 24 unit tests pass; offline cycle verified end-to-end (fixture correctly blocked). | implemented |
| 2026-12-25 | Essential-gate hardening: G2/G7 must positively pass (an `na` no longer shrinks the denominator into a false "allowed"). | Unit tests `test_exactly_75_percent_allowed`, below-75 and essential cases. | implemented |

## Open suggestions (auto-generated each cycle; mirrored in latest report)
- Collect ≥20 settlements before any promotion/retirement (currently n=0 in sandbox; CI on main will accrue).
- Recompute league home-win rates monthly; update pinned HA.
- Measure share of ≥$0.10 jumps with attributable news within 1h.
- Weather: test revision-velocity vs forecast-level price reaction.
- Props: compare realized parlay hit rate vs rho-adjusted price monthly.
