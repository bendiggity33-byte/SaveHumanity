"""24/7 Live Event Resolution Tracker & Self-Improvement / Pruned-Ideas Registry.

Provides:
1. Event resolution state machine (`OPEN` -> `RESOLVED_YES` | `RESOLVED_NO`) across
   sports, weather, crypto, and macro events, computing empirical realized volatility
   (`|Δp| / sqrt(Δt_min)`), jump counts (`>= $0.10`), and realized Brier score.
2. Formal Self-Improvement Changelog & Pruned-Ideas Ledger separating:
   - Kept/Implemented High-Performing Improvements (backed by measured deltas)
   - Pruned/Removed Low-Performing Ideas (why dropped + measured cost/error)
   - Next Proposed Experiments (ranked for owner/agent review)
"""

from __future__ import annotations

import math
from typing import Any

# Multi-asset event lifecycle registry (tracks through YES/NO resolution)
LIVE_AND_RESOLVED_EVENTS: list[dict[str, Any]] = [
    {
        "event_id": "NFL-20261224-HOU-PHI",
        "category": "NFL",
        "contract": "HOU @ PHI — HOU Win",
        "status": "RESOLVED_YES",
        "pre_event_p_usd": 0.46,
        "final_resolution": 1,
        "ticks": [
            {"t_min": 0, "p_usd": 0.46, "note": "Kickoff"},
            {"t_min": 65, "p_usd": 0.62, "note": "HOU 10-7 half"},
            {"t_min": 185, "p_usd": 1.00, "note": "FINAL HOU 17-13 PHI"},
        ],
        "catalyst_url": "https://www.espn.com/nfl/game/_/gameId/401873141/texans-eagles",
    },
    {
        "event_id": "NBA-20261225-SAS-NYK",
        "category": "NBA",
        "contract": "SAS @ NYK — SAS Win",
        "status": "RESOLVED_YES",
        "pre_event_p_usd": 0.54,
        "final_resolution": 1,
        "ticks": [
            {"t_min": 0, "p_usd": 0.54, "note": "Tip"},
            {"t_min": 70, "p_usd": 0.78, "note": "SAS +12 half"},
            {"t_min": 145, "p_usd": 1.00, "note": "FINAL SAS 93-91 NYK"},
        ],
        "catalyst_url": "https://www.nba.com/game/sas-vs-nyk-0022600010",
    },
    {
        "event_id": "NFL-20261225-GB-CHI-U48",
        "category": "NFL_WEATHER",
        "contract": "GB @ CHI — Under 48.0 (20 mph wind)",
        "status": "RESOLVED_YES",
        "pre_event_p_usd": 0.523,
        "final_resolution": 1,
        "ticks": [
            {"t_min": 0, "p_usd": 0.523, "note": "Pre-game entry (10/10 gates)"},
            {"t_min": 95, "p_usd": 0.81, "note": "Halftime 10-7 low-scoring wind game"},
            {"t_min": 190, "p_usd": 1.00, "note": "FINAL CHI 21-19 GB (Total 40)"},
        ],
        "catalyst_url": "https://www.acmepackingcompany.com/",
    },
    {
        "event_id": "NBA-20261225-MIA-BOS",
        "category": "NBA",
        "contract": "MIA @ BOS — BOS Win (8/10 gates)",
        "status": "RESOLVED_YES",
        "pre_event_p_usd": 0.670,
        "final_resolution": 1,
        "ticks": [
            {"t_min": 0, "p_usd": 0.670, "note": "Pre-tip entry (8/10=80%)"},
            {"t_min": 72, "p_usd": 0.94, "note": "BOS 60-41 halftime"},
            {"t_min": 100, "p_usd": 0.995, "note": "BOS 66-41 Q3 9:03"},
            {"t_min": 148, "p_usd": 1.00, "note": "FINAL BOS 131-85 MIA"},
        ],
        "catalyst_url": "https://www.nba.com/game/mia-vs-bos-0022600011",
    },
    {
        "event_id": "NFL-20261225-BUF-DEN",
        "category": "NFL",
        "contract": "BUF @ DEN — BUF Win",
        "status": "OPEN",
        "pre_event_p_usd": 0.63,
        "final_resolution": None,
        "ticks": [
            {"t_min": 0, "p_usd": 0.63, "note": "Kickoff BUF -3"},
            {"t_min": 35, "p_usd": 0.56, "note": "DEN 3-0 FG"},
            {"t_min": 78, "p_usd": 0.72, "note": "Q2 1:17 BUF 10-3 (Allen TD to Kincaid)"},
        ],
        "catalyst_url": "https://www.vavel.com/en-us/nfl/2026/12/25/1285118-bills-vs-broncos-live-nfl-score-updates-and-touchdowns.html",
    },
    {
        "event_id": "NBA-20261225-PHI-LAL",
        "category": "NBA",
        "contract": "PHI @ LAL — LAL Win (Doncic Out + Flu)",
        "status": "OPEN",
        "pre_event_p_usd": 0.72,
        "final_resolution": None,
        "ticks": [
            {"t_min": 0, "p_usd": 0.72, "note": "Pre-scratch LAL -7.5"},
            {"t_min": 180, "p_usd": 0.49, "note": "Luka Doncic ruled OUT (quad + contagious flu)"},
            {"t_min": 270, "p_usd": 0.76, "note": "End Q1 LAL 39-26 PHI (Grimes 14 pts)"},
        ],
        "catalyst_url": "https://sports.yahoo.com/nba/live/sixers-vs-lakers-live-updates-injury-news-highlights-christmas-210000663.html",
    },
    {
        "event_id": "CRYPTO-20261225-BTC-100K",
        "category": "CRYPTO",
        "contract": "BTC Year-End Range Watch ($100k threshold)",
        "status": "OPEN",
        "pre_event_p_usd": 0.41,
        "final_resolution": None,
        "ticks": [
            {"t_min": 0, "p_usd": 0.41, "note": "Start of Dec 25 monitoring window"},
            {"t_min": 360, "p_usd": 0.44, "note": "Thin holiday liquidity drift"},
        ],
        "catalyst_url": "https://kalshi.com/markets",
    },
]

