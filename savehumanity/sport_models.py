"""Sport-specific probability models for the expansion leagues
(session ffb9decc): soccer (Poisson 1X2), head-to-head pairs (tennis /
MMA / boxing Elo), cricket (runs-margin), golf outrights (field softmax).

Discipline mirrors ``category_models``: pure functions, stdlib only, no
network; every frozen default is a documented prior flagged VERIFY for
re-estimation from verified finals; a model returns ``None`` (never a
guessed 0.5) when its required inputs are missing, so the gate layer
fails EDGE/EV closed.  ``market_slate`` consumes the soccer model for
slate-eligible competitions; the remaining models back research-tier
leagues until a sourced ratings feed + separately frozen strategy exist
(see sport_leagues support levels) — their existence must never be read
as an order path.
"""
from __future__ import annotations

import math
import random

from .category_models import poisson_pmf
from .estimators import norm_cdf

EPS = 1e-9

# ---------------------------------------------------------------------------
# SOCCER — independent-Poisson 1X2 with Dixon-Coles low-score correction
# ---------------------------------------------------------------------------

# Frozen priors (VERIFY: re-fit per competition from verified finals).
DIXON_COLES_RHO = -0.03       # DC tau correction strength (lit. ~ -0.04..0)
HOME_GOAL_FACTOR = 1.12       # home attack multiplier vs neutral (slate = 1.0)
LEAGUE_GOALS_FLOOR = 0.05
LEAGUE_GOALS_CAP = 6.0


def _dc_tau(hg: int, ag: int, lam_h: float, lam_a: float, rho: float) -> float:
    if hg == 0 and ag == 0:
        return 1.0 - lam_h * lam_a * rho
    if hg == 1 and ag == 0:
        return 1.0 + lam_a * rho
    if hg == 0 and ag == 1:
        return 1.0 + lam_h * rho
    if hg == 1 and ag == 1:
        return 1.0 - rho
    return 1.0


def poisson_1x2(home_lambda: float | None, away_lambda: float | None, *,
                rho: float = DIXON_COLES_RHO, max_goals: int = 12) -> dict | None:
    """P(home win / draw / away win) under independent Poisson goals with
    the Dixon-Coles tau correction on the four low-score cells.

    Returns None for missing/non-positive lambdas. ``grid_mass`` is the
    probability mass inside the truncated grid (1 - grid_mass is the
    discarded tail; callers/tests use it as the analytic error bound).
    """
    if home_lambda is None or away_lambda is None:
        return None
    lam_h, lam_a = float(home_lambda), float(away_lambda)
    if not (0.0 < lam_h <= 10.0 and 0.0 < lam_a <= 10.0):
        return None
    p_home = p_draw = p_away = 0.0
    for hg in range(max_goals + 1):
        ph = poisson_pmf(hg, lam_h)
        for ag in range(max_goals + 1):
            tau = _dc_tau(hg, ag, lam_h, lam_a, float(rho))
            if tau <= 0:  # degenerate correction: fall back to independence
                tau = 1.0
            p = ph * poisson_pmf(ag, lam_a) * tau
            if hg > ag:
                p_home += p
            elif hg == ag:
                p_draw += p
            else:
                p_away += p
    mass = p_home + p_draw + p_away
    if mass <= 0:
        return None
    return {"p_home": p_home / mass, "p_draw": p_draw / mass,
            "p_away": p_away / mass, "home_lambda": lam_h,
            "away_lambda": lam_a, "rho": float(rho), "grid_mass": mass}


