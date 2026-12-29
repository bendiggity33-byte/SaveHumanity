# Non-sports category strategy & settlement research — session arena/f10f1aa9

Generated 2026-12-29T06:29:30+0000Z · source DB data/savehumanity.db · source probe data/category_probe/category_probe__sh41d75d7f.json

Read-only. No orders, no writes, no secrets. SEED_SYNTHETIC rows are reported separately and never feed calibration or ROI.

## 1. Bottom line

- **4160 market_resolutions stored (all Kalshi DEMO, 2026-12-28); only 84 resolved markets carry a live final mid — 598 have dead books/null mids and cannot be calibrated from stored data.**
- Settlement mix: **1945 YES / 2215 NO** (46.8% YES, 95% CI [45.2%, 48.3%]).
- On the 2 resolved markets with live mids (n=2, NOT statistically meaningful): majority-side accuracy 82.1% (69/84), 95% CI [72.6%, 88.9%].
- Same two markets: majority-side ROI per $1 gross **+20.5%**, fee-adjusted **+18.4%** (Kalshi taker formula). Avg Brier 0.1697.
- **Near-term fillable (live book + closing <72h), non-sports categories:** 214 markets across 9 categories. Strongest: Weather (35 markets, KXRAINSHARD2), Finance (99, KXINXU — wide spread 0.92, not profitable), Commodities (9).
- **Spread:** NBA/NCAA live books are thin (median spread 0.02 / 0.01, ~81%/100% thin); Weather ticks are thin (median 0.04, 90.4% thin); Finance/Mentions/Politics live books are WIDE (median 0.92 / 0.87 / 0.98) — not profitable post-fee.

This is a **calibration check, not a trading strategy**. The probe payload records no fees and no orders; see §8.

## 2. Price-path integrity by category (DB `price_ticks` × `markets`)

| Category | Markets | Ticks | Live-book ticks | Live-mid ticks | Ticks/market | Live-book share | Live-mid share |
|---|---:|---:|---:|---:|---:|---:|---:|
| NBA | 17840 | 18439 | 5879 | 5879 | 1.03 | 31.9% | 31.9% |
| NFL | 7178 | 9868 | 5307 | 5307 | 1.37 | 53.8% | 53.8% |
| Crypto | 3873 | 3735 | 13 | 13 | 0.96 | 0.3% | 0.3% |
| Esports | 1985 | 2375 | 174 | 174 | 1.20 | 7.3% | 7.3% |
| Multivariate (MVE) | 1959 | 1959 | 0 | 0 | 1.00 | 0.0% | 0.0% |
| Soccer | 1350 | 1350 | 47 | 47 | 1.00 | 3.5% | 3.5% |
| Intl Basketball | 989 | 1092 | 26 | 26 | 1.10 | 2.4% | 2.4% |
| Finance | 2793 | 1089 | 1089 | 1089 | 0.39 | 100.0% | 100.0% |
| Weather | 727 | 659 | 87 | 87 | 0.91 | 13.2% | 13.2% |
| NCAA Football | 791 | 559 | 194 | 194 | 0.71 | 34.7% | 34.7% |
| NCAA Men's Basketball | 1289 | 397 | 51 | 51 | 0.31 | 12.8% | 12.8% |
| NHL | 1018 | 355 | 2 | 2 | 0.35 | 0.6% | 0.6% |
| Commodities | 330 | 342 | 9 | 9 | 1.04 | 2.6% | 2.6% |
| Culture | 345 | 284 | 0 | 0 | 0.82 | 0.0% | 0.0% |
| Other | 199 | 182 | 106 | 106 | 0.91 | 58.2% | 58.2% |
| Economics | 2035 | 130 | 11 | 11 | 0.06 | 8.5% | 8.5% |
| NCAA Women's Basketball | 884 | 100 | 0 | 0 | 0.11 | 0.0% | 0.0% |
| Tennis | 80 | 98 | 1 | 1 | 1.23 | 1.0% | 1.0% |
| Baseball | 133 | 70 | 0 | 0 | 0.53 | 0.0% | 0.0% |
| Intl Hockey | 96 | 52 | 0 | 0 | 0.54 | 0.0% | 0.0% |
| Mentions | 37 | 49 | 29 | 29 | 1.32 | 59.2% | 59.2% |
| Politics | 47 | 47 | 6 | 6 | 1.00 | 12.8% | 12.8% |
| Cricket | 56 | 36 | 0 | 0 | 0.64 | 0.0% | 0.0% |
| Perps/Futures | 20 | 28 | 2 | 2 | 1.40 | 7.1% | 7.1% |
| Tech/Science | 9 | 9 | 0 | 0 | 1.00 | 0.0% | 0.0% |

