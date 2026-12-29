# Weather rain-month model — out-of-sample backtest

Generated: 2026-12-29T04:01:52Z · UID h2b8c5e64f3 · session arena/00b08ac8

Model: climatological `p_rain_day` fitted on years <= **2022**, converted to `P(>=1 rain day in the month)`; scored against the recorded outcome of each held-out year. No market prices are used anywhere, so this cannot leak the price into validation.

## Aggregate (pairs with >= 3 held-out years)

No (city, month) pair produced usable held-out evidence: 20 of 20 pairs are degenerate (constant outcome or saturated 0/1 predictions) and the rest have too few held-out years. Empty aggregate is the correct result here — it is the difference between 'we cannot tell' and 'the model works'.

## Per (city, month)

| city | month | train yrs | held-out | p_pred | observed | Brier | Brier 0.5 | usable |
|---|---|---|---|---|---|---|---|---|
| Albuquerque | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Albuquerque | 12 | 6 | 3 | 0.998 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Atlanta | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Atlanta | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Austin | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Austin | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Boston | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Boston | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Charlotte | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Chicago | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Chicago | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| College Station | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| College Station | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Columbus | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Columbus | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Dallas | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Dallas | 12 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Denver | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Denver | 12 | 6 | 3 | 0.998 | 1.00 | 0.0000 | 0.2500 | degenerate |
| Detroit | 01 | 6 | 3 | 1.000 | 1.00 | 0.0000 | 0.2500 | degenerate |

## Failures and limits (kept visible)

- Pairs with fewer than 3 held-out years are shown but excluded from the aggregate: a single January is not evidence.
- ERA5 grid cells differ from the exact settlement station used by the exchange, so a fraction of the residual is representativeness error, not model error.
- `P(>=1 rain day)` assumes independence across days within a month; the year-level bootstrap SE (not this backtest) is what the AGREEMENT/SAMPLE_MC gates consume, and the backtest Brier is the check on that assumption.
- No market comparison is possible here because no resolved weather market with stored prices exists in the demo DB yet (see FLAGGED FOR REVIEW).

