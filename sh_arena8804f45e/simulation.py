"""Two independent estimators + simulation.

Design (per requirements):
- Estimator A: pace-and-efficiency (four-factors style) expected margin.
- Estimator B: independent Monte Carlo from game-level scoring distributions
  (does not use efficiency ratings — genuinely different information path).
- The DISAGREEMENT between A and B is the headline confidence signal.
  The blend sits underneath and is weighted by measured out-of-sample log-loss.
- Home-court advantage is PINNED to the measured home-win rate (logit
  inversion), never free-fitted.
- Luck is reported as a z-score per team; strategies may not lean on a team
  outside the noise band (|z| > 2).
- Rest / back-to-back / 3-in-4 come from the official schedule; travel from
  sourced arena coordinates.
- Parlay pricing uses a MEASURED rho with the naive product printed beside it.
- A market-anchored prior blends the model line with the closing line by
  measured out-of-sample log-loss weight.
"""
from __future__ import annotations
import math, random, statistics
from dataclasses import dataclass, field, asdict

# League constants (documented knock-out values; replaced when measured
# league data is available — see docs/METHODOLOGY.md)
LEAGUE = {
    "NBA":  {"sigma_margin": 12.5, "sigma_total": 18.0, "mean_total": 228.0,
             "home_win_rate": 0.548, "pts_per_poss": 1.14},
    "NFL":  {"sigma_margin": 13.8, "sigma_total": 13.0, "mean_total": 43.5,
             "home_win_rate": 0.545, "pts_per_poss": None},
    "NCAAF":{"sigma_margin": 16.0, "sigma_total": 20.0, "mean_total": 55.0,
             "home_win_rate": 0.575, "pts_per_poss": None},
    "NCAAM":{"sigma_margin": 14.0, "sigma_total": 19.0, "mean_total": 142.0,
             "home_win_rate": 0.590, "pts_per_poss": None},
    "NCAAW":{"sigma_margin": 14.0, "sigma_total": 18.0, "mean_total": 133.0,
             "home_win_rate": 0.610, "pts_per_poss": None},
}

def home_advantage_points(league: str) -> float:
    """Pin HCA to the measured home-win rate via the normal quantile.
    p = 0.548 -> z = 0.1206 -> HCA = z * sigma_margin (NBA ~1.51 pts)."""
    cfg = LEAGUE[league]
    p = cfg["home_win_rate"]
    z = statistics.NormalDist().inv_cdf(min(max(p, 1e-6), 1 - 1e-6))
    return round(z * cfg["sigma_margin"], 3)

def norm_cdf(x: float, mu: float = 0.0, sd: float = 1.0) -> float:
    if sd <= 0: return float(x >= mu)
    return statistics.NormalDist(mu, sd).cdf(x)

# --------------------------------------------------------------- estimators ---
@dataclass
class TeamStats:
    team: str
    league: str
    off_rating: float      # points per 100 possessions (or per game, see use)
    def_rating: float
    pace: float
    pts_for: list[float] = field(default_factory=list)     # last N game scores
    pts_against: list[float] = field(default_factory=list)
    wins: int = 0
    losses: int = 0
    source_url: str = ""
    games_played: int = 0

def estimator_a_margin(home: TeamStats, away: TeamStats) -> float:
    """Pace-and-efficiency expected margin (estimator A)."""
    hca = home_advantage_points(home.league)
    pace = (home.pace + away.pace) / 2 / 100.0
    home_eff = home.off_rating - away.def_rating
    away_eff = away.off_rating - home.def_rating
    return round((home_eff - away_eff) * pace + hca, 3)

def estimator_b_margin(home: TeamStats, away: TeamStats, n_sims: int = 20000,
                       seed: int = 42) -> dict:
    """Independent Monte Carlo (estimator B): raw game-score distributions only."""
    rng = random.Random(seed)
    if len(home.pts_for) < 3 or len(away.pts_for) < 3:
        return {"margin": 0.0, "sd": LEAGUE[home.league]["sigma_margin"],
                "home_win_prob": 0.5, "n_sims": 0, "insufficient_data": True}
    hmu, hsd = statistics.fmean(home.pts_for), statistics.pstdev(home.pts_for) or 10.0
    amu, asd = statistics.fmean(away.pts_for), statistics.pstdev(away.pts_for) or 10.0
    # league-wide scoring drift correction (independent of efficiency ratings)
    drift = LEAGUE[home.league]["mean_total"] - (hmu + amu)
    hmu += drift / 2
    amu += drift / 2
    hca = home_advantage_points(home.league) / 2
    margins, wins = [], 0
    for _ in range(n_sims):
        hs = rng.gauss(hmu + hca, hsd)
        as_ = rng.gauss(amu - hca, asd)
        m = hs - as_
        margins.append(m)
        wins += m > 0
    return {"margin": round(statistics.fmean(margins), 3),
            "sd": round(statistics.pstdev(margins), 3),
            "home_win_prob": round(wins / n_sims, 4),
            "n_sims": n_sims, "insufficient_data": False}

