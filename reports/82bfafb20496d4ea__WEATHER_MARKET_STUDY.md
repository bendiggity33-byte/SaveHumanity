# WEATHER MARKET STUDY — FORECASTS, ACTUALS & CONTRACT PRICES

- Generated: 2026-12-26T06:57:42.658866+00:00 · Mode: **LIVE**

Live weather study — NWS forecast (api.weather.gov, Tier A) vs Kalshi demo bracket prices. Settlement follows each contract's rules_primary (quoted below).

### New York (KXHIGHNY)
- NWS forecast high: 50°F (retrieved 2026-12-26T06:57:40.754851+00:00, https://api.weather.gov/gridpoints/OKX/33,42/forecast)
- `KXHIGHNY-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.06
- `KXHIGHNY-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.295
- `KXHIGHNY-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.5
- `KXHIGHNY-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.21000000000000002
- `KXHIGHNY-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.51
- `KXHIGHNY-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.14
- Rules (first bracket): If the maximum temperature recorded at New York City (CLINYC) for Dec 26, 2026, is greater than 51° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Chicago (KXHIGHCHI)
- NWS forecast high: 44°F (retrieved 2026-12-26T06:57:41.352074+00:00, https://api.weather.gov/gridpoints/LOT/76,73/forecast)
- `KXHIGHCHI-26DEC26-T48` Will the maximum temperature be >48° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-T41` Will the maximum temperature be <41° on Dec 26, 2026?: $0.005
- `KXHIGHCHI-26DEC26-B47.5` Will the maximum temperature be 47-48° on Dec 26, 2026?: $0.16999999999999998
- `KXHIGHCHI-26DEC26-B45.5` Will the maximum temperature be 45-46° on Dec 26, 2026?: $0.41000000000000003
- `KXHIGHCHI-26DEC26-B43.5` Will the maximum temperature be 43-44° on Dec 26, 2026?: $0.315
- `KXHIGHCHI-26DEC26-B41.5` Will the maximum temperature be 41-42° on Dec 26, 2026?: $0.095
- Rules (first bracket): If the maximum temperature recorded at Chicago (CLIMDW) for Dec 26, 2026, is greater than 48° fahrenheit according to The Weather Company, then the market resolves to Yes.

### Denver (KXHIGHDEN)
- NWS forecast high: 60°F (retrieved 2026-12-26T06:57:42.035737+00:00, https://api.weather.gov/gridpoints/BOU/63,62/forecast)
- `KXHIGHDEN-26DEC26-T51` Will the maximum temperature be >51° on Dec 26, 2026?: $0.5
- `KXHIGHDEN-26DEC26-T44` Will the maximum temperature be <44° on Dec 26, 2026?: $0.475
- `KXHIGHDEN-26DEC26-B50.5` Will the maximum temperature be 50-51° on Dec 26, 2026?: $0.5
- `KXHIGHDEN-26DEC26-B48.5` Will the maximum temperature be 48-49° on Dec 26, 2026?: $0.455
- `KXHIGHDEN-26DEC26-B46.5` Will the maximum temperature be 46-47° on Dec 26, 2026?: $0.01
- `KXHIGHDEN-26DEC26-B44.5` Will the maximum temperature be 44-45° on Dec 26, 2026?: $0.435
- `KXHIGHDEN-26DEC25-T57` Will the maximum temperature be >57° on Dec 25, 2026?: $0.5
- `KXHIGHDEN-26DEC25-T50` Will the maximum temperature be <50° on Dec 25, 2026?: $0.035
- `KXHIGHDEN-26DEC25-B56.5` Will the maximum temperature be 56-57° on Dec 25, 2026?: $0.095
- `KXHIGHDEN-26DEC25-B54.5` Will the maximum temperature be 54-55° on Dec 25, 2026?: $0.555
- `KXHIGHDEN-26DEC25-B52.5` Will the maximum temperature be 52-53° on Dec 25, 2026?: $0.47000000000000003
- `KXHIGHDEN-26DEC25-B50.5` Will the maximum temperature be 50-51° on Dec 25, 2026?: $0.115
- Rules (first bracket): If the maximum temperature recorded at Denver (CLIDEN) for Dec 26, 2026, is greater than 51° fahrenheit according to The Weather Company, then the market resolves to Yes.


Live weather study accumulates: NWS forecasts per issue (api.weather.gov), settlement actuals, and Kalshi demo price ticks in data/processed/.
Tracked tickers this run: KXNBAGAME-26DEC27INDDEN-IND, KXNBAGAME-26DEC27CHAMIA-CHA, KXNBAGAME-26DEC27ATLSAS-ATL, KXNFLGAME-26DEC27SFKC-KC, KXNFLGAME-26DEC27SFKC-SF, KXNFLGAME-26DEC27JACDAL-DAL, KXNCAAFGAME-27JAN01BYUUGA-UGA, KXNCAAFGAME-27JAN01BYUUGA-BYU, KXNCAAFGAME-27JAN01IOWAND-IOWA, KXHIGHNY-26DEC26-B46.5, KXHIGHNY-26DEC26-B48.5, KXHIGHNY-26DEC26-B44.5.

## Method
- Forecasts: NWS api.weather.gov point forecasts (Tier A, provenance per fetch).
- Actuals: settlement-station observation per the contract's `rules_primary` (read before trading).
- Prices: Kalshi demo price-time ticks from the tracker (epoch seconds).
- Tests: revision-delta vs next-tick price move; forecast-error distribution vs market-implied; jump/reversion behaviour around unexpected actuals.
