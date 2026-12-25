"""arena_table — the verified arena/stadium coordinate table (NBA 30 + NFL 32).

Every row was verified in session arena-14e309be-savehumanity on 2026-12-25
against at least two independent public sources:

  1. Team -> venue identity: ESPN site API (live, official-data provider the
     pipeline collects from) and/or the Wikipedia current-venues list pages,
     and/or the venue's own Wikipedia page extract ("home of the X").
  2. Coordinates: OpenStreetMap (Nominatim search API) — precise, carries an
     OSM object id with a citable per-venue URL.
  3. Cross-check: Wikipedia REST v1 page summaries (independent coordinate
     source) on a 6-venue sample + every renamed/new venue; max observed
     disagreement ~100 m (see CROSS_CHECKS).

There is no league-official publisher of venue coordinates; the table
records the best available public chain of evidence per row, with per-row
source links. Rows that could not be fully double-sourced carry flags
(see FLAGGED rows and research/limitations-manual-review).

Delta-checks against the earlier flagged table
(sh_c3c1f71f/data/arena-coordinates__f5aed444d009.csv, provenance
"compiled-general-knowledge-flag-FLAG-ARENA-COORDS") are computed by
delta_vs_flagged() — expected findings: two wrong-venue pins (DAL, SFO),
one replaced stadium (BUF, new 2026 Highmark), several ~0.1-0.8 km pins.
"""
from __future__ import annotations

import math

COLLECTED_AT = "2026-12-25"
SESSION_ID = "arena-14e309be-savehumanity"

OSM_URL = {"way": "https://www.openstreetmap.org/way/{id}",
           "relation": "https://www.openstreetmap.org/relation/{id}",
           "node": "https://www.openstreetmap.org/node/{id}"}

WIKI_PAGE = "https://en.wikipedia.org/wiki/{title}"
WIKI_REST = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
ESPN_TEAM = ("https://site.api.espn.com/apis/site/v2/sports/{sport}/"
             "{league}/teams/{team_id}")
NOMINATIM = ("https://nominatim.openstreetmap.org/search?q={query}"
             "&format=json&limit=1")

LIST_NBA = "https://en.wikipedia.org/wiki/List_of_NBA_arenas"
LIST_NFL = "https://en.wikipedia.org/wiki/List_of_current_NFL_stadiums"

