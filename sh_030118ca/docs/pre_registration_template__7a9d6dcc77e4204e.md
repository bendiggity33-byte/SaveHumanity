# sh_030118ca — Pre-registration template (frozen before first bet)

This file is reproduced per strategy before the first trade. It is frozen
(the hash is recorded in the preregistration ledger). Changes after
first bet invalidate the strategy and require a new preregistration.

## Pre-registration: NBA/NFL/NCAA full-game simulation (illustrative defaults)
- **Signal**: full-game simulation produces two estimators; disagreement ≤ 10pp published headline; blend underneath; EV ≥ 3% per-unit stake; lags ≤ 2h.
- **Thresholds**: >= 75% gates pass; critical gates pass; |luck z| ≤ 1.96; market-anchored prior present.
- **Universe**:
  - Sports: NBA, NFL, NCAA college football, NCAA men's basketball, NCAA women's basketball.
  - Event types (non-sports): weather, culture, crypto, elections, politics, tech and science, mentions, economics, commodities, finance, companies, perps, invest.
- **Settlement rule**: sports → official final scores; weather → The Weather Company (temperature series) + NWS (precipitation/snowfall); elections/crypto/etc. → exchange-specific rulebook (verified before first trade).
- **Stake rule**: 1 unit (1% virtual bankroll) iff >= 75% gates pass; else 0 units.
- **Hash of this preregistration**: \`_set_at_frozen_time\`
- **Hash of this report**: \`_set_at_frozen_time\`
- **Frozen timestamp (UTC)**: \`_set_at_frozen_time\`
- **Owner**: arena-030118ca-savehumanity (session)

## Frozen register
| Strategy ID | Signal | Thresholds | Universe | Settlement rule | Hash | Frozen at |
|-------------|--------|-----------|----------|------------------|------|-----------|
| NBA_NFL_NCAA_FULLGAME_SIM_v1 | full-game sim, two estimators | >=75% gates, EV>=3%, disagreement<=10pp | NBA/NFL/NCAAF/NCAAB | official finals | _pending_ | _pending_ |
| WEATHER_TEMP_HIGHS_v1 | weather-market anchored | >=75% gates, <=4h forecast fresh | weather temperature markets | The Weather Company | _pending_ | _pending_ |

## Post-registration
- Score realized ROI vs. pre-registered EV (per event, per strategy).
- Publish realized by strategy and by event type.
- Remove low-performing strategies from the bet surface (projection-only forever after failing pre-registration).
