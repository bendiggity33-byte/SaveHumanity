# 1-UNIT CONFIDENCE STAKING STANDARDIZATION — SIMULATION-BASED STUDY

_Generated 2026-12-26T21:33:47Z UTC — session arena/5d218550-savehumanity — READ-ONLY study; no trades placed; no shared outputs modified._

## Scope & method

This study asks: *is the standardized 1-unit confidence ladder (v2) the right sizing rule for this slate?* It joins:

- `data/h2d037dc5999__simulation_results.json` — Monte-Carlo simulation outputs per event (blend probability, two-estimator disagreement, MC error, EV),
- `data/h34ffd845025__gate_evaluations.json` — the 10 validation gates + decision per event,
- `data/savehumanity.db` `markets` — last_price / volume / open interest per ticker.

Thresholds (mirroring `savehumanity/{config,staking}.py`, frozen in v2 pre-registrations):

| Tier | Rule | Units |
|---|---|---|
| High | disagreement ≤ 0.03 AND EV ≥ $0.05/contract | 1.00 (1 unit = 1% bankroll) |
| Medium | disagreement ≤ 0.08 AND EV ≥ $0.02/contract | 0.50 |
| Low | EV > 0 (below Medium thresholds) | 0.25 |
| None | EV ≤ 0 after fees | 0 |

Fractional Kelly is computed as a cross-check only and never sizes a bet. Bet requires ≥75% gates passed AND all hard gates (PROVENANCE + RISK_LIMITS).

## Slate totals (n=27)

| Metric | Value |
|---|---|
| Mean EV/contract | $-0.0135 |
| Median EV/contract | $-0.0364 |
| Events with EV>0 | 11/27 (40.7%) |
| Mean disagreement | 0.1859 |
| Mean gate fraction | 0.748 |
| Events with decision=TRADE | 48.1% (13/27) |
| Events TRADE with EV≤0 (gate-vs-EV divergence) | 14.8% (4/27) |
| Mean Kelly cross-check | 0.096 |
| Events where Kelly > 0.35 (flag threshold) | 3.7% |
| Mean units (standardized ladder) | 0.157 |
| Total units at risk (slate) | 4.25 |
| Expected PnL across slate (units × $10/price × EV, notional; uncorrelated) | $18.3962 |

## Standardized ladder distribution

| Tier | Count | Share | Avg EV $/contract |
|---|---|---|---|
| High | 2 | 7.4% | $0.1358 |
| Medium | 0 | 0.0% | — |
| Low | 9 | 33.3% | $0.1409 |
| None | 16 | 59.3% | $-0.1189 |

**Key reading:** the High tier (disagreement ≤0.03 and EV ≥ $0.05) fires for **2/27** events. The Low tier dominates by construction — the ladder is engineered for conservative staking,
not for aggressive sizing. Fractional Kelly flags (>0.35) are the cross-check that would push sizing up; the cap binds by design.

## Gate decision × expected value (27 events)

| Gate decision | EV > 0 | EV ≤ 0 |
|---|---|---|
| TRADE | 9 | 4 |
| NO_TRADE | 2 | 12 |

**Read:** gate-allowed, EV>0 events are the intended slate; gate-allowed, EV≤0 events are the governance hole.

## Per-league standardization summary

| League | n | EV>0 | Avg units | Mean disagreement | TRADE rate | TRADE&EV≤0 |
|---|---|---|---|---|---|---|
| NBA | 2 | 0 | 0.000 | 0.169 | 100% | 100% |
| NCAA_FOOTBALL | 15 | 6 | 0.200 | 0.179 | 40% | 7% |
| NCAA_WOMENS_BASKETBALL | 1 | 1 | 0.250 | 0.239 | 0% | 0% |
| NFL | 9 | 4 | 0.111 | 0.195 | 56% | 11% |

## Ranking — gate-allowed events by EV (largest edge first)

