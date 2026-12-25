# WEATHER MARKET RESEARCH

- NWS probe this run: ok=False at 2026-12-25T21:11:21.240635+00:00 (URLError: <urlopen error TLS/SSL connection has been closed (EOF) (_ssl.c:992)>)
- Method: for each Kalshi weather market, log (a) forecast at decision time, (b) forecast revisions with issuance ts, (c) actual settlement-station observation, (d) candlestick price at each ts. Test: |price change| around revision ts vs around forecast-level thresholds.
- Unexpected weather (warnings/watch issuance) flagged as regime breaks in time-price series.
- Pre-registered strategy: weather_forecast_revision (registry/). No weather bet without G01–G10 reasoning record.
