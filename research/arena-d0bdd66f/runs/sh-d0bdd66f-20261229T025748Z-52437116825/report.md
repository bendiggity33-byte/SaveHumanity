# Kalshi DEMO read-only collection — arena/d0bdd66f

- Run: `sh-d0bdd66f-20261229T025748Z-52437116825`
- Started: `2026-12-29T02:57:48.568152Z`
- Authenticated: **True**; orders placed: **0**
- Open markets unique: **30316**
- Historical markets unique: **5000**
- All Kalshi requests were GETs to allowlisted DEMO hosts; redirects were refused.
- Balance values, credentials, signatures, and raw authentication payloads were not persisted.
- Settlement fields are Kalshi-provided fields, not independent official-outcome proof.

## Categories

| Category | Open markets | Strict two-sided | Boundary | Crossed | Missing | Median sec to close |
|---|---:|---:|---:|---:|---:|---:|
| Climate and Weather | 70 | 31 | 39 | 0 | 0 | 100798.7682390213 |
| Companies | 42 | 0 | 42 | 0 | 0 | 94960798.76823902 |
| Crypto | 376 | 0 | 376 | 0 | 0 | 201747658.76823902 |
| Economics | 822 | 3 | 819 | 0 | 0 | 192018598.76823902 |
| Elections | 7757 | 3 | 7754 | 0 | 0 | 90244858.76823902 |
| Entertainment | 208 | 1 | 207 | 0 | 0 | 126532858.76823902 |
| Financials | 858 | 22 | 836 | 0 | 0 | 53998.7682390213 |
| Politics | 304 | 1 | 303 | 0 | 0 | 97588858.76823902 |
| Science and Technology | 221 | 3 | 218 | 0 | 0 | 94910398.76823902 |
| Social | 1 | 0 | 1 | 0 | 0 | 315748858.768239 |
| Sports | 1188 | 522 | 666 | 0 | 0 | 252058.7682390213 |
| Test | 2 | 0 | 2 | 0 | 0 | 94960858.76823902 |
| World | 2 | 0 | 2 | 0 | 0 | 2290730398.768239 |
| unmapped | 18465 | 354 | 18111 | 0 | 0 | 169258.7682390213 |

## Requested universe coverage

| Requested label | Status | Observed categories | Open markets |
|---|---|---|---:|
| sports | observed | Sports | 1188 |
| weather | observed | Climate and Weather | 70 |
| culture | not_observed_in_this_snapshot | — | 0 |
| elections | observed | Elections | 7757 |
| politics | observed | Politics | 304 |
| mentions | not_observed_in_this_snapshot | — | 0 |
| crypto | observed | Crypto | 376 |
| economics | observed | Economics | 822 |
| finance | observed | Financials | 858 |
| commodities | not_observed_in_this_snapshot | — | 0 |
| companies | observed | Companies | 42 |
| technology | observed | Science and Technology | 221 |
| science | observed | Science and Technology | 221 |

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
- event_details: page cap reached; 1693 event(s) remain
- candlesticks: page cap reached; 11797 eligible market(s) remain

No profitability, trade, ROI, or composite ranking is claimed by this collection run.
