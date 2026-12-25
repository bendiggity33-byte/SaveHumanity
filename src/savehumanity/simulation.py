"""Two independent estimators + Monte-Carlo player props.

Estimator A (efficiency): exp_home = (off_h + def_a)/2 + home_adv_pts, margin ~ N(exp_margin, sd)
Estimator B (Elo/logit):  win% -> Elo -> expected margin via inverse logistic on margin_sd.
Home advantage is PINNED to measured home-win rate: adv_pts = sd * logit(home_win_rate) / 1.7 approx
(logistic scale), never freely fitted. Disagreement |pA-pB| is the primary confidence signal.
"""
from __future__ import annotations
import math, random
from dataclasses import dataclass

def norm_cdf(x: float) -> float: return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6); return math.log(p / (1 - p))
def sigmoid(x: float) -> float: return 1 / (1 + math.exp(-max(min(x, 60), -60)))
def winpct_to_elo(w: float) -> float: return 400 * logit(w) / math.log(10) if 0 < w < 1 else 0.0

def pinned_home_advantage_pts(home_win_rate: float, margin_sd: float) -> float:
    # E[margin]=0 & P(win)=home_win_rate under normal => mu = sd * Phi^-1(w). Approx via logit/1.702.
    return margin_sd * logit(home_win_rate) / 1.702

@dataclass
class TeamInput:
    name: str; off_rtg: float; def_rtg: float; pace: float = 100.0
    wins: int = 0; losses: int = 0
    @property
    def win_rate(self) -> float:
        n = self.wins + self.losses
        return (self.wins + 2) / (n + 4) if n else 0.5  # shrunk toward .5
    @property
    def pyth_win_rate(self) -> float:
        # Pythagorean expectation from scoring margin proxy
        if self.def_rtg <= 0: return 0.5
        d = self.off_rtg - self.def_rtg
        return sigmoid(d / 4.0)

def luck_zscore(team: TeamInput) -> float:
    """z of wins vs Pythagorean-expected wins. |z|>2 => team result is noise-dominated."""
    n = team.wins + team.losses
    if n == 0: return 0.0
    p = team.pyth_win_rate
    return (team.wins - n * p) / math.sqrt(max(n * p * (1 - p), 1e-9))

@dataclass
class MatchupEstimate:
    p_home_a: float; p_home_b: float; blend_p_home: float; disagreement: float
    exp_home_pts: float; exp_away_pts: float; exp_margin: float; home_adv_pts: float
    rest_home_days: float; rest_away_days: float; travel_home_mi: float; travel_away_mi: float

def estimate_matchup(home: TeamInput, away: TeamInput, *, margin_sd: float, league_home_win_rate: float,
                     rest_home: float = 2.0, rest_away: float = 2.0,
                     travel_home_mi: float = 0.0, travel_away_mi: float = 0.0,
                     injury_adj_home_pts: float = 0.0, injury_adj_away_pts: float = 0.0) -> MatchupEstimate:
    adv = pinned_home_advantage_pts(league_home_win_rate, margin_sd)
    # Rest/travel adjustments (documented priors, flagged for OOS tuning): B2B ~ -1.5 pts NBA-scale.
    def fatigue(rest_days: float, travel_mi: float) -> float:
        b2b = -1.5 if rest_days <= 1 else 0.0
        three_in_four = -0.8 if rest_days <= 1.34 else 0.0
        travel = -min(travel_mi / 1500.0, 2.0) if travel_mi > 200 else 0.0
        return b2b + travel  # 3-in-4 handled by caller via rest_home/away precomputed penalty add-on
    exp_home = (home.off_rtg + away.def_rtg) / 2 + adv + fatigue(rest_home, travel_home_mi) + injury_adj_home_pts
    exp_away = (away.off_rtg + home.def_rtg) / 2 + fatigue(rest_away, travel_away_mi) + injury_adj_away_pts
    margin = exp_home - exp_away
    p_a = norm_cdf(margin / margin_sd)
    elo_h = winpct_to_elo(home.win_rate) + winpct_to_elo(league_home_win_rate)  # pin HCA in Elo units
    elo_a = winpct_to_elo(away.win_rate)
    p_b = sigmoid((elo_h - elo_a) / 400 * math.log(10) * 1.0)  # reduces to logit diff
    # fatigue also nudges B slightly (independent-ish but schedule is observable fact)
    p_b = sigmoid(logit(p_b) + (fatigue(rest_home, travel_home_mi) - fatigue(rest_away, travel_away_mi)) / margin_sd)
    blend = 0.5 * (p_a + p_b)
    return MatchupEstimate(p_a, p_b, blend, abs(p_a - p_b), exp_home, exp_away, margin, adv,
                           rest_home, rest_away, travel_home_mi, travel_away_mi)

