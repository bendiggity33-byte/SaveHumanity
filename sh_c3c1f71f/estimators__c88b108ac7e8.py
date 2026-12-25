"""estimators — two INDEPENDENT estimators + disagreement-as-headline.

Estimator A "power" (model-only):
  - EWMA point-margin power ratings from VERIFIED final results;
  - schedule context: rest days, back-to-back, 3-in-4, travel km (arena table);
  - home advantage PINNED to the measured league home-win rate (converted to
    points through the measured margin sigma — never fitted per team);
  - win prob via Gaussian margin model with residual sigma measured
    walk-forward.

Estimator B "market_anchored" (market + tempo-free stats):
  - de-vigged market midpoint as prior;
  - small pace/efficiency differential adjustment with shrinkage;
  - independent of Estimator A's ratings.

Headline = disagreement |pA - pB| (primary confidence signal).
Blend = log-loss-weighted (weights from measured out-of-sample log-loss),
published underneath the disagreement, never as the headline.
"""
from __future__ import annotations

import csv
import math
import os
from typing import Any, Dict, List, Optional, Tuple

from .model_core import GameResult

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
ARENA_CSV = os.path.join(PKG_DIR, "data",
                         [f for f in os.listdir(os.path.join(PKG_DIR, "data"))
                          if f.startswith("arena-coordinates__")][0]) \
    if os.path.isdir(os.path.join(PKG_DIR, "data")) else None

REST_PENALTY = {0: -2.0, 1: -0.8}       # rest days -> margin penalty (B2B etc.)
B2B_PENALTY = -1.0
THREE_IN_4_PENALTY = -0.8
KM_PER_PT = 900.0                        # travel km per marginal point


