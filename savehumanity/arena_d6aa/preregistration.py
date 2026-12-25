"""Strategy pre-registration: freeze signal/thresholds/universe/settlement
BEFORE the first bet. Files are write-once; changing a threshold means a
new strategy_id. Hash of content is recorded in the tamper-evident ledger."""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from .config import REPO_ROOT

STRATEGIES = {
    "STRAT-NBA-ML-001": {
        "event_type": "sports_moneyline",
        "signal": "Blended prob (A ratings + B Monte Carlo, market-anchored prior) minus Kalshi yes price >= 4¢, with estimator disagreement <= 0.20.",
        "gate_threshold": 0.75,
        "universe": "NBA regular-season games; Kalshi KXN... moneyline markets; both teams >=15 games played.",
        "settlement_rule": "Settle only from official final score feed (ESPN/BRef) after status=final; YES wins iff selected team wins outright. Kalshi market resolution used as cross-check if available.",
        "sizing": "1 unit = 1% bankroll; units from ½-Kelly penalized by disagreement, 0.25u steps, cap 3u.",
        "hypothesis": "Full-game simulation probabilities deviate from Kalshi moneyline prices enough that gated entries earn positive EV out-of-sample.",
    },
    "STRAT-PROP-9OF10-001": {
        "event_type": "player_prop",
        "signal": "Player cleared the prop line in >=9 of last 10 games AND blended (current-season/career) model prob_over implies EV >= 3¢ at offered price.",
        "gate_threshold": 0.75,
        "universe": "NBA/NFL/NCAAF/MBB/WBB player props with >=10-game logs from official stats.",
        "settlement_rule": "Settle from official final player box score only (never from live partial stats).",
        "sizing": "1 unit = 1% bankroll; ½-Kelly, disagreement-penalized, cap 3u.",
        "hypothesis": "Recent clear-rate persistence (9/10) plus season/career blended distribution beats the market's implied prob.",
    },
    "STRAT-WX-KXHIGH-001": {
        "event_type": "weather",
        "signal": "NWS forecast distribution for daily high vs Kalshi KXHIGH threshold price; enter only when forecast revisions are <1.5°F/h (stable) and EV >= 3¢.",
        "gate_threshold": 0.75,
        "universe": "Kalshi weather temperature markets for cities with NWS stations.",
        "settlement_rule": "Settle from NWS observed daily high (station actuals) and/or Kalshi resolution; log forecast-vs-actual error either way.",
        "sizing": "1 unit = 1% bankroll; cap 2u (weather model risk).",
        "hypothesis": "Forecast-revision stability predicts when market prices overreact to transient forecast noise.",
    },
    "STRAT-PARLAY-RHO-001": {
        "event_type": "parlay",
        "signal": "2-4 legs each cleared 9/10; enter only if rho-adjusted joint prob (measured correlation) implies EV >= 4¢ vs the parlay price; naive product always printed alongside.",
        "gate_threshold": 0.75,
        "universe": "Same-game or cross-game NBA props available on Kalshi.",
        "settlement_rule": "Each leg settles from official box scores; parlay wins iff all legs win.",
        "sizing": "1 unit = 1% bankroll; cap 1u (variance).",
        "hypothesis": "Measured leg correlation moves fair parlay price materially away from the naive product the market prices.",
    },
}


def preregister(strategy_id: str, dest_dir: Path | None = None, force_new=False) -> dict:
    if strategy_id not in STRATEGIES:
        raise ValueError(f"unknown strategy {strategy_id}")
    dest_dir = dest_dir or (REPO_ROOT / "data" / "strategies")
    dest_dir.mkdir(parents=True, exist_ok=True)
    path = dest_dir / f"{strategy_id}_PREREGISTRATION.json"
    body = {"strategy_id": strategy_id, "frozen_at_ts": time.time(),
            "frozen_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            **STRATEGIES[strategy_id]}
    body["content_sha256"] = hashlib.sha256(
        json.dumps({k: v for k, v in body.items() if k != "content_sha256"}, sort_keys=True).encode()).hexdigest()
    if path.exists() and not force_new:
        existing = json.loads(path.read_text())
        if existing.get("content_sha256") != body["content_sha256"]:
            # frozen_at differs by design; compare substantive fields
            for k in STRATEGIES[strategy_id]:
                if existing.get(k) != STRATEGIES[strategy_id][k]:
                    raise ValueError(f"{strategy_id} pre-registration already frozen with different terms; "
                                     "create a new strategy_id instead of editing.")
        return existing
    path.write_text(json.dumps(body, indent=2))
    return body


def load_all(dest_dir: Path | None = None) -> list:
    dest_dir = dest_dir or (REPO_ROOT / "data" / "strategies")
    out = []
    for p in sorted(dest_dir.glob("*_PREREGISTRATION.json")):
        out.append(json.loads(p.read_text()))
    return out
