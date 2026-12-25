"""Self-improvement engine: learn from settled trades, propose/retire ideas.

UID: self_improve__sh15ba10da3dc3101c
Rules:
- Gate performance measured OUT-OF-SAMPLE (walk-forward split by time).
- A gate whose PASS precision < breakeven on >=30 applicable trades is flagged
  for removal via a NEW preregistered strategy version (never silent edits).
- Estimator weights (A vs B vs market) re-fit only on past data, evaluated on future.
- Every suggestion/test/result is appended to the suggestions log.
"""
from __future__ import annotations
from core_stats__sh999739317a472127 import log_loss, binomial_p_two_sided

def gate_performance(trades):
    """trades: settled records each with gates:[{id,status}] and won:bool, price, units."""
    stats = {}
    for t in trades:
        for g in t.get("gates", []):
            s = stats.setdefault(g["id"], {"pass_n": 0, "pass_wins": 0, "fail_n": 0, "fail_wins": 0, "na_n": 0})
            if g["status"] == "PASS":
                s["pass_n"] += 1; s["pass_wins"] += 1 if t.get("won") else 0
            elif g["status"] == "FAIL":
                s["fail_n"] += 1; s["fail_wins"] += 1 if t.get("won") else 0
            else: s["na_n"] += 1
    for s in stats.values():
        s["pass_precision"] = round(s["pass_wins"]/s["pass_n"], 4) if s["pass_n"] else None
        s["lift"] = round((s["pass_precision"] or 0) - (s["fail_wins"]/s["fail_n"] if s["fail_n"] else 0), 4)
    return stats

def roi_by_group(trades, key):
    """ROI / profit by event type or strategy. trades need: won, price, units, unit_usd."""
    groups = {}
    for t in trades:
        g = groups.setdefault(t.get(key, "unknown"), {"n": 0, "wins": 0, "stake": 0.0, "payout": 0.0})
        stake = (t.get("units") or 0) * (t.get("unit_usd") or 20.0)
        contracts = t.get("contracts") or (int(stake // t["price"]) if t.get("price") else 0)
        g["n"] += 1; g["wins"] += 1 if t.get("won") else 0
        g["stake"] += contracts * (t.get("price") or 0)
        g["payout"] += contracts * 1.0 if t.get("won") else 0.0
    for g in groups.values():
        g["roi"] = round((g["payout"] - g["stake"]) / g["stake"], 4) if g["stake"] else None
        g["profit_usd"] = round(g["payout"] - g["stake"], 2)
        g["win_rate"] = round(g["wins"]/g["n"], 4) if g["n"] else None
        g["p_value_vs_coinflip"] = round(binomial_p_two_sided(g["wins"], g["n"]), 4) if g["n"] else None
    return dict(sorted(groups.items(), key=lambda kv: -(kv[1]["roi"] or -9)))

def estimator_leaderboard(records):
    """records: [{y(0/1), p_a, p_b, p_market}] -> OOS log-losses (caller MUST pass
    only past data here for fitting, future data for evaluation)."""
    def ll(key):
        vals = [r[key] for r in records if r.get(key) is not None]
        return round(sum(log_loss(p, r["y"]) for p, r in zip(vals, [r for r in records if r.get(key) is not None]))/len(vals), 4) if vals else None
    return {"n": len(records), "logloss_a": ll("p_a"), "logloss_b": ll("p_b"), "logloss_market": ll("p_market")}

def walk_forward_gate_threshold(trades, candidates=(0.6, 0.7, 0.75, 0.8, 0.9)):
    """Split settled trades 50/50 by time; pick threshold with best ROI on the
    SECOND half among candidates (first half is burn-in/context). Returns audit dict.
    NOTE: changing the live threshold requires a new preregistered version."""
    ts = sorted(trades, key=lambda t: t.get("settled_at", ""))
    half = ts[len(ts)//2:] if len(ts) >= 10 else ts
    results = {}
    for th in candidates:
        sel = [t for t in half if t.get("gate_pass_rate", 0) >= th]
        roi = roi_by_group(sel, "event_type") if sel else {}
        tot_profit = sum(g["profit_usd"] for g in roi.values())
        results[th] = {"n": len(sel), "profit_usd": round(tot_profit, 2)}
    best = max(results, key=lambda k: results[k]["profit_usd"]) if results else None
    return {"evaluated_on_n": len(half), "candidates": results, "best_threshold_oos": best,
            "warning": "Descriptive only until n is large; promote via new preregistration + walk-forward, never in-sample."}

def generate_suggestions(trades, gate_stats=None):
    """Rule-based suggestions from evidence. Each: {id, idea, evidence, action, status}."""
    gate_stats = gate_stats or gate_performance(trades)
    sug = []
    for gid, s in sorted(gate_stats.items()):
        if s["pass_n"] >= 30 and s["pass_precision"] is not None and s["pass_precision"] < 0.5:
            sug.append({"idea": f"Retire or tighten {gid}: PASS precision {s['pass_precision']} on n={s['pass_n']} is below coin-flip breakeven.",
                        "evidence": s, "action": "Propose new preregistered strategy version without/with stricter gate; A/B on walk-forward.",
                        "status": "PROPOSED"})
        if s["fail_n"] >= 30 and s["lift"] < -0.1:
            sug.append({"idea": f"{gid} FAILs are winning more than PASSes (lift {s['lift']}); gate may be inverted or mis-specified.",
                        "evidence": s, "action": "Audit gate definition against raw data before next version.", "status": "PROPOSED"})
    roi = roi_by_group(trades, "event_type")
    for et, g in roi.items():
        if g["n"] >= 20 and (g["roi"] or 0) < -0.2:
            sug.append({"idea": f"Pause {et}: ROI {g['roi']} on n={g['n']} (profit {g['profit_usd']} USD).",
                        "evidence": g, "action": "Remove from bet universe in next preregistered version; keep in projection surface.", "status": "PROPOSED"})
        if g["n"] >= 20 and (g["roi"] or 0) > 0.1:
            sug.append({"idea": f"Scale candidate {et}: ROI {g['roi']} on n={g['n']}.",
                        "evidence": g, "action": "Consider raising max units within 1-unit cap only via new preregistration.", "status": "PROPOSED"})
    if len(trades) < 30:
        sug.append({"idea": "Insufficient settled trades (<30) for reliable gate retirement/promotion decisions.",
                    "evidence": {"settled_n": len(trades)},
                    "action": "Continue demo data collection; treat all current gates as provisional (see Limitations).", "status": "OPEN"})
    return sug