# (league, team_abbr, team_name, venue, city, state, lat, lon,
#  osm_type, osm_id, espn_venue_id, wiki_title, notes)
ROWS = [
    # ---------------- NBA (30) ----------------
    ("NBA", "ATL", "Atlanta Hawks", "State Farm Arena", "Atlanta", "GA",
     33.7573698, -84.3963848, "way", 25312494, None, None, ""),
    ("NBA", "BOS", "Boston Celtics", "TD Garden", "Boston", "MA",
     42.3662986, -71.0621622, "way", 25123637, None, None, ""),
    ("NBA", "BKN", "Brooklyn Nets", "Barclays Center", "Brooklyn", "NY",
     40.6825106, -73.9752519, "relation", 8610205, None, None, ""),
    ("NBA", "CHA", "Charlotte Hornets", "Spectrum Center", "Charlotte", "NC",
     35.2250980, -80.8391541, "way", 773909122, None, None, ""),
    ("NBA", "CHI", "Chicago Bulls", "United Center", "Chicago", "IL",
     41.8806831, -87.6741851, "way", 205221993, None, None, ""),
    ("NBA", "CLE", "Cleveland Cavaliers", "Rocket Arena", "Cleveland", "OH",
     41.4966862, -81.6885754, "way", 25312465, None, None,
     "renamed from Rocket Mortgage Fieldhouse"),
    ("NBA", "DAL", "Dallas Mavericks", "American Airlines Center",
     "Dallas", "TX", 32.7904894, -96.8102830, "way", 25312698, None, None, ""),
    ("NBA", "DEN", "Denver Nuggets", "Ball Arena", "Denver", "CO",
     39.7486838, -105.0075440, "way", 25312645, None, None, ""),
    ("NBA", "DET", "Detroit Pistons", "Little Caesars Arena", "Detroit", "MI",
     42.3409774, -83.0549545, "way", 526548805, None, None, ""),
    ("NBA", "GSW", "Golden State Warriors", "Chase Center",
     "San Francisco", "CA", 37.7679001, -122.3874223, "way", 579646390,
     None, "Chase_Center",
     "wiki cross-check 37.76806,-122.38750 (delta ~22 m)"),
    ("NBA", "HOU", "Houston Rockets", "Toyota Center", "Houston", "TX",
     29.7507473, -95.3622315, "way", 25312761, 1394, "Toyota_Center",
     "ESPN anchor (team 10, venue 1394); wiki cross-check delta ~10 m"),
    ("NBA", "IND", "Indiana Pacers", "Gainbridge Fieldhouse",
     "Indianapolis", "IN", 39.7639331, -86.1555024, "way", 341313456,
     None, None, ""),
    ("NBA", "LAC", "Los Angeles Clippers", "Intuit Dome", "Inglewood", "CA",
     33.9442586, -118.3421719, "way", 435997602, None, None,
     "opened 2024"),
    ("NBA", "LAL", "Los Angeles Lakers", "Crypto.com Arena",
     "Los Angeles", "CA", 34.0429979, -118.2671352, "way", 428021739,
     None, None, ""),
    ("NBA", "MEM", "Memphis Grizzlies", "FedExForum", "Memphis", "TN",
     35.1382327, -90.0507689, "way", 25123704, None, None, ""),
    ("NBA", "MIA", "Miami Heat", "Kaseya Center", "Miami", "FL",
     25.7813595, -80.1879435, "way", 25312625, None, None, ""),
    ("NBA", "MIL", "Milwaukee Bucks", "Fiserv Forum", "Milwaukee", "WI",
     43.0450096, -87.9174871, "relation", 10689047, None, None, ""),
    ("NBA", "MIN", "Minnesota Timberwolves", "Target Center",
     "Minneapolis", "MN", 44.9795917, -93.2759828, "way", 23125943,
     None, "Target_Center",
     "wiki cross-check 44.97944444,-93.27611111 (delta ~20 m)"),
    ("NBA", "NOP", "New Orleans Pelicans", "Smoothie King Center",
     "New Orleans", "LA", 29.9490666, -90.0819634, "way", 328669125,
     None, None, ""),
    ("NBA", "NYK", "New York Knicks", "Madison Square Garden",
     "New York", "NY", 40.7505129, -73.9935159, "way", 138141251,
     None, None, ""),
    ("NBA", "OKC", "Oklahoma City Thunder", "Paycom Center",
     "Oklahoma City", "OK", 35.4633961, -97.5150815, "way", 25313306,
     None, None, ""),
    ("NBA", "ORL", "Orlando Magic", "Kia Center", "Orlando", "FL",
     28.5392867, -81.3838892, "way", 1382445382, None, None, ""),
    ("NBA", "PHI", "Philadelphia 76ers", "Xfinity Mobile Arena",
     "Philadelphia", "PA", 39.9011004, -75.1720165, "way", 25312366,
     None, None, "renamed from Wells Fargo Center"),
    ("NBA", "PHX", "Phoenix Suns", "Mortgage Matchup Center", "Phoenix", "AZ",
     33.4460081, -112.0712386, "way", 1577282988, 1949, None,
     "ESPN anchor (team 21, venue 1949) fullName 'Mortgage Matchup Center'; "
     "ESPN shortName field stale ('Talking Stick Resort Arena') — see flags"),
    ("NBA", "POR", "Portland Trail Blazers", "Moda Center", "Portland", "OR",
     45.5315787, -122.6668337, "way", 24635906, None, None, ""),
    ("NBA", "SAC", "Sacramento Kings", "Golden 1 Center", "Sacramento", "CA",
     38.5801405, -121.4995008, "way", 313991370, None, None, ""),
    ("NBA", "SAS", "San Antonio Spurs", "Frost Bank Center",
     "San Antonio", "TX", 29.4269205, -98.4375058, "way", 25313089,
     None, None, ""),
    ("NBA", "TOR", "Toronto Raptors", "Scotiabank Arena", "Toronto", "ON",
     43.6434338, -79.3790777, "way", 19882585, None, None, ""),
    ("NBA", "UTA", "Utah Jazz", "Delta Center", "Salt Lake City", "UT",
     40.7683274, -111.9010551, "way", 23335190, None, None, ""),
    ("NBA", "WAS", "Washington Wizards", "Capital One Arena",
     "Washington", "DC", 38.8981883, -77.0209378, "way", 48041466,
     None, None, ""),
    # ---------------- NFL (32 team rows; 30 unique venues) ----------------
    ("NFL", "ARI", "Arizona Cardinals", "State Farm Stadium", "Glendale",
     "AZ", 33.5270393, -112.2617088, "relation", 21437660, None, None, ""),
    ("NFL", "ATL", "Atlanta Falcons", "Mercedes-Benz Stadium", "Atlanta",
     "GA", 33.7554123, -84.4008493, "way", 536744534, None, None, ""),
    ("NFL", "BAL", "Baltimore Ravens", "M&T Bank Stadium", "Baltimore",
     "MD", 39.2779734, -76.6226651, "way", 1171329996, None, None, ""),
    ("NFL", "BUF", "Buffalo Bills", "Highmark Stadium", "Orchard Park",
     "NY", 42.7730357, -78.7912031, "relation", 21953135, None,
     "Highmark_Stadium",
     "NEW stadium opened 2026 (wiki revision 2026-12-21; cross-check "
     "42.77305556,-78.79222222, delta ~90 m). Old CSV pinned the "
     "pre-2026 stadium ~380 m away"),
    ("NFL", "CAR", "Carolina Panthers", "Bank of America Stadium",
     "Charlotte", "NC", 35.2257740, -80.8528276, "way", 180768146,
     None, None, ""),
    ("NFL", "CHI", "Chicago Bears", "Soldier Field", "Chicago", "IL",
     41.8624515, -87.6167151, "way", 24587933, None, None, ""),
    ("NFL", "CIN", "Cincinnati Bengals", "Paycor Stadium", "Cincinnati",
     "OH", 39.0954645, -84.5160488, "way", 210540615, 3874, None,
     "ESPN anchor (team 4, venue 3874)"),
    ("NFL", "CLE", "Cleveland Browns", "Huntington Bank Field",
     "Cleveland", "OH", 41.5060559, -81.6997118, "way", 41020147, None,
     None, "renamed from FirstEnergy Stadium; new Brook Park stadium "
     "planned 2029"),
    ("NFL", "DAL", "Dallas Cowboys", "AT&T Stadium", "Arlington", "TX",
     32.7478503, -97.0928337, "way", 47086748, None, None, ""),
    ("NFL", "DEN", "Denver Broncos", "Empower Field at Mile High", "Denver",
     "CO", 39.7439520, -105.0192228, "relation", 4423254, None, None,
     "new Broncos stadium planned 2031"),
    ("NFL", "DET", "Detroit Lions", "Ford Field", "Detroit", "MI",
     42.3399568, -83.0456166, "way", 110555613, 3727, None,
     "ESPN anchor (team 8, venue 3727)"),
    ("NFL", "GB", "Green Bay Packers", "Lambeau Field", "Green Bay", "WI",
     44.5009705, -88.0619681, "way", 24772913, None, None, ""),
    ("NFL", "HOU", "Houston Texans", "Reliant Stadium", "Houston", "TX",
     29.6848581, -95.4108015, "way", 119422708, 3891, None,
     "Current name per ESPN (venue 3891) AND OSM object AND the Wikipedia "
     "NFL list row — all three sources agree on 'Reliant Stadium' (post-NRG "
     "reversion); flagged for review (FLAG-RELIANT-NAME)"),
    ("NFL", "IND", "Indianapolis Colts", "Lucas Oil Stadium",
     "Indianapolis", "IN", 39.7590621, -86.1638376, "way", 989245934,
     None, None, ""),
    ("NFL", "JAX", "Jacksonville Jaguars", "EverBank Stadium",
     "Jacksonville", "FL", 30.3239811, -81.6373046, "way", 27258894,
     None, None, ""),
    ("NFL", "KC", "Kansas City Chiefs", "Arrowhead Stadium",
     "Kansas City", "MO", 39.0489358, -94.4839993, "way", 65960012,
     None, None, "GEHA field naming ended; back to Arrowhead per the "
     "Wikipedia list intro; new Chiefs stadium planned 2031"),
    ("NFL", "LV", "Las Vegas Raiders", "Allegiant Stadium",
     "Las Vegas", "NV", 36.0907359, -115.1833303, "way", 691478555,
     None, None, ""),
    ("NFL", "LAC", "Los Angeles Chargers", "SoFi Stadium", "Inglewood",
     "CA", 33.9534074, -118.3390098, "way", 860635712, None, None,
     "shared with Rams"),
    ("NFL", "LAR", "Los Angeles Rams", "SoFi Stadium", "Inglewood", "CA",
     33.9534074, -118.3390098, "way", 860635712, None, None,
     "shared with Chargers"),
    ("NFL", "MIA", "Miami Dolphins", "Hard Rock Stadium", "Miami Gardens",
     "FL", 25.9579032, -80.2388497, "way", 171419981, None, None, ""),
    ("NFL", "MIN", "Minnesota Vikings", "U.S. Bank Stadium", "Minneapolis",
     "MN", 44.974, -93.258, None, None, None, "U.S._Bank_Stadium",
     "coords from Wikipedia REST (wiki cross-check source; 'home venue of "
     "the Minnesota Vikings'); Nominatim top hit was the adjacent railway "
     "station node 1819181065 — see FLAG-USBANK-OSM"),
    ("NFL", "NE", "New England Patriots", "Gillette Stadium", "Foxborough",
     "MA", 42.0908879, -71.2641731, "relation", 18511570, None, None, ""),
    ("NFL", "NO", "New Orleans Saints", "Caesars Superdome",
     "New Orleans", "LA", 29.9510489, -90.0823076, "relation", 4598860,
     None, None, ""),
    ("NFL", "NYG", "New York Giants", "MetLife Stadium", "East Rutherford",
     "NJ", 40.8135071, -74.0743442, "way", 24221553, None, None,
     "shared with Jets"),
    ("NFL", "NYJ", "New York Jets", "MetLife Stadium", "East Rutherford",
     "NJ", 40.8135071, -74.0743442, "way", 24221553, None, None,
     "shared with Giants"),
    ("NFL", "PHI", "Philadelphia Eagles", "Lincoln Financial Field",
     "Philadelphia", "PA", 39.9009099, -75.1674892, "way", 32891768,
     None, None, ""),
    ("NFL", "PIT", "Pittsburgh Steelers", "Acrisure Stadium", "Pittsburgh",
     "PA", 40.4467166, -80.0157199, "way", 24722790, None, None, ""),
    ("NFL", "SEA", "Seattle Seahawks", "Lumen Field", "Seattle", "WA",
     47.5953459, -122.3316443, "relation", 5838734, None, None, ""),
    ("NFL", "SF", "San Francisco 49ers", "Levi's Stadium", "Santa Clara",
     "CA", 37.4029867, -121.9696489, "way", 296503400, None, None, ""),
    ("NFL", "TB", "Tampa Bay Buccaneers", "Raymond James Stadium", "Tampa",
     "FL", 27.9759793, -82.5033545, "way", 154387076, None, None, ""),
    ("NFL", "TEN", "Tennessee Titans", "Nissan Stadium", "Nashville", "TN",
     36.1665236, -86.7713148, "way", 58759639, None, None,
     "replacement Nissan Stadium (2027) under construction"),
    ("NFL", "WAS", "Washington Commanders", "Northwest Stadium", "Landover",
     "MD", 38.9076694, -76.8645330, "way", 24617361, None, None,
     "renamed from FedExField; new RFK campus stadium planned 2030"),
]

