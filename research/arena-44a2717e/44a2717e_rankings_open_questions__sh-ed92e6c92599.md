# Rankings, ROI & open questions — session 44a2717e

_Generated 2026-12-25 22:52:19Z. Source: scratch seed-mode run, labeled SYNTHETIC_SEED._

## Signal quality ranking (by EV at decision time — seed, synthetic)
| Rank | Signal | Ticker | Event type | Model p | Price $ | EV $/ctr | Units | Decision |
|---|---|---|---|---|---|---|---|---|
| 1 | 5 | KXNRA-SEEDP026-PROP | NBA player_prop | 0.775 | 0.51 | +0.2473 | 5 | REJECT |
| 2 | 3 | KXNRA-SEEDP002-PROP | NBA player_prop | 0.631 | 0.51 | +0.1036 | 4 | REJECT |
| 3 | 7 | KXNRA-SEED-HARLAK-HAR | NBA moneyline | 0.538 | 0.47 | +0.0508 | 2 | REJECT |
| 4 | 8 | KXNCAAM-SEED-GLKPA | NCAA men's basketball moneyline | 0.679 | 0.66 | +0.0037 | 0 | REJECT |
| 5 | 1 | KXNRA-SEED-AUREMP-AUR | NBA moneyline | 0.573 | 0.58 | -0.0236 | 0 | REJECT |
| 6 | 6 | KXNFL-SEED-MTNSUM-MTN | NFL moneyline | 0.552 | 0.61 | -0.0747 | 0 | REJECT |
| 7 | 2 | KXNRA-SEEDP001-PROP | NBA player_prop | 0.197 | 0.51 | -0.3306 | 0 | REJECT |
| 8 | 4 | KXNRA-SEEDP025-PROP | NBA player_prop | 0.001 | 0.51 | -0.5263 | 0 | REJECT |

## Ranking by projected $ EV at ladder units (seed, synthetic)
| Rank | Signal | Ticker | Units | Contracts | $ projected EV |
|---|---|---|---|---|---|
| 1 | 5 | KXNRA-SEEDP026-PROP | 5 | 98 | +24.23 |
| 2 | 3 | KXNRA-SEEDP002-PROP | 4 | 78 | +8.08 |
| 3 | 7 | KXNRA-SEED-HARLAK-HAR | 2 | 42 | +2.13 |
| 4 | 8 | KXNCAAM-SEED-GLKPA | 0 | 0 | n/a (units=0) |
| 5 | 1 | KXNRA-SEED-AUREMP-AUR | 0 | 0 | n/a (units=0) |
| 6 | 6 | KXNFL-SEED-MTNSUM-MTN | 0 | 0 | n/a (units=0) |
| 7 | 2 | KXNRA-SEEDP001-PROP | 0 | 0 | n/a (units=0) |
| 8 | 4 | KXNRA-SEEDP025-PROP | 0 | 0 | n/a (units=0) |

## Event-type ranking (small-n, synthetic — do NOT cite as performance)
| Event type | Signals | Avg EV | Units | Decision mix |
|---|---|---|---|---|
| NBA moneyline | 2 | +0.0136 | 2 | REJECT, REJECT |
| NBA player_prop | 4 | -0.1265 | 9 | REJECT, REJECT, REJECT, REJECT |
| NCAA men's basketball moneyline | 1 | +0.0037 | 0 | REJECT |
| NFL moneyline | 1 | -0.0747 | 0 | REJECT |

## ROI / correlation notes
- Settled trades: 0 (seed mode never places orders). ROI is undefined until trades settle — this is an honest limit, not a gap to paper over.
- Correlation(disagreement, |EV|): -0.219 (n=8 — too small to draw conclusions; do NOT cite causally)
- Estimator-disagreement spread: min 0.078, max 0.386, mean 0.146
- Best-signal EV is positive for prop markets (+0.247 prop 26, +0.104 prop 2) but both are load-bearing on provenance/liquidity gates, not on edge.

## Open questions (in priority order)
1. **75% vs 80% threshold semantics** — pre-registration pins 0.75, but 10 integer gates make 0.75 == 8/10; is the intended semantic 75% (7.5/10) or 80% (8/10)? Confirm or tighten in strategy v2 (requires re-freezing pre-registration).
2. **PROVENANCE in seed mode** — the gate fails by design; will the daily-slate workflow + ESPN/BRef (tier-A/B) + official injury feeds make seed data redundant, or will a real slate never reach tier-A provenance? Answer: track provenance-pass rate in live Actions runs.
3. **LIQUIDITY** — prop spread = 0.06 (at the cap) and OI=120 (above min 50) but prop markets still fail. What is the real spread/OI distribution on live Kalshi prop books? If spreads are bimodal, consider a prop-specific cap.
4. **AGREEMENT** — NFL moneyline disagreement = 0.386 (est A 0.687 vs est B 0.301). Which estimator is miscalibrated? Regress A and B against settled finals.
5. **EDGE_EV threshold** — current $0.03/contract min is a documented assumption; is it survivable on live markets? Fit OOS threshold per event type.
6. **Injury-risk swing** — 0.0812 injury swing on NBA (AUR-EMP) with no unpriced OUT; what would a QUESTIONABLE→OUT flip do? Simulate with injury swing spreadsheet.
7. **Parlay rho** — 9-of-10 legs are listed, but parlay pricing is joint-vs-naive; has the joint pricing ever been re-scored OOS? Answer: needs settled parlays (n>=30) first.
8. **Weather** — forecast-revision event study returned None beta in seed mode; need live NWS revisions to measure Δprice/revision and lag.
9. **Time-to-close convergence** — price-vs-model gap vs seconds-to-close decile: untested until >N price ticks land. Confirmed in PRICE_TIME_RESEARCH.md; track the slope.
10. **Small-n ranking** — rankings above are synthetic; do not cite as performance until n>=30 settled trades.

## Weather markets (scratch seed-mode data)
- Scratch DB: 1 weather event (KXHIGH-SEED-DEMO, synthetic), 3 forecast revisions recorded, 0 revisions with a paired price tick.
- Δprice per unit forecast revision (beta): None (seed data only — pairs are missing, exactly the failure mode to fix in live mode).
- The event study in `weather.py` is designed to answer: does Δprice lag/beat the forecast, and at what lag? In seed mode it cannot compute it; live NWS data + a market tick stream are required.
- Threshold-contract pricing should always use P(actual>threshold) from the forecast distribution (NWS hourly probabilities), never a point forecast. That is the standing rule — logged for manual review, not claimed verified.

## Flagged for manual review
- Seed-mode ROI is undefined (0 settled trades) — do NOT cite as performance.
- ESPN/BRef/Kalshi host reachability is L1; Actions is the source of live verdicts.
- Arena coordinates (travel distance) are approximate (LIMITATIONS L1/flagged #1).
- Fee rate 7% assumed on price*(1-price); Kalshi actuals must be fitted from demo fills.
- First demo trade must be idempotent (client_order_id) and hash-chained before tip (ledger).