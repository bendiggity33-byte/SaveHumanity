"""Probability-independence audit: model vs market vs blend, on identical rows.

Four different numbers can sit on one signal row, and the old schema let them
blur together:

``model_prob_independent`` (v2 column; recovered for legacy rows)
    The estimator average (estimator A + estimator B) / 2. It never saw the
    market price. This is the only number that can claim to be a prediction.
``market_price`` (``price_usd``, the executable YES ask at signal time)
    What the market charged for the side being traded.
``market_complement`` (``market_prob``)
    1 minus the complementary leg's ask. A second market-derived reference.
``blend`` (``model_prob`` / ``blend_prob_market_anchored``)
    The market-anchored blend used for EV and gating. It contains the market
    by construction and must never be reported as an independent model.

Rules enforced here
-------------------
* Every model is scored on the SAME rows: a row enters the comparison only if
  every series it is compared on is present, and its outcome is verified.
* Legacy rows (written before schema v2) have no independent column. Their
  independent value is recovered from the ``estA=… estB=…`` text written at
  prediction time (3 decimal places). The recovery is tagged per row and
  reported as a count; it is never presented as a stored value.
* Leakage: a signal written after its market closed, or after the outcome
  settled, is excluded and counted. Nothing post-event is used.
* Uncertainty is event-clustered (see ``inference.py``); the signal count and
  the unique-event count are always printed together.

Run: ``python -m savehumanity.prob_audit --db data/savehumanity.db``
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from .inference import (brier, calibration_bins, cluster_bootstrap_mean,
                        cluster_bootstrap_paired_diff, log_loss, wilson_interval)
from .kalshi_fees__sh22b68fa5 import taker_fee_usd

SOURCE_STORED = "stored_v2_column"
SOURCE_RECOVERED = "recovered_from_decision_reason_3dp"
SOURCE_MISSING = "missing"
_EST_RE = re.compile(r"estA=([0-9]*\.?[0-9]+)\s+estB=([0-9]*\.?[0-9]+)")
N_BOOT = 2000
SEED = 20261230


def _epoch(text) -> float | None:
    if not text:
        return None
    s = str(text).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def independent_for_row(row) -> tuple[float | None, str]:
    """(independent probability, provenance) for one signal row."""
    v = row.get("model_prob_independent")
    if v is not None:
        return float(v), SOURCE_STORED
    m = _EST_RE.search(row.get("decision_reason") or "")
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        if 0.0 <= a <= 1.0 and 0.0 <= b <= 1.0:
            return (a + b) / 2.0, SOURCE_RECOVERED
    return None, SOURCE_MISSING


def load_observations(conn) -> tuple[list[dict], dict]:
    """All resolved signals, each annotated with usability and exclusion reasons."""
    # The read-only open never migrates, so a legacy DB may lack the v2 columns.
    # Missing v2 columns are read as NULL: the provenance logic then recovers
    # or excludes the row exactly as it would for an unmigrated legacy row.
    have = {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
    v2 = ("model_prob_independent", "blend_prob_market_anchored", "prob_schema_version")
    v2_sql = ", ".join(f"s.{c}" if c in have else f"NULL AS {c}" for c in v2)
    rows = [dict(r) for r in conn.execute(
        "SELECT s.id, s.ts, s.game_id, s.ticker, s.strategy_id, s.side, s.decision, s.model_prob, "
        "s.market_prob, s.price_usd, s.decision_reason, " + v2_sql + ", "
        "r.result, r.settlement_ts, m.close_time AS market_close_time "
        "FROM signals s JOIN market_resolutions r ON r.ticker = s.ticker "
        "LEFT JOIN markets m ON m.ticker = s.ticker "
        "WHERE r.result IN ('yes','no') ORDER BY s.id").fetchall()]
    obs, excl = [], {"no_price": 0, "no_independent": 0, "leak_after_close": 0,
                     "leak_after_settlement": 0, "no_blend": 0}
    for r in rows:
        p_ind, src = independent_for_row(r)
        blend = r["blend_prob_market_anchored"] if r["blend_prob_market_anchored"] is not None else r["model_prob"]
        o = {"signal_id": r["id"], "event": r["game_id"] or r["ticker"], "ticker": r["ticker"],
             "strategy_id": r["strategy_id"], "decision": r["decision"], "ts": r["ts"],
             "y": 1 if r["result"] == "yes" else 0,
             "p_independent": p_ind, "independent_source": src,
             "p_market": r["price_usd"], "p_complement": r["market_prob"], "p_blend": blend,
             "reasons": []}
        close_ep = _epoch(r["market_close_time"])
        settle_ep = _epoch(r["settlement_ts"])
        if r["ts"] is not None and close_ep is not None and r["ts"] >= close_ep:
            o["reasons"].append("leak_after_close")
        if r["ts"] is not None and settle_ep is not None and r["ts"] >= settle_ep:
            o["reasons"].append("leak_after_settlement")
        if o["p_market"] is None or not 0.0 < float(o["p_market"]) < 1.0:
            o["reasons"].append("no_price")
        if p_ind is None:
            o["reasons"].append("no_independent")
        if blend is None:
            o["reasons"].append("no_blend")
        for reason in o["reasons"]:
            excl[reason] = excl.get(reason, 0) + 1
        obs.append(o)
    usable = [o for o in obs if not o["reasons"]]
    return usable, {"resolved_rows": len(rows), "usable_rows": len(usable), "excluded": excl,
                    "independent_source_counts": _count([o["independent_source"] for o in obs])}


def _count(items):
    out: dict = {}
    for i in items:
        out[i] = out.get(i, 0) + 1
    return out


def _score(series: list[float], ys: list[int], events: list[str]) -> dict:
    n = len(ys)
    k = sum(1 for p, y in zip(series, ys) if (p >= 0.5) == (y == 1))
    lo, hi = wilson_interval(k, n)
    b = cluster_bootstrap_mean([brier(p, y) for p, y in zip(series, ys)], events, n_boot=N_BOOT, seed=SEED)
    ll = cluster_bootstrap_mean([log_loss(p, y) for p, y in zip(series, ys)], events, n_boot=N_BOOT, seed=SEED)
    cal = calibration_bins(series, ys, n_bins=5)
    return {"n_signals": n, "n_events": len(set(events)),
            "brier": b["mean"], "brier_ci95": [b["ci_lo"], b["ci_hi"]],
            "log_loss": ll["mean"], "log_loss_ci95": [ll["ci_lo"], ll["ci_hi"]],
            "accuracy": round(k / n, 4) if n else None,
            "accuracy_wilson95": [round(lo, 4), round(hi, 4)] if n else [None, None],
            "ece": cal["ece"], "calibration_bins": cal["bins"],
            "observed_yes_rate": round(sum(ys) / n, 4) if n else None,
            "mean_forecast": round(sum(series) / n, 4) if n else None}


def compare(obs: list[dict]) -> dict:
    """Score each series on identical rows and test paired differences by event."""
    if not obs:
        return {"n_signals": 0, "note": "no usable resolved rows: nothing to compare"}
    ys = [o["y"] for o in obs]
    ev = [o["event"] for o in obs]
    series = {"independent_model": [o["p_independent"] for o in obs],
              "market_price": [float(o["p_market"]) for o in obs],
              "market_anchored_blend": [float(o["p_blend"]) for o in obs]}
    scores = {k: _score(v, ys, ev) for k, v in series.items()}
    pairs = {}
    for a, b in (("independent_model", "market_price"), ("market_anchored_blend", "market_price"),
                 ("independent_model", "market_anchored_blend")):
        la = [brier(p, y) for p, y in zip(series[a], ys)]
        lb = [brier(p, y) for p, y in zip(series[b], ys)]
        ga = [log_loss(p, y) for p, y in zip(series[a], ys)]
        gb = [log_loss(p, y) for p, y in zip(series[b], ys)]
        pairs[f"{a}_minus_{b}"] = {
            "brier_diff": cluster_bootstrap_paired_diff(la, lb, ev, n_boot=N_BOOT, seed=SEED),
            "log_loss_diff": cluster_bootstrap_paired_diff(ga, gb, ev, n_boot=N_BOOT, seed=SEED),
        }
    # Chronological holdout: first 60% of rows vs last 40%. The estimators are
    # not refit here, so this only tests whether any edge is stable over time.
    ordered = sorted(obs, key=lambda o: (o["ts"] or 0, o["signal_id"]))
    cut = int(len(ordered) * 0.6)
    late = ordered[cut:]
    holdout = None
    if len(late) >= 2:
        lys = [o["y"] for o in late]
        lev = [o["event"] for o in late]
        li = [brier(o["p_independent"], o["y"]) for o in late]
        lm = [brier(float(o["p_market"]), o["y"]) for o in late]
        holdout = {"n_signals": len(late), "n_events": len(set(lev)),
                   "brier_independent_minus_market": cluster_bootstrap_paired_diff(
                       li, lm, lev, n_boot=N_BOOT, seed=SEED),
                   "observed_yes_rate": round(sum(lys) / len(lys), 4)}
    return {"n_signals": len(obs), "n_events": len(set(ev)), "scores": scores,
            "paired_differences": pairs, "chronological_holdout_last40pct": holdout}


def gate_effects(conn, usable_ids: set[int]) -> dict:
    """Realised per-bet return (1 contract, taker fee) for signals that passed or failed each gate."""
    gates = {}
    rows = conn.execute("SELECT signal_id, gate_name, passed FROM validation_gates").fetchall()
    sig_info = {r["id"]: r for r in conn.execute(
        "SELECT s.id, s.game_id, s.price_usd, r.result FROM signals s JOIN market_resolutions r "
        "ON r.ticker=s.ticker WHERE r.result IN ('yes','no')").fetchall()}
    by_gate: dict[str, dict] = {}
    for g in rows:
        if g["signal_id"] not in usable_ids or g["signal_id"] not in sig_info:
            continue
        s = sig_info[g["signal_id"]]
        price = float(s["price_usd"])
        y = 1 if s["result"] == "yes" else 0
        ret = (y - price - float(taker_fee_usd(price, 1))) / price
        d = by_gate.setdefault(g["gate_name"], {"pass": [], "fail": []})
        d["pass" if g["passed"] else "fail"].append((ret, s["game_id"]))
    for name, d in sorted(by_gate.items()):
        entry = {}
        for side in ("pass", "fail"):
            vals = d[side]
            res = cluster_bootstrap_mean([v for v, _ in vals], [e for _, e in vals], n_boot=N_BOOT, seed=SEED)
            entry[side] = {"n_signals": res["n"], "n_events": res["n_events"],
                           "mean_return_per_dollar": res["mean"],
                           "ci95": [res["ci_lo"], res["ci_hi"]]}
        gates[name] = entry
    return gates


MIN_EVENTS_SUFFICIENT = 30


def data_coverage(conn, usable: list[dict]) -> dict:
    """What historical data exists, by category, and whether it is enough to test.

    Classification per category (never fabricated, never filled from synthetic rows):
    ``SUFFICIENT`` = at least ``MIN_EVENTS_SUFFICIENT`` unique usable events with
    independent probabilities and verified outcomes; ``INSUFFICIENT`` = some usable
    rows but fewer events; ``NO_MODEL`` = resolved outcomes exist but no usable
    independent prediction; ``NONE`` = no outcomes at all.
    """
    def q(sql):
        return [tuple(r) for r in conn.execute(sql).fetchall()]

    resolved = q("SELECT COALESCE(category,'(none)'), result, COUNT(*) FROM market_resolutions "
                 "GROUP BY 1,2 ORDER BY 1,2")
    markets = q("SELECT COALESCE(category,'(none)'), COUNT(*) FROM markets GROUP BY 1 ORDER BY 1")

    def blank():
        return {"resolved_markets": 0, "yes": 0, "no": 0, "usable_events": set(), "usable_signals": 0}

    cats: dict = {}
    for cat, result, n in resolved:
        d = cats.setdefault(cat, blank())
        d["resolved_markets"] += n
        d[result] = d.get(result, 0) + n
    cat_of = {r[0]: r[1] for r in q("SELECT ticker, COALESCE(category,'(none)') FROM market_resolutions")}
    for o in usable:
        d = cats.setdefault(cat_of.get(o["ticker"], "(none)"), blank())
        d["usable_events"].add(o["event"])
        d["usable_signals"] += 1
    out = {}
    for c, d in sorted(cats.items()):
        events = len(d["usable_events"])
        if events >= MIN_EVENTS_SUFFICIENT:
            status = "SUFFICIENT"
        elif d["usable_signals"] > 0:
            status = "INSUFFICIENT"
        elif d["resolved_markets"] > 0:
            status = "NO_MODEL"   # outcomes exist, but no usable independent prediction
        else:
            status = "NONE"
        out[c] = {"resolved_markets": d["resolved_markets"], "yes": d["yes"], "no": d["no"],
                  "usable_signals": d["usable_signals"], "usable_events": events, "status": status}
    present = {r[0] for r in q("SELECT name FROM sqlite_master WHERE type='table'")}
    # Tables absent from an un-migrated DB are reported as None, never as zero.
    tables = {t: (q(f"SELECT COUNT(*) FROM {t}")[0][0] if t in present else None) for t in (
        "games", "team_stats", "injuries", "player_game_stats", "price_ticks", "markets",
        "market_resolutions", "signals", "simulations", "trades", "order_events")}
    return {
        "by_category": out,
        "markets_by_category": {c: n for c, n in markets},
        "tables": tables,
        "games_verified_final": q("SELECT COUNT(*) FROM games WHERE status='final' AND verified=1")[0][0],
        "not_collected": ["sports game outcomes (verified finals) for the estimator path",
                          "player-level box scores for prop validation"],
    }


def build_payload(conn) -> dict:
    usable, cov = load_observations(conn)
    usable_ids = {o["signal_id"] for o in usable}
    bet_rows = [o for o in usable if o["decision"] == "BET"]
    payload = {
        "schema": "prob_audit.v1",
        "coverage": cov,
        "all_usable": compare(usable),
        "bet_only": compare(bet_rows),
        "by_strategy": {s: compare([o for o in usable if o["strategy_id"] == s])
                        for s in sorted({o["strategy_id"] for o in usable})},
        "gate_effects": gate_effects(conn, usable_ids),
        "game_level_simulations": _game_level(conn),
        "data_coverage": data_coverage(conn, usable),
        "verdict": _verdict(usable),
    }
    body = json.dumps(payload, sort_keys=True, default=str)
    payload["payload_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return payload


def _game_level(conn) -> dict:
    n_final = conn.execute("SELECT COUNT(*) FROM simulations s JOIN games g ON g.game_id=s.game_id "
                           "WHERE g.status='final' AND g.verified=1").fetchone()[0]
    n_sims = conn.execute("SELECT COUNT(*) FROM simulations").fetchone()[0]
    return {"simulations_total": n_sims, "simulations_with_verified_final": n_final,
            "status": "NO_OUTCOMES" if n_final == 0 else "EVALUATED_ELSEWHERE",
            "note": "The sports game path has no verified finals in the canonical DB, so its "
                    "estimators cannot yet be scored against outcomes."}


def _verdict(usable: list[dict]) -> str:
    n = len(usable)
    events = len({o["event"] for o in usable})
    if n == 0:
        return "NO_EVIDENCE: no resolved rows with an independent probability and a verified outcome."
    if events < 30:
        return (f"INSUFFICIENT: {n} signals across {events} events. Event-clustered intervals are "
                "reported but are too wide to support a claim of edge.")
    return f"SAMPLE_PRESENT: {n} signals across {events} events. See intervals before concluding."


def render_markdown(p: dict) -> str:
    cov = p["coverage"]
    L = ["# Probability independence audit (generated)", "",
         "_Generated by `python -m savehumanity.prob_audit`. Read-only over the canonical DB._", "",
         f"**Verdict:** {p['verdict']}", "",
         "## Coverage",
         f"- Resolved signal rows: {cov['resolved_rows']}; usable for comparison: **{cov['usable_rows']}**",
         f"- Exclusions (a row can have several): `{json.dumps(cov['excluded'], sort_keys=True)}`",
         f"- Independent-probability provenance: `{json.dumps(cov['independent_source_counts'], sort_keys=True)}`",
         "- Recovered values come from `estA`/`estB` text written at prediction time (3 dp). They are "
         "reported separately and are not stored independent values.", ""]
    for label, key in (("All usable rows", "all_usable"), ("BET decisions only", "bet_only")):
        c = p[key]
        L += [f"## {label}", f"Signals: {c.get('n_signals', 0)}; unique events: {c.get('n_events', 0)}"]
        if c.get("scores"):
            L += ["", "| series | n | events | Brier [95% CI] | log loss [95% CI] | accuracy [Wilson 95%] | ECE | mean forecast | YES rate |",
                  "|---|---|---|---|---|---|---|---|---|"]
            for name, s in c["scores"].items():
                L.append(f"| {name} | {s['n_signals']} | {s['n_events']} | {s['brier']} {s['brier_ci95']} | "
                         f"{s['log_loss']} {s['log_loss_ci95']} | {s['accuracy']} {s['accuracy_wilson95']} | "
                         f"{s['ece']} | {s['mean_forecast']} | {s['observed_yes_rate']} |")
            L += ["", "Paired differences (event-clustered bootstrap; negative = first series better):", ""]
            for name, d in c["paired_differences"].items():
                bd = d["brier_diff"]
                L.append(f"- `{name}`: Brier diff {bd['mean']} [{bd['ci_lo']}, {bd['ci_hi']}], "
                         f"p≈{bd.get('p_two_sided')}, events={bd['n_events']}")
        L.append("")
    L += ["## Gate effects (realised, 1 contract, taker fee; pass vs fail)", ""]
    if p["gate_effects"]:
        L += ["| gate | pass n / events | pass mean return [95% CI] | fail n / events | fail mean return [95% CI] |",
              "|---|---|---|---|---|"]
        for g, e in p["gate_effects"].items():
            pa, fa = e["pass"], e["fail"]
            L.append(f"| {g} | {pa['n_signals']} / {pa['n_events']} | {pa['mean_return_per_dollar']} {pa['ci95']} | "
                     f"{fa['n_signals']} / {fa['n_events']} | {fa['mean_return_per_dollar']} {fa['ci95']} |")
    else:
        L.append("No gate rows matched resolved signals.")
    dc = p["data_coverage"]
    L += ["## Data coverage (per category)", "",
          "| category | resolved markets (yes/no) | usable signals | usable events | status |",
          "|---|---|---|---|---|"]
    for c, d in dc["by_category"].items():
        L.append(f"| {c} | {d['resolved_markets']} ({d['yes']}/{d['no']}) | {d['usable_signals']} | "
                 f"{d['usable_events']} | **{d['status']}** |")
    L += ["", "Thresholds: SUFFICIENT needs %d unique usable events; INSUFFICIENT = usable rows but fewer "
          "events; NO_MODEL = resolved outcomes but no usable independent prediction; NONE = no outcomes."
          % MIN_EVENTS_SUFFICIENT, "",
          f"Tables: `{json.dumps(dc['tables'], sort_keys=True)}`",
          f"Not collected: {'; '.join(dc['not_collected'])}", ""]
    gl = p["game_level_simulations"]
    L += ["", "## Game-level simulations", f"- Simulations stored: {gl['simulations_total']}; "
          f"with a verified final: **{gl['simulations_with_verified_final']}** → {gl['status']}.",
          f"- {gl['note']}", "",
          f"Payload fingerprint: `{p.get('payload_sha256')}`", ""]
    return "\n".join(L)


def _main(argv=None) -> int:
    import argparse
    from .db import connect_readonly
    ap = argparse.ArgumentParser(description="Read-only probability independence audit.")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--json-out", default="data/prob_audit/prob_audit_latest.json")
    ap.add_argument("--md-out", default="reports/PROBABILITY_INDEPENDENCE_AUDIT.md")
    args = ap.parse_args(argv)
    conn = connect_readonly(args.db)
    payload = build_payload(conn)
    Path(args.json_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json_out).write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
    Path(args.md_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.md_out).write_text(render_markdown(payload))
    print(f"usable={payload['coverage']['usable_rows']} verdict={payload['verdict'][:60]}")
    print(f"fingerprint={payload['payload_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
