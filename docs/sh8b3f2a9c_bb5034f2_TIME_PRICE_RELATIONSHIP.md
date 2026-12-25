# TIME–PRICE RELATIONSHIP

Generated 2026-12-25T22:50:56.964100+00:00. Series stored in data/sh8b3f2a9c_8753329b_time_price.jsonl (price USD + epoch seconds per observation, from Kalshi 1m candlesticks when reachable; sandbox egress to Kalshi is blocked so local runs may collect 0 rows — Actions collects live).

Sharp moves >= $0.1: 0

_None detected this run._

## Analytics over stored series (price USD vs epoch seconds)
| Ticker | n obs | Span (s) | First $ | Last $ | Change $ | Diff SD | Lag-1 autocorr | Max drawdown | Sharp ≥$0.10 |
|---|---|---|---|---|---|---|---|---|---|
| KXNBAGAME-26DEC28MINDEN-MIN | 1 | 0 | 0.47 | 0.47 | 0.0 | 0.0 | None | 0.0 | 0 |
| KXNBAGAME-26DEC29HOULAL-HOU | 1 | 0 | 0.57 | 0.57 | 0.0 | 0.0 | None | 0.0 | 0 |
| KXNBAGAME-26DEC29HOULAL-LAL | 1 | 0 | 0.54 | 0.54 | 0.0 | 0.0 | None | 0.0 | 0 |
| KXNBAGAME-26DEC29MILOKC-MIL | 1 | 0 | 0.29 | 0.29 | 0.0 | 0.0 | None | 0.0 | 0 |
| KXNBAGAME-26DEC29MILOKC-OKC | 1 | 0 | 0.75 | 0.75 | 0.0 | 0.0 | None | 0.0 | 0 |

Interpretation guide: lag-1 autocorr of diffs near 0 = no simple serial edge in changes; negative = mean reversion at sampling frequency; realized diff-SD scales with time-to-expiry (test Q3/Q6 by bucketing entries by seconds-to-expiry).

## Weather note
See WEATHER_MARKET_RESEARCH doc: forecast issuance/revision timestamps are aligned to candlestick ts to test revision-vs-level effects (Q6).
