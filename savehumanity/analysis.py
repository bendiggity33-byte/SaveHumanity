"""Trade-history analysis: ROI, rankings, correlations, self-improvement.

This is the self-improving loop's brain:
  1. Parse the ledger's evaluations + settlements into trade records.
  2. Compute ROI / win-rate / EV-calibration per strategy and per event type,
     gate pass-rate vs outcome, and estimator calibration (Brier/log-loss).
  3. Rank best trades and event types (tables for the reports/dashboard).
  4. Emit *suggestions* — concrete, numbered, with evidence — and (only for
     pre-approved safe nudges) apply threshold changes to a versioned
     weights file, logging every change. Risky changes stay as proposals
     for human/agent review in the Suggestions section.
"""
from __future__ import annotations

import math
import re
import statistics
from collections import defaultdict
from typing import Any

from .gates import fee_estimate
from .models import log_loss


def trade_pnl(decision: str, side: str, price: float, contracts: float,
              outcome_yes: bool | None, fee_rate: float = 0.07) -> dict:
    """PnL for a binary YES/NO purchase. outcome None => unsettled."""
    if outcome_yes is None or decision != "TRADE" or contracts <= 0:
        return {"settled": False, "pnl_dollars": 0.0, "roi": None}
    fees = fee_estimate(price, contracts, fee_rate)
    if side == "yes":
        gross = contracts * (1 - price) if outcome_yes else -contracts * price
    elif side == "no":
        gross = contracts * (1 - price) if not outcome_yes else -contracts * price
    else:
        gross = 0.0
    pnl = gross - fees
    stake = contracts * price
    return {"settled": True, "pnl_dollars": round(pnl, 4),
            "fees_estimate": round(fees, 4),
            "roi": round(pnl / stake, 4) if stake > 0 else None}


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3 or len(xs) != len(ys):
        return None
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return round(num / den, 4) if den else None


_SYN_TOKEN = re.compile(r"(?<![A-Z0-9])SYN(?![A-Z0-9])")


def is_synthetic_record(r: dict) -> bool:
    """Fictional-fixture record (#108): seed tickers/labels or an explicit
    synthetic flag. Such records are counted separately and excluded from
    every performance aggregate (ROI, win rate, calibration, rankings).
    SYN matching is token-based so prefix fixtures ('SYN-T') are caught
    without flagging words containing SYN (mirrors reports.py, shaff3a749)."""
    if r.get("synthetic"):
        return True
    ticker = str(r.get("ticker") or "").upper()
    label = str(r.get("event_label") or "").upper()
    source = str(r.get("source") or "").lower()
    return bool(_SYN_TOKEN.search(ticker) or _SYN_TOKEN.search(label)
                or "seed" in source or "synthetic" in source)


def merge_outcomes(picks: dict, evaluations: dict, settlements: dict) -> list[dict]:
    """Merge ledger payloads (keyed by pick_id) into ``analyse_trades`` records.

    This is the loader the ``analyse_trades`` docstring references: without it
    the ledger ROI numbers could not be reproduced from ``data/LEDGER.jsonl``
    by any committed code path. PnL is always RECOMPUTED here via
    :func:`trade_pnl` from (decision, side, price, contracts, outcome) — the
    stored PnL is carried along as ``pnl_stored`` purely so callers can audit
    recomputed-vs-stored. Evaluation payloads win over pick payloads on
    shared keys (they carry gates/EV/disagreement); unsettled picks get
    ``pnl={"settled": False, ...}`` and ``outcome_yes=None``.
    """
    records: list[dict] = []
    for pick_id, pick in picks.items():
        ev = evaluations.get(pick_id) or {}
        rec = {**pick, **{k: v for k, v in ev.items() if v is not None}}
        rec.setdefault("pick_id", pick_id)
        st = settlements.get(pick_id)
        if st is not None:
            rec["outcome_yes"] = st.get("outcome_yes")
            stored = (st.get("pnl") or {}).get("pnl_dollars")
            rec["pnl_stored"] = stored
            rec["settled_at"] = st.get("settled_at") or rec.get("ts")
            try:
                price = float(rec.get("price_dollars") or 0)
                contracts = float(rec.get("contracts") or 0)
            except (TypeError, ValueError):
                price, contracts = 0.0, 0.0
            rec["pnl"] = trade_pnl(rec.get("decision"), rec.get("side"), price,
                                  contracts, st.get("outcome_yes"))
        else:
            rec["outcome_yes"] = None
            rec["pnl_stored"] = None
            rec["settled_at"] = None
            rec["pnl"] = {"settled": False, "pnl_dollars": 0.0, "roi": None}
        records.append(rec)
    return records


