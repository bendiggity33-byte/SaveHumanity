"""Probability models for the expanded sports coverage (2026-12-29).

Session arena/04912d8c league expansion: NHL, soccer, tennis, golf, MMA,
cricket, boxing, rugby. Registry of which leagues map to which model and
feed lives in ``league_registry.py``; this module is only the pure math.

Discipline mirrors ``category_models.py``:

* Pure functions, standard library only, deterministic (no RNG at all —
  every model here is closed-form or an exact finite recursion).
* A model returns ``None`` when a required input is missing/invalid.
  Callers must treat ``None`` as "no model opinion" (gates fail closed);
  never substitute a guessed 0.5.
* Structural honesty per sport, because forcing every sport into the
  NBA-shaped "expected margin / sd" box would fabricate precision:
  soccer and regulation hockey are goal-count (Poisson) sports with a
  real draw outcome; tennis is a point→game→set→match hierarchy; golf
  is a many-player field (not a duel); MMA/boxing are duels with a
  small but real draw mass; cricket chases are runs-needed vs balls-left
  problems. Each function's docstring states its simplifications.
"""
from __future__ import annotations

import math
from functools import lru_cache

# ---------------------------------------------------------------------------
# Numeric helpers (own copy via erf/erfc, same rationale as category_models)
# ---------------------------------------------------------------------------

def _clip01(p: float) -> float:
    return min(1.0, max(0.0, float(p)))


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _poisson_pmf(k: int, lam: float) -> float:
    if lam < 0 or k < 0:
        return 0.0
    if lam == 0:
        return 1.0 if k == 0 else 0.0
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1))


def _goal_grid(lam: float) -> tuple[list[float], int]:
    """PMF grid truncated where the remaining tail is < 1e-12 (documented)."""
    top = max(10, int(lam * 4 + 10))
    top = min(top, 40)
    return [_poisson_pmf(k, lam) for k in range(top + 1)], top


# ---------------------------------------------------------------------------
# SOCCER — independent-Poisson 1X2 (home / draw / away)
# ---------------------------------------------------------------------------

def soccer_probs(lambda_home: float | None, lambda_away: float | None) -> dict | None:
    """P(home win / draw / away win) from expected goals (xG or goals rate).

    Independent Poisson scoreline model — the standard first model for
    soccer, and the only honest shape here because Kalshi soccer GAME
    markets are three-legged (home, away, TIE; verified in the demo DB
    2026-12-29, e.g. KXBUNDESLIGAGAME events). Independence ignores the
    well-known low-score correlation (Dixon-Coles rho); that refinement
    needs fitted rho per league and is deliberately not invented here.

    Returns None if either lambda is missing or negative.
    """
    if lambda_home is None or lambda_away is None:
        return None
    lh, la = float(lambda_home), float(lambda_away)
    if lh < 0 or la < 0:
        return None
    ph, kh = _goal_grid(lh)
    pa, ka = _goal_grid(la)
    p_home = p_draw = p_away = 0.0
    for i, x in enumerate(ph):
        for j, y in enumerate(pa):
            w = x * y
            if i > j:
                p_home += w
            elif i == j:
                p_draw += w
            else:
                p_away += w
    total = p_home + p_draw + p_away
    if total <= 0:
        return None
    # Normalise out the truncated tail mass (documented; < 1e-9 at the grid
    # sizes above for any realistic scoring rate).
    return {
        "home": _clip01(p_home / total),
        "draw": _clip01(p_draw / total),
        "away": _clip01(p_away / total),
        "lambda_home": lh,
        "lambda_away": la,
    }


# ---------------------------------------------------------------------------
# HOCKEY (NHL) — Poisson regulation + overtime resolution
# ---------------------------------------------------------------------------

