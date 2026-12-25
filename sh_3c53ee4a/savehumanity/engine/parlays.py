"""Daily player-prop parlays: legs are players who cleared their line in
>= 9 of their last 10 games (playable legs use market lines). Every parlay
is priced with the measured-rho correlated model AND the naive product,
side by side — never withheld, never independence-only.
"""
from __future__ import annotations

from ..models import PlayerLog
from ..simulation import hits_in_last, measured_rho, price_parlay


def find_due_legs(players: list[PlayerLog], lines: dict[str, float]) -> list[PlayerLog]:
    """Players clearing their current market line in >=9 of last 10."""
    out = []
    for p in players:
        line = lines.get(p.player)
        if line is None or len(p.points) < 10:
            continue
        if hits_in_last(p, line, 10) >= 9:
            out.append(p)
    return out


def build_parlay(players: list[PlayerLog], lines: dict[str, float], *,
                 max_legs: int = 4) -> dict | None:
    """Highest clear-rate legs first; rho measured from the first two legs
    with enough shared history (documented when unmeasurable)."""
    due = find_due_legs(players, lines)
    if len(due) < 2:
        return None
    due.sort(key=lambda p: -hits_in_last(p, lines[p.player], 10))
    legs_players = due[:max_legs]
    rho = None
    if len(legs_players) >= 2:
        rho = measured_rho(legs_players[0], legs_players[1])
    legs = [(p.player, p, lines[p.player]) for p in legs_players]
    priced = price_parlay(legs, rho=rho)
    priced["selection_rule"] = "cleared line in >=9 of last 10 games (official game logs)"
    priced["fair_price_correlated"] = priced["correlated_prob"]
    priced["fair_price_naive_product"] = priced["naive_product_prob"]
    if priced["naive_product_prob"] > 0:
        priced["naive_overstatement_ratio"] = priced["naive_product_prob"] / max(priced["correlated_prob"], 1e-9)
    return priced
