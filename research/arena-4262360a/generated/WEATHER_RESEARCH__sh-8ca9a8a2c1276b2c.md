# WEATHER MARKET RESEARCH

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests, not official statistics, live quotes, verified demo fills, or evidence of profitable betting. Verified-demo performance is reported separately and is zero in this harness.

Strategy: `SH-STRAT-005-walkforward-calibration-v1`
Pre-registration SHA-256: `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 104, 'first_bad_seq': None}**

> The supplied weather rows are synthetic fixtures. They demonstrate the event-study calculation only; they are not NWS observations or Kalshi weather quotes.

| Metric | Value |
|---|---|
| Revisions | 3 |
| Paired revision/price events | 2 |
| Beta: Δprice per forecast unit | 0.03 |
| Correlation(Δforecast, Δprice) | 1 |
| Latest actual vs nearest forecast | {'ticker': 'PAPER-WEATHER', 'actual_ts': 1797769800.0, 'actual_value': 67.0, 'source': 'seed-fixture://synthetic-weather-actual', 'status': 'prior_forecast_available', 'forecast_ts': 1797769500.0, 'forecast_value': 61.0, 'absolute_error': 6.0} |

## Per-ticker revision response

| Ticker | Paired events | Beta | Correlation |
|---|---|---|---|
| PAPER-WEATHER | 2 | 0.03 | 1 |

## Actual vs prior forecast

| Ticker | Actual ts | Actual | Forecast ts | Forecast | Absolute error | Status |
|---|---|---|---|---|---|---|
| PAPER-WEATHER | 1.79777e+09 | 67 | 1.79777e+09 | 61 | 6 | prior_forecast_available |

## Revision event windows

| Ticker | Revision ts | Forecast | Δforecast | Price before | Price after | Δprice | Response seconds |
|---|---|---|---|---|---|---|---|
| PAPER-WEATHER | 1.79777e+09 | 60 | — | 0.42 | 0.41 | -0.01 | 300 |
| PAPER-WEATHER | 1.79777e+09 | 64 | 4 | 0.43 | 0.54 | 0.11 | 300 |
| PAPER-WEATHER | 1.79777e+09 | 61 | -3 | 0.55 | 0.45 | -0.1 | 300 |

Interpretation: a positive beta or a lagged response is only a candidate research pattern. Forecast revisions, actual weather, and unexpected events must be joined to verified timestamps before any trading inference.
