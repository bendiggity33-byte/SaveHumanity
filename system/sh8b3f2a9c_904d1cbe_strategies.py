"""Strategy registry, pre-registration freeze, 1-unit sizing (logical: strategies.py).

Freeze rule: a strategy's pre-registration file (signal, thresholds,
universe, exact settlement rule) is hashed and committed BEFORE its first
bet. `freeze_preregistration()` refuses to overwrite an existing freeze.
1-unit confidence sizing: 1 unit = UNIT_USD risk. Units scale with
quarter-Kelly capped at MAX_UNITS, floored by estimator agreement.
"""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
try:
    from . import sh8b3f2a9c_0b133c93_config as cfg
except ImportError:
    import sh8b3f2a9c_0b133c93_config as cfg

PREREG_VERSION = "v1-2026-12-25"

STRATEGIES = {
    "sim_edge_1unit": {
        "signal": "Full-game Monte Carlo p (two-estimator blend, market-anchored) minus Kalshi market price >= MIN_EDGE_EV",
        "thresholds": {"min_ev_usd": cfg.MIN_EDGE_EV, "gate_pass_fraction": cfg.GATE_PASS_THRESHOLD,
                       "max_disagreement": 0.12, "unit_usd": cfg.UNIT_USD, "max_units": cfg.MAX_UNITS},
        "universe": ["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"],
        "settlement": "Official final score (ESPN scoreboard / league official) determines winner; Kalshi market result is the cash settlement. One row per game: date, teams, final score, quarter scores.",
        "exit_rule": "Hold to settlement, OR exit early only if price < entry - 0.10 sharp adverse move with sourced news OR estimator disagreement breaches 0.20 after injury news; reason logged.",
    },
    "prop_9of10_parlay_leg": {
        "signal": "Player cleared prop line in >=9 of last 10 games AND Normal-sim p_over >= line-implied market p",
        "thresholds": {"min_cleared": 9, "gate_pass_fraction": cfg.GATE_PASS_THRESHOLD},
        "universe": ["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"],
        "settlement": "Official player game log for that game (points/yards/etc > line). Pushes excluded and logged.",
        "exit_rule": "Legs are priced as parlays with copula rho; no standalone exit — parlay settles on all legs or loses on first failed leg per contract terms (disclosed).",
    },
    "weather_forecast_revision": {
        "signal": "Kalshi weather market price vs NWS forecast-implied probability; trade only on forecast REVISION events, not stale forecasts",
        "thresholds": {"min_ev_usd": cfg.MIN_EDGE_EV, "gate_pass_fraction": cfg.GATE_PASS_THRESHOLD},
        "universe": ["weather"],
        "settlement": "Kalshi market result field vs settlement source named in market rules (e.g. NWS station). Forecast vs actual vs revision logged separately.",
        "exit_rule": "Exit if forecast revision reverses edge by >$0.10; reason + forecast timestamps logged.",
    },
    "time_price_sharp_move": {
        "signal": "OBSERVATIONAL ONLY: track >=$0.10 price moves with timestamps + news search. No auto-bet on sharp move alone (adverse-selection risk).",
        "thresholds": {"sharp_move_usd": cfg.SHARP_MOVE_USD},
        "universe": cfg.KALSHI_CATEGORIES,
        "settlement": "n/a observational",
        "exit_rule": "n/a",
    },
}

def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def prereg_hash(strategy_id: str) -> str:
    doc = {"strategy": strategy_id, "version": PREREG_VERSION, "spec": STRATEGIES[strategy_id]}
    return hashlib.sha256(canonical(doc).encode()).hexdigest()

def freeze_preregistration(strategy_id: str, registry_dir: Path) -> Path:
    registry_dir = Path(registry_dir); registry_dir.mkdir(parents=True, exist_ok=True)
    logical = f"{strategy_id}__{PREREG_VERSION}.json"
    h8 = hashlib.sha256(logical.encode()).hexdigest()[:8]
    path = registry_dir / f"sh8b3f2a9c_{h8}_{logical}"
    doc = {"strategy": strategy_id, "version": PREREG_VERSION,
           "frozen_at": datetime.now(timezone.utc).isoformat(),
           "sha256": prereg_hash(strategy_id), "spec": STRATEGIES[strategy_id]}
    if path.exists():
        existing = json.loads(path.read_text())
        if existing.get("sha256") != doc["sha256"]:
            raise RuntimeError(f"Pre-registration hash mismatch for {strategy_id}: frozen file differs — new version required")
        return path
    path.write_text(json.dumps(doc, indent=2, sort_keys=True))
    return path

def freeze_all(registry_dir) -> list[Path]:
    return [freeze_preregistration(s, Path(registry_dir)) for s in STRATEGIES]

def one_unit_sizing(p_model: float, price: float, disagreement: float) -> dict:
    """Standardized 1-unit confidence sizing, applied per event from simulation results."""
    from sh8b3f2a9c_79264872_simulation import kelly, ev
    k = kelly(p_model, price)
    units_kelly = cfg.KELLY_FRACTION * k * 10  # scale so typical edge -> ~1-2 units (documented, capped below)
    # Agreement scaler: HIGH agreement 1.0, MEDIUM 0.7, LOW 0.4
    agree = 1.0 if disagreement < 0.05 else (0.7 if disagreement < 0.12 else 0.4)
    units = max(0.0, min(cfg.MAX_UNITS, units_kelly * agree))
    if ev(p_model, price) <= 0: units = 0.0
    elif units < 0.5 and ev(p_model, price) >= cfg.MIN_EDGE_EV: units = 0.5  # minimum meaningful unit step
    risk_usd = units * cfg.UNIT_USD
    contracts = (risk_usd / price) if price > 0 else 0.0
    return {"units": round(units, 3), "risk_usd": round(risk_usd, 2),
            "contracts_at_price": round(contracts, 2), "kelly": round(k, 4),
            "agreement_scaler": agree, "ev_per_contract": round(ev(p_model, price), 4),
            "unit_usd": cfg.UNIT_USD,
            "formula": "units=min(3, 0.25*kelly(p,price)*10*agreement); risk=units*$1; contracts=risk/price"}
