"""Pre-registration: freeze a strategy *before* its backtest is scored.

Session discipline
------------------
Every strategy spec (signal, parameters, horizon, exit rule, gate ladder,
thresholds, required gate count) plus the *event-universe definition* is
serialised canonically, hashed with SHA-256, and written to
``research/kalshi40/preregistrations/`` **before** the tournament runs.  The
leaderboard records that hash with every result.

That ordering is the whole point: a hash written first cannot be edited to
match a flattering result without changing the file, and the audit report
re-verifies every hash on each run.  Sessions 1.0–3.0 pre-registered single
strategies; Kalshi 4.0 pre-registers the entire competing roster at once so
the multiple-comparisons count is itself frozen.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREREG_DIR = ROOT / "research" / "kalshi40" / "preregistrations"

#: Version of the pre-registration document schema.
SCHEMA = "kalshi40.prereg/1"

#: Frozen event-universe definition.  Changing any value here invalidates the
#: comparability of every stored result and must bump `UNIVERSE_VERSION`.
UNIVERSE = {
    "version": "u2",
    "sources": [
        "data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz",
        "data/sh8b3f2a9c_8753329b_time_price.jsonl",
        "data/price_time__sh9531e0ea.jsonl",
        "data/prices/price_time_snapshots.jsonl",
        "data/official/price_ticks/*.csv",
        "data/savehumanity.db:price_ticks",
    ],
    "lookback_quotes": 5,
    "horizons_quotes": [5, 20, 60],
    "horizon_max_hold_s": {"5": 900.0, "20": 3600.0, "60": 10800.0},
    "max_events_per_ticker": 40,
    "min_gap_s": 120.0,
    "min_quotes_per_market": 6,
    "settlement_sampling": "log-spaced lead times before close/last-quote",
    "settlement_lead_times_s": [1800, 3600, 7200, 10800, 21600, 32400,
                                43200, 64800, 86400, 129600, 172800, 259200],
    "dead_book_filter": "Quote.is_sane() rejects bid 0 / ask 1.00 placeholders",
}

EXECUTION = {
    "version": "x4",
    "entry": "cross the spread: YES at yes_ask, NO at 1 - yes_bid",
    "exit_horizon": "cross the spread back: YES at yes_bid, NO at 1 - yes_ask",
    "exit_settlement": "payoff 1.00 on the winning side, 0.00 otherwise",
    "fee_coefficient": 0.07,
    "fee_rounding": "order-level ceil to the cent, amortised at 100 contracts",
    "reference_contracts": 100,
    "maker_fee_coefficient": 0.0,
    "maker_fill_rule": "filled only on a print at or through the posted price within MAKER_WAIT_S",
    "maker_exit_fill_rule": "resting exit filled only on a print at or through the posted price after the horizon",
    "maker_queue_fill_rule": "queue scenarios: cumulative traded volume at/through the posted price within MAKER_WAIT_S must reach the assumed queue-ahead size (25/100/400 contracts) before a passive fill is credited; archive quotes carry no book depth, so queue position is inferred from print volume",
    "maker_canonical_stress": ["maker_fee_at_taker_rate", "adverse_1_tick_per_leg",
                               "queue_100_contracts"],
    "maker_stress_scenarios": ["base_zero_cost", "maker_fee_at_taker_rate",
                               "adverse_1_tick_per_leg", "adverse_2_ticks_per_leg",
                               "adverse_1_tick_plus_fee", "queue_25_contracts",
                               "queue_100_contracts", "queue_400_contracts",
                               "queue_100_plus_1tick_adverse"],
    "slippage_usd": 0.0,
}


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def digest(obj) -> str:
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class PreRegistration:
    session: str
    created_at: str
    schema: str
    universe: dict
    execution: dict
    strategies: list
    n_configurations: int
    digest: str

    def as_dict(self) -> dict:
        return {
            "schema": self.schema,
            "session": self.session,
            "created_at": self.created_at,
            "universe": self.universe,
            "execution": self.execution,
            "n_configurations": self.n_configurations,
            "strategies": self.strategies,
            "digest": self.digest,
        }


def build(strategies: list, session: str, *, universe: dict | None = None,
          execution: dict | None = None) -> PreRegistration:
    """Assemble the frozen document (no side effects)."""
    specs = sorted((s.as_dict() for s in strategies), key=lambda d: d["sid"])
    body = {
        "schema": SCHEMA,
        "session": session,
        "universe": universe or UNIVERSE,
        "execution": execution or EXECUTION,
        "strategies": specs,
        "n_configurations": len(specs),
    }
    return PreRegistration(
        session=session,
        created_at=datetime.now(timezone.utc).isoformat(),
        schema=SCHEMA,
        universe=body["universe"],
        execution=body["execution"],
        strategies=specs,
        n_configurations=len(specs),
        digest=digest({k: body[k] for k in ("schema", "universe", "execution", "strategies")}),
    )


def write(prereg: PreRegistration, *, overwrite: bool = False) -> Path:
    """Persist the pre-registration.  Existing files are never silently replaced."""
    PREREG_DIR.mkdir(parents=True, exist_ok=True)
    path = PREREG_DIR / f"prereg__{prereg.digest[:16]}.json"
    if path.exists() and not overwrite:
        return path
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(prereg.as_dict(), handle, indent=1, sort_keys=True)
        handle.write("\n")
    return path


def verify(path: Path) -> dict:
    """Re-hash a stored pre-registration and report whether it still matches."""
    data = json.load(open(path, encoding="utf-8"))
    recomputed = digest({k: data[k] for k in ("schema", "universe", "execution", "strategies")})
    try:
        shown = str(path.relative_to(ROOT))
    except ValueError:  # a path outside the repository (e.g. a tmp dir in tests)
        shown = str(path)
    return {
        "path": shown,
        "stored": data.get("digest"),
        "recomputed": recomputed,
        "intact": data.get("digest") == recomputed,
        "n_configurations": data.get("n_configurations"),
    }


def verify_all() -> list[dict]:
    if not PREREG_DIR.exists():
        return []
    return [verify(p) for p in sorted(PREREG_DIR.glob("prereg__*.json"))]
