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
| Climate and Weather | 22 | 0 | 22 | 0 | 0 | 189518459.11200738 |
| Companies | 42 | 0 | 42 | 0 | 0 | 94960799.11200738 |
| Crypto | 376 | 0 | 376 | 0 | 0 | 201747659.11200738 |
| Economics | 822 | 3 | 819 | 0 | 0 | 192018599.11200738 |
| Elections | 7757 | 3 | 7754 | 0 | 0 | 90244859.11200738 |
| Entertainment | 187 | 0 | 187 | 0 | 0 | 126532859.11200738 |
| Financials | 37 | 0 | 37 | 0 | 0 | 126471659.11200738 |
| Politics | 302 | 0 | 302 | 0 | 0 | 97639199.11200738 |
| Science and Technology | 210 | 0 | 210 | 0 | 0 | 94910399.11200738 |
| Social | 1 | 0 | 1 | 0 | 0 | 315748859.1120074 |
| Sports | 647 | 34 | 613 | 0 | 0 | 111150059.11200738 |
| Test | 1 | 0 | 1 | 0 | 0 | 94960859.11200738 |
| World | 2 | 0 | 2 | 0 | 0 | 2290730399.112007 |
| unmapped | 19910 | 900 | 19010 | 0 | 0 | 166559.11200737953 |

## Requested universe coverage

| Requested label | Status | Observed categories | Open markets |
|---|---|---|---:|
| sports | observed | Sports | 647 |
| weather | observed | Climate and Weather | 22 |
| culture | not_observed_in_this_snapshot | — | 0 |
| elections | observed | Elections | 7757 |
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

No profitability, trade, ROI, or composite ranking is claimed by this collection run.
