# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-27T20:23:28.625372+00:00 · Mode: **LIVE**

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: 50°F (retrieved 2026-12-27T20:23:27.080250+00:00, https://api.weather.gov/gridpoints/OKX/33,42/forecast)
- `KXHIGHNY-26DEC28-T55` Will the maximum temperature be >55° on Dec 28, 2026?: $0.07
- `KXHIGHNY-26DEC28-T48` Will the maximum temperature be <48° on Dec 28, 2026?: $0.61
- `KXHIGHNY-26DEC28-B54.5` Will the maximum temperature be 54-55° on Dec 28, 2026?: $0.07500000000000001
- `KXHIGHNY-26DEC28-B52.5` Will the maximum temperature be 52-53° on Dec 28, 2026?: $0.09
- `KXHIGHNY-26DEC28-B50.5` Will the maximum temperature be 50-51° on Dec 28, 2026?: $0.15000000000000002
- `KXHIGHNY-26DEC28-B48.5` Will the maximum temperature be 48-49° on Dec 28, 2026?: $0.175
- `KXHIGHNY-26DEC27-T53` Will the maximum temperature be >53° on Dec 27, 2026?: $0.41000000000000003
- `KXHIGHNY-26DEC27-T46` Will the maximum temperature be <46° on Dec 27, 2026?: $0.48000000000000004
- `KXHIGHNY-26DEC27-B52.5` Will the maximum temperature be 52-53° on Dec 27, 2026?: $0.495
- `KXHIGHNY-26DEC27-B50.5` Will the maximum temperature be 50-51° on Dec 27, 2026?: $0.5
- `KXHIGHNY-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.125
- `KXHIGHNY-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.61
- Rules (first bracket): If the maximum temperature recorded at New York City (CLINYC) for Dec 28, 2026, is greater than 55° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Chicago (KXHIGHCHI)
- NWS forecast high: 45°F (retrieved 2026-12-27T20:23:27.628798+00:00, https://api.weather.gov/gridpoints/LOT/76,73/forecast)
- `KXHIGHCHI-26DEC28-T48` Will the maximum temperature be >48° on Dec 28, 2026?: $0.005
- `KXHIGHCHI-26DEC28-T41` Will the maximum temperature be <41° on Dec 28, 2026?: $0.255
- `KXHIGHCHI-26DEC28-B47.5` Will the maximum temperature be 47-48° on Dec 28, 2026?: $0.47000000000000003
- `KXHIGHCHI-26DEC28-B45.5` Will the maximum temperature be 45-46° on Dec 28, 2026?: $0.05
- `KXHIGHCHI-26DEC28-B43.5` Will the maximum temperature be 43-44° on Dec 28, 2026?: $0.185
- `KXHIGHCHI-26DEC28-B41.5` Will the maximum temperature be 41-42° on Dec 28, 2026?: $0.405
- `KXHIGHCHI-26DEC27-T49` Will the maximum temperature be >49° on Dec 27, 2026?: $0.005
- `KXHIGHCHI-26DEC27-T42` Will the maximum temperature be <42° on Dec 27, 2026?: $0.185
- `KXHIGHCHI-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.005
- `KXHIGHCHI-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.66
- `KXHIGHCHI-26DEC27-B44.5` Will the maximum temperature be 44-45° on Dec 27, 2026?: $0.24
- `KXHIGHCHI-26DEC27-B42.5` Will the maximum temperature be 42-43° on Dec 27, 2026?: $0.05
- Rules (first bracket): If the maximum temperature recorded at Chicago (CLIMDW) for Dec 28, 2026, is greater than 48° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Denver (KXHIGHDEN)
- NWS forecast high: 59°F (retrieved 2026-12-27T20:23:28.153536+00:00, https://api.weather.gov/gridpoints/BOU/63,62/forecast)
- `KXHIGHDEN-26DEC28-T52` Will the maximum temperature be >52° on Dec 28, 2026?: $0.465
- `KXHIGHDEN-26DEC28-T45` Will the maximum temperature be <45° on Dec 28, 2026?: $0.5
- `KXHIGHDEN-26DEC28-B51.5` Will the maximum temperature be 51-52° on Dec 28, 2026?: $0.16999999999999998
- `KXHIGHDEN-26DEC28-B49.5` Will the maximum temperature be 49-50° on Dec 28, 2026?: $0.33
- `KXHIGHDEN-26DEC28-B47.5` Will the maximum temperature be 47-48° on Dec 28, 2026?: $0.395
- `KXHIGHDEN-26DEC28-B45.5` Will the maximum temperature be 45-46° on Dec 28, 2026?: $0.115
- `KXHIGHDEN-26DEC27-T54` Will the maximum temperature be >54° on Dec 27, 2026?: $0.15
- `KXHIGHDEN-26DEC27-T47` Will the maximum temperature be <47° on Dec 27, 2026?: $0.1
- `KXHIGHDEN-26DEC27-B53.5` Will the maximum temperature be 53-54° on Dec 27, 2026?: $0.21
- `KXHIGHDEN-26DEC27-B51.5` Will the maximum temperature be 51-52° on Dec 27, 2026?: $0.10500000000000001
- `KXHIGHDEN-26DEC27-B49.5` Will the maximum temperature be 49-50° on Dec 27, 2026?: $0.495
- `KXHIGHDEN-26DEC27-B47.5` Will the maximum temperature be 47-48° on Dec 27, 2026?: $0.5
- Rules (first bracket): If the maximum temperature recorded at Denver (CLIDEN) for Dec 28, 2026, is greater than 52° fahrenheit according to The Weather Company, then the market resolves to Yes.


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: KXNBAGAME-26DEC27OKCHOU-OKC, KXNBAGAME-26DEC27OKCHOU-HOU, KXNBAGAME-26DEC27ATLSAS-ATL, KXNFLGAME-26DEC27SFKC-KC, KXNFLGAME-26DEC27SFKC-SF, KXNCAAFGAME-27JAN01BYUUGA-BYU, KXNCAAFGAME-27JAN01BYUUGA-UGA, KXHIGHNY-26DEC27-B46.5, KXHIGHNY-26DEC27-T46, KXNBAPTS-26DEC27OKCHOU-HOUJSMITH10-20, KXNBAPTS-26DEC27OKCHOU-HOUJSMITH10-15, KXNBAPTS-26DEC27OKCHOU-HOUJSMITH10-10.

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