| # | Ticker | League | Model p | Price | EV $/ctr | Kelly | Disagreement | Gates | Tier | Units |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | KXNCAAFGAME-26DEC26JMUPITT-PITT | NCAA_FOOTBALL | 0.295 | $0.27 | $0.2049 | 0.035 | 0.022 | 10/10 | High | 1.00 |
| 2 | KXNCAAFGAME-26DEC31FLANEB-NEB | NCAA_FOOTBALL | 0.610 | $0.42 | $0.1726 | 0.327 | 0.302 | 8/10 | Low | 0.25 |
| 3 | KXNCAAFGAME-26DEC30LOUAUB-LOU | NCAA_FOOTBALL | 0.496 | $0.31 | $0.1710 | 0.270 | 0.190 | 9/10 | Low | 0.25 |
| 4 | KXNFLGAME-26DEC27LACMIA-MIA | NFL | 0.488 | $0.33 | $0.1482 | 0.237 | 0.159 | 9/10 | Low | 0.25 |
| 5 | KXNFLGAME-26DEC27CLEBAL-CLE | NFL | 0.549 | $0.39 | $0.1372 | 0.261 | 0.224 | 9/10 | Low | 0.25 |
| 6 | KXNFLGAME-26DEC27CARPIT-PIT | NFL | 0.557 | $0.40 | $0.1355 | 0.262 | 0.099 | 9/10 | Low | 0.25 |
| 7 | KXNFLGAME-26DEC26CININD-IND | NFL | 0.288 | $0.20 | $0.0821 | 0.110 | 0.356 | 9/10 | Low | 0.25 |
| 8 | KXNCAAFGAME-27JAN02OHIONDSU-OHIO | NCAA_FOOTBALL | 0.297 | $0.21 | $0.0757 | 0.111 | 0.104 | 8/10 | Low | 0.25 |
| 9 | KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | NCAA_FOOTBALL | 0.412 | $0.33 | $0.0667 | 0.123 | 0.001 | 10/10 | High | 1.00 |
| 10 | KXNCAAFGAME-26DEC28ARMYVT-VT | NCAA_FOOTBALL | 0.547 | $0.58 | $-0.0502 | 0.000 | 0.011 | 8/10 | None | 0.00 |
| 11 | KXNBAGAME-26DEC26CHAATL-CHA | NBA | 0.226 | $0.36 | $-0.0530 | 0.000 | 0.111 | 8/10 | None | 0.00 |
| 12 | KXNBAGAME-26DEC26INDUTA-UTA | NBA | 0.390 | $0.43 | $-0.0574 | 0.000 | 0.228 | 8/10 | None | 0.00 |

## Governance finding: gate-allowed bets with negative EV

4 of 27 events (14.8%) pass ≥75% gates with EV ≤ $0 — the ≥75%-fraction rule never blocks them because the expected_value_edge gate is the ONLY gate that needs to fail, and the fraction allowance is 25%. With 10 gates, a single failed edge gate passes the 75% bar. This is a real governance hole, not a rounding nit.

| Ticker | League | Model p | Price | EV $/ctr | Gates | Tier |
|---|---|---|---|---|---|---|
| KXNBAGAME-26DEC26INDUTA-UTA | NBA | 0.390 | $0.43 | $-0.0574 | 8/10 | None |
| KXNBAGAME-26DEC26CHAATL-CHA | NBA | 0.226 | $0.36 | $-0.0530 | 8/10 | None |
| KXNFLGAME-26DEC27TENLV-TEN | NFL | 0.310 | $0.42 | $-0.1119 | 9/10 | None |
| KXNCAAFGAME-26DEC28ARMYVT-VT | NCAA_FOOTBALL | 0.547 | $0.58 | $-0.0502 | 8/10 | None |

**Recommended fix (logged, not applied):** make the expected_value_edge gate a HARD gate, or require `EV > min_edge_prob` as a precondition to any TRADE decision. Report-only here; the governance owner (see Recent claims) owns the change.

## Legacy v1 integer ladder vs standardized 1-unit ladder

The v1 ladder (`units_for_trade`, retained for pre-registration history) sizes 0-5 integer units from edge_pct and disagreement. The standardized v2 ladder never exceeds 1.0 unit — this is the point of standardization. Same inputs, same slate:

| # | Ticker | League | v1 units | v2 standardized units | Tier | Gate decision |
|---|---|---|---|---|---|---|
| 1 | KXNFLGAME-26DEC26CININD-IND | NFL | 5 | 0.25 | Low | TRADE |
| 2 | KXNFLGAME-26DEC27CARPIT-PIT | NFL | 5 | 0.25 | Low | TRADE |
| 3 | KXNFLGAME-26DEC27CLEBAL-CLE | NFL | 5 | 0.25 | Low | TRADE |
| 4 | KXNFLGAME-26DEC27LACMIA-MIA | NFL | 5 | 0.25 | Low | TRADE |
| 5 | KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | NCAA_FOOTBALL | 5 | 1.00 | High | TRADE |
| 6 | KXNCAAFGAME-26DEC30LOUAUB-LOU | NCAA_FOOTBALL | 5 | 0.25 | Low | TRADE |
| 7 | KXNCAAFGAME-26DEC31FLANEB-NEB | NCAA_FOOTBALL | 5 | 0.25 | Low | TRADE |
| 8 | KXNCAAFGAME-27JAN02OHIONDSU-OHIO | NCAA_FOOTBALL | 5 | 0.25 | Low | TRADE |
| 9 | KXNCAAWBGAME-26DEC27ALCNLSU-LSU | NCAA_WOMENS_BASKETBALL | 5 | 0.25 | Low | NO_TRADE |
| 10 | KXNCAAFGAME-26DEC26JMUPITT-PITT | NCAA_FOOTBALL | 2 | 1.00 | High | TRADE |

| **Mean across slate** | | | **1.81** | **0.157** | | |
| **Max** | | | **5** | **1.0** (hard cap) | | |

## Hard-gate counterfactual (expected_value_edge as hard gate)

If EV ≤ 0 were a hard no-trade (currently a soft gate), 13 → 9 TRADE decisions (−4 events).

| # | Event flipping TRADE → NO_TRADE | EV $/ctr |
|---|---|---|
| 1 | KXNBAGAME-26DEC26INDUTA-UTA | $-0.0574 |
| 2 | KXNBAGAME-26DEC26CHAATL-CHA | $-0.0530 |
| 3 | KXNFLGAME-26DEC27TENLV-TEN | $-0.1119 |
| 4 | KXNCAAFGAME-26DEC28ARMYVT-VT | $-0.0502 |

Under the standardized ladder the 4 flipped events carry **0.00 units** (None tier — EV ≤ 0), so the governance fix removes misleading TRADE decisions rather than staked exposure (notional PnL change $0.00).
The misleading flag matters for the audit trail: 4 events would be recorded as 'TRADE' while staking 0 units — a decision and a staking tier that disagree by construction.

## All events ranked by units at risk (top 10 to review)

| # | Ticker | League | Units | EV $/ctr | Kelly | Disagreement | Gates | Decision |
|---|---|---|---|---|---|---|---|---|
| 1 | KXNCAAFGAME-26DEC26JMUPITT-PITT | NCAA_FOOTBALL | 1.00 | $0.2049 | 0.035 | 0.022 | 10/10 | TRADE |
| 2 | KXNCAAFGAME-26DEC28DUKEARIZ-DUKE | NCAA_FOOTBALL | 1.00 | $0.0667 | 0.123 | 0.001 | 10/10 | TRADE |
| 3 | KXNCAAWBGAME-26DEC27ALCNLSU-LSU | NCAA_WOMENS_BASKETBALL | 0.25 | $0.3225 | 0.739 | 0.239 | 7/10 | NO_TRADE |
| 4 | KXNCAAFGAME-26DEC31FLANEB-NEB | NCAA_FOOTBALL | 0.25 | $0.1726 | 0.327 | 0.302 | 8/10 | TRADE |
| 5 | KXNCAAFGAME-26DEC30LOUAUB-LOU | NCAA_FOOTBALL | 0.25 | $0.1710 | 0.270 | 0.190 | 9/10 | TRADE |
| 6 | KXNFLGAME-26DEC27LACMIA-MIA | NFL | 0.25 | $0.1482 | 0.237 | 0.159 | 9/10 | TRADE |
| 7 | KXNFLGAME-26DEC27CLEBAL-CLE | NFL | 0.25 | $0.1372 | 0.261 | 0.224 | 9/10 | TRADE |
| 8 | KXNFLGAME-26DEC27CARPIT-PIT | NFL | 0.25 | $0.1355 | 0.262 | 0.099 | 9/10 | TRADE |
| 9 | KXNFLGAME-26DEC26CININD-IND | NFL | 0.25 | $0.0821 | 0.110 | 0.356 | 9/10 | TRADE |
| 10 | KXNCAAFGAME-27JAN02OHIONDSU-OHIO | NCAA_FOOTBALL | 0.25 | $0.0757 | 0.111 | 0.104 | 8/10 | TRADE |

