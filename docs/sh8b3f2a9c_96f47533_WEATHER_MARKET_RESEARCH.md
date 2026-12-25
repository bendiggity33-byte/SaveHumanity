# WEATHER MARKET RESEARCH

- NWS probe this run: ok=False at 2026-12-25T22:50:56.042186+00:00 (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>)
- Forecast snapshots added this run: 8 · observations added: 8 (files: data/sh8b3f2a9c_ef410d93_weather_forecasts.jsonl, data/sh8b3f2a9c_510c1949_weather_observations.jsonl)
- Forecast revisions detected (temp ≥2F / wind ≥10mph / precip ≥20pp between consecutive snapshots): 0
_No forecast revisions detected yet (needs ≥2 snapshot cycles; daily Actions snapshots accumulate)._
- Method: forecast snapshots are stored with retrieval timestamps; revisions are diffed by period startTime; revision detection times are aligned to Kalshi weather-ticker price rows (±1h window, ≥$0.10 range flagged) to test whether prices respond to REVISIONS more than to forecast LEVELS (hypothesis H1-W / question Q6). Alignment is exploratory co-movement screening — city↔ticker mapping is manual and causation is not claimed.
- Actuals: station observations (temp/dewpoint/wind/METAR) stored per cycle; settlement-station actual vs forecast at decision time is logged for every weather candidate when the strategy trades.
- Session-verified example (2026-12-25, fetch tool): KNYC Central Park obs 20:51Z temp 2.8C, wind 280deg/16.56kmh — endpoint + parser verified live.
- Unexpected weather (warnings/watch issuance) flagged as regime breaks in time-price series.
- Pre-registered strategy: weather_forecast_revision (registry/). No weather bet without G01–G10 reasoning record.
