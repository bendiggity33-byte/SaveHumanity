"""Two independent estimators + market prior (logical: estimators.py).

Headline confidence = DISAGREEMENT between estimator A and B.
The blend is printed underneath, never as the headline number alone.

A: Elo ratings from results (expanding window, chronological).
B: Opponent-unadjusted points-for/against regression (simple, independent
   of Elo path): expected margin from (pf-pa) differentials.
Market prior: blend = w*model + (1-w)*market, w from out-of-sample log-loss
   (weights computed in reporting; here w is an explicit input, default .5).
Home-court is PINNED to the measured home-win rate:
   home_edge_pts solves Phi(edge/sd) = measured_home_win_rate  (no free fit).
Luck z-score per team: (wins - expected_wins)/sqrt(sum p(1-p)).
Rest / back-to-back / 3-in-4 computed from the official schedule dates.
Travel distance: haversine between arena city coordinates (flagged source).
"""
from __future__ import annotations
import math
from datetime import datetime
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg

def Phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))
def PhiInv(p: float) -> float:
    # Acklam approximation
    p = min(max(p, 1e-9), 1 - 1e-9)
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285984469534e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5; r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5]) * q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)

def measured_home_edge_pts(results: list[dict], league: str) -> dict:
    """Pin home edge to measured home-win rate (no free fitting)."""
    lg = [r for r in results if r.get("league") == league and r.get("home_score") is not None and r.get("away_score") is not None]
    if len(lg) < 5:
        return {"home_edge_pts": cfg.LEAGUE[league]["margin_sd"] * PhiInv(cfg.DEFAULT_HOME_WIN_RATE),
                "home_win_rate": cfg.DEFAULT_HOME_WIN_RATE, "n_games": len(lg), "measured": False}
    hw = sum(1 for r in lg if r["home_score"] > r["away_score"]) / len(lg)
    # shrink toward prior with n (Beta(58,42)-style prior strength 20)
    hw_shrunk = (sum(1 for r in lg if r["home_score"] > r["away_score"]) + 20 * cfg.DEFAULT_HOME_WIN_RATE) / (len(lg) + 20)
    return {"home_edge_pts": cfg.LEAGUE[league]["margin_sd"] * PhiInv(hw_shrunk),
            "home_win_rate": hw_shrunk, "raw_home_win_rate": hw, "n_games": len(lg), "measured": True}

def _sorted_results(results, league):
    rs = [r for r in results if r.get("league") == league and r.get("home_score") is not None and r.get("away_score") is not None]
    return sorted(rs, key=lambda r: r.get("date", ""))

class EloEstimator:
    name = "A_elo"
    def predict(self, results, league, home, away) -> dict:
        ratings: dict[str, float] = {}
        edge = measured_home_edge_pts(results, league)["home_edge_pts"]
        sd = cfg.LEAGUE[league]["margin_sd"]
        for r in _sorted_results(results, league):
            h, a = r["home"], r["away"]
            rh, ra = ratings.get(h, 1500.0), ratings.get(a, 1500.0)
            exp_h = 1 / (1 + 10 ** (-((rh - ra + edge) / 25.0)))  # margin-scaled Elo expectancy
            # convert points margin to win share for update
            actual_h = 1.0 if r["home_score"] > r["away_score"] else 0.0
            mov = abs(r["home_score"] - r["away_score"])
            k = cfg.ELO_K * (1 + math.log1p(mov) / 10.0)  # margin multiplier (capped effect)
            ratings[h] = rh + k * (actual_h - exp_h)
            ratings[a] = ra + k * ((1 - actual_h) - (1 - exp_h))
        rh, ra = ratings.get(home, 1500.0), ratings.get(away, 1500.0)
        margin = (rh - ra) / 25.0 + edge  # Elo points -> expected scoring margin (25 pts ~ 1 pt margin scale kept explicit)
        # NOTE scale: (rh-ra) is in Elo units where 100 Elo ~ 4 pts here; divisor makes it conservative.
        margin = (rh - ra) * 0.04 + edge
        return {"estimator": self.name, "expected_margin_home": margin,
                "p_home_win": Phi(margin / sd), "elo_home": rh, "elo_away": ra,
                "n_games": len(_sorted_results(results, league))}