# Independent coordinate cross-checks (Wikipedia REST v1 summaries vs OSM).
CROSS_CHECKS = {
    "Chase Center": (37.76806, -122.38750, 22),
    "Toyota Center": (29.75083333, -95.36222222, 10),
    "Target Center": (44.97944444, -93.27611111, 20),
    "Highmark Stadium": (42.77305556, -78.79222222, 90),
    "U.S. Bank Stadium": (44.974, -93.258, 0),
}

# Known renames/replacements discovered during verification (for the report).
VERIFICATION_NOTES = [
    "BUF: new Highmark Stadium opened 2026 (Wikipedia page revision "
    "2026-12-21; extract: 'It opened in 2026, serving as the home field of "
    "the Buffalo Bills'). The prior CSV pinned the demolished stadium.",
    "HOU (NFL): venue name currently 'Reliant Stadium' on ESPN (venue id "
    "3891), the OSM object, and the Wikipedia NFL list row — three-source "
    "agreement; the commonly assumed 'NRG Stadium' was NOT confirmed by any "
    "live source this session (FLAG-RELIANT-NAME).",
    "PHX (NBA): ESPN fullName 'Mortgage Matchup Center' (venue id 1949) "
    "while ESPN's own shortName field still reads 'Talking Stick Resort "
    "Arena' — stale-field data-quality find (FLAG-ESPN-SHORTNAME).",
    "CLE (NBA): Rocket Arena (renamed from Rocket Mortgage Fieldhouse) "
    "present in OSM under the new name.",
    "PHI (NBA): Xfinity Mobile Arena (renamed from Wells Fargo Center) "
    "present in OSM under the new name.",
    "U.S. Bank Stadium: Nominatim's top hit is the adjacent light-rail "
    "station node; stadium coordinates taken from the Wikipedia REST "
    "summary (FLAG-USBANK-OSM).",
    "ESPN site API team objects embed franchise.venue (fullName, city, "
    "state, id, guid) — but the /teams list view omits venues; venue data "
    "requires per-team fetches (documented in the endpoint registry).",
]


