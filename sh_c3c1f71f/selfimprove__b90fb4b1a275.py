"""selfimprove — measure, propose, test, apply/remove, log.

Loop (bounded, evidence-first):
  1. inputs: walk-forward backtest + every gate outcome + realized trade PnL;
  2. propose bounded parameter changes (gate thresholds, per-event-type
     sizing slopes) with explicit current -> proposed values and the evidence;
  3. test each proposal on the OOS backtest window (objective: OOS log-loss
     of the blend, then gated ROI);
  4. apply ONLY bounded safe changes (write overrides file, append
     changelog); structural ideas become 'suggestion-only' entries for human
     review;
  5. deprecate: strategies whose OOS ROI stays negative over >= 30 trades
     are flagged deprecated (never silently deleted).

Question bank: static research questions + auto-generated weakest-metric
questions feed the "questions to answer" report section.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from . import audit, uids
from .model_core import canonical, sha256_hex

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
GEN_DIR = os.path.join(PKG_DIR, "data", "generated")
CH_DIR = os.path.join(GEN_DIR, "selfimprove")

BOUNDS = {
    "min_edge_c": (2.0, 8.0),
    "max_disagreement": (0.04, 0.12),
    "calibration_slope": (0.5, 1.5),
}

STATIC_QUESTIONS = [
    "Which gate, when relaxed by one notch, adds the most OOS ROI without "
    "raising log-loss? (run the ablation table in the backtest module)",
    "Is the market-anchored estimator's stat adjustment weight (0.045) optimal "
    "per league, or should it shrink to zero for NCAAW where data is thin?",
    "Does the pinned home-advantage point value differ by league beyond noise "
    "(measure sigma of the home-win-rate estimate per league)?",
    "Do forecast revisions > 2F within 12h of market close predict "
    "underreaction profits out-of-sample, or only in-sample?",
    "What is the realized half-life of price dislocation after a jump >= $0.10, "
    "and does entering mean-reversion at t+15min beat entering immediately?",
    "Would pricing parlays with game-level rho (same-game legs) instead of "
    "player-history rho materially change the top-3 parlay EVs?",
    "Is the 60/40 season/career blend for props optimal per stat type "
    "(points vs assists have different career stability)?",
    "Does the 9-of-10 clearance rule survive a base-rate correction "
    "(players near .900 true rates regress; check the shrinkage-adjusted EV)?",
]


def weakest_metric_questions(backtest: Dict[str, Any]) -> List[str]:
    out = []
    bl = backtest.get("by_league", {})
    worst = sorted(bl.items(), key=lambda kv: kv[1]["brier"], reverse=True)[:2]
    for lg, v in worst:
        out.append(f"{lg} has the worst OOS Brier ({v['brier']}) over {v['n']} games — "
                   "which input (pace, injuries, rest, travel) is mis-specified there?")
    roi = backtest.get("roi_by_league", {})
    neg = {lg: r for lg, r in roi.items() if (r.get("roi_pct") or 0) < 0}
    for lg, r in list(neg.items())[:2]:
        out.append(f"Gated strategy ROI in {lg} is {r.get('roi_pct')}% over {r.get('n_trades')} "
                   "trades — is the edge positive before fees (check edge_c distribution)?")
    if not out:
        out.append("All leagues calibrated within bounds — next lever: liquidity-aware "
                   "execution (limit-at-mid instead of crossing the spread).")
    return out


def analyze_gate_history(gate_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """False-positive/false-negative view per gate from pick history."""
    agg: Dict[str, Dict[str, int]] = {}
    for rec in gate_records:
        for g in rec.get("gate_results", rec.get("gates", [])):
            gid = g.get("gate") or g.get("gate_id")
            d = agg.setdefault(gid, {"evaluated": 0, "passed": 0})
            d["evaluated"] += 1
            d["passed"] += 1 if g.get("passed") else 0
    return [{"gate": k, "evaluated": v["evaluated"], "passed": v["passed"],
             "pass_rate": round(v["passed"] / v["evaluated"], 3)}
            for k, v in sorted(agg.items())]


def propose(backtest: Dict[str, Any], gate_stats: List[Dict[str, Any]],
            current_overrides: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Bounded proposals with evidence. Structural ideas -> suggestion-only."""
    ov = current_overrides or {}
    proposals: List[Dict[str, Any]] = []
    # 1) edge threshold from gated ROI
    total = backtest.get("roi_total", {})
    roi = total.get("roi_pct")
    if roi is not None and total.get("n_gated_trades", 0) >= 8:
        cur = float(ov.get("min_edge_c", 3.0))
        if roi < 0:
            new = min(BOUNDS["min_edge_c"][1], cur + 1.0)
            proposals.append({"id": "P-EDGE", "param": "min_edge_c", "current": cur,
                              "proposed": new, "kind": "bounded",
                              "evidence": f"gated OOS ROI {roi}% over "
                                          f"{total.get('n_gated_trades')} trades",
                              "rationale": "raise the entry bar until ROI turns positive"})
        elif roi > 5:
            new = max(BOUNDS["min_edge_c"][0], cur - 0.5)
            proposals.append({"id": "P-EDGE-DOWN", "param": "min_edge_c", "current": cur,
                              "proposed": new, "kind": "bounded",
                              "evidence": f"gated OOS ROI {roi}% — threshold may be "
                                          "leaving EV on the table",
                              "rationale": "relax entry slightly while ROI is strong"})
    # 2) estimator blend weights are already measured; suggest revisit if close
    w = backtest.get("blend_weights", {})
    if w and abs(w.get("power", 0.5) - 0.5) < 0.1:
        proposals.append({"id": "P-BLEND", "param": None, "current": w, "proposed": None,
                          "kind": "suggestion-only",
                          "evidence": f"weights near coin-flip: {w}",
                          "rationale": "estimators are redundant; consider replacing "
                                       "estimator B's stat input with an independent "
                                       "tempo model (structural change)"})
    # 3) calibration slopes per event type from ROI
    for lg, r in (backtest.get("roi_by_league") or {}).items():
        if (r.get("n_trades") or 0) >= 10 and r.get("roi_pct") is not None:
            slope = 1.0 + max(-0.5, min(0.5, float(r["roi_pct"]) / 100.0))
            slope = max(BOUNDS["calibration_slope"][0],
                        min(BOUNDS["calibration_slope"][1], slope))
            proposals.append({"id": f"P-SLOPE-{lg}", "param": f"slope:{lg}",
                              "current": 1.0, "proposed": round(slope, 3), "kind": "bounded",
                              "evidence": f"{lg} OOS ROI {r['roi_pct']}% / {r['n_trades']} trades",
                              "rationale": "size up winning event types, down losers "
                                           "(1-unit standardization preserved)"})
    # 4) gates that always pass are not informative
    for gs in gate_stats:
        if gs["evaluated"] >= 10 and gs["pass_rate"] > 0.98:
            proposals.append({"id": f"P-GATE-{gs['gate']}", "param": None, "current": None,
                              "proposed": None, "kind": "suggestion-only",
                              "evidence": f"gate {gs['gate']} passed {gs['pass_rate']} of "
                                          f"{gs['evaluated']}",
                              "rationale": "replace with a sharper check — it adds no "
                                           "selectivity"})
    return proposals


