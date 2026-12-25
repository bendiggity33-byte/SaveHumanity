# sh_030118ca — Validation gates design (10 gates per event, 75% rule)

**Session:** arena-030118ca-savehumanity · **Branch:** arena/030118ca-savehumanity

## Rule (from the project requirements)
> "Allow up to 75% validation gates passed to place trade. Create up to ten different validation gates per event."

> **Note on semantics (flagged for manual review):** The literal phrasing is ambiguous. This session reads it as **"at least 75% of gates must pass to place the trade"** (i.e., up to 2 of 10 gates may fail). That is the conventional best-signal interpretation: best signals travel through stricter gates, not weaker ones. If you intended "at most 75% passed", that would admit the *weakest* signals to trading — the opposite of the locked design intent ("validation gates that select only the best performing signals"). **Flagged as an ambiguous item in the limitations log for manual review.**

## The 10 gates (per event, up to 10)
| # | Gate | Severity | Failure means |
|---|------|----------|----------------|
| 1 | data freshness (≤2.0h) | critical | trading on stale verified data — refuse |
| 2 | two-estimator disagreement ≤10pp | critical | headline signals disagree — refuse |
| 3 | out-of-sample log-loss ≤ benchmark | standard | model beats benchmark only in-sample — refuse |
| 4 | expected value ≥ threshold (≥3% edge per unit stake) | critical | no edge at price — refuse |
| 5 | home-court pinned to measured rate | standard | fitting-free assumption — require measured home win rate |
| 6 | luck z-score within noise band (|z| ≤ 1.96) | standard | team relies on luck — refuse |
| 7 | parlay rho measured (not independence) | standard | parlay price assumes independence — refuse |
| 8 | market-anchored prior (model blended with closing line) | standard | model line used unblended — flag |
| 9 | official source coverage (every row links official URL) | critical | unverified rows — refuse |
| 10 | injury/forecast freshness (≤12h sports; ≤4h weather) | standard | stale injury/forecast context — flag |

## Gate-pass allowance (75% rule)
- **Default: ≥ 0.75 fraction must pass to place the trade.**
- **Critical gates (1, 2, 4, 9) must all pass regardless of fraction.**
- If the assignment above is amended, set `PASS_FRACTION_REQUIRED` in `validation_gates__fccf2400b324d3b8.py` and update the frozen preregistration accordingly.

## Stake logic
- **1-unit confidence system:** a trade of size **1 unit** is only taken when `confidence_fraction` (gates passed / total) ≥ 0.75. Else **0 units** (no bet).
- 1 unit = **1% of current virtual bankroll** (illustrative default; `10.0` units of ~1k virtual bankroll ≈ $10 per unit in the demo tracker). Never more than a hard cap regardless of confidence (screening in production policy).

## Pre-registration
Before the first bet, a frozen preregistration file is produced (see `docs/pre_registration_template__7a9d6dcc77e4204e.md`) recording the exact signal, thresholds, universe and settlement rule.

## Where the 75% default comes from
- Standard accepted practice for "best signals only": the stricter the gate-load the event must survive, the more it separates from noise. 75% allows 2 of 10 failures without allowing un-validated trades.
- At settlement, we compute realized ROI by threshold (75% vs 80% vs 90%) and **publish the ranking**. Empirical performance decides whether the default is raised or lowered.

## Gate-tuning discipline
- Gates **never** get tuned to in-sample data. Gates are frozen in the preregistration; anything that changes one is a new preregistration.
