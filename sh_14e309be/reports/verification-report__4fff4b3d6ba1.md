# Verified Arena/Stadium Coordinates + ESPN Endpoint Registry

Session: arena-14e309be-savehumanity · claim issue #58 · generated 2026-12-25T23:05:31Z

Every row of the arena table below was verified against independent
public sources on **2026-12-25, live from this session** (not from
memory): ESPN site API (team→venue), Wikipedia (list pages, venue
pages, REST summaries), and OpenStreetMap/Nominatim (coordinates with
citable per-object URLs). Cross-source coordinate agreement was
measured where both sources expose coordinates.

## 1. Verification coverage

- NBA team rows: **30** (30 teams, 30 unique arenas)
- NFL team rows: **32** (32 teams; MetLife and SoFi shared → 30 unique NFL stadiums... total unique venues 60)
- Every row carries: OSM object URL (or Wikipedia page for flagged rows), city, state, coordinates, and the league list-page source.
- ESPN live anchors (team→venue identity): HOU-NBA (Toyota Center), PHX (Mortgage Matchup Center), CIN (Paycor), DET (Ford Field), HOU-NFL (Reliant Stadium).
- Coordinate cross-checks (Wikipedia REST vs OSM): 5 venues — max disagreement **90 m**.

No league publishes official venue coordinates; the table records the
strongest available public evidence chain per row. Known single-
source or stale-name rows are flagged below and in
research/limitations-manual-review.

## 2. Arena table (NBA)

