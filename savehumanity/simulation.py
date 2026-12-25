"""Monte Carlo full-game + player-prop simulation.

A single seeded RNG path produces, per simulation: a shared pace factor
(game-level latent variable), team scores, and every player's points.
The shared pace factor induces the measured correlation (rho) between
same-game legs, so parlay prices use the JOINT simulated probability and
print the naive independence product beside it.

Blend rule (market-anchored prior): final published probability blends the
model estimate with the market probability with weights proportional to
inverse out-of-sample log-loss, measured per source. Disagreement between
the two independent estimators is published as the headline confidence
signal; the blend is printed underneath it.
"""
from __future__ import annotations

import math
import random
import statistics

from .estimators import (MARGIN_SD, fatigue_points, norm_cdf,
                         adjusted_player_minutes)


def log_loss(p: float, y: int, eps: float = 1e-12) -> float:
    p = min(max(p, eps), 1 - eps)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def inverse_logloss_weights(losses: dict[str, float]) -> dict[str, float]:
    inv = {k: 1.0 / max(v, 1e-9) for k, v in losses.items()}
    total = sum(inv.values())
    return {k: v / total for k, v in inv.items()} if total > 0 else {k: 1.0 / len(inv) for k in inv}


def blend_with_market(model_p: float, market_p: float | None,
                      model_logloss: float, market_logloss: float) -> dict:
    if market_p is None:
        return {"final_prob": model_p, "weights": {"model": 1.0, "market": 0.0}}
    w = inverse_logloss_weights({"model": model_logloss, "market": market_logloss})
    final = w["model"] * model_p + w["market"] * market_p
    return {"final_prob": min(max(final, 0.001), 0.999), "weights": w}


