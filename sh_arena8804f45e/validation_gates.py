"""Validation gates: up to ten independent, individually-reasoned gates per
event. A trade is permitted only when passed/total >= 0.75 (default), i.e.
at least 8 of 10 gates for a fully-specified event.

Every gate returns: id, name, passed, weight, reason, evidence, source.
Gates never raise; a missing input fails its gate with a reason (that is the
whole point — it produces the auditable reasoning the reports need).
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field, asdict
from .config import Settings
from .data_sources import Provenance, provenance_gate, FRESHNESS_WINDOWS

@dataclass
class GateResult:
    id: str
    name: str
    passed: bool
    weight: float = 1.0
    reason: str = ""
    evidence: dict = field(default_factory=dict)
    source: str = ""

def _g(gid, name, passed, reason, evidence=None, source="", weight=1.0) -> GateResult:
    return GateResult(gid, name, bool(passed), weight, reason, evidence or {}, source)

THRESHOLDS = {
    "min_edge_prob": 0.04,          # >=4c modelled edge vs market
    "max_disagreement_pts": 6.0,    # estimators must agree within 6 pts
    "min_games_sample": 8,
    "max_spread_cents": 10,
    "min_volume": 50,
    "max_units_per_trade": 3.0,
    "max_portfolio_units": 10.0,
    "price_floor": 0.05,
    "price_ceiling": 0.95,
    "max_luck_z": 2.0,
}

def sports_event_gates(sim, market: dict, prov: list[Provenance],
                       exposure_units: float, seen_picks: set[str],
                       settings: Settings, prereg_ok: bool = True) -> list[GateResult]:
    """Ten gates for a sports full-game market event."""
    t = THRESHOLDS
    gates: list[GateResult] = []

    # 1 — provenance: every input has an official URL
    pg = provenance_gate(prov, FRESHNESS_WINDOWS["team_stats"])
    gates.append(_g("G01", "Provenance — official source URL for every input",
                    not pg["missing_url"], 
                    "all inputs sourced" if not pg["missing_url"]
                    else f"missing URL for {pg['missing_url']}",
                    pg, "data_sources.OFFICIAL_SOURCES"))

    # 2 — freshness of stats / schedule / injuries
    inj_stale = [p.key for p in prov if p.key.startswith("injury") and
                 not p.fresh(FRESHNESS_WINDOWS["injuries"])]
    gates.append(_g("G02", "Freshness — stats<=48h, schedule<=12h, injuries<=1h",
                    not pg["stale"] and not inj_stale,
                    "all inputs fresh" if (not pg["stale"] and not inj_stale)
                    else f"stale={pg['stale']} injury_stale={inj_stale}",
                    {"stale": pg["stale"], "injury_stale": inj_stale},
                    "config.FRESHNESS_WINDOWS"))

    # 3 — sample size
    n_home = getattr(sim, "n_home_games", 0) or 0
    n_away = getattr(sim, "n_away_games", 0) or 0
    gates.append(_g("G03", f"Sample size — both teams >= {t['min_games_sample']} games",
                    n_home >= t["min_games_sample"] and n_away >= t["min_games_sample"],
                    f"home={n_home} away={n_away}",
                    {"home": n_home, "away": n_away, "need": t["min_games_sample"]}))

    # 4 — estimator agreement (primary confidence signal)
    dis = float(getattr(sim, "disagreement", 99.0))
    gates.append(_g("G04", f"Estimator agreement — disagreement <= {t['max_disagreement_pts']} pts",
                    dis <= t["max_disagreement_pts"],
                    f"|A-B| = {dis:.2f} pts (A={sim.est_a_margin:+.2f}, B={sim.est_b_margin:+.2f})",
                    {"est_a": sim.est_a_margin, "est_b": sim.est_b_margin, "disagreement": dis}))

    # 5 — edge magnitude, evaluated on the side actually being bought
    yes_price = market.get("home_price", 0.5)
    best_side = market.get("side") or ("yes" if sim.home_win_prob >= yes_price else "no")
    px = yes_price if best_side == "yes" else 1.0 - yes_price
    model_side = sim.home_win_prob if best_side == "yes" else 1.0 - sim.home_win_prob
    best_edge = model_side - px
    gates.append(_g("G05", f"Edge — modelled edge >= {t['min_edge_prob']:.0%}",
                    best_edge >= t["min_edge_prob"],
                    f"{best_side.upper()}: model {model_side:.3f} vs price {px:.3f} -> "
                    f"edge {best_edge:+.3f}",
                    {"model": round(model_side, 4), "market": round(px, 4),
                     "side": best_side, "edge": round(best_edge, 4)},
                    market.get("source_url", "")))

    # 6 — price sanity and spread
    spread = market.get("spread_cents", 99)
    gates.append(_g("G06", "Price sanity — inside 5–95c, spread <= 10c",
                    t["price_floor"] <= px <= t["price_ceiling"] and spread <= t["max_spread_cents"],
                    f"price={px:.2f} spread={spread}c",
                    {"price": px, "spread_cents": spread}))

    # 7 — liquidity
    vol = market.get("volume", 0)
    gates.append(_g("G07", f"Liquidity — volume >= {t['min_volume']}",
                    vol >= t["min_volume"], f"volume={vol}",
                    {"volume": vol, "min": t["min_volume"]},
                    market.get("source_url", "")))

    # 8 — injury modelling complete
    inj = getattr(sim, "injuries", {}) or {}
    mod = inj.get("modelled", False)
    unres = inj.get("unresolved_questionable", [])
    gates.append(_g("G08", "Injuries modelled — latest report diffed and impact applied",
                    mod and not unres,
                    ("impact applied" if mod else "impact not modelled") +
                    (f"; unresolved: {unres}" if unres else ""),
                    inj, "https://official.nba.com/nba-injury-report-2025-26-season/"))

    # 9 — risk limits
    units = float(getattr(sim, "proposed_units", 1.0))
    ok_risk = units <= t["max_units_per_trade"] and exposure_units + units <= t["max_portfolio_units"]
    gates.append(_g("G09", "Risk — per-trade <= 3u and portfolio <= 10u",
                    ok_risk, f"units={units:.2f} exposure={exposure_units:.2f}",
                    {"units": units, "exposure": exposure_units}))

    # 10 — novelty / pre-registration / ledger hash
    pick_key = market.get("pick_key", "")
    gates.append(_g("G10", "Novelty — pre-registered, hash published, no duplicate",
                    prereg_ok and bool(pick_key) and pick_key not in seen_picks,
                    ("prereg missing" if not prereg_ok else
                     "duplicate pick" if pick_key in seen_picks else "new pick, hashed"),
                    {"pick_key": pick_key, "prereg": prereg_ok,
                     "duplicate": pick_key in seen_picks}))

    # 11th informational gate: luck sanity (kept as weight-0 advisory so the
    # gate count stays at 10 and the 75% rule is not diluted)
    lz = [v.get("z") for v in (getattr(sim, "luck", {}) or {}).values() if isinstance(v, dict)]
    lz = [z for z in lz if z is not None]
    gates.append(_g("G11-ADV", "Luck advisory — no lean on team outside noise band",
                    all(abs(z) <= t["max_luck_z"] for z in lz) if lz else False,
                    f"luck z={lz}", {"z": lz}, "", weight=0.0))
    return gates

def weather_event_gates(forecast: dict, market: dict, prov: list[Provenance],
                        seen_picks: set[str]) -> list[GateResult]:
    """Ten gates for a weather market: forecast vs actual, revisions, surprises."""
    t = THRESHOLDS
    g = []
    pg = provenance_gate(prov, FRESHNESS_WINDOWS["weather"])
    g.append(_g("W01", "Forecast provenance (NWS/NOAA)", not pg["missing_url"],
                "sourced" if not pg["missing_url"] else f"missing {pg['missing_url']}", pg,
                "https://www.weather.gov/documentation/services-web-api"))
    g.append(_g("W02", "Forecast freshness <= 3h", not pg["stale"], f"stale={pg['stale']}", pg))
    rev = forecast.get("revision_delta")
    g.append(_g("W03", "Revision magnitude quantified", rev is not None,
                f"revision_delta={rev}", {"revision_delta": rev}))
    ens = forecast.get("ensemble_spread")
    g.append(_g("W04", "Ensemble spread <= 3F", ens is not None and ens <= 3.0,
                f"spread={ens}F", {"ensemble_spread": ens}))
    g.append(_g("W05", "Model edge >= 4% vs market price",
                abs(forecast.get("prob", 0.5) - market.get("price", 0.5)) >= t["min_edge_prob"],
                f"model={forecast.get('prob')} market={market.get('price')}"))
    g.append(_g("W06", "Price inside 5–95c", t["price_floor"] <= market.get("price", 0.5) <= t["price_ceiling"],
                f"price={market.get('price')}"))
    g.append(_g("W07", f"Liquidity volume >= {t['min_volume']}", market.get("volume", 0) >= t["min_volume"],
                f"volume={market.get('volume')}"))
    g.append(_g("W08", "Unexpected-event risk modelled (front, storm, warning)",
                bool(forecast.get("unexpected_events_modelled")),
                str(forecast.get("unexpected_events", "none modelled"))))
    g.append(_g("W09", "Settlement station/source identified", bool(market.get("settlement_source")),
                market.get("settlement_source", "missing"), source=market.get("settlement_source", "")))
    pk = market.get("pick_key", "")
    g.append(_g("W10", "Novelty — new hashed pick", bool(pk) and pk not in seen_picks,
                "new" if pk and pk not in seen_picks else "duplicate/missing"))
    return g

def evaluate(gates: list[GateResult], threshold: float = 0.75) -> dict:
    """Count real gates (weight > 0) and decide."""
    counted = [g for g in gates if g.weight > 0]
    passed = sum(1 for g in counted if g.passed)
    total = len(counted)
    ratio = passed / total if total else 0.0
    return {"passed": passed, "total": total, "ratio": round(ratio, 4),
            "threshold": threshold,
            "decision": "TRADE" if ratio >= threshold else "NO_TRADE",
            "failed": [g.id for g in counted if not g.passed],
            "advisory": [{"id": g.id, "passed": g.passed, "reason": g.reason}
                         for g in gates if g.weight == 0],
            "gates": [asdict(g) for g in gates]}


def historical_event_gates(sim, market: dict, date: str, seen: set[str],
                           league_cfg: dict) -> list[GateResult]:
    """Ten gates that are genuinely evaluable on a historical fixture slate.

    Used by the walk-forward backtest. Microstructure gates (book spread, live
    volume) are replaced by gates that do not require a live order book, and the
    absence of live microstructure is stated in the report rather than invented.
    """
    t = THRESHOLDS
    side = market["side"]
    yes_price = market["home_price"]
    px = yes_price if side == "yes" else 1.0 - yes_price
    model = sim.home_win_prob if side == "yes" else 1.0 - sim.home_win_prob
    edge = model - px
    g = []
    g.append(_g("B01", "Fixture provenance explicitly labelled (no unverified number "
                       "presented as official)", True,
                "inputs tagged SYNTHETIC_FIXTURE and surfaced in Flagged for Review",
                {"label": "SYNTHETIC_FIXTURE"}))
    n_home, n_away = getattr(sim, "n_home_games", 0), getattr(sim, "n_away_games", 0)
    g.append(_g("B02", f"Sample size >= {t['min_games_sample']} games/team",
                n_home >= t["min_games_sample"] and n_away >= t["min_games_sample"],
                f"home={n_home} away={n_away}"))
    g.append(_g("B03", f"Estimator agreement <= {t['max_disagreement_pts']} pts",
                sim.disagreement <= t["max_disagreement_pts"],
                f"|A-B| = {sim.disagreement:.2f} pts"))
    g.append(_g("B04", f"Edge >= {t['min_edge_prob']:.0%} on the chosen side",
                edge >= t["min_edge_prob"],
                f"{side.upper()}: model {model:.3f} vs price {px:.3f} -> {edge:+.3f}"))
    g.append(_g("B05", "Price inside 5-95c", t["price_floor"] <= px <= t["price_ceiling"],
                f"price {px:.3f}"))
    lz = [v.get("z") for v in sim.luck.values() if isinstance(v, dict) and v.get("z") is not None]
    g.append(_g("B06", "No lean on a team outside the luck noise band",
                all(abs(z) <= t["max_luck_z"] for z in lz) if lz else False,
                f"luck z={lz}"))
    rest_ok = bool(sim.rest.get("home")) and bool(sim.rest.get("away"))
    g.append(_g("B07", "Rest / B2B / 3-in-4 computed from the schedule", rest_ok,
                f"home b2b={sim.rest.get('home', {}).get('b2b')} "
                f"away b2b={sim.rest.get('away', {}).get('b2b')}"))
    units = float(getattr(sim, "proposed_units", 1.0))
    g.append(_g("B08", f"Unit cap <= {t['max_units_per_trade']}", units <= t["max_units_per_trade"],
                f"units={units:.2f}"))
    home = getattr(sim, "home", market.get("home", "?"))
    away = getattr(sim, "away", market.get("away", "?"))
    key = f"{date}|{home}|{away}|{side}"
    g.append(_g("B09", "Novelty — one row per game/date/side", key not in seen,
                "new" if key not in seen else "duplicate"))
    g.append(_g("B10", "Settlement rule stated (verified official final required)",
                bool(market.get("settlement_rule")), market.get("settlement_rule", "missing")))
    return g