| Abbr | Team | Venue | City | Lat | Lon | OSM object |
|---|---|---|---|---|---|---|
| ATL | Atlanta Hawks | State Farm Arena | Atlanta, GA | 33.757370 | -84.396385 | [way 25312494](https://www.openstreetmap.org/way/25312494) |
| BOS | Boston Celtics | TD Garden | Boston, MA | 42.366299 | -71.062162 | [way 25123637](https://www.openstreetmap.org/way/25123637) |
| BKN | Brooklyn Nets | Barclays Center | Brooklyn, NY | 40.682511 | -73.975252 | [relation 8610205](https://www.openstreetmap.org/relation/8610205) |
| CHA | Charlotte Hornets | Spectrum Center | Charlotte, NC | 35.225098 | -80.839154 | [way 773909122](https://www.openstreetmap.org/way/773909122) |
| CHI | Chicago Bulls | United Center | Chicago, IL | 41.880683 | -87.674185 | [way 205221993](https://www.openstreetmap.org/way/205221993) |
| CLE | Cleveland Cavaliers | Rocket Arena | Cleveland, OH | 41.496686 | -81.688575 | [way 25312465](https://www.openstreetmap.org/way/25312465) |
| DAL | Dallas Mavericks | American Airlines Center | Dallas, TX | 32.790489 | -96.810283 | [way 25312698](https://www.openstreetmap.org/way/25312698) |
| DEN | Denver Nuggets | Ball Arena | Denver, CO | 39.748684 | -105.007544 | [way 25312645](https://www.openstreetmap.org/way/25312645) |
| DET | Detroit Pistons | Little Caesars Arena | Detroit, MI | 42.340977 | -83.054954 | [way 526548805](https://www.openstreetmap.org/way/526548805) |
| GSW | Golden State Warriors | Chase Center | San Francisco, CA | 37.767900 | -122.387422 | [way 579646390](https://www.openstreetmap.org/way/579646390) |
| HOU | Houston Rockets | Toyota Center | Houston, TX | 29.750747 | -95.362231 | [way 25312761](https://www.openstreetmap.org/way/25312761) |
| IND | Indiana Pacers | Gainbridge Fieldhouse | Indianapolis, IN | 39.763933 | -86.155502 | [way 341313456](https://www.openstreetmap.org/way/341313456) |
| LAC | Los Angeles Clippers | Intuit Dome | Inglewood, CA | 33.944259 | -118.342172 | [way 435997602](https://www.openstreetmap.org/way/435997602) |
| LAL | Los Angeles Lakers | Crypto.com Arena | Los Angeles, CA | 34.042998 | -118.267135 | [way 428021739](https://www.openstreetmap.org/way/428021739) |
| MEM | Memphis Grizzlies | FedExForum | Memphis, TN | 35.138233 | -90.050769 | [way 25123704](https://www.openstreetmap.org/way/25123704) |
| MIA | Miami Heat | Kaseya Center | Miami, FL | 25.781360 | -80.187944 | [way 25312625](https://www.openstreetmap.org/way/25312625) |
| MIL | Milwaukee Bucks | Fiserv Forum | Milwaukee, WI | 43.045010 | -87.917487 | [relation 10689047](https://www.openstreetmap.org/relation/10689047) |
| MIN | Minnesota Timberwolves | Target Center | Minneapolis, MN | 44.979592 | -93.275983 | [way 23125943](https://www.openstreetmap.org/way/23125943) |
| NOP | New Orleans Pelicans | Smoothie King Center | New Orleans, LA | 29.949067 | -90.081963 | [way 328669125](https://www.openstreetmap.org/way/328669125) |
| NYK | New York Knicks | Madison Square Garden | New York, NY | 40.750513 | -73.993516 | [way 138141251](https://www.openstreetmap.org/way/138141251) |
| OKC | Oklahoma City Thunder | Paycom Center | Oklahoma City, OK | 35.463396 | -97.515081 | [way 25313306](https://www.openstreetmap.org/way/25313306) |
| ORL | Orlando Magic | Kia Center | Orlando, FL | 28.539287 | -81.383889 | [way 1382445382](https://www.openstreetmap.org/way/1382445382) |
| PHI | Philadelphia 76ers | Xfinity Mobile Arena | Philadelphia, PA | 39.901100 | -75.172016 | [way 25312366](https://www.openstreetmap.org/way/25312366) |
| PHX | Phoenix Suns | Mortgage Matchup Center | Phoenix, AZ | 33.446008 | -112.071239 | [way 1577282988](https://www.openstreetmap.org/way/1577282988) |
| POR | Portland Trail Blazers | Moda Center | Portland, OR | 45.531579 | -122.666834 | [way 24635906](https://www.openstreetmap.org/way/24635906) |
| SAC | Sacramento Kings | Golden 1 Center | Sacramento, CA | 38.580140 | -121.499501 | [way 313991370](https://www.openstreetmap.org/way/313991370) |
| SAS | San Antonio Spurs | Frost Bank Center | San Antonio, TX | 29.426921 | -98.437506 | [way 25313089](https://www.openstreetmap.org/way/25313089) |
| TOR | Toronto Raptors | Scotiabank Arena | Toronto, ON | 43.643434 | -79.379078 | [way 19882585](https://www.openstreetmap.org/way/19882585) |
| UTA | Utah Jazz | Delta Center | Salt Lake City, UT | 40.768327 | -111.901055 | [way 23335190](https://www.openstreetmap.org/way/23335190) |
| WAS | Washington Wizards | Capital One Arena | Washington, DC | 38.898188 | -77.020938 | [way 48041466](https://www.openstreetmap.org/way/48041466) |

## 3. Arena table (NFL)

| Abbr | Team | Venue | City | Lat | Lon | OSM object |
|---|---|---|---|---|---|---|
| ARI | Arizona Cardinals | State Farm Stadium | Glendale, AZ | 33.527039 | -112.261709 | [relation 21437660](https://www.openstreetmap.org/relation/21437660) |
| ATL | Atlanta Falcons | Mercedes-Benz Stadium | Atlanta, GA | 33.755412 | -84.400849 | [way 536744534](https://www.openstreetmap.org/way/536744534) |
| BAL | Baltimore Ravens | M&T Bank Stadium | Baltimore, MD | 39.277973 | -76.622665 | [way 1171329996](https://www.openstreetmap.org/way/1171329996) |
| BUF | Buffalo Bills | Highmark Stadium | Orchard Park, NY | 42.773036 | -78.791203 | [relation 21953135](https://www.openstreetmap.org/relation/21953135) |
| CAR | Carolina Panthers | Bank of America Stadium | Charlotte, NC | 35.225774 | -80.852828 | [way 180768146](https://www.openstreetmap.org/way/180768146) |
| CHI | Chicago Bears | Soldier Field | Chicago, IL | 41.862451 | -87.616715 | [way 24587933](https://www.openstreetmap.org/way/24587933) |
| CIN | Cincinnati Bengals | Paycor Stadium | Cincinnati, OH | 39.095464 | -84.516049 | [way 210540615](https://www.openstreetmap.org/way/210540615) |
| CLE | Cleveland Browns | Huntington Bank Field | Cleveland, OH | 41.506056 | -81.699712 | [way 41020147](https://www.openstreetmap.org/way/41020147) |
| DAL | Dallas Cowboys | AT&T Stadium | Arlington, TX | 32.747850 | -97.092834 | [way 47086748](https://www.openstreetmap.org/way/47086748) |
| DEN | Denver Broncos | Empower Field at Mile High | Denver, CO | 39.743952 | -105.019223 | [relation 4423254](https://www.openstreetmap.org/relation/4423254) |
| DET | Detroit Lions | Ford Field | Detroit, MI | 42.339957 | -83.045617 | [way 110555613](https://www.openstreetmap.org/way/110555613) |
| GB | Green Bay Packers | Lambeau Field | Green Bay, WI | 44.500971 | -88.061968 | [way 24772913](https://www.openstreetmap.org/way/24772913) |
| HOU | Houston Texans | Reliant Stadium | Houston, TX | 29.684858 | -95.410802 | [way 119422708](https://www.openstreetmap.org/way/119422708) |
| IND | Indianapolis Colts | Lucas Oil Stadium | Indianapolis, IN | 39.759062 | -86.163838 | [way 989245934](https://www.openstreetmap.org/way/989245934) |
| JAX | Jacksonville Jaguars | EverBank Stadium | Jacksonville, FL | 30.323981 | -81.637305 | [way 27258894](https://www.openstreetmap.org/way/27258894) |
| KC | Kansas City Chiefs | Arrowhead Stadium | Kansas City, MO | 39.048936 | -94.483999 | [way 65960012](https://www.openstreetmap.org/way/65960012) |
| LV | Las Vegas Raiders | Allegiant Stadium | Las Vegas, NV | 36.090736 | -115.183330 | [way 691478555](https://www.openstreetmap.org/way/691478555) |
| LAC | Los Angeles Chargers | SoFi Stadium | Inglewood, CA | 33.953407 | -118.339010 | [way 860635712](https://www.openstreetmap.org/way/860635712) |
| LAR | Los Angeles Rams | SoFi Stadium | Inglewood, CA | 33.953407 | -118.339010 | [way 860635712](https://www.openstreetmap.org/way/860635712) |
| MIA | Miami Dolphins | Hard Rock Stadium | Miami Gardens, FL | 25.957903 | -80.238850 | [way 171419981](https://www.openstreetmap.org/way/171419981) |
| MIN | Minnesota Vikings | U.S. Bank Stadium | Minneapolis, MN | 44.974000 | -93.258000 | — (wiki) |
| NE | New England Patriots | Gillette Stadium | Foxborough, MA | 42.090888 | -71.264173 | [relation 18511570](https://www.openstreetmap.org/relation/18511570) |
| NO | New Orleans Saints | Caesars Superdome | New Orleans, LA | 29.951049 | -90.082308 | [relation 4598860](https://www.openstreetmap.org/relation/4598860) |
| NYG | New York Giants | MetLife Stadium | East Rutherford, NJ | 40.813507 | -74.074344 | [way 24221553](https://www.openstreetmap.org/way/24221553) |
| NYJ | New York Jets | MetLife Stadium | East Rutherford, NJ | 40.813507 | -74.074344 | [way 24221553](https://www.openstreetmap.org/way/24221553) |
| PHI | Philadelphia Eagles | Lincoln Financial Field | Philadelphia, PA | 39.900910 | -75.167489 | [way 32891768](https://www.openstreetmap.org/way/32891768) |
| PIT | Pittsburgh Steelers | Acrisure Stadium | Pittsburgh, PA | 40.446717 | -80.015720 | [way 24722790](https://www.openstreetmap.org/way/24722790) |
| SEA | Seattle Seahawks | Lumen Field | Seattle, WA | 47.595346 | -122.331644 | [relation 5838734](https://www.openstreetmap.org/relation/5838734) |
| SF | San Francisco 49ers | Levi's Stadium | Santa Clara, CA | 37.402987 | -121.969649 | [way 296503400](https://www.openstreetmap.org/way/296503400) |
| TB | Tampa Bay Buccaneers | Raymond James Stadium | Tampa, FL | 27.975979 | -82.503355 | [way 154387076](https://www.openstreetmap.org/way/154387076) |
| TEN | Tennessee Titans | Nissan Stadium | Nashville, TN | 36.166524 | -86.771315 | [way 58759639](https://www.openstreetmap.org/way/58759639) |
| WAS | Washington Commanders | Northwest Stadium | Landover, MD | 38.907669 | -76.864533 | [way 24617361](https://www.openstreetmap.org/way/24617361) |

## 4. Renames, replacements and data-quality finds

- BUF: new Highmark Stadium opened 2026 (Wikipedia page revision 2026-12-21; extract: 'It opened in 2026, serving as the home field of the Buffalo Bills'). The prior CSV pinned the demolished stadium.
- HOU (NFL): venue name currently 'Reliant Stadium' on ESPN (venue id 3891), the OSM object, and the Wikipedia NFL list row — three-source agreement; the commonly assumed 'NRG Stadium' was NOT confirmed by any live source this session (FLAG-RELIANT-NAME).
- PHX (NBA): ESPN fullName 'Mortgage Matchup Center' (venue id 1949) while ESPN's own shortName field still reads 'Talking Stick Resort Arena' — stale-field data-quality find (FLAG-ESPN-SHORTNAME).
- CLE (NBA): Rocket Arena (renamed from Rocket Mortgage Fieldhouse) present in OSM under the new name.
- PHI (NBA): Xfinity Mobile Arena (renamed from Wells Fargo Center) present in OSM under the new name.
- U.S. Bank Stadium: Nominatim's top hit is the adjacent light-rail station node; stadium coordinates taken from the Wikipedia REST summary (FLAG-USBANK-OSM).
- ESPN site API team objects embed franchise.venue (fullName, city, state, id, guid) — but the /teams list view omits venues; venue data requires per-team fetches (documented in the endpoint registry).

## 5. Delta vs the earlier FLAG-ARENA-COORDS table

Compared against `sh_c3c1f71f/data/arena-coordinates__f5aed444d009.csv` (provenance 'compiled-general-knowledge-flag-FLAG-ARENA-COORDS'):

| Token | Old (flagged) | New (verified) | Delta | Verdict |
|---|---|---|---|---|
| OKC | Paycom Center | Paycom Center | 2 m | agrees within noise |
| BOS | TD Garden | TD Garden | 5 m | agrees within noise |
| DEN | Ball Arena | Ball Arena | 4 m | agrees within noise |
| LAX | Crypto.com Arena | Crypto.com Arena | 12 m | agrees within noise |
| NYC | Madison Square Garden | Madison Square Garden | 10 m | agrees within noise |
| CHI | United Center | United Center | 2 m | agrees within noise |
| MIA | Kaseya Center | Kaseya Center | 95 m | agrees within noise |
| HOU | Tilman Fertitta Center area | Toyota Center | 7 m | agrees within noise |
| KC | GEHA Field at Arrowhead | Arrowhead Stadium | 9 m | agrees within noise |
| BUF | Highmark Stadium | Highmark Stadium | 351 m | materially off / stadium replaced |
| SFO | Levi's Stadium placeholder | Chase Center | 54765 m | WRONG VENUE (old pin not the team's arena) |
| DAL | American Airlines Center placeholder | American Airlines Center | 27005 m | WRONG VENUE (old pin not the team's arena) |
| BHM | Legion Field placeholder | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| ATL | State Farm Arena/Georgia Dome area | State Farm Arena | 453 m | materially off / stadium replaced |
| DTW | Little Caesars Arena placeholder | Little Caesars Arena | 821 m | materially off / stadium replaced |
| CMH | Nationwide Arena placeholder | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| RDU | Cameron Indoor Stadium area | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| MCI | Allen Fieldhouse | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| BDL | XL Center placeholder | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| IAH | Fertitta Center placeholder | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| CAE | Colonial Life Arena placeholder | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| DSM | Wells Fargo Arena placeholder | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |
| BTR | Pete Maravich Assembly Center area | — | — m | out-of-scope (college venue; not verified in this NBA/NFL claim — follow-up task) |

**5 rows failed verification** (wrong venue or materially off) — this is the evidence that the earlier table must not back travel-distance staking until replaced; the verified table above is the replacement. Out-of-scope college tokens (BHM, CMH, RDU, MCI, BDL, IAH, CAE, DSM, BTR) remain follow-up work.

## 6. ESPN endpoint registry (live-probed this session)

13/15 endpoints verified-ok (1 failed, 1 blocked).

| Id | Status | URL | Key schema note |
|---|---|---|---|
| nba-teams-list | **verified-ok** | https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams?limit=50 | sports[].leagues[].teams[].team{id, abbreviation, displayName, location, links, logos} |
| nba-team-by-id | **verified-ok** | https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{id} | team{..., franchise{venue{fullName, shortName, address{city, state}, id, guid, indoor}}} |
| nba-team-stats-site | **verified-ok** | https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{id}/statistics?season=2027&seasontype=2 | stats.categories[{name: general/offensive/defensive, stats[{name, value, displayValue, perGameValue, ...}]}], split 'All |
| nba-team-stats-core | **verified-ok** | https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/seasons/{year}/types/2/teams/{id}/statistics?lang=en | splits.categories[].stats[{name, value, perGameValue, rank, rankDisplayValue}] |
| nba-venues-core | **verified-ok** | https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/venues?limit=50 | items[] are lazy $refs only; fetch each venue individually |
| nba-venue-by-id | **verified-ok** | https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/venues/{id} | venue{fullName, shortName, address{city, state}, grass, indoor, images} |
| nba-franchises-core | **verified-ok** | https://sports.core.api.espn.com/v2/sports/basketball/leagues/nba/franchises?limit=40 | Lazy $refs only; venue is NOT embedded in the collection — use the site API per-team endpoint. |
| espn-nba-team-stats-page | **verified-ok** | https://www.espn.com/nba/team/stats/_/id/{id} | HTML tables; also exposes /table/game/sort/{stat}/dir/{asc/desc} links |
| nfl-team-by-id | **verified-ok** | https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{id} | Same shape as NBA team object; NFL team ids are not contiguous (e.g |
| nba-standings | **failed** | https://site.api.espn.com/apis/site/v2/sports/basketball/nba/standings?season=2027&seasontype=2 | Not verified here; re-probe from a GitHub Actions runner (full egress) via the re-verify workflow. |
| nba-com-team-stats | **blocked** | https://stats.nba.com/stats/leaguedashteamstats?MeasureType=Advanced&Season=2026-27&SeasonType=Regular+Season&PerMode=PerGame&LeagueID=00 | The league-official source for opponent splits (MeasureType=Opponent) and advanced measures (ORtg/DRtg/pace) |
| wiki-list-nba-arenas | **verified-ok** | https://en.wikipedia.org/wiki/List_of_NBA_arenas | Table: Arena / Location / Team / Capacity / Opened. |
| wiki-list-nfl-stadiums | **verified-ok** | https://en.wikipedia.org/wiki/List_of_current_NFL_stadiums | Table: Name / Team(s) / Location / Capacity / Surface / Roof / Opened |
| wiki-rest-summary | **verified-ok** | https://en.wikipedia.org/api/rest_v1/page/summary/{title} | JSON {coordinates{lat, lon}, wikibase_item, titles.canonical, content_urls.desktop.page, description, extract} |
| nominatim-search | **verified-ok** | https://nominatim.openstreetmap.org/search?q={venue+city}&format=json&limit=1 | JSON[{lat, lon, osm_type, osm_id, display_name, class, type}] |

Answer to coordination issue #21 (traditional/opponent/advanced):

- **Traditional** team stats: verified on both the site API and core
  API (per-game, totals, ranks).
- **Opponent** team splits: not exposed by ESPN public endpoints —
  the espn.com team-stats `type/2` view returns the same player
  table; NBA.com's official stats API carries them but is blocked
  to datacenter IPs (registry entry `nba-com-team-stats`).
- **Advanced**: ESPN exposes efficiency ratios (SC-EFF/SH-EFF/rebound
  rate/AST-TO) inside the same categories; full advanced measures
  (ORtg/DRtg/pace) are NBA.com-only.

## 7. Sources

- https://en.wikipedia.org/wiki/List_of_NBA_arenas
- https://en.wikipedia.org/wiki/List_of_current_NFL_stadiums
- Per-venue OSM object URLs (in the tables above) and Wikipedia pages
  for cross-checked rows.
- ESPN endpoints: see registry table (all fetched live 2026-12-25).

## 8. Flagged for review

- FLAG-RELIANT-NAME: Texans venue shows 'Reliant Stadium' on ESPN,
  OSM and the Wikipedia list — three sources; if the operator knows
  a different current name, re-verify before staking on it.
- FLAG-USBANK-OSM: Nominatim top hit for U.S. Bank Stadium is the
  adjacent light-rail station; table uses Wikipedia REST coordinates.
- FLAG-ESPN-SHORTNAME: ESPN venue `shortName` can be stale vs
  `fullName` (PHX case) — integrators must use `fullName`.
- FLAG-WIKI-REST-RATE: Wikipedia REST API intermittently returns
  HTTP 500 under burst load (retries with backoff required).
- College venues from the old table are out of this claim's scope.

---
_Generated autonomously by sh_14e309be (session arena-14e309be-savehumanity). Data collected live 2026-12-25; re-verification runs weekly via the sh-14e309be-reverify workflow._
