# STRATEGY LEADERBOARD — extended gate grid (session a4989387)

_Generated 2026-12-29T02:45:47.424457+00:00 · 648 configs over stored signals · ROI is MODEL-IMPLIED (settled signal outcomes = 0) — hypothesis ordering only._

## Emitting configuration (current live guards)

k≥8/10, hard=provenance+risk_limits, EV≥0.03, dis≤0.15, px≥0.1, gap≤0.2 ⇒ n_bets=8, stake $46.62, model-implied ROI 28%, stable=True.

Grid totals: 513 configs with ≥1 bet · 261 stable · 50 eligible (stable & n≥10).

## Top 10 (eligible tier first, then stable, then model-implied ROI)

| # | k | Hard | EV≥ | Dis≤ | Px≥ | Gap≤ | n | Stake $ | Model ROI % | Stable | Eligible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 9 | prov+risk | 0.0 | — | 0.0 | — | 10 | 28.7 | 1.2e+02 | True | True |
| 2 | 9 | prov+risk | 0.03 | — | 0.0 | — | 10 | 28.7 | 1.2e+02 | True | True |
| 3 | 7 | prov+risk | 0.05 | — | 0.0 | — | 12 | 43.36 | 1.1e+02 | True | True |
| 4 | 8 | prov+risk | 0.05 | — | 0.0 | — | 12 | 43.36 | 1.1e+02 | True | True |
| 5 | 7 | prov+risk | 0.0 | — | 0.0 | — | 19 | 72.41 | 69 | True | True |
| 6 | 7 | prov+risk | 0.03 | — | 0.0 | — | 19 | 72.41 | 69 | True | True |
| 7 | 8 | prov+risk | 0.0 | — | 0.0 | — | 19 | 72.41 | 69 | True | True |
| 8 | 8 | prov+risk | 0.03 | — | 0.0 | — | 19 | 72.41 | 69 | True | True |
| 9 | 7 | prov+risk | 0.05 | — | 0.0 | 0.2 | 11 | 40.86 | 41 | True | True |
| 10 | 7 | prov+risk | 0.05 | — | 0.1 | 0.2 | 11 | 40.86 | 41 | True | True |

## Guardrails-compliant top 5 (entry ≥$0.10 AND model-market gap ≤0.20)

Eligible within guarded subset: 20. Only configs in this subset preserve the post-incident penny/gap guards; the full-grid top-10 above mostly readmits sub-$0.10 bets and is shown for falsification, not promotion.

| # | k | Hard | EV≥ | Dis≤ | n | Stake $ | Model ROI % | Stable | Eligible |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 7 | prov+risk | 0.05 | — | 11 | 40.86 | 41 | True | True |
| 2 | 7 | prov+risk | 0.05 | — | 11 | 40.86 | 41 | True | True |
| 3 | 8 | prov+risk | 0.05 | — | 11 | 40.86 | 41 | True | True |
| 4 | 8 | prov+risk | 0.05 | — | 11 | 40.86 | 41 | True | True |
| 5 | 7 | prov+risk | 0.0 | — | 18 | 69.91 | 29 | True | True |

Emitting-config bet signal ids: [140, 202, 212, 218, 220, 230, 232, 236]

## Reading this board

- Empty configs (n=0) always rank below configs that bet; ROI=0.0 there is an artefact of the empty set, never a result.
- DANGER (carried from L32): loosening entry-price/gap axes readmits incident-era sub-$0.10 signals whose model probs the market has since refuted. Any config topping this board by readmitting px<$0.10 bets is a hypothesis to falsify with settled data (R1/R3), not a promotion.
- Hard gates provenance+risk_limits are structural in every config; agreement-hard variant is the stricter slate profile.

## Realized demo ledger (only ground truth)

- `SH-9531E0EA-integrated-cycle-v1`: closed/settled n=0, PnL $+0.00, open n=2
- `SH-STRAT-005-market-slate-neutral-fullgame-v1`: closed/settled n=2, PnL $-0.59, open n=8
- `SH-STRAT-005-market-slate-neutral-fullgame-v2`: closed/settled n=0, PnL $+0.00, open n=7
