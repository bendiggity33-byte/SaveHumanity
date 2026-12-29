# TRADE ANALYSIS & STRATEGY RESEARCH — Kalshi 4.0 capture pack (1191d303)

_Run `20261229T032618Z-5c09bfe089` · generated 2026-12-29T03:27:59.882372Z · session `arena/1191d303-savehumanity`._

## Safety and provenance

- Public GET only: Kalshi **DEMO read** markets plus ESPN scoreboards and NWS forecasts. No credentials, account balance, order, or real-money path is used.
- Raw payloads and normalized rows are content-hashed in `data/kalshi40_1191d303/`; source URLs and retrieval timestamps are in each manifest.
- ESPN is **Tier B**, never an official-final/provenance-gate substitute. Zero/one-sided books have no invented mid.
- The game-margin Monte Carlo below is exploratory and non-emitting; it is not a registered strategy or an ROI result.

## Capture inventory

- Markets: **20000**; indexed events: **5150**; ESPN events: **67**; NWS periods: **70**.
- Source errors: **0** (see manifest; failed feeds remain visible).
- Kalshi pagination complete: **false**; if false, this is a bounded snapshot (page cap, cursor loop, or source error), not the full market universe.

| Category group | Markets | Usable quotes | Settled | Mean YES mid | Mean spread |
|---|---:|---:|---:|---:|---:|
| Commodities | 45 | 7 | 0 | 0.5 | 0.9 |
| Cricket | 22 | 0 | 0 | — | — |
| Crypto | 773 | 0 | 773 | — | — |
| Culture | 6 | 0 | 0 | — | — |
| Economics | 5933 | 3 | 5438 | 0.45833 | 0.89667 |
| Esports | 1281 | 4 | 1052 | 0.5 | 0.05 |
| Intl Basketball | 203 | 0 | 162 | — | — |
| Intl Hockey | 22 | 0 | 0 | — | — |
| Mentions | 8 | 0 | 0 | — | — |
| Multivariate (MVE) | 2355 | 0 | 533 | — | — |
| NBA | 2375 | 525 | 7 | 0.36736 | 0.0236 |
| NCAA Football | 211 | 0 | 30 | — | — |
| NCAA Men's Basketball | 906 | 1 | 99 | 0.035 | 0.03 |
| NCAA Women's Basketball | 579 | 0 | 94 | — | — |
| NFL | 2578 | 120 | 0 | 0.28407 | 0.10569 |
| NHL | 1042 | 2 | 826 | 0.035 | 0.01 |
| Other | 760 | 6 | 292 | 0.5 | 0.73333 |
| Perps/Futures | 19 | 0 | 18 | — | — |
| Politics | 50 | 0 | 0 | — | — |
| Politics/Elections | 19 | 0 | 0 | — | — |
| Soccer | 150 | 0 | 27 | — | — |
| Tennis | 8 | 0 | 0 | — | — |
| Weather | 655 | 0 | 649 | — | — |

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

**0** exact matches; **0** eligible for trading. Mean |model−market|: `None`; mean |MC−analytic|: `None`.

Exploratory Tier-B baseline only; not a validated strategy, full-game player model, or ROI estimate.

| Event | ESPN avg home/away | Margin SD assumption | Simulated home win | Market complement avg | MC stderr |
|---|---:|---:|---:|---:|---:|
| — | — | — | — | — | — |

Skip reasons: `{"ambiguous_market_match": 23, "event_not_scheduled": 18, "missing_complementary_leg": 1, "missing_scoring_average": 6, "no_unique_exact_market_match": 16, "unusable_market_quote": 3}`.

## Separate settled-outcome ROI replay

The read-only `savehumanity.roi_ranking__1191d303` increment joins finalized
Kalshi outcomes to stored signals without changing this capture report's public
GET scope. Its current result is **27 deduplicated settled legs / 14 NBA games,
-5.47% net ROI, PROVISIONAL**. Recorded demo exits remain separate. See
[ROI_RANKING__1191D303.md](ROI_RANKING__1191D303.md) for the reproducible
leaderboard, per-signal audit, fees, risk, same-game dependence (13/13 paired
opposite outcomes), and limitations.

## Suggestions & improvements / rejected opportunities

- Preserve every failed source response and every unmatched event; do not silently fill missing quotes or team codes.
- The first settlement join is complete; the next increment is additional-category and walk-forward/out-of-sample validation. No threshold is changed here, and positive small subgroups were not promoted.
- Independent news/culture/political event verification remains a flagged limitation; market titles alone are not news evidence.

## Flagged for review

- Legacy `MARGIN_SD` values and independent-normal margins are assumptions, not fitted parameters.
- Exact team-code matching intentionally skips aliases and UTC/local-date mismatches rather than guessing.
- Public capture is not an authenticated demo-account reconciliation; canonical order/fill reconciliation remains separate.

_Machine-readable payload: `data/kalshi40_1191d303/analysis.json`._
