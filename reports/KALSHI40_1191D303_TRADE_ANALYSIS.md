# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 capture pack (1191d303)

_Run `20261229T030119Z-d2e1384d12` · generated 2026-12-29T03:18:21.795716Z · session `arena/1191d303-savehumanity`._

## Safety and provenance

- Public GET only: Kalshi **DEMO read** markets plus ESPN scoreboards and NWS forecasts. No credentials, account balance, order, or real-money path is used.
- Raw payloads and normalized rows are content-hashed in `data/kalshi40_1191d303/`; source URLs and retrieval timestamps are in each manifest.
- ESPN is **Tier B**, never an official-final/provenance-gate substitute. Zero/one-sided books have no invented mid.
- The game-margin Monte Carlo below is exploratory and non-emitting; it is not a registered strategy or an ROI result.

## Capture inventory

- Markets: **199997**; indexed events: **49383**; ESPN events: **67**; NWS periods: **70**.
- Source errors: **0** (see manifest; failed feeds remain visible).
- Kalshi pagination complete: **false**; if false, this is a bounded snapshot (page cap, cursor loop, or source error), not the full market universe.

| Category group | Markets | Usable quotes | Settled | Mean YES mid | Mean spread |
|---|---:|---:|---:|---:|---:|
| Baseball | 171 | 0 | 0 | — | — |
| Commodities | 2310 | 238 | 629 | 0.50072 | 0.91201 |
| Companies | 9 | 0 | 0 | — | — |
| Cricket | 106 | 0 | 10 | — | — |
| Crypto | 62655 | 78 | 54533 | 0.50282 | 0.01949 |
| Culture | 1343 | 3 | 0 | 0.48 | 0.84667 |
| Economics | 11253 | 30 | 9712 | 0.47683 | 0.907 |
| Esports | 3873 | 4 | 3557 | 0.5 | 0.05 |
| Finance | 3369 | 234 | 0 | 0.52049 | 0.45808 |
| Intl Basketball | 1356 | 0 | 1133 | — | — |
| Intl Hockey | 90 | 0 | 0 | — | — |
| Mentions | 44 | 4 | 9 | 0.52375 | 0.3775 |
| Multivariate (MVE) | 37305 | 0 | 2482 | — | — |
| NBA | 20644 | 805 | 10855 | 0.36478 | 0.03699 |
| NCAA Football | 3262 | 23 | 198 | 0.48826 | 0.65739 |
| NCAA Men's Basketball | 2884 | 25 | 501 | 0.538 | 0.0128 |
| NCAA Women's Basketball | 1504 | 2 | 435 | 0.42 | 0.06 |
| NFL | 16607 | 1278 | 10036 | 0.34171 | 0.0707 |
| NHL | 3703 | 56 | 1858 | 0.12304 | 0.06036 |
| Other | 19523 | 81 | 2280 | 0.40788 | 0.34283 |
| Perps/Futures | 53 | 1 | 52 | 0.625 | 0.09 |
| Politics | 772 | 11 | 9 | 0.33959 | 0.45555 |
| Politics/Elections | 418 | 0 | 0 | — | — |
| Soccer | 3579 | 37 | 531 | 0.37514 | 0.18703 |
| Tech/Science | 121 | 3 | 0 | 0.52667 | 0.68 |
| Tennis | 246 | 8 | 92 | 0.49938 | 0.02625 |
| Weather | 2797 | 192 | 1088 | 0.4375 | 0.27203 |

## ESPN event states

Status counts: `{"final": 14, "in_progress": 4, "scheduled": 49}`.

