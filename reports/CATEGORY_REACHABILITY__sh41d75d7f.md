# Kalshi DEMO category reachability & universe map (sh41d75d7f)

- Run (UTC): `2026-12-28T00:57:12Z`  ·  base URL: `https://external-api.demo.kalshi.co/trade-api/v2`
- Requests: 251 (public GET only; no orders, no credentials)
- Events seen: 17503 (truncated: False)  ·  Markets seen: 161836 (truncated: False)
- **Eligibility tested: False** - this probe cannot place orders, so tradability per category is NOT verified here.

## Category table (open markets, ranked)

| Category | Universe label | Open events | Series | Open markets | Two-sided books | Median sec to close | Documented geo-block |
|---|---|---:|---:|---:|---:|---:|:---:|
| Sports | sports | 4783 | 1031 | 77011 | 3829 | 3074567.0 | yes |
| Elections | elections | 7132 | 759 | 19959 | 261 | 90338567.0 | yes |
| Financials | finance | 1134 | 789 | 15067 | 195 | 1601207.0 | no |
| Entertainment | other | 902 | 363 | 12325 | 250 | 31845767.0 | no |
| Crypto | crypto | 418 | 117 | 10771 | 169 | 61367.0 | no |
| Commodities | commodities | 222 | 85 | 6707 | 93 | 57767.0 | no |
| Economics | economics | 650 | 493 | 5420 | 102 | 3933107.0 | no |
| Politics | politics | 1215 | 1118 | 5324 | 555 | 16030967.0 | yes |
| Mentions | mentions | 207 | 206 | 3068 | 0 | 11709167.0 | yes |
| Climate and Weather | weather | 414 | 279 | 2837 | 208 | 360166.0 | no |
| Science and Technology | tech and science | 216 | 151 | 1565 | 20 | 5457707.0 | yes |
| Companies | companies | 162 | 145 | 1229 | 15 | 10674167.0 | no |
| (no event in listing) | other | 0 | 0 | 150 | 2 | 31845767.0 | no |
| Social | other | 11 | 11 | 92 | 16 | 396107.0 | no |
| World | other | 8 | 8 | 61 | 10 | 396167.0 | no |
| (blank) | other | 1 | 1 | 40 | 17 | 47592167.0 | no |
| harrison-test | other | 9 | 9 | 31 | 17 | 35308967.0 | no |
| Health | other | 7 | 7 | 16 | 0 | 63554567.0 | no |
| Transportation | other | 3 | 3 | 15 | 0 | 8082167.0 | no |
| AI | other | 4 | 4 | 7 | 0 | 396167.0 | no |
| Test | other | 2 | 2 | 2 | 0 | 47527367.0 | no |
| Business | other | 1 | 1 | 1 | 0 | 63518507.0 | no |
| Science & Technology | other | 1 | 1 | 1 | 0 | 31896107.0 | no |
| test_category | other | 1 | 1 | 1 | 0 | 304367.0 | no |

## Top series per category (open markets / two-sided books)

