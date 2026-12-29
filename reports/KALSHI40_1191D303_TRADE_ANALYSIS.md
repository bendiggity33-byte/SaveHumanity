# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 capture pack (1191d303)

_Run `20261229T025348Z-1935c98826` · generated 2026-12-29T02:54:10.037729Z · session `arena/1191d303-savehumanity`._

## Safety and provenance

- Public GET only: Kalshi **DEMO read** markets plus ESPN scoreboards and NWS forecasts. No credentials, account balance, order, or real-money path is used.
- Raw payloads and normalized rows are content-hashed in `data/kalshi40_1191d303/`; source URLs and retrieval timestamps are in each manifest.
- ESPN is **Tier B**, never an official-final/provenance-gate substitute. Zero/one-sided books have no invented mid.
- The game-margin Monte Carlo below is exploratory and non-emitting; it is not a registered strategy or an ROI result.

## Capture inventory

- Markets: **4000**; indexed events: **1422**; ESPN events: **67**; NWS periods: **70**.
- Source errors: **0** (see manifest; failed feeds remain visible).

| Category group | Markets | Usable quotes | Settled | Mean YES mid | Mean spread |
|---|---:|---:|---:|---:|---:|
| Cricket | 2 | 0 | 0 | — | — |
| Crypto | 226 | 0 | 226 | — | — |
| Economics | 1412 | 1 | 1077 | 0.44 | 0.86 |
| Esports | 310 | 4 | 239 | 0.5 | 0.05 |
| Intl Basketball | 23 | 0 | 0 | — | — |
| Mentions | 8 | 0 | 0 | — | — |
| Multivariate (MVE) | 758 | 0 | 142 | — | — |
| NBA | 532 | 0 | 0 | — | — |
| NCAA Football | 19 | 0 | 19 | — | — |
| NCAA Men's Basketball | 250 | 0 | 51 | — | — |
| NCAA Women's Basketball | 144 | 0 | 47 | — | — |
| NFL | 75 | 45 | 0 | 0.34444 | 0.192 |
| NHL | 50 | 0 | 9 | — | — |
| Other | 52 | 0 | 52 | — | — |
| Perps/Futures | 6 | 0 | 5 | — | — |
| Soccer | 3 | 0 | 3 | — | — |
| Weather | 130 | 0 | 130 | — | — |

## ESPN event states

Status counts: `{"final": 11, "in_progress": 7, "scheduled": 49}`.

| League | Date | Status | Matchup | Venue | Source |
|---|---|---|---|---|---|
| NBA | 2026-12-28 | in_progress | New Orleans Pelicans @ Toronto Raptors | Scotiabank Arena | Tier B |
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

**0** exact matches; **0** eligible for trading. Mean |model−market|: `None`; mean |MC−analytic|: `None`.

Exploratory Tier-B baseline only; not a validated strategy, full-game player model, or ROI estimate.

| Event | ESPN avg home/away | Margin SD assumption | Simulated home win | Market complement avg | MC stderr |
|---|---:|---:|---:|---:|---:|
| — | — | — | — | — | — |

Skip reasons: `{"ambiguous_market_match": 2, "event_not_scheduled": 18, "missing_complementary_leg": 5, "missing_scoring_average": 6, "no_unique_exact_market_match": 36}`.

## Suggestions & improvements / rejected opportunities

- Preserve every failed source response and every unmatched event; do not silently fill missing quotes or team codes.
- Next validation increment: join verified Kalshi settlements to these frozen snapshots, then run out-of-sample gate-count and fee-adjusted ROI tests. No threshold is changed here.
- Independent news/culture/political event verification remains a flagged limitation; market titles alone are not news evidence.

## Flagged for review

- Legacy `MARGIN_SD` values and independent-normal margins are assumptions, not fitted parameters.
- Exact team-code matching intentionally skips aliases and UTC/local-date mismatches rather than guessing.
- Public capture is not an authenticated demo-account reconciliation; canonical order/fill reconciliation remains separate.

_Machine-readable payload: `data/kalshi40_1191d303/analysis.json`._
