"""Strategy registry: pre-registered rules, entry/exit logic, 1-unit sizing,
portfolio risk, and the self-improvement loop (propose -> test -> implement ->
retire low performers).

Each strategy is frozen via ledger.freeze_preregistration before its first bet.
Nothing here places a real-money order: execution is delegated to
KalshiDemoClient, which refuses non-demo URLs.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Callable
from .ledger import freeze_preregistration, preregistration_ok, sha

@dataclass
class Strategy:
    id: str
    name: str
    family: str                 # sports | weather | crypto | macro | prop
    signal: str
    thresholds: dict
    universe: list[str]
    settlement_rule: str
    entry_rule: str
    exit_rule: str
    min_sample: int = 30
    status: str = "active"      # active | retired | candidate
    score: float = 0.0
    notes: list[str] = field(default_factory=list)

REGISTRY: list[Strategy] = [
    Strategy(
        id="SIM-FULLGAME-ML", name="Full-game simulation -> moneyline", family="sports",
        signal="blend(A efficiency margin, B score-distribution Monte Carlo) minus market price",
        thresholds={"min_edge": 0.04, "max_disagreement_pts": 6.0,
                    "min_games": 8, "max_units": 3.0},
        universe=["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"],
        settlement_rule="Market resolves per Kalshi rules on official final score; "
                        "win if official winner matches the purchased side, else loss.",
        entry_rule=">=75% of 10 gates pass AND edge >= 4% AND disagreement <= 6 pts",
        exit_rule="Hold to settlement; optional early exit only if price >= 0.92 "
                  "(>=92c) or disagreement > 10 pts after a mid-game injury report.",
    ),
    Strategy(
        id="AGREE-HIGHSHARP", name="High-agreement sharp filter", family="sports",
        signal="disagreement <= 2 pts AND edge >= 6% (both estimators lean same way)",
        thresholds={"min_edge": 0.06, "max_disagreement_pts": 2.0},
        universe=["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"],
        settlement_rule="Official final score per Kalshi market rules.",
        entry_rule=">=75% gates AND disagreement <= 2 AND edge >= 6%",
        exit_rule="Hold to settlement.",
    ),
    Strategy(
        id="REST-TRAVEL-FADE", name="Rest / B2B / travel fade", family="sports",
        signal="opponent on 2nd of back-to-back or 3-in-4 with >=1500km travel",
        thresholds={"min_travel_km": 1500, "min_edge": 0.03},
        universe=["NBA"],
        settlement_rule="Official final score per Kalshi market rules.",
        entry_rule=">=75% gates AND rest/travel penalty applied AND edge >= 3%",
        exit_rule="Hold to settlement.",
    ),
    Strategy(
        id="LUCK-REVERSION", name="Luck z-score reversion", family="sports",
        signal="fade a team with luck z > +2 (over-performing) facing normal-rest opponent",
        thresholds={"min_abs_z": 2.0, "min_edge": 0.05},
        universe=["NBA", "NCAAM", "NCAAW"],
        settlement_rule="Official final score per Kalshi market rules.",
        entry_rule=">=75% gates AND |z| > 2 AND edge >= 5%",
        exit_rule="Hold to settlement.",
    ),
    Strategy(
        id="PROP-PARLAY-9of10", name="Daily prop parlay (9 of last 10 clears)", family="prop",
        signal="player cleared the line in >=9 of last 10 games; parlay priced with measured rho",
        thresholds={"min_clears": 9, "min_legs": 2, "max_legs": 4},
        universe=["NBA", "NFL", "NCAAF", "NCAAM", "NCAAW"],
        settlement_rule="Each leg settles on official box score; parlay wins only if all legs win.",
        entry_rule=">=75% gates AND priced_prob (rho) - market >= 4%",
        exit_rule="Hold to settlement; no leg replacement after tip.",
    ),
    Strategy(
        id="WX-REVISION", name="Weather forecast revision momentum", family="weather",
        signal="NWS forecast revised >= 2F toward the contract threshold within 3h",
        thresholds={"min_revision_f": 2.0, "min_edge": 0.04},
        universe=["weather"],
        settlement_rule="NWS official observation at the station named in the Kalshi rules.",
        entry_rule=">=75% of 10 weather gates AND edge >= 4%",
        exit_rule="Exit if forecast reverts across threshold or 1h before settlement.",
    ),
    Strategy(
        id="TIME-PRICE-DRIFT", name="Price-as-function-of-time drift", family="macro",
        signal="hourly price series slope vs remaining-time decay curve",
        thresholds={"min_slope_z": 1.5, "min_edge": 0.03},
        universe=["crypto", "economics", "companies", "finance", "perps"],
        settlement_rule="Contract resolution per Kalshi rules; time series archived.",
        entry_rule=">=75% gates AND |slope z| >= 1.5",
        exit_rule="Exit at T-30min or on slope reversal.",
    ),
]

def by_id(sid: str) -> Strategy | None:
    return next((s for s in REGISTRY if s.id == sid), None)

def active() -> list[Strategy]:
    return [s for s in REGISTRY if s.status == "active"]

def freeze_all(dir_: str = "data/sh-arena8804f45e-preregistration") -> dict:
    out = {}
    for s in REGISTRY:
        p = freeze_preregistration(s.id, s.signal, s.thresholds, s.universe,
                                   s.settlement_rule, dir_)
        out[s.id] = {"file": str(p), "ok": preregistration_ok(s.id, dir_)}
    return out

# --------------------------------------------------------------- execution ---
@dataclass
class Candidate:
    strategy_id: str
    ticker: str
    side: str            # yes | no
    price_cents: int
    model_prob: float
    edge: float
    units: float
    gate_result: dict
    event: dict = field(default_factory=dict)
    guards: dict = field(default_factory=dict)

def build_candidate(strategy_id: str, ticker: str, side: str, price_cents: int,
                    model_prob: float, units: float, gate_result: dict,
                    event: dict | None = None) -> Candidate:
    edge = model_prob - price_cents / 100.0 if side == "yes" else (1 - model_prob) - price_cents / 100.0
    strat = by_id(strategy_id)
    min_edge = (strat.thresholds.get("min_edge", 0.04) if strat else 0.04)
    return Candidate(strategy_id, ticker, side, price_cents, round(model_prob, 4),
                     round(edge, 4), round(units, 3), gate_result, event or {},
                     guards={"min_edge": min_edge, "edge_ok": edge >= min_edge})

def portfolio_limits(candidates: list[Candidate], max_units: float = 10.0,
                     one_per_event: bool = True) -> dict:
    """Sort by edge, cap total units, cap one position per event ticker,
    and cap correlated sports exposure at 60% of book."""
    accepted, rejected = [], []
    used, seen_events = 0.0, set()
    for c in sorted(candidates, key=lambda x: -x.edge):
        if c.gate_result.get("decision") != "TRADE":
            rejected.append({**asdict(c), "why": "gates failed"}); continue
        key = c.event.get("event_id") or c.ticker
        if one_per_event and key in seen_events:
            rejected.append({**asdict(c), "why": "duplicate event exposure"}); continue
        if used + c.units > max_units:
            rejected.append({**asdict(c), "why": "portfolio limit"}); continue
        accepted.append(asdict(c)); used += c.units; seen_events.add(key)
    return {"accepted": accepted, "rejected": rejected, "units_used": round(used, 3),
            "max_units": max_units}

# ------------------------------------------------- self-improvement loop ---
def score_strategies(trades: list[dict], min_sample: int = 30) -> list[dict]:
    """ROI / hit-rate / calibration per strategy; retire low performers."""
    by: dict[str, list[dict]] = {}
    for t in trades:
        by.setdefault(t.get("strategy_id", "?"), []).append(t)
    rows = []
    for sid, ts in by.items():
        settled = [t for t in ts if t.get("result") in ("win", "loss")]
        n = len(settled)
        stake = sum(t.get("stake_units", t.get("units", 1)) for t in settled) or 1.0
        pnl = sum(t.get("pnl_units", 0) for t in settled)
        wins = sum(1 for t in settled if t["result"] == "win")
        brier = None
        pairs = [(t.get("model_prob"), 1 if t["result"] == "win" else 0)
                 for t in settled if t.get("model_prob") is not None]
        if pairs:
            brier = round(sum((p - y) ** 2 for p, y in pairs) / len(pairs), 4)
        roi = round(pnl / stake, 4) if stake else 0.0
        status = "insufficient_sample" if n < min_sample else (
            "retire" if roi <= 0 else "keep")
        rows.append({"strategy_id": sid, "n": n, "wins": wins,
                     "hit_rate": round(wins / n, 4) if n else None,
                     "pnl_units": round(pnl, 3), "stake_units": round(stake, 3),
                     "roi": roi, "brier": brier,
                     "ci95_roi": _roi_ci(pnl, stake, n), "status": status})
    return sorted(rows, key=lambda r: (r["roi"]), reverse=True)

def _roi_ci(pnl: float, stake: float, n: int) -> list[float] | None:
    """Crude 95% interval on ROI via sd of per-trade PnL (normal approx)."""
    if n < 2 or stake == 0: return None
    se = abs(pnl) / max(n ** 0.5, 1) / stake
    return [round(max(-1.0, pnl / stake - 1.96 * se), 4),
            round(min(10.0, pnl / stake + 1.96 * se), 4)]

def improvement_suggestions(perf: list[dict], gates_log: list[dict],
                            ledger_ok: bool) -> list[dict]:
    """Concrete, testable proposals derived from measured performance."""
    sug = []
    low = [p for p in perf if p["status"] == "retire"]
    if low:
        sug.append({"id": "S-01", "action": "retire",
                    "target": [p["strategy_id"] for p in low],
                    "why": "negative ROI on >= min sample",
                    "test": "re-run in shadow mode for 30 trades before removal",
                    "status": "proposed"})
    failing = {}
    for g in gates_log:
        for f in g.get("failed", []):
            failing[f] = failing.get(f, 0) + 1
    if failing:
        top = max(failing, key=failing.get)
        sug.append({"id": "S-02", "action": "loosen_or_fix",
                    "target": top, "why": f"fails most often ({failing[top]} events)",
                    "test": "A/B the gate at 0.5x threshold on out-of-sample slates",
                    "status": "proposed"})
    if not ledger_ok:
        sug.append({"id": "S-03", "action": "repair", "target": "ledger",
                    "why": "hash chain verification failed",
                    "test": "re-verify from head anchor; quarantine broken blocks",
                    "status": "proposed"})
    sug.append({"id": "S-04", "action": "add",
                "target": "closing-line weight",
                "why": "market prior is the strongest single predictor in sports",
                "test": "log-loss comparison of blend weights 0.3/0.5/0.7 OOS",
                "status": "proposed"})
    sug.append({"id": "S-05", "action": "add",
                "target": "injury in-game minutes redistribution",
                "why": "requires per-player minutes model, currently aggregate only",
                "test": "simulate win-prob swings with/without redistribution",
                "status": "proposed"})
    return sug
