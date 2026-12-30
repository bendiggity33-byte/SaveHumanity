"""Two INDEPENDENT estimators. Their disagreement — not a blended rating —
is the headline confidence signal.

Estimator A (points/Elo-style): expected margin from team point-differential
ratings + home-court advantage PINNED to the measured home-win rate (never
freely fitted). Win prob from the normal margin distribution.

Estimator B (player-rotation): expected team points are built bottom-up from
player projections adjusted for injuries (minutes redistribution), rest,
back-to-backs, 3-in-4 and travel distance. A shared pace factor makes legs
of same-game props/parlays correlated with measured rho.

Luck z-scores flag teams whose win% is far from their Pythagorean
expectation; strategies leaning on teams outside the noise band are refused
at the validation-gate stage.
"""
from __future__ import annotations

import math

# Typical margin standard deviations (points) by league — calibration inputs,
# recorded in pre-registrations; re-estimate from official results when live.
MARGIN_SD = {"NBA": 12.0, "NFL": 13.5, "NCAA Football": 17.0,
             "NCAA Men's Basketball": 11.0, "NCAA Women's Basketball": 13.0,
             # Expansion (arena/145520e3): GOAL-margin SDs. Without these
             # NHL/EPL would fall back to the basketball default 12.0 and
             # every win probability would squash to ~0.50. Values are
             # literature-scale starting points (Poisson goal-diff scale
             # sqrt(lambda_h+lambda_a) ~ 2.4-2.9 for hockey, ~1.6-1.9 for
             # soccer) — flagged VERIFY: measure from stored ESPN finals
             # before treating any NHL/EPL projection as calibrated.
             # Soccer caveat: binary estimators ignore draw mass (see
             # sports_coverage); these SDs serve research projections only.
             "NHL": 2.9, "EPL": 1.9,
             # Soccer aliases (session arena/ff526c15, 2026-12-30): every soccer
             # league that kalshi_markets.LEAGUE_PREFIXES labels would otherwise
             # inherit the 12.0 basketball fallback — the same silent-squash
             # class the NHL/EPL entries exist to prevent. Same VERIFY status
             # and the same caveat: the binary margin estimator ignores draw
             # mass for three-way soccer; these SDs serve research projections.
             "La Liga": 1.9, "Serie A": 1.9, "Serie B": 1.9, "Serie C": 1.9,
             "Bundesliga": 1.9, "Liga MX": 1.9, "Saudi Pro League": 1.9,
             "UAE Pro League": 1.9, "Israeli Premier League": 1.9, "EFL": 1.9,
             "Scottish Premiership": 1.9, "Thai League 1": 1.9, "Botola": 1.9,
             "A-League": 1.9, "Liga Profesional Argentina": 1.9,
             "Liga Portugal": 1.9}
# Pythagorean exponents (literature values; flagged VERIFY in limitations log).
PYTH_EXPONENT = {"NBA": 13.91, "NFL": 2.37, "NCAA Football": 2.36,
                 "NCAA Men's Basketball": 10.0, "NCAA Women's Basketball": 10.0,
                 # Expansion (arena/145520e3): goal-based exponents,
                 # literature-scale, flagged VERIFY as above.
                 "NHL": 2.37, "EPL": 1.9,
                 # Soccer aliases (session arena/ff526c15) — goal-based
                 # exponents, same VERIFY status as the EPL entry above.
                 "La Liga": 1.9, "Serie A": 1.9, "Serie B": 1.9, "Serie C": 1.9,
                 "Bundesliga": 1.9, "Liga MX": 1.9, "Saudi Pro League": 1.9,
                 "UAE Pro League": 1.9, "Israeli Premier League": 1.9, "EFL": 1.9,
                 "Scottish Premiership": 1.9, "Thai League 1": 1.9, "Botola": 1.9,
                 "A-League": 1.9, "Liga Profesional Argentina": 1.9,
                 "Liga Portugal": 1.9}