class StatsEstimator:
    """Independent of Elo: expected margin from pf-pa differentials.
    external_diffs (from collectors.recut_team_inputs on the official
    traditional/opponent/advanced pages) overrides the results-derived
    differential per team when present — that is the re-cut input path."""
    name = "B_stats_pfpa"
    def predict(self, results, league, home, away, external_diffs=None) -> dict:
        edge = measured_home_edge_pts(results, league)["home_edge_pts"]
        sd = cfg.LEAGUE[league]["margin_sd"]
        agg: dict[str, dict] = {}
        for r in _sorted_results(results, league):
            for team, pf, pa in ((r["home"], r["home_score"], r["away_score"]),
                                 (r["away"], r["away_score"], r["home_score"])):
                d = agg.setdefault(team, {"pf": 0, "pa": 0, "n": 0})
                d["pf"] += pf; d["pa"] += pa; d["n"] += 1
        def diff(t):
            if external_diffs and t in external_diffs and external_diffs[t] is not None:
                return float(external_diffs[t])
            d = agg.get(t)
            return ((d["pf"] - d["pa"]) / d["n"]) if d and d["n"] else 0.0
        margin = 0.5 * (diff(home) - diff(away)) + edge
        return {"estimator": self.name, "expected_margin_home": margin,
                "p_home_win": Phi(margin / sd),
                "pfpa_home": diff(home), "pfpa_away": diff(away),
                "external_diffs_used": bool(external_diffs),
                "n_games": sum(1 for _ in _sorted_results(results, league))}

def blend_with_market(p_model: float, p_market: float | None, w_model: float = 0.5) -> dict:
    """Market-anchored prior. w_model must come from out-of-sample log-loss."""
    if p_market is None or p_market <= 0 or p_market >= 1:
        return {"p_blended": p_model, "w_model": 1.0, "market_used": False}
    return {"p_blended": w_model * p_model + (1 - w_model) * p_market,
            "w_model": w_model, "market_used": True}

def disagreement(pa: float, pb: float) -> float:
    return abs(pa - pb)

def confidence_from_disagreement(d: float) -> str:
    return "HIGH" if d < 0.05 else ("MEDIUM" if d < 0.12 else "LOW")

def luck_zscores(results, league, p_home_fn=None) -> dict:
    """Per-team luck: (actual wins - expected wins)/sd. |z|>2 = outside noise band."""
    rs = _sorted_results(results, league)
    # expected win prob per game from neutral pfpa diff (independent-ish, disclosed)
    agg: dict[str, dict] = {}
    for r in rs:
        for team, pf, pa in ((r["home"], r["home_score"], r["away_score"]), (r["away"], r["away_score"], r["home_score"])):
            d = agg.setdefault(team, {"pf": 0, "pa": 0, "n": 0}); d["pf"] += pf; d["pa"] += pa; d["n"] += 1
    def diff(t):
        d = agg.get(t); return ((d["pf"] - d["pa"]) / d["n"]) if d and d["n"] else 0.0
    edge = measured_home_edge_pts(results, league)["home_edge_pts"]
    sd = cfg.LEAGUE[league]["margin_sd"]
    out: dict[str, dict] = {}
    for r in rs:
        ph = Phi((0.5 * (diff(r["home"]) - diff(r["away"])) + edge) / sd)
        for team, p_win, won in ((r["home"], ph, r["home_score"] > r["away_score"]),
                                 (r["away"], 1 - ph, r["away_score"] > r["home_score"])):
            d = out.setdefault(team, {"wins": 0, "exp_wins": 0.0, "var": 0.0, "n": 0})
            d["wins"] += 1 if won else 0; d["exp_wins"] += p_win; d["var"] += p_win * (1 - p_win); d["n"] += 1
    for t, d in out.items():
        d["luck_z"] = (d["wins"] - d["exp_wins"]) / math.sqrt(d["var"]) if d["var"] > 0 else 0.0
        d["outside_noise_band"] = abs(d["luck_z"]) > 2.0
    return out