def hockey_probs(lambda_home: float | None, lambda_away: float | None, *,
                 ot_home_win_prob: float = 0.5) -> dict | None:
    """P(home / away win) for an NHL moneyline (overtime decides ties).

    Regulation goals are independent Poisson; a regulation tie goes to
    overtime/shootout, won by the home side with probability
    ``ot_home_win_prob`` (default 0.5, venue-neutral — callers with a
    measured home OT edge may pass it; it is never fitted here). There is
    no draw outcome in an NHL moneyline, so the returned probabilities
    sum to 1 over the two sides. ``regulation_tie`` reports the raw
    tied-after-regulation mass for diagnostics.
    """
    if lambda_home is None or lambda_away is None:
        return None
    lh, la = float(lambda_home), float(lambda_away)
    ot = float(ot_home_win_prob)
    if lh < 0 or la < 0 or not (0.0 <= ot <= 1.0):
        return None
    reg = soccer_probs(lh, la)
    if reg is None:
        return None
    p_home = reg["home"] + reg["draw"] * ot
    p_away = reg["away"] + reg["draw"] * (1.0 - ot)
    return {
        "home": _clip01(p_home),
        "away": _clip01(p_away),
        "regulation_tie": reg["draw"],
        "lambda_home": lh,
        "lambda_away": la,
        "ot_home_win_prob": ot,
    }


# ---------------------------------------------------------------------------
# RUGBY (union/league) — Normal margin with an integer draw band
# ---------------------------------------------------------------------------

# Documented default: rugby union winning-margin sd is roughly 13-15
# points in the literature (flagged VERIFY against any graded sample
# before research use beyond illustration).
DEFAULT_RUGBY_MARGIN_SD = 14.0


def rugby_probs(expected_margin: float | None, *,
                margin_sd: float = DEFAULT_RUGBY_MARGIN_SD) -> dict | None:
    """P(home win / draw / away win) from an expected point margin.

    Margin ~ Normal(expected_margin, margin_sd); because rugby scores
    are integers, a draw is exactly margin == 0, approximated with the
    continuity band (-0.5, +0.5]. Returns None on missing/invalid sd.
    Note: some competitions resolve knockout draws in extra time — if
    the traded market is win-including-extra-time, fold ``draw`` into
    the sides with a caller-supplied split instead of using it raw.
    """
    if expected_margin is None:
        return None
    mu, sd = float(expected_margin), float(margin_sd)
    if sd <= 0:
        return None
    p_home = 1.0 - _norm_cdf((0.5 - mu) / sd)
    p_away = _norm_cdf((-0.5 - mu) / sd)
    return {
        "home": _clip01(p_home),
        "draw": _clip01(1.0 - p_home - p_away),
        "away": _clip01(p_away),
        "expected_margin": mu,
        "margin_sd": sd,
    }


# ---------------------------------------------------------------------------
# CRICKET (T20/ODI chase) — Normal remaining-runs approximation
# ---------------------------------------------------------------------------

# Per-ball outcome sd (runs) for limited-overs cricket is roughly
# 1.3-1.5; 1.4 is the documented default (flagged VERIFY).
DEFAULT_CRICKET_PER_BALL_SD = 1.4


def cricket_chase_probs(runs_to_win: int | None, balls_remaining: int | None,
                        wickets_in_hand: int | None, *,
                        expected_runs_per_ball: float | None,
                        per_ball_sd: float = DEFAULT_CRICKET_PER_BALL_SD) -> dict | None:
    """P(chasing side wins / ties / loses) mid-chase in limited overs.

    ``runs_to_win`` is the runs still needed to WIN the match (target
    minus current score, so 1 means scores level = tie); the tie outcome
    is finishing exactly one run short. Remaining runs are modelled as
    Normal(mu = rate * balls, sigma = per_ball_sd * sqrt(balls)),
    inflated as wickets fall (sigma *= 1 + 0.15 * (10 - wickets) / 10:
    fewer wickets left means higher variance and lower effective rate —
    the rate input must already be the caller's wicket-conditioned
    expectation; the inflation only widens the spread, it does not move
    the mean). Continuity correction at the win/tie boundary.

    Returns None when any input is missing/out of range.
    """
    if runs_to_win is None or balls_remaining is None or wickets_in_hand is None \
            or expected_runs_per_ball is None:
        return None
    need, balls, wk = int(runs_to_win), int(balls_remaining), int(wickets_in_hand)
    rate, sd_ball = float(expected_runs_per_ball), float(per_ball_sd)
    if need < 1 or balls <= 0 or not (1 <= wk <= 10) or rate < 0 or sd_ball <= 0:
        return None
    mu = rate * balls
    sigma = sd_ball * math.sqrt(balls) * (1.0 + 0.15 * (10 - wk) / 10.0)
    if sigma <= 0:
        return None
    if need == 1:
        # One run wins; finishing on exactly scores-level is the tie.
        p_win = 1.0 - _norm_cdf((0.5 - mu) / sigma)
        p_tie = _norm_cdf((0.5 - mu) / sigma) - _norm_cdf((-0.5 - mu) / sigma)
    else:
        p_win = 1.0 - _norm_cdf(((need - 0.5) - mu) / sigma)
        p_tie = _norm_cdf(((need - 0.5) - mu) / sigma) \
            - _norm_cdf(((need - 1.5) - mu) / sigma)
    p_win = _clip01(p_win)
    p_tie = _clip01(p_tie)
    return {
        "p_chase_win": p_win,
        "p_tie": p_tie,
        "p_chase_loss": _clip01(1.0 - p_win - p_tie),
        "expected_remaining_runs": round(mu, 3),
        "sigma_remaining_runs": round(sigma, 3),
    }


