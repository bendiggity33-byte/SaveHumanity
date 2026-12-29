# Weather & Non-Sports Live Research Report (`arena/05e83428`, #266)

- **Generated at (UTC):** `2026-12-28T06:55:27.605070+00:00`
- **Geo-Compliance Context (Decision D2, #110):** Kalshi DEMO returns HTTP 403 on Sports/Elections/Politics/Mentions/Science from Washington Actions runners. **Climate & Weather**, **Financials (`KXINXU`)**, **Crypto (`KXBTCD`/`KXBTC`/`KXETH`)**, **Economics (`KXFED`)**, and **Commodities** remain 100% eligible.

## 1. Weather Bracket Partition Math Verification

Continuity-corrected Normal(mu, sigma) integrals across sibling `-B` and `-T` contracts sum to `1.000000` by construction:

| Event | Contracts | Sum at 50°F (sigma=3.5) | Finalized Winning Bracket |
|---|---:|---:|---|
| `KXHIGHNY-2026-12-25` | 6 | 1.000000 | `KXHIGHNY-26DEC25-B55.5` |
| `KXHIGHNY-2026-12-26` | 6 | 1.000000 | `KXHIGHNY-26DEC26-B46.5` |

## 2. Live NWS Station Forecasts & METAR Observations (16 Stations)

| Station | City | Date | NWS High | NWS Low | Latest METAR | Condition |
|---|---|---|---:|---:|---:|---|
| `KATL` | Atlanta | 2026-12-28 | 52.0°F | 34.0°F | 41.0°F | Sunny |
| `KAUS` | Austin | 2026-12-28 | 64.0°F | 31.0°F | 30.2°F | Sunny |
| `KBOS` | Boston | 2026-12-28 | 53.0°F | 42.0°F | 42.8°F | Heavy Rain |
| `KDCA` | Washington DC | 2026-12-28 | 48.0°F | 39.0°F | 42.8°F | Rain |
| `KDEN` | Denver | 2026-12-28 | 48.0°F | 22.0°F | 24.8°F | Sunny |
| `KDFW` | Dallas/Fort Worth | 2026-12-28 | 60.0°F | 33.0°F | 39.2°F | Sunny |
| `KEWR` | Newark | 2026-12-28 | 50.0°F | 40.0°F | 42.8°F | Rain |
| `KIAH` | Houston | 2026-12-28 | 62.0°F | 37.0°F | 44.6°F | Sunny |
| `KLAS` | Las Vegas | 2026-12-28 | 55.0°F | 39.0°F | 42.8°F | Partly Sunny |
| `KLAX` | Los Angeles | 2026-12-28 | 71.0°F | 52.0°F | 60.8°F | Mostly Cloudy then Light Rain Likely |
| `KMIA` | Miami | 2026-12-28 | 73.0°F | 54.0°F | 66.2°F | Sunny |
| `KMSP` | Minneapolis | 2026-12-28 | 36.0°F | 24.0°F | 30.0°F | Rain And Snow Likely |
| `KNYC` | New York | 2026-12-28 | 49.0°F | 42.0°F | 46.0°F | Rain |
| `KORD` | Chicago | 2026-12-28 | 44.0°F | 30.0°F | 33.8°F | Patchy Fog then Mostly Cloudy |
| `KPHL` | Philadelphia | 2026-12-28 | 49.0°F | 37.0°F | 44.6°F | Rain |
| `KSFO` | San Francisco | 2026-12-28 | 58.0°F | 47.0°F | 51.8°F | Rain |

## 3. SH-STRAT-004 Live 10-Gate Weather Signal Summary

- **Total US Weather Contracts Evaluated:** `68`
- **10/10 Gates Passed (`BET`):** `1`
- **Market-Slate `BET` (`>=75%` + Hard Gates; 9/10 failing `LIQUIDITY` spread >`$0.06`):** `21`

| Ticker | Station | Date | Kind | Forecast | Model P(YES) | Mkt Mid | Side | EV/Contract | Gates | Failed | Decision |
|---|---|---|---|---:|---:|---:|---|---:|---:|---|---|
| `KXHIGHMIA-26DEC28-B73.5` | `KMIA` | 2026-12-28 | between | 73.0°F | 0.223 | 0.075 | YES | $0.1164 | 10/10 | `—` | `BET` |
| `KXHIGHLAX-26DEC28-B72.5` | `KLAX` | 2026-12-28 | between | 71.0°F | 0.206 | 0.425 | NO | $0.1775 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTDAL-26DEC28-B62.5` | `KDFW` | 2026-12-28 | between | 60.0°F | 0.175 | 0.465 | NO | $0.1684 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTBOS-26DEC28-B50.5` | `KBOS` | 2026-12-28 | between | 53.0°F | 0.175 | 0.485 | NO | $0.1586 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHMIA-26DEC28-B69.5` | `KMIA` | 2026-12-28 | between | 73.0°F | 0.138 | 0.330 | NO | $0.1568 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTMIN-26DEC28-B38.5` | `KMSP` | 2026-12-28 | between | 36.0°F | 0.175 | 0.470 | NO | $0.1488 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTSFO-26DEC28-B59.5` | `KSFO` | 2026-12-28 | between | 58.0°F | 0.206 | 0.430 | NO | $0.1480 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHLAX-26DEC28-B70.5` | `KLAX` | 2026-12-28 | between | 71.0°F | 0.223 | 0.450 | NO | $0.1212 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHCHI-26DEC28-B45.5` | `KORD` | 2026-12-28 | between | 44.0°F | 0.206 | 0.055 | YES | $0.0994 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTDAL-26DEC28-B58.5` | `KDFW` | 2026-12-28 | between | 60.0°F | 0.206 | 0.070 | YES | $0.0994 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHDEN-26DEC28-B49.5` | `KDEN` | 2026-12-28 | between | 48.0°F | 0.206 | 0.390 | NO | $0.0991 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTBOS-26DEC28-T50` | `KBOS` | 2026-12-28 | below | 53.0°F | 0.159 | 0.350 | NO | $0.0879 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHAUS-26DEC28-T69` | `KAUS` | 2026-12-28 | above | 64.0°F | 0.058 | 0.155 | NO | $0.0830 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHCHI-26DEC28-T41` | `KORD` | 2026-12-28 | below | 44.0°F | 0.159 | 0.245 | NO | $0.0686 | 9/10 | `LIQUIDITY` | `BET` |
| `KXHIGHTSFO-26DEC28-B57.5` | `KSFO` | 2026-12-28 | between | 58.0°F | 0.223 | 0.340 | NO | $0.0626 | 9/10 | `LIQUIDITY` | `BET` |
