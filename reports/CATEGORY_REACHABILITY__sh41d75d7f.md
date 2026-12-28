# Kalshi DEMO category reachability & universe map (sh41d75d7f)

- Run (UTC): `2026-12-28T00:41:05Z`  ·  base URL: `https://external-api.demo.kalshi.co/trade-api/v2`
- Requests: 240 (public GET only; no orders, no credentials)
- Events seen: 17712 (truncated: False)  ·  Markets seen: 30000 (truncated: True)
- **Eligibility tested: False** - this probe cannot place orders, so tradability per category is NOT verified here.

## Category table (open markets, ranked)

| Category | Universe label | Open events | Series | Open markets | Two-sided books | Median sec to close | Documented geo-block |
|---|---|---:|---:|---:|---:|---:|:---:|
| Sports | sports | 4989 | 1033 | 22514 | 1572 | 177534.5 | yes |
| Crypto | crypto | 419 | 117 | 5380 | 30 | 58734.5 | no |
| Climate and Weather | weather | 414 | 279 | 760 | 131 | 105474.5 | no |
| Financials | finance | 1135 | 789 | 597 | 1 | 76674.5 | no |
| Economics | economics | 650 | 493 | 463 | 8 | 656334.5 | no |
| Science and Technology | tech and science | 216 | 151 | 104 | 3 | 829134.5 | no |
| Politics | politics | 1216 | 1119 | 96 | 2 | 5458674.5 | yes |
| Entertainment | other | 902 | 363 | 56 | 0 | 620274.5 | no |
| Elections | elections | 7132 | 759 | 17 | 0 | 34697934.5 | yes |
| Commodities | commodities | 222 | 85 | 12 | 0 | 76734.5 | no |
| Test | other | 2 | 2 | 1 | 0 | 1134.5 | no |
| (blank) | other | 1 | 1 | 0 | 0 | None | no |
| AI | other | 4 | 4 | 0 | 0 | None | no |
| Business | other | 1 | 1 | 0 | 0 | None | no |
| Companies | companies | 162 | 145 | 0 | 0 | None | no |
| Health | other | 7 | 7 | 0 | 0 | None | no |
| Mentions | mentions | 207 | 206 | 0 | 0 | None | yes |
| Science & Technology | other | 1 | 1 | 0 | 0 | None | no |
| Social | other | 11 | 11 | 0 | 0 | None | no |
| Transportation | other | 3 | 3 | 0 | 0 | None | no |
| World | other | 8 | 8 | 0 | 0 | None | no |
| harrison-test | other | 9 | 9 | 0 | 0 | None | no |
| test_category | other | 1 | 1 | 0 | 0 | None | no |

## Universe coverage

| Universe label | Observed Kalshi categories |
|---|---|
| weather | Climate and Weather |
| culture | **none observed** |
| crypto | Crypto |
| elections | Elections |
| politics | Politics |
| tech and science | Science and Technology |
| mentions | Mentions |
| economics | Economics |
| commodities | Commodities |
| finance | Financials |
| companies | Companies |
| sports | Sports |

## Documented geo-block (not re-tested)

Categories named in the observed 403: Sports, Elections, Politics, Culture, Tech and Science, Mentions.
Categories absent from that list were NOT observed blocked, but were also NOT tested by an order.

> Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions.

Source: reports/LIMITATIONS.md rows 62-64; issue #110 (observed, not re-tested here)

