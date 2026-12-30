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

Probability bases (2026-12-30, arena/0b42067a) — never conflated in
storage or reporting: ``estimator_a_home_win`` / ``estimator_b_home_win``
are the two independent estimators; ``independent_model_home_win`` is
their pre-market average (contains NO market input); the caller-produced
market-anchored blend from :func:`blend_with_market` is a DIFFERENT
quantity and is stored as ``market_anchored_home_win`` downstream.
Calibrating "the model" against the market must use the independent
probability — calibrating the market-anchored blend against the market
partly compares the market to itself.
"""
from __future__ import annotations

import math
import random
import statistics

from .estimators import (MARGIN_SD, fatigue_points, norm_cdf,
                         adjusted_player_minutes)
from .research_stats import event_seed  # noqa: F401  (re-exported: callers derive per-event seeds here)


def derived_seed(master_seed: int, *parts) -> int:
    """Deterministic per-entity seed (Priority 4 reproducibility).

    The pipeline previously passed the SAME cfg.rng_seed to every game's
    simulation, so every game consumed the identical RNG stream (identical
    pace-factor sequence, perfectly correlated MC error across games).
    Deriving the seed from (master_seed, game identity) via SHA-256 gives
    each game an independent but fully reproducible stream: identical
    inputs + master seed always produce identical outputs, on any machine,
    regardless of Python's salted hash()."""
    import hashlib
    material = "|".join([str(int(master_seed))] + [str(p) for p in parts])
    return int(hashlib.sha256(material.encode("utf-8")).hexdigest()[:8], 16) % (2 ** 31)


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
                  prop_lines: list[dict] | None = None,
                  parlay_leg_ids: list[str] | None = None) -> dict:
    """Simulate one game. prop_lines: [{player_id, line, side:'over'|'under'}].

    Returns estimator B win prob (player-based), margin distribution inputs,
    per-player prop probabilities, joint parlay probabilities (measured-rho
    pricing), and an injury-swing estimate (win prob with vs without the
    current injury report)."""
    from .estimators import estimator_b_expected_points
    if n_sims is None or int(n_sims) < 1:
        raise ValueError(f"simulate_game requires n_sims >= 1, got {n_sims!r} "
                         "(a zero-simulation probability is undefined, not 0.5)")
    n_sims = int(n_sims)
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
    prop_sumsq = {pid: 0.0 for pid in prop_ids}
    prop_hits = {pid: 0 for pid in prop_ids}
    line_map = {l["player_id"]: l for l in (prop_lines or [])}
    # Subset parlay (e.g. the 9-of-10 legs): priced jointly in the SAME
    # simulation so its measured probability shares the pace-factor rho
    # with the legs' marginals instead of being a second, inconsistent run.
    subset_ids = [pid for pid in (parlay_leg_ids or []) if pid in line_map]
    subset_set = set(subset_ids)
    subset_hits = 0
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
                prop_sumsq[p["player_id"]] += val * val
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
        subset_all = bool(subset_ids)
        for pid, ln in line_map.items():
            val = player_by_id[pid].get("_last", 0.0)
            over = val > float(ln["line"])
            hit = over if ln.get("side", "over") == "over" else not over
            prop_hits[pid] += 1 if hit else 0
            all_hit = all_hit and hit
            if pid in subset_set:
                subset_all = subset_all and hit
        if line_map and all_hit:
            parlay_hits += 1
        if subset_ids and subset_all:
            subset_hits += 1

    p_b_sim = home_wins / n_sims if n_sims else 0.5
    p_b = analytic(h_exp, a_exp)
    # average analytic + simulated (sim captures per-player variance shape).
    # The 0.5/0.5 average is a documented modelling choice, not a fitted
    # weight: both components are returned separately so calibration can
    # judge them (and the average) independently out-of-sample.
    p_b_final = 0.5 * p_b + 0.5 * p_b_sim
    p_a = norm_cdf(exp_margin_a / sd)
    # --- Monte Carlo convergence diagnostics (arena/0b42067a) -------------
    # Batch the margin signs into 20 contiguous batches; the SE of batch
    # means is a model-free MC error estimate for the SIMULATED component.
    # mc_stderr stays the conservative binomial formula on p_b_final for
    # gate continuity; mc_stderr_batch / mc_converged tell the truth about
    # whether the simulated component itself has converged.
    _n_batches = 20 if n_sims >= 200 else (10 if n_sims >= 20 else 1)
    _batch_wins = [0] * _n_batches
    _batch_n = [0] * _n_batches
    for _i, _m in enumerate(margins):
        _b = min(_n_batches - 1, _i * _n_batches // max(len(margins), 1))
        _batch_n[_b] += 1
        if _m > 0:
            _batch_wins[_b] += 1
    _batch_means = [_batch_wins[b] / _batch_n[b] for b in range(_n_batches) if _batch_n[b]]
    if len(_batch_means) >= 2:
        mc_stderr_batch = statistics.stdev(_batch_means) / math.sqrt(len(_batch_means))
    else:
        mc_stderr_batch = None
    props = {}
    for pid, ln in line_map.items():
        p = prop_hits[pid] / n_sims if n_sims else 0.0
        mean = prop_sums[pid] / n_sims if n_sims else 0.0
        # Actual SIMULATED sd (was: the input season_sd echoed back, which
        # made edge_z look empirically grounded when it was not).
        if n_sims >= 2:
            _var = max(prop_sumsq[pid] / n_sims - mean * mean, 0.0)
            sim_sd = math.sqrt(_var)
        else:
            sim_sd = 0.0
        if sim_sd <= 0:
            sim_sd = float(player_by_id[pid].get("season_sd") or max(1.0, math.sqrt(max(mean, 1.0))))
        props[pid] = {"prob": p, "sim_mean": mean, "sim_sd": sim_sd,
                      "sim_sd_input_season_sd": float(player_by_id[pid].get("season_sd") or 0.0),
                      "line": float(ln["line"]), "side": ln.get("side", "over"),
                      "edge_z": (mean - float(ln["line"])) / sim_sd}
    result = {
        "estimator_a_home_win": p_a,
        "estimator_b_home_win": p_b_final,
        "estimator_b_sim_home_win": p_b_sim,
        "estimator_b_analytic_home_win": p_b,
        # Explicit probability bases (arena/0b42067a): the INDEPENDENT model
        # probability is the pre-market A+B average. It never touches the
        # market. The market-anchored blend is produced by the CALLER via
        # blend_with_market and must be stored/reported under its own name
        # (simulations.market_anchored_home_win / signals.market_anchored_prob),
        # never substituted for the independent probability.
        "independent_model_home_win": 0.5 * (p_a + p_b_final),
        "estimator_b_blend": {"analytic_weight": 0.5, "simulated_weight": 0.5},
        "disagreement": abs(p_a - p_b_final),
        "expected_home_points": h_exp, "expected_away_points": a_exp,
        "expected_home_points_healthy": h0, "expected_away_points_healthy": a0,
        "injury_swing_home_win": abs(analytic(h_exp, a_exp) - analytic(h0, a0)),
        "margin_mean": statistics.fmean(margins) if margins else 0.0,
        "margin_sd": statistics.pstdev(margins) if len(margins) > 1 else sd,
        "n_sims": n_sims,
        "seed": seed,
        # Conservative binomial SE on the published probability (kept for gate
        # continuity) plus the model-free batch-mean SE of the simulated
        # component itself (arena/0b42067a MC diagnostics).
        "mc_stderr": math.sqrt(max(p_b_final * (1 - p_b_final), 0.0) / n_sims),
        "mc_stderr_batch": round(mc_stderr_batch, 6) if mc_stderr_batch is not None else None,
        "mc_batches": len(_batch_means),
        "mc_batch_means_min": round(min(_batch_means), 6) if _batch_means else None,
        "mc_batch_means_max": round(max(_batch_means), 6) if _batch_means else None,
        "mc_converged": bool(mc_stderr_batch is not None and mc_stderr_batch <= 0.01),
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
    if subset_ids:
        subset_naive = 1.0
        for pid in subset_ids:
            subset_naive *= props[pid]["prob"]
        result["parlay_subset"] = {
            "measured_prob": round(subset_hits / n_sims, 6) if n_sims else 0.0,
            "naive_prob": round(subset_naive, 6),
            "legs": len(subset_ids),
            "leg_ids": list(subset_ids),
            "rho_note": "joint prob from shared pace-factor simulation (measured rho); naive = independence product",
        }
    else:
        result["parlay_subset"] = None
    # --- injury game-flow detail (session sh76c8e7e5) ---------------------
    # Per-player minutes/production redistribution and the resulting
    # expected-points change per team, plus a win-probability trajectory
    # through the game. Trajectory assumption (documented, not fitted):
    # the injury impact is spread uniformly across quarters (we have no
    # per-quarter rotation data), so cumulative expected margin scales
    # with fraction f of game played and its sd with sqrt(f).
    def _player_deltas(players_adj):
        out = []
        for p in players_adj:
            before_pts = float(p.get("season_ppg") or 0)
            after_pts = float(p.get("adj_expected_points", before_pts))
            out.append({
                "player_id": p["player_id"], "name": p.get("name"),
                "team": p.get("team"), "status": p.get("injury_status") or "",
                "minutes_share_before": round(float(p.get("minutes_share") or 0), 4),
                "minutes_share_after": round(float(p.get("adj_minutes_share") or 0), 4),
                "expected_points_before": round(before_pts, 3),
                "expected_points_after": round(after_pts, 3),
                "delta_expected_points": round(after_pts - before_pts, 3),
            })
        return sorted(out, key=lambda d: d["delta_expected_points"])
    flow = {
        "players": _player_deltas(hp) + _player_deltas(ap),
        "home_expected_points_injured": round(h_exp, 3),
        "home_expected_points_healthy": round(h0, 3),
        "away_expected_points_injured": round(a_exp, 3),
        "away_expected_points_healthy": round(a0, 3),
        "home_delta_points": round(h_exp - h0, 3),
        "away_delta_points": round(a_exp - a0, 3),
        "win_prob_trajectory": [],
        "assumption": ("injury impact uniform across quarters (no per-quarter "
                       "rotation feed); cumulative margin mean scales with "
                       "fraction played, sd with sqrt(fraction)"),
    }
    for label, f in (("Q1", 0.25), ("half", 0.5), ("Q3", 0.75), ("final", 1.0)):
        sd_f = sd * math.sqrt(f)
        p_inj = norm_cdf((f * (h_exp - a_exp)) / sd_f) if sd_f > 0 else 0.5
        p_healthy = norm_cdf((f * (h0 - a0)) / sd_f) if sd_f > 0 else 0.5
        flow["win_prob_trajectory"].append({
            "point": label, "fraction_played": f,
            "home_win_prob_injured": round(p_inj, 4),
            "home_win_prob_healthy": round(p_healthy, 4),
            "injury_swing": round(abs(p_inj - p_healthy), 4),
        })
    result["injury_flow"] = flow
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


def calibration_report(pairs: list[tuple[float, int]], bins: int = 10) -> dict:
    """Reliability diagram data + proper scores for (prob, outcome) pairs.

    Session sh_4b843912: the calibration harness that judges estimators
    A/B/C/blend/market out-of-sample. Returns n, Brier score, log-loss,
    expected calibration error (weighted |mean_pred - obs_rate| over
    populated bins), and per-bin {lo, hi, n, mean_pred, obs_rate}.
    Empty input returns n=0 with null scores — never fabricates a verdict.
    """
    pairs = [(min(max(float(p), 0.0), 1.0), int(y)) for p, y in pairs]
    if not pairs:
        return {"n": 0, "brier": None, "logloss": None, "ece": None, "bins": []}
    brier = sum((p - y) ** 2 for p, y in pairs) / len(pairs)
    ll = sum(log_loss(p, y) for p, y in pairs) / len(pairs)
    out_bins, ece_num = [], 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        members = [(p, y) for p, y in pairs
                   if (lo <= p < hi) or (b == bins - 1 and p == 1.0)]
        if not members:
            continue
        mp = sum(p for p, _ in members) / len(members)
        obs = sum(y for _, y in members) / len(members)
        ece_num += len(members) * abs(mp - obs)
        out_bins.append({"lo": round(lo, 2), "hi": round(hi, 2), "n": len(members),
                         "mean_pred": round(mp, 4), "obs_rate": round(obs, 4)})
    return {"n": len(pairs), "brier": round(brier, 5), "logloss": round(ll, 5),
            "ece": round(ece_num / len(pairs), 5), "bins": out_bins}
