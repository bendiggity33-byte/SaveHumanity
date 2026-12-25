# Official Sources & Verification Status

**Session:** arena-c3c1f71f-savehumanity. Every model input maps to a source
below with a recorded `SourceRecord` at run time. "Verified" means the fetch
succeeded AND the payload parsed (live runs happen inside GitHub Actions —
the sandbox has no egress to these hosts; see limitations LIM-SPORTS-EGRESS).

## Primary inputs

| Source | Trust tier | Feeds | Verification status |
|---|---|---|---|
| `https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates=YYYYMMDD` | secondary-provider | schedules, scores, quarter scores for NBA/NFL/NCAAF/NCAAM/NCAAW | code + fixture-parsing tests pass; live fetch runs in data-refresh workflow; league-official verification cross-linked below |
| `https://stats.nba.com/stats/leaguedashteamstats` | official-league | NBA team off/def ratings, pace | same: verified parse path; datacenter IP blocks are common — status recorded per fetch, failure logged, fixture fallback labeled |
| `https://api.weather.gov/points/{lat},{lon}` → gridpoint forecast | official-weather (NWS) | weather fair values for Kalshi high/low markets | same |
| `https://api.weather.gov/stations/{id}/observations` | official-weather (NWS) | observed highs for forecast verification | collector present; station ids refreshed by data-refresh workflow |
| `https://site.api.espn.com/apis/site/v2/sports/{path}/injuries` | secondary-provider | injury statuses | official league injury reports (NFL game-day PDFs, NBA PR notes) are the manual-verification cross-check; PDFs stored with timestamps when downloadable |
| `https://external-api.demo.kalshi.co/trade-api/v2` (+ `demo-api.kalshi.co` fallback) | exchange | market catalog, order books, demo execution, settlements | Ed25519 signing scheme verified against first-party code: [Kalshi/kalshi-starter-code-python](https://github.com/Kalshi/kalshi-starter-code-python/blob/main/clients.py) and [ryanfrigo/kalshi-ai-trading-bot](https://github.com/ryanfrigo/kalshi-ai-trading-bot/blob/main/kalshi_toolbox/clients/kalshi_client.py); live reachability only inside Actions (LIM-EGRESS-KALSHI) |
| `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` | exchange | low-latency ticker/orderbook stream | protocol shape verified from official starter code; live exercise flagged FLAG-WS-AUTH |

## League-official cross-checks (for manual review)

- NBA: <https://www.nba.com/stats> (official) — the stats API above is the
  programmatic face of it.
- NFL: <https://www.nfl.com/standings> and official game-day injury report
  PDFs (published per week on nfl.com team pages).
- NCAA: <https://www.ncaa.com/scoreboard> (no stable public JSON; ESPN
  scoreboard mirrors the official results and is labeled secondary).
- Weather settlement: NWS climate observations
  <https://www.weather.gov/climate/> — Kalshi weather markets settle on
  specific ASOS stations; the station-to-market mapping is refreshed by the
  data-refresh workflow.

## Integrity rules

1. Nothing is marked *verified* unless the fetch succeeded and the parse
   produced the expected fields — the `SourceRecord.status` says which.
2. Fixture-backed sandbox runs always carry `status=fixture` and
   `environment=mock-sandbox`; they are never presented as live data.
3. When a live source fails, the failure is logged (audit failures log) and
   the pipeline continues with clearly-labeled fallbacks — it never invents
   live numbers.