Synthetic/SEED ticks: 14 ticks marked SEED_SYNTHETIC (reported separately, excluded from calibration). See §9.

## 3. Final-mid vs settled outcome (per category)

### 3a. Settlement outcomes by category (the full, unskippable view)

| Category | n | YES | NO | YES rate | 95% CI |
|---|---:|---:|---:|---:|---|
| Crypto | 137 | 0 | 137 | 0.0% | [0.0%,2.7%] |
| Economics | 373 | 173 | 200 | 46.4% | [41.4%,51.5%] |
| Esports | 85 | 32 | 53 | 37.6% | [28.1%,48.3%] |
| NBA | 612 | 302 | 310 | 49.3% | [45.4%,53.3%] |
| NCAA Football | 565 | 288 | 277 | 51.0% | [46.9%,55.1%] |
| NCAA Men's Basketball | 606 | 303 | 303 | 50.0% | [46.0%,54.0%] |
| NCAA Women's Basketball | 620 | 306 | 314 | 49.4% | [45.4%,53.3%] |
| NFL | 616 | 300 | 316 | 48.7% | [44.8%,52.6%] |
| NHL | 26 | 1 | 25 | 3.8% | [0.7%,18.9%] |
| Other | 474 | 222 | 252 | 46.8% | [42.4%,51.3%] |
| Perps/Futures | 6 | 2 | 4 | 33.3% | [9.7%,70.0%] |
| Weather | 40 | 16 | 24 | 40.0% | [26.3%,55.4%] |

### 3b. Calibration on the 2 live-mid records (n=2, evidentiary only)

| Category | n | Wins | Accuracy | 95% CI | Brier | Gross ROI/$1 | Net ROI/$1 (taker) | Fee $ total |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| NBA | 44 | 36 | 81.8% | [68.0%,90.5%] | 0.1728 | +19.8% | +17.8% | 0.89 |
| NFL | 24 | 20 | 83.3% | [64.1%,93.3%] | 0.1737 | +26.3% | +24.0% | 0.55 |
| NCAA Football | 10 | 8 | 80.0% | [49.0%,94.3%] | 0.1979 | +21.3% | +19.1% | 0.22 |
| NCAA Men's Basketball | 4 | 4 | 100.0% | [51.0%,100.0%] | 0.0002 | +1.5% | +1.4% | 0.00 |
| Other | 2 | 1 | 50.0% | [9.5%,90.5%] | 0.2500 | +0.0% | -3.5% | 0.07 |

Skipped (no live final mid on file): 4076 markets. Ticker list (hashed order): KXBTCMAXH-BTC-26DEC2800-4860000, KXBTCMAXH-BTC-26DEC2800-4870000, KXBTCMAXH-BTC-26DEC2800-4880000, KXBTCMAXH-BTC-26DEC2800-4890000, KXBTCMAXH-BTC-26DEC2800-4900000, KXBTCMAXH-BTC-26DEC2800-4910000, KXBTCMAXH-BTC-26DEC2800-4920000, KXBTCMAXH-BTC-26DEC2800-4930000, KXBTCMAXH-BTC-26DEC2820-4910000, KXBTCMAXH-BTC-26DEC2820-4920000, KXBTCMAXH-BTC-26DEC2820-4930000, KXBTCMAXH-BTC-26DEC2820-4940000, KXBTCMAXH-BTC-26DEC2820-4950000, KXBTCMAXH-BTC-26DEC2820-4960000, KXBTCMAXH-BTC-26DEC2820-4970000, KXBTCMAXH-BTC-26DEC2821-4890000, KXBTCMAXH-BTC-26DEC2821-4900000, KXBTCMAXH-BTC-26DEC2821-4910000, KXBTCMAXH-BTC-26DEC2821-4920000, KXBTCMAXH-BTC-26DEC2821-4930000, KXBTCMAXH-BTC-26DEC2821-4940000, KXBTCMAXH-BTC-26DEC2821-4950000, KXBTCMAXH-BTC-26DEC2821-4960000, KXBTCMINH-BTC-26DEC2800-4780000, KXBTCMINH-BTC-26DEC2800-4790000 …

## 4. Time-to-close × liquidity (bands, from DB ticks)

| Band | Markets with ticks | Markets with >=1 live tick | Share with any live tick | Total ticks |
|---|---:|---:|---:|---:|
| <1h | 65 | 47 | 72.3% | 78 |
| 1h-24h | 1813 | 115 | 6.3% | 2818 |
| 24h-72h | 3841 | 56 | 1.5% | 4294 |
| 72h-7d | 690 | 7 | 1.0% | 734 |
| >7d | 8658 | 109 | 1.3% | 3596 |