## Open questions (to significantly improve performance)

1. Why does the High tier (1.00 unit) fire for only 2/27 events? Is the disagreement cap (0.03) too tight for this slate, or is the estimator pair genuinely that inconsistent? Should High/Medium thresholds be re-tuned per league based on measured per-league estimator agreement?
2. The gate-allowed trades with negative EV: should EV>0 be a hard gate (expected_value_edge), or is the current ≥75%-fraction rule intentional? What is the empirical EV distribution of gate-allowed events vs gate-rejected events?
3. Which side of the market should the standardized ladder be evaluated on — the yes-side sim blend or the traded-side model_prob? Is the sim-vs-gate side asymmetry a bug to fix now?
4. How should the Low 0.25-unit default be reconsidered when Kelly > 0.35? The standardized cap is by design, but the cross-check flags should influence the report (and eventually the pre-registration).
5. Does the hard-gate counterfactual (expected_value_edge as hard gate) belong in the pre-registration? It turns 4 TRADE decisions into NO_TRADE without changing staked exposure (the flipped events carry 0.00 units). Is this the policy you want to freeze, or is the current ≥75%-fraction rule intentional? Re-tune the fraction rule against this finding.
6. Should per-league standardization exist (NBA vs NFL vs NCAA-F vs NCAA-WB)? NFL events cluster at high odds (0.4-0.7), NCAA football at 0.2-0.8 — a single ladder cannot be equally sharp across the slate. Test per-league tier thresholds.
7. Should the standardized 1-unit system be conditioned on market liquidity (open_interest, volume)? Full slate has events with bid=0/ask=1.0 (no liquidity) — should these be hard-excluded rather than sized?
8. Should the EV math use the effective ask the market would give at execution (ask + half-spread) rather than last_price? Sensitivity to the spread should be published as a range, not a point.
9. What is the realized calibration of the blend_win_prob vs the eventual outcome? (n→100, seeded replay n=12 is the current floor.)
10. Should the standardization study be repeated nightly after settlement to close the loop (gate-allowed events that settled, realized PnL vs the ladder's expectation)?

## Limitations & caveats

- READ-ONLY study: no trades placed, no shared outputs modified; this report does not duplicate `reports/RANKINGS.md` or the dashboard.
- Sim JSON (blend_win_prob on the yes-side) and gate JSON (model_prob on the traded side) are evaluated on opposite sides of the market for some events (e.g. NBA-401910188: sim blend 0.774 vs gate model 0.226 = 1 - 0.774). All derived numbers here use the gate JSON side consistently. This asymmetry is flagged as a data-integrity issue for the integration owner.
- EV ranks events at the LAST observed price; market microstructure (bid/ask spread) is not included in the EV math beyond the assumed 7% fee.
- Bankroll is the demo baseline ($1000); units are notional (1 unit = $10).
- Kelly cross-check assumes an uncorrelated game slate; the daily-parlay correlation is NOT modeled here.

## Reproducibility

```bash
python sh_5d218550__staking_standardization.py --root . --json-out /tmp/standardization.json
```
