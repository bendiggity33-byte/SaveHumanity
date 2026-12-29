# Non-sports category strategy & settlement research — session arena/f10f1aa9

Generated 2026-12-29T02:54:10+0000Z · source DB data/savehumanity.db · source probe data/category_probe/category_probe__sh41d75d7f.json

Read-only. No orders, no writes, no secrets. SEED_SYNTHETIC rows are reported separately and never feed calibration or ROI.

## 1. Bottom line

- **600 market_resolutions stored (all Kalshi DEMO, 2026-12-28); only 2 resolved markets carry a live final mid — 598 have dead books/null mids and cannot be calibrated from stored data.**
- Settlement mix: **239 YES / 361 NO** (39.8% YES, 95% CI [36.0%, 43.8%]).
- On the 2 resolved markets with live mids (n=2, NOT statistically meaningful): majority-side accuracy 50.0% (1/2), 95% CI [9.5%, 90.5%].
- Same two markets: majority-side ROI per $1 gross **+0.0%**, fee-adjusted **-3.5%** (Kalshi taker formula). Avg Brier 0.2500.
- **Near-term fillable (live book + closing <72h), non-sports categories:** 208 markets across 8 categories. Strongest: Weather (35 markets, KXRAINSHARD2), Finance (99, KXINXU — wide spread 0.92, not profitable), Commodities (9).
- **Spread:** NBA/NCAA live books are thin (median spread 0.02 / 0.01, ~81%/100% thin); Weather ticks are thin (median 0.04, 90.4% thin); Finance/Mentions/Politics live books are WIDE (median 0.92 / 0.87 / 0.98) — not profitable post-fee.

This is a **calibration check, not a trading strategy**. The probe payload records no fees and no orders; see §8.

## 2. Price-path integrity by category (DB `price_ticks` × `markets`)

| Category | Markets | Ticks | Live-book ticks | Live-mid ticks | Ticks/market | Live-book share | Live-mid share |
|---|---:|---:|---:|---:|---:|---:|---:|
| NBA | 13793 | 17231 | 4671 | 4671 | 1.25 | 27.1% | 27.1% |
| NFL | 5529 | 8269 | 3708 | 3708 | 1.50 | 44.8% | 44.8% |
| Crypto | 3822 | 3731 | 9 | 9 | 0.98 | 0.2% | 0.2% |
| Esports | 1593 | 2337 | 136 | 136 | 1.47 | 5.8% | 5.8% |
| Multivariate (MVE) | 1959 | 1959 | 0 | 0 | 1.00 | 0.0% | 0.0% |
| Soccer | 1339 | 1350 | 47 | 47 | 1.01 | 3.5% | 3.5% |
| Intl Basketball | 883 | 1088 | 22 | 22 | 1.23 | 2.0% | 2.0% |
| Finance | 2792 | 693 | 693 | 693 | 0.25 | 100.0% | 100.0% |
| Weather | 687 | 655 | 83 | 83 | 0.95 | 12.7% | 12.7% |
| NCAA Football | 633 | 533 | 168 | 168 | 0.84 | 31.5% | 31.5% |
| NCAA Men's Basketball | 664 | 386 | 40 | 40 | 0.58 | 10.4% | 10.4% |
| NHL | 775 | 353 | 0 | 0 | 0.46 | 0.0% | 0.0% |
| Commodities | 330 | 342 | 9 | 9 | 1.04 | 2.6% | 2.6% |
| Culture | 336 | 284 | 0 | 0 | 0.85 | 0.0% | 0.0% |
| Other | 171 | 148 | 72 | 72 | 0.87 | 48.6% | 48.6% |
| Economics | 1070 | 120 | 1 | 1 | 0.11 | 0.8% | 0.8% |
| NCAA Women's Basketball | 631 | 100 | 0 | 0 | 0.16 | 0.0% | 0.0% |
| Tennis | 80 | 98 | 1 | 1 | 1.23 | 1.0% | 1.0% |
| Baseball | 133 | 70 | 0 | 0 | 0.53 | 0.0% | 0.0% |
| Intl Hockey | 96 | 52 | 0 | 0 | 0.54 | 0.0% | 0.0% |
| Politics | 47 | 47 | 6 | 6 | 1.00 | 12.8% | 12.8% |
| Mentions | 29 | 41 | 21 | 21 | 1.41 | 51.2% | 51.2% |
| Cricket | 54 | 36 | 0 | 0 | 0.67 | 0.0% | 0.0% |
| Perps/Futures | 17 | 28 | 2 | 2 | 1.65 | 7.1% | 7.1% |
| Tech/Science | 9 | 9 | 0 | 0 | 1.00 | 0.0% | 0.0% |