## 4b. Live final-mid distribution by category (latest live-mid tick per market)

| Category | Markets | Median mid | Mean mid | <0.25 | 0.25-0.45 | 0.45-0.55 | 0.55-0.75 | >0.75 | Top series (market count) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Commodities | 9 | 0.10 | 0.37 | 55.6% | 0.0% | 11.1% | 11.1% | 22.2% | KXDIESELD (6), KXAAAGASD (3) |
| Crypto | 1 | 0.47 | 0.47 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXBTCMAXH (1) |
| Economics | 6 | 0.47 | 0.46 | 0.0% | 33.3% | 66.7% | 0.0% | 0.0% | KXSUEZWEEKLY (1), KXUSDCNYAH (1), KXUSDCNHAH (1) |
| Esports | 95 | 0.49 | 0.47 | 0.0% | 16.8% | 82.1% | 1.1% | 0.0% | KXEBASKETBALLGAME (65), KXESOCCERGAME (24), KXDOTA2MAP (2) |
| Finance | 99 | 0.50 | 0.44 | 14.1% | 1.0% | 84.8% | 0.0% | 0.0% | KXINXU (84), KXNASDAQ100U (15) |
| Intl Basketball | 11 | 0.46 | 0.46 | 0.0% | 36.4% | 63.6% | 0.0% | 0.0% | KXCBATOTAL (4), KXBBLTOTAL (2), KXVTBSPREAD (1) |
| Mentions | 6 | 0.55 | 0.52 | 0.0% | 0.0% | 66.7% | 33.3% | 0.0% | KXTRUTHSOCIALD (4), KXTRUMPPHOTO (2) |
| NBA | 1284 | 0.37 | 0.39 | 36.6% | 22.0% | 16.5% | 12.7% | 12.1% | KXNBASPREAD (429), KXNBATOTAL (377), KXNBAGAME (120) |
| NCAA Football | 24 | 0.52 | 0.50 | 16.7% | 29.2% | 8.3% | 29.2% | 16.7% | KXNCAAFGAME (24) |
| NCAA Men's Basketball | 13 | 0.50 | 0.46 | 46.2% | 0.0% | 15.4% | 0.0% | 38.5% | KXNCAAMBGAME (11), KXNCAAMBSPREAD (2) |
| NFL | 572 | 0.30 | 0.35 | 42.1% | 27.3% | 8.9% | 12.2% | 9.4% | KXNFLSPREAD (254), KXNFLTOTAL (128), KXNFLGAME (58) |
| NHL | 2 | 0.07 | 0.04 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | KXNHLSPREAD (2) |
| Other | 74 | 0.50 | 0.50 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXQUICKSETTLE (69), KXCOPPERD (5) |
| Perps/Futures | 2 | 0.71 | 0.67 | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% | KXDEMOFUTHOURLY (2) |
| Politics | 6 | 0.53 | 0.53 | 0.0% | 0.0% | 66.7% | 33.3% | 0.0% | KXAPRPOTUS (2), KXTRUMPNOMNUM (2), KXACTBLUETOP (2) |
| Soccer | 21 | 0.34 | 0.33 | 23.8% | 47.6% | 23.8% | 4.8% | 0.0% | KXLIGAMXGAME (12), KXALEAGUETOTAL (2), KXAFCCLTEAMTOTAL (1) |
| Tennis | 1 | 0.49 | 0.49 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXITFSETWINNER (1) |
| Weather | 36 | 0.50 | 0.50 | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | KXRAINSHARD2 (35), KXTEMPNYCHS (1) |

## 4c. Spread distribution of live-book ticks (per category)