def records_from_ledger(ledger_path) -> list[dict]:
    """Parse a hash-chained ledger JSONL into merged records (see above).

    Only ``PICK_PUBLISHED`` / ``EVALUATION`` / ``PICK_SETTLED`` entries are
    used, keyed by ``pick_id``; file order of first publication is preserved
    so the output is deterministic for a given ledger file.
    """
    import json as _json
    from pathlib import Path as _Path

    picks: dict[str, dict] = {}
    evaluations: dict[str, dict] = {}
    settlements: dict[str, dict] = {}
    with _Path(ledger_path).open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                entry = _json.loads(line)
            except _json.JSONDecodeError:
                continue
            payload = entry.get("payload") or {}
            pick_id = payload.get("pick_id")
            if not pick_id:
                continue
            if entry.get("type") == "PICK_PUBLISHED":
                picks.setdefault(pick_id, payload)
            elif entry.get("type") == "EVALUATION":
                evaluations[pick_id] = payload
            elif entry.get("type") == "PICK_SETTLED":
                settlements[pick_id] = payload
    return merge_outcomes(picks, evaluations, settlements)


def analyse_trades(records: list[dict]) -> dict:
    """records: merged evaluation+settlement dicts (see pipeline.merge_outcomes).

    Synthetic fixture records (#108) are split out FIRST: all aggregates
    below (ROI by strategy/event, calibration, rankings, suggestions)
    are computed on real records only; fixtures appear solely in the
    ``synthetic_excluded`` summary."""
    synthetic = [r for r in records if is_synthetic_record(r)]
    records = [r for r in records if not is_synthetic_record(r)]
    settled = [r for r in records if r.get("pnl", {}).get("settled")]
    by_strategy: dict[str, dict] = {}
    by_event: dict[str, dict] = {}

    def bucket(store, key, r):
        b = store.setdefault(key, {"n": 0, "settled": 0, "wins": 0, "pnl": 0.0,
                                   "stake": 0.0, "ev_sum": 0.0})
        b["n"] += 1
        if r.get("pnl", {}).get("settled"):
            b["settled"] += 1
            b["pnl"] += r["pnl"]["pnl_dollars"]
            b["stake"] += (r.get("contracts") or 0) * (r.get("price_dollars") or 0)
            if r["pnl"]["pnl_dollars"] > 0:
                b["wins"] += 1
        b["ev_sum"] += r.get("ev_per_contract") or 0.0

    for r in records:
        bucket(by_strategy, r.get("strategy_id", "?"), r)
        bucket(by_event, r.get("event_family", "?"), r)

    def finalise(store):
        out = {}
        for k, b in store.items():
            out[k] = {**b,
                      "roi": round(b["pnl"] / b["stake"], 4) if b["stake"] > 0 else None,
                      "win_rate": round(b["wins"] / b["settled"], 4) if b["settled"] else None,
                      "mean_ev": round(b["ev_sum"] / max(b["n"], 1), 4)}
            del out[k]["ev_sum"]
        return out

    # Gate analysis: does passing more gates actually predict wins?
    gate_rows = []
    for r in settled:
        gate_rows.append({"pass_fraction": r.get("gate_pass_fraction") or 0.0,
                          "won": 1 if r["pnl"]["pnl_dollars"] > 0 else 0})
    corr_gate = pearson([g["pass_fraction"] for g in gate_rows],
                        [g["won"] for g in gate_rows])

    # Calibration: predicted prob vs realised frequency (settled TRADE rows)
    calib = {"n": 0}
    probs, outs = [], []
    for r in settled:
        if r.get("model_prob") is not None and r.get("outcome_yes") is not None:
            # model_prob is the *side* probability; convert back to P(home/YES)
            # before pairing with outcome_yes (NO-side rows would invert otherwise).
            p_home = r["model_prob"] if r.get("side") == "yes" else 1 - r["model_prob"]
            probs.append(p_home); outs.append(1 if r["outcome_yes"] else 0)
    if probs:
        calib = {"n": len(probs), "log_loss": round(log_loss(probs, outs), 4),
                 "mean_predicted": round(statistics.mean(probs), 4),
                 "mean_outcome": round(statistics.mean(outs), 4),
                 "mean_error": round(statistics.mean(probs) - statistics.mean(outs), 4)}

    # Edge calibration: realised edge per contract vs predicted EV
    edge_corr = pearson([r.get("ev_per_contract") or 0.0 for r in settled],
                        [r["pnl"]["pnl_dollars"] / max(r.get("contracts") or 1, 1) for r in settled])

    ranked_trades = sorted(
        settled, key=lambda r: (r["pnl"]["roi"] if r["pnl"]["roi"] is not None else -9), reverse=True)
    rank_event = sorted(finalise(by_event).items(),
                        key=lambda kv: (kv[1]["roi"] is None, -(kv[1]["roi"] or 0)))
    rank_strategy = sorted(finalise(by_strategy).items(),
                           key=lambda kv: (kv[1]["roi"] is None, -(kv[1]["roi"] or 0)))

    return {
        "synthetic_excluded": {
            "n": len(synthetic),
            "settled": sum(1 for r in synthetic if r.get("pnl", {}).get("settled")),
            "pnl_dollars": round(sum(r["pnl"]["pnl_dollars"] for r in synthetic
                                     if r.get("pnl", {}).get("settled")), 4),
        },
        "total_evaluations": len(records),
        "trades_placed": sum(1 for r in records if r.get("decision") == "TRADE"),
        "rejections": sum(1 for r in records if r.get("decision") == "NO_TRADE"),
        "settled": len(settled),
        "by_strategy": finalise(by_strategy),
        "by_event_type": finalise(by_event),
        "ranked_trades_best_first": [
            {"event_label": r.get("event_label"), "strategy_id": r.get("strategy_id"),
             "event_family": r.get("event_family"), "side": r.get("side"),
             "price_dollars": r.get("price_dollars"), "contracts": r.get("contracts"),
             "pnl_dollars": r["pnl"]["pnl_dollars"], "roi": r["pnl"]["roi"],
             "model_prob": r.get("model_prob"), "outcome_yes": r.get("outcome_yes")}
            for r in ranked_trades],
        "event_type_ranking": [{"event_family": k, **v} for k, v in rank_event],
        "strategy_ranking": [{"strategy_id": k, **v} for k, v in rank_strategy],
        "gate_pass_vs_win_correlation": corr_gate,
        "gate_analysis_note": (
            "Positive correlation = higher gate pass-fraction actually predicts wins; "
            "near-zero/negative = gates are not discriminating and must be redesigned."),
        "calibration": calib,
        "ev_vs_realised_correlation": edge_corr,
    }