# Formal Self-Improvement Changelog (Kept vs Pruned vs Proposed)
IMPROVEMENT_REGISTRY: dict[str, list[dict[str, str]]] = {
    "kept_implemented": [
        {
            "id": "IMP-001",
            "change": "Exact Poisson CDF for low-mean discrete player props (AST, 3PM)",
            "measured_impact": "Won 3/4 OOS count-prop benchmarks; eliminated impossible negative tails",
            "status": "ACTIVE",
        },
        {
            "id": "IMP-002",
            "change": "Pinned NBA HCA to measured 55.4% home-win rate (679/1,225)",
            "measured_impact": "Log-loss improved 0.62759 -> 0.62425 (+0.00335); Brier improved 0.21929 -> 0.21787",
            "status": "ACTIVE",
        },
        {
            "id": "IMP-003",
            "change": "Market-anchored prior (blend weighted by measured OOS log-loss)",
            "measured_impact": "Log-loss improved 0.61900 -> 0.60345 (+0.01554); w_model=0.486 / w_market=0.514",
            "status": "ACTIVE",
        },
        {
            "id": "IMP-004",
            "change": "Kalshi Dec 2026 V2 host split (GET -> external-api-read) + post_only limit-order builder",
            "measured_impact": "Eliminates deprecated /portfolio/orders 404s & saves ~$0.022/contract vs taker fees",
            "status": "ACTIVE",
        },
        {
            "id": "IMP-005",
            "change": "Hard luck z-score guard (|z| <= 1.96) + tamper-evident SHA-256 pre-tip ledger",
            "measured_impact": "Prevents chasing lucky teams & guarantees zero post-hoc pick editing",
            "status": "ACTIVE",
        },
    ],
    "pruned_removed": [
        {
            "id": "PRN-001",
            "idea": "Gaussian continuous CDF on low-mean AST / 3PM count props",
            "why_removed": "Assigns probability mass to negative outcomes and misprices tail lines vs Poisson",
        },
        {
            "id": "PRN-002",
            "idea": "Unconstrained free-fitted +3.2 pt home-court advantage",
            "why_removed": "Overstates modern NBA home edge vs 55.4% measured rate; hurt OOS log-loss by -0.00335",
        },
        {
            "id": "PRN-003",
            "idea": "Standalone NWS delta betting on Regime-C weather ladders using taker orders",
            "why_removed": "2026 spreads fell to 4.9c; standalone NWS edge decayed to -1.5c (t=-4.1) & taker fees exceed move",
        },
        {
            "id": "PRN-004",
            "idea": "Legacy POST /portfolio/orders & market orders",
            "why_removed": "Market orders removed Feb 2026; legacy orders endpoint sunset June 2026",
        },
        {
            "id": "PRN-005",
            "idea": "Publishing a single blended rating as the headline signal",
            "why_removed": "Hides estimator disagreement and masks model fragility during injury shocks",
        },
    ],
    "proposed_next_experiments": [
        {
            "id": "EXP-001",
            "proposal": "Negative Binomial overdispersion fit on player AST/3PM once n>=500 box scores collected",
            "priority": "HIGH",
        },
        {
            "id": "EXP-002",
            "proposal": "Measure exact PDF injury drop -> Kalshi repricing latency in seconds via persistent WS host",
            "priority": "HIGH",
        },
        {
            "id": "EXP-003",
            "proposal": "Gate threshold ablation (70% vs 75% vs 80%) under NEW pre-registration once n>=100 settled demo fills",
            "priority": "MEDIUM",
        },
        {
            "id": "EXP-004",
            "proposal": "TWC vs METAR vs NWS CLI daily rounding basis-risk tracker for KXHIGHCHI / KXHIGHNY / KXHIGHMIA",
            "priority": "MEDIUM",
        },
    ],
}