Synthetic/SEED ticks: 14 ticks marked SEED_SYNTHETIC (reported separately, excluded from calibration). See §9.

## 3. Final-mid vs settled outcome (per category)

### 3a. Settlement outcomes by category (the full, unskippable view)

| Category | n | YES | NO | YES rate | 95% CI |
|---|---:|---:|---:|---:|---|
| Crypto | 46 | 0 | 46 | 0.0% | [0.0%,7.7%] |
| Esports | 66 | 24 | 42 | 36.4% | [25.8%,48.4%] |
| NBA | 12 | 2 | 10 | 16.7% | [4.7%,44.8%] |
| NFL | 16 | 0 | 16 | 0.0% | [0.0%,19.4%] |
| NHL | 3 | 0 | 3 | 0.0% | [0.0%,56.1%] |
| Other | 454 | 212 | 242 | 46.7% | [42.2%,51.3%] |
| Perps/Futures | 3 | 1 | 2 | 33.3% | [6.1%,79.2%] |

### 3b. Calibration on the 2 live-mid records (n=2, evidentiary only)

| Category | n | Wins | Accuracy | 95% CI | Brier | Gross ROI/$1 | Net ROI/$1 (taker) | Fee $ total |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Other | 2 | 1 | 50.0% | [9.5%,90.5%] | 0.2500 | +0.0% | -3.5% | 0.07 |

Skipped (no live final mid on file): 598 markets. Ticker list (hashed order): KXBTCMAXH-BTC-26DEC2800-4860000, KXBTCMAXH-BTC-26DEC2800-4870000, KXBTCMAXH-BTC-26DEC2800-4880000, KXBTCMAXH-BTC-26DEC2800-4890000, KXBTCMAXH-BTC-26DEC2800-4900000, KXBTCMAXH-BTC-26DEC2800-4910000, KXBTCMAXH-BTC-26DEC2800-4920000, KXBTCMAXH-BTC-26DEC2800-4930000, KXBTCMINH-BTC-26DEC2800-4780000, KXBTCMINH-BTC-26DEC2800-4790000, KXBTCMINH-BTC-26DEC2800-4800000, KXBTCMINH-BTC-26DEC2800-4810000, KXBTCMINH-BTC-26DEC2800-4820000, KXBTCMINH-BTC-26DEC2800-4830000, KXBTCMINH-BTC-26DEC2800-4840000, KXDEMOFUTHOURLY-26DEC28H05-UP, KXDEMOFUTHOURLY-26DEC28H06-UP, KXDEMOFUTHOURLY-26DEC28H07-UP, KXEBASKETBALLGAME-26DEC280050BRYCJALE-BRYC, KXEBASKETBALLGAME-26DEC280050BRYCJALE-JALE, KXEBASKETBALLGAME-26DEC280050TATUCONO-CONO, KXEBASKETBALLGAME-26DEC280050TATUCONO-TATU, KXEFOOTBALLGAME-26DEC272324SPEECOOP-COOP, KXEFOOTBALLGAME-26DEC272324SPEECOOP-SPEE, KXEFOOTBALLGAME-26DEC272344PABLSPEE-PABL …

## 4. Time-to-close × liquidity (bands, from DB ticks)

| Band | Markets with ticks | Markets with >=1 live tick | Share with any live tick | Total ticks |
|---|---:|---:|---:|---:|
| <1h | 62 | 44 | 71.0% | 75 |
| 1h-24h | 1810 | 112 | 6.2% | 2421 |
| 24h-72h | 3841 | 56 | 1.5% | 4290 |
| 72h-7d | 690 | 7 | 1.0% | 734 |
| >7d | 7058 | 97 | 1.4% | 3558 |