INJURY_MINUTES_FACTOR = {"OUT": 0.0, "DOUBTFUL": 0.25, "QUESTIONABLE": 0.70,
                         "PROBABLE": 0.95, "ACTIVE": 1.0, "": 1.0}


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Acklam's rational approximation (adequate for 1e-9 < p < 1-1e-9)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0,1)")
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
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
           (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def pinned_home_court_points(home_win_rate: float, league: str) -> float:
    """HCA in points derived from the MEASURED home-win rate:
    P(home win) = Phi(HCA / sd)  =>  HCA = sd * Phi^-1(home_win_rate)."""
    p = min(max(home_win_rate, 0.01), 0.99)
    return MARGIN_SD.get(league, 12.0) * norm_ppf(p)


def estimator_a(home: dict, away: dict, league: str, home_win_rate: float) -> dict:
    """Points-differential estimator. home/away: team_stats-like dicts with
    points_for/points_against per game (or totals + games_played)."""
    def per_game(t, k):
        if t.get("games_played"):
            return float(t.get(k) or 0) / float(t["games_played"])
        return float(t.get(k) or 0)
    home_net = per_game(home, "points_for") - per_game(home, "points_against")
    away_net = per_game(away, "points_for") - per_game(away, "points_against")
    hca = pinned_home_court_points(home_win_rate, league)
    exp_margin = (home_net - away_net) / 2.0 + hca
    sd = MARGIN_SD.get(league, 12.0)
    return {"expected_home_margin": exp_margin,
            "home_win_prob": norm_cdf(exp_margin / sd),
            "hca_points_pinned": hca, "sd": sd}


def pythagorean_expected_wins(team: dict, league: str) -> float:
    pf, pa = float(team.get("points_for") or 0), float(team.get("points_against") or 0)
    n = int(team.get("games_played") or 0)
    if n <= 0 or pf <= 0 or pa <= 0:
        return float(team.get("wins") or 0)
    exp = PYTH_EXPONENT.get(league, 10.0)
    p = (pf ** exp) / (pf ** exp + pa ** exp)
    return p * n


def luck_zscore(team: dict, league: str) -> float:
    """z = (actual_wins - expected_wins) / sqrt(n * p_exp * (1-p_exp))."""
    n = int(team.get("games_played") or 0)
    w = float(team.get("wins") or 0)
    exp_w = pythagorean_expected_wins(team, league)
    if n <= 0:
        return 0.0
    p = min(max(exp_w / n, 0.01), 0.99)
    se = math.sqrt(n * p * (1 - p))
    return (w - exp_w) / se if se > 0 else 0.0


def rest_profile(schedule_dates: list[str], game_date: str) -> dict:
    """Rest/back-to-back/3-in-4 computed from the official schedule dates
    (ISO dates on or before game_date, excluding game_date itself)."""
    from datetime import date
    def parse(s):
        y, m, d = s[:10].split("-")
        return date(int(y), int(m), int(d))
    gd = parse(game_date)
    prior = sorted(parse(s) for s in schedule_dates if parse(s) < gd)
    if not prior:
        return {"days_rest": 3, "back_to_back": False, "three_in_four": False, "games_last_4d": 0}
    days_rest = (gd - prior[-1]).days
    last4 = [d for d in prior if (gd - d).days <= 3]
    return {"days_rest": days_rest,
            "back_to_back": days_rest <= 1,
            "three_in_four": len(last4) >= 2,  # 3rd game in 4 days incl. today
            "games_last_4d": len(last4)}


def fatigue_points(rest: dict, travel_miles: float = 0.0) -> float:
    """Points penalty from rest + travel. Coefficients are documented
    assumptions to be calibrated out-of-sample (flagged for review)."""
    pen = 0.0
    if rest.get("back_to_back"):
        pen += 1.5
    if rest.get("three_in_four"):
        pen += 1.0
    if rest.get("days_rest", 2) >= 3:
        pen -= 0.5  # well-rested bonus (negative penalty)
    if travel_miles > 1000:
        pen += 0.4 * ((travel_miles - 1000) / 1000.0)
    return pen


def haversine_miles(lat1, lon1, lat2, lon2) -> float:
    r = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


REPLACEMENT_EFFICIENCY = 0.85  # absorbed minutes produce at 85% of lost rate (assumption, calibrate OOS)


def adjusted_player_minutes(players: list[dict], injuries: dict[str, str]) -> list[dict]:
    """Redistribute minutes lost to injury across healthy teammates.

    Healthy players absorb the lost minutes share but produce points at
    REPLACEMENT_EFFICIENCY of the lost per-minute rate, so a star OUT
    genuinely lowers expected team points (win-prob swing > 0).

    players: [{player_id, team, season_ppg, minutes_share}]
    injuries: {player_id or name: status}
    Returns copies with `adj_minutes_share` and `adj_expected_points`."""
    out = []
    lost_share_by_team: dict[str, float] = {}
    lost_points_by_team: dict[str, float] = {}
    for p in players:
        status = (injuries.get(p["player_id"]) or injuries.get(p["name"]) or "").upper()
        factor = INJURY_MINUTES_FACTOR.get(status, 1.0)
        share = float(p.get("minutes_share") or 0)
        lost_share_by_team[p["team"]] = lost_share_by_team.get(p["team"], 0.0) + share * (1 - factor)
        lost_points_by_team[p["team"]] = lost_points_by_team.get(p["team"], 0.0) + float(p.get("season_ppg") or 0) * (1 - factor)
        out.append({**p, "injury_status": status,
                    "adj_minutes_share": share * factor,
                    "_factor": factor})
    healthy_share = {}
    for p in out:
        if p["_factor"] >= 0.95:
            healthy_share[p["team"]] = healthy_share.get(p["team"], 0.0) + p["adj_minutes_share"]
    for p in out:
        ppg = float(p.get("season_ppg") or 0)
        if p["_factor"] >= 0.95:
            hs = healthy_share.get(p["team"], 0.0)
            weight = (p["adj_minutes_share"] / hs) if hs > 0 else 0.0
            p["adj_minutes_share"] = p["adj_minutes_share"] + lost_share_by_team[p["team"]] * weight
            absorbed = lost_points_by_team[p["team"]] * weight * REPLACEMENT_EFFICIENCY
            p["adj_expected_points"] = ppg + absorbed
        else:
            p["adj_expected_points"] = ppg * p["_factor"]
        p.pop("_factor", None)
    return out


def estimator_b_expected_points(team_players: list[dict], base_team_ppg: float) -> float:
    """Bottom-up expected points: roster sum rescaled to team baseline so
    partial rosters still anchor to measured team scoring level."""
    roster_sum = sum(p.get("adj_expected_points", float(p.get("season_ppg") or 0))
                     for p in team_players)
    coverage = sum(float(p.get("minutes_share") or 0) for p in team_players)
    if roster_sum <= 0:
        return base_team_ppg
    if coverage >= 0.95:
        return roster_sum
    # rescale uncovered share at team-average rate
    return roster_sum + (1 - coverage) * base_team_ppg


# ---------------------------------------------------------------------------
# Estimator C (session sh_4b843912, 2026-12-28): Pythagorean win%-logit.
# A third, deliberately different functional form: A is LINEAR in per-game
# point differential; C maps the Pythagorean win% (PF/PA through the league
# exponent — a sharply nonlinear transform) through a logit with home-court
# pinned to the measured home-win rate, exactly as A's HCA is pinned. B is
# the genuinely independent leg (player-level rotations); A and C share
# PF/PA inputs, so A-vs-C agreement is weaker evidence than B-vs-either —
# stated plainly so the three-way disagreement is never oversold.
# WINPCT_LOGIT_SLOPE is a literature-scale prior (a 0.30 Pythagorean-win%
# gap ≈ 0.9 logit ≈ 79% at a neutral site before HCA), flagged VERIFY in
# LIMITATIONS; calibration harness (simulation.calibration_report) judges
# it out-of-sample as verified finals accumulate. Emitting strategies are
# unchanged: C is logged for research/calibration only.
WINPCT_LOGIT_SLOPE = 3.0  # VERIFY: re-fit on verified finals when n allows


def _pyth_win_pct(team: dict, league: str) -> float:
    n = int(team.get("games_played") or 0)
    if n > 0:
        return min(max(pythagorean_expected_wins(team, league) / n, 0.01), 0.99)
    w, l = float(team.get("wins") or 0), float(team.get("losses") or 0)
    return min(max(w / (w + l), 0.01), 0.99) if (w + l) > 0 else 0.5


def estimator_c_winpct_logit(home: dict, away: dict, league: str,
                             home_win_rate: float) -> dict:
    """Home-win probability from Pythagorean win%-logit (see block above)."""
    p_h = min(max(home_win_rate, 0.01), 0.99)
    hca_logit = math.log(p_h / (1.0 - p_h))
    diff = _pyth_win_pct(home, league) - _pyth_win_pct(away, league)
    logit = hca_logit + WINPCT_LOGIT_SLOPE * diff
    prob = 1.0 / (1.0 + math.exp(-logit))
    sd = MARGIN_SD.get(league, 12.0)
    return {"home_win_prob": min(max(prob, 0.001), 0.999),
            "pyth_win_pct_home": _pyth_win_pct(home, league),
            "pyth_win_pct_away": _pyth_win_pct(away, league),
            "hca_logit_pinned": hca_logit, "winpct_diff": diff,
            "margin_equivalent_points": sd * norm_ppf(min(max(prob, 0.001), 0.999))}


def three_way_disagreement(p_a: float, p_b: float, p_c: float | None) -> dict:
    """Pairwise disagreement summary. max_pairwise is the headline: with
    three estimators, confidence requires ALL pairs to agree, not just the
    legacy A-B pair. Returns legacy_ab too for continuity."""
    out = {"ab": round(abs(p_a - p_b), 4), "ac": None, "bc": None,
           "max_pairwise": round(abs(p_a - p_b), 4), "mean": None}
    vals = [p_a, p_b]
    if p_c is not None:
        out["ac"] = round(abs(p_a - p_c), 4)
        out["bc"] = round(abs(p_b - p_c), 4)
        vals.append(p_c)
        out["max_pairwise"] = round(max(abs(x - y) for x in vals for y in vals), 4)
    out["mean"] = round(sum(vals) / len(vals), 4)
    return out
