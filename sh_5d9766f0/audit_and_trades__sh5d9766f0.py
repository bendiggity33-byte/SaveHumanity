"""Audit engine for trades, signals, validation gates, ledger integrity, and Wilson 95% CIs.

Strictly separates:
  - REAL_DEMO_CLOSED (non-synthetic demo fills with realized outcome/PnL)
  - REAL_DEMO_RESTING (live demo orders awaiting fill/settlement)
  - SYNTHETIC_SEED (excluded from realized performance totals!)
"""

from __future__ import annotations

import datetime as dt
import json
import math
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def wilson_ci_95(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (round(max(0.0, center - half), 4), round(min(1.0, center + half), 4))


def _is_synthetic_text(text: str) -> bool:
    u = text.upper()
    return ("(SYN)" in u) or ("-SYN-" in u) or ("SEED" in u) or ("SYNTH" in u)


def run_trade_and_gate_audit(repo_root: Path) -> dict[str, Any]:
    db_path = repo_root / "data" / "savehumanity.db"
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    # 1. Trades audit (real closed vs resting vs synthetic)
    raw_trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id").fetchall()]
    real_closed = []
    real_resting = []
    synthetic_trades = []
    for t in raw_trades:
        t_clean = {
            **t,
            "placed_at_utc": dt.datetime.fromtimestamp(t["placed_at"], tz=dt.timezone.utc).isoformat() if t.get("placed_at") else None,
            "settled_at_utc": dt.datetime.fromtimestamp(t["settled_at"], tz=dt.timezone.utc).isoformat() if t.get("settled_at") else None,
            "is_penny_contract": (t.get("price_usd") or 0.0) < 0.05,
        }
        src = str(t.get("source") or "")
        tkr = str(t.get("ticker") or "")
        if _is_synthetic_text(src) or _is_synthetic_text(tkr):
            synthetic_trades.append(t_clean)
        elif t.get("status") == "closed":
            real_closed.append(t_clean)
        else:
            real_resting.append(t_clean)

    real_pnl = round(sum(float(t["pnl_usd"] or 0.0) for t in real_closed), 4)
    real_cost = round(sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0.0) for t in real_closed), 4)
    real_wins = sum(1 for t in real_closed if float(t["pnl_usd"] or 0.0) > 0)
    win_ci = wilson_ci_95(real_wins, len(real_closed))

    # 2. Signals + validation gates audit (including taxonomy inconsistency detection!)
    signals = [dict(r) for r in conn.execute("SELECT * FROM signals ORDER BY id").fetchall()]
    gates = [dict(r) for r in conn.execute("SELECT * FROM validation_gates ORDER BY signal_id, gate_name").fetchall()]

    gates_by_sig: dict[int, list[dict[str, Any]]] = defaultdict(list)
    gate_stats: dict[str, dict[str, int]] = defaultdict(lambda: {"total": 0, "passed": 0})
    for g in gates:
        gates_by_sig[g["signal_id"]].append(g)
        gate_stats[g["gate_name"]]["total"] += 1
        gate_stats[g["gate_name"]]["passed"] += int(bool(g["passed"]))

    gate_table = []
    for gname, st in gate_stats.items():
        lo, hi = wilson_ci_95(st["passed"], st["total"])
        gate_table.append(
            {
                "gate_name": gname,
                "total": st["total"],
                "passed": st["passed"],
                "failed": st["total"] - st["passed"],
                "pass_rate_pct": round(100.0 * st["passed"] / st["total"], 1) if st["total"] else 0.0,
                "wilson_95_ci": [round(lo * 100, 1), round(hi * 100, 1)],
            }
        )
    gate_table.sort(key=lambda x: x["pass_rate_pct"])

    # Strategy ranking table
    strat_groups: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"signals": 0, "bets": 0, "rejects": 0, "avg_gate_pass": [], "evs": [], "prices": []}
    )
    taxonomy_sets: Counter[tuple[str, ...]] = Counter()
    counterfactual_remove_one: dict[str, int] = Counter()
    all_pass_75_plus_no_hard = 0
    for sig in signals:
        sg = strat_groups[sig["strategy_id"]]
        sg["signals"] += 1
        if sig["decision"] == "BET":
            sg["bets"] += 1
        else:
            sg["rejects"] += 1
        if sig.get("ev_per_contract") is not None:
            sg["evs"].append(float(sig["ev_per_contract"]))
        if sig.get("price_usd") is not None:
            sg["prices"].append(float(sig["price_usd"]))

        sgates = gates_by_sig.get(sig["id"], [])
        if sgates:
            names = tuple(sorted(g["gate_name"] for g in sgates))
            taxonomy_sets[names] += 1
            n_pass = sum(1 for g in sgates if g["passed"])
            sg["avg_gate_pass"].append(n_pass / len(sgates))
            failed = [g["gate_name"] for g in sgates if not g["passed"]]
            if n_pass / len(sgates) >= 0.75:
                all_pass_75_plus_no_hard += 1
            if len(failed) == 1:
                counterfactual_remove_one[failed[0]] += 1
            elif len(failed) >= 1 and (n_pass + 1) / len(sgates) >= 0.75 and sig["decision"] == "REJECT":
                for fg in failed:
                    counterfactual_remove_one[f"{fg} (reaches >=75% if flipped)"] += 1

    strategy_rankings = []
    for sid, sg in strat_groups.items():
        lo, hi = wilson_ci_95(sg["bets"], sg["signals"])
        strategy_rankings.append(
            {
                "strategy_id": sid,
                "signals": sg["signals"],
                "bets": sg["bets"],
                "rejects": sg["rejects"],
                "bet_rate_pct": round(100.0 * sg["bets"] / sg["signals"], 1) if sg["signals"] else 0.0,
                "bet_rate_wilson_95_ci": [round(lo * 100, 1), round(hi * 100, 1)],
                "avg_gate_pass_pct": round(100.0 * sum(sg["avg_gate_pass"]) / len(sg["avg_gate_pass"]), 1) if sg["avg_gate_pass"] else 0.0,
                "avg_ev_per_contract": round(sum(sg["evs"]) / len(sg["evs"]), 4) if sg["evs"] else 0.0,
                "median_price_usd": round(sorted(sg["prices"])[len(sg["prices"]) // 2], 4) if sg["prices"] else 0.0,
            }
        )
    strategy_rankings.sort(key=lambda x: (x["bets"], x["avg_gate_pass_pct"]), reverse=True)

    # 2b. Forensic audit of BET signals (underdog bias) & RISK_LIMITS double-counting
    bet_signals = [s for s in signals if s.get("decision") == "BET"]
    bet_prices = [float(s["price_usd"]) for s in bet_signals if s.get("price_usd") is not None]
    bet_underdogs = sum(1 for p in bet_prices if p < 0.50)
    bet_favorites = sum(1 for p in bet_prices if p >= 0.50)
    risk_fail_rows = [g for g in gates if g["gate_name"] == "RISK_LIMITS" and not g["passed"]]
    risk_fail_due_to_zero_units = sum(1 for g in risk_fail_rows if "units=0" in str(g.get("value") or ""))

    # 3. Simulations headline disagreement audit
    sims = [dict(r) for r in conn.execute("SELECT * FROM simulations").fetchall()]
    disags = [float(s["disagreement"]) for s in sims if s.get("disagreement") is not None]
    inj_swings = [abs(float(s["inj_swing"])) for s in sims if s.get("inj_swing") is not None]

    # 4. Data/LEDGER.jsonl audit (join PICK_PUBLISHED by pick_id for synthetic isolation!)
    ledger_path = repo_root / "data" / "LEDGER.jsonl"
    ledger_counts: Counter[str] = Counter()
    order_statuses: Counter[str] = Counter()
    order_errors: Counter[str] = Counter()
    order_attempt_pick_ids: set[str] = set()
    published_by_pick_id: dict[str, dict[str, Any]] = {}
    settled_records: list[dict[str, Any]] = []
    auth_ok = 0
    auth_fail = 0
    if ledger_path.exists():
        for line in ledger_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            kind = str(rec.get("event_type") or rec.get("kind") or rec.get("type") or "?")
            ledger_counts[kind] += 1
            p = rec.get("payload", rec)
            if kind == "PICK_PUBLISHED":
                pid = str(p.get("pick_id") or "")
                if pid:
                    published_by_pick_id[pid] = p
            elif kind == "ORDER_ATTEMPT":
                pid = str(p.get("pick_id") or "")
                if pid:
                    order_attempt_pick_ids.add(pid)
                st = str(p.get("status") or p.get("outcome") or "?")
                order_statuses[st] += 1
                if st == "FAILED_LOGGED":
                    err_txt = str(p.get("response") or p.get("error") or p.get("detail") or "")
                    if "Washington" in err_txt or "403" in err_txt:
                        order_errors["HTTP_403_GEO_RESTRICTION_WASHINGTON"] += 1
                    elif "invalid_price" in err_txt or "400" in err_txt:
                        order_errors["HTTP_400_INVALID_PRICE_TICK"] += 1
                    else:
                        order_errors[err_txt[:60] or "other_failure"] += 1
            elif kind == "AUTH_CHECK":
                if p.get("authenticated") or p.get("ok"):
                    auth_ok += 1
                else:
                    auth_fail += 1
            elif kind == "PICK_SETTLED":
                settled_records.append(p)

    settled_real = 0
    settled_syn = 0
    settled_without_order_attempt = 0
    for sp in settled_records:
        pid = str(sp.get("pick_id") or "")
        pub = published_by_pick_id.get(pid, {})
        joined_text = " ".join(
            str(pub.get(k) or "") for k in ("event_label", "ticker", "title", "strategy_id", "source")
        )
        if _is_synthetic_text(joined_text):
            settled_syn += 1
        else:
            settled_real += 1
            if pid and pid not in order_attempt_pick_ids:
                settled_without_order_attempt += 1

    # 5. Auth check JSON snapshot
    auth_check_path = repo_root / "data" / "auth_checks" / "latest_auth_check.json"
    latest_auth = json.loads(auth_check_path.read_text(encoding="utf-8")) if auth_check_path.exists() else {}

    # 6. Pre-registrations count
    preregs = [dict(r) for r in conn.execute("SELECT strategy_id, frozen_at, payload_sha256 FROM preregistrations ORDER BY frozen_at").fetchall()]

    # 7. DB row health flags (empty critical tables!)
    empty_tables = []
    for (tname,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
        c = conn.execute(f'SELECT COUNT(*) FROM "{tname}"').fetchone()[0]
        if c == 0:
            empty_tables.append(tname)

    conn.close()

    return {
        "trades_audit": {
            "total_db_trades": len(raw_trades),
            "real_closed_count": len(real_closed),
            "real_resting_count": len(real_resting),
            "synthetic_excluded_count": len(synthetic_trades),
            "real_closed_wins": real_wins,
            "real_closed_win_rate_pct": round(100.0 * real_wins / len(real_closed), 1) if real_closed else 0.0,
            "real_closed_win_rate_wilson_95_ci": [round(win_ci[0] * 100, 1), round(win_ci[1] * 100, 1)],
            "real_closed_cost_usd": real_cost,
            "real_closed_pnl_usd": real_pnl,
            "real_closed_roi_pct": round(100.0 * real_pnl / real_cost, 2) if real_cost > 0 else 0.0,
            "penny_contracts_flagged": sum(1 for t in real_closed + real_resting if t["is_penny_contract"]),
            "real_closed": real_closed,
            "real_resting": real_resting,
        },
        "signals_total": len(signals),
        "validation_gates_total": len(gates),
        "gate_pass_rates": gate_table,
        "gate_taxonomy_variants": [
            {"count": cnt, "gates": list(gset)} for gset, cnt in taxonomy_sets.most_common()
        ],
        "signals_at_or_above_75pct": all_pass_75_plus_no_hard,
        "single_blocker_ablation": dict(counterfactual_remove_one.most_common(12)),
        "forensic_findings": {
            "bet_signals_total": len(bet_signals),
            "bet_underdogs_lt_50c": bet_underdogs,
            "bet_favorites_ge_50c": bet_favorites,
            "bet_price_min_usd": round(min(bet_prices), 4) if bet_prices else None,
            "bet_price_max_usd": round(max(bet_prices), 4) if bet_prices else None,
            "bet_price_mean_usd": round(sum(bet_prices) / len(bet_prices), 4) if bet_prices else None,
            "risk_limits_total_fails": len(risk_fail_rows),
            "risk_limits_fails_with_units_zero": risk_fail_due_to_zero_units,
            "risk_limits_double_count_pct": round(100.0 * risk_fail_due_to_zero_units / len(risk_fail_rows), 1) if risk_fail_rows else 0.0,
        },
        "strategy_rankings": strategy_rankings,
        "simulations_audit": {
            "count": len(sims),
            "mean_disagreement": round(sum(disags) / len(disags), 4) if disags else None,
            "max_disagreement": round(max(disags), 4) if disags else None,
            "nonzero_injury_swing_count": sum(1 for x in inj_swings if x > 1e-6),
            "max_injury_swing": round(max(inj_swings), 4) if inj_swings else None,
        },
        "ledger_jsonl_audit": {
            "event_counts": dict(ledger_counts.most_common()),
            "order_attempt_statuses": dict(order_statuses.most_common()),
            "order_attempt_errors": dict(order_errors.most_common()),
            "auth_check_ok": auth_ok,
            "auth_check_fail": auth_fail,
            "settled_real_count": settled_real,
            "settled_synthetic_count": settled_syn,
            "settled_real_without_order_attempt": settled_without_order_attempt,
        },
        "latest_auth_check": latest_auth,
        "preregistrations": preregs,
        "empty_db_tables": empty_tables,
    }