## 4b. Live final-mid distribution by category (latest live-mid tick per market)

| Category | Markets | Median mid | Mean mid | <0.25 | 0.25-0.45 | 0.45-0.55 | 0.55-0.75 | >0.75 | Top series (market count) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Commodities | 9 | 0.10 | 0.37 | 55.6% | 0.0% | 11.1% | 11.1% | 22.2% | KXDIESELD (6), KXAAAGASD (3) |
| Crypto | 1 | 0.47 | 0.47 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXBTCMAXH (1) |
| Economics | 1 | 0.54 | 0.54 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXSUEZWEEKLY (1) |
| Esports | 83 | 0.49 | 0.47 | 0.0% | 19.3% | 79.5% | 1.2% | 0.0% | KXEBASKETBALLGAME (53), KXESOCCERGAME (24), KXDOTA2MAP (2) |
| Finance | 99 | 0.50 | 0.44 | 14.1% | 1.0% | 84.8% | 0.0% | 0.0% | KXINXU (84), KXNASDAQ100U (15) |
| Intl Basketball | 11 | 0.46 | 0.46 | 0.0% | 36.4% | 63.6% | 0.0% | 0.0% | KXCBATOTAL (4), KXBBLTOTAL (2), KXVTBSPREAD (1) |
| Mentions | 6 | 0.55 | 0.52 | 0.0% | 0.0% | 66.7% | 33.3% | 0.0% | KXTRUTHSOCIALD (4), KXTRUMPPHOTO (2) |
| NBA | 1067 | 0.39 | 0.39 | 35.3% | 21.6% | 18.7% | 12.3% | 12.1% | KXNBASPREAD (330), KXNBATOTAL (290), KXNBAGAME (106) |
| NCAA Football | 17 | 0.51 | 0.51 | 17.6% | 23.5% | 11.8% | 29.4% | 17.6% | KXNCAAFGAME (17) |
| NCAA Men's Basketball | 6 | 0.98 | 0.50 | 50.0% | 0.0% | 0.0% | 0.0% | 50.0% | KXNCAAMBGAME (6) |
| NFL | 467 | 0.32 | 0.36 | 40.3% | 28.3% | 9.6% | 13.1% | 8.8% | KXNFLSPREAD (229), KXNFLTOTAL (107), KXNFLGAME (58) |
| Other | 63 | 0.50 | 0.50 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXQUICKSETTLE (63) |
| Perps/Futures | 2 | 0.71 | 0.67 | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% | KXDEMOFUTHOURLY (2) |
| Politics | 6 | 0.53 | 0.53 | 0.0% | 0.0% | 66.7% | 33.3% | 0.0% | KXAPRPOTUS (2), KXTRUMPNOMNUM (2), KXACTBLUETOP (2) |
| Soccer | 21 | 0.34 | 0.33 | 23.8% | 47.6% | 23.8% | 4.8% | 0.0% | KXLIGAMXGAME (12), KXALEAGUETOTAL (2), KXAFCCLTEAMTOTAL (1) |
| Tennis | 1 | 0.49 | 0.49 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXITFSETWINNER (1) |
| Weather | 36 | 0.50 | 0.50 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXRAINSHARD2 (35), KXTEMPNYCHS (1) |

## 4c. Spread distribution of live-book ticks (per category)