def simulate_poisson_1x2(home_lambda: float, away_lambda: float, *,
                         n_sims: int, seed: int,
                         rho: float = DIXON_COLES_RHO,
                         max_goals: int = 12) -> dict | None:
    """Seeded Monte Carlo of the same 1X2 law (inverse-CDF sampling from
    the truncated Poisson grid), so the SAMPLE_MC gate sees a real sim
    count + standard error instead of an analytic assertion. The draw
    probability is scored like any other outcome."""
    grid = poisson_1x2(home_lambda, away_lambda, rho=rho, max_goals=max_goals)
    if grid is None or n_sims <= 0:
        return None
    lam_h, lam_a = float(home_lambda), float(away_lambda)
    # Per-side goal CDFs (truncated, renormalized exactly as the grid is).
    def _cdf(lam: float) -> list[float]:
        out, acc = [], 0.0
        for g in range(max_goals + 1):
            acc += poisson_pmf(g, lam)
            out.append(acc)
        return [c / acc for c in out]

    cdf_h, cdf_a = _cdf(lam_h), _cdf(lam_a)

    def _draw(cdf: list[float], u: float) -> int:
        lo, hi = 0, len(cdf) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if u <= cdf[mid]:
                hi = mid
            else:
                lo = mid + 1
        return lo

    rng = random.Random(seed)
    counts = {"home": 0, "draw": 0, "away": 0}
    for _ in range(int(n_sims)):
        hg = _draw(cdf_h, rng.random())
        ag = _draw(cdf_a, rng.random())
        # Dixon-Coles dependence is a joint-cell correction; independent
        # sampling cannot express it, so MC frequencies target the rho=0
        # law and the analytic grid (with rho) remains the headline.
        if hg > ag:
            counts["home"] += 1
        elif hg == ag:
            counts["draw"] += 1
        else:
            counts["away"] += 1
    n = float(n_sims)

    def _se(p: float) -> float:
        return math.sqrt(max(p * (1.0 - p), 0.0) / n)

    p_h, p_d, p_a = counts["home"] / n, counts["draw"] / n, counts["away"] / n
    return {"p_home": p_h, "p_draw": p_d, "p_away": p_a,
            "mc_stderr_home": _se(p_h), "mc_stderr_draw": _se(p_d),
            "mc_stderr_away": _se(p_a), "n_sims": int(n_sims),
            "analytic_rho": float(rho), "grid_mass": grid["grid_mass"]}


def _per_game(stats: dict, key: str) -> float | None:
    gp = stats.get("games_played")
    v = stats.get(key)
    if v is None:
        return None
    if gp:
        return float(v) / float(gp)
    return float(v)


def match_lambdas(home_stats: dict, away_stats: dict, *,
                  league_goals_per_game: float | None = None,
                  home_goal_factor: float = HOME_GOAL_FACTOR) -> dict | None:
    """Attack/defense-ratio goal expectations from team_stats-like rows.

    lam_home = avg * (gf_h/avg) * (ga_a/avg) * home_factor, mirrored for
    away (no away discount beyond the home factor). ``avg`` defaults to
    the pooled goals-per-game of the two rows themselves (documented
    small-sample choice; a competition-wide avg from standings is better
    when available and can be passed explicitly). Neutral-venue slate
    pricing passes home_goal_factor=1.0. Returns None without pf/pa.
    """
    gf_h, ga_h = _per_game(home_stats, "points_for"), _per_game(home_stats, "points_against")
    gf_a, ga_a = _per_game(away_stats, "points_for"), _per_game(away_stats, "points_against")
    if None in (gf_h, ga_h, gf_a, ga_a):
        return None
    if gf_h <= 0 or ga_h <= 0 or gf_a <= 0 or ga_a <= 0:
        return None
    avg = float(league_goals_per_game) if league_goals_per_game else (
        (gf_h + ga_h + gf_a + ga_a) / 4.0)
    if avg <= 0:
        return None
    lam_h = avg * (gf_h / avg) * (ga_a / avg) * float(home_goal_factor)
    lam_a = avg * (gf_a / avg) * (ga_h / avg)
    lam_h = min(max(lam_h, LEAGUE_GOALS_FLOOR), LEAGUE_GOALS_CAP)
    lam_a = min(max(lam_a, LEAGUE_GOALS_FLOOR), LEAGUE_GOALS_CAP)
    return {"home_lambda": round(lam_h, 4), "away_lambda": round(lam_a, 4),
            "league_goals_per_game": round(avg, 4),
            "home_goal_factor": float(home_goal_factor)}


# Frozen record-B prior (VERIFY): typical top-flight 1X2 base rates.
SOCCER_BASE_RATES = (0.46, 0.28, 0.26)  # home, draw, away
RECORD_PRIOR_GAMES = 4.0


