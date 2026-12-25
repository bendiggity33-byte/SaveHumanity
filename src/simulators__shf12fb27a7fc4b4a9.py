"""Two INDEPENDENT estimators + Monte-Carlo game simulation.

UID: simulators__shf12fb27a7fc4b4a9
Estimator A (team-rating): pace x blended offensive/defensive ratings -> expected points.
Estimator B (player-based): sum of player production distributions (current-season
means shrunk toward career means), with injury minutes redistribution.
The headline confidence signal is |pA - pB| (disagreement), NOT a blended rating.
The blend is printed underneath, weighted by out-of-sample log-loss.
"""
from __future__ import annotations
import math, random
from core_stats__sh999739317a472127 import clip, norm_cdf, blend_by_logloss  # noqa

def _shrunk_mean(current_mean, current_sd, career_mean, games_current, career_weight_games=40):
    w = max(0.0, min(1.0, games_current / (games_current + career_weight_games)))
    return w * current_mean + (1 - w) * career_mean

def estimator_a(home, away, hca_pts, rest_adj_home=0.0, rest_adj_away=0.0, margin_sd=12.0):
    """home/away: {off_rtg, def_rtg, pace} points per 100 possessions, pace per 48min-ish game unit.
    Expected points scale with blended pace."""
    pace = (home["pace"] + away["pace"]) / 2
    scale = pace / 100.0
    exp_home = scale * (home["off_rtg"] + away["def_rtg"]) / 2 + hca_pts + rest_adj_home
    exp_away = scale * (away["off_rtg"] + home["def_rtg"]) / 2 + rest_adj_away
    margin = exp_home - exp_away
    p_home = norm_cdf(margin / (margin_sd * math.sqrt(2))) if margin_sd else 0.5
    # analytic check via NormalDist on margin directly:
    p_home = clip(norm_cdf(margin / margin_sd), 0.001, 0.999)
    return {"exp_home": exp_home, "exp_away": exp_away, "margin": margin, "p_home": p_home,
            "estimator": "A_team_rating"}

def player_expected(player):
    """Player production after shrinkage + injury availability.
    player: {mean_current, sd_current, mean_career, games_current, availability 0..1, minutes_share}"""
    m = _shrunk_mean(player["mean_current"], player.get("sd_current", 0),
                     player.get("mean_career", player["mean_current"]), player.get("games_current", 0))
    avail = player.get("availability", 1.0)
    return m * avail, player.get("sd_current", max(1.0, 0.3*m)) * (0.5 + 0.5*avail)

def estimator_b(players_home, players_away, hca_pts, n_sim=10000, seed=42, margin_sd=3.0):
    """Monte-Carlo sum of independent-normal player totals + shared game noise.
    Returns win prob, expected scores, quarter split means, sd of totals.
    margin_sd: residual team-total noise (points) not explained by player sums."""
    rng = random.Random(seed)
    def roster(ps):
        return [player_expected(p) for p in ps]
    H, A = roster(players_home), roster(players_away)
    exp_h = sum(m for m, _ in H) + hca_pts; exp_a = sum(m for m, _ in A)
    sd_h = math.sqrt(sum(s*s for _, s in H) + margin_sd**2)
    sd_a = math.sqrt(sum(s*s for _, s in A) + margin_sd**2)
    wins = 0
    for _ in range(n_sim):
        th = rng.gauss(exp_h, sd_h); ta = rng.gauss(exp_a, sd_a)
        if th > ta: wins += 1
    p_home = wins / n_sim if n_sim else 0.5
    analytic = clip(norm_cdf((exp_h-exp_a)/math.sqrt(sd_h**2+sd_a**2)), 0.001, 0.999)
    return {"exp_home": exp_h, "exp_away": exp_a, "p_home_mc": p_home, "p_home_analytic": analytic,
            "sd_home": sd_h, "sd_away": sd_a, "n_sim": n_sim, "estimator": "B_player_mc"}