def market_anchor_blend(model_p: float, market_p: float, model_oos_logloss: float, market_oos_logloss: float) -> tuple[float, float]:
    """Inverse-logloss weights. Returns (blended, weight_on_model)."""
    def w(ll: float) -> float: return 1.0 / max(ll, 0.05)
    wm = w(model_oos_logloss) / (w(model_oos_logloss) + w(market_oos_logloss))
    return wm * model_p + (1 - wm) * market_p, wm

# ---- Player props Monte Carlo ----
def player_points_mc(mean_pts: float, sd_pts: float, minutes_mean: float, minutes_sd: float,
                     n: int = 5000, rng: random.Random | None = None) -> list[float]:
    rng = rng or random.Random(0)
    out = []
    for _ in range(n):
        mins = max(0.0, rng.gauss(minutes_mean, minutes_sd))
        rate = mean_pts / minutes_mean if minutes_mean > 0 else 0.0
        out.append(max(0.0, rng.gauss(rate * mins, sd_pts * (mins / minutes_mean if minutes_mean else 1) ** 0.5)))
    return out

def over_prob(samples: list[float], line: float) -> float:
    return sum(1 for s in samples if s > line) / max(len(samples), 1)

def gaussian_copula_joint(p_list: list[float], rho: float, n: int = 20000, seed: int = 7) -> float:
    """Joint P(all over) under equicorrelated Gaussian copula with measured rho."""
    if not p_list: return 0.0
    if len(p_list) == 1: return p_list[0]
    rng = random.Random(seed)
    # Cholesky of equicorrelation matrix
    k = len(p_list)
    L = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1):
            s = rho if i != j else 1.0
            v = s - sum(L[i][m] * L[j][m] for m in range(j))
            L[i][j] = math.sqrt(max(v, 0.0)) if i == j else (v / L[j][j] if L[j][j] != 0 else 0.0)
    from statistics import NormalDist
    nd = NormalDist()
    thresh = [nd.inv_cdf(min(max(p, 1e-9), 1 - 1e-9)) for p in p_list]
    hits = 0
    for _ in range(n):
        z = [rng.gauss(0, 1) for _ in range(k)]
        x = [sum(L[i][m] * z[m] for m in range(k)) for i in range(k)]
        if all(x[i] < thresh[i] for i in range(k)): hits += 1
    return hits / n

def naive_product(p_list: list[float]) -> float:
    out = 1.0
    for p in p_list: out *= p
    return out

def injury_adjustment(out_players: list[dict], roster_minutes: list[dict]) -> dict:
    """Redistribute injured players' minutes to teammates by usage share (simple, documented).

    out_players/roster_minutes items: {name, minutes, pts_per_game, usage}
    Returns {adj_pts_for_team (expected team points change, negative), minutes_by_player, win_prob_swing_hint_pts}.
    Replacement production assumed 85% of per-minute scoring of the absent player (bench falloff prior).
    """
    if not out_players: return {"adj_pts": 0.0, "minutes_by_player": {r["name"]: r.get("minutes", 0) for r in roster_minutes}}
    out_names = {p["name"] for p in out_players}
    freed = sum(p.get("minutes", 0) for p in out_players)
    lost_pts = sum(p.get("pts_per_game", 0) for p in out_players)
    bench = [r for r in roster_minutes if r["name"] not in out_names]
    total_usage = sum(r.get("usage", 1.0) for r in bench) or 1.0
    minutes = {r["name"]: r.get("minutes", 0) for r in roster_minutes}
    for p in out_players: minutes[p["name"]] = 0.0
    for r in bench:
        minutes[r["name"]] = r.get("minutes", 0) + freed * (r.get("usage", 1.0) / total_usage)
    replacement_pts = lost_pts * 0.85 * 0.6  # teammates absorb ~60% visually; 85% efficiency haircut
    adj = -(lost_pts - replacement_pts)
    return {"adj_pts": adj, "minutes_by_player": minutes, "freed_minutes": freed,
            "win_prob_swing_hint_pts": adj}

def quarter_winprob_path(exp_margin: float, margin_sd: float, quarters: int = 4) -> list[float]:
    """P(home ahead) after each quarter assuming margin accrues linearly, sd scales sqrt(t)."""
    return [norm_cdf((exp_margin * (i + 1) / quarters) / (margin_sd * math.sqrt((i + 1) / quarters)))
            for i in range(quarters)]
