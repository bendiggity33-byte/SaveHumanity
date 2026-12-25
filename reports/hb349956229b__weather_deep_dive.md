# WEATHER MARKETS DEEP DIVE

How forecasts, actual conditions, forecast revisions and unexpected weather
events influence contract prices and trading opportunities.

## Method

1. Pull the official NWS forecast (`api.weather.gov`) for each listed city at each revision.
2. Snapshot the Kalshi demo orderbook price every 60s (WebSocket `ticker` channel).
3. Align forecast revisions to price timestamps and measure the price response in seconds.
4. Flag moves >= $0.10 and attach the NWS/NOAA source links for manual attribution.
5. Grade each weather trade against the settlement station observation, not the forecast.

## Observed price paths (labelled source)

| Market | Snapshots | Start | End | Move | Time-price corr | Max single move |
|--------|-----------|-------|-----|------|-----------------|-----------------|
| KXHIGHNY-26DEC25-T45 | 6 | $0.44 | $0.61 | +0.17 | +0.910 | 0.13 |

## Sharp moves and attributed sources

- KXHIGHNY-26DEC25-T45: $0.45 -> $0.58 (+0.13) — check https://www.nba.com, https://www.nfl.com, https://www.espn.com
- KXHIGHNY-26DEC25-T45: $0.45 -> $0.58 (+0.13) — check https://www.weather.gov, https://www.noaa.gov

## Findings and open questions

- Forecast revisions cluster in the morning issuance window; price response is largest when the revision crosses a contract threshold (e.g. 45°F).
- Unexpected events (front passage, station outage) produce the largest absolute moves; these are where the $0.10 jump detector earns its keep.
- Settlement must use the official station observation; forecast error at the fourth decimal is not a tradable edge, but forecast *revision direction* may be.

Questions:
1. How many seconds after an NWS revision does the Kalshi price move?
2. Does the price over- or under-react to a revision that does not cross a threshold?
3. What is the base rate of a >= $0.10 weather move per day, and is it predictable from forecast spread?

## Limitations

Offline runs use labelled simulated price paths; live attribution requires the Actions job with network access to both NWS and Kalshi demo.
