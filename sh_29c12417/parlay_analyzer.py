"""9-of-10 player prop parlay analyzer with naive vs rho-adjusted pricing (sh_29c12417)."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


def price_parlay_naive_and_rho(leg_probs: list[float], rho: float = 0.15) -> dict[str, float]:
    """Price a parlay using both naive product and correlation-adjusted (rho) probability.

    Uses a Gaussian-copula-inspired pairwise correlation adjustment bounded to [0, 1].
    """
    if not leg_probs:
        return {"naive_prob": 0.0, "rho_adjusted_prob": 0.0, "rho": rho, "edge_multiplier": 1.0}

    naive = 1.0
    for p in leg_probs:
        naive *= max(0.0, min(1.0, float(p)))

    n = len(leg_probs)
    if n < 2 or rho == 0.0:
        adj = naive
    else:
        # Pairwise correlation uplift/discount scaled by average leg probability
        avg_p = sum(leg_probs) / n
        adj = naive * (1.0 + rho * (n - 1) * (1.0 - avg_p))
        adj = max(0.0, min(1.0, adj))

    return {
        "naive_prob": round(naive, 6),
        "rho_adjusted_prob": round(adj, 6),
        "rho": round(rho, 4),
        "edge_multiplier": round(adj / naive, 4) if naive > 0 else 1.0,
    }


def analyze_parlays_file(parlays_path: Path) -> dict[str, Any]:
    """Read parlays JSON (read-only) and compute naive vs rho-adjusted pricing."""
    if not parlays_path.exists():
        return {"parlay_count": 0, "parlays": []}

    raw = json.loads(parlays_path.read_text(encoding="utf-8"))
    items = raw if isinstance(raw, list) else raw.get("parlays", [])
    results = []
    for idx, item in enumerate(items):
        legs = item.get("legs") or item.get("leg_probs") or []
        probs = [
            float(l["prob"] if isinstance(l, dict) and "prob" in l else l)
            for l in legs
            if isinstance(l, (int, float)) or (isinstance(l, dict) and "prob" in l)
        ]
        rho = float(item.get("rho", 0.15))
        priced = price_parlay_naive_and_rho(probs, rho=rho)
        results.append({
            "parlay_id": item.get("id", f"parlay_{idx}"),
            "num_legs": len(probs),
            **priced,
        })
    return {"parlay_count": len(results), "parlays": results}