| League | Date | Status | Matchup | Venue | Source |
|---|---|---|---|---|---|
| NBA | 2026-12-28 | final | New Orleans Pelicans @ Toronto Raptors | Scotiabank Arena | Tier B |
| NBA | 2026-12-28 | in_progress | Cleveland Cavaliers @ Boston Celtics | TD Garden | Tier B |
| NBA | 2026-12-28 | in_progress | Golden State Warriors @ Phoenix Suns | Mortgage Matchup Center | Tier B |
| NBA | 2026-12-28 | scheduled | Minnesota Timberwolves @ Denver Nuggets | Ball Arena | Tier B |
| NBA | 2026-12-29 | scheduled | Chicago Bulls @ Atlanta Hawks | State Farm Arena | Tier B |
| NBA | 2026-12-29 | scheduled | Orlando Magic @ Charlotte Hornets | Spectrum Center | Tier B |
| NBA | 2026-12-29 | scheduled | LA Clippers @ Indiana Pacers | Gainbridge Fieldhouse | Tier B |
| NBA | 2026-12-29 | scheduled | Miami Heat @ Dallas Mavericks | American Airlines Center | Tier B |
| NBA | 2026-12-29 | scheduled | San Antonio Spurs @ Memphis Grizzlies | FedExForum | Tier B |
| NBA | 2026-12-29 | scheduled | Milwaukee Bucks @ Oklahoma City Thunder | Paycom Center | Tier B |
| NBA | 2026-12-29 | scheduled | Brooklyn Nets @ Portland Trail Blazers | Moda Center | Tier B |
| NBA | 2026-12-29 | scheduled | Philadelphia 76ers @ Sacramento Kings | Golden 1 Center | Tier B |
| NBA | 2026-12-29 | scheduled | Houston Rockets @ Los Angeles Lakers | crypto.com Arena | Tier B |
| NBA | 2026-12-30 | scheduled | New Orleans Pelicans @ Detroit Pistons | Little Caesars Arena | Tier B |
| NBA | 2026-12-30 | scheduled | Washington Wizards @ Toronto Raptors | Scotiabank Arena | Tier B |
| NBA | 2026-12-30 | scheduled | Boston Celtics @ Chicago Bulls | United Center | Tier B |
| NBA | 2026-12-30 | scheduled | Philadelphia 76ers @ Phoenix Suns | Mortgage Matchup Center | Tier B |
| NBA | 2026-12-30 | scheduled | New York Knicks @ Utah Jazz | Delta Center | Tier B |
| NBA | 2026-12-30 | scheduled | Houston Rockets @ Golden State Warriors | Chase Center | Tier B |
| NCAAF | 2026-12-30 | scheduled | Miami Hurricanes @ Utah Utes | State Farm Stadium | Tier B |
| NCAAF | 2026-12-28 | final | Army Black Knights @ Virginia Tech Hokies | Navy-Marine Corps Memorial Stadium | Tier B |
| NCAAF | 2026-12-29 | scheduled | East Carolina Pirates @ South Carolina Gamecocks | Protective Stadium | Tier B |
| NCAAF | 2026-12-29 | scheduled | Oklahoma State Cowboys @ Clemson Tigers | Camping World Stadium | Tier B |
| NCAAF | 2026-12-29 | scheduled | Houston Cougars @ Oregon Ducks | Alamodome | Tier B |
| NCAAF | 2026-12-30 | scheduled | Louisville Cardinals @ Auburn Tigers | EverBank Stadium | Tier B |
| NCAAF | 2026-12-30 | scheduled | Penn State Nittany Lions @ Kentucky Wildcats | Nissan Stadium | Tier B |
| NCAAF | 2026-12-28 | final | Duke Blue Devils @ Arizona Wildcats | Snapdragon Stadium | Tier B |
| NCAAMB | 2026-12-29 | scheduled | Long Island University Sharks @ Florida Gators | Tower Hill Arena | Tier B |
| NCAAMB | 2026-12-29 | scheduled | Norfolk State Spartans @ Tennessee Volunteers | Food City Center | Tier B |
| NCAAMB | 2026-12-29 | scheduled | East Texas A&M Lions @ Texas Longhorns | Moody Center | Tier B |
| NCAAMB | 2026-12-28 | in_progress | Incarnate Word Cardinals @ Arizona Wildcats | McKale Center at ALKEME Arena | Tier B |
| NCAAMB | 2026-12-29 | scheduled | LSU New Orleans Privateers @ Kansas Jayhawks | Allen Fieldhouse | Tier B |
| NCAAMB | 2026-12-28 | final | Gardner-Webb Runnin' Bulldogs @ Kentucky Wildcats | Rupp Arena | Tier B |
| NCAAMB | 2026-12-29 | scheduled | Seattle U Redhawks @ Illinois Fighting Illini | State Farm Center | Tier B |
| NCAAMB | 2026-12-29 | scheduled | Pacific Tigers @ Utah State Aggies | Dee Glen Smith Spectrum | Tier B |
| NCAAMB | 2026-12-29 | scheduled | NC State Wolfpack @ Miami Hurricanes | Watsco Center | Tier B |
| NCAAMB | 2026-12-29 | scheduled | Virginia Cavaliers @ Clemson Tigers | Littlejohn Coliseum | Tier B |
| NCAAMB | 2026-12-30 | scheduled | Duke Blue Devils @ Georgia Tech Yellow Jackets | McCamish Pavilion | Tier B |
| NCAAMB | 2026-12-30 | scheduled | St. John's Red Storm @ Providence Friars | Amica Mutual Pavilion | Tier B |
| NCAAMB | 2026-12-29 | scheduled | Prairie View A&M Panthers @ Texas A&M Aggies | Reed Arena | Tier B |
| … | … | … | 27 additional events in JSONL | … | … |

## Exploratory game-margin Monte Carlo (not a strategy)

**1** exact matches; **0** eligible for trading. Mean |model−market|: `0.05425`; mean |MC−analytic|: `0.004143`.

Exploratory Tier-B baseline only; not a validated strategy, full-game player model, or ROI estimate.

| Event | ESPN avg home/away | Margin SD assumption | Simulated home win | Market complement avg | MC stderr |
|---|---:|---:|---:|---:|---:|
| PHI @ PHX (2026-12-30) | 111.9/111.0 | 12.0 | 0.5258 | 0.5800 | 0.0079 |

Skip reasons: `{"ambiguous_market_match": 29, "event_not_scheduled": 18, "missing_scoring_average": 6, "no_unique_exact_market_match": 10, "unusable_market_quote": 3}`.

## Suggestions & improvements / rejected opportunities

- Preserve every failed source response and every unmatched event; do not silently fill missing quotes or team codes.
- Next validation increment: join verified Kalshi settlements to these frozen snapshots, then run out-of-sample gate-count and fee-adjusted ROI tests. No threshold is changed here.
- Independent news/culture/political event verification remains a flagged limitation; market titles alone are not news evidence.

## Flagged for review

- Legacy `MARGIN_SD` values and independent-normal margins are assumptions, not fitted parameters.
- Exact team-code matching intentionally skips aliases and UTC/local-date mismatches rather than guessing.
- Public capture is not an authenticated demo-account reconciliation; canonical order/fill reconciliation remains separate.

_Machine-readable payload: `data/kalshi40_1191d303/analysis.json`._