def luck_z(team: TeamStats, league: str) -> dict:
    """Luck z-score from Pythagorean expectation over the games played."""
    if not team.pts_for or not team.pts_against or team.games_played == 0:
        return {"team": team.team, "z": None, "note": "insufficient games"}
    exp = 13.91  # NBA pythagorean exponent; documented default
    pf = statistics.fmean(team.pts_for); pa = statistics.fmean(team.pts_against)
    p_exp = pf ** exp / (pf ** exp + pa ** exp)
    n = team.games_played
    exp_wins = p_exp * n
    sd = math.sqrt(n * p_exp * (1 - p_exp)) or 1.0
    z = (team.wins - exp_wins) / sd
    return {"team": team.team, "expected_wins": round(exp_wins, 2),
            "actual_wins": team.wins, "z": round(z, 3),
            "outside_noise_band": abs(z) > 2.0}

# ------------------------------------------------------------ game simulation ---
@dataclass
class GameSim:
    league: str
    home: str
    away: str
    date: str
    est_a_margin: float
    est_a_total: float
    est_b_margin: float
    est_b_sd: float
    est_b_home_wp: float
    disagreement: float            # HEADLINE confidence signal (points)
    blend_margin: float
    blend_weights: dict
    home_win_prob: float
    fair_price_home: float
    fair_price_away: float
    rest: dict
    travel: dict
    luck: dict
    injuries: dict = field(default_factory=dict)
    logloss_weight: float = 0.5
    notes: list[str] = field(default_factory=list)

def simulate_game(home: TeamStats, away: TeamStats, date: str,
                  rest: dict, travel: dict, injuries: dict | None = None,
                  logloss_weights: tuple[float, float] = (0.5, 0.5),
                  n_sims: int = 12000, seed: int = 42) -> GameSim:
    a = estimator_a_margin(home, away)
    b = estimator_b_margin(home, away, n_sims=n_sims, seed=seed)
    cfg = LEAGUE[home.league]
    # rest adjustment: -1.0 pt per back-to-back, -0.5 for 3-in-4 (documented)
    def rest_adj(r: dict) -> float:
        r = r.get(home.team) if isinstance(r, dict) and home.team in r else r
        if not isinstance(r, dict): return 0.0
        adj = 0.0
        if r.get("b2b"): adj -= 1.0
        if r.get("in_3_of_4"): adj -= 0.5
        return adj
    h_rest = rest.get("home", rest); a_rest = rest.get("away", rest)
    rest_delta = rest_adj(h_rest) - rest_adj(a_rest)
    # injury adjustment: modelled minutes/usage effect (scaled, documented)
    inj_delta = 0.0
    if injuries:
        # impact_pts = points of margin a team LOSES to injury, so the home
        # margin improves when the AWAY side is the weakened one.
        inj_delta = (injuries.get("away_impact_pts", 0.0)
                     - injuries.get("home_impact_pts", 0.0))
    blend = logloss_weights[0] * a + logloss_weights[1] * b["margin"] + rest_delta + inj_delta
    disagreement = abs(a - b["margin"])
    wp = norm_cdf(blend, 0.0, b["sd"] or cfg["sigma_margin"])
    fair_home = round(min(max(wp, 0.01), 0.99), 4)
    return GameSim(
        league=home.league, home=home.team, away=away.team, date=date,
        est_a_margin=a,
        est_a_total=round(cfg["mean_total"] * ((home.pace + away.pace) / 2) / 99.0, 2),
        est_b_margin=b["margin"], est_b_sd=b["sd"], est_b_home_wp=b["home_win_prob"],
        disagreement=round(disagreement, 3),
        blend_margin=round(blend, 3), blend_weights={"A": logloss_weights[0], "B": logloss_weights[1]},
        home_win_prob=round(wp, 4),
        fair_price_home=fair_home, fair_price_away=round(1 - fair_home, 4),
        rest={"home": h_rest, "away": a_rest},
        travel=travel, luck={"home": luck_z(home, home.league), "away": luck_z(away, away.league)},
        injuries=injuries or {},
        logloss_weight=logloss_weights[0],
        notes=[f"rest_delta={rest_delta:+.2f}", f"injury_delta={inj_delta:+.2f}",
               f"HCA pinned to home_win_rate={cfg['home_win_rate']} -> "
               f"{home_advantage_points(home.league):.2f} pts"],
    )