def parse_date(s):
    try: return datetime.fromisoformat(str(s).replace("Z", "+00:00")).date()
    except Exception: return None

def rest_and_travel(schedule: list[dict], team: str, game_date, arenas: dict | None = None) -> dict:
    """Rest days, back-to-back, 3-in-4, and travel miles from prior game (schedule dates)."""
    gd = parse_date(game_date) if not hasattr(game_date, "year") else game_date
    games = []
    for g in schedule:
        if team in (g.get("home"), g.get("away")):
            d = parse_date(g.get("date") or g.get("game_date"))
            if d and gd and d < gd:
                games.append((d, g))
    games.sort(key=lambda x: x[0])
    if not games or gd is None:
        return {"rest_days": None, "back_to_back": False, "three_in_four": False, "travel_miles": None, "n_prior": len(games)}
    last_date, last_g = games[-1]
    rest = (gd - last_date).days - 1  # full days off between games
    b2b = (gd - last_date).days == 1
    in4 = sum(1 for d, _ in games if 0 < (gd - d).days <= 3) + 1
    miles = None
    if arenas:
        def city_of(g):
            other = g.get("away") if g.get("home") == team else g.get("home")
            # venue city = home team's city
            return arenas.get(g.get("home"))
        here, there = city_of(last_g), None
        # current game venue: team is home -> its city; away -> opponent city handled by caller via schedule entry
        cur = next((g for g in schedule if parse_date(g.get("date") or g.get("game_date")) == gd and team in (g.get("home"), g.get("away"))), None)
        if cur: there = arenas.get(cur.get("home"))
        if here and there:
            miles = haversine(here["lat"], here["lon"], there["lat"], there["lon"])
    return {"rest_days": rest, "back_to_back": b2b, "three_in_four": in4 >= 3,
            "games_in_prior_4_days": in4, "travel_miles": miles, "n_prior": len(games)}

def haversine(lat1, lon1, lat2, lon2) -> float:
    R = 3958.8  # miles
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1); dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(min(1.0, math.sqrt(a)))

def injury_adjustment(p_home: float, injuries: list[dict], home: str, away: str, sd_pts: float, league: str) -> dict:
    """Convert injury statuses to margin points. Only EXPLICIT impact fields
    in source data are used; unknown impact -> uncertainty flag, not a guess.
    Synthetic fixture impacts (impact_pts) are honoured but flagged."""
    delta_pts, flags, synthetic = 0.0, [], False
    for inj in injuries:
        pts = inj.get("impact_pts")
        if pts is None:
            flags.append(f"{inj.get('player','?')}: impact not quantified in source — widen uncertainty, no point adjustment")
            continue
        if inj.get("synthetic"): synthetic = True
        sign = 1 if inj.get("team") == away else (-1 if inj.get("team") == home else 0)
        if inj.get("status", "").lower() in ("out", "doubtful"):
            delta_pts += sign * float(pts) * (1.0 if inj.get("status","").lower()=="out" else 0.6)
        elif inj.get("status", "").lower() == "questionable":
            delta_pts += sign * float(pts) * 0.3
            flags.append(f"{inj.get('player','?')} Questionable — partial adjustment, minutes risk remains")
    p_adj = Phi(PhiInv(min(max(p_home,1e-6),1-1e-6)) + delta_pts / sd_pts)
    return {"p_home_adjusted": p_adj, "delta_pts": delta_pts, "flags": flags, "synthetic_impact": synthetic}

def in_game_win_prob(margin_now: float, fraction_remaining: float, full_sd: float) -> float:
    """Win prob swing within a game: remaining variance scales with time left."""
    if fraction_remaining <= 0:
        return 1.0 if margin_now > 0 else 0.0
    rem_sd = full_sd * math.sqrt(max(fraction_remaining, 0.01))
    return Phi(margin_now / rem_sd)
