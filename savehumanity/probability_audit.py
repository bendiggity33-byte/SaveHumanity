"""Probability-independence audit (2026-12-30, arena/5a241b77) — Priority 1.

The defect this module exists to police: ``signals.model_prob`` historically
stored the MARKET-ANCHORED BLEND (estimators A+B averaged, then blended
50/50-ish with the market by inverse log-loss) while every calibration
consumer scored it as an independent model prediction — partly comparing
the market to itself. The emitter paths now persist the pre-blend estimate
separately (``signals.independent_prob`` / ``blended_prob`` / ``prob_kind``,
schema v2), and this audit scores EVERY probability source against the
SAME resolved outcomes at the SAME signal timestamps:

  estimator A / B / C  (simulations table, as-of join: latest sim at or
                       before the signal timestamp for that game)
  independent_model    (signals.independent_prob when present; else the
                       A+B mean from the as-of simulation)
  blended_final        (signals.blended_prob, else as-of sim final_home_win,
                       else legacy model_prob — labelled CONTAMINATED)
  market               (signals.market_prob recorded at emission time)

Metrics per source: n, unique events, Brier, log-loss, ECE, accuracy,
mean predicted vs realised — plus a PAIRED Brier difference vs the market
with an event-cluster bootstrap CI (stats_cluster), so "beats the market"
claims carry the correct effective sample size. Leakage guards: signals
whose resolution evidence predates the signal are excluded and counted;
simulations stamped after the signal never enter estimator scoring.

Read-only on the DB (mode=ro via db.connect_readonly). On a pre-v2
snapshot the independent column is absent: independent_model then comes
from the simulations A+B mean where available, and blended_final falls
back to legacy model_prob with an explicit contamination label — the
audit never invents a separation the stored data does not contain.

CLI:
  python3 -m savehumanity.probability_audit --db data/savehumanity.db \
      --out-md reports/PROBABILITY_AUDIT.md --out-json data/probability_audit_latest.json
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
from datetime import datetime, timezone
from pathlib import Path

from .db import connect_readonly, table_columns
from .simulation import calibration_report
from .stats_cluster import cluster_bootstrap_ci, cluster_key, summarize_clustered

EPS = 1e-6


def _epoch(v) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _clip(p):
    if p is None:
        return None
    p = float(p)
    if not math.isfinite(p):
        return None
    return min(max(p, EPS), 1.0 - EPS)


def _yes_is_home(row: dict) -> bool:
    """Is this market's YES side the HOME team? side_team (team-name or
    'home'/'away' encodings) wins; then the sim notes' moneyline_yes_team;
    then the documented seed/pipeline convention YES == home."""
    st = row.get("side_team")
    home = row.get("home_team")
    if st and home:
        if str(st).lower() in ("home", "h"):
            return True
        if str(st).lower() in ("away", "a"):
            return False
        return str(st) == str(home)
    notes_team = row.get("_sim_moneyline_yes_team")
    if notes_team and home:
        return str(notes_team) == str(home)
    return True


def _to_yes(p_home: float | None, yes_is_home: bool):
    if p_home is None:
        return None
    return _clip(p_home if yes_is_home else 1.0 - float(p_home))


def load_rows(conn) -> dict:
    """Resolved-signal evaluation rows with every probability source on the
    YES scale, plus leakage counters. Pure read."""
    has_v2 = "independent_prob" in table_columns(conn, "signals")
    extra = ", independent_prob, blended_prob, prob_kind" if has_v2 else ""
    sigs = conn.execute(
        "SELECT id, ts, game_id, ticker, strategy_id, side, model_prob,"
        " market_prob, price_usd, ev_per_contract, units, decision" + extra +
        " FROM signals ORDER BY id").fetchall()
    res = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker, result, settlement_ts, close_time FROM market_resolutions "
        "WHERE result IN ('yes','no')")}
    markets = {r["ticker"]: dict(r) for r in conn.execute(
        "SELECT ticker, event_ticker, category, side_team, close_time FROM markets")}
    games = {r["game_id"]: dict(r) for r in conn.execute(
        "SELECT game_id, league, home_team, away_team, date FROM games")}
    sims_by_game: dict[str, list[dict]] = {}
    for r in conn.execute(
            "SELECT game_id, ts, estimator_a_home_win, estimator_b_home_win,"
            " estimator_c_home_win, blended_home_win, market_home_win,"
            " final_home_win, disagreement, notes FROM simulations ORDER BY ts"):
        d = dict(r)
        try:
            notes = json.loads(d.pop("notes") or "{}")
        except Exception:
            notes = {}
        d["_moneyline_yes_team"] = notes.get("moneyline_yes_team")
        sims_by_game.setdefault(d["game_id"], []).append(d)
    sim_ts = {g: [s["ts"] or 0.0 for s in rows] for g, rows in sims_by_game.items()}

    rows: list[dict] = []
    counters = {"signals_total": len(sigs), "no_resolution": 0,
                "lookahead_excluded": 0, "sim_asof_missing": 0,
                "sim_after_signal_only": 0, "unparseable_evidence_ts_kept": 0}
    for s in sigs:
        s = dict(s)
        r = res.get(s["ticker"])
        if r is None:
            counters["no_resolution"] += 1
            continue
        y = 1 if str(r["result"]).lower() == "yes" else 0
        ev_ts = _epoch(r.get("settlement_ts")) or _epoch(r.get("close_time"))
        sig_ts = float(s["ts"] or 0.0)
        if ev_ts is not None and ev_ts <= sig_ts:
            counters["lookahead_excluded"] += 1
            continue
        if ev_ts is None:
            counters["unparseable_evidence_ts_kept"] += 1
        mkt = markets.get(s["ticker"], {})
        game = games.get(s.get("game_id"), {})
        side = str(s.get("side") or "yes").lower()
        flip = (side == "no")  # side-probs -> YES-scale probs

        def side_to_yes(p):
            if p is None:
                return None
            return _clip((1.0 - float(p)) if flip else float(p))

        # As-of simulation (latest at/before the signal).
        sim = None
        cand = sims_by_game.get(s.get("game_id") or "", [])
        idx = bisect.bisect_right(sim_ts.get(s.get("game_id") or "", []), sig_ts)
        if idx > 0 and cand:
            sim = cand[idx - 1]
        elif cand:
            counters["sim_after_signal_only"] += 1
        else:
            counters["sim_asof_missing"] += 1

        probe = {"side_team": mkt.get("side_team"), "home_team": game.get("home_team"),
                 "_sim_moneyline_yes_team": sim.get("_moneyline_yes_team") if sim else None}
        yes_home = _yes_is_home(probe)

        indep = side_to_yes(s.get("independent_prob")) if has_v2 else None
        blended = side_to_yes(s.get("blended_prob")) if has_v2 else None
        legacy = side_to_yes(s.get("model_prob"))
        sim_final = _to_yes(sim["final_home_win"], yes_home) if sim else None
        sim_blended_home = sim["blended_home_win"] if sim else None
        est_a = _to_yes(sim["estimator_a_home_win"], yes_home) if sim else None
        est_b = _to_yes(sim["estimator_b_home_win"], yes_home) if sim else None
        est_c = _to_yes(sim["estimator_c_home_win"], yes_home) if sim else None
        ab_mean = None
        if est_a is not None and est_b is not None:
            ab_mean = _clip(0.5 * (est_a + est_b))
        if indep is None:
            indep = ab_mean
            indep_source = "simulations_AB_mean_asof" if ab_mean is not None else None
        else:
            indep_source = "signals.independent_prob"
        if blended is None:
            blended = sim_final
            blended_source = "simulations.final_home_win_asof" if sim_final is not None else None
            if blended is None:
                blended = legacy
                blended_source = "legacy_model_prob_CONTAMINATED" if legacy is not None else None
        else:
            blended_source = "signals.blended_prob"

        cat = mkt.get("category") or game.get("league") or "UNKNOWN"
        rows.append({
            "signal_id": s["id"], "ts": sig_ts, "ticker": s["ticker"],
            "strategy_id": s.get("strategy_id"), "category": cat,
            "league": game.get("league"),
            "event_ticker": mkt.get("event_ticker"),
            "game_id": s.get("game_id"), "cluster": cluster_key(
                {"event_ticker": mkt.get("event_ticker"),
                 "game_id": s.get("game_id"), "ticker": s["ticker"]}),
            "y_yes": y, "side": side,
            "market_prob": _clip(side_to_yes(s.get("market_prob"))),
            "price_usd": s.get("price_usd"),
            "estimator_a": est_a, "estimator_b": est_b, "estimator_c": est_c,
            "independent_model": indep, "independent_source": indep_source,
            "blended_final": blended, "blended_source": blended_source,
            "legacy_model_prob": legacy,
            "_sim_blended_home": sim_blended_home,
        })
    return {"rows": rows, "counters": counters, "has_v2_columns": has_v2}


SOURCES = ("estimator_a", "estimator_b", "estimator_c",
           "independent_model", "blended_final", "market_prob")


def score_source(rows: list[dict], source: str) -> dict:
    pairs = [(r[source], r["y_yes"]) for r in rows if r.get(source) is not None]
    if not pairs:
        return {"source": source, "n": 0, "n_events": 0, "brier": None,
                "logloss": None, "ece": None, "accuracy": None,
                "mean_pred": None, "realized": None}
    rep = calibration_report(pairs, bins=10)
    sub = [r for r in rows if r.get(source) is not None]
    acc = sum(1 for p, y in pairs if (p >= 0.5) == bool(y)) / len(pairs)
    return {"source": source, "n": rep["n"],
            "n_events": len({r["cluster"] for r in sub}),
            "brier": rep["brier"], "logloss": rep["logloss"], "ece": rep["ece"],
            "accuracy": round(acc, 4),
            "mean_pred": round(sum(p for p, _y in pairs) / len(pairs), 4),
            "realized": round(sum(y for _p, y in pairs) / len(pairs), 4),
            "bins": rep["bins"]}


def paired_vs_market(rows: list[dict], source: str, *, n_boot: int = 2000) -> dict:
    """Paired per-signal Brier difference (source - market) with an
    event-cluster bootstrap CI. Negative = source beat the market."""
    sub = [r for r in rows if r.get(source) is not None and r.get("market_prob") is not None]
    if not sub or source == "market_prob":
        return {"source": source, "n": len(sub), "n_events": 0,
                "mean_brier_diff": None, "ci_low": None, "ci_high": None,
                "beats_market_ci_excludes_zero": None}
    diffs = {id(r): (r[source] - r["y_yes"]) ** 2 - (r["market_prob"] - r["y_yes"]) ** 2
             for r in sub}
    boot = cluster_bootstrap_ci(sub, lambda r: diffs[id(r)], n_boot=n_boot,
                                key_fn=lambda r: r["cluster"])
    lo, hi = boot["ci_low"], boot["ci_high"]
    return {"source": source, "n": boot["n"], "n_events": boot["n_clusters"],
            "mean_brier_diff": boot["estimate"], "ci_low": lo, "ci_high": hi,
            "beats_market_ci_excludes_zero": bool(hi is not None and hi < 0)}


def build(db_path) -> dict:
    conn = connect_readonly(db_path)
    try:
        loaded = load_rows(conn)
    finally:
        conn.close()
    rows = loaded["rows"]
    scores = {src: score_source(rows, src) for src in SOURCES}
    paired = {src: paired_vs_market(rows, src) for src in SOURCES if src != "market_prob"}
    indep_summary = summarize_clustered(
        [r for r in rows if r.get("independent_model") is not None],
        lambda r: (r["independent_model"] - r["y_yes"]) ** 2)
    return {
        "generated_from": str(db_path),
        "has_v2_columns": loaded["has_v2_columns"],
        "counters": loaded["counters"],
        "n_resolved_signals": len(rows),
        "n_unique_events": len({r["cluster"] for r in rows}),
        "scores": scores, "paired_vs_market": paired,
        "independent_brier_cluster_summary": indep_summary,
        "by_category": _by_category(rows),
        "rows": rows,
    }


def _by_category(rows: list[dict]) -> list[dict]:
    out = []
    cats = sorted({r["category"] for r in rows})
    for cat in cats:
        sub = [r for r in rows if r["category"] == cat]
        out.append({"category": cat, "n": len(sub),
                    "n_events": len({r["cluster"] for r in sub}),
                    "independent": score_source(sub, "independent_model"),
                    "market": score_source(sub, "market_prob")})
    return out


def render_markdown(payload: dict) -> str:
    c = payload["counters"]
    L = ["# Probability independence audit", "",
         "> Generated by `python3 -m savehumanity.probability_audit` from the "
         "canonical DB (read-only). Every probability source is scored against "
         "the SAME resolved outcomes at the SAME signal timestamps. "
         "`model_prob` on legacy moneyline/slate rows is the market-anchored "
         "blend — it is labelled CONTAMINATED wherever used and must never be "
         "presented as an independent prediction.", "",
         f"- Resolved signals scored: **{payload['n_resolved_signals']}** across "
         f"**{payload['n_unique_events']} unique events** (clusters).",
         f"- Signals total in DB: {c['signals_total']}; no resolution: "
         f"{c['no_resolution']}; lookahead-excluded (evidence predates signal): "
         f"{c['lookahead_excluded']}; unparseable evidence ts kept: "
         f"{c['unparseable_evidence_ts_kept']}.",
         f"- As-of simulation join: missing {c['sim_asof_missing']}; "
         f"only-after-signal sims excluded {c['sim_after_signal_only']}.",
         f"- Schema v2 independence columns present: **{payload['has_v2_columns']}**"
         + ("" if payload["has_v2_columns"] else
            " — independent/blended split applies to signals emitted after "
            "the v2 migration; legacy rows fall back as labelled below."), "",
         "## Model vs market on identical outcomes", "",
         "| source | n | events | Brier | log-loss | ECE | accuracy | mean pred | realized |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for src in SOURCES:
        s = payload["scores"][src]
        def f(v):
            return "—" if v is None else str(v)
        L.append(f"| {src} | {s['n']} | {s['n_events']} | {f(s['brier'])} | "
                 f"{f(s['logloss'])} | {f(s['ece'])} | {f(s['accuracy'])} | "
                 f"{f(s['mean_pred'])} | {f(s['realized'])} |")
    L += ["", "## Paired Brier difference vs market (event-cluster bootstrap)", "",
          "Negative mean = source beat the market on identical signals. "
          "`CI excludes 0` requires the whole cluster-bootstrap interval "
          "below zero — per-signal intervals would overstate precision "
          "because signals on one event share an outcome.", "",
          "| source | n | events | mean ΔBrier | 95% CI | beats market (CI<0) |",
          "|---|---:|---:|---:|---|---:|"]
    for src, p in payload["paired_vs_market"].items():
        def f(v):
            return "—" if v is None else str(v)
        ci = f"[{f(p['ci_low'])}, {f(p['ci_high'])}]"
        L.append(f"| {src} | {p['n']} | {p['n_events']} | {f(p['mean_brier_diff'])} "
                 f"| {ci} | {f(p['beats_market_ci_excludes_zero'])} |")
    s = payload["independent_brier_cluster_summary"]
    L += ["", "## Clustering honesty check (independent-model Brier)", "",
          f"- signals n={s['n']}, clusters (events)={s['n_clusters']}, "
          f"ICC={s.get('icc')}, design effect={s.get('design_effect')}, "
          f"effective n={s.get('effective_n')} (vs naive n={s['n']}).",
          f"- naive SE={s.get('naive_se')} vs cluster-robust SE={s.get('cluster_se')}.",
          "", "## By category", "",
          "| category | n | events | indep Brier | market Brier | indep log-loss | market log-loss |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for row in payload["by_category"]:
        def f(v):
            return "—" if v is None else str(v)
        L.append(f"| {row['category']} | {row['n']} | {row['n_events']} | "
                 f"{f(row['independent']['brier'])} | {f(row['market']['brier'])} | "
                 f"{f(row['independent']['logloss'])} | {f(row['market']['logloss'])} |")
    L += ["", "## Reading this honestly", "",
          "- If `independent_model` does not beat `market_prob` out of sample "
          "under the clustered CI, there is NO demonstrated edge — regardless "
          "of what the blended final or any counterfactual ROI says.",
          "- `blended_final` beating the market is expected by construction "
          "(it contains the market); it is never evidence of model edge.",
          "- Estimator C shares PF/PA inputs with A; A-vs-C agreement is "
          "weaker evidence than B-vs-either (see estimators.py).", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Probability independence audit (read-only)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-md", default=None)
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args(argv)
    payload = build(args.db)
    md = render_markdown(payload)
    if args.out_md:
        p = Path(args.out_md)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(md + "\n", encoding="utf-8")
    if args.out_json:
        p = Path(args.out_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        serial = {k: v for k, v in payload.items() if k != "rows"}
        p.write_text(json.dumps(serial, indent=2, sort_keys=True, default=str) + "\n",
                     encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
