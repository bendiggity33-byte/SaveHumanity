# Kalshi DEMO category reachability & universe map (sh41d75d7f)

- Run (UTC): `2026-12-28T00:39:28Z`  ·  base URL: `https://external-api.demo.kalshi.co/trade-api/v2`
- Requests: 61 (public GET only; no orders, no credentials)
- Events seen: 6000 (truncated: True)  ·  Markets seen: 6000 (truncated: True)
- **Eligibility tested: False** - this probe cannot place orders, so tradability per category is NOT verified here.

## Category table (open markets, ranked)

| Category | Universe label | Open events | Series | Open markets | Two-sided books | Median sec to close | Documented geo-block |
|---|---|---:|---:|---:|---:|---:|:---:|
| (no event in listing) | other | 0 | 0 | 5996 | 51 | 343231.5 | no |
| Climate and Weather | weather | 9 | 9 | 0 | 0 | None | no |
| Companies | companies | 8 | 8 | 0 | 0 | None | no |
| Crypto | crypto | 2 | 1 | 0 | 0 | None | no |
| Economics | economics | 63 | 18 | 0 | 0 | None | no |
| Elections | elections | 5704 | 113 | 0 | 0 | None | yes |
| Entertainment | other | 27 | 21 | 0 | 0 | None | no |
| Financials | finance | 10 | 9 | 0 | 0 | None | no |
| Politics | politics | 61 | 60 | 0 | 0 | None | yes |
| Science and Technology | tech and science | 31 | 30 | 0 | 0 | None | no |
| Social | other | 1 | 1 | 0 | 0 | None | no |
| Sports | sports | 81 | 34 | 0 | 0 | None | yes |
| Test | other | 1 | 1 | 0 | 0 | None | no |
| World | other | 2 | 2 | 0 | 0 | None | no |

## Universe coverage

| Universe label | Observed Kalshi categories |
|---|---|
| weather | Climate and Weather |
| culture | **none observed** |
| crypto | Crypto |
| elections | Elections |
| politics | Politics |
| tech and science | Science and Technology |
| mentions | **none observed** |
| economics | Economics |
| commodities | **none observed** |
| finance | Financials |
| companies | Companies |
| sports | Sports |

## Documented geo-block (not re-tested)

Categories named in the observed 403: Sports, Elections, Politics, Culture, Tech and Science, Mentions.
Categories absent from that list were NOT observed blocked, but were also NOT tested by an order.

> Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions.

Source: reports/LIMITATIONS.md rows 62-64; issue #110 (observed, not re-tested here)