def simulate_game(*, league: str, home_players: list[dict], away_players: list[dict],
                  home_base_ppg: float, away_base_ppg: float,
                  exp_margin_a: float,
                  injuries: dict[str, str], home_rest: dict, away_rest: dict,
                  home_travel_miles: float = 0.0, away_travel_miles: float = 0.0,
                  n_sims: int = 20_000, seed: int = 20261225, pace_sd: float = 0.05,
                  prop_lines: list[dict] | None = None) -> dict:
    """Simulate one game. prop_lines: [{player_id, line, side:'over'|'under'}].

    Returns estimator B win prob (player-based), margin distribution inputs,
    per-player prop probabilities, joint parlay probabilities (measured-rho
    pricing), and an injury-swing estimate (win prob with vs without the
    current injury report)."""
    from .estimators import estimator_b_expected_points
    rng = random.Random(seed)
    sd = MARGIN_SD.get(league, 12.0)

    def run(injury_map):
        hp = adjusted_player_minutes(home_players, injury_map)
        ap = adjusted_player_minutes(away_players, injury_map)
        h_exp = estimator_b_expected_points(hp, home_base_ppg) - fatigue_points(home_rest, home_travel_miles)
        a_exp = estimator_b_expected_points(ap, away_base_ppg) - fatigue_points(away_rest, away_travel_miles)
        return hp, ap, h_exp, a_exp

    hp, ap, h_exp, a_exp = run(injuries)
    hp0, ap0, h0, a0 = run({})  # healthy counterfactual for injury swing

    # Analytic estimator-B probability (normal margin approx) as stability anchor
    def analytic(hx, ax):
        return norm_cdf((hx - ax) / sd)

    prop_ids = [p["player_id"] for p in (hp + ap)]
    prop_sums = {pid: 0.0 for pid in prop_ids}
    prop_hits = {pid: 0 for pid in prop_ids}
    line_map = {l["player_id"]: l for l in (prop_lines or [])}
    parlay_hits = 0
    home_wins = 0
    margins = []
    player_by_id = {p["player_id"]: p for p in (hp + ap)}
    # per-player sd: season_sd if present else sqrt(mean) Poisson-ish floor
    for _ in range(n_sims):
        pace = rng.gauss(1.0, pace_sd)
        game_scores = {}
        for team, plist, base in (("home", hp, h_exp), ("away", ap, a_exp)):
            tot = 0.0
            for p in plist:
                mean = float(p.get("adj_expected_points", p.get("season_ppg") or 0)) * pace
                psd = float(p.get("season_sd") or 0)
                if psd <= 0:
                    psd = max(1.0, math.sqrt(max(mean, 1.0)))
                val = max(0.0, rng.gauss(mean, psd))
                prop_sums[p["player_id"]] += val
                tot += val
                p["_last"] = val
            game_scores[team] = tot
        # rescale simulated team total to expected level (keeps correlation, fixes level)
        # (level already anchored by adj_expected_points; totals used directly)
        margin = game_scores["home"] - game_scores["away"]
        margins.append(margin)
        if margin > 0:
            home_wins += 1
        # prop / parlay evaluation with shared pace factor
        all_hit = bool(line_map)
        for pid, ln in line_map.items():
            val = player_by_id[pid].get("_last", 0.0)
            over = val > float(ln["line"])
            hit = over if ln.get("side", "over") == "over" else not over
            prop_hits[pid] += 1 if hit else 0
            all_hit = all_hit and hit
        if line_map and all_hit:
            parlay_hits += 1

    p_b_sim = home_wins / n_sims if n_sims else 0.5
    p_b = analytic(h_exp, a_exp)
    # average analytic + simulated (sim captures per-player variance shape)
    p_b_final = 0.5 * p_b + 0.5 * p_b_sim
    p_a = norm_cdf(exp_margin_a / sd)
    props = {}
    for pid, ln in line_map.items():
        p = prop_hits[pid] / n_sims
        mean = prop_sums[pid] / n_sims
        var = max(statistics.variance([0]) if n_sims < 2 else 0.0, 0.0)
        psd = float(player_by_id[pid].get("season_sd") or max(1.0, math.sqrt(mean)))
        props[pid] = {"prob": p, "sim_mean": mean, "sim_sd": psd,
                      "line": float(ln["line"]), "side": ln.get("side", "over"),
                      "edge_z": (mean - float(ln["line"])) / psd}
    result = {
        "estimator_a_home_win": p_a,
        "estimator_b_home_win": p_b_final,
        "estimator_b_sim_home_win": p_b_sim,
        "estimator_b_analytic_home_win": p_b,
        "disagreement": abs(p_a - p_b_final),
        "expected_home_points": h_exp, "expected_away_points": a_exp,
        "expected_home_points_healthy": h0, "expected_away_points_healthy": a0,
        "injury_swing_home_win": abs(analytic(h_exp, a_exp) - analytic(h0, a0)),
        "margin_mean": statistics.fmean(margins) if margins else 0.0,
        "margin_sd": statistics.pstdev(margins) if len(margins) > 1 else sd,
        "n_sims": n_sims,
        "mc_stderr": math.sqrt(max(p_b_final * (1 - p_b_final), 0.0) / n_sims) if n_sims else 1.0,
        "props": props,
        "parlay": None,
    }
    if line_map:
        naive = 1.0
        for v in props.values():
            naive *= v["prob"]
        measured = parlay_hits / n_sims
        # implied rho: correlation of leg indicators approximated from joint vs naive
        result["parlay"] = {"measured_prob": measured, "naive_prob": naive,
                            "legs": len(line_map),
                            "rho_note": "measured from shared pace-factor simulation"}
    for p in (hp + ap):
        p.pop("_last", None)
    return result


def rho_between_legs(leg_outcomes: list[tuple[int, int]]) -> float:
    """Pearson correlation between two binary leg indicators (measured rho
    for reporting; parlay pricing itself uses joint simulation)."""
    if len(leg_outcomes) < 3:
        return 0.0
    xs = [a for a, _ in leg_outcomes]
    ys = [b for _, b in leg_outcomes]
    if statistics.pstdev(xs) == 0 or statistics.pstdev(ys) == 0:
        return 0.0
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    num = sum((x - mx) * (y - my) for x, y in leg_outcomes)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den > 0 else 0.0