| Category | Live ticks | Median spread | Mean spread | Thin (<=0.05) share | Top series (live ticks) |
|---|---:|---:|---:|---:|---|
| Commodities | 9 | 0.010 | 0.018 | 88.9% | KXDIESELD (6), KXAAAGASD (3) |
| Crypto | 9 | 0.920 | 0.920 | 0.0% | KXBTCMAXH (9) |
| Economics | 1 | 0.670 | 0.670 | 0.0% | KXSUEZWEEKLY (1) |
| Esports | 136 | 0.040 | 0.331 | 55.9% | KXEBASKETBALLGAME (92), KXESOCCERGAME (38), KXDOTA2MAP (2) |
| Finance | 693 | 0.920 | 0.799 | 3.0% | KXINXU (588), KXNASDAQ100U (105) |
| Intl Basketball | 22 | 0.870 | 0.866 | 0.0% | KXCBATOTAL (9), KXCBASPREAD (7), KXBBLTOTAL (2) |
| Mentions | 21 | 0.870 | 0.865 | 0.0% | KXTRUTHSOCIALD (19), KXTRUMPPHOTO (2) |
| NBA | 4665 | 0.020 | 0.081 | 81.2% | KXNBASPREAD (1621), KXNBATOTAL (1307), KXNBAGAME (1056) |
| NCAA Football | 168 | 0.010 | 0.012 | 100.0% | KXNCAAFGAME (168) |
| NCAA Men's Basketball | 39 | 0.010 | 0.011 | 100.0% | KXNCAAMBGAME (39) |
| NFL | 3707 | 0.090 | 0.102 | 22.5% | KXNFLSPREAD (1996), KXNFLTOTAL (902), KXNFLGAME (549) |
| Other | 72 | 0.400 | 0.400 | 0.0% | KXQUICKSETTLE (72) |
| Perps/Futures | 2 | 0.470 | 0.280 | 0.0% | KXDEMOFUTHOURLY (2) |
| Politics | 6 | 0.980 | 0.913 | 0.0% | KXAPRPOTUS (2), KXTRUMPNOMNUM (2), KXACTBLUETOP (2) |
| Soccer | 47 | 0.040 | 0.148 | 66.0% | KXLIGAMXGAME (35), KXALEAGUETOTAL (4), KXIDNSLTOTAL (2) |
| Tennis | 1 | 0.960 | 0.960 | 0.0% | KXITFSETWINNER (1) |
| Weather | 83 | 0.040 | 0.123 | 90.4% | KXRAINSHARD2 (75), KXTEMPNYCHS (8) |

## 5. Near-term fillable opportunities (live book + closing <72h)

| Category | Markets | Live ticks | Top series (markets) |
|---|---:|---:|---|
| NBA | 996 | 4021 | KXNBASPREAD (330), KXNBATOTAL (290), KXNBA3PT (47) |
| Finance | 99 | 693 | KXINXU (84), KXNASDAQ100U (15) |
| NFL | 81 | 348 | KXNFLRECYDS (15), KXNFLRSHYDS (14), KXNFLRSHYDSPROT (12) |
| Other | 42 | 44 | KXQUICKSETTLE (42) |
| Weather | 35 | 75 | KXRAINSHARD2 (35) |
| Intl Basketball | 11 | 22 | KXCBATOTAL (4), KXBBLTOTAL (2), KXABASPREAD (1) |
| NCAA Football | 10 | 69 | KXNCAAFGAME (10) |
| Commodities | 9 | 9 | KXDIESELD (6), KXAAAGASD (3) |
| Soccer | 6 | 9 | KXALEAGUETOTAL (2), KXEFLCHAMPIONSHIP1HBTTS (1), KXEFLL11HBTTS (1) |
| Esports | 4 | 4 | KXDOTA2MAP (2), KXCS2MAP (1), KXDOTA2GAME (1) |
| Mentions | 4 | 19 | KXTRUTHSOCIALD (4) |
| NCAA Men's Basketball | 3 | 19 | KXNCAAMBGAME (3) |
| Perps/Futures | 2 | 2 | KXDEMOFUTHOURLY (2) |

## 6. Weather deep dive (KXHIGH/KXLOW/KXRAIN/KXSNOW)

