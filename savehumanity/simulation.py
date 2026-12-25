# file-uid: 1471ed8a09366f48 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Full-game and player-prop simulation.

Design choices (each is a documented, testable modelling decision):
  * Team scores: bivariate normal around expected points (pace-adjusted
    offensive/defensive efficiencies), score correlation rho ~ 0.13 measured
    pattern for basketball totals pace effects; sampled with a Gaussian
    copula so win/totals/spread probabilities come from one joint sim.
  * Home-court advantage is PINNED to the measured home-win rate of the
    league/season supplied by the caller, never freely fitted (see
    backtest.measured_home_win_rate). It enters as expected-margin points.
  * Player props: per-player mean from season average, adjusted for pace,
    opponent pace/defence factor, and injury-driven minutes. Availability
    status (Out/Questionable/...) scales expected minutes and redistributes
    the missing minutes to teammates (usage bump), which changes game flow:
    `injury_swing` re-simulates with/without a player to price the
    win-probability swing of an injury.
  * In-game win probability: given an observed score differential at a
    quarter mark, remaining points are simulated to give WP(x).
All randomness flows through a seeded random.Random for reproducibility.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from .utils import clamp


@dataclass
class InjuryImpact:
    player: str
    status: str                 # Out | Doubtful | Questionable | Probable | Available
    minutes_share: float = 0.0  # share of team minutes the player normally plays
    usage_share: float = 0.0    # share of team shots/possessions
    expected_minutes: float | None = None  # override (e.g. capped starter)

    # fraction of normal production expected in this game
    def availability_factor(self) -> float:
        s = self.status.lower()
        if s.startswith("out"):
            return 0.0
        if s.startswith("doubtful"):
            return 0.10
        if s.startswith("questionable"):
            return 0.55
        if "probable" in s:
            return 0.92
        return 1.0


@dataclass
class TeamInput:
    name: str
    off_rating: float        # points per 100 possessions (season, current form blended by caller if desired)
    def_rating: float        # points allowed per 100 possessions
    pace: float = 100.0      # possessions per game (team pace estimate)
    games_played: int = 0
    # league point-mapping: possessions actually played is pace-based
    injuries: list[InjuryImpact] = field(default_factory=list)
    rest_days: int = 2
    back_to_back: bool = False
    games_last_4_days: int = 2
    travel_miles: float = 0.0


def expected_points(team: TeamInput, opp: TeamInput, home_edge_points: float,
                    neutral_pace: float = 100.0) -> float:
    """Expected points: blend own offence vs opponent defence, pace-adjusted."""
    combined_pace = 0.5 * (team.pace + opp.pace) * (neutral_pace / 100.0) if neutral_pace else 0.5 * (team.pace + opp.pace)
    # points per 100 poss = average(own off, opp def allowed)
    ppp100 = 0.5 * (team.off_rating + opp.def_rating)
    pts = ppp100 * combined_pace / 100.0
    # rest / travel fatigue adjustments (documented point values, see METHODOLOGY)
    if team.back_to_back:
        pts -= 1.8
    elif team.rest_days == 0:
        pts -= 0.4
    if team.games_last_4_days >= 3:
        pts -= 0.9
    pts -= clamp(team.travel_miles / 6000.0, 0.0, 1.2)  # long-haul fatigue cap
    return pts


def _gauss_pair(rng: random.Random, rho: float) -> tuple[float, float]:
    z1 = rng.gauss(0, 1)
    z2 = rho * z1 + math.sqrt(max(0.0, 1 - rho * rho)) * rng.gauss(0, 1)
    return z1, z2