def record_three_way(home_stats: dict, away_stats: dict) -> dict | None:
    """Estimator B for soccer: W/D/L record rates shrunk toward frozen
    base rates — a different input than estimator A's goals pf/pa.
    Draws are derived as games - wins - losses (Tier-B soccer standings
    store draws in neither wins nor losses). Returns None without a
    usable W/L/G record for BOTH clubs (never guessed)."""
    def rates(t: dict):
        gp = t.get("games_played")
        w, l = t.get("wins"), t.get("losses")
        if not gp or w is None or l is None or float(gp) <= 0:
            return None
        games = float(gp)
        d = max(0.0, games - float(w) - float(l))
        return (float(w), d, float(l), games)

    rh, ra = rates(home_stats or {}), rates(away_stats or {})
    if rh is None or ra is None:
        return None

    def shrunk(r):
        w, d, l, g = r
        denom = g + RECORD_PRIOR_GAMES
        return ((w + RECORD_PRIOR_GAMES * SOCCER_BASE_RATES[0]) / denom,
                (d + RECORD_PRIOR_GAMES * SOCCER_BASE_RATES[1]) / denom,
                (l + RECORD_PRIOR_GAMES * SOCCER_BASE_RATES[2]) / denom)

    sh, sa = shrunk(rh), shrunk(ra)
    # Tilt by shrunk win-rate (draw = half win) difference, then renormalize.
    wp_h = (rh[0] + 0.5 * rh[1] + 2.0) / (rh[3] + 4.0)
    wp_a = (ra[0] + 0.5 * ra[1] + 2.0) / (ra[3] + 4.0)
    tilt = 0.5 * (wp_h - wp_a)
    p_home = min(max(sh[0] + tilt, 0.01), 0.98)
    p_away = min(max(sa[2] - tilt, 0.01), 0.98)
    p_draw = min(max(0.5 * (sh[1] + sa[1]), 0.01), 0.60)
    total = p_home + p_draw + p_away
    return {"p_home": p_home / total, "p_draw": p_draw / total,
            "p_away": p_away / total, "method": "record_rates_shrunk_prior",
            "wp_home": round(wp_h, 4), "wp_away": round(wp_a, 4)}


def three_way_disagreement(pa: dict, pb: dict) -> dict:
    """Max pairwise disagreement across the three outcomes (the honest
    headline when a draw exists: agreement on the winner with wild
    disagreement on the draw is still disagreement)."""
    keys = ("p_home", "p_draw", "p_away")
    diffs = {k: round(abs(float(pa[k]) - float(pb[k])), 4) for k in keys}
    return {"by_outcome": diffs, "max": max(diffs.values())}


def market_implied_3way(ask_home: float | None, ask_away: float | None,
                        ask_draw: float | None) -> dict | None:
    """Vig-normalized implied 1X2 from executable asks (market prior for
    blending only — never an estimator). Kalshi asks ARE probabilities
    (with vig), so the three asks are normalized directly — reciprocals
    would be for decimal odds and would invert the ordering. When no
    draw leg is quoted, the draw residual ``1 - ask_h - ask_a`` is
    floored at 0.02 before normalization and the method string says so.
    Returns None when either team ask is missing/unusable."""
    def prob(ask):
        if ask is None:
            return None
        a = float(ask)
        return a if 0.0 < a < 1.0 else None

    ah, aa = prob(ask_home), prob(ask_away)
    if ah is None or aa is None:
        return None
    ad_given = prob(ask_draw)
    if ad_given is not None:
        ad, method = ad_given, "asks_3way_normalized"
    else:
        ad, method = max(0.02, 1.0 - ah - aa), "asks_2way_draw_residual_floored"
    total = ah + aa + ad
    return {"p_home": ah / total, "p_draw": ad / total, "p_away": aa / total,
            "method": method}


# ---------------------------------------------------------------------------
# HEAD-TO-HEAD PAIRS — Elo (tennis / MMA / boxing; research tier)
# ---------------------------------------------------------------------------

