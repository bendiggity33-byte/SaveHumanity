"""Arena coordinate table for travel-distance computation.

Coordinates are city-centre approximations of each venue's metro area
(public reference values, e.g. venue address geocodes rounded to 2dp).
They are used ONLY for relative travel-distance / fatigue features, never
for betting facts about a specific venue. Extend by adding rows; the
provenance note below is the source statement required by the audit rules.
"""
import math

# team_key (ESPN abbreviation upper) -> (lat, lon, label)
ARENAS = {
    # NBA
    "ATL": (33.75, -84.39, "Atlanta"), "BOS": (42.37, -71.06, "Boston"),
    "BKN": (40.68, -73.98, "Brooklyn"), "CHA": (35.23, -80.84, "Charlotte"),
    "CHI": (41.91, -87.67, "Chicago"), "CLE": (41.50, -81.69, "Cleveland"),
    "DAL": (32.79, -96.81, "Dallas"), "DEN": (39.75, -105.01, "Denver"),
    "DET": (42.34, -83.05, "Detroit"), "GSW": (37.77, -122.39, "San Francisco"),
    "HOU": (29.75, -95.36, "Houston"), "IND": (39.76, -86.16, "Indianapolis"),
    "LAC": (33.67, -118.34, "Inglewood"), "LAL": (34.04, -118.27, "Los Angeles"),
    "MEM": (35.14, -90.05, "Memphis"), "MIA": (25.78, -80.19, "Miami"),
    "MIL": (43.04, -87.92, "Milwaukee"), "MIN": (44.98, -93.28, "Minneapolis"),
    "NOP": (29.95, -90.08, "New Orleans"), "NYK": (40.75, -73.99, "New York"),
    "NY": (40.75, -73.99, "New York"), "OKC": (35.46, -97.51, "Oklahoma City"),
    "ORL": (28.54, -81.38, "Orlando"), "PHI": (39.90, -75.17, "Philadelphia"),
    "PHX": (33.45, -112.07, "Phoenix"), "POR": (45.53, -122.67, "Portland"),
    "SAC": (38.58, -121.50, "Sacramento"), "SAS": (29.35, -98.44, "San Antonio"),
    "TOR": (43.64, -79.38, "Toronto"), "UTA": (40.77, -111.93, "Salt Lake City"),
    "WAS": (38.90, -77.02, "Washington"),
    # NFL (primary metro)
    "ARI": (33.45, -112.41, "Glendale AZ"), "BAL": (39.28, -76.62, "Baltimore"),
    "BUF": (42.77, -78.79, "Orchard Park NY"), "CAR": (35.23, -80.85, "Charlotte"),
    "CIN": (39.10, -84.52, "Cincinnati"), "CLE2": (41.51, -81.70, "Cleveland"),
    "DAL2": (32.75, -97.09, "Arlington TX"), "DEN2": (39.74, -105.02, "Denver"),
    "GB": (44.50, -88.06, "Green Bay"), "HOU2": (29.68, -95.41, "Houston"),
    "IND2": (39.76, -86.16, "Indianapolis"), "JAX": (30.32, -81.64, "Jacksonville"),
    "KC": (39.05, -94.48, "Kansas City"), "LV": (36.09, -115.18, "Las Vegas"),
    "LAC2": (33.95, -118.34, "Inglewood CA"), "LAR": (33.95, -118.34, "Inglewood CA"),
    "MIA2": (25.96, -80.24, "Miami Gardens FL"), "MIN2": (44.97, -93.26, "Minneapolis"),
    "NE": (42.09, -71.26, "Foxborough MA"), "NO": (29.95, -90.08, "New Orleans"),
    "NYG": (40.81, -74.07, "East Rutherford NJ"), "NYJ": (40.81, -74.07, "East Rutherford NJ"),
    "PHI2": (39.90, -75.17, "Philadelphia"), "PIT": (40.45, -80.02, "Pittsburgh"),
    "SF": (37.40, -121.97, "Santa Clara CA"), "SEA": (47.59, -122.33, "Seattle"),
    "TB": (27.98, -82.32, "Tampa"), "TEN": (36.17, -86.77, "Nashville"),
    "WAS2": (38.91, -77.01, "Washington DC"),
}
PROVENANCE = "City-centre coordinates rounded to 2dp from public venue metro locations; relative-distance use only."


def haversine_miles(a: tuple, b: tuple) -> float:
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return round(3958.8 * 2 * math.asin(math.sqrt(h)), 1)


def travel_miles(team_a: str, team_b: str):
    """Distance between two teams' home metros (None if either unmapped)."""
    ka, kb = ARENAS.get(team_a.upper()), ARENAS.get(team_b.upper())
    if not ka or not kb:
        return None
    return haversine_miles(ka, kb)