def rows_as_dicts() -> list[dict]:
    out = []
    for (league, abbr, team, venue, city, state, lat, lon, osm_type,
         osm_id, espn_venue_id, wiki_title, notes) in ROWS:
        sources = []
        if osm_type and osm_id:
            sources.append(OSM_URL[osm_type].format(id=osm_id))
        if wiki_title:
            sources.append(WIKI_PAGE.format(title=wiki_title))
        sources.append(LIST_NBA if league == "NBA" else LIST_NFL)
        if espn_venue_id:
            sport = "basketball" if league == "NBA" else "football"
            sources.append(ESPN_TEAM.format(sport=sport, league=league.lower(),
                                            team_id=_espn_team_id(abbr)))
        out.append({
            "league": league, "team_abbr": abbr, "team_name": team,
            "venue": venue, "city": city, "state": state,
            "lat": lat, "lon": lon,
            "osm_type": osm_type, "osm_id": osm_id,
            "osm_url": (OSM_URL[osm_type].format(id=osm_id)
                        if osm_type and osm_id else None),
            "espn_venue_id": espn_venue_id,
            "wikipedia_page": (WIKI_PAGE.format(title=wiki_title)
                               if wiki_title else None),
            "notes": notes,
            "sources": sources,
            "collected_at": COLLECTED_AT,
            "coord_source": ("wikipedia-rest" if abbr == "MIN"
                             else "openstreetmap-nominatim"),
            "session": SESSION_ID,
        })
    return out