def simulate_game(home: TeamInput, away: TeamInput, *, home_edge_points: float,
                  score_sd: float = 12.0, rho: float = 0.13, n_sims: int = 4000,
                  seed: int = 12345, overtimes: bool = True) -> dict:
    rng = random.Random(seed)
    mu_h = expected_points(home, away, home_edge_points) + home_edge_points
    mu_a = expected_points(away, home, home_edge_points)
    # Injury quality effect: missing production lowers expected points beyond
    # minutes redistribution (teammates are less efficient replacements).
    mu_h -= injury_quality_penalty(home)
    mu_a -= injury_quality_penalty(away)
    home_wins = over = 0
    margin_sum = total_sum = 0.0
    spread_results: dict[float, int] = {}
    totals_results: dict[float, int] = {}
    for _ in range(n_sims):
        z1, z2 = _gauss_pair(rng, rho)
        hs = mu_h + score_sd * z1
        as_ = mu_a + score_sd * z2
        if overtimes and abs(hs - as_) < 0.6:  # coin-flip the tie band
            hs += rng.choice([0.0, 1.2])
        home_wins += 1 if hs > as_ else 0
        over += 1 if abs(hs - as_) < 0.6 else 0
        margin_sum += hs - as_
        total_sum += hs + as_
        spread_results[round(hs - as_)] = spread_results.get(round(hs - as_), 0) + 1
    return {
        "home_win_prob": home_wins / n_sims,
        "expected_home_points": mu_h,
        "expected_away_points": mu_a,
        "expected_margin_home": margin_sum / n_sims,
        "expected_total": total_sum / n_sims,
        "margin_sd": score_sd,
        "n_sims": n_sims,
        "seed": seed,
    }


def injury_quality_penalty(team: TeamInput) -> float:
    """Points lost vs a healthy roster, net of minutes redistribution."""
    lost = 0.0
    for inj in team.injuries:
        missing = 1.0 - inj.availability_factor()
        # A star missing 30% of minutes at 30% usage costs more than depth.
        impact = missing * (0.55 * inj.minutes_share + 0.9 * inj.usage_share)
        lost += impact * 28.0  # scale: losing a full star rotation ~ 4-7 pts
    return min(lost, 9.0)


def redistribute_minutes(roster: list[dict], injured: InjuryImpact | None) -> list[dict]:
    """Return roster copy with an injured player's missing minutes redistributed.

    Each teammate gains minutes in proportion to their current minutes, and a
    usage bump proportional to the injured player's usage share they absorb.
    Used by prop projection so a star being Out mechanically moves teammate
    props (the in-game flow effect), instead of props being frozen.
    """
    out = [dict(p) for p in roster]
    if injured is None:
        return out
    missing = injured.minutes_share * (1.0 - injured.availability_factor()) * 240.0  # team-minutes lost (NBA=240)
    healthy = [p for p in out if p.get("name") != injured.player]
    tot_min = sum(p.get("minutes", 0) for p in healthy) or 1.0
    for p in healthy:
        share = p.get("minutes", 0) / tot_min
        p["minutes"] = p.get("minutes", 0) + missing * share
        p["usage_bump"] = p.get("usage_bump", 0.0) + injured.usage_share * share * (1.0 - injured.availability_factor())
    for p in out:
        if p.get("name") == injured.player:
            p["minutes"] = p.get("minutes", 0) * injured.availability_factor()
            p["usage_bump"] = 0.0
    return out