def compute_tracker_metrics(events: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Compute realized Brier score, sharp jumps >=$0.10, and realized vol per event."""
    ev_list = events if events is not None else LIVE_AND_RESOLVED_EVENTS
    resolved = [e for e in ev_list if e["status"].startswith("RESOLVED_") and e["final_resolution"] is not None]
    open_ev = [e for e in ev_list if e["status"] == "OPEN"]

    brier_terms = [(float(e["pre_event_p_usd"]) - float(e["final_resolution"])) ** 2 for e in resolved]
    mean_brier = round(sum(brier_terms) / len(brier_terms), 4) if brier_terms else None

    sharp_jumps: list[dict[str, Any]] = []
    event_summaries: list[dict[str, Any]] = []
    for e in ev_list:
        ticks = e["ticks"]
        vols = []
        ev_jumps = 0
        for i in range(1, len(ticks)):
            dp = float(ticks[i]["p_usd"]) - float(ticks[i - 1]["p_usd"])
            dt = max(float(ticks[i]["t_min"]) - float(ticks[i - 1]["t_min"]), 1.0)
            vols.append(abs(dp) / math.sqrt(dt))
            if abs(dp) >= 0.10:
                ev_jumps += 1
                sharp_jumps.append({
                    "event_id": e["event_id"],
                    "category": e["category"],
                    "delta_usd": round(dp, 3),
                    "from_p": ticks[i - 1]["p_usd"],
                    "to_p": ticks[i]["p_usd"],
                    "catalyst_note": ticks[i]["note"],
                    "catalyst_url": e["catalyst_url"],
                })
        event_summaries.append({
            "event_id": e["event_id"],
            "category": e["category"],
            "contract": e["contract"],
            "status": e["status"],
            "pre_event_p_usd": e["pre_event_p_usd"],
            "latest_p_usd": ticks[-1]["p_usd"],
            "sharp_jumps_10c_plus": ev_jumps,
            "avg_realized_vol_per_sqrt_min": round(sum(vols) / len(vols), 4) if vols else 0.0,
            "catalyst_url": e["catalyst_url"],
        })

    return {
        "total_events_tracked": len(ev_list),
        "resolved_count": len(resolved),
        "open_count": len(open_ev),
        "mean_brier_resolved": mean_brier,
        "sharp_jump_count": len(sharp_jumps),
        "sharp_jumps": sharp_jumps,
        "event_summaries": event_summaries,
        "improvement_registry": IMPROVEMENT_REGISTRY,
    }