- **Sports** (77011 open): `KXNCAAMBTOPAPRANK` 4774/1, `KXNBATOTALPRECISE` 4716/0, `KXNFLPASSYDSPRECISE` 2408/0, `KXNCAAMBAPRANK` 1505/0, `KXNCAAWBTOPAPRANK` 1300/0, `KXNBANEXTTEAM` 1240/10, `KXNCAAMBAWARD` 1021/1, `KXNCAAWBAWARD` 1018/0
- **Elections** (19959 open): `KXHOUSERACE` 872/0, `KXDPRESPRIMARY` 866/0, `KXSENATENOM` 665/0, `KXSTATELEGGA` 472/0, `KXSTATELEGPA` 456/0, `KXSTATELEGNY` 426/0, `KXSTATELEGMA` 398/0, `KXSTATELEGCT` 374/0
- **Financials** (15067 open): `KXNASDAQ100U` 2800/0, `KXINXU` 420/134, `KX10YRRATEEVENT` 411/0, `KX2YRRATEEVENT` 398/0, `KX5YRRATEEVENT` 359/0, `KX30YRRATEEVENT` 359/0, `KXUSDJPYEVENT` 231/0, `KXGBPUSDEVENT` 207/0
- **Entertainment** (12325 open): `KXGRAMMY` 819/0, `KXARTISTVENUE` 684/0, `KXLINEUP` 644/0, `KXBAFTA` 547/0, `KXBAFTANOM` 521/0, `KXARTISTSTREAMSY` 475/0, `KXYTVIEWSHIGH` 412/2, `KXGGWINNER` 335/0
- **Crypto** (10771 open): `KXXRP` 2175/0, `KXXRPD` 2175/0, `KXBTCD` 1224/64, `KXCRYPTOLEAD15M` 565/0, `KXSOLD` 425/0, `KXSOLE` 425/0, `KXETH` 390/0, `KXETHD` 390/0
- **Commodities** (6707 open): `KXPALLADIUMH` 1120/0, `KXPLATINUMH` 1120/0, `KXWTIH` 1120/0, `KXGOLDH` 1080/0, `KXSILVERH` 1080/0, `KXGOLDMON` 80/23, `KXNATGASD` 60/0, `KXWTI` 60/12
- **Economics** (5420 open): `KXFED` 225/41, `KXFEDFUNDSYEAR` 210/0, `KXLFPRATEEOY` 187/0, `KXCPIYOY` 186/0, `KXECONSTATCPI` 177/0, `KXCPI` 176/0, `KXU3EOY` 165/0, `KXGDPNOM` 159/6
- **Politics** (5324 open): `KXNEXTPRESSECPERM` 88/0, `KXFEDERALCHARGE` 81/4, `KXTRUMPADMINLEAVE` 67/7, `KX2028DRUN` 64/25, `KXTRUMPPARDON` 63/14, `KXNEXTDNCCHAIR` 62/0, `KXTRUMPPARDONS` 58/37, `KXNYCSTAT` 54/0
- **Mentions** (3068 open): `KXEARNINGSMENTIONNVDA` 27/0, `KXSECPRESSMENTION` 26/0, `KXEARNINGSMENTIONAMZN` 22/0, `KXEARNINGSMENTIONSPCX` 22/0, `KXEARNINGSMENTIONCOST` 21/0, `KXEARNINGSMENTIONBULL` 20/0, `KXEARNINGSMENTIONMCD` 20/0, `KXEARNINGSMENTIONTSLA` 20/0
- **Climate and Weather** (2837 open): `KXRAIN` 85/10, `KXRAINSHARD2` 70/70, `KXRAINNYE` 51/0, `KXSNOW` 48/0, `KXCDDCUB` 39/0, `KXRAINWKND` 37/0, `KXPRECIPNIGHTSWEEKENDS` 34/0, `KXPRECIPDAYSWEEKDAYS` 33/0
- **Science and Technology** (1565 open): `KXBESTLLM` 86/1, `KXTOPLLMGENERAL` 65/0, `KXOPENSOURCESHARE` 45/2, `KXSTARSHIPSPACE` 43/0, `KXCYCLOCOUNT` 42/0, `KXUSADATACENTERS` 40/0, `KXEBOLACOUNTRY` 37/0, `KXWAYMOCITY` 36/0
- **Companies** (1229 open): `KXCMGA` 47/0, `KXHOODA` 46/0, `KXSUPERBOWLAD` 45/1, `KXACQANNOUNCEANNUAL` 29/0, `KXSPOTA` 27/0, `KXIPO` 26/0, `KXTSLAA` 24/0, `KXSBUXA` 23/0
- **(no event in listing)** (150 open): `(unknown)` 150/2
- **Social** (92 open): `KXTRUMPADMINLEAVE` 41/3, `KXTRUMPMEETING` 13/1, `KXPUTINZELENSKYYLOCATION` 11/3, `KXFOLLOWERCOUNTCLAV` 9/0, `KXPOPCHANGENYC` 8/6, `KXZELENSKYPUTIN` 5/2, `KXBANDANTES` 1/0, `KXDIVORCEAKAASHJASLEEN` 1/0
- **World** (61 open): `KXTRUMPCOUNTRIES` 22/3, `KXTRUMPSTATES` 19/0, `KXPOPEVISIT` 9/0, `KXTESLASEMI` 7/4, `KXNYCGROCERY` 1/1, `KXELONMARS` 1/0, `KXNATIONALIZESPACEX` 1/1, `EUEXPANSION` 1/1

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

## Totals

- Open markets (all categories): **161700**, two-sided books: **5759** (3.6%).
- In the documented-block categories: 106927 open, 4665 two-sided.
- Not in the documented-block list: 54773 open, 1094 two-sided. **Tradability of these is untested.**

## Documented geo-block (not re-tested)

Categories named in the observed 403: Sports, Elections, Politics, Culture, Tech and Science, Mentions.
Categories absent from that list were NOT observed blocked, but were also NOT tested by an order.

> Trading is not currently allowed in Washington on markets in Sports, Elections, Politics, Culture, Tech and Science, and Mentions.

Source: reports/LIMITATIONS.md rows 62-64; issue #110 (observed, not re-tested here)