| Category | Live ticks | Median spread | Mean spread | Thin (<=0.05) share | Top series (live ticks) |
|---|---:|---:|---:|---:|---|
| Commodities | 9 | 0.010 | 0.018 | 88.9% | KXDIESELD (6), KXAAAGASD (3) |
| Crypto | 13 | 0.920 | 0.920 | 0.0% | KXBTCMAXH (13) |
| Economics | 11 | 0.900 | 0.865 | 0.0% | KXUSDCNHAH (4), KXUSDZARAH (2), KXUSDTWDAH (2) |
| Esports | 174 | 0.040 | 0.309 | 56.3% | KXEBASKETBALLGAME (122), KXESOCCERGAME (46), KXDOTA2MAP (2) |
| Finance | 1089 | 0.920 | 0.799 | 3.0% | KXINXU (924), KXNASDAQ100U (165) |
| Intl Basketball | 26 | 0.870 | 0.867 | 0.0% | KXCBASPREAD (11), KXCBATOTAL (9), KXBBLTOTAL (2) |
| Mentions | 29 | 0.870 | 0.865 | 0.0% | KXTRUTHSOCIALD (27), KXTRUMPPHOTO (2) |
| NBA | 5873 | 0.020 | 0.070 | 84.0% | KXNBASPREAD (2152), KXNBATOTAL (1742), KXNBAGAME (1273) |
| NCAA Football | 194 | 0.010 | 0.012 | 100.0% | KXNCAAFGAME (194) |
| NCAA Men's Basketball | 50 | 0.010 | 0.014 | 98.0% | KXNCAAMBGAME (48), KXNCAAMBSPREAD (2) |
| NFL | 5306 | 0.090 | 0.101 | 19.9% | KXNFLSPREAD (2991), KXNFLTOTAL (1384), KXNFLGAME (612) |
| NHL | 2 | 0.010 | 0.010 | 100.0% | KXNHLSPREAD (2) |
| Other | 106 | 0.400 | 0.482 | 0.0% | KXQUICKSETTLE (89), KXCOPPERD (17) |
| Perps/Futures | 2 | 0.470 | 0.280 | 0.0% | KXDEMOFUTHOURLY (2) |
| Politics | 6 | 0.980 | 0.913 | 0.0% | KXAPRPOTUS (2), KXTRUMPNOMNUM (2), KXACTBLUETOP (2) |
| Soccer | 47 | 0.040 | 0.148 | 66.0% | KXLIGAMXGAME (35), KXALEAGUETOTAL (4), KXIDNSLTOTAL (2) |
| Tennis | 1 | 0.960 | 0.960 | 0.0% | KXITFSETWINNER (1) |
| Weather | 87 | 0.040 | 0.160 | 86.2% | KXRAINSHARD2 (75), KXTEMPNYCHS (12) |

## 5. Near-term fillable opportunities (live book + closing <72h)

| Category | Markets | Live ticks | Top series (markets) |
|---|---:|---:|---|
| NBA | 1217 | 5410 | KXNBASPREAD (429), KXNBATOTAL (377), KXNBAGAME (56) |
| NFL | 142 | 411 | KXNFLRECYDS (26), KXNFLRSHYDS (21), KXNFLRECYDSPROT (16) |
| Finance | 99 | 1089 | KXINXU (84), KXNASDAQ100U (15) |
| Other | 48 | 62 | KXQUICKSETTLE (43), KXCOPPERD (5) |
| Weather | 35 | 75 | KXRAINSHARD2 (35) |
| NCAA Football | 14 | 77 | KXNCAAFGAME (14) |
| Intl Basketball | 11 | 26 | KXCBATOTAL (4), KXBBLTOTAL (2), KXABASPREAD (1) |
| NCAA Men's Basketball | 10 | 30 | KXNCAAMBGAME (8), KXNCAAMBSPREAD (2) |
| Commodities | 9 | 9 | KXDIESELD (6), KXAAAGASD (3) |
| Soccer | 6 | 9 | KXALEAGUETOTAL (2), KXEFLCHAMPIONSHIP1HBTTS (1), KXEFLL11HBTTS (1) |
| Esports | 4 | 4 | KXDOTA2MAP (2), KXCS2MAP (1), KXDOTA2GAME (1) |
| Economics | 2 | 2 | KXUSDCNYAH (1), KXUSDSGDAH (1) |
| Mentions | 2 | 3 | KXTRUTHSOCIALD (2) |
| NHL | 2 | 2 | KXNHLSPREAD (2) |
| Perps/Futures | 2 | 2 | KXDEMOFUTHOURLY (2) |

## 6. Weather deep dive (KXHIGH/KXLOW/KXRAIN/KXSNOW)

- Probe (2026-12-28 00:57:12Z): open markets 2837, two-sided 208 (7.3%), series 279.
- Family concentration (probe all_series, 279 weather series): KXHIGH 35 series / 366 markets / 119 books (in 25 series); KXRAIN 57 series / 854 markets / 80 books (2 series); KXLOW 35 series / 366 markets / 9 books (4 series).
- DB Weather category: series in DB: 91; series starting KXHIGH 10, KXLOW 10, KXRAIN 41, KXSNOW 0.
- Probe per-series split (top 12 of 279 weather series): KXRAIN (85m/10b), KXRAINSHARD2 (70m/70b), KXRAINNYE (51m/0b), KXSNOW (48m/0b), KXCDDCUB (39m/0b), KXRAINWKND (37m/0b), KXPRECIPNIGHTSWEEKENDS (34m/0b), KXPRECIPDAYSWEEKDAYS (33m/0b), KXHDDCUB (26m/0b), KXTORNADO (26m/0b), KXSNOWNYE (24m/0b), KXSNOWDAYS (23m/0b)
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

