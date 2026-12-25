"""Core statistics: pinned home-court, luck z-score, rest/travel, scoring rules.

UID: core_stats__sh999739317a472127  (namespace savehumanity-v1; see FILE_MANIFEST)
Pure stdlib. All formulas are documented in docs/HYPOTHESIS_AND_SCIENTIFIC_METHOD--*.md
"""
from __future__ import annotations
import math
from datetime import datetime, timezone
from statistics import NormalDist

_N = NormalDist()
EPS = 1e-9

def parse_ts(s):
    if isinstance(s, datetime):
        return s if s.tzinfo else s.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(s).replace("Z", "+00:00"))

def norm_cdf(x): return _N.cdf(x)
def norm_ppf(p):
    p = min(max(p, 1e-9), 1 - 1e-9)
    return _N.inv_cdf(p)
def logit(p):
    p = min(max(p, 1e-9), 1 - 1e-9)
    return math.log(p / (1 - p))
def sigmoid(x): return 1 / (1 + math.exp(-max(min(x, 60), -60)))
def clip(x, lo, hi): return max(lo, min(hi, x))

def log_loss(p, y):
    p = clip(p, 1e-6, 1 - 1e-6)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))

def brier(p, y): return (p - y) ** 2

def blend_by_logloss(p_model, p_market, ll_model, ll_market):
    """Market-anchored prior: weight inversely to measured out-of-sample log-loss.
    Lower loss -> higher weight. Returns (blended_p, w_model)."""
    wm = 1.0 / max(ll_model, EPS); wk = 1.0 / max(ll_market, EPS)
    w = wm / (wm + wk)
    return w * p_model + (1 - w) * p_market, w

def pinned_hca_points(home_win_rate, margin_sd):
    """Pin HCA to the MEASURED home-win rate (never fit freely).
    p_home = Phi(HCA / sigma_margin)  =>  HCA = sigma * Phi^{-1}(p_home)."""
    return margin_sd * norm_ppf(home_win_rate)

def pythagorean_expected_wins(point_diff_per_game, games, exponent=13.5, avg_points=110.0):
    """Expected wins from point differential (Pythagorean, NBA exponent ~13.5)."""
    # convert avg point diff to expected win pct via ratio of (pf,pa)
    pf = avg_points + point_diff_per_game / 2
    pa = avg_points - point_diff_per_game / 2
    pa = max(pa, 1.0)
    pct = (pf ** exponent) / (pf ** exponent + pa ** exponent)
    return pct * games, pct

def luck_z(actual_wins, expected_wins, games):
    """Luck as z-score: how far actual wins sit from Pythagorean expectation,
    in units of the binomial sd sqrt(n*p*(1-p)). |z|>1.96 ~= outside noise band."""
    if games <= 0: return 0.0
    p = clip(expected_wins / games, 0.01, 0.99)
    sd = math.sqrt(games * p * (1 - p))
    return (actual_wins - expected_wins) / sd if sd > 0 else 0.0

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1); dl = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(min(1.0, math.sqrt(a)))

# Arena-coordinate table (NBA). Source to verify per-arena:
# https://en.wikipedia.org/wiki/List_of_National_Basketball_Association_arenas
# Coordinates are arena locations (approx to ~0.02 deg). FLAGGED FOR REVIEW:
# verify each pin before using travel distance for staking (see limitations doc).
ARENA_COORDS = {
    "ATL": (33.7573, -84.3964), "BOS": (42.3662, -71.0621), "BKN": (40.6826, -73.9754),
    "CHA": (35.2251, -80.8436), "CHI": (41.8725, -87.6740), "CLE": (41.4965, -81.6883),
    "DAL": (32.7905, -96.8103), "DEN": (39.7487, -105.0077), "DET": (42.3410, -83.0553),
    "GSW": (37.7680, -122.3877), "HOU": (29.7508, -95.3621), "IND": (39.7639, -86.1555),
    "LAC": (33.9417, -118.3418), "LAL": (34.0430, -118.2673), "MEM": (35.1382, -90.0506),
    "MIA": (25.7814, -80.1796), "MIL": (43.0451, -87.9174), "MIN": (44.9795, -93.2762),
    "NOP": (29.9492, -90.0821), "NYK": (40.7505, -73.9934), "NY": (40.7505, -73.9934),
    "OKC": (35.4634, -97.5151), "ORL": (28.5392, -81.3839), "PHI": (39.9012, -75.1721),
    "PHX": (33.4457, -112.0712), "POR": (45.5316, -122.6668), "SAC": (38.5802, -121.4997),
    "SAS": (29.4273, -98.5730), "SA": (29.4273, -98.5730), "TOR": (43.6435, -79.3791),
    "UTA": (40.7683, -111.9011), "WAS": (38.8981, -77.0209),
}

def rest_features(game_times_iso, idx):
    """From the official schedule: days rest, back-to-back, 3-in-4 for the team
    whose game list is game_times_iso with the target game at position idx."""
    times = sorted(parse_ts(t) for t in game_times_iso)
    if idx < 0 or idx >= len(times): raise IndexError("idx out of range")
    t = times[idx]
    prev = times[idx-1] if idx > 0 else None
    days_rest = (t - prev).total_seconds() / 86400 if prev else None
    # calendar-day difference (NBA convention): B2B if previous game previous calendar day
    is_b2b = bool(prev and (t.date() - prev.date()).days == 1)
    # 3-in-4: >=3 games in the 4-calendar-day window ending today (inclusive)
    in_window = [x for x in times if 0 <= (t.date() - x.date()).days <= 3]
    is_3in4 = len(in_window) >= 3
    return {"days_rest": days_rest, "is_back_to_back": is_b2b, "is_3_in_4": is_3in4, "games_last_4d": len(in_window)}

def travel_km(prev_abbr, abbr):
    if prev_abbr not in ARENA_COORDS or abbr not in ARENA_COORDS: return None
    return haversine_km(*ARENA_COORDS[prev_abbr], *ARENA_COORDS[abbr])

def binomial_p_two_sided(k, n, p0=0.5):
    """Exact two-sided binomial p-value (for ROI>breakeven style tests)."""
    if n == 0: return 1.0
    def pmf(i): return math.comb(n, i) * (p0**i) * ((1-p0)**(n-i))
    obs = pmf(k)
    return min(1.0, sum(pmf(i) for i in range(n+1) if pmf(i) <= obs + 1e-15))

def pearson(xs, ys):
    n = len(xs)
    if n < 3 or len(ys) != n: return 0.0
    mx = sum(xs)/n; my = sum(ys)/n
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return num/den if den > 0 else 0.0