def generate_suggestions(analysis: dict, records: list[dict]) -> list[dict]:
    """Numbered, evidence-backed improvement suggestions (self-improving loop)."""
    sug: list[dict] = []

    def add(title, evidence, action, auto_safe=False):
        sug.append({"id": f"SUG-{len(sug)+1:03d}", "title": title,
                    "evidence": evidence, "proposed_action": action,
                    "auto_applied": False, "auto_safe_candidate": auto_safe,
                    "status": "PROPOSED"})

    for s in analysis.get("strategy_ranking", []):
        if s["settled"] >= 10 and (s["roi"] is not None and s["roi"] < 0):
            add(f"Demote/pause {s['strategy_id']}",
                f"{s['settled']} settled trades, ROI {s['roi']:.1%}, PnL ${s['pnl']:.2f}.",
                "Halve units for this strategy or pause until a revised pre-registration "
                "passes backtest gates on out-of-sample data.")
        elif s["settled"] >= 10 and (s["roi"] is not None and s["roi"] > 0.05):
            add(f"Scale up {s['strategy_id']} within risk caps",
                f"{s['settled']} settled trades, ROI {s['roi']:.1%}.",
                "Prefer this strategy when multiple opportunities compete for daily risk budget.")

    corr = analysis.get("gate_pass_vs_win_correlation")
    if corr is not None and corr < 0.1 and analysis.get("ticket", 0) == 0 and len(records) >= 20:
        add("Redesign validation gates — pass fraction is not predicting wins",
            f"Pearson(gate_pass_fraction, won) = {corr} over settled trades.",
            "Audit which gates fail on losers vs winners; consider replacing non-discriminating "
            "gates and re-freezing strategy pre-registrations.")

    calib = analysis.get("calibration", {})
    if calib.get("n", 0) >= 20 and abs(calib.get("mean_error", 0)) > 0.05:
        add("Recalibrate model probabilities",
            f"Mean predicted {calib['mean_predicted']} vs mean outcome {calib['mean_outcome']} "
            f"(error {calib['mean_error']:+.3f}, log-loss {calib.get('log_loss')}).",
            "Apply isotonic/Platt recalibration fitted out-of-sample; re-measure log-loss "
            "before any threshold change is trusted.")

    evc = analysis.get("ev_vs_realised_correlation")
    if evc is not None and evc < 0 and analysis["settled"] >= 15:
        add("EV estimates are anti-predictive — raise the edge bar",
            f"Pearson(predicted EV, realised PnL/contract) = {evc}.",
            "Increase min edge 3c -> 5c for this strategy family and require G03+G04 both PASS "
            "(auto_safe_candidate: threshold nudge within documented bounds).", auto_safe=True)

    disagree_rows = [r for r in records if r.get("estimator_disagreement") is not None]
    if len(disagree_rows) >= 15:
        hi = [r for r in disagree_rows if (r["estimator_disagreement"] or 0) > 0.15]
        settled_hi = [r for r in hi if r.get("pnl", {}).get("settled")]
        if settled_hi:
            winrate_hi = sum(1 for r in settled_hi if r["pnl"]["pnl_dollars"] > 0) / len(settled_hi)
            add("Tighten estimator-agreement gate if disagreement predicts losses",
                f"{len(settled_hi)} settled trades with disagreement>0.15, win rate {winrate_hi:.0%}.",
                "If win rate trails overall by >10pts, cut max disagreement 0.15 -> 0.10 "
                "(auto_safe_candidate: bounded threshold nudge).", auto_safe=True)

    if not sug:
        add("Collect more settled trades before structural changes",
            f"Only {analysis.get('settled', 0)} settled trades so far; evidence base is thin.",
            "Keep placing gate-passing demo trades, settle from verified finals, and re-run "
            "this analysis daily. No threshold changes until n>=30 settled per strategy.")
    if analysis.get("settled", 0) < 30:
        add("Insufficient sample — prioritise data collection over tuning",
            f"settled={analysis.get('settled')}. ROI rankings are noise-dominated at this n.",
            "Run live tracking + demo trading to accumulate settled samples; treat all "
            "rankings as provisional (labelled as such in reports).")
    return sug


