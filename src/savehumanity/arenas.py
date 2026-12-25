"""Arena coordinates (city-level, for travel distance). Sourced from public arena listings;
flagged UNVERIFIED in docs/LIMITATIONS — replace with venue table & verify before relying on <200mi legs."""
from __future__ import annotations
import math

# team -> (lat, lon) of home arena city (approx)
ARENAS = {
 "Atlanta Hawks": (33.757, -84.396), "Boston Celtics": (42.366, -71.062), "Brooklyn Nets": (40.683, -73.977),
 "Charlotte Hornets": (35.227, -80.843), "Chicago Bulls": (41.878, -87.674), "Cleveland Cavaliers": (41.496, -81.688),
 "Dallas Mavericks": (32.790, -96.810), "Denver Nuggets": (39.748, -105.007), "Detroit Pistons": (42.341, -83.055),
 "Golden State Warriors": (37.768, -122.387), "Houston Rockets": (29.750, -95.362), "Indiana Pacers": (39.764, -86.156),
 "LA Clippers": (33.761, -118.362), "Los Angeles Lakers": (34.043, -118.267), "Memphis Grizzlies": (35.138, -90.050),
 "Miami Heat": (25.781, -80.188), "Milwaukee Bucks": (43.045, -87.917), "Minnesota Timberwolves": (44.979, -93.276),
 "New Orleans Pelicans": (29.949, -90.082), "New York Knicks": (40.750, -73.993), "Oklahoma City Thunder": (35.463, -97.515),
 "Orlando Magic": (28.539, -81.383), "Philadelphia 76ers": (39.901, -75.172), "Phoenix Suns": (33.445, -112.071),
 "Portland Trail Blazers": (45.531, -122.667), "Sacramento Kings": (38.580, -121.500), "San Antonio Spurs": (29.427, -98.438),
 "Toronto Raptors": (43.643, -79.379), "Utah Jazz": (40.768, -111.901), "Washington Wizards": (38.898, -77.021),
}
def haversine_mi(a: tuple[float,float], b: tuple[float,float]) -> float:
    R = 3958.8; p1,p2 = math.radians(a[0]), math.radians(b[0])
    dphi = math.radians(b[0]-a[0]); dl = math.radians(b[1]-a[1])
    h = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(h))
def travel_miles(team: str, opponent_arena_team: str | None) -> float:
    if team not in ARENAS or opponent_arena_team not in ARENAS: return 0.0
    return haversine_mi(ARENAS[opponent_arena_team], ARENAS[team])
