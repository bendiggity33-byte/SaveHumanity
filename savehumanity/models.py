"""Two independent probability estimators + parlay copula pricing.

The headline confidence signal is the **disagreement** between two
independently-built estimators — never a single blended rating:

  Estimator A — Margin model (closed form).
      Expected scores from season points-for/against vs league mean;
      margin ~ Normal(expected_margin, league_margin_sd);
      P(win) = Phi(expected_margin / sd).
      Home-court is **pinned** to the measured home-win rate:
      HCA_points = sd * Phi^{-1}(measured_home_win_rate), i.e. the edge a
      perfectly-average team needs to reproduce the observed home-win rate.
      It is never freely fitted per-game.

  Estimator B — Possession/drive Monte Carlo (simulation).
      Basketball: simulate possessions; each possession's points drawn from
      the shooting profile (2PM/3PM/FTM probabilities -> points).
      Football: simulate drives; each drive ends TD / FG / miss (no score).
      Different input cut + different machinery from A on purpose, so their
      disagreement is a real confidence signal.

Market-anchored prior: the final *published projection* blends the model
with the closing/market line, weighted by measured out-of-sample log-loss
(``logloss_blend_weights``). The blend is shown underneath the disagreement
headline, never instead of it.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from statistics import NormalDist

_ND = NormalDist()


def phi(z: float) -> float:
    return _ND.cdf(z)


def phi_inv(p: float) -> float:
    p = min(max(p, 1e-9), 1 - 1e-9)
    return _ND.inv_cdf(p)


def pinned_home_court_points(margin_sd: float, measured_home_win_rate: float) -> float:
    """Home advantage (points) implied by the *measured* home-win rate."""
    rate = min(max(measured_home_win_rate, 0.5001), 0.85)
    return margin_sd * phi_inv(rate)


@dataclass(frozen=True)
class TeamSeason:
    name: str
    games: int
    points_for_per_game: float
    points_against_per_game: float
    # Shooting profile for Estimator B (per-possession outcome probs sum ~1)
    p_two_pt_make: float = 0.0
    p_three_pt_make: float = 0.0
    p_free_throw_trip_pts: float = 0.0  # expected FT points per possession
    possessions_per_game: float = 100.0
    # Football drive profile
    drives_per_game: float = 11.0
    p_td_per_drive: float = 0.0
    p_fg_per_drive: float = 0.0

    @property
    def differential_per_game(self) -> float:
        return self.points_for_per_game - self.points_against_per_game


@dataclass(frozen=True)
class LeagueContext:
    mean_points_per_game: float
    margin_sd: float
    measured_home_win_rate: float
    home_win_rate_method: str = ""  # how the rate was measured (provenance)


# ---------------------------------------------------------------------------
# Estimator A — margin model
# ---------------------------------------------------------------------------
def estimator_a_margin(home: TeamSeason, away: TeamSeason,
                       league: LeagueContext) -> dict:
    lg = league.mean_points_per_game
    # Venue-neutral expected scores (average of own offence vs opp defence).
    exp_home_neutral = (home.points_for_per_game + away.points_against_per_game) / 2.0
    exp_away_neutral = (away.points_for_per_game + home.points_against_per_game) / 2.0
    # Pace/tempo normalisation toward league scoring environment.
    tempo = (exp_home_neutral + exp_away_neutral) / (2.0 * lg) if lg else 1.0
    exp_home_neutral *= 1.0  # keep explicit: neutral split has no venue term yet
    hca = pinned_home_court_points(league.margin_sd, league.measured_home_win_rate)
    exp_home = exp_home_neutral + hca / 2.0 + (hca / 2.0) * 0  # HCA to margin below
    exp_margin = (exp_home_neutral - exp_away_neutral) + hca
    p_home = phi(exp_margin / league.margin_sd)
    _ = tempo, exp_home
    return {
        "estimator": "A_margin_closed_form",
        "expected_home_score": round(exp_home_neutral + hca / 2, 3),
        "expected_away_score": round(exp_away_neutral - hca / 2, 3),
        "expected_margin_home": round(exp_margin, 3),
        "home_court_points_pinned": round(hca, 3),
        "p_home": p_home,
        "inputs": {"home": home.name, "away": away.name,
                   "league_mean": lg, "margin_sd": league.margin_sd,
                   "measured_home_win_rate": league.measured_home_win_rate},
    }


def luck_z_scores(results: list[dict], league: LeagueContext) -> dict[str, float]:
    """Per-team 'luck' z-score: wins above expectation from point margin.

    results rows: {home, away, home_score, away_score} (verified finals only).
    z = (actual_wins - sum p_i) / sqrt(sum p_i (1-p_i)) with p_i from the
    observed margin via the league sd (no venue fit). |z|>2 ≈ outside the
    noise band: strategies leaning on such a team are refused by the gates.
    """
    stats: dict[str, dict] = {}

    def bump(team: str, won: float, p: float) -> None:
        s = stats.setdefault(team, {"actual": 0.0, "expected": 0.0, "var": 0.0})
        s["actual"] += won
        s["expected"] += p
        s["var"] += p * (1 - p)

    for r in results:
        margin = r["home_score"] - r["away_score"]
        p_home = phi(margin / league.margin_sd)  # ex-post strength proxy
        # Ex-ante would use pre-game ratings; margin-implied p is the
        # documented, reproducible choice for a luck diagnostic.
        bump(r["home"], 1.0 if margin > 0 else 0.0, p_home)
        bump(r["away"], 1.0 if margin < 0 else 0.0, 1 - p_home)
    out: dict[str, float] = {}
    for team, s in stats.items():
        sd = math.sqrt(s["var"]) or 1.0
        out[team] = round((s["actual"] - s["expected"]) / sd, 3)
    return out


# ---------------------------------------------------------------------------
# Estimator B — Monte Carlo possessions / drives
# ---------------------------------------------------------------------------
def _possession_points(team: TeamSeason, rng: random.Random,
                       ev_scale: float = 1.0) -> float:
    """Points on one basketball possession from the shooting profile.

    ``ev_scale`` rescales outcome probabilities so the team's expected
    points/possession matches its strength-adjusted target (own offence vs
    opponent defence). Without this, Estimator B would ignore team
    strength entirely — the scale makes B a genuine strength model.
    """
    p3 = min(team.p_three_pt_make * ev_scale, 0.95)
    p2 = min(team.p_two_pt_make * ev_scale, max(0.95 - p3, 0.0))
    ft = team.p_free_throw_trip_pts * ev_scale
    u = rng.random()
    if u < p3:
        return 3.0
    if u < p3 + p2:
        return 2.0
    # else: miss/turnover; free-throw points on some trips
    return ft


def simulate_basketball(home: TeamSeason, away: TeamSeason, league: LeagueContext,
                        n_sims: int = 4000, seed: int = 12345,
                        home_ft_edge: float = 0.0) -> dict:
    rng = random.Random(seed)
    _ = home_ft_edge
    hca = pinned_home_court_points(league.margin_sd, league.measured_home_win_rate)
    home_poss = int(round(home.possessions_per_game))
    away_poss = int(round(away.possessions_per_game))

    def ev_scale(team: TeamSeason, opp: TeamSeason, poss: int) -> float:
        """Scale profile so E[points] = (own PF + opp PA)/2 (strength target)."""
        base_ev = 2 * team.p_two_pt_make + 3 * team.p_three_pt_make + team.p_free_throw_trip_pts
        if base_ev <= 0 or poss <= 0:
            return 1.0
        target_per_poss = ((team.points_for_per_game + opp.points_against_per_game) / 2.0) / poss
        return target_per_poss / base_ev

    home_scale = ev_scale(home, away, home_poss)
    away_scale = ev_scale(away, home, away_poss)
    wins = 0
    home_scores, away_scores = [], []
    for _ in range(n_sims):
        hs = sum(_possession_points(home, rng, home_scale) for _ in range(home_poss))
        # Pinned HCA (points) applied as a venue edge on simulated play:
        hs += hca * 0.5
        as_ = sum(_possession_points(away, rng, away_scale) for _ in range(away_poss)) - hca * 0.5
        home_scores.append(hs)
        away_scores.append(as_)
        if hs > as_:
            wins += 1
        elif hs == as_:  # overtime coin-flip approximation, counted as 0.5 below
            wins += 0
    ties = sum(1 for h, a in zip(home_scores, away_scores) if h == a)
    p_home = (wins + 0.5 * ties) / n_sims
    return {
        "estimator": "B_possession_monte_carlo",
        "p_home": p_home,
        "n_sims": n_sims,
        "seed": seed,
        "mean_home_score": round(sum(home_scores) / n_sims, 3),
        "mean_away_score": round(sum(away_scores) / n_sims, 3),
        "tie_rate": round(ties / n_sims, 4),
    }


def simulate_football(home: TeamSeason, away: TeamSeason, league: LeagueContext,
                      n_sims: int = 4000, seed: int = 54321) -> dict:
    rng = random.Random(seed)
    hca = pinned_home_court_points(league.margin_sd, league.measured_home_win_rate)

    def drive_points(team: TeamSeason) -> float:
        u = rng.random()
        if u < team.p_td_per_drive:
            return 7.0
        if u < team.p_td_per_drive + team.p_fg_per_drive:
            return 3.0
        return 0.0

    wins = 0
    hs_list, as_list = [], []
    for _ in range(n_sims):
        hs = sum(drive_points(home) for _ in range(int(round(home.drives_per_game)))) + hca * 0.5
        as_ = sum(drive_points(away) for _ in range(int(round(away.drives_per_game)))) - hca * 0.5
        hs_list.append(hs); as_list.append(as_)
        if hs > as_:
            wins += 1
    ties = sum(1 for h, a in zip(hs_list, as_list) if h == a)
    # NFL has no ties in practice (OT); ties are resolved by OT coin-flip here.
    p_home = (wins + 0.5 * ties) / n_sims
    return {
        "estimator": "B_drive_monte_carlo",
        "p_home": p_home,
        "n_sims": n_sims,
        "seed": seed,
        "mean_home_score": round(sum(hs_list) / n_sims, 3),
        "mean_away_score": round(sum(as_list) / n_sims, 3),
        "tie_rate": round(ties / n_sims, 4),
    }


def simulate_game(home: TeamSeason, away: TeamSeason, league: LeagueContext,
                  sport: str, n_sims: int = 4000, seed: int = 12345) -> dict:
    """Run BOTH estimators and publish disagreement as the headline."""
    sport = sport.upper()
    a = estimator_a_margin(home, away, league)
    if sport in ("NFL", "NCAAF", "FOOTBALL"):
        b = simulate_football(home, away, league, n_sims=n_sims, seed=seed)
    else:
        b = simulate_basketball(home, away, league, n_sims=n_sims, seed=seed)
    disagree = abs(a["p_home"] - b["p_home"])
    mid = (a["p_home"] + b["p_home"]) / 2.0
    return {
        "sport": sport,
        "home": home.name,
        "away": away.name,
        "estimator_a": a,
        "estimator_b": b,
        "p_home_a": a["p_home"],
        "p_home_b": b["p_home"],
        "p_home_blend_underneath": mid,
        "disagreement": disagree,          # <-- HEADLINE confidence signal
        "confidence_tier": confidence_tier(disagree),
        "home_court_points_pinned": a["home_court_points_pinned"],
        "league_context": {
            "mean_points_per_game": league.mean_points_per_game,
            "margin_sd": league.margin_sd,
            "measured_home_win_rate": league.measured_home_win_rate,
            "home_win_rate_method": league.home_win_rate_method,
        },
    }


def confidence_tier(disagreement: float) -> str:
    if disagreement <= 0.05:
        return "HIGH_AGREEMENT"
    if disagreement <= 0.15:
        return "MODERATE_AGREEMENT"
    if disagreement <= 0.30:
        return "LOW_AGREEMENT"
    return "CONFLICTING_ESTIMATORS"


# ---------------------------------------------------------------------------
# Market-anchored prior (blend by out-of-sample log-loss)
# ---------------------------------------------------------------------------
def log_loss(probs: list[float], outcomes: list[int]) -> float:
    eps = 1e-12
    total = 0.0
    for p, y in zip(probs, outcomes):
        p = min(max(p, eps), 1 - eps)
        total += -(y * math.log(p) + (1 - y) * math.log(1 - p))
    return total / max(len(probs), 1)


def logloss_blend_weights(model_probs: list[float], market_probs: list[float],
                          outcomes: list[int]) -> dict:
    """Softmax weights over negative out-of-sample log-loss (model vs market)."""
    lm = log_loss(model_probs, outcomes)
    lk = log_loss(market_probs, outcomes)
    # temperature 0.05 log-loss units (documented modelling choice)
    e_m, e_k = math.exp(-lm / 0.05), math.exp(-lk / 0.05)
    s = e_m + e_k
    return {"w_model": e_m / s, "w_market": e_k / s,
            "model_log_loss": lm, "market_log_loss": lk,
            "n_out_of_sample": len(outcomes)}


def market_anchored_projection(p_model: float, p_market: float, weights: dict) -> float:
    return weights["w_model"] * p_model + weights["w_market"] * p_market


# ---------------------------------------------------------------------------
# Parlay pricing with measured correlation (Gaussian copula)
# ---------------------------------------------------------------------------
def _corr_sample(rng: random.Random, cholesky: list[list[float]]) -> list[float]:
    n = len(cholesky)
    z = [rng.gauss(0.0, 1.0) for _ in range(n)]
    out = [0.0] * n
    for i in range(n):
        out[i] = sum(cholesky[i][j] * z[j] for j in range(i + 1))
    return out


def price_parlay_copula(leg_probs: list[float], corr: list[list[float]],
                        n_sims: int = 20000, seed: int = 999) -> dict:
    """P(all legs hit) under a Gaussian copula with measured rho matrix.

    With rho=0 this reduces to the naive product; positive same-direction
    correlation raises the joint probability (and vice versa). The naive
    product is always printed next to it — never withheld.
    """
    n = len(leg_probs)
    if n == 0:
        return {"p_copula": 1.0, "p_naive_product": 1.0, "rho_mean": 0.0, "n_sims": 0}
    if n_sims is None or int(n_sims) < 1:
        raise ValueError(f"price_parlay_copula requires n_sims >= 1, got {n_sims!r}")
    n_sims = int(n_sims)
    # Cholesky with ridge stabilisation
    a = [[corr[i][j] + (1e-6 if i == j else 0.0) for j in range(n)] for i in range(n)]
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(max(a[i][i] - s, 0.0)) if i == j else \
                (a[i][j] - s) / L[j][j] if L[j][j] > 0 else 0.0
    thresholds = [phi_inv(p) for p in leg_probs]
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_sims):
        z = _corr_sample(rng, L)
        if all(z[i] < thresholds[i] for i in range(n)):
            hits += 1
    naive = 1.0
    for p in leg_probs:
        naive *= p
    off = [corr[i][j] for i in range(n) for j in range(n) if i != j]
    return {
        "p_copula": hits / n_sims,
        "p_naive_product": naive,
        "rho_mean_off_diagonal": (sum(off) / len(off)) if off else 0.0,
        "n_sims": n_sims,
        "seed": seed,
        "method": "Gaussian copula Monte Carlo; leg i hits iff Z_i < Phi^-1(p_i)",
    }