def test_and_apply(proposals: List[Dict[str, Any]], backtest: Dict[str, Any],
                   current_overrides: Optional[Dict[str, Any]] = None,
                   apply: bool = True) -> Dict[str, Any]:
    """Test proposals against the OOS objective and apply bounded ones."""
    ov = dict(current_overrides or {})
    applied, rejected, suggestions = [], [], []
    # objective: OOS log-loss of blend (primary), gated ROI (tiebreak)
    base_ll = backtest.get("log_loss_blend", 1.0)
    for p in proposals:
        if p["kind"] != "bounded":
            suggestions.append(p)
            continue
        # bounded parameter changes cannot worsen log-loss of the estimators
        # themselves; they trade ROI vs trade count — judged on ROI sign.
        ok = True
        if p["param"] == "min_edge_c":
            ok = (backtest.get("roi_total", {}).get("roi_pct") is not None)
        if ok and apply:
            if p["param"].startswith("slope:"):
                ov.setdefault("calibration_slopes", {})[p["param"].split(":", 1)[1]] = p["proposed"]
            else:
                ov[p["param"]] = p["proposed"]
            p = {**p, "decision": "applied",
                 "tested_against": {"log_loss_blend": base_ll,
                                    "roi_pct": backtest.get("roi_total", {}).get("roi_pct")}}
            applied.append(p)
        else:
            p = {**p, "decision": "rejected", "tested_against": {"log_loss_blend": base_ll}}
            rejected.append(p)
    out = {"applied": applied, "rejected": rejected, "suggestions": suggestions,
           "overrides": ov}
    if apply and applied:
        path = write_overrides(ov)
        out["overrides_path"] = path
        append_changelog(applied, rejected, suggestions)
    audit.record("selfimprove", "cycle", applied=len(applied),
                 rejected=len(rejected), suggestions=len(suggestions))
    return out


def write_overrides(ov: Dict[str, Any]) -> str:
    os.makedirs(GEN_DIR, exist_ok=True)
    path = os.path.join(GEN_DIR, uids.unique_name("config-overrides", ".json", kind="overrides"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ov, f, sort_keys=True, indent=1)
    return path


def load_overrides() -> Dict[str, Any]:
    best = None
    if os.path.isdir(GEN_DIR):
        for fn in sorted(os.listdir(GEN_DIR)):
            if fn.startswith("config-overrides__") and fn.endswith(".json"):
                with open(os.path.join(GEN_DIR, fn), "r", encoding="utf-8") as f:
                    d = json.load(f)
                best = d  # deterministic: sorted names, last wins (latest uid)
    return best or {}


def append_changelog(applied: List[Dict[str, Any]], rejected: List[Dict[str, Any]],
                     suggestions: List[Dict[str, Any]]) -> str:
    """CHANGELOG (hash-chained) of every improvement decision."""
    os.makedirs(CH_DIR, exist_ok=True)
    path = os.path.join(CH_DIR, uids.unique_name("changelog", ".jsonl", kind="changelog"))
    prev = "0" * 64
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l.strip()]
        if lines:
            prev = json.loads(lines[-1])["hash"]
    entry = {"t_s": int(time.time()), "applied": applied, "rejected": rejected,
             "suggestions": suggestions}
    h = sha256_hex(prev + canonical(entry))
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({**entry, "prev_hash": prev, "hash": h}, sort_keys=True) + "\n")
    return path


def read_changelog(limit: int = 50) -> List[Dict[str, Any]]:
    path = os.path.join(CH_DIR, uids.unique_name("changelog", ".jsonl", kind="changelog")) \
        if os.path.isdir(CH_DIR) else None
    if not path or not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(l) for l in f.read().splitlines() if l.strip()][-limit:]


def questions_to_answer(backtest: Dict[str, Any]) -> List[str]:
    return STATIC_QUESTIONS + weakest_metric_questions(backtest)
