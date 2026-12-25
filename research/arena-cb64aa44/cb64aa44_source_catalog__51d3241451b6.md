# SaveHumanity official-source catalog — arena-cb64aa44

**Session:** `arena-cb64aa44-savehumanity`  
**Branch:** `arena/cb64aa44-savehumanity`  
**Research date:** 2026-12-25 UTC  
**Scope:** research and provenance only; no orders, account reads, or real-money endpoints.

## Verification legend

- **FETCHED_OFFICIAL:** the publisher's page or documentation was retrieved and its relevant content inspected on the research date. This verifies the URL and the documented capability, not that every dynamic row is final or that this account has API permission.
- **FETCH_FAILED:** a retrieval attempt failed. The source is flagged, not silently treated as verified.
- **NOT_COLLECTED:** no market, game, player, or account dataset was collected in this research scope.

“Official” below means published by the league, NCAA, government agency, Kalshi, or GitHub. It does not mean that a second independent source has confirmed a value. Dynamic pages must be re-read at collection time and stored with retrieval time and provenance.

## Source registry

| ID | Domain | Source | Status | Use and limitation |
|---|---|---|---|---|
| KALSHI-ENV | Kalshi demo API | [API Environments and Endpoints](https://docs.kalshi.com/getting_started/api_environments) | FETCHED_OFFICIAL | Documents separate demo read and trading REST hosts and demo WebSocket hosts. Current docs recommend `https://external-api-read.demo.kalshi.co/trade-api/v2` for GET, `https://external-api.demo.kalshi.co/trade-api/v2` for writes, and `wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2` for WebSocket. Shared demo hosts remain documented for compatibility. No connection was tested. |
| KALSHI-AUTH | Kalshi authentication | [API Keys](https://docs.kalshi.com/getting_started/api_keys) and [Authenticated Requests](https://docs.kalshi.com/getting_started/quick_start_authenticated_requests) | FETCHED_OFFICIAL | Ed25519 signs `timestamp + HTTP_METHOD + full_path` directly; RSA uses RSA-PSS-SHA256. Sign the path without query parameters, use milliseconds, and observe the documented 30-second timestamp tolerance. Detect the parsed key type rather than inferring it from a PKCS#8 PEM header. Never log the private key. |
| KALSHI-WS | Kalshi WebSocket | [Quick Start: WebSockets](https://docs.kalshi.com/getting_started/quick_start_websockets) | FETCHED_OFFICIAL | Handshake signs `timestamp + GET + /trade-api/ws/v2`. Public market channels still use an authenticated session. Subscriptions do not survive reconnects and must be restored. No WebSocket connection was attempted. |
| KALSHI-RATE | Kalshi rate limits | [Rate Limits and Tiers](https://docs.kalshi.com/getting_started/rate_limits) | FETCHED_OFFICIAL | Authenticated requests use token budgets; `429` responses require backoff. Balance has a separate bucket and should be event-driven rather than polled aggressively. Actual tier limits were not queried. |
| KALSHI-ORDER | Kalshi order lifecycle | [Create Order V2](https://docs.kalshi.com/api-reference/orders/create-order-v2) and [Order Quick Start](https://docs.kalshi.com/getting_started/quick_start_create_order) | FETCHED_OFFICIAL | Current docs use `POST /trade-api/v2/portfolio/events/orders`; the legacy write endpoints are documented as removed. `client_order_id` supports deduplication but is not a universal exactly-once guarantee after fills/cancellations. A `201` means accepted, not filled; inspect `remaining_count`. This document does not authorize or place an order. |
| NBA-FAQ | NBA statistics | [NBA.com/Stats FAQ](https://www.nba.com/stats/help/faq) | FETCHED_OFFICIAL | Documents real-time base statistics and advanced statistics updating 10–15 minutes after a game. It also says stats are not available for download for academic or personal use. Automated bulk collection therefore needs a terms/permission review; do not assume an undocumented endpoint is authorized. |
| NBA-TEAM-TRAD | NBA statistics | [Team Traditional Stats](https://www.nba.com/stats/teams/traditional) | FETCHED_OFFICIAL | Official traditional team table was reachable. It is dynamic and was not converted into a verified historical dataset. Re-read season, season type, per-mode, and retrieval timestamp before modeling. |
| NBA-TEAM-OPP | NBA statistics | [Team Opponent Stats](https://www.nba.com/stats/teams/opponent) | FETCHED_OFFICIAL | Official opponent table was reachable and is a required separate input alongside traditional and advanced team stats. No opponent/advanced alignment or missing-value test was performed. |
| NBA-TEAM-ADV | NBA statistics | [Team Advanced Stats](https://www.nba.com/stats/teams/advanced) | FETCHED_OFFICIAL | Official advanced team table was reachable. Advanced stats may lag base stats; freshness gates must use each feed's own timestamp. |
| NBA-PLAYERS | NBA statistics | [Player Traditional Stats](https://www.nba.com/stats/players/traditional) | FETCHED_OFFICIAL | Official player table was reachable. It is not a player-game-log dataset by itself. Career and current-season inputs require separately verified game logs and identifier joins. |
| NFL-STATS | NFL statistics | [NFL Player Stats](https://www.nfl.com/stats/) | FETCHED_OFFICIAL | Official player-stat categories and season pages were reachable. The page is dynamic; no career game-log join or final-result verification was performed. |
| NFL-SCHEDULE | NFL schedule/results | [NFL Schedules](https://www.nfl.com/schedules/) | FETCHED_OFFICIAL | Official schedule page was reachable and contained both FINAL and Live entries at retrieval. A schedule status must be re-read and a final score verified before settlement; a page view is not a settlement gate. |
| NFL-NGS | NFL tracking | [NFL Next Gen Stats overview](https://operations.nfl.com/gameday/technology/nfl-next-gen-stats) | FETCHED_OFFICIAL | Documents tracking at 10 samples per second and more than 200 derived data points per play. It does not establish that raw tracking data is freely downloadable; use only officially available aggregates unless access is confirmed. |
| NFL-INJ | NFL injuries | [NFL Injury Report](https://www.nfl.com/injuries/) | FETCHED_OFFICIAL | Official report page displayed report dates/times and practice/game statuses. Store the raw report, retrieval timestamp, source URL, and a hash; diff consecutive reports to detect status changes. This research did not archive every PDF or verify a PDF feed. |
| NCAA-FB | NCAA football | [NCAA FBS current team stats, category example](https://www.ncaa.com/stats/football/fbs/current/team/24) | FETCHED_OFFICIAL | Category-specific official page was reachable with a last-updated label. The category ID and pagination matter. The base `/current/team` URL failed in this research pass, so use discovered category URLs rather than assuming one endpoint. |
| NCAA-MBB | NCAA men's basketball | [NCAA Division I men's basketball stats](https://www.ncaa.com/stats/basketball-men/d1) | FETCHED_OFFICIAL | Official current team and individual tables were reachable with last-updated labels. No complete slate, game logs, or career history was collected. |
| NCAA-WBB | NCAA women's basketball | [NCAA Division I women's basketball stats](https://www.ncaa.com/stats/basketball-women/d1) | FETCHED_OFFICIAL | Official current team and individual tables were reachable with last-updated labels. No complete slate, game logs, or career history was collected. |
| NCAA-STATS | NCAA statistics archive | [NCAA Statistics](https://stats.ncaa.org/) and [team example](https://stats.ncaa.org/teams/588969) | FETCH_FAILED | Both retrieval attempts returned HTTP 500. Flag for manual review; do not use these URLs as a verified live feed until a working official route is confirmed. |
| NWS-API | Weather forecasts, alerts, observations | [NWS API documentation](https://www.weather.gov/documentation/services-web-api) and [API root](https://api.weather.gov/) | FETCHED_OFFICIAL | NWS documents forecasts, alerts, observations, JSON/GeoJSON formats, a required identifying User-Agent, and rate limits. Forecast issue time, retrieval time, observation time, and location must be stored separately. Historical weather needs a separate official dataset. |
| NOAA | NOAA weather/climate portal | [NOAA home](https://www.noaa.gov/) | FETCHED_OFFICIAL | Confirms an official NOAA portal, not a single universal historical-weather API. Select the appropriate NWS/NOAA dataset for each weather market and record its exact source. |
| GH-SECRETS | GitHub Actions secrets | [Using secrets in GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions) | FETCHED_OFFICIAL | Documents repository/environment/organization secrets and fork behavior. Secrets must remain in GitHub Settings or a secret manager, never in source, reports, or shared links. The current token received HTTP 403 when listing repository secret metadata; no secret value was read. |
| GH-PROJECTS | GitHub Projects | [About Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects) | FETCHED_OFFICIAL | Projects can track issues/PRs and be managed through GraphQL. A GraphQL read for the authenticated user returned zero projects. The installed gh 2.23 CLI has no `project` command; Issues are not represented here as a verified Projects board. |
| REPO | Project repository | [SaveHumanity repository](https://github.com/bendiggity33-byte/SaveHumanity) | FETCHED_OFFICIAL | GitHub API verified a public repository with admin permission for the authenticated user. The local branch remains based on the supplied initial commit; no remote branch or deployment was published by this research scope. |

## Requested Kalshi category coverage

The API documentation covers Predictions and Margin environments, but this pass did **not** retrieve a market catalog. Therefore the following requested categories remain **NOT_COLLECTED**, not confirmed opportunities: weather, culture, crypto, elections, politics, tech and science, mentions, economics, commodities, finance, companies, perps, and invest. A future read-only collector must retrieve `/markets` (and the relevant Margin/perps endpoints where applicable), preserve ticker/event/category metadata, and record the actual response and timestamp before making any claim about availability or pricing.

## Collection rules derived from these sources

1. Store source ID, exact URL, retrieval UTC timestamp, source timestamp, HTTP status, content hash, and parser version for every snapshot.
2. Keep raw responses immutable; write normalized rows separately and retain parse errors.
3. Never settle from a schedule page alone. Require an official final score/result and a visible settlement stamp.
4. Do not publish a live or in-progress game as a final result.
5. Treat forecast revisions and injury-report revisions as separate observations; do not overwrite history.
6. Keep demo credentials in GitHub Actions secrets or an approved secret manager. This research did not access or print any credential.
7. A retrieved documentation page is not evidence that a strategy is profitable, a market exists, or a demo account is authenticated.
