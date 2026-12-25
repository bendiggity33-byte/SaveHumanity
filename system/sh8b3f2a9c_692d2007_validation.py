"""Ten validation gates per event (logical: validation.py).

A trade requires >= GATE_PASS_THRESHOLD (75%) of gates passed.
With 10 gates: >= 8 passes. Every gate returns evidence — the reasoning
record for accepted AND rejected candidates is built from these.
Gate thresholds vary by event type (sports game / player prop / weather /
market-wide), but the 10-gate skeleton is constant so results are comparable.
"""
from __future__ import annotations
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg

GATE_DEFS = [
    ("G01", "edge_ev",            "Expected value per contract >= MIN_EDGE_EV"),
    ("G02", "estimator_agree",    "Two-estimator disagreement below threshold (headline confidence)"),
    ("G03", "data_freshness",     "Team/player stats retrieved within STATS_MAX_AGE_HOURS with provenance"),
    ("G04", "liquidity",          "Market spread <= 5c (or volume/OI above minimum for non-sports)"),
    ("G05", "sample_size",        "Minimum games/observations behind the estimate"),
    ("G06", "luck_band",          "Relevant team(s) inside |luck z| <= 2 noise band"),
    ("G07", "injury_certainty",   "Injury report fresh AND no unresolved high-impact Questionable without quantified impact"),
    ("G08", "price_move_sanity",  "No unexplained >=$0.10 sharp move in last hour (else requires sourced news)"),
    ("G09", "oos_skill",          "Model out-of-sample log-loss beats naive/market baseline on settled history (or n/a flagged before history exists)"),
    ("G10", "risk_and_dedup",     "1-unit sizing within caps, duplicate client_order_id check, portfolio exposure within limit"),
]

# Per-event-type thresholds
THRESHOLDS = {
    "game":      {"max_disagreement": 0.12, "min_games": 5,  "max_spread": 0.05, "min_recent": 5},
    "prop":      {"max_disagreement": 0.20, "min_games": 5,  "max_spread": 0.06, "min_recent": 10},
    "weather":   {"max_disagreement": 0.15, "min_games": 7,  "max_spread": 0.06, "min_recent": 7},
    "market":    {"max_disagreement": 0.20, "min_games": 10, "max_spread": 0.08, "min_recent": 10},
}

def _g(gid, name, passed, value, evidence, threshold):
    return {"id": gid, "gate": name, "passed": bool(passed), "value": value,
            "evidence": evidence, "threshold": threshold}

def evaluate_gates(ctx: dict, event_type: str = "game") -> dict:
    th = THRESHOLDS.get(event_type, THRESHOLDS["market"])
    gates = []
    ev = ctx.get("ev_per_contract", 0.0)
    gates.append(_g("G01","edge_ev", ev >= cfg.MIN_EDGE_EV, round(ev,4),
                    f"EV/contract ${ev:.4f} vs model p={ctx.get('p_model')} price={ctx.get('price')}", f">= {cfg.MIN_EDGE_EV}"))
    d = ctx.get("disagreement")
    gates.append(_g("G02","estimator_agree", d is not None and d <= th["max_disagreement"],
                    d, f"disagreement={d} (HEADLINE confidence; blend underneath)", f"<= {th['max_disagreement']}"))
    age = ctx.get("stats_age_hours")
    gates.append(_g("G03","data_freshness", age is not None and age <= cfg.STATS_MAX_AGE_HOURS and not ctx.get("fixture_only", False),
                    age, f"stats age={age}h source={ctx.get('stats_source')} fixture_only={ctx.get('fixture_only', False)}",
                    f"<= {cfg.STATS_MAX_AGE_HOURS}h and not fixture-only"))
    spread = ctx.get("spread"); vol = ctx.get("volume_24h")
    liq = (spread is not None and spread <= th["max_spread"]) or (vol is not None and vol >= 100)
    gates.append(_g("G04","liquidity", liq, spread if spread is not None else vol,
                    f"spread={spread} volume24h={vol}", f"spread <= {th['max_spread']} or vol>=100"))
    n = ctx.get("n_games", 0); nr = ctx.get("n_recent", n)
    gates.append(_g("G05","sample_size", n >= th["min_games"] and nr >= min(th["min_recent"], th["min_games"]),
                    {"historical_games": n, "recent_games": nr}, f"games={n} recent={nr}", f">= {th['min_games']}"))
    lz = ctx.get("luck_z_max_abs")
    gates.append(_g("G06","luck_band", lz is not None and lz <= 2.0, lz,
                    f"max |luck z| among involved teams = {lz} (strategy leaning on z outside band is refused)", "<= 2.0"))
    iage = ctx.get("injury_age_hours"); unresolved = ctx.get("injury_unresolved_high", False)
    gates.append(_g("G07","injury_certainty", iage is not None and iage <= cfg.INJURY_MAX_AGE_HOURS and not unresolved,
                    iage, f"injury report age={iage}h unresolved_high={unresolved} revision={ctx.get('injury_revision_time')}",
                    f"<= {cfg.INJURY_MAX_AGE_HOURS}h, none unresolved"))
    sharp = ctx.get("sharp_move_1h_abs", 0.0); news = ctx.get("sharp_move_news_sourced", False)
    gates.append(_g("G08","price_move_sanity", sharp < cfg.SHARP_MOVE_USD or news, sharp,
                    f"|move| last 1h=${sharp} news_sourced={news}", f"< {cfg.SHARP_MOVE_USD} or sourced news"))
    skill = ctx.get("oos_logloss_beats_baseline")
    # Before any settled history exists this gate honestly fails (None) — that is 1 of the 2 allowed failures.
    gates.append(_g("G09","oos_skill", skill is True, skill,
                    "out-of-sample log-loss vs baseline from settled ledger (None = no settled history yet)", "True"))
    gates.append(_g("G10","risk_and_dedup", bool(ctx.get("risk_ok")) and not ctx.get("duplicate"),
                    {"risk_ok": ctx.get("risk_ok"), "duplicate": ctx.get("duplicate"),
                     "units": ctx.get("units"), "exposure_usd": ctx.get("exposure_usd")},
                    "1-unit sizing caps + deterministic client_order_id dedup + exposure limit", "risk_ok and not duplicate"))
    passed = sum(1 for g in gates if g["passed"])
    frac = passed / len(gates)
    return {"gates": gates, "n_passed": passed, "n_gates": len(gates), "pass_fraction": frac,
            "trade_allowed": frac >= cfg.GATE_PASS_THRESHOLD,
            "event_type": event_type,
            "summary": f"{passed}/{len(gates)} gates passed ({frac:.0%}); threshold {cfg.GATE_PASS_THRESHOLD:.0%} -> {'ALLOW' if frac>=cfg.GATE_PASS_THRESHOLD else 'BLOCK'}",
            "failed_gates": [g["id"]+":"+g["gate"] for g in gates if not g["passed"]]}