ELO_DIVISOR = 400.0
ELO_DRAW_K = 0.7  # Davidson draw parameter (VERIFY per sport; 0.7 -> ~26% draws at equal ratings)


def elo_win_prob(rating_a: float | None, rating_b: float | None, *,
                 home_advantage_elo: float = 0.0) -> float | None:
    """P(A beats B) from Elo ratings. Neutral-site by default — slate
    pricing has no verified venue. None without both ratings."""
    if rating_a is None or rating_b is None:
        return None
    diff = float(rating_a) - float(rating_b) + float(home_advantage_elo)
    return 1.0 / (1.0 + 10.0 ** (-diff / ELO_DIVISOR))


def elo_three_way(rating_home: float | None, rating_away: float | None, *,
                  home_advantage_elo: float = 0.0,
                  draw_k: float = ELO_DRAW_K) -> dict | None:
    """Davidson (1970) three-outcome Elo. Optional alternate estimator
    for soccer when true Elo ratings exist; the slate's soccer B remains
    record-based until a sourced Elo feed is wired."""
    if rating_home is None or rating_away is None:
        return None
    rh = float(rating_home) + float(home_advantage_elo)
    ra = float(rating_away)
    pi_h = 10.0 ** (rh / ELO_DIVISOR)
    pi_a = 10.0 ** (ra / ELO_DIVISOR)
    pi_d = float(draw_k) * math.sqrt(pi_h * pi_a)
    total = pi_h + pi_d + pi_a
    return {"p_home": pi_h / total, "p_draw": pi_d / total,
            "p_away": pi_a / total, "method": "elo_davidson"}


# ---------------------------------------------------------------------------
# CRICKET — runs-margin Normal (research tier; format-dependent scales)
# ---------------------------------------------------------------------------

# Margin s.d. in runs (VERIFY per competition; T20 chases make the margin
# distribution bimodal — by-wickets wins are not run margins — so this is
# a deliberately crude first model, flagged as such).
CRICKET_MARGIN_SD_RUNS = {"t20": 25.0, "odi": 45.0, "test": 120.0}


def cricket_win_prob(home_stats: dict, away_stats: dict, *,
                     format: str = "t20") -> dict | None:
    """P(home team wins) from per-match runs differential (Normal margin).
    pf/pa are runs scored/conceded per match in team_stats rows. Returns
    None without pf/pa for both teams or an unknown format."""
    sd = CRICKET_MARGIN_SD_RUNS.get((format or "").lower())
    if sd is None:
        return None
    def net(t):
        pf, pa = _per_game(t, "points_for"), _per_game(t, "points_against")
        return None if pf is None or pa is None else pf - pa
    nh, na = net(home_stats or {}), net(away_stats or {})
    if nh is None or na is None:
        return None
    exp_margin = (nh - na) / 2.0
    return {"p_home": norm_cdf(exp_margin / sd),
            "expected_home_run_margin": exp_margin, "sd_runs": sd,
            "format": (format or "").lower()}


# ---------------------------------------------------------------------------
# GOLF — outright field softmax (research tier; never slate-eligible)
# ---------------------------------------------------------------------------

def field_outright_probs(strengths: dict[str, float] | None, *,
                         temperature: float = 1.0) -> dict[str, float] | None:
    """Win probabilities for a tournament field from per-player strength
    scores (higher = stronger; e.g. strokes-gained aggregate or Elo).
    Softmax with the given temperature (score units per logit). Returns
    None with fewer than 2 entrants or non-finite scores — uniformity is
    a legitimate answer only when >= 2 real scores tie."""
    if not strengths or len(strengths) < 2 or temperature <= 0:
        return None
    vals = {}
    for name, s in strengths.items():
        try:
            v = float(s)
        except (TypeError, ValueError):
            return None
        if not math.isfinite(v):
            return None
        vals[str(name)] = v / float(temperature)
    top = max(vals.values())
    weights = {k: math.exp(v - top) for k, v in vals.items()}
    total = sum(weights.values())
    if total <= 0:
        return None
    return {k: w / total for k, w in weights.items()}
