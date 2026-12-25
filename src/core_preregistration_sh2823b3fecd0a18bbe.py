"""Strategy pre-registration: freeze signal, thresholds, universe and the
exact settlement rule BEFORE the first bet. The file is content-hashed; the
hash is committed to git, so any later edit is visible as a new preregistration
version rather than a silent rewrite. Strategies cannot trade until their
preregistration exists (engine hard-checks this).
"""
import hashlib
import json
import os
import time

import core_naming_sh29aa02aff62bd028a as NAMING

STRATEGIES = {
    "SH2-SIM-EDGE-001": {
        "signal": "Monte-Carlo full-game win prob (Estimator A margin model) minus Kalshi yes price >= +0.04",
        "entry": "buy YES when gates pass >=75% incl. hard G10; side priced from sim prob",
        "exit": "hold to settlement (binary contracts); exit early only on >=$0.10 adverse jump with G2 edge gone",
        "universe": ["NBA", "NFL", "NCAAF", "NCAAMB", "NCAAWB"],
        "thresholds": {"gate_pass_fraction": 0.75, "edge_min": 0.04, "disagree_max": 0.12,
                       "mc_n": 10000, "mc_se_max": 0.010, "luck_z_max": 2.0},
        "sizing": "standardized_1unit_confidence_v1 (see core_sizing)",
        "settlement_rule": "official final score (ESPN summary/result feed) determines YES/NO; "
                           "tie/no-contest follows the Kalshi market settlement text recorded at entry",
        "estimators": "A fundamentals (HA pinned to measured home-win rate) + B market-anchored OOS-weighted",
    },
    "SH2-PROP-9OF10-001": {
        "signal": "player cleared prop line in >=9 of last 10 official games",
        "entry": "daily parlay legs only; each leg priced naive + rho-adjusted (copula)",
        "exit": "hold to settlement of the underlying game/prop market",
        "universe": ["NBA", "NFL", "NCAAF", "NCAAMB", "NCAAWB"],
        "thresholds": {"min_hit_rate_last10": 0.90, "games_window": 10},
        "sizing": "standardized_1unit_confidence_v1 applied to the parlay as one position",
        "settlement_rule": "official player game log / final box score for each leg",
        "estimators": "hit-rate + Gaussian-copula rho from overlapping dates",
    },
    "SH2-NONSPORT-TIMEPRICE-001": {
        "signal": "non-sports Kalshi universes: price-vs-time trend + estimator disagreement vs traded price",
        "entry": "gates G2/G7/G8/G10 adapted (MC = copula/bootstrap of tick history); research lane until OOS n>=20",
        "exit": "settlement or >=$0.10 jump with edge gone",
        "universe": ["weather", "culture", "crypto", "elections", "politics", "tech_science",
                     "mentions", "economics", "commodities", "finance", "companies", "perps", "invest"],
        "thresholds": {"gate_pass_fraction": 0.75, "edge_min": 0.04},
        "sizing": "standardized_1unit_confidence_v1",
        "settlement_rule": "Kalshi market resolution (result field) verified after close",
        "estimators": "A tick-trend regression, B market price (disagreement = headline)",
    },
}


def freeze_all(out_dir: str) -> list[dict]:
    os.makedirs(out_dir, exist_ok=True)
    written = []
    for sid, spec in STRATEGIES.items():
        doc = {"strategy_id": sid, "preregistered_at_epoch": time.time(), **spec}
        blob = json.dumps(doc, sort_keys=True).encode()
        doc["preregistration_sha256"] = hashlib.sha256(blob).hexdigest()
        fname = NAMING.unique_name(f"prereg_{sid}", "json")
        with open(os.path.join(out_dir, fname), "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=2, sort_keys=True)
        written.append({"strategy_id": sid, "file": fname, "sha256": doc["preregistration_sha256"]})
    return written


def is_preregistered(strategy_id: str, out_dir: str) -> bool:
    return strategy_id in STRATEGIES and os.path.isdir(out_dir) and \
        any(strategy_id in f for f in os.listdir(out_dir))
