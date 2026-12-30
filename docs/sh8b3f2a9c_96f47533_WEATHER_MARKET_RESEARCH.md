# WEATHER MARKET RESEARCH

- NWS probe this run: ok=True at 2026-12-30T06:52:35.437011+00:00 (None)
- Forecast snapshots added this run: 8 · observations added: 8 (files: data/sh8b3f2a9c_ef410d93_weather_forecasts.jsonl, data/sh8b3f2a9c_510c1949_weather_observations.jsonl)
- Forecast revisions detected (temp ≥2F / wind ≥10mph / precip ≥20pp between consecutive snapshots): 7
- Denver period 2026-12-27T06:00:00-07:00: changes temp +3F (detected 2026-12-27T06:39:44.076885+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- Chicago period 2026-12-28T06:00:00-06:00: changes temp -3F (detected 2026-12-28T07:04:51.100142+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- Houston period 2026-12-28T06:00:00-06:00: changes temp -2F (detected 2026-12-28T07:04:54.471148+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- New York period 2026-12-29T06:00:00-05:00: changes temp -2F (detected 2026-12-29T07:06:05.292809+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- Denver period 2026-12-29T06:00:00-07:00: changes temp +3F (detected 2026-12-29T07:06:06.914860+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- Miami period 2026-12-29T06:00:00-05:00: changes temp -5F (detected 2026-12-29T07:06:07.612385+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- Miami period 2026-12-30T06:00:00-05:00: changes precip +37pp (detected 2026-12-30T06:52:38.032880+00:00); weather-ticker ±1h alignment: no ≥$0.10 range
- Method: forecast snapshots are stored with retrieval timestamps; revisions are diffed by period startTime; revision detection times are aligned to Kalshi weather-ticker price rows (±1h window, ≥$0.10 range flagged) to test whether prices respond to REVISIONS more than to forecast LEVELS (hypothesis H1-W / question Q6). Alignment is exploratory co-movement screening — city↔ticker mapping is manual and causation is not claimed.
- Actuals: station observations (temp/dewpoint/wind/METAR) stored per cycle; settlement-station actual vs forecast at decision time is logged for every weather candidate when the strategy trades.
- Session-verified example (2026-12-25, fetch tool): KNYC Central Park obs 20:51Z temp 2.8C, wind 280deg/16.56kmh — endpoint + parser verified live.
- Unexpected weather (warnings/watch issuance) flagged as regime breaks in time-price series.
- Pre-registered strategy: weather_forecast_revision (registry/). No weather bet without G01–G10 reasoning record.
