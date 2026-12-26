"""10-gate / >=75% audit + standardized 1-unit staking audit (read-only).

Recomputes every stored decision from the stored gate rows and checks it
against the governing rule: exactly 10 gates, >=75% passed, hard gates
PROVENANCE + RISK_LIMITS passed. Also: gate-ablation counterfactuals
(drop-one-gate), threshold sweep, per-gate pass rates, and a staking
audit that recomputes after-fee EV and flags units that breach the
1-unit cap, stake on non-positive EV, or disagree with the ladder the
strategy version claims to use.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from .core__sh8b476043 import (GATE_THRESHOLD, HARD_GATES, ev_recomputed,
                               pearson, rows, spearman)

DECISION_RULE = (f"BET iff 10 gates evaluated AND pass_fraction >= {GATE_THRESHOLD} "
                 "AND hard gates PROVENANCE+RISK_LIMITS pass (... AND units>0 in v2 ladder semantics)")


def _decision(n_gates, n_pass, passed_names, threshold=GATE_THRESHOLD):
    frac_ok = n_gates == 10 and (n_pass / n_gates) >= threshold if n_gates else False
    hard_ok = all(h in passed_names for h in HARD_GATES)
    return "BET" if (frac_ok and hard_ok) else "REJECT"


def gate_audit(conn):
    signals = rows(conn, "SELECT * FROM signals ORDER BY id")
    gate_rows = rows(conn, "SELECT signal_id, gate_name, passed, value, detail "
                           "FROM validation_gates")
    by_signal = defaultdict(list)
    for g in gate_rows:
        by_signal[g["signal_id"]].append(g)

    per_signal = []
    mismatches = []
    for s in signals:
        gs = by_signal.get(s["id"], [])
        passed_names = {g["gate_name"] for g in gs if g["passed"]}
        failed = sorted(g["gate_name"] for g in gs if not g["passed"])
        n_pass = len(passed_names.intersection({g["gate_name"] for g in gs})) if gs else 0
        n_pass = sum(1 for g in gs if g["passed"])
        recomputed = _decision(len(gs), n_pass, passed_names)
        stored = (s.get("decision") or "").upper()
        # Canonical pipeline also requires a positive stake plan; a BET
        # recomputation that lands on 0 units is flagged separately in
        # the staking audit rather than counted a gate mismatch here.
        flag = ""
        if recomputed != stored:
            flag = (f"stored={stored} recomputed={recomputed} "
                    f"(gates {n_pass}/{len(gs)}, hard_ok={all(h in passed_names for h in HARD_GATES)})")
            mismatches.append({"signal_id": s["id"], "ticker": s.get("ticker"),
                               "strategy_id": s.get("strategy_id"), "stored": stored,
                               "recomputed": recomputed, "n_pass": n_pass,
                               "n_gates": len(gs), "failed_gates": failed,
                               "ev_per_contract": s.get("ev_per_contract")})
        per_signal.append({
            "signal_id": s["id"], "ticker": s.get("ticker"), "game_id": s.get("game_id"),
            "strategy_id": s.get("strategy_id"), "side": s.get("side"),
            "model_prob": s.get("model_prob"), "price_usd": s.get("price_usd"),
            "ev_per_contract": s.get("ev_per_contract"), "units": s.get("units"),
            "decision": stored, "n_gates": len(gs), "n_pass": n_pass,
            "pass_fraction": round(n_pass / len(gs), 4) if gs else 0.0,
            "failed_gates": failed,
            "hard_ok": all(h in passed_names for h in HARD_GATES),
            "recomputed_decision": recomputed, "mismatch": flag,
        })

    # Per-gate profile overall and by strategy family.
    def family(strategy_id):
        sid = strategy_id or "?"
        if sid.endswith("-v2"):
            return "v2 (1-unit)"
        if "STRAT-005" in sid:
            return "STRAT-005 market-slate"
        return "v1 legacy"

    per_gate = {}
    for g in gate_rows:
        e = per_gate.setdefault(g["gate_name"], {"gate": g["gate_name"], "evaluated": 0,
                                                  "passed": 0, "failed_positive_ev": 0})
        e["evaluated"] += 1
        if g["passed"]:
            e["passed"] += 1
    sig_ev = {s["id"]: s.get("ev_per_contract") for s in signals}
    for g in gate_rows:
        if not g["passed"] and (sig_ev.get(g["signal_id"]) or 0) > 0:
            per_gate[g["gate_name"]]["failed_positive_ev"] += 1
    gate_profile = []
    for e in per_gate.values():
        e = dict(e)
        e["pass_rate"] = round(e["passed"] / e["evaluated"], 4) if e["evaluated"] else None
        gate_profile.append(e)
    gate_profile.sort(key=lambda e: (e["pass_rate"] if e["pass_rate"] is not None else 9))

    # Gate-set taxonomy per strategy (documents the 12-name / 2-set split).
    taxonomy = {}
    sig_strategy = {s["id"]: s.get("strategy_id") for s in signals}
    sets_by_strategy = defaultdict(set)
    for g in gate_rows:
        sets_by_strategy[sig_strategy.get(g["signal_id"], "?")].add(g["gate_name"])
    for strat, names in sorted(sets_by_strategy.items()):
        taxonomy[strat] = sorted(names)

    # Pass-count distribution + near-miss cohort (REJECT at 7/10 with EV>0).
    pass_dist = dict(sorted(Counter(p["n_pass"] for p in per_signal).items()))
    near_miss = [{"signal_id": p["signal_id"], "ticker": p["ticker"],
                  "strategy_id": p["strategy_id"], "n_pass": p["n_pass"],
                  "failed_gates": p["failed_gates"], "ev_per_contract": p["ev_per_contract"],
                  "hard_ok": p["hard_ok"]}
                 for p in per_signal
                 if p["decision"] == "REJECT" and p["n_pass"] >= 7
                 and (p["ev_per_contract"] or 0) > 0]
    near_miss.sort(key=lambda p: (-p["n_pass"], -(p["ev_per_contract"] or 0)))

    # Threshold sweep: how many stored decisions would flip at other bars?
    sweep = {}
    for thr in (0.60, 0.70, 0.75, 0.80, 0.90, 1.00):
        bets = sum(1 for p in per_signal
                   if _decision(p["n_gates"], p["n_pass"],
                                set(HARD_GATES) if p["hard_ok"] else set(), thr) == "BET")
        sweep[str(thr)] = bets

    # Drop-one-gate ablation: recompute with 9 gates (threshold fraction
    # applied to 9; a dropped hard gate leaves the hard set). Flips = new BETs.
    ablation = {}
    for drop in sorted(per_gate):
        flips = 0
        for p in per_signal:
            gs = by_signal[p["signal_id"]]
            remaining = [g for g in gs if g["gate_name"] != drop]
            if len(remaining) != 9:
                continue
            passed_names = {g["gate_name"] for g in remaining if g["passed"]}
            hard_needed = [h for h in HARD_GATES if h != drop]
            ok = (sum(1 for g in remaining if g["passed"]) / 9 >= GATE_THRESHOLD
                  and all(h in passed_names for h in hard_needed))
            if ok and p["decision"] != "BET":
                flips += 1
        ablation[drop] = {"new_bets_if_dropped": flips}

    # Why RISK_LIMITS fails: parse the stored value string ('units=0.0 ...').
    risk_fail_reasons = {"units_planned_zero": 0, "duplicate_order": 0, "other": 0}
    for g in gate_rows:
        if g["gate_name"] == "RISK_LIMITS" and not g["passed"]:
            v = g.get("value") or ""
            if v.startswith("units=0"):
                risk_fail_reasons["units_planned_zero"] += 1
            elif "dup=True" in v:
                risk_fail_reasons["duplicate_order"] += 1
            else:
                risk_fail_reasons["other"] += 1
    # Duplicate-signal inflation: identical (ticker,strategy,prob,price) rows
    # recur every cycle (seed slate re-logged). Counts must be read deduplicated.
    distinct_keys = {(p["ticker"], p["strategy_id"], p["model_prob"], p["price_usd"])
                     for p in per_signal}
    evs = [p["ev_per_contract"] for p in per_signal]
    passes = [p["n_pass"] for p in per_signal]
    return {
        "risk_limits_fail_reasons": risk_fail_reasons,
        "distinct_signal_keys": len(distinct_keys),
        "duplicate_signal_rows": len(per_signal) - len(distinct_keys),
        "decision_rule": DECISION_RULE,
        "n_signals": len(signals),
        "n_gate_rows": len(gate_rows),
        "signals_with_exactly_10_gates": sum(1 for p in per_signal if p["n_gates"] == 10),
        "pass_count_distribution": {str(k): v for k, v in pass_dist.items()},
        "stored_bets": sum(1 for p in per_signal if p["decision"] == "BET"),
        "stored_rejects": sum(1 for p in per_signal if p["decision"] == "REJECT"),
        "decision_mismatches": mismatches,
        "n_mismatches": len(mismatches),
        "gate_profile": gate_profile,
        "taxonomy_by_strategy": taxonomy,
        "distinct_gate_names": sorted(per_gate),
        "near_miss_count": len(near_miss),
        "near_miss_top": near_miss[:25],
        "threshold_sweep_bets": sweep,
        "drop_one_gate_ablation": ablation,
        "corr_gate_passes_vs_ev_pearson": pearson(passes, evs),
        "corr_gate_passes_vs_ev_spearman": spearman(passes, evs),
        "per_signal": per_signal,
    }


def staking_audit(conn, unit_usd=10.0, bankroll_usd=1000.0):
    """Audit stored units + trades against the standardized 1-unit ladder
    (High 1.00 / Medium 0.50 / Low 0.25 / None 0; never >1 unit)."""
    signals = rows(conn, "SELECT * FROM signals ORDER BY id")
    trades = rows(conn, "SELECT * FROM trades ORDER BY id")
    violations = []
    ev_mismatch = []
    unit_dist = Counter()
    for s in signals:
        units = s.get("units")
        unit_dist[str(units)] += 1
        evs = ev_recomputed(s.get("model_prob"), s.get("price_usd"))
        if evs is not None and s.get("ev_per_contract") is not None:
            if abs(evs - float(s["ev_per_contract"])) > 1e-4:
                ev_mismatch.append({"signal_id": s["id"], "stored_ev": s["ev_per_contract"],
                                    "recomputed_ev": evs})
        strat = s.get("strategy_id") or ""
        is_legacy_v1 = not strat.endswith("-v2") and "STRAT-005" not in strat
        if units is not None and float(units) > 1.0:
            violations.append({"kind": "units_over_1", "signal_id": s["id"],
                               "strategy_id": strat, "units": units,
                               "note": "legacy v1 ladder (0-5u); breaches standardized 1-unit cap"
                               if is_legacy_v1 else "breaches 1-unit cap"})
        if (s.get("decision") or "").upper() == "BET" and not units:
            violations.append({"kind": "bet_with_zero_units", "signal_id": s["id"],
                               "strategy_id": strat, "units": units,
                               "note": "BET decision with no stake planned"})
        if units and (s.get("ev_per_contract") is None or float(s["ev_per_contract"]) <= 0):
            violations.append({"kind": "stake_on_nonpositive_ev", "signal_id": s["id"],
                               "strategy_id": strat, "units": units,
                               "ev": s.get("ev_per_contract"),
                               "note": "stake planned although after-fee EV <= 0"})
    bet_units = [float(s["units"]) for s in signals
                 if (s.get("decision") or "").upper() == "BET" and s.get("units") is not None]
    trade_rows = []
    for t in trades:
        contracts, price = t.get("contracts"), t.get("price_usd")
        cost = round(float(contracts) * float(price), 4) if contracts is not None and price is not None else None
        implied_units = round(cost / unit_usd, 4) if cost is not None else None
        flags = []
        if t.get("units") is not None and float(t["units"]) > 1.0:
            flags.append("units>1 breach")
        if cost is not None and t.get("units") is not None and cost > float(t["units"]) * unit_usd + 1e-9:
            flags.append("cost exceeds planned unit dollars (floor-rounding violated)")
        if price is not None and float(price) <= 0.02:
            flags.append("penny-price (<= $0.02): cost-efficient coverage, lottery-like payoff")
        trade_rows.append({
            "trade_id": t["id"], "ticker": t.get("ticker"), "side": t.get("side"),
            "contracts": contracts, "price_usd": price, "units": t.get("units"),
            "cost_usd": cost, "implied_units": implied_units,
            "strategy_id": t.get("strategy_id"), "status": t.get("status"),
            "outcome": t.get("outcome"), "pnl_usd": t.get("pnl_usd"),
            "entry_reason": t.get("entry_reason"), "exit_reason": t.get("exit_reason"),
            "flags": flags})
    closed = [tr for tr in trade_rows if tr["pnl_usd"] is not None]
    return {
        "standard": "High 1.00u (disagreement<=0.03 & EV>=$0.05); Medium 0.50u (<=0.08 & EV>=$0.02); "
                    "Low 0.25u (EV>0); None 0u. 1 unit = 1% bankroll = $10 on the $1000 demo baseline. "
                    "Fractional Kelly is a cross-check only, never a sizer.",
        "unit_usd": unit_usd, "bankroll_usd": bankroll_usd,
        "signal_units_distribution": dict(sorted(unit_dist.items(), key=lambda kv: str(kv[0]))),
        "bet_signals": len(bet_units),
        "bet_units_total": round(sum(bet_units), 2),
        "bet_units_max": max(bet_units) if bet_units else None,
        "legacy_v1_over_cap_signals": sum(1 for v in violations if v["kind"] == "units_over_1"),
        "violations": violations,
        "n_ev_mismatches_gt_1e4": len(ev_mismatch),
        "ev_mismatches_sample": ev_mismatch[:10],
        "trades": trade_rows,
        "closed_trades_pnl_usd": round(sum(float(tr["pnl_usd"]) for tr in closed), 2),
        "open_cost_usd": round(sum(float(tr["cost_usd"]) for tr in trade_rows
                                   if tr["cost_usd"] is not None and tr["status"] not in ("closed", "settled", "cancelled")), 2),
    }