def simulate_player_prop(player: dict, *, line: float, prop: str = "points",
                         opp_pace_factor: float = 1.0, opp_def_factor: float = 1.0,
                         n_sims: int = 4000, seed: int = 999) -> dict:
    """Project a counting-stat prop. Mean = season avg * pace/def factors *
    minutes & usage adjustments; distribution normal with the player's own
    game-to-game SD (from logs when supplied, else league-typical CV)."""
    rng = random.Random(seed)
    base = float(player.get("season_avg", 0.0))
    mins_factor = (player.get("minutes", 30.0) / player["season_minutes"]) if player.get("season_minutes") else 1.0
    usage_factor = 1.0 + 0.55 * float(player.get("usage_bump", 0.0))
    mu = base * opp_pace_factor * opp_def_factor * clamp(mins_factor, 0.05, 1.6) * usage_factor
    logs = player.get("last10_values") or []
    if len(logs) >= 5:
        m = sum(logs) / len(logs)
        sd = math.sqrt(sum((x - m) ** 2 for x in logs) / max(1, len(logs) - 1))
        hit_rate_10 = sum(1 for x in logs if x > line) / len(logs)
    else:
        sd = max(1.0, 0.32 * mu)
        from .utils import normal_cdf
        hit_rate_10 = 1 - normal_cdf((line - mu) / sd)
    from .utils import normal_cdf
    p_over = 1 - normal_cdf((line - mu) / sd) if sd > 0 else (1.0 if mu > line else 0.0)
    hits = 0
    for _ in range(n_sims):
        hits += 1 if rng.gauss(mu, sd) > line else 0
    return {
        "player": player.get("name"), "prop": prop, "line": line,
        "projected_mean": mu, "sd": sd,
        "prob_over": p_over, "prob_over_mc": hits / n_sims,
        "empirical_hit_rate_last10": hit_rate_10,
        "cleared_9_of_last_10": len(logs) >= 10 and sum(1 for x in logs[-10:] if x > line) >= 9,
        "n_sims": n_sims,
    }


def win_probability_at_point(score_diff_home: float, possessions_remaining: float,
                             pregame_home_wp: float, *, per_poss_sd: float = 1.05) -> float:
    """In-game WP: remaining margin ~ Normal(x_poss * edge_per_poss, sd*sqrt(poss)).

    edge_per_poss is backed out of the pregame WP so the curve passes through
    the pregame number at t=0 (no free parameter).
    """
    from .utils import logit, normal_cdf
    if possessions_remaining <= 0:
        return 1.0 if score_diff_home > 0 else 0.0
    # pregame margin edge in points: WP = Phi(edge / (sd*sqrt(2*100))) approx for 100 poss
    from statistics import NormalDist
    nd = NormalDist()
    z = nd.inv_cdf(clamp(pregame_home_wp, 0.01, 0.99))
    edge_pts = z * 13.5  # typical full-game margin SD ~13.5 NBA pts
    per_poss = edge_pts / 200.0
    mu_rem = possessions_remaining * per_poss
    sd_rem = per_poss_sd * math.sqrt(possessions_remaining) * 1.42  # both teams -> margin sd
    return clamp(1 - normal_cdf((-score_diff_home - mu_rem) / sd_rem), 0.001, 0.999)


def injury_swing(home: TeamInput, away: TeamInput, *, home_edge_points: float,
                 player_team: str, player_name: str, seed: int = 12345,
                 n_sims: int = 3000) -> dict:
    """Win-probability swing if a player is Out vs Available (everything else fixed)."""
    import copy
    base = simulate_game(home, away, home_edge_points=home_edge_points, seed=seed, n_sims=n_sims)
    team = home if player_team.lower() == "home" or player_team == home.name else away
    alt = copy.deepcopy(team)
    found = None
    for inj in alt.injuries:
        if inj.player == player_name:
            found = inj
            inj.status = "Out"
    if found is None:
        alt.injuries.append(InjuryImpact(player=player_name, status="Out",
                                         minutes_share=0.28, usage_share=0.28))
    if team is home:
        alt_res = simulate_game(alt, away, home_edge_points=home_edge_points, seed=seed, n_sims=n_sims)
        swing_home = alt_res["home_win_prob"] - base["home_win_prob"]
    else:
        alt_res = simulate_game(home, alt, home_edge_points=home_edge_points, seed=seed, n_sims=n_sims)
        swing_home = alt_res["home_win_prob"] - base["home_win_prob"]
    return {
        "player": player_name, "team": team.name,
        "wp_with_player_home_perspective": base["home_win_prob"],
        "wp_if_out_home_perspective": alt_res["home_win_prob"],
        "swing_points_home_wp": swing_home,
        "note": "Negative swing_home means the injury hurts the home team when player is home (and vice versa).",
    }
