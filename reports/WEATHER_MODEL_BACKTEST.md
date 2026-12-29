# Weather rain-month model — out-of-sample backtest

Generated: 2026-12-29T03:14:07Z · UID h2b8c5e64f3 · session arena/00b08ac8

Model: climatological `p_rain_day` fitted on years <= **2022**, converted to `P(>=1 rain day in the month)`; scored against the recorded outcome of each held-out year. No market prices are used anywhere, so this cannot leak the price into validation.

## Aggregate (pairs with >= 3 held-out years)

No (city, month) pair has held-out years yet. Collect normals first (`scripts/h6a1f0d93c4__collect_weather_normals.py`).

## Per (city, month)

| city | month | train yrs | held-out | p_pred | observed | Brier | Brier 0.5 | usable |
|---|---|---|---|---|---|---|---|---|

## Failures and limits (kept visible)

- Pairs with fewer than 3 held-out years are shown but excluded from the aggregate: a single January is not evidence.
- ERA5 grid cells differ from the exact settlement station used by the exchange, so a fraction of the residual is representativeness error, not model error.
- `P(>=1 rain day)` assumes independence across days within a month; the year-level bootstrap SE (not this backtest) is what the AGREEMENT/SAMPLE_MC gates consume, and the backtest Brier is the check on that assumption.
- No market comparison is possible here because no resolved weather market with stored prices exists in the demo DB yet (see FLAGGED FOR REVIEW).

