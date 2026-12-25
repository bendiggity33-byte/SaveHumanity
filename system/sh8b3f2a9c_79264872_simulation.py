"""Monte Carlo simulation (logical: simulation.py).

Full-game: margin ~ Normal(expected_margin, league margin_sd), seeded by
(game_id + model_version) so runs are reproducible/auditable.
Player props: Normal(season_mean, season_sd) AND empirical last-10 hit rate;
both printed — disagreement between them is itself a signal.
Parlays: Gaussian copula with measured/default rho. Naive product is ALWAYS
printed next to the correlated price (never withheld).
Injury scenarios: re-simulate with a starter removed (minutes reallocated
to bench archetype) to show win-prob and prop swings within a game flow.
"""
from __future__ import annotations
import hashlib, math, random
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
    from . import sh8b3f2a9c_7ddec100_estimators as est
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg
    import sh8b3f2a9c_7ddec100_estimators as est

def _rng(seed_text: str) -> random.Random:
    return random.Random(int(hashlib.sha256(seed_text.encode()).hexdigest()[:16], 16))

def simulate_game(game_id: str, league: str, expected_margin_home: float,
                  p_home_model: float, n_sims: int = cfg.DEFAULT_SIMS,
                  total_mean: float | None = None) -> dict:
    sd = cfg.LEAGUE[league]["margin_sd"]
    tot_mean = total_mean if total_mean is not None else cfg.LEAGUE[league]["total_mean"]
    tot_sd = cfg.LEAGUE[league]["total_sd"]
    rng = _rng(f"{game_id}|{league}|{expected_margin_home:.4f}|v1")
    wins = 0; margins = []
    for _ in range(n_sims):
        m = rng.gauss(expected_margin_home, sd)
        margins.append(m)
        if m > 0: wins += 1
    margins.sort()
    return {"game_id": game_id, "league": league, "n_sims": n_sims,
            "p_home_win_mc": wins / n_sims, "p_home_win_analytic": p_home_model,
            "margin_mean_mc": sum(margins)/n_sims,
            "margin_p10": margins[int(0.10*n_sims)], "margin_p50": margins[int(0.50*n_sims)],
            "margin_p90": margins[int(0.90*n_sims)], "total_mean_assumed": tot_mean, "total_sd_assumed": tot_sd,
            "seed": hashlib.sha256(f"{game_id}|{league}|{expected_margin_home:.4f}|v1".encode()).hexdigest()[:16]}

def simulate_prop(player: dict, n_sims: int = cfg.DEFAULT_SIMS) -> dict:
    line = float(player["line"]); mean = float(player["season_mean"]); sd = float(player["season_sd"])
    rng = _rng(f"prop|{player.get('player')}|{player.get('prop')}|{line}")
    hits = sum(1 for _ in range(n_sims) if rng.gauss(mean, sd) > line)
    last10 = player.get("last10") or []
    emp = (sum(1 for v in last10 if v > line) / len(last10)) if last10 else None
    cleared_9 = emp is not None and sum(1 for v in last10 if v > line) >= 9
    return {"player": player.get("player"), "prop": player.get("prop"), "line": line,
            "p_over_normal": hits / n_sims, "p_over_empirical_last10": emp,
            "cleared_9_of_last_10": cleared_9, "last10_n": len(last10),
            "season_mean": mean, "season_sd": sd,
            "normal_empirical_disagreement": abs(hits/n_sims - emp) if emp is not None else None,
            "synthetic": bool(player.get("synthetic") or player.get("note", "").startswith("SYNTHETIC"))}

def _norm_cdf(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))
def _norm_ppf(p):
    p = min(max(p, 1e-9), 1 - 1e-9)
    return est.PhiInv(p)

def parlay_price(legs_p: list[float], rho: float = cfg.PARLAY_RHO_DEFAULT, n_sims: int = 20000, seed_text: str = "parlay") -> dict:
    """Gaussian-copula joint prob with equicorrelation rho, next to naive product."""
    naive = 1.0
    for p in legs_p: naive *= p
    if len(legs_p) < 2:
        return {"p_correlated": legs_p[0] if legs_p else 0.0, "p_naive_product": naive, "rho": 0.0, "n_legs": len(legs_p)}
    rho = max(-0.5/(len(legs_p)-1) if len(legs_p)>1 else -0.5, min(0.95, rho))
    rng = _rng(seed_text + "|" + ",".join(f"{p:.4f}" for p in legs_p) + f"|{rho}")
    thresholds = [_norm_ppf(p) for p in legs_p]
    # Cholesky of equicorrelation matrix
    n = len(legs_p)
    L = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1):
            s = sum(L[i][k]*L[j][k] for k in range(j))
            cov = 1.0 if i == j else rho
            L[i][j] = math.sqrt(max(cov - s, 0.0)) if i == j else (cov - s)/L[j][j] if L[j][j] != 0 else 0.0
    hits = 0
    for _ in range(n_sims):
        z = [rng.gauss(0,1) for _ in range(n)]
        x = [sum(L[i][k]*z[k] for k in range(i+1)) for i in range(n)]
        if all(x[i] < thresholds[i] for i in range(n)): hits += 1
    corr = hits / n_sims
    return {"p_correlated": corr, "p_naive_product": naive, "rho": rho, "n_legs": n,
            "fair_price_correlated": round(corr, 4), "fair_price_naive": round(naive, 4),
            "note": "Correlated price is the tradable estimate; naive product shown for comparison only."}

def injury_scenario_swing(base_p_home: float, starter_out_delta_pts: float, prop_mean_shift_pct: float = -0.15, league: str = "NBA") -> dict:
    """How a starter OUT swings win prob (margin pts) and a player's prop mean."""
    sd = cfg.LEAGUE.get(league, cfg.LEAGUE["NBA"])["margin_sd"]
    p_adj = est.Phi(est.PhiInv(min(max(base_p_home,1e-6),1-1e-6)) - abs(starter_out_delta_pts)/sd)
    return {"p_home_if_starter_out": p_adj, "win_prob_swing": p_adj - base_p_home,
            "delta_pts_applied": -abs(starter_out_delta_pts),
            "prop_mean_multiplier_if_player_out": 0.0,
            "prop_mean_multiplier_teammates": 1 + abs(prop_mean_shift_pct)/2,
            "note": "Scenario mechanics disclosed; delta_pts must come from sourced usage data in live mode."}

def ev(p_model: float, price: float) -> float:
    """EV per $1 contract bought at `price` (payout $1 if wins)."""
    return p_model * 1.0 - price

def kelly(p: float, price: float) -> float:
    if price <= 0 or price >= 1: return 0.0
    return max(0.0, (p - price) / (1 - price))