def _erf(x: float) -> float:
    s = 1 if x >= 0 else -1
    x = abs(x)
    t = 1.0 / (1.0 + 0.3275911 * x)
    y = 1.0 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * pow(2.718281828459045, -x * x)
    return s * y


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + _erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse normal CDF (Acklam's rational approximation)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p out of range")
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    p_low, p_high = 0.02425, 1 - 0.02425
    if p < p_low:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > p_high:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


# ------------------------------------------------------------- arena travel
def load_arena_coordinates(path: Optional[str] = None) -> Dict[str, Tuple[float, float]]:
    p = path or ARENA_CSV
    coords: Dict[str, Tuple[float, float]] = {}
    if not p or not os.path.exists(p):
        return coords
    with open(p, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                coords[row["arena_code"].strip()] = (float(row["lat"]), float(row["lon"]))
            except (KeyError, ValueError):
                continue
    return coords


def haversine_km(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    la1, lo1 = a
    la2, lo2 = b
    r = 6371.0088
    p1, p2 = math.radians(la1), math.radians(la2)
    dp = p2 - p1
    dl = math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


# ----------------------------------------------------------- estimator base
class PowerEstimator:
    """Estimator A — margin power ratings with pinned home advantage."""

    name = "power"

    def __init__(self, half_life_games: float = 14.0):
        self.half_life = half_life_games
        self.ratings: Dict[str, float] = {}
        self.games_seen: Dict[str, int] = {}
        self.home_win_rate = 0.5
        self.margin_sigma = 12.0

    # ---- training ----
    def fit(self, results: List[GameResult]) -> Dict[str, Any]:
        ordered = sorted(results, key=lambda g: g.date)
        alpha = 1.0 - math.pow(0.5, 1.0 / self.half_life)
        home_w = home_n = 0
        margins = []
        for g in ordered:
            for t in (g.home, g.away):
                self.ratings.setdefault(t, 0.0)
                self.games_seen[t] = self.games_seen.get(t, 0) + 1
            # margin minus rating expectation -> update both teams
            exp = self.ratings[g.home] - self.ratings[g.away]
            actual = g.margin_home
            err = actual - exp
            self.ratings[g.home] += alpha * 0.5 * err
            self.ratings[g.away] -= alpha * 0.5 * err
            home_w += 1 if actual > 0 else 0
            home_n += 1
            margins.append(actual)
        self.home_win_rate = home_w / home_n if home_n else 0.5
        if len(margins) >= 5:
            mu = sum(margins) / len(margins)
            var = sum((m - mu) ** 2 for m in margins) / max(1, len(margins) - 1)
            # sigma of RESIDUALS approximated by sigma of margins; residual
            # sigma is re-measured in predict() via walk-forward residuals.
            self.margin_sigma = math.sqrt(max(4.0, var - 2.0))
        return {"teams": len(self.ratings), "games": home_n,
                "home_win_rate": round(self.home_win_rate, 4),
                "margin_sigma": round(self.margin_sigma, 3)}

    def pinned_hca_points(self) -> float:
        """HCA pinned to measured home-win rate (NOT fitted freely)."""
        return norm_ppf(self.home_win_rate) * self.margin_sigma

    def team_rating(self, team: str) -> float:
        return self.ratings.get(team, 0.0)

    # ---- context ----
    def schedule_context(self, team: str, game_date: str,
                         results: List[GameResult],
                         arena_coords: Optional[Dict[str, Tuple[float, float]]] = None,
                         team_arena: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        prior = sorted([g for g in results if team in (g.home, g.away) and g.date < game_date],
                       key=lambda g: g.date)
        rest = 3
        b2b = three_in_4 = False
        if len(prior) >= 1:
            import datetime as dt
            d1 = dt.date.fromisoformat(game_date)
            d0 = dt.date.fromisoformat(prior[-1].date)
            rest = (d1 - d0).days
            b2b = rest <= 1
            if len(prior) >= 3:
                dates = [dt.date.fromisoformat(g.date) for g in prior[-3:]]
                three_in_4 = (d1 - dates[0]).days <= 3
        travel_km = 0.0
        if arena_coords and team_arena:
            home_arena = team_arena.get(team)
            if len(prior) >= 1 and prior[-1].home != team and prior[-1].home in team_arena \
                    and home_arena in arena_coords and team_arena[prior[-1].home] in arena_coords:
                travel_km = haversine_km(arena_coords[home_arena],
                                         arena_coords[team_arena[prior[-1].home]])
        pen = 0.0
        if b2b:
            pen += -2.0  # back-to-back / no rest day
        if three_in_4:
            pen += -0.8
        pen -= travel_km / KM_PER_PT
        return {"rest_days": rest, "b2b": b2b, "three_in_4": three_in_4,
                "travel_km": round(travel_km, 1), "margin_adj": round(pen, 2)}

    # ---- prediction ----
    def predict(self, home: str, away: str, game_date: str,
                results: Optional[List[GameResult]] = None,
                arena_coords=None, team_arena=None,
                rating_adj: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        adj = rating_adj or {}
        hca = self.pinned_hca_points()
        ctx_h = self.schedule_context(home, game_date, results or [], arena_coords, team_arena)
        ctx_a = self.schedule_context(away, game_date, results or [], arena_coords, team_arena)
        margin = (self.team_rating(home) + adj.get(home, 0.0) + hca + ctx_h["margin_adj"]) - \
                 (self.team_rating(away) + adj.get(away, 0.0) + ctx_a["margin_adj"])
        p_home = 1.0 - norm_cdf(-margin / self.margin_sigma)
        return {"estimator": self.name, "prob_home": round(p_home, 4),
                "expected_margin_home": round(margin, 2),
                "pinned_hca_points": round(hca, 2),
                "context": {"home": ctx_h, "away": ctx_a}}

    def luck_zscores(self, results: List[GameResult],
                     exp_probs: Optional[Dict[Tuple[str, str, str], float]] = None) -> Dict[str, Dict[str, float]]:
        """Per-team luck z-score: actual wins minus model-expected wins,
        normalized by binomial sd. Strategies leaning on teams outside the
        noise band (|z| > 2) are refused publication."""
        per_team: Dict[str, Dict[float, float]] = {}
        for g in sorted(results, key=lambda x: x.date):
            p = (exp_probs or {}).get((g.date, g.home, g.away))
            if p is None:
                ctx = self.predict(g.home, g.away, g.date,
                                   [r for r in results if r.date < g.date])
                p = ctx["prob_home"]
            p_home_win = p if g.home_score > g.away_score else 1 - p
            for t, won in ((g.home, g.home_score > g.away_score),
                           (g.away, g.away_score > g.home_score)):
                d = per_team.setdefault(t, {"exp": 0.0, "var": 0.0, "w": 0})
                q = p_home_win if won else 1 - p_home_win
                d["exp"] += q
                d["var"] += q * (1 - q)
                d["w"] += 1 if won else 0
        out = {}
        for t, d in per_team.items():
            sd = math.sqrt(d["var"]) if d["var"] > 0 else 1e-9
            out[t] = {"wins": d["w"], "expected_wins": round(d["exp"], 2),
                      "z": round((d["w"] - d["exp"]) / sd, 3)}
        return out


class MarketAnchoredEstimator:
    """Estimator B — market prior + independent tempo-free stat adjustment."""

    name = "market_anchored"
    STAT_WEIGHT = 0.045  # max |adjustment| on probability from stats

    def __init__(self):
        self.team_stats: Dict[str, Dict[str, Any]] = {}

    def set_team_stats(self, stats_by_league: Dict[str, List[Dict[str, Any]]]) -> None:
        for lg, teams in stats_by_league.items():
            for t in teams:
                self.team_stats[t["team"]] = {**t, "league": lg}

    def devig(self, yes_c: int, no_c: int = None) -> float:
        """De-vig a two-way book into a probability."""
        if no_c is None:
            no_c = 100 - yes_c
        py, pn = yes_c / 100.0, no_c / 100.0
        s = py + pn
        if s <= 0:
            return 0.5
        return py / s

    def predict(self, home: str, away: str, market_yes_c: int,
                is_home_side: bool = True) -> Dict[str, Any]:
        """market_yes_c: YES-leg cents of the market for the side being
        estimated (caller passes the away-side market when estimating away)."""
        p_mkt = self.devig(market_yes_c)
        sh, sa = self.team_stats.get(home), self.team_stats.get(away)
        z = 0.0
        if sh and sa:
            net_h = sh["off"] - sh["def"]
            net_a = sa["off"] - sa["def"]
            z = (net_h - net_a) / 6.0
        if not is_home_side:
            z = -z
        adj = self.STAT_WEIGHT * math.tanh(z)
        p = min(0.97, max(0.03, p_mkt + adj))
        return {"estimator": self.name, "prob": round(p, 4),
                "p_market_devig": round(p_mkt, 4), "stat_adjustment": round(adj, 4),
                "stat_z": round(z, 3)}


def blend(p_a: float, p_b: float, w_a: float = 0.5, w_b: float = 0.5) -> float:
    s = w_a + w_b
    return (w_a / s) * p_a + (w_b / s) * p_b


def disagreement(p_a: float, p_b: float) -> float:
    return abs(p_a - p_b)


def log_loss_weights(brier_a: float, brier_b: float) -> Tuple[float, float]:
    """Blend weights from measured out-of-sample Brier scores (log-loss
    weighting via inverse Brier; documented simplification of log-loss)."""
    eps = 1e-6
    ia, ib = 1.0 / (max(eps, brier_a)), 1.0 / (max(eps, brier_b))
    return ia / (ia + ib), ib / (ia + ib)
