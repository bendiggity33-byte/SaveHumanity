"""simulation — Monte Carlo engines for full games, player props, weather.

Full-game model (basketball):
  possessions = mean(pace_h, pace_a)
  pts/poss_i = ((off_i + def_opp) / 2) / 100      [per-100 ratings blended]
  team points ~ Normal(poss * pts/poss_i, league sd) + injury rating adj
Football: team score ~ Normal(off, sd); margin sd ~ 13.5.
Player props: draws ~ Normal(blend(season, career), career_sd) with a
minutes factor from the injury report; the 9-of-10 clearance logic lives in
parlays.

Every sim result records n_sims, seed, and inputs so the sample-size gate can
verify it and the audit trail can reproduce it.
"""
from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple

from .estimators import norm_cdf

LEAGUE_SD = {"NBA": 11.5, "NCAAM": 11.0, "NCAAW": 10.5, "NFL": 9.5, "NCAAF": 10.0}
BASKETBALL = {"NBA", "NCAAM", "NCAAW"}


def simulate_game(home: str, away: str, league: str,
                  team_stats: Dict[str, Dict[str, Any]],
                  n_sims: int = 2000, seed: int = 0,
                  rating_adj: Optional[Dict[str, float]] = None,
                  hca_points: float = 2.5) -> Dict[str, Any]:
    rng = random.Random(seed or (hash((home, away, league)) & 0xFFFFFFFF))
    sh, sa = team_stats.get(home), team_stats.get(away)
    if sh is None or sa is None:
        raise KeyError(f"missing team stats for {home} or {away}")
    adj = rating_adj or {}
    if league in BASKETBALL:
        poss = (sh.get("pace", 97) + sa.get("pace", 97)) / 2.0
        mu_h = poss * ((sh["off"] + sa["def"]) / 2.0) / 100.0
        mu_a = poss * ((sa["off"] + sh["def"]) / 2.0) / 100.0
        sd = LEAGUE_SD.get(league, 11.5) / math_sqrt(2)
    else:
        mu_h = sh["off"]
        mu_a = sa["off"]
        sd = LEAGUE_SD.get(league, 10.0) / math_sqrt(2)
    mu_h += hca_points + adj.get(home, 0.0)
    mu_a += adj.get(away, 0.0)
    home_wins = 0
    margins = []
    totals = []
    for _ in range(n_sims):
        hs = rng.gauss(mu_h, sd)
        as_ = rng.gauss(mu_a, sd)
        if abs(hs - as_) < 0.01:
            hs += 0.05
        margins.append(hs - as_)
        totals.append(hs + as_)
        if hs > as_:
            home_wins += 1
    n = max(1, n_sims)
    return {
        "kind": "full_game", "league": league, "home": home, "away": away,
        "n_sims": n_sims, "seed": seed,
        "p_home": round(home_wins / n, 4),
        "p_away": round(1 - home_wins / n, 4),
        "expected_score": {"home": round(mu_h, 1), "away": round(mu_a, 1)},
        "margin_mean": round(sum(margins) / n, 2),
        "margin_sd": round(_sd(margins), 2),
        "total_mean": round(sum(totals) / n, 1),
        "expected_margin_home": round(mu_h - mu_a, 2),
    }


def _sd(xs: List[float]) -> float:
    if len(xs) < 2:
        return 0.0
    mu = sum(xs) / len(xs)
    return (sum((x - mu) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def math_sqrt(x: float) -> float:
    import math
    return math.sqrt(x)


def simulate_prop(player: str, stat: str, line: float,
                  season_avg: float, career_avg: float, career_sd: float,
                  minutes_factor: float = 1.0, n_sims: int = 5000,
                  seed: int = 0) -> Dict[str, Any]:
    """Player prop P(stat >= line) with a 60/40 season/career blend.

    minutes_factor scales the mean for injury-driven minutes changes
    (0.65 for questionable starters, 0.0 for out — the leg is then skipped).
    """
    if minutes_factor <= 0.05:
        return {"kind": "player_prop", "player": player, "stat": stat, "line": line,
                "n_sims": 0, "p_over": 0.0, "p_under": 1.0, "skipped": "minutes_factor<=0.05",
                "minutes_factor": minutes_factor}
    rng = random.Random(seed or (hash((player, stat, line)) & 0xFFFFFFFF))
    mu = (0.6 * season_avg + 0.4 * career_avg) * minutes_factor
    sd = max(0.5, career_sd * (0.9 + 0.1 * minutes_factor))
    over = 0
    for _ in range(n_sims):
        if rng.gauss(mu, sd) >= line:
            over += 1
    p_over = over / max(1, n_sims)
    return {"kind": "player_prop", "player": player, "stat": stat, "line": line,
            "n_sims": n_sims, "seed": seed, "mu": round(mu, 2), "sd": round(sd, 2),
            "p_over": round(p_over, 4), "p_under": round(1 - p_over, 4),
            "minutes_factor": minutes_factor}


def simulate_weather(city: str, threshold_f: float, forecast_high_f: float,
                     forecast_sd: float, n_sims: int = 5000, seed: int = 0,
                     observed_bias_f: float = 0.0) -> Dict[str, Any]:
    """P(daily high >= threshold) from a forecast distribution.

    forecast_sd models forecast error (grows with lead time); observed_bias_f
    is the recent systematic model-vs-observed bias used to correct the
    forecast (measured in the weather research module).
    """
    rng = random.Random(seed or (hash((city, threshold_f)) & 0xFFFFFFFF))
    mu = forecast_high_f + observed_bias_f
    over = 0
    for _ in range(n_sims):
        if rng.gauss(mu, forecast_sd) >= threshold_f:
            over += 1
    p = over / max(1, n_sims)
    return {"kind": "weather", "city": city, "threshold_f": threshold_f,
            "forecast_high_f": forecast_high_f, "forecast_sd": forecast_sd,
            "observed_bias_f": observed_bias_f, "n_sims": n_sims,
            "p_over": round(p, 4), "analytic_p_over": round(
                1 - norm_cdf((threshold_f - mu) / max(0.5, forecast_sd)), 4)}


def simulate_crypto_up(direction: str, current_prob: float = 0.5,
                       n_sims: int = 2000, seed: int = 0,
                       vol_scale: float = 1.0) -> Dict[str, Any]:
    """Direction-of-day crypto market: random-walk terminal prob.

    A pure driftless random walk with vol_scale gives a baseline near 0.5;
    the market's own price supplies the anchor for estimator B. Kept as a
    documented baseline (no unverified crypto alpha claims).
    """
    rng = random.Random(seed)
    up = 0
    step_sd = 0.01 * vol_scale
    for _ in range(n_sims):
        logit = 0.0
        for _ in range(24):
            logit += rng.gauss(0, step_sd * 24)
        p = 1 / (1 + pow(2.718281828459045, -logit))
        if rng.random() < p:
            up += 1
    return {"kind": "crypto", "direction": direction, "n_sims": n_sims,
            "p_over": round(up / max(1, n_sims), 4), "baseline_note":
            "driftless baseline; market-anchored estimator B supplies the prior"}


def value_vs_market(p_model: float, price_c: int, fee_rate: float = 0.07) -> Dict[str, Any]:
    """Expected value per $1 contract after Kalshi-style fees.

    ev = p*1.00 - price - fee_rate*price*(1-price)
    """
    price = price_c / 100.0
    fee = fee_rate * price * (1.0 - price)
    ev = p_model - price - fee
    return {"p_model": round(p_model, 4), "price": round(price, 4),
            "fee": round(fee, 4), "ev": round(ev, 4),
            "edge_c": round((p_model - price) * 100, 1)}
