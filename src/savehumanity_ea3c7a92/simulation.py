"""Two independent estimators + player props + parlays + luck/rest/travel.

Headline confidence = DISAGREEMENT between estimators (never a single blended
rating). The blend is published underneath only.
Home-court advantage is PINNED to the measured league home-win rate:
    HCA_points = sigma_margin * Phi^-1(home_win_rate)
It is never freely fitted.
"""
from __future__ import annotations
import math, random
from dataclasses import dataclass, field

def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

def norm_ppf(p: float) -> float:
    """Acklam's rational approximation (adequate for 1e-4<p<1-1e-4)."""
    if not (0 < p < 1):
        raise ValueError("p in (0,1)")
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

def haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2-lat1), math.radians(lon2-lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(min(1.0, math.sqrt(a)))

def rest_profile(game_dates_indices: list[int], target_index: int) -> dict:
    """game_dates_indices: sorted day-numbers of a team's games. Returns rest days,
    back-to-back flag, and 3-in-4 flag for the game at target_index."""
    if target_index == 0:
        return {"rest_days": None, "back_to_back": False, "three_in_four": False}
    rest = game_dates_indices[target_index] - game_dates_indices[target_index-1] - 1
    window = [d for d in game_dates_indices[max(0, target_index-3):target_index+1]]
    three_in_four = len([d for d in window if game_dates_indices[target_index]-d < 4]) >= 3 and target_index >= 2
    return {"rest_days": rest, "back_to_back": rest == 0, "three_in_four": bool(three_in_four)}

@dataclass
class TeamSeason:
    name: str
    point_diff_per_game: float = 0.0     # estimator A input
    off_rtg: float = 112.0               # pts per 100 poss (estimator B)
    def_rtg: float = 112.0               # pts allowed per 100
    pace: float = 100.0                  # possessions per game
    wins: int = 0
    games: int = 0
    game_days: list = field(default_factory=list)  # day numbers, for rest
    arena_lat: float = 0.0
    arena_lon: float = 0.0
    last_arena_lat: float = 0.0
    last_arena_lon: float = 0.0

@dataclass
class InjuryImpact:
    player: str
    ppg: float = 0.0            # production above replacement baseline proxy
    usage_share: float = 0.0
    minutes_share: float = 0.0  # fraction of a normal game this player plays in scenario
    replacement_factor: float = 0.55  # replacement produces 55% of lost production (measured/config)

def injury_adjusted_expected_scores(home: TeamSeason, away: TeamSeason,
                                     home_injuries: list[InjuryImpact],
                                     away_injuries: list[InjuryImpact],
                                     n_quarters: int = 4, sigma_margin: float = 12.0,
                                     n_sims: int = 4000, seed: int = 42) -> dict:
    """Monte-Carlo game flow. Injuries reduce minutes/production; the lost
    production is only partially replaced. Returns win prob + quarter-by-quarter
    win-probability path so in-game flow impact can be inspected."""
    def exp_scores(t_off, t_def, opp_def, pace, injuries):
        base = pace * ((t_off + opp_def) / 200.0)
        lost = 0.0
        for inj in injuries:
            # full-absence production = ppg (or usage-derived); scaled by minutes missing
            missing_frac = max(0.0, 1.0 - inj.minutes_share)
            lost += inj.ppg * missing_frac * (1.0 - inj.replacement_factor)
        return max(1.0, base - lost / max(1, n_quarters) * 0) - lost  # lost is per-game total
    pace = (home.pace + away.pace) / 2.0
    hs = exp_scores(home.off_rtg, home.def_rtg, away.def_rtg, pace, home_injuries)
    as_ = exp_scores(away.off_rtg, away.def_rtg, home.def_rtg, pace, away_injuries)
    rng = random.Random(seed)
    sig_q = sigma_margin / math.sqrt(max(1, n_quarters)) / math.sqrt(2)  # per-team per-quarter approx
    wins = 0; cum_h = cum_a = 0.0; path = []
    for _ in range(n_sims):
        cum_h = cum_a = 0.0; led = []
        for _q in range(n_quarters):
            cum_h += rng.gauss(hs / n_quarters, sig_q)
            cum_a += rng.gauss(as_ / n_quarters, sig_q)
            led.append(1.0 if cum_h > cum_a else 0.0)
        wins += 1 if cum_h > cum_a else 0
        path.append(led)
    win_path = [round(sum(col)/len(col), 4) for col in zip(*path)] if path else []
    return {"expected_home": round(hs, 3), "expected_away": round(as_, 3),
            "win_prob_mc": round(wins / n_sims, 4), "win_prob_by_quarter": win_path,
            "se": round(math.sqrt(max(1e-9, (wins/n_sims)*(1-wins/n_sims))/n_sims), 4)}

def estimate_game(home: TeamSeason, away: TeamSeason, *, home_win_rate: float,
                  sigma_margin: float = 12.0, sport: str = "basketball",
                  home_injuries=None, away_injuries=None,
                  rest_value_per_day: float = 0.35, travel_km_value: float = 0.001,
                  n_sims: int = 4000, seed: int = 42) -> dict:
    """Returns both estimators, disagreement (HEADLINE), blend, market prior helper inputs."""
    home_injuries = home_injuries or []; away_injuries = away_injuries or []
    # PINNED home court: from measured home-win rate, not fitted.
    hca_points = sigma_margin * norm_ppf(home_win_rate)
    # --- Estimator A: adjusted point differential ---
    # rest/travel adjustments (only if data present)
    adj = 0.0; notes = []
    travel_h = travel_km = 0.0
    if home.last_arena_lat or away.last_arena_lat:
        travel_h = haversine_km(home.last_arena_lat, home.last_arena_lon, home.arena_lat, home.arena_lon) if home.last_arena_lat else 0.0
        travel_a = haversine_km(away.last_arena_lat, away.last_arena_lon, away.arena_lat, away.arena_lon) if away.last_arena_lat else 0.0
        travel_km = travel_a - travel_h
        adj -= travel_km * travel_km_value
        notes.append(f"travel_km_diff(away-home)={travel_km:.0f}")
    rh = rest_profile(home.game_days, len(home.game_days)-1) if home.game_days else {"rest_days": None}
    ra = rest_profile(away.game_days, len(away.game_days)-1) if away.game_days else {"rest_days": None}
    if rh["rest_days"] is not None and ra["rest_days"] is not None:
        adj += (rh["rest_days"] - ra["rest_days"]) * rest_value_per_day
        notes.append(f"rest home={rh['rest_days']}d away={ra['rest_days']}d b2b_home={rh['back_to_back']} b2b_away={ra['back_to_back']} 3in4_home={rh['three_in_four']} 3in4_away={ra['three_in_four']}")
    margin_a = 0.5 * (home.point_diff_per_game - away.point_diff_per_game) + hca_points + adj
    p_a = norm_cdf(margin_a / sigma_margin)
    # --- Estimator B: efficiency + injury-adjusted Monte Carlo game flow ---
    sim = injury_adjusted_expected_scores(home, away, home_injuries, away_injuries,
                                          sigma_margin=sigma_margin, n_sims=n_sims, seed=seed)
    margin_b = (sim["expected_home"] - sim["expected_away"]) + hca_points
    # MC already embeds scores; convert margin-based prob for consistency check:
    p_b_analytic = norm_cdf(margin_b / sigma_margin)
    p_b = sim["win_prob_mc"]
    disagreement = abs(p_a - p_b)
    return {
        "sport": sport, "home": home.name, "away": away.name,
        "hca_points_pinned": round(hca_points, 3), "home_win_rate_measured": home_win_rate,
        "estimator_a_pointdiff": {"margin": round(margin_a, 3), "p_home": round(p_a, 4)},
        "estimator_b_efficiency_mc": {"margin": round(margin_b, 3), "p_home": round(p_b, 4),
                                      "p_home_analytic": round(p_b_analytic, 4), **sim},
        "disagreement_headline": round(disagreement, 4),
        "blend_underneath_only": round((p_a + p_b) / 2, 4),
        "rest_home": rh, "rest_away": ra, "travel_km_diff_away_minus_home": round(travel_km, 1),
        "adjustment_notes": notes,
        "sim_se": sim["se"],
    }

def luck_zscore(actual_wins: int, expected_win_probs: list[float]) -> dict:
    exp_w = sum(expected_win_probs)
    var = sum(p*(1-p) for p in expected_win_probs)
    z = (actual_wins - exp_w) / math.sqrt(var) if var > 0 else 0.0
    return {"actual_wins": actual_wins, "expected_wins": round(exp_w, 2),
            "luck_z": round(z, 3), "outside_noise_band_2sigma": abs(z) >= 2.0,
            "note": "Refuse to publish a strategy leaning on a team with |z|>=2 (outside noise band)."}

def market_anchored_prior(model_p: float, market_p: float,
                          logloss_model_oos: float | None, logloss_market_oos: float | None) -> dict:
    """Weight by measured out-of-sample log-loss (inverse-loss weighting)."""
    if logloss_model_oos and logloss_market_oos and logloss_model_oos > 0 and logloss_market_oos > 0:
        wm = (1/logloss_model_oos) / ((1/logloss_model_oos) + (1/logloss_market_oos))
        calibrated = True
    else:
        wm, calibrated = 0.5, False
    return {"p_prior_blended": round(wm*model_p + (1-wm)*market_p, 4),
            "w_model": round(wm, 4), "calibrated_by_oos_logloss": calibrated,
            "logloss_model_oos": logloss_model_oos, "logloss_market_oos": logloss_market_oos}

def log_loss(probs: list[float], outcomes: list[int]) -> float:
    eps = 1e-12; s = 0.0
    for p, y in zip(probs, outcomes):
        p = min(1-eps, max(eps, p)); s += -(y*math.log(p) + (1-y)*math.log(1-p))
    return s / max(1, len(probs))

def brier(probs, outcomes) -> float:
    return sum((p-y)**2 for p, y in zip(probs, outcomes)) / max(1, len(probs))

# ---------------- player props ----------------
def _mean(xs): return sum(xs)/len(xs) if xs else 0.0
def _sd(xs):
    if len(xs) < 2: return 0.0
    m = _mean(xs); return math.sqrt(sum((x-m)**2 for x in xs)/(len(xs)-1))

def prop_probability(last10: list[float], career_values: list[float], line: float,
                     expected_value: float | None = None) -> dict:
    """P(over line) from measured dispersion (last-10 + career season values),
    optionally centred on a simulation expected value (minutes/injury adjusted)."""
    pooled = last10 + career_values
    mu = expected_value if expected_value is not None else _mean(last10 or pooled)
    sd = _sd(pooled) or _sd(last10) or 1.0
    # continuity: line is typically X.5, prob over = P(stat > line)
    p_over = 1 - norm_cdf((line - mu) / sd)
    streak = sum(1 for v in last10 if v > line)
    return {"p_over": round(p_over, 4), "p_under": round(1-p_over, 4), "mu": round(mu, 3),
            "sd_measured": round(sd, 3), "n_last10": len(last10), "n_career": len(career_values),
            "cleared_in_last10": streak, "is_9_of_last10": streak >= 9 if len(last10) >= 10 else False}

def measured_correlation(xs: list[float], ys: list[float]) -> float:
    n = min(len(xs), len(ys))
    if n < 3: return 0.0
    xs, ys = xs[:n], ys[:n]; mx, my = _mean(xs), _mean(ys)
    cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    vx = sum((x-mx)**2 for x in xs); vy = sum((y-my)**2 for y in ys)
    if vx == 0 or vy == 0: return 0.0
    return max(-0.99, min(0.99, cov / math.sqrt(vx*vy)))

def parlay_price(legs: list[dict], rho_matrix: list[list[float]] | None = None,
                 n_sims: int = 20000, seed: int = 7) -> dict:
    """Price a parlay with measured rho (Gaussian copula MC) AND print naive product.
    legs: [{'p_over':..}] or [{'p':..}]"""
    ps = [float(l.get("p_over", l.get("p"))) for l in legs]
    naive = 1.0
    for p in ps: naive *= p
    if not ps: return {"naive_product": 0.0, "rho_adjusted": 0.0, "legs": ps}
    if rho_matrix is None or len(legs) < 2:
        return {"naive_product": round(naive, 6), "rho_adjusted": round(naive, 6),
                "legs": ps, "note": "independent/single leg"}
    # Cholesky
    import copy
    n = len(ps); L = [[0.0]*n for _ in range(n)]; ok = True
    for i in range(n):
        for j in range(i+1):
            s = sum(L[i][k]*L[j][k] for k in range(j))
            if i == j:
                v = rho_matrix[i][i] - s
                if v <= 0: ok = False; break
                L[i][j] = math.sqrt(v)
            else:
                L[i][j] = (rho_matrix[i][j] - s) / L[j][j] if L[j][j] else 0.0
        if not ok: break
    if not ok:
        return {"naive_product": round(naive, 6), "rho_adjusted": round(naive, 6),
                "legs": ps, "note": "rho matrix not PSD; fell back to naive, flagged"}
    thresholds = [norm_ppf(min(1-1e-9, max(1e-9, p))) for p in ps]
    rng = random.Random(seed); hits = 0
    for _ in range(n_sims):
        z = [rng.gauss(0, 1) for _ in range(n)]
        cz = [sum(L[i][k]*z[k] for k in range(i+1)) for i in range(n)]
        if all(cz[i] < thresholds[i] for i in range(n)): hits += 1
    return {"naive_product": round(naive, 6), "rho_adjusted": round(hits/n_sims, 6),
            "legs": ps, "fair_price_naive_decimal_odds": round(1/naive, 3) if naive else None,
            "fair_price_rho_decimal_odds": round(n_sims/max(1, hits), 3)}