# Standing open questions (seed list; reports append data-driven ones).
STANDING_QUESTIONS = [
    "Does P_A - P_B disagreement predict losses out-of-sample, and what threshold maximises ROI?",
    "Is the pinned home-court (from measured home-win rate) calibrated per league/season, or does it drift?",
    "Do luck z-scores beyond |2| mean-revert next game (fade) or persist (strength)?",
    "What rho structure actually governs same-game prop parlays (player-player, player-game)?",
    "Do Kalshi weather prices react to forecast *revisions* within one tick cycle, or with a lag?",
    "Do >=$0.10 jumps with verified news persist while news-less jumps revert (price-time study)?",
    "How much does the market-anchored prior improve log-loss vs the raw model per sport?",
    "Does injury-minute redistribution in simulation match realised rotation changes (old vs new report diffs)?",
    "Are closing-line moves informative (do late moves predict the model being wrong)?",
    "What minimum settled-sample size per strategy makes ROI rankings statistically meaningful (power analysis)?",
    "Does the 75% gate threshold beat 100% (all gates) and 50% on out-of-sample ROI?",
    "How do Kalshi fees + spread at execution hour change realised EV vs quoted mid?",
]


def data_driven_questions(analysis: dict) -> list[str]:
    qs: list[str] = []
    if analysis.get("gate_pass_vs_win_correlation") is not None:
        qs.append(f"Gate pass-fraction correlates {analysis['gate_pass_vs_win_correlation']} with winning — "
                  "which individual gates drive that, and which are noise?")
    calib = analysis.get("calibration", {})
    if calib.get("n"):
        qs.append(f"Calibration error is {calib.get('mean_error')} (n={calib.get('n')}) — "
                  "is the bias sport-specific or a global overconfidence pattern?")
    for s in analysis.get("strategy_ranking", [])[:3]:
        qs.append(f"{s['strategy_id']} ROI={s['roi']} on {s['settled']} settled — "
                  "what sample size is needed before this is distinguishable from luck?")
    return qs
