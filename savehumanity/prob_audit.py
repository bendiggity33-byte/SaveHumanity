"""Probability-independence audit: independent model vs market vs blend.

Audit finding (2026-12-30, verified on the canonical DB)
---------------------------------------------------------
``signals.model_prob`` is NOT an independent model prediction. It is the
market-anchored blend ``0.5 * model + 0.5 * market`` (the blend weights are
the inverse out-of-sample log-losses and equal the 0.5/0.5 defaults in every
stored row checked). Every calibration / ROI-ranking number that compared
``model_prob`` with the market was therefore comparing the market against a
mixture containing the market. This module keeps the three quantities apart:

* ``p_estimator_a`` / ``p_estimator_b``  — the two independent estimators
  (parsed from the stored decision reason for the 134 signals that carry them;
  provenance is recorded per row).
* ``p_indep``  = mean(A, B)              — the independent model output.
* ``p_blend``  = stored ``signals.model_prob`` — market-anchored, NOT a model.
* ``p_market`` = executable YES ask at the signal timestamp (``price_usd``),
  and ``p_market_implied`` = 1 - opposite-leg ask (``market_prob``).

Model-vs-market comparisons use ``p_indep`` against ``p_market`` on identical
rows (same signal, same timestamp, same resolved outcome), with an
event-clustered paired bootstrap (see ``eval_stats``).

Read-only: the DB is opened ``mode=ro``; nothing is written here.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Optional

from . import eval_stats as es

ESTIMATOR_RE = re.compile(r"estA=([0-9.]+) estB=([0-9.]+)")
SYNTHETIC_SOURCES = ("SEED_SYNTHETIC",)
MIN_EVENTS_FOR_CLAIM = 30  # below this, every verdict is INSUFFICIENT_DATA


def _epoch(v) -> Optional[float]:
    from .resolution_settlement import _evidence_epoch
    return _evidence_epoch(v)


def load_observations(db_path: str | Path, *, include_synthetic: bool = False) -> dict:
    """Return resolved, paired observations plus an exclusion ledger."""
    conn = sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        has_v2 = "p_estimator_a" in {r[1] for r in conn.execute("PRAGMA table_info(signals)")}
        q = ("SELECT s.id, s.ts, s.game_id, s.ticker, s.strategy_id, s.side, s.model_prob, "
             "s.market_prob, s.price_usd, s.decision, s.decision_reason, "
             + ("s.p_estimator_a, s.p_estimator_b, s.prob_schema, " if has_v2 else
                "NULL AS p_estimator_a, NULL AS p_estimator_b, NULL AS prob_schema, ") +
             "m.source AS market_source, m.event_ticker, m.close_time, "
             "r.result, r.settlement_ts "
             "FROM signals s LEFT JOIN markets m ON m.ticker = s.ticker "
             "LEFT JOIN market_resolutions r ON r.ticker = s.ticker "
             "ORDER BY s.ts, s.id")
        rows = conn.execute(q).fetchall()
    finally:
        conn.close()
    excl = {"total_signals": len(rows), "synthetic": 0, "unresolved": 0,
            "no_estimator_parse": 0, "non_yes_side": 0, "missing_price": 0,
            "stored_column_rows": 0,
            "lookahead_outcome_before_signal": 0, "included": 0}
    obs = []
    for r in rows:
        if not include_synthetic and (r["market_source"] in SYNTHETIC_SOURCES):
            excl["synthetic"] += 1
            continue
        if r["result"] not in ("yes", "no"):
            excl["unresolved"] += 1
            continue
        if (r["side"] or "").lower() != "yes":
            excl["non_yes_side"] += 1  # estimator semantics are defined for the YES leg only
            continue
        if r["prob_schema"] == "v2_independent" and r["p_estimator_a"] is not None \
                and r["p_estimator_b"] is not None:
            a, b = float(r["p_estimator_a"]), float(r["p_estimator_b"])
            provenance = "stored_column"
        else:
            m = ESTIMATOR_RE.search(r["decision_reason"] or "")
            if not m:
                excl["no_estimator_parse"] += 1
                continue
            a, b = float(m.group(1)), float(m.group(2))
            provenance = "parsed_decision_reason"
        if r["model_prob"] is None or r["price_usd"] is None:
            excl["missing_price"] += 1
            continue
        ts = float(r["ts"])
        outcome_ts = _epoch(r["settlement_ts"])
        if outcome_ts is not None and outcome_ts < ts:
            # outcome evidence predates the forecast: lookahead, never scored
            excl["lookahead_outcome_before_signal"] += 1
            continue
        p_indep = 0.5 * (a + b)
        y = 1 if r["result"] == "yes" else 0
        p_mkt_ask = float(r["price_usd"])
        p_mkt_impl = float(r["market_prob"]) if r["market_prob"] is not None else None
        p_mkt = p_mkt_ask if p_mkt_impl is None else 0.5 * (p_mkt_ask + p_mkt_impl)
        event = r["event_ticker"] or (r["ticker"].rsplit("-", 1)[0] if r["ticker"] else r["game_id"])
        obs.append({
            "id": r["id"], "ts": ts, "ticker": r["ticker"], "event": event,
            "strategy_id": r["strategy_id"], "decision": r["decision"],
            "p_estimator_a": a, "p_estimator_b": b, "p_indep": p_indep,
            "p_blend": float(r["model_prob"]), "p_market_ask": p_mkt_ask,
            "p_market_implied": p_mkt_impl, "p_market": p_mkt,
            "y": y, "provenance": provenance,
        })
        excl["included"] += 1
        if provenance == "stored_column":
            excl["stored_column_rows"] += 1
    return {"observations": obs, "exclusions": excl}


def blend_weight_diagnostic(obs: list[dict]) -> dict:
    """Recover the market weight in the stored blend: blend = (1-w)*indep + w*market_implied."""
    ws = []
    for o in obs:
        mi = o["p_market_implied"]
        if mi is None or abs(mi - o["p_indep"]) < 1e-6:
            continue
        ws.append((o["p_blend"] - o["p_indep"]) / (mi - o["p_indep"]))
    if not ws:
        return {"n": 0}
    ws.sort()
    return {"n": len(ws), "median_market_weight": ws[len(ws) // 2],
            "min": ws[0], "max": ws[-1],
            "interpretation": "≈0.5 means the stored model_prob is a 50/50 market blend, not an independent forecast"}


def evaluate(obs: list[dict], *, n_boot: int = 4000) -> dict:
    ys = [o["y"] for o in obs]
    clusters = [o["event"] for o in obs]
    series = {
        "p_indep (A+B mean, independent)": [o["p_indep"] for o in obs],
        "p_estimator_a": [o["p_estimator_a"] for o in obs],
        "p_estimator_b": [o["p_estimator_b"] for o in obs],
        "p_blend (stored model_prob, market-anchored)": [o["p_blend"] for o in obs],
        "p_market (ask/implied mid)": [o["p_market"] for o in obs],
        "p_market_ask": [o["p_market_ask"] for o in obs],
    }
    scores = {k: es.score_block(v, ys) for k, v in series.items()}
    pairs = {}
    ind_b = [es.brier(p, y) for p, y in zip(series["p_indep (A+B mean, independent)"], ys)]
    ind_l = [es.log_loss(p, y) for p, y in zip(series["p_indep (A+B mean, independent)"], ys)]
    mkt_b = [es.brier(p, y) for p, y in zip(series["p_market (ask/implied mid)"], ys)]
    mkt_l = [es.log_loss(p, y) for p, y in zip(series["p_market (ask/implied mid)"], ys)]
    bl_b = [es.brier(p, y) for p, y in zip(series["p_blend (stored model_prob, market-anchored)"], ys)]
    pairs["indep_minus_market_brier"] = es.cluster_bootstrap_mean_diff(ind_b, mkt_b, clusters, n_boot=n_boot)
    pairs["indep_minus_market_logloss"] = es.cluster_bootstrap_mean_diff(ind_l, mkt_l, clusters, n_boot=n_boot)
    pairs["blend_minus_market_brier"] = es.cluster_bootstrap_mean_diff(bl_b, mkt_b, clusters, n_boot=n_boot)
    # chronological out-of-sample check (fixed rules; no refit)
    folds = []
    for f in es.walk_forward_folds(obs, n_folds=2, key="ts"):
        t = f["test"]
        ty = [o["y"] for o in t]
        folds.append({"fold": f["fold"], "n": len(t), "events": len({o["event"] for o in t}),
                      "indep": es.score_block([o["p_indep"] for o in t], ty),
                      "market": es.score_block([o["p_market"] for o in t], ty)})
    return {"n_signals": len(obs), "n_unique_events": es.unique_events(clusters),
            "scores": scores, "paired": pairs, "walk_forward": folds,
            "calibration_indep": es.calibration_table(series["p_indep (A+B mean, independent)"], ys),
            "calibration_market": es.calibration_table(series["p_market (ask/implied mid)"], ys)}


def build(db_path: str | Path, *, include_synthetic: bool = False, n_boot: int = 4000) -> dict:
    loaded = load_observations(db_path, include_synthetic=include_synthetic)
    obs = loaded["observations"]
    out = {"schema": "prob_audit.v1", "db": str(db_path),
           "exclusions": loaded["exclusions"],
           "blend_weight_diagnostic": blend_weight_diagnostic(obs),
           "evaluation": evaluate(obs, n_boot=n_boot) if obs else {"n_signals": 0}}
    return out


def _fmt(x, nd=4):
    return "—" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def render_markdown(doc: dict) -> str:
    L = ["# Probability-independence audit (Priority 1)", "",
         "> Generated by `python -m savehumanity.prob_audit`. Read-only over the canonical DB.",
         "> `model_prob` is a **market-anchored blend**, not an independent prediction; this report",
         "> compares the independent model (A+B mean) against the market on identical resolved rows.", ""]
    ex = doc["exclusions"]
    L += ["## Sample and exclusions", "", "| item | count |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in ex.items()]
    bw = doc["blend_weight_diagnostic"]
    L += ["", "## What the stored blend actually is", ""]
    if bw.get("n"):
        L += [f"Implied market weight in `signals.model_prob` across {bw['n']} rows: median "
              f"**{bw['median_market_weight']:.3f}** (range {bw['min']:.3f}–{bw['max']:.3f}).",
              "A value near 0.5 confirms the stored probability used for edges and for",
              "`signal_roi` calibration is half market. Those edges understate the model's own gap.", ""]
    ev = doc["evaluation"]
    if not ev.get("n_signals"):
        L += ["**No resolved, parseable signals.** No independent-model-vs-market claim can be made.", ""]
        return "\n".join(L) + "\n"
    L += [f"## Scores on {ev['n_signals']} resolved signals ({ev['n_unique_events']} unique events)", "",
          "| forecaster | n | Brier | log loss | accuracy (95% Wilson) | mean forecast | realized | ECE(5) |",
          "|---|---:|---:|---:|---|---:|---:|---:|"]
    for k, s in ev["scores"].items():
        acc = s.get("accuracy_ci95") or [None, None]
        L.append(f"| {k} | {s['n']} | {_fmt(s.get('brier'))} | {_fmt(s.get('log_loss'))} | "
                 f"{_fmt(s.get('accuracy'), 3)} [{_fmt(acc[0], 3)}, {_fmt(acc[1], 3)}] | "
                 f"{_fmt(s.get('mean_forecast'), 3)} | {_fmt(s.get('realized_rate'), 3)} | {_fmt(s.get('ece_5bin'), 3)} |")
    L += ["", "## Paired comparisons (negative = first forecaster better)", "",
          "Event-clustered paired bootstrap; resamples events, not signals.", "",
          "| comparison | mean diff | 95% CI (events) | events | P(first better) |",
          "|---|---:|---|---:|---:|"]
    for k, p in ev["paired"].items():
        ci = p.get("ci95") or [None, None]
        L.append(f"| {k} | {_fmt(p.get('diff'))} | [{_fmt(ci[0])}, {_fmt(ci[1])}] | {p.get('n_events')} | "
                 f"{_fmt(p.get('p_a_better_bootstrap'), 3)} |")
    L += ["", "## Chronological halves (fixed rules, no refit)", "",
          "| fold | n | events | indep Brier | market Brier |", "|---|---:|---:|---:|---:|"]
    for f in ev["walk_forward"]:
        L.append(f"| {f['fold']} | {f['n']} | {f['events']} | {_fmt(f['indep'].get('brier'))} | "
                 f"{_fmt(f['market'].get('brier'))} |")
    L += ["", "## Verdict", ""]
    ne = ev["n_unique_events"]
    if ne < MIN_EVENTS_FOR_CLAIM:
        L += [f"**INSUFFICIENT_DATA** — {ne} unique events (< {MIN_EVENTS_FOR_CLAIM} required). "
              "No model-vs-market claim is made from this sample; the figures above are descriptive only.", ""]
    else:
        p = ev["paired"]["indep_minus_market_brier"]
        ci = p["ci95"]
        if ci[0] is not None and ci[1] is not None and ci[1] < 0:
            v = "independent model beats the market (paired event-level CI < 0)"
        elif ci[0] is not None and ci[0] > 0:
            v = "independent model is WORSE than the market (paired event-level CI > 0)"
        else:
            v = "no significant difference at the event level (CI includes 0)"
        L += [f"**{v}.** Brier diff {_fmt(p['diff'])}, 95% CI [{_fmt(ci[0])}, {_fmt(ci[1])}], "
              f"{p['n_events']} events.", ""]
    L += ["A genuine-edge claim needs the independent model to beat the market on identical rows with a "
          "paired event-level CI excluding zero, stable across chronological folds.", ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="savehumanity.prob_audit")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default="reports/PROBABILITY_INDEPENDENCE_AUDIT.md")
    ap.add_argument("--out-json", default="data/prob_audit/prob_audit_latest.json")
    ap.add_argument("--n-boot", type=int, default=4000)
    args = ap.parse_args(argv)
    doc = build(args.db, n_boot=args.n_boot)
    # Stable payload (no wall-clock) so reruns are byte-identical.
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(doc, indent=2, sort_keys=True, default=str) + "\n")
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(render_markdown(doc))
    print(json.dumps({"n_signals": doc["evaluation"].get("n_signals", 0),
                      "exclusions": doc["exclusions"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
