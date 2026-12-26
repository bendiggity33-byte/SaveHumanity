# PRICE × TIME RESEARCH

> **PAPER-ONLY WALK-FORWARD RESEARCH — NO ORDERS PLACED.**
> Synthetic fixtures are mechanism tests, not official statistics, live quotes, verified demo fills, or evidence of profitable betting. Verified-demo performance is reported separately and is zero in this harness.

Strategy: `SH-STRAT-005-walkforward-calibration-v1`
Pre-registration SHA-256: `d8a842ed69743e7617d2a93a834ab7a9b2852b4ffce0f193c2b9edbdfb06cfd8`
Execution policy: **PAPER_ONLY_NO_ORDERS**
Ledger verification: **{'ok': True, 'entries': 104, 'first_bad_seq': None}**

> Synthetic price series only. News links are copied only when present on a tick; no causal news attribution is invented.

| Metric | Value |
|---|---|
| Ticks | 8 |
| First price $ | 0.4 |
| Last price $ | 0.46 |
| Slope $ / second | 4.36508e-05 |
| Correlation(time, price) | 0.557779 |

## Per-ticker time-price series

| Ticker | Ticks | First $ | Last $ | Slope $ / second | Correlation |
|---|---|---|---|---|---|
| PAPER-WEATHER | 8 | 0.4 | 0.46 | 4.36508e-05 | 0.557779 |

## Sharp moves ≥ $0.10 (same ticker only)

| Ticker | From $ | To $ | Δ $ | Seconds between | News status | News URLs |
|---|---|---|---|---|---|---|
| PAPER-WEATHER | 0.43 | 0.54 | 0.11 | 300 | not_attributed |  |
| PAPER-WEATHER | 0.55 | 0.45 | -0.1 | 300 | not_attributed |  |

The time-price series is stored with epoch seconds and seconds-to-close where available. A sharp move is an alert for review, not proof that news caused it.
