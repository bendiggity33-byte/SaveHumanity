"""parlays — daily parlays from 9-of-10 clearers, priced with measured rho.

Rule (preregistered): a leg qualifies when the player cleared the line in
>= 9 of their last 10 completed games. Parlays of 2-3 legs are priced with
the MEASURED pairwise correlation rho of leg outcomes (co-occurrence beyond
independence, from overlapping game history), and the naive product
p1*p2*... is printed NEXT TO the rho-adjusted price — never hidden.
Demo execution note: Kalshi has no combo orders, so a recommended parlay is
executed as simultaneous separate legs, each gated and sized independently.
"""
from __future__ import annotations

import itertools
import math
from typing import Any, Dict, List, Optional, Tuple


def clearance_counts(games: List[Dict[str, Any]], line: float,
                     stat: str, player: str) -> Dict[str, Any]:
    """Last-10 clearance rate for one player/line."""
    rows = sorted((g for g in games if g["player"] == player and g["stat"] == stat),
                  key=lambda g: g["date"])[-10:]
    cleared = sum(1 for g in rows if float(g["value"]) >= line)
    return {"player": player, "stat": stat, "line": line, "n_games": len(rows),
            "cleared": cleared, "rate": round(cleared / max(1, len(rows)), 3),
            "last_10_hit_streak": _current_streak(rows, line)}


def _current_streak(rows: List[Dict[str, Any]], line: float) -> int:
    streak = 0
    for g in reversed(rows):
        if float(g["value"]) >= line:
            streak += 1
        else:
            break
    return streak


def qualifying_legs(games: List[Dict[str, Any]], lines: List[Dict[str, Any]],
                    min_clear_last_10: int = 9) -> List[Dict[str, Any]]:
    """Players who cleared the line in >= 9 of their last 10 games."""
    out = []
    for ln in lines:
        c = clearance_counts(games, float(ln["line"]), ln["stat"], ln["player"])
        c["team"] = ln.get("team", "")
        c["league"] = ln.get("league", "")
        c["ticker"] = ln.get("ticker", "")
        c["market_price_c"] = ln.get("market_price_c", 0)
        c["qualifies"] = c["n_games"] >= 10 and c["cleared"] >= min_clear_last_10
        if c["qualifies"]:
            out.append(c)
    return out


def leg_hit_series(games: List[Dict[str, Any]], player: str, stat: str,
                   line: float) -> Dict[str, int]:
    """date -> 1/0 hit indicator for correlation measurement."""
    return {g["date"]: (1 if float(g["value"]) >= line else 0)
            for g in games if g["player"] == player and g["stat"] == stat}


def measured_rho(games: List[Dict[str, Any]], leg_a: Dict[str, Any],
                 leg_b: Dict[str, Any]) -> Optional[float]:
    """Pearson correlation of two legs' hit indicators on overlapping dates."""
    sa = leg_hit_series(games, leg_a["player"], leg_a["stat"], float(leg_a["line"]))
    sb = leg_hit_series(games, leg_b["player"], leg_b["stat"], float(leg_b["line"]))
    common = sorted(set(sa) & set(sb))
    if len(common) < 8:
        return None
    xs = [sa[d] for d in common]
    ys = [sb[d] for d in common]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    dx = [x - mx for x in xs]
    dy = [y - my for y in ys]
    sx = math.sqrt(sum(d * d for d in dx))
    sy = math.sqrt(sum(d * d for d in dy))
    if sx == 0 or sy == 0:
        return None
    return sum(a * b for a, b in zip(dx, dy)) / (sx * sy)


def parlay_prob(legs: List[Dict[str, Any]], rhos: Dict[Tuple[str, str], Optional[float]],
                model_probs: List[float]) -> Dict[str, Any]:
    """Joint probability with a Gaussian-copula-style correlation haircut.

    rho_adjusted = prod(p_i) * (1 + sum(rho_ij * (1 - p_i) * (1 - p_j))) —
    a first-order comonotonicity correction that stays in (0,1). The NAIVE
    product is always printed next to it.
    """
    naive = 1.0
    for p in model_probs:
        naive *= p
    corr_gain = 0.0
    for i, j in itertools.combinations(range(len(legs)), 2):
        rho = rhos.get((legs[i]["player"], legs[j]["player"]))
        if rho is None:
            rho = 0.0
        corr_gain += rho * (1 - model_probs[i]) * (1 - model_probs[j])
    adjusted = naive * (1 + corr_gain)
    adjusted = min(0.99, max(0.01, adjusted))
    return {"naive_product": round(naive, 4), "rho_adjusted": round(adjusted, 4),
            "correlation_gain": round(adjusted - naive, 4),
            "pairwise_rhos": {f"{a}|{b}": (round(r, 3) if r is not None else None)
                              for (a, b), r in rhos.items()}}


def build_daily_parlays(games: List[Dict[str, Any]], lines: List[Dict[str, Any]],
                        model_probs_by_player: Dict[str, float],
                        market_prices_c_by_player: Dict[str, int],
                        max_parlay_size: int = 2) -> Dict[str, Any]:
    legs = qualifying_legs(games, lines)
    n = len(legs)
    parlays = []
    for size in (2, min(3, max_parlay_size)):
        if n < size:
            continue
        for combo in itertools.combinations(legs, size):
            rhos = {}
            for a, b in itertools.combinations(combo, 2):
                rhos[(a["player"], b["player"])] = measured_rho(games, a, b)
            probs = [model_probs_by_player.get(l["player"], l["cleared"] / 10.0)
                     for l in combo]
            priced = parlay_prob(list(combo), rhos, probs)
            mkt = 1.0
            for l in combo:
                m = market_prices_c_by_player.get(l["player"], 50)
                mkt *= (m / 100.0)
            priced["market_naive_product"] = round(mkt, 4)
            priced["legs"] = [
                {"player": l["player"], "stat": l["stat"], "line": l["line"],
                 "team": l["team"], "cleared": f"{l['cleared']}/10",
                 "model_p": round(model_probs_by_player.get(l["player"], 0.5), 3),
                 "market_c": market_prices_c_by_player.get(l["player"], 50)}
                for l in combo]
            priced["ev_vs_market"] = round(priced["rho_adjusted"] - mkt, 4)
            parlays.append(priced)
        break  # 2-leg first; extend to 3-leg only when enough 2-leg data
    parlays.sort(key=lambda p: -p["ev_vs_market"])
    return {"n_qualifying": n, "qualifying": legs, "parlays": parlays[:10],
            "note": "kalshi has no combo orders: recommended parlays execute as "
                    "simultaneous separate legs, each independently gated"}
