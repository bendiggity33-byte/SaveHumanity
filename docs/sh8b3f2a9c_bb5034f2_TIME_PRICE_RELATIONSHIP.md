# TIME–PRICE RELATIONSHIP

Generated 2026-12-25T21:27:48.180789+00:00. Series stored in data/sh8b3f2a9c_8753329b_time_price.jsonl (price USD + epoch seconds per observation, from Kalshi 1m candlesticks when reachable; sandbox egress to Kalshi is blocked so local runs may collect 0 rows — Actions collects live).

Sharp moves >= $0.1: 0

_None detected this run._

## Analytics over stored series (price USD vs epoch seconds)
_No time-price observations stored yet (live poll/WS in GitHub Actions populates data/sh8b3f2a9c_8753329b_time_price.jsonl)._

Interpretation guide: lag-1 autocorr of diffs near 0 = no simple serial edge in changes; negative = mean reversion at sampling frequency; realized diff-SD scales with time-to-expiry (test Q3/Q6 by bucketing entries by seconds-to-expiry).

## Weather note
See WEATHER_MARKET_RESEARCH doc: forecast issuance/revision timestamps are aligned to candlestick ts to test revision-vs-level effects (Q6).