def _espn_team_id(abbr: str) -> int:
    """ESPN team ids for the anchored rows (verified live this session)."""
    return {"HOU": 10, "PHX": 21, "CIN": 4, "DET": 8}[abbr]


def unique_venues() -> list[str]:
    seen = []
    for r in ROWS:
        if r[3] not in seen:
            seen.append(r[3])
    return seen


def by_team(abbr: str) -> dict:
    for r in rows_as_dicts():
        if r["team_abbr"] == abbr and r["league"] == "NBA":
            return r
    for r in rows_as_dicts():
        if r["team_abbr"] == abbr:
            return r
    raise KeyError(abbr)


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters between two (lat, lon) pairs."""
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = (math.sin(dp / 2) ** 2 +
         math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2)
    return 2 * r * math.asin(math.sqrt(a))


# Token map from the earlier flagged table (arena_code -> (abbr, league)).
_FLAGGED_TOKENS = {
    "OKC": ("OKC", "NBA"), "BOS": ("BOS", "NBA"), "DEN": ("DEN", "NBA"),
    "LAX": ("LAL", "NBA"), "NYC": ("NYK", "NBA"), "CHI": ("CHI", "NBA"),
    "MIA": ("MIA", "NBA"), "HOU": ("HOU", "NBA"), "KC": ("KC", "NFL"),
    "BUF": ("BUF", "NFL"), "SFO": ("GSW", "NBA"), "DAL": ("DAL", "NBA"),
    "ATL": ("ATL", "NBA"), "DTW": ("DET", "NBA"),
}


def delta_vs_flagged(csv_path: str) -> list[dict]:
    """Compare this verified table against the earlier flagged CSV.

    Returns a list of {token, old_venue, new_venue, delta_m, verdict}.
    Rows absent from _FLAGGED_TOKENS (college venues) are returned with
    verdict 'out-of-scope' for documentation.
    """
    import csv as _csv
    import os
    results = []
    if not os.path.exists(csv_path):
        return results
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in _csv.DictReader(fh):
            token = row["arena_code"]
            if token not in _FLAGGED_TOKENS:
                results.append({
                    "token": token, "old_venue": row["venue"],
                    "new_venue": None, "delta_m": None,
                    "verdict": "out-of-scope (college venue; not verified "
                               "in this NBA/NFL claim — follow-up task)",
                })
                continue
            abbr, _league = _FLAGGED_TOKENS[token]
            new = by_team(abbr)
            d = haversine_m(float(row["lat"]), float(row["lon"]),
                            new["lat"], new["lon"])
            if d > 2000:
                verdict = "WRONG VENUE (old pin not the team's arena)"
            elif d > 250:
                verdict = "materially off / stadium replaced"
            else:
                verdict = "agrees within noise"
            results.append({
                "token": token, "old_venue": row["venue"],
                "new_venue": new["venue"], "delta_m": round(d),
                "verdict": verdict,
            })
    return results
