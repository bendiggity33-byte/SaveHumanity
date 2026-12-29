# Kalshi DEMO category coverage — sh_efad93de

Generated 2026-12-29T03:21:02.253748+00:00 from `data/savehumanity.db` (SHA-256 `4fc9b1cada91f0bb29a106b4e09623a0d929c128d1d95a0ee7d1aceac3531619`).

Total Kalshi DEMO markets: **41532**. Aggregate inventory from the verified v4 collect snapshot; stored markets are historical rows, not a claim that every row is currently open. No orders were placed. Validation: the category counts sum to the direct source-filtered DB count (41,532).

| Category | Markets | Series | Quoted | Ticked markets | Ticks | Latest tick (UTC) |
|---|---:|---:|---:|---:|---:|---|
| Baseball | 133 | 6 | 0 | 70 | 70 | 2026-12-26T04:28:26.336343+00:00 |
| Commodities | 330 | 54 | 11 | 315 | 342 | 2026-12-26T01:34:44.510603+00:00 |
| Cricket | 56 | 3 | 0 | 36 | 36 | 2026-12-26T10:29:28.225771+00:00 |
| Crypto | 3822 | 26 | 78 | 3723 | 3732 | 2026-12-29T03:08:35.705558+00:00 |
| Culture | 342 | 5 | 2 | 283 | 284 | 2026-12-26T04:57:33.206805+00:00 |
| Economics | 1405 | 43 | 229 | 122 | 122 | 2026-12-29T03:08:36.180285+00:00 |
| Esports | 1777 | 9 | 449 | 1260 | 2343 | 2026-12-29T03:08:36.085440+00:00 |
| Finance | 2792 | 2 | 136 | 99 | 792 | 2026-12-29T03:08:36.178702+00:00 |
| Intl Basketball | 920 | 35 | 116 | 701 | 1089 | 2026-12-29T03:08:36.086093+00:00 |
| Intl Hockey | 96 | 5 | 0 | 46 | 52 | 2026-12-26T02:56:55.180564+00:00 |
| Mentions | 37 | 3 | 6 | 23 | 43 | 2026-12-29T03:08:35.707615+00:00 |
| Multivariate (MVE) | 1959 | 3 | 4 | 1959 | 1959 | 2026-12-26T01:34:34.632200+00:00 |
| NBA | 15078 | 51 | 1126 | 9953 | 17381 | 2026-12-29T03:08:36.221208+00:00 |
| NCAA Football | 763 | 29 | 35 | 368 | 539 | 2026-12-29T03:08:35.681534+00:00 |
| NCAA Men's Basketball | 1188 | 7 | 18 | 334 | 385 | 2026-12-28T07:12:17.494480+00:00 |
| NCAA Women's Basketball | 846 | 4 | 4 | 100 | 100 | 2026-12-26T02:09:37.050812+00:00 |
| NFL | 6681 | 69 | 684 | 4947 | 8668 | 2026-12-29T03:08:36.216325+00:00 |
| NHL | 944 | 20 | 0 | 353 | 353 | 2026-12-26T06:20:35.029836+00:00 |
| Other | 183 | 31 | 65 | 141 | 151 | 2026-12-29T03:08:36.182199+00:00 |
| Perps/Futures | 18 | 1 | 17 | 15 | 28 | 2026-12-28T07:12:17.626704+00:00 |
| Politics | 47 | 8 | 8 | 47 | 47 | 2026-12-26T01:15:18.463313+00:00 |
| Soccer | 1339 | 94 | 58 | 1288 | 1350 | 2026-12-26T10:45:20.621620+00:00 |
| Tech/Science | 9 | 1 | 0 | 9 | 9 | 2026-12-26T01:15:16.059829+00:00 |
| Tennis | 80 | 6 | 5 | 80 | 98 | 2026-12-26T11:15:46.235844+00:00 |
| Weather | 687 | 91 | 77 | 608 | 656 | 2026-12-29T03:08:35.975319+00:00 |

## Requested-category check

| Requested label | Exact category present |
|---|---|
| NBA | yes |
| NFL | yes |
| NCAA Football | yes |
| NCAA Men's Basketball | yes |
| NCAA Women's Basketball | yes |
| Weather | yes |
| Crypto | yes |
| Economics | yes |
| Finance | yes |
| Commodities | yes |
| Politics | yes |
| Tech/Science | yes |
| Other | yes |
| Companies | no — review classification |

## Limitations

- Counts describe the stored snapshot, not live market availability or representative sampling.
- No exact Companies category is present; company-related markets may be classified under Finance, Tech/Science, or Other and require a separate review.
- Tick coverage is based on stored price_ticks joined by ticker; it does not establish quote freshness for every market.
- SEED_SYNTHETIC rows are excluded from the Kalshi category inventory by using the kalshi_demo source filter in the source query.