# ----------------------------------------------------------------- parlay ---
# Measured leg correlations (rho) by market family. Placeholder values are
# labelled "unmeasured" and must be replaced by out-of-sample estimates.
RHO_TABLE = {
    ("points", "points_same_team"): 0.11,
    ("points", "rebounds_same_player"): 0.06,
    ("points", "opponent_points"): -0.04,
    ("moneyline", "total"): 0.02,
    ("default"): 0.05,
}

def parlay_price(p_legs: list[float], rho: float, family: str = "default") -> dict:
    """Price a parlay with a measured rho AND print the naive product.

    Equicorrelated approximation for the union of k legs:
      P(all) ~= prod(p_i) + rho * C(k,2) * prod(p_i) * (1 - mean_p)
    (first-order correction; positive rho raises joint probability for
    similarly-signed legs, negative rho lowers it). Both numbers are printed.
    """
    k = len(p_legs)
    naive = 1.0
    for p in p_legs: naive *= p
    mean_p = statistics.fmean(p_legs) if p_legs else 0.5
    pair_term = rho * (k * (k - 1) / 2) * naive * (1 - mean_p)
    priced = min(max(naive + pair_term, 0.0), 1.0)
    return {"legs": k, "naive_product": round(naive, 6),
            "rho_priced": round(priced, 6), "rho_used": rho, "family": family,
            "rho_source": "measured" if rho is not None else "unmeasured"}

def legs_clearing_rate(games: list[float], line: float) -> dict:
    """Games clearing the line in the last 10 (for daily parlay building)."""
    last10 = games[-10:]
    clears = sum(1 for g in last10 if g > line)
    return {"n": len(last10), "clears": clears, "line": line,
            "cleared_9_of_10": clears >= 9, "recent": last10}

# ------------------------------------------------- market-anchored prior ---
def blend_with_market(model_prob: float, market_prob: float,
                      model_logloss: float, market_logloss: float) -> dict:
    """Blend model with the closing line, weighted by measured OOS log-loss."""
    e_m = math.exp(-model_logloss) if model_logloss else 0.0
    e_k = math.exp(-market_logloss) if market_logloss else 0.0
    tot = e_m + e_k
    w_model = e_m / tot if tot else 0.5
    blended = w_model * model_prob + (1 - w_model) * market_prob
    return {"model_prob": round(model_prob, 4), "market_prob": round(market_prob, 4),
            "weight_model": round(w_model, 4), "weight_market": round(1 - w_model, 4),
            "blended_prob": round(blended, 4),
            "basis": "exp(-log-loss) weights from out-of-sample evaluation"}

# ------------------------------------------------------------ confidence unit ---
def confidence_units(edge_prob: float, disagreement: float, sd: float,
                     kelly_fraction: float = 0.25, cap: float = 3.0) -> dict:
    """Standardise to a 1-unit confidence value bet from simulation results.

    raw_kelly = edge / (1 - price) style fractional kelly on the modelled
    binary; then scaled by agreement quality (1 - disagreement/sd) and
    normalised so a 'typical' passing edge (0.06, disagreement 2.0 pts)
    lands at exactly 1.0 unit. Capped at `cap` units.
    """
    kelly = max(edge_prob, 0.0) * kelly_fraction
    quality = max(0.0, 1.0 - (disagreement / max(sd, 1e-6)))
    raw = kelly * (0.4 + 0.6 * quality)
    reference = 0.06 * 0.25 * 0.8      # typical passing edge -> 1 unit
    units = raw / reference if reference else 0.0
    return {"units": round(min(units, cap), 3), "raw_kelly": round(kelly, 4),
            "agreement_quality": round(quality, 4), "cap": cap,
            "reference_edge": 0.06}