- Probe (2026-12-28 00:57:12Z): open markets 2837, two-sided 208 (7.3%), series 279.
- Family concentration (probe all_series, 279 weather series): KXHIGH 35 series / 366 markets / 119 books (in 25 series); KXRAIN 57 series / 854 markets / 80 books (2 series); KXLOW 35 series / 366 markets / 9 books (4 series).
- DB Weather category: series in DB: 91; series starting KXHIGH 10, KXLOW 10, KXRAIN 41, KXSNOW 0.
- Probe per-series split (top of the family): [{'open_markets': 85, 'series': 'KXRAIN', 'two_sided_markets': 10}, {'open_markets': 70, 'series': 'KXRAINSHARD2', 'two_sided_markets': 70}, {'open_markets': 51, 'series': 'KXRAINNYE', 'two_sided_markets': 0}, {'open_markets': 48, 'series': 'KXSNOW', 'two_sided_markets': 0}, {'open_markets': 39, 'series': 'KXCDDCUB', 'two_sided_markets': 0}, {'open_markets': 37, 'series': 'KXRAINWKND', 'two_sided_markets': 0}, {'open_markets': 34, 'series': 'KXPRECIPNIGHTSWEEKENDS', 'two_sided_markets': 0}, {'open_markets': 33, 'series': 'KXPRECIPDAYSWEEKDAYS', 'two_sided_markets': 0}, {'open_markets': 26, 'series': 'KXHDDCUB', 'two_sided_markets': 0}, {'open_markets': 26, 'series': 'KXTORNADO', 'two_sided_markets': 0}, {'open_markets': 24, 'series': 'KXSNOWNYE', 'two_sided_markets': 0}, {'open_markets': 23, 'series': 'KXSNOWDAYS', 'two_sided_markets': 0}, {'open_markets': 20, 'series': 'KXRAINPVDM', 'two_sided_markets': 0}, {'open_markets': 19, 'series': 'KXWINDSPEEDNYC', 'two_sided_markets': 0}, {'open_markets': 19, 'series': 'KXWINDSPEEDSFO', 'two_sided_markets': 0}, {'open_markets': 18, 'series': 'KXRAINNAPAM', 'two_sided_markets': 0}, {'open_markets': 18, 'series': 'KXBIGGESTQUAKEMONTH', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINSFOM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINNYCM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINPHILM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINATLM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINBOSM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINEWRM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINLAXM', 'two_sided_markets': 0}, {'open_markets': 17, 'series': 'KXRAINNOLAM', 'two_sided_markets': 0}]
- Seed weather data: 6 events / 18 revisions / 0 actuals — **6 synthetic events, 0 real NWS sources**. weather_events/weather_revisions/weather_actuals are all SEED_SYNTHETIC; there is no verified NWS-sourced weather event, revision, or actual in the DB. The question 'does an NWS forecast revision move the KXHIGH mid?' is NOT answerable from stored data.

## 7. Category ranking by fillable books (probe payload)

| Category | Universe label | Open markets | Two-sided | Two-sided % | Median close | Geo-blocked? |
|---|---|---:|---:|---:|---:|:---:|
| Sports | sports | 77011 | 3829 | 5.0% | 854.0 h | yes |
| Politics | politics | 5324 | 555 | 10.4% | 4453.0 h | yes |
| Elections | elections | 19959 | 261 | 1.3% | 25094.0 h | yes |
| Entertainment | other | 12325 | 250 | 2.0% | 8846.0 h | no |
| Climate and Weather | weather | 2837 | 208 | 7.3% | 100.0 h | no |
| Financials | finance | 15067 | 195 | 1.3% | 444.8 h | no |
| Crypto | crypto | 10771 | 169 | 1.6% | 17.0 h | no |
| Economics | economics | 5420 | 102 | 1.9% | 1092.5 h | no |
| Commodities | commodities | 6707 | 93 | 1.4% | 16.0 h | no |
| Science and Technology | tech and science | 1565 | 20 | 1.3% | 1516.0 h | yes |
| Social | other | 92 | 16 | 17.4% | 110.0 h | no |
| Companies | companies | 1229 | 15 | 1.2% | 2965.0 h | no |
| World | other | 61 | 10 | 16.4% | 110.0 h | no |
| Mentions | mentions | 3068 | 0 | 0.0% | 3252.5 h | yes |
| Health | other | 16 | 0 | 0.0% | 17654.0 h | no |
| Transportation | other | 15 | 0 | 0.0% | 2245.0 h | no |
| AI | other | 7 | 0 | 0.0% | 110.0 h | no |
| Test | other | 2 | 0 | 0.0% | 13202.0 h | no |
| Business | other | 1 | 0 | 0.0% | 17644.0 h | no |
| Science & Technology | other | 1 | 0 | 0.0% | 8860.0 h | no |

## 8. Watchlist: non-sports categories with two-sided books, ranked

| Category | Two-sided | Two-sided % | Median close | Closes <72h? | Geo-blocked? |
|---|---:|---:|---:|:---:|:---:|
| Entertainment | 250 | 2.0% | 8846.0 h | no | no |
| Climate and Weather | 208 | 7.3% | 100.0 h | no | no |
| Financials | 195 | 1.3% | 444.8 h | no | no |
| Crypto | 169 | 1.6% | 17.0 h | yes | no |
| Economics | 102 | 1.9% | 1092.5 h | no | no |
| Commodities | 93 | 1.4% | 16.0 h | yes | no |
| Social | 16 | 17.4% | 110.0 h | no | no |
| Companies | 15 | 1.2% | 2965.0 h | no | no |
| World | 10 | 16.4% | 110.0 h | no | no |
| Health | 0 | 0.0% | 17654.0 h | no | no |
| Transportation | 0 | 0.0% | 2245.0 h | no | no |
| AI | 0 | 0.0% | 110.0 h | no | no |
| Test | 0 | 0.0% | 13202.0 h | no | no |
| Business | 0 | 0.0% | 17644.0 h | no | no |
| Science & Technology | 0 | 0.0% | 8860.0 h | no | no |
| Sports | 3829 | 5.0% | 854.0 h | no | yes |
| Politics | 555 | 10.4% | 4453.0 h | no | yes |
| Elections | 261 | 1.3% | 25094.0 h | no | yes |
| Science and Technology | 20 | 1.3% | 1516.0 h | no | yes |
| Mentions | 0 | 0.0% | 3252.5 h | no | yes |

## 9. Honest gaps and rejected paths

- 14 SEED_SYNTHETIC ticks across 9 markets (+ 8 SEED_SYNTHETIC markets) reported, excluded from calibration and from live-distribution sections.
- weather_events/weather_revisions/weather_actuals are 100% SEED_SYNTHETIC; no verified NWS data.
- market_resolutions has 0 rows for Elections/Politics/Mentions/Culture/Weather/Economics categories; no non-sports settlement calibration is possible beyond Other/Esports/Crypto/NFL/NBA/Perps.
- The probe payload (2026-12-28T00:57:12Z) is a snapshot; time-to-close numbers are stale by retrieval time and cannot be used for live decisions.
- Crypto (46/46 NO) and NFL (16/16 NO) settlement rows are concentrated in KXBTC/KXDEMOFUTHOURLY demo-test series, not representative markets.
- The only 2 resolved markets with a live final mid are KXQUICKSETTLE-28DEC26H0100-2/-3 — demo-test '1+1 = X' markets. Calibration on them is NOT evidence of real-market calibration and is reported as evidentiary, not actionable.
- Resolved markets stored with dead books (bid 0 / ask 0 / mid null, last_price 0.0) — no live final mid or meaningful last_price exists for 598 of 600 resolved markets; this is a data gap, not a model result.
- Of 279 weather series: KXHIGH 35 series/119 books (25 series with books); KXRAIN 57 series/80 books (2 series); KXLOW 35 series/9 books (4 series); KXSNOW 6 series/0 books.

Rejected this session (not alternatives): placing an order, changing a frozen threshold, blending seed/demo rows, or trusting the probe snapshot for live decisions.

## 10. Questions this report does not answer

1. Can the demo account trade `KXHIGH*`, `KXINXU`, `KXFED`, or other non-sports families from the Actions runner? (needs an owner-approved canary order, D1 in the 41d75d7f analysis; no canary placed here)
2. Does an NWS forecast revision actually move the `KXHIGH` mid? (no verified NWS data in the DB; all weather events are synthetic)
3. Is 'Culture' (12,325 open markets in probe) the same 403 restriction class as the documented 'Culture' block? (unverified; see 41d75d7f §5 Q2)
4. Do two-sided books stay two-sided across the day? (probe is a single snapshot; no time series stored for non-sports categories)

