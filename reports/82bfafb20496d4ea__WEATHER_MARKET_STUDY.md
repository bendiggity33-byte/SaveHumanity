# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-25T23:57:30.812759+00:00 · Mode: **LIVE**

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: 50°F (retrieved 2026-12-25T23:57:29.877453+00:00, https://api.weather.gov/gridpoints/OKX/33,42/forecast)
- `KXHIGHNY-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.095
- `KXHIGHNY-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.115
- `KXHIGHNY-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.047
- `KXHIGHNY-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.295
- `KXHIGHNY-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.505
- `KXHIGHNY-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.5700000000000001
- `KXHIGHNY-26DEC25-T58` Will the maximum temperature be >58° on Dec 25, 2026?: $0.005
- `KXHIGHNY-26DEC25-T51` Will the maximum temperature be <51° on Dec 25, 2026?: $0.495
- `KXHIGHNY-26DEC25-B57.5` Will the maximum temperature be 57-58° on Dec 25, 2026?: $0.005
- `KXHIGHNY-26DEC25-B55.5` Will the maximum temperature be 55-56° on Dec 25, 2026?: $0.995
- `KXHIGHNY-26DEC25-B53.5` Will the maximum temperature be 53-54° on Dec 25, 2026?: $0.005
- `KXHIGHNY-26DEC25-B51.5` Will the maximum temperature be 51-52° on Dec 25, 2026?: $0.495
- Rules (first bracket): If the maximum temperature recorded at New York City (CLINYC) for Dec 26, 2026, is greater than 51° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Chicago (KXHIGHCHI)
- NWS forecast high: 44°F (retrieved 2026-12-25T23:57:30.297719+00:00, https://api.weather.gov/gridpoints/LOT/76,73/forecast)
- `KXHIGHCHI-26DEC26-T48` Will the maximum temperature be >48° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-T41` Will the maximum temperature be <41° on Dec 26, 2026?: $0.051000000000000004
- `KXHIGHCHI-26DEC26-B47.5` Will the maximum temperature be 47-48° on Dec 26, 2026?: $0.125
- `KXHIGHCHI-26DEC26-B45.5` Will the maximum temperature be 45-46° on Dec 26, 2026?: $0.345
- `KXHIGHCHI-26DEC26-B43.5` Will the maximum temperature be 43-44° on Dec 26, 2026?: $0.24
- `KXHIGHCHI-26DEC26-B41.5` Will the maximum temperature be 41-42° on Dec 26, 2026?: $0.068
- `KXHIGHCHI-26DEC25-T42` Will the maximum temperature be >42° on Dec 25, 2026?: $0.1
- `KXHIGHCHI-26DEC25-T35` Will the maximum temperature be <35° on Dec 25, 2026?: $0.235
- `KXHIGHCHI-26DEC25-B41.5` Will the maximum temperature be 41-42° on Dec 25, 2026?: $0.047
- `KXHIGHCHI-26DEC25-B39.5` Will the maximum temperature be 39-40° on Dec 25, 2026?: $0.0885
- `KXHIGHCHI-26DEC25-B37.5` Will the maximum temperature be 37-38° on Dec 25, 2026?: $0.31000000000000005
- `KXHIGHCHI-26DEC25-B35.5` Will the maximum temperature be 35-36° on Dec 25, 2026?: $0.48
- Rules (first bracket): If the maximum temperature recorded at Chicago (CLIMDW) for Dec 26, 2026, is greater than 48° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Denver (KXHIGHDEN)
- NWS forecast high: 60°F (retrieved 2026-12-25T23:57:30.575193+00:00, https://api.weather.gov/gridpoints/BOU/63,62/forecast)
- `KXHIGHDEN-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.0
- `KXHIGHDEN-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.52
- `KXHIGHDEN-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.0
- `KXHIGHDEN-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.455
- `KXHIGHDEN-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.47000000000000003
- `KXHIGHDEN-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.47
- `KXHIGHDEN-26DEC25-T57` Will the maximum temperature be >57° on Dec 25, 2026?: $0.1
- `KXHIGHDEN-26DEC25-T50` Will the maximum temperature be <50° on Dec 25, 2026?: $0.0195
- `KXHIGHDEN-26DEC25-B56.5` Will the maximum temperature be 56-57° on Dec 25, 2026?: $0.1
- `KXHIGHDEN-26DEC25-B54.5` Will the maximum temperature be 54-55° on Dec 25, 2026?: $0.555
- `KXHIGHDEN-26DEC25-B52.5` Will the maximum temperature be 52-53° on Dec 25, 2026?: $0.47000000000000003
- `KXHIGHDEN-26DEC25-B50.5` Will the maximum temperature be 50-51° on Dec 25, 2026?: $0.11
- Rules (first bracket): If the maximum temperature recorded at Denver (CLIDEN) for Dec 26, 2026, is greater than 51° fahrenheit according to The Weather Company, then the market resolves to Yes.


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: KXNBAGAME-26DEC25PHILAL-PHI, KXNBAGAME-26DEC25PHILAL-LAL, KXNBAGAME-26DEC25DENGSW-GSW, KXNFLGAME-26DEC25BUFDEN-DEN, KXNFLGAME-26DEC25BUFDEN-BUF, KXNFLGAME-26DEC27SFKC-KC, KXNCAAFGAME-27JAN01BYUUGA-BYU, KXNCAAFGAME-27JAN01BYUUGA-UGA, KXNCAAMBGAME-26DEC28FITFGCU-FIT, KXNCAAMBGAME-26DEC28FITFGCU-FGCU, KXHIGHNY-26DEC25-B55.5.

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
