# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-27T04:52:50.949027+00:00 · Mode: **LIVE**

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: 50°F (retrieved 2026-12-27T04:52:50.126490+00:00, https://api.weather.gov/gridpoints/OKX/33,42/forecast)
- `KXHIGHNY-26DEC27-T53` Will the maximum temperature be >53° on Dec 27, 2026?: $0.095
- `KXHIGHNY-26DEC27-T46` Will the maximum temperature be <46° on Dec 27, 2026?: $0.425
- `KXHIGHNY-26DEC27-B52.5` Will the maximum temperature be 52-53° on Dec 27, 2026?: $0.055
- `KXHIGHNY-26DEC27-B50.5` Will the maximum temperature be 50-51° on Dec 27, 2026?: $0.26
- `KXHIGHNY-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.26
- `KXHIGHNY-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.48
- `KXHIGHNY-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.455
- `KXHIGHNY-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.10500000000000001
- `KXHIGHNY-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.03
- `KXHIGHNY-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.14
- `KXHIGHNY-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.635
- `KXHIGHNY-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.11499999999999999
- Rules (first bracket): If the maximum temperature recorded at New York City (CLINYC) for Dec 27, 2026, is greater than 53° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Chicago (KXHIGHCHI)
- NWS forecast high: 47°F (retrieved 2026-12-27T04:52:50.410338+00:00, https://api.weather.gov/gridpoints/LOT/76,73/forecast)
- `KXHIGHCHI-26DEC27-T49` Will the maximum temperature be >49° on Dec 27, 2026?: $0.005
- `KXHIGHCHI-26DEC27-T42` Will the maximum temperature be <42° on Dec 27, 2026?: $0.14
- `KXHIGHCHI-26DEC27-B48.5` Will the maximum temperature be 48-49° on Dec 27, 2026?: $0.5
- `KXHIGHCHI-26DEC27-B46.5` Will the maximum temperature be 46-47° on Dec 27, 2026?: $0.355
- `KXHIGHCHI-26DEC27-B44.5` Will the maximum temperature be 44-45° on Dec 27, 2026?: $0.42
- `KXHIGHCHI-26DEC27-B42.5` Will the maximum temperature be 42-43° on Dec 27, 2026?: $0.545
- `KXHIGHCHI-26DEC26-T48` Will the maximum temperature be >48° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-T41` Will the maximum temperature be <41° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-B47.5` Will the maximum temperature be 47-48° on Dec 26, 2026?: $0.095
- `KXHIGHCHI-26DEC26-B45.5` Will the maximum temperature be 45-46° on Dec 26, 2026?: $0.42000000000000004
- `KXHIGHCHI-26DEC26-B43.5` Will the maximum temperature be 43-44° on Dec 26, 2026?: $0.485
- `KXHIGHCHI-26DEC26-B41.5` Will the maximum temperature be 41-42° on Dec 26, 2026?: $0.095
- Rules (first bracket): If the maximum temperature recorded at Chicago (CLIMDW) for Dec 27, 2026, is greater than 49° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Denver (KXHIGHDEN)
- NWS forecast high: 59°F (retrieved 2026-12-27T04:52:50.678811+00:00, https://api.weather.gov/gridpoints/BOU/63,62/forecast)
- `KXHIGHDEN-26DEC27-T54` Will the maximum temperature be >54° on Dec 27, 2026?: $0.1
- `KXHIGHDEN-26DEC27-T47` Will the maximum temperature be <47° on Dec 27, 2026?: $0.5
- `KXHIGHDEN-26DEC27-B53.5` Will the maximum temperature be 53-54° on Dec 27, 2026?: $0.315
- `KXHIGHDEN-26DEC27-B51.5` Will the maximum temperature be 51-52° on Dec 27, 2026?: $0.255
- `KXHIGHDEN-26DEC27-B49.5` Will the maximum temperature be 49-50° on Dec 27, 2026?: $0.30000000000000004
- `KXHIGHDEN-26DEC27-B47.5` Will the maximum temperature be 47-48° on Dec 27, 2026?: $0.01
- `KXHIGHDEN-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.03
- `KXHIGHDEN-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.465
- `KXHIGHDEN-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.1
- `KXHIGHDEN-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.6799999999999999
- Rules (first bracket): If the maximum temperature recorded at Denver (CLIDEN) for Dec 27, 2026, is greater than 54° fahrenheit according to The Weather Company, then the market resolves to Yes.


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: KXNBAGAME-26DEC26MEMLAC-LAC, KXNBAGAME-26DEC26MEMLAC-MEM, KXNBAGAME-26DEC27OKCHOU-OKC, KXNFLGAME-26DEC27SFKC-KC, KXNFLGAME-26DEC27SFKC-SF, KXNFLGAME-26DEC27NENYJ-NE, KXNCAAFGAME-27JAN01BYUUGA-BYU, KXNCAAFGAME-27JAN01BYUUGA-UGA, KXNCAAFGAME-27JAN01IOWAND-IOWA, KXHIGHNY-26DEC26-B46.5, KXHIGHNY-26DEC26-B44.5, KXNBAPTS-26DEC26MEMLAC-MEMZEDEY14-5.

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
