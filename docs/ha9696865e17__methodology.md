# METHODOLOGY — hypothesis, gates, staking, and the scientific protocol

This document is the frozen method. It is written before the results it describes, so
that no result can be rationalised afterwards. Any change to it must be logged in
`reports/he1a4b08ed0a__suggestions_report.md` with the date and the reason.

## 1. Hypothesis

**H1.** Full-game simulation results provide a usable basis for entering a position in a
sports market.

**H0.** They do not: after fees, a strategy built on the simulation has ROI ≤ 0 and/or a
worse probabilistic score (Brier) than the market's own price.

### Falsification criteria (pre-registered)

H1 is rejected if, over a settled sample:

1. ROI after modelled fees ≤ 0, **or**
2. model Brier score is worse than the market Brier score, **or**
3. realized win rate falls outside the calibration band (|realized − predicted| > 0.10 in any probability bucket).

Sample convention: no verdict before 30 settled trades. Before that the verdict is
*insufficient sample*, which is a statement about evidence, not about the method.

## 2. Data protocol

| Input | Official source | Freshness limit | Gate |
|-------|-----------------|-----------------|------|
| Schedule / standings | `stats.nba.com`, `nflverse.nflverse.com`, `stats.ncaa.org` | 24 h | data_freshness_provenance |
| Team stats (traditional, opponent, advanced) | same | 48 h | data_freshness_provenance |
| Injury report (PDF) | `official.nba.com/injury-report`, `nfl.com/injuries` | 12 h | injury_certainty |
| Weather forecast | `api.weather.gov`, `noaa.gov` | 3 h | data_freshness_provenance |
| Market price / orderbook | Kalshi **demo** REST + WebSocket | 300 s | market_liquidity |
| Results (per-game finals) | official league scoreboards | daily | settlement |

Every payload carries a provenance record: source, URL, retrieval timestamp, and whether
the source is on the official allowlist. Seed fallbacks are tagged `seed_fallback: true`
and can never satisfy the provenance gate — that is the point of the gate.

## 3. Two independent estimators

The headline confidence signal is **disagreement**, not a blended rating.

- **Estimator A (pace/possession).** Expected score = pace/100 × (off_rtg + opponent_def_rtg)/2, plus the pinned home edge. Win probability from a normal margin model (margin σ ≈ 12 points NBA).
- **Estimator B (rating + market-anchored prior).** A rating-derived probability blended with the closing market probability, weighted by measured out-of-sample log-loss (lower loss ⇒ more weight).

Home-court advantage is **pinned**, not fitted: `edge = 12 × logit(measured_home_win_rate)`
with a measured home-win rate of 0.575 ⇒ ≈ 2.4 points. Fitting it would let the model
absorb whatever bias the sample happens to contain.

Disagreement = |A − B|. The blend (0.5A + 0.5B) sits underneath and is used for sizing
only; the disagreement decides whether a trade is worth discussing at all.

## 4. Luck is a z-score, and it can veto

For each team, `z = (actual wins − expected wins) / sqrt(n·p·(1−p))`.
A strategy leaning on a team with |z| ≥ 2 is refused: the record is noise, not edge.

## 5. Ten validation gates, 75% to trade

A trade is allowed when **at least 8 of 10** gates pass. All ten are evaluated for every
event, including events we reject, so the rejection reasoning is on the record.

1. `data_freshness_provenance` — inputs fresh and from an allowlisted official source
2. `simulation_convergence` — Monte Carlo standard error ≤ 0.01
3. `estimator_agreement` — |A − B| ≤ 0.08
4. `expected_value_edge` — EV after fees ≥ 0.03
5. `luck_band` — |z| < 2 for both sides
6. `injury_certainty` — no unresolved key-player status
7. `rest_travel_sanity` — rest / B2B / 3-in-4 / travel modelled and not extreme
8. `market_liquidity` — book depth ≥ 25 contracts
9. `risk_reward` — reward:risk ≥ 1.0
10. `preregistration_ledger` — strategy pre-registered, pick hash published before tip

Replay (backtest) runs cannot re-fetch historical provenance offline, so exactly that one
gate can be **explicitly waived**, printed as `waived_replay: true` on the gate record and
counted in the decision reasoning. Nothing else is ever waived.

## 5b. Fees and price floors

Fees are not a constant. The modelled cost is Kalshi's published schedule,
`0.07 × price × (1 − price)` per contract, with a 1¢ minimum per order, and it is
subtracted from the market price before the expected-value gate sees it. Contracts below
**$0.05** fail the liquidity gate outright: at that price the fee dominates the edge and
the book is usually too thin to exit.

## 6. 1-unit confidence staking

1 unit = 1% of the demo bankroll ($10 on $1,000).

| Units | Label | Condition |
|-------|-------|-----------|
| 1.0 | High | disagreement ≤ 0.03 and EV ≥ 0.05 |
| 0.5 | Medium | disagreement ≤ 0.08 and EV ≥ 0.02 |
| 0.25 | Low | otherwise |

Kelly is computed but capped at 25% of a unit; the stake is the smaller of the unit stake
and the capped-Kelly stake. Reward:risk is reported on every position.

## 7. Ledger and settlement

- Every pick is hashed (`sha256(prev_hash ‖ canonical_record)`) and the hash is published **before tip**.
- Settlement happens only from a verified official final score, and the settlement stamp (time + source + final score) stays visible on the record.
- `verify_chain` re-derives every hash; a single edited byte breaks the chain and the dashboard reports it.

## 8. Live tracking and the time–price question

Every tracked market is sampled continuously (target: 60 s) and stored as
`(market, timestamp, price)`. Moves ≥ $0.10 in either direction are flagged and paired
with official news sources for attribution. The reported statistic is the correlation
between timestamp and price within an event, plus the largest single move, so
"price as a function of time" is measured rather than asserted.

## 9. Settlement of positions

Positions are held to resolution (no discretionary exits) in the current method. Exits are
a separate, pre-registered strategy if introduced; they cannot be added mid-sample.

## 10. What this method cannot do yet

See `reports/he963a0e701c__limitations_report.md`. In short: this build environment has no
egress to the official sports endpoints and no Kalshi credentials, so offline rows are
labelled seed/replay data. The identical code path runs in GitHub Actions with live
access and the demo secrets.
