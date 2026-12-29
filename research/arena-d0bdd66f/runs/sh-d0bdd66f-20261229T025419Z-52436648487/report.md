# Kalshi DEMO read-only collection — arena/d0bdd66f

- Run: `sh-d0bdd66f-20261229T025419Z-52436648487`
- Started: `2026-12-29T02:54:19.894873Z`
- Authenticated: **True**; orders placed: **0**
- Open markets unique: **9355**
- Historical markets unique: **2000**
- All Kalshi requests were GETs to allowlisted DEMO hosts; redirects were refused.
- Balance values, credentials, signatures, and raw authentication payloads were not persisted.
- Settlement fields are Kalshi-provided fields, not independent official-outcome proof.

## Categories

| Category | Open markets | Strict two-sided | Boundary | Crossed | Missing | Median sec to close |
|---|---:|---:|---:|---:|---:|---:|
| Climate and Weather | 22 | 0 | 22 | 0 | 0 | 189518704.98491216 |
| Companies | 42 | 0 | 42 | 0 | 0 | 94961044.98491216 |
| Crypto | 376 | 0 | 376 | 0 | 0 | 201747904.98491216 |
| Economics | 822 | 3 | 819 | 0 | 0 | 192018844.98491216 |
| Elections | 1757 | 3 | 1754 | 0 | 0 | 90245104.98491216 |
| Entertainment | 187 | 0 | 187 | 0 | 0 | 126533104.98491216 |
| Financials | 37 | 0 | 37 | 0 | 0 | 126471904.98491216 |
| Politics | 302 | 0 | 302 | 0 | 0 | 97639444.98491216 |
| Science and Technology | 210 | 0 | 210 | 0 | 0 | 94910644.98491216 |
| Social | 1 | 0 | 1 | 0 | 0 | 315749104.98491216 |
| Sports | 596 | 1 | 595 | 0 | 0 | 122436244.98491216 |
| Test | 1 | 0 | 1 | 0 | 0 | 94961104.98491216 |
| World | 2 | 0 | 2 | 0 | 0 | 2290730644.984912 |
| unmapped | 5000 | 377 | 4623 | 0 | 0 | 248704.98491215706 |

## Requested universe coverage

| Requested label | Status | Observed categories | Open markets |
|---|---|---|---:|
| sports | observed | Sports | 596 |
| weather | observed | Climate and Weather | 22 |
| culture | not_observed_in_this_snapshot | — | 0 |
| elections | observed | Elections | 1757 |
| politics | observed | Politics | 302 |
| mentions | not_observed_in_this_snapshot | — | 0 |
| crypto | observed | Crypto | 376 |
| economics | observed | Economics | 822 |
| finance | observed | Financials | 37 |
| commodities | not_observed_in_this_snapshot | — | 0 |
| companies | observed | Companies | 42 |
| technology | observed | Science and Technology | 210 |
| science | observed | Science and Technology | 210 |

## Requested series coverage

The `/series` listing is complete when its stage has no cursor. Counts below are
unique series with explicit Kalshi category labels, not inferred ticker matches.

| Requested label | Status | Series | Observed categories |
|---|---|---:|---|
| sports | observed | 4523 | Sports |
| weather | observed | 680 | Climate and Weather |
| culture | observed | 2 | Culture |
| elections | observed | 2908 | Elections |
| politics | observed | 2776 | Politics |
| mentions | observed | 503 | Mentions |
| crypto | observed | 364 | Crypto |
| economics | observed | 1047 | Economics |
| finance | observed | 1725 | Finance, Financials |
| commodities | observed | 249 | Commodities |
| companies | observed | 398 | Companies |
| technology | observed | 426 | Science and Technology |
| science | observed | 426 | Science and Technology |

## Limitations and errors

- events: page cap reached; truncation=True
- open_markets: page cap reached; truncation=True
- settled_markets: page cap reached; truncation=True
- historical_markets: page cap reached; truncation=True
- candlestick skipped for KXNFLTD-26DEC28NYGDET-DETCWILSON86-1: no verified series join
- candlestick skipped for KXNFLRECYDS-26DEC28NYGDET-DETASTBROWN14-80: no verified series join
- candlestick skipped for KXNFLRECYDS-26DEC28NYGDET-DETASTBROWN14-140: no verified series join
- candlestick skipped for KXNFLTD-26DEC28NYGDET-DETASTBROWN14-1: no verified series join

No profitability, trade, ROI, or composite ranking is claimed by this collection run.
