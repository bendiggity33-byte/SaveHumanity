# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-26T19:48:30.687992+00:00 · Mode: **LIVE**

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: 50°F (retrieved 2026-12-26T19:48:28.348206+00:00, https://api.weather.gov/gridpoints/OKX/33,42/forecast)
- `KXHIGHNY-26DEC27-T53` Will the maximum temperature be >53° on Dec 27, 2026?: $0.005
- `KXHIGHNY-26DEC27-T46` Will the maximum temperature be <46° on Dec 27, 2026?: $0.22999999999999998
- `KXHIGHNY-26DEC27-B52.5` Will the maximum temperature be 52-53° on Dec 27, 2026?: $0.005
- `KXHIGHNY-26DEC27-B50.5` Will the maximum temperature be 50-51° on Dec 27, 2026?: $0.5
- `KXHIGHNY-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.365
- `KXHIGHNY-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.385
- `KXHIGHNY-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.465
- `KXHIGHNY-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.27
- `KXHIGHNY-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.5
- `KXHIGHNY-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.115
- `KXHIGHNY-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.8
- `KXHIGHNY-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.235
- Rules (first bracket): If the maximum temperature recorded at New York City (CLINYC) for Dec 27, 2026, is greater than 53° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Chicago (KXHIGHCHI)
- NWS forecast high: 46°F (retrieved 2026-12-26T19:48:29.108544+00:00, https://api.weather.gov/gridpoints/LOT/76,73/forecast)
- `KXHIGHCHI-26DEC27-T49` Will the maximum temperature be >49° on Dec 27, 2026?: $0.005
- `KXHIGHCHI-26DEC27-T42` Will the maximum temperature be <42° on Dec 27, 2026?: $0.195
- `KXHIGHCHI-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.5
- `KXHIGHCHI-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.32499999999999996
- `KXHIGHCHI-26DEC27-B44.5` Will the maximum temperature be 44-45° on Dec 27, 2026?: $0.32999999999999996
- `KXHIGHCHI-26DEC27-B42.5` Will the maximum temperature be 42-43° on Dec 27, 2026?: $0.115
- `KXHIGHCHI-26DEC26-T48` Will the maximum temperature be >48° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-T41` Will the maximum temperature be <41° on Dec 26, 2026?: $0.1
- `KXHIGHCHI-26DEC26-B47.5` Will the maximum temperature be 47-48° on Dec 26, 2026?: $0.095
- `KXHIGHCHI-26DEC26-B45.5` Will the maximum temperature be 45-46° on Dec 26, 2026?: $0.5
- `KXHIGHCHI-26DEC26-B43.5` Will the maximum temperature be 43-44° on Dec 26, 2026?: $0.365
- `KXHIGHCHI-26DEC26-B41.5` Will the maximum temperature be 41-42° on Dec 26, 2026?: $0.095
- Rules (first bracket): If the maximum temperature recorded at Chicago (CLIMDW) for Dec 27, 2026, is greater than 49° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Denver (KXHIGHDEN)
- NWS forecast high: 59°F (retrieved 2026-12-26T19:48:29.780100+00:00, https://api.weather.gov/gridpoints/BOU/63,62/forecast)
- `KXHIGHDEN-26DEC27-T54` Will the maximum temperature be >54° on Dec 27, 2026?: $0.105
- `KXHIGHDEN-26DEC27-T47` Will the maximum temperature be <47° on Dec 27, 2026?: $0.5
- `KXHIGHDEN-26DEC27-B53.5` Will the maximum temperature be 53-54° on Dec 27, 2026?: $0.23
- `KXHIGHDEN-26DEC27-B51.5` Will the maximum temperature be 51-52° on Dec 27, 2026?: $0.265
- `KXHIGHDEN-26DEC27-B49.5` Will the maximum temperature be 49-50° on Dec 27, 2026?: $0.22
- `KXHIGHDEN-26DEC27-B47.5` Will the maximum temperature be 47-48° on Dec 27, 2026?: $0.005
- `KXHIGHDEN-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.5
- `KXHIGHDEN-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.035
- `KXHIGHDEN-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.08
- `KXHIGHDEN-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.37
- Rules (first bracket): If the maximum temperature recorded at Denver (CLIDEN) for Dec 27, 2026, is greater than 54° fahrenheit according to The Weather Company, then the market resolves to Yes.


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: KXNBAGAME-26DEC26PORWAS-WAS, KXNBAGAME-26DEC26PORWAS-POR, KXNBAGAME-26DEC26MEMLAC-LAC, KXNFLGAME-26DEC27SFKC-KC, KXNFLGAME-26DEC27SFKC-SF, KXNFLGAME-26DEC27NENYJ-NE, KXNCAAFGAME-27JAN01BYUUGA-UGA, KXNCAAFGAME-27JAN01BYUUGA-BYU, KXHIGHNY-26DEC26-B46.5, KXHIGHNY-26DEC26-B44.5, KXNBAPTS-26DEC26PORWAS-WASTYOUNG3-30, KXNBAPTS-26DEC26PORWAS-PORJMORANT1-35.

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
