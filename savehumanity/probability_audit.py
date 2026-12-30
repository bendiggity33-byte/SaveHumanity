"""Probability-independence audit (session arena/e1d5d193, Priority 1).

Question answered: *does the INDEPENDENT model, scored on identical markets
and identical resolved outcomes, beat the market?*

Three things are kept strictly apart:

* ``raw_model``   – the model's own YES-side probability, before any market
  information was blended in. Source of truth: ``signals.raw_model_prob``
  (written since this session), or reconstructed from the ``estA=… estB=…``
  audit text for older rows (labelled ``reconstructed``, never silently mixed).
* ``market``      – the market-implied YES probability recorded on the same
  signal row (``signals.market_prob``), i.e. the same timestamp as the model.
* ``blended``     – ``signals.model_prob`` (market-anchored). It is reported
  only to *quantify contamination*; it is never called a model prediction.

Leakage rules enforced here (each one is counted in the output):

* L1 a signal created at or after the market's settlement timestamp is
  post-event information → excluded.
* L2 a signal whose market has no recorded resolution is pending, not scored.
* L3 synthetic ``-SEED-`` tickers/games never enter real statistics.
* L4 game-level rows whose simulation timestamp is at or after the first
  observation of the final score are post-result → excluded.
* L5 duplicate rows for one market are collapsed to the FIRST recorded signal.

Read-only: the database is opened ``mode=ro``.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from .event_stats import (BOOTSTRAP_SEED, calibration_bins, count_unique,
                          expected_calibration_error, first_per_market, score_paired)

_EST_RE = re.compile(r"estA=([0-9.]+) estB=([0-9.]+)")
DEFAULT_DB = Path("data/savehumanity.db")
OUT_JSON = Path("data/audit/probability_independence_latest.json")
OUT_MD = Path("reports/PROBABILITY_INDEPENDENCE_AUDIT.md")


def is_synthetic_ticker(ticker: str | None) -> bool:
    return bool(ticker) and "-SEED-" in str(ticker).upper()


def is_synthetic_game(game_id: str | None) -> bool:
    return bool(game_id) and str(game_id).upper().startswith("SEED-")


def independent_model_prob(row: dict) -> tuple[float | None, str]:
    """Return ``(raw YES-side model probability, basis)``.

    basis ∈ {``stored``, ``reconstructed``, ``blended_only``}.
    ``reconstructed`` is (estA+estB)/2 from the 3-dp audit text, so its error is
    at most 0.0005 relative to the value the pipeline computed.
    """
    if row.get("raw_model_prob") is not None:
        return float(row["raw_model_prob"]), "stored"
    m = _EST_RE.search(row.get("decision_reason") or "")
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2.0, "reconstructed"
    return None, "blended_only"


def _load_signal_rows(conn: sqlite3.Connection, finals_db_path=None) -> list[dict]:
    """Signals annotated with the SAME outcome the ROI pipeline uses.

    Outcome resolution is delegated to the frozen multi-source resolver in
    ``settlement_replay`` (S1 Kalshi resolution > S3 main-DB final > S2 ESPN
    finals), which already enforces the lookahead rule. Using it keeps the
    audit's sample identical to ``signal_roi``'s, so the two cannot disagree
    about which signals settled.
    """
    from pathlib import Path as _P
    from .settlement_replay__sh5b82e809 import build_settlement_index, resolve_signal
    conn.row_factory = sqlite3.Row  # the resolver indexes rows by column name
    fdb = _P(finals_db_path) if finals_db_path else None
    use_finals = bool(fdb and fdb.exists())
    ctx = build_settlement_index(conn, fdb if use_finals else None, want_finals=use_finals)
    sources = ("resolutions", "finals") if use_finals else ("resolutions",)
    ev = {r["ticker"]: r["event_ticker"] for r in conn.execute("SELECT ticker, event_ticker FROM markets")}
    out = []
    for s in conn.execute("SELECT * FROM signals ORDER BY id"):
        d = dict(s)
        d["event_ticker"] = ev.get(d["ticker"])
        status, detail = resolve_signal(d, ctx, sources=sources, seed_exclude=True)
        d["resolve_status"] = status
        d["resolution_source"] = detail.get("source")
        if status == "settled":
            win = bool(detail.get("win"))
            side = str(d.get("side") or "yes").strip().lower()
            # resolve_signal reports win for the HELD side; convert to YES side.
            d["y_yes"] = (1 if win else 0) if side == "yes" else (0 if win else 1)
        else:
            d["y_yes"] = None
        out.append(d)
    return out


def _to_epoch(v) -> float | None:
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        from datetime import datetime
        try:
            return datetime.fromisoformat(str(v).replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None


def audit_signals(conn: sqlite3.Connection, resamples: int = 2000,
                  seed: int = BOOTSTRAP_SEED, finals_db_path=None) -> dict:
    """Market-level audit over stored signals (one observation per market)."""
    rows = _load_signal_rows(conn, finals_db_path)
    excl = {"synthetic_fixture": 0, "pending_unresolved": 0, "lookahead_excluded": 0,
            "no_market_probability": 0, "blended_only_no_raw_model": 0,
            "other_unscored": 0}
    eligible = []
    basis_counts = {"stored": 0, "reconstructed": 0, "blended_only": 0}
    for r in rows:
        if is_synthetic_ticker(r["ticker"]) or is_synthetic_game(r.get("game_id")) \
                or r["resolve_status"] == "seed_excluded":
            excl["synthetic_fixture"] += 1
            continue
        if r["resolve_status"] == "lookahead":
            excl["lookahead_excluded"] += 1
            continue
        if r["y_yes"] is None:
            key_ = "pending_unresolved" if str(r["resolve_status"]).startswith(("unresolved", "no_")) \
                else "other_unscored"
            excl[key_] += 1
            continue
        if r.get("market_prob") is None:
            excl["no_market_probability"] += 1
            continue
        raw, basis = independent_model_prob(r)
        basis_counts[basis] += 1
        if raw is None:
            excl["blended_only_no_raw_model"] += 1
            continue
        eligible.append({
            "id": r["id"], "ticker": r["ticker"], "ts": r["ts"],
            "event_ticker": r.get("event_ticker"), "strategy_id": r["strategy_id"],
            "raw": raw, "blended": r["model_prob"], "market": float(r["market_prob"]),
            "basis": basis, "y": int(r["y_yes"]),
            "resolution_source": r.get("resolution_source"),
        })
    # L5: one observation per market, the first recorded signal.
    markets = first_per_market(eligible, order_key="ts", market_key="ticker")
    for m in markets:
        m["ev_key"] = m["event_ticker"] or m["ticker"]
    key = lambda r: r.get("ev_key") or r["ticker"]  # noqa: E731

    raw_vs_mkt = score_paired(markets, "raw", "market", "y", key=key,
                              resamples=resamples, seed=seed)
    blend_vs_mkt = score_paired(markets, "blended", "market", "y", key=key,
                                resamples=resamples, seed=seed)
    raw_vs_blend = score_paired(markets, "raw", "blended", "y", key=key,
                                resamples=resamples, seed=seed)
    # Product view: EVERY settled non-synthetic signal with a stored market-anchored
    # probability (the same 63-signal sample signal_roi uses). This is the strategy's
    # blended output vs market. It is NOT independence evidence; it is reported so the
    # ROI sample and this audit can be reconciled line by line.
    product_pool = []
    for r in rows:
        if r["y_yes"] is None or r.get("market_prob") is None or r.get("model_prob") is None:
            continue
        if is_synthetic_ticker(r["ticker"]) or is_synthetic_game(r.get("game_id")):
            continue
        product_pool.append({"ticker": r["ticker"], "ts": r["ts"], "event_ticker": r.get("event_ticker"),
                             "blended": float(r["model_prob"]), "market": float(r["market_prob"]),
                             "y": int(r["y_yes"])})
    product_pool = first_per_market(product_pool, order_key="ts", market_key="ticker")
    for m in product_pool:
        m["ev_key"] = m["event_ticker"] or m["ticker"]
    product_vs_mkt = score_paired(product_pool, "blended", "market", "y", key=key,
                                  resamples=resamples, seed=seed)
    stored_only = [m for m in markets if m["basis"] == "stored"]
    stored_raw_vs_mkt = score_paired(stored_only, "raw", "market", "y", key=key,
                                     resamples=resamples, seed=seed) if stored_only else None
    return {
        "universe": {"signals_total": len(rows), **count_unique(rows, key=lambda r: r.get("event_ticker") or r["ticker"])},
        "exclusions": excl,
        "raw_basis_counts": basis_counts,
        "scored": count_unique(markets, key=key) | {"unique_markets": len(markets)},
        "model_raw_vs_market": raw_vs_mkt,
        "model_raw_vs_market_stored_only": stored_raw_vs_mkt,
        "blended_vs_market": blend_vs_mkt,
        "product_blended_vs_market_all_settled": product_vs_mkt,
        "raw_vs_blended": raw_vs_blend,
        "calibration_raw_model": calibration_bins(markets, "raw", "y", bins=5),
        "calibration_raw_ece": expected_calibration_error(calibration_bins(markets, "raw", "y", bins=5)),
        "calibration_market": calibration_bins(markets, "market", "y", bins=5),
        "calibration_blended": calibration_bins(markets, "blended", "y", bins=5),
        "rows": markets,
    }


def audit_games(conn: sqlite3.Connection, resamples: int = 2000,
                seed: int = BOOTSTRAP_SEED) -> dict:
    """Game-level audit over the simulations table (real games only).

    For each final real game we use the LAST simulation recorded strictly
    before the final score was first observed (L4). The pre-market estimator
    average ``blended_home_win`` is the independent model; ``market_home_win``
    is the market at the same simulation timestamp.
    """
    conn.row_factory = sqlite3.Row
    games = {r["game_id"]: dict(r) for r in conn.execute(
        "SELECT game_id, status, home_score, away_score, retrieved_at, verified, source FROM games")}
    sims = [dict(r) for r in conn.execute(
        "SELECT id, game_id, ts, blended_home_win, market_home_win, final_home_win, "
        "estimator_a_home_win, estimator_b_home_win FROM simulations ORDER BY ts, id")]
    excl = {"synthetic_game": 0, "not_final": 0, "no_market_probability": 0,
            "post_result_simulation": 0, "no_score": 0}
    best: dict[str, dict] = {}
    for s in sims:
        g = games.get(s["game_id"])
        if is_synthetic_game(s["game_id"]) or (g and str(g.get("source") or "").upper() == "SEED_SYNTHETIC"):
            excl["synthetic_game"] += 1
            continue
        if not g or g["status"] != "final":
            excl["not_final"] += 1
            continue
        if g["home_score"] is None or g["away_score"] is None or g["home_score"] == g["away_score"]:
            excl["no_score"] += 1
            continue
        if s["market_home_win"] is None or s["blended_home_win"] is None:
            excl["no_market_probability"] += 1
            continue
        if g.get("retrieved_at") is not None and float(s["ts"]) >= float(g["retrieved_at"]):
            excl["post_result_simulation"] += 1  # L4
            continue
        best[s["game_id"]] = s  # sims are ordered by ts: the last one wins
    rows = []
    for gid, s in sorted(best.items()):
        g = games[gid]
        rows.append({"ticker": gid, "ev_key": gid, "raw": float(s["blended_home_win"]),
                     "market": float(s["market_home_win"]), "blended": float(s["final_home_win"]),
                     "y": 1 if g["home_score"] > g["away_score"] else 0,
                     "verified": int(g.get("verified") or 0)})
    key = lambda r: r["ev_key"]  # noqa: E731
    return {
        "exclusions": excl,
        "games_scored": len(rows),
        "games_verified_flag": sum(r["verified"] for r in rows),
        "model_raw_vs_market": score_paired(rows, "raw", "market", "y", key=key,
                                            resamples=resamples, seed=seed),
        "blended_vs_market": score_paired(rows, "blended", "market", "y", key=key,
                                          resamples=resamples, seed=seed),
        "calibration_raw_model": calibration_bins(rows, "raw", "y", bins=5),
        "rows": rows,
    }


def leakage_checks(conn: sqlite3.Connection) -> list[dict]:
    """Structural checks that the audit inputs are not post-event information."""
    checks = []
    n_post = conn.execute(
        "SELECT COUNT(*) FROM signals s JOIN market_resolutions r ON r.ticker=s.ticker "
        "WHERE r.settlement_ts IS NOT NULL AND s.ts >= r.settlement_ts").fetchone()[0]
    checks.append({"id": "L1", "check": "signals created at/after market settlement",
                   "violations": int(n_post), "status": "PASS" if n_post == 0 else "FLAG"})
    n_seed_real = conn.execute(
        "SELECT COUNT(*) FROM signals WHERE ticker LIKE '%-SEED-%' AND decision='BET'").fetchone()[0]
    checks.append({"id": "L3", "check": "synthetic fixtures marked BET (must never trade)",
                   "violations": int(n_seed_real), "status": "PASS" if n_seed_real == 0 else "FLAG"})
    n_post_res = conn.execute(
        "SELECT COUNT(*) FROM simulations sim JOIN games g ON g.game_id=sim.game_id "
        "WHERE g.status='final' AND g.retrieved_at IS NOT NULL AND sim.ts >= g.retrieved_at "
        "AND g.game_id NOT LIKE 'SEED-%'").fetchone()[0]
    checks.append({"id": "L4", "check": "real-game simulations recorded after final score observed",
                   "violations": int(n_post_res), "status": "PASS" if n_post_res == 0 else "FLAG",
                   "note": "these rows are excluded from scoring by audit_games()"})
    n_unver = conn.execute(
        "SELECT COUNT(*) FROM games WHERE status='final' AND verified=0 AND game_id NOT LIKE 'SEED-%'"
    ).fetchone()[0]
    checks.append({"id": "V1", "check": "final real games with verified=0 (OOS evaluator requires verified=1)",
                   "violations": int(n_unver), "status": "FLAG" if n_unver else "PASS",
                   "note": "_oos_evaluation() returns n=0 while this is true; audit uses the ESPN final "
                           "score with the leakage rule above and reports the verified flag separately."})
    return checks


def run_audit(conn: sqlite3.Connection, resamples: int = 2000, finals_db_path=None) -> dict:
    sig = audit_signals(conn, resamples=resamples, finals_db_path=finals_db_path)
    games = audit_games(conn, resamples=resamples)
    payload = {
        "method": {
            "unit": "one observation per market (first recorded signal) / per game (last pre-result simulation)",
            "clustering": "bootstrap resamples events (event_ticker / game), never individual rows",
            "bootstrap": {"resamples": resamples, "seed": BOOTSTRAP_SEED},
            "outcome": "YES-side resolution from market_resolutions (signals) / final score (games)",
            "model_definition": "raw = (estA+estB)/2 before market blend; blended = model_prob (market-anchored, not a model prediction)",
        },
        "signals": {k: v for k, v in sig.items() if k != "rows"},
        "games": {k: v for k, v in games.items() if k != "rows"},
        "leakage_checks": leakage_checks(conn),
    }
    return payload


def write_outputs(payload: dict, json_path: Path = OUT_JSON, md_path: Path = OUT_MD) -> None:
    json_path = Path(json_path)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
    md_path = Path(md_path)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(render_markdown(payload))


def _fmt_ci(v, lo_hi):
    if v is None or lo_hi is None or lo_hi[0] is None:
        return "n/a"
    return f"{v:+.4f} [{lo_hi[0]:+.4f}, {lo_hi[1]:+.4f}]"


MIN_EVENTS_FOR_VERDICT = 30


def _verdict_diff(res: dict, label: str) -> str:
    ci = res.get("brier_diff_ci95") or [None, None]
    n_ev = res.get("unique_events") or 0
    if n_ev < MIN_EVENTS_FOR_VERDICT:
        return (f"{label}: NO CONCLUSION — only {n_ev} unique events (< {MIN_EVENTS_FOR_VERDICT}); "
                "the result is reported but cannot establish skill or its absence")
    if ci[0] is None:
        return f"{label}: not testable (fewer than 2 unique events)"
    if ci[1] < 0:
        return f"{label}: model better than market on Brier (CI excludes 0)"
    if ci[0] > 0:
        return f"{label}: market better than model on Brier (CI excludes 0)"
    return f"{label}: no statistically reliable difference (CI includes 0)"


def render_markdown(p: dict) -> str:
    s, g = p["signals"], p["games"]
    L = ["# Probability-independence audit", "",
         "_Generated by `python -m savehumanity.probability_audit`. Read-only over the canonical DB. "
         "Every number is reproducible from the committed DB and this module._", "",
         "## Bottom line", ""]
    raw = s["model_raw_vs_market"]
    blend = s["blended_vs_market"]
    L.append(f"* Scored markets: **{s['scored']['unique_markets']}** unique markets across "
             f"**{s['scored']['unique_events']}** unique events (from {s['universe']['signals']} stored signals).")
    L.append(f"* {_verdict_diff(raw, 'Independent model vs market (signals)')}. "
             f"Brier diff A−B = {_fmt_ci(raw.get('brier_diff_a_minus_b'), raw.get('brier_diff_ci95'))}.")
    L.append(f"* Market-anchored `model_prob` (what the old calibration read) vs market: "
             f"{_verdict_diff(blend, 'Blended vs market')}. This is contamination, not model skill.")
    L.append(f"* Game-level (simulations table, real finals): **{g['games_scored']}** games; "
             f"{_verdict_diff(g['model_raw_vs_market'], 'Independent model vs market (games)')}.")
    L.append("")
    L.append("Evidence tier uses **unique events**, not signals: "
             + ("TESTABLE" if s['scored']['unique_events'] >= 30 else
                f"DIRECTIONAL ONLY ({s['scored']['unique_events']} unique events < 30)") + ".")
    L.append("")
    L.append("## Signals — one observation per market")
    L.append("")
    L.append("| Comparison | n markets | events | Brier A | Brier B | Brier A−B (95% CI) | LogLoss A−B (95% CI) | Acc A | Acc B |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for lab, r in (("raw model (A) vs market (B)", raw),
                   ("blended model_prob (A) vs market (B)", blend),
                   ("raw model (A) vs blended (B)", s["raw_vs_blended"])):
        L.append(f"| {lab} | {r['n_markets']} | {r['unique_events']} | {r['brier_a']} | {r['brier_b']} | "
                 f"{_fmt_ci(r['brier_diff_a_minus_b'], r['brier_diff_ci95'])} | "
                 f"{_fmt_ci(r['logloss_diff_a_minus_b'], r['logloss_diff_ci95'])} | "
                 f"{r['accuracy_a']} | {r['accuracy_b']} |")
    L.append("")
    pv = s["product_blended_vs_market_all_settled"]
    L.append("")
    L.append(f"**Product view (not independence evidence):** all {pv['n_markets']} settled non-synthetic "
             f"markets ({pv['unique_events']} events) scored with the market-anchored `model_prob` vs market: "
             f"Brier A−B {_fmt_ci(pv['brier_diff_a_minus_b'], pv['brier_diff_ci95'])}. "
             "This is how the deployed strategy's output performed; it cannot separate model skill from the market "
             "anchor, which is exactly why the raw columns were added.")
    L.append("")
    L.append(f"Raw-model basis counts: {s['raw_basis_counts']}. `stored` = written by this session's code; "
             "`reconstructed` = (estA+estB)/2 parsed from the audit text (±0.0005).")
    L.append("")
    L.append("Exclusions (counted, not silently dropped): " + ", ".join(f"{k}={v}" for k, v in s["exclusions"].items()))
    L.append("")
    L.append("### Calibration of the raw independent model (YES side)")
    L.append("")
    L.append("| bin | n | mean predicted | observed | gap |")
    L.append("|---|---|---|---|---|")
    for b in s["calibration_raw_model"]:
        L.append(f"| {b['bin']} | {b['n']} | {b['mean_pred']} | {b['observed']} | {b['gap']:+.3f} |")
    L.append(f"\nExpected calibration error (raw model): {s['calibration_raw_ece']}")
    L.append("")
    L.append("## Games — simulations table (real finals only)")
    L.append("")
    gr = g["model_raw_vs_market"]
    L.append(f"* Games scored: {g['games_scored']} (exclusions: {g['exclusions']}). "
             f"Games with `verified=1`: {g['games_verified_flag']}.")
    if g["games_scored"] == 0:
        L.append("* No real final game has a simulation recorded before its result and paired with a "
                 "market probability, so game-level independence cannot be evaluated yet.")
    else:
        L.append(f"* Brier raw {gr['brier_a']} vs market {gr['brier_b']}; Brier A−B "
                 f"{_fmt_ci(gr['brier_diff_a_minus_b'], gr['brier_diff_ci95'])}; "
                 f"accuracy raw {gr['accuracy_a']} vs market {gr['accuracy_b']}.")
    L.append("")
    L.append("## Leakage and integrity checks")
    L.append("")
    L.append("| id | check | violations | status |")
    L.append("|---|---|---|---|")
    for c in p["leakage_checks"]:
        L.append(f"| {c['id']} | {c['check']} | {c['violations']} | {c['status']} |")
    L.append("")
    L.append("## Method")
    L.append("")
    for k, v in p["method"].items():
        L.append(f"* **{k}**: {json.dumps(v) if isinstance(v, dict) else v}")
    L.append("")
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--resamples", type=int, default=2000)
    ap.add_argument("--finals-db", default="data/savehumanity.sqlite3",
                    help="legacy ESPN finals DB (used by the S2 resolver tier when present)")
    ap.add_argument("--print", action="store_true", help="print markdown instead of writing files")
    a = ap.parse_args(argv)
    conn = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    try:
        payload = run_audit(conn, resamples=a.resamples, finals_db_path=a.finals_db)
    finally:
        conn.close()
    if a.print:
        print(render_markdown(payload))
    else:
        write_outputs(payload)
        print(f"wrote {OUT_JSON} and {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
