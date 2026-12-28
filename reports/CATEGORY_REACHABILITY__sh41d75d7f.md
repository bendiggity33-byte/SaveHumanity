# Kalshi DEMO category reachability & universe map (sh41d75d7f)

- Run (UTC): `2026-12-28T00:43:46Z`  ·  base URL: `https://external-api.demo.kalshi.co/trade-api/v2`
- Requests: 258 (public GET only; no orders, no credentials)
- Events seen: 17712 (truncated: False)  ·  Markets seen: 167613 (truncated: False)
- **Eligibility tested: False** - this probe cannot place orders, so tradability per category is NOT verified here.

## Category table (open markets, ranked)

| Category | Universe label | Open events | Series | Open markets | Two-sided books | Median sec to close | Documented geo-block |
|---|---|---:|---:|---:|---:|---:|:---:|
| Sports | sports | 4989 | 1033 | 82761 | 3931 | 1865773.9 | yes |
| Elections | elections | 7132 | 759 | 19959 | 263 | 90339373.9 | yes |
| Financials | finance | 1135 | 789 | 15088 | 196 | 1602013.9 | no |
| Entertainment | other | 902 | 363 | 12325 | 250 | 31846573.9 | no |
| Crypto | crypto | 419 | 117 | 10776 | 171 | 62173.9 | no |
| Commodities | commodities | 222 | 85 | 6707 | 89 | 58573.9 | no |
| Economics | economics | 650 | 493 | 5420 | 104 | 3933913.9 | no |
| Politics | politics | 1216 | 1119 | 5325 | 555 | 16031773.9 | yes |
| Mentions | mentions | 207 | 206 | 3068 | 0 | 11709973.9 | yes |
| Climate and Weather | weather | 414 | 279 | 2837 | 209 | 360972.9 | no |
| Science and Technology | tech and science | 216 | 151 | 1565 | 20 | 5458513.9 | no |
| Companies | companies | 162 | 145 | 1229 | 15 | 10674973.9 | no |
| (no event in listing) | other | 0 | 0 | 150 | 2 | 31846573.9 | no |
| Social | other | 11 | 11 | 92 | 16 | 396913.9 | no |
| World | other | 8 | 8 | 61 | 10 | 396973.9 | no |
| (blank) | other | 1 | 1 | 40 | 16 | 47592973.9 | no |
| harrison-test | other | 9 | 9 | 31 | 17 | 35309773.9 | no |
| Health | other | 7 | 7 | 16 | 0 | 63555373.9 | no |
| Transportation | other | 3 | 3 | 15 | 0 | 8082973.9 | no |
| AI | other | 4 | 4 | 7 | 0 | 396973.9 | no |
| Test | other | 2 | 2 | 2 | 0 | 47528173.9 | no |
| Business | other | 1 | 1 | 1 | 0 | 63519313.9 | no |
| Science & Technology | other | 1 | 1 | 1 | 0 | 31896913.9 | no |
| test_category | other | 1 | 1 | 1 | 0 | 305173.9 | no |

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