# ---------------------------------------------------------------------------
# TENNIS — point -> game -> set -> match (exact recursion)
# ---------------------------------------------------------------------------

def _tennis_game_prob(p: float) -> float:
    """P(win game) at constant point-win prob p, deuce included."""
    q = 1.0 - p
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    win_no_deuce = p ** 4 * (1.0 + 4 * q + 10 * q * q)
    reach_deuce = 20 * (p ** 3) * (q ** 3)
    from_deuce = (p * p) / (p * p + q * q)
    return win_no_deuce + reach_deuce * from_deuce


def tennis_probs(p_point_a: float | None, *, best_of: int = 3,
                 final_set_tiebreak: bool = True) -> dict | None:
    """{a_match, a_set, a_game} from player A's per-point win probability.

    Exact recursion under the documented simplification that the point
    probability is constant (no serve/return split — a serve-aware
    model needs two inputs and per-surface splits, which no feed here
    currently supplies, so this first model states the simplification
    rather than hiding it). Sets are first to 6 games by 2, with a
    tiebreak at 6-6 (first to 7 points by 2) — except that with
    ``final_set_tiebreak=False`` the deciding set plays on without a
    tiebreak, handled by the same margin recursion.

    Returns None unless 0 < p_point_a < 1 and best_of in (1, 3, 5).
    """
    if p_point_a is None:
        return None
    p = float(p_point_a)
    if not (0.0 < p < 1.0) or best_of not in (1, 3, 5):
        return None
    g = _tennis_game_prob(p)

    @lru_cache(maxsize=None)
    def tiebreak(a: int, b: int) -> float:
        if a >= 7 and a - b >= 2:
            return 1.0
        if b >= 7 and b - a >= 2:
            return 0.0
        if a == b and a >= 6:  # deuce-equivalent: win 2 in a row from here
            return (p * p) / (p * p + (1 - p) * (1 - p))
        return p * tiebreak(a + 1, b) + (1 - p) * tiebreak(a, b + 1)

    @lru_cache(maxsize=None)
    def set_prob(a: int, b: int, deciding: bool) -> float:
        if a >= 6 and a - b >= 2:
            return 1.0
        if b >= 6 and b - a >= 2:
            return 0.0
        if a == 6 and b == 6:
            if deciding and not final_set_tiebreak:
                # advantage final set: from 6-6 it is win-by-2 games
                return _game_deuce(g)
            return tiebreak(0, 0)
        return g * set_prob(a + 1, b, deciding) + (1 - g) * set_prob(a, b + 1, deciding)

    def _game_deuce(gp: float) -> float:
        q = 1.0 - gp
        return (gp * gp) / (gp * gp + q * q) if 0.0 < gp < 1.0 else gp

    s = set_prob(0, 0, False)
    sets_needed = best_of // 2 + 1

    @lru_cache(maxsize=None)
    def match_prob(a: int, b: int) -> float:
        if a >= sets_needed:
            return 1.0
        if b >= sets_needed:
            return 0.0
        deciding = (a + b == best_of - 1)
        sp = set_prob(0, 0, deciding) if deciding and not final_set_tiebreak else s
        return sp * match_prob(a + 1, b) + (1 - sp) * match_prob(a, b + 1)

    return {
        "a_match": _clip01(match_prob(0, 0)),
        "a_set": _clip01(s),
        "a_game": _clip01(g),
        "p_point_a": p,
        "best_of": best_of,
    }


