"""Daily parlays from players who cleared the line in 9 of their last 10.

Every parlay is priced with the measured rho (correlation between legs)
and the naive independence product is printed next to it. Parlays are
PROJECTION surface only until they pass the full gate suite.
"""
from __future__ import annotations

from hd671d2fff09__simulator import cleared_last_10, parlay_price, player_prop_prob


def build_daily_parlays(players: list[dict], lines: dict[str, float], rho: float = 0.10) -> dict:
    """Select 9-of-10 players, price the parlay two ways, rank by edge."""
    legs = []
    for p in players:
        if p["name"] not in lines:
            continue
        if not cleared_last_10(p, lines[p["name"]]):
            continue
        prob = player_prop_prob(p, lines[p["name"]])
        legs.append({"player": p["name"], "line": lines[p["name"]], "p_over": prob["p_over"]})
    legs.sort(key=lambda l: -l["p_over"])
    top = legs[:4]
    pricing = parlay_price([l["p_over"] for l in top], rho) if top else {"naive_product": 0, "rho_adjusted": 0, "rho": rho}
    return {
        "legs": top,
        "all_qualifiers": len(legs),
        "naive_product": pricing["naive_product"],
        "rho_adjusted": pricing["rho_adjusted"],
        "rho": pricing["rho"],
        "note": "Naive product assumes independence; rho-adjusted accounts for measured leg correlation.",
    }