def injury_swing(players_home, players_away, injured_player_ids, hca_pts, n_sim=5000, seed=7):
    """Win-probability swing if listed players are OUT (availability=0) vs available.
    Also redistributes 40% of lost production to teammates (usage reallocation),
    modelling how injuries affect in-game plays/minutes and game flow."""
    def with_avail(players, injured_ids, mode):
        out = []
        lost = 0.0
        for p in players:
            q = dict(p)
            if p.get("id") in injured_ids:
                lost += p["mean_current"] * p.get("availability", 1.0)
                q["availability"] = 0.0
            out.append(q)
        if mode == "redistribute" and lost > 0:
            active = [p for p in out if p.get("availability", 1.0) > 0]
            bump = 0.40 * lost / max(1, len(active))
            q2 = []
            for p in out:
                if p.get("availability", 1.0) > 0:
                    ee = dict(p); ee["mean_current"] = p["mean_current"] + bump; q2.append(ee)
                else: q2.append(p)
            return q2
        return out
    base = estimator_b(players_home, players_away, hca_pts, n_sim=n_sim, seed=seed)
    hurt_h = with_avail(players_home, injured_player_ids, "redistribute")
    hurt_a = with_avail(players_away, injured_player_ids, "redistribute")
    no_red = estimator_b(with_avail(players_home, injured_player_ids, "none"),
                         with_avail(players_away, injured_player_ids, "none"), hca_pts, n_sim=n_sim, seed=seed)
    hurt = estimator_b(hurt_h, hurt_a, hca_pts, n_sim=n_sim, seed=seed)
    return {"p_home_baseline": base["p_home_mc"], "p_home_with_injuries": hurt["p_home_mc"],
            "p_home_with_injuries_no_redistribution": no_red["p_home_mc"],
            "win_prob_swing": round(hurt["p_home_mc"] - base["p_home_mc"], 4),
            "redistribution_benefit": round(hurt["p_home_mc"] - no_red["p_home_mc"], 4),
            "star_out_impact": round(min(1.0, abs(lost_share(players_home, players_away, injured_player_ids))), 4)}

def lost_share(players_home, players_away, injured_ids):
    total = sum(p["mean_current"] for p in players_home + players_away) or 1.0
    lost = sum(p["mean_current"]*p.get("availability", 1.0) for p in players_home+players_away if p.get("id") in injured_ids)
    return lost/total

def combine_estimators(pa, pb, ll_a, ll_b, p_market=None, ll_market=None):
    """Headline = disagreement. Blend underneath, log-loss weighted; if a market
    prior is supplied, blend model with closing-line prior the same way."""
    dis = abs(pa - pb)
    blended, w = blend_by_logloss(pa, pb, ll_a, ll_b)
    out = {"p_a": pa, "p_b": pb, "disagreement": dis, "headline_confidence": round(1-dis, 4),
           "blended_model_p": blended, "weight_a": round(w, 4)}
    if p_market is not None and ll_market is not None:
        mp, wm = blend_by_logloss(blended, p_market, (ll_a+ll_b)/2, ll_market)
        out.update({"p_market_prior": p_market, "market_anchored_p": mp, "weight_model_vs_market": round(wm, 4)})
    return out

def quarter_split(total, weights=(0.26, 0.28, 0.25, 0.21)):
    return [round(total*w, 1) for w in weights]

def simulate_game_pairs(players_home, players_away, hca_pts, n_sim=10000, seed=123):
    """Full MC: returns win prob, spread/total distributions summaries, correlated
    player-prop hit probabilities are handled in parlays module."""
    b = estimator_b(players_home, players_away, hca_pts, n_sim=n_sim, seed=seed)
    return b

def player_prop_prob(player, line, over=True, n_sim=20000, seed=99):
    """P(player stat > line) from shrunk current+career distribution (normal approx).
    Use empirical hit rate instead when game logs are available (caller decides)."""
    m, sd = player_expected(player)
    sd = max(sd, 0.5)
    p_over = 1 - norm_cdf((line - m) / sd)
    return clip(p_over if over else 1-p_over, 0.001, 0.999)

def empirical_prop_prob(game_log_values, line, over=True):
    """Hit rate in supplied game log (e.g. last-10). Returns (p, n)."""
    vals = list(game_log_values)
    if not vals: return 0.5, 0
    hits = sum(1 for v in vals if (v > line if over else v < line))
    # Laplace smoothing toward 0.5 to avoid 0/1 certainty from small samples
    return (hits + 1) / (len(vals) + 2), len(vals)