# ---------------------------------------------------------------------------
# GOLF — field winner probability (Plackett-Luce first place)
# ---------------------------------------------------------------------------

def golf_winner_probs(ratings: dict[str, float] | None, *,
                      temperature: float = 1.0) -> dict[str, float] | None:
    """P(each golfer wins the tournament) from skill ratings (higher=better).

    Plackett-Luce first-choice probabilities via softmax:
    p_i = exp(rating_i / T) / sum_j exp(rating_j / T). Ratings must be on
    a consistent scale (e.g. strokes-gained per round vs field average);
    the temperature Tfolds that scale choice into one documented number
    (T=1 means "ratings are already log-odds units"). This prices the
    outright-winner market shape (Kalshi field events such as
    KXPGATOUR — "Masters Tournament: Brooks Koepka wins", verified in
    the demo DB) — it is NOT a pairwise model and must not be used as
    one. Returns None on empty/non-finite input or T <= 0.
    """
    if not ratings:
        return None
    temp = float(temperature)
    if temp <= 0:
        return None
    vals: dict[str, float] = {}
    for name, r in ratings.items():
        if r is None:
            return None
        v = float(r)
        if not math.isfinite(v):
            return None
        vals[str(name)] = v
    if not vals:
        return None
    peak = max(vals.values())
    weights = {k: math.exp((v - peak) / temp) for k, v in vals.items()}
    total = sum(weights.values())
    if total <= 0:
        return None
    return {k: _clip01(w / total) for k, w in weights.items()}


# ---------------------------------------------------------------------------
# MMA / BOXING — duel with a draw mass (Elo expectancy split)
# ---------------------------------------------------------------------------

# Documented base draw rates (flagged VERIFY): MMA draws are rare
# (~1-3% of bouts); boxing draws are materially more common (~5-10%).
DEFAULT_DRAW_PROB = {"mma": 0.02, "boxing": 0.08}


def fight_probs(rating_a: float | None, rating_b: float | None, *,
                sport: str = "mma", draw_prob: float | None = None,
                elo_scale: float = 400.0) -> dict | None:
    """P(A wins / draw / B wins) for an MMA or boxing duel from Elo ratings.

    Elo expectancy E_a = 1 / (1 + 10^(-(Ra-Rb)/scale)) is computed on the
    decisive outcomes only, then the decisive mass (1 - draw_prob) is
    split E_a : (1 - E_a). This is a transparent simplification of the
    Davidson three-outcome model (no tied-performance parameter is
    fitted). ``draw_prob`` defaults by sport from DEFAULT_DRAW_PROB;
    pass it explicitly whenever a sanctioning body / ruleset suggests
    otherwise. Returns None on missing ratings or draw_prob outside
    [0, 1).
    """
    if rating_a is None or rating_b is None:
        return None
    ra, rb = float(rating_a), float(rating_b)
    if not (math.isfinite(ra) and math.isfinite(rb)):
        return None
    pd = float(draw_prob) if draw_prob is not None \
        else DEFAULT_DRAW_PROB.get((sport or "mma").lower(), 0.02)
    if not (0.0 <= pd < 1.0) or elo_scale <= 0:
        return None
    e_a = 1.0 / (1.0 + 10.0 ** (-(ra - rb) / float(elo_scale)))
    return {
        "a_win": _clip01((1.0 - pd) * e_a),
        "draw": _clip01(pd),
        "b_win": _clip01((1.0 - pd) * (1.0 - e_a)),
        "elo_expectancy_a": _clip01(e_a),
        "sport": (sport or "mma").lower(),
    }
