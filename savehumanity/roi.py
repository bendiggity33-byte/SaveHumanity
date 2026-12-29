"""ROI front door — ONE command, ONE page, ranked by ROI.

Session arena/35ff4340-savehumanity ("Kalshi github 4.0").

The repo had three ROI engines that all answered the same question three
different ways (``roi_rank`` snapshot/Bonferroni, ``signal_roi`` direct-DB/FDR,
``roi_rank__sh6cae3694`` ladder replay) and no single page a new reader could
trust. This module is the front door. It does NOT replace those engines — it
runs them, cross-checks them against each other, and renders ONE simple page
at the top of the repository:

    ROI.md                      <- start here (repo root)
    reports/ROI_RANKING.md      <- full ranked-group detail (roi_rank)
    reports/SIGNAL_ROI_RANKING.md <- full reader page (signal_roi)
    reports/ROI_ANALYSIS.md     <- R1-R6 ladder replay (roi_rank__sh6cae3694)

CLI (no keys, no network, DB opened read-only)::

    python -m savehumanity.roi            # regenerate ROI.md + all ROI artifacts
    python -m savehumanity.roi --check    # verify committed artifacts reproduce (CI gate)
    python -m savehumanity.roi --print    # ROI.md to stdout

What "best signals by ROI" means here (one rule, every row):

    1 contract at the recorded signal price, held to verified settlement,
    net of fee.  ROI = total net PnL / total cost.

Two independent implementations of that rule are run and shown side by side:
``roi_rank`` (fee = Config.fee_rate * p * (1-p), Bonferroni) and
``signal_roi`` (published Kalshi taker schedule, Benjamini-Hochberg). They
must agree within 1pp or the front door says so loudly — that agreement is
the reproducibility evidence. Recorded demo-trade PnL (actual closed trades)
is shown separately and never blended with the counterfactual.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from . import roi_rank as rr
from . import signal_roi as sr

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_FINALS = ROOT / "data" / "savehumanity.sqlite3"
DEFAULT_ROI_MD = ROOT / "ROI.md"
DEFAULT_DATASET = ROOT / "data" / "roi_dataset"
DEFAULT_RANKING_MD = ROOT / "reports" / "ROI_RANKING.md"
DEFAULT_MANIFEST = ROOT / "data" / "roi" / "frontdoor_manifest.json"
SPEC_ID = "ROI_FRONTDOOR_v1"
# Lines containing a wall-clock stamp are excluded from the body hash so that
# --check compares numbers, not timestamps.
VOLATILE_MARKERS = ("Generated ", "generated_at")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _body_hash(text: str) -> str:
    body = "\n".join(l for l in text.splitlines()
                     if not any(m in l for m in VOLATILE_MARKERS))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _pct(v, digits: int = 1) -> str:
    return "n/a" if v is None else f"{100 * v:+.{digits}f}%"


def _pct0(v, digits: int = 0) -> str:
    """Unsigned percent (win rates/coverage), never a sign."""
    return "n/a" if v is None else f"{100 * v:.{digits}f}%"


def _money(v) -> str:
    return "n/a" if v is None else f"${v:+.2f}"


def recorded_trades(db_path: Path) -> dict:
    """Actual closed Kalshi-demo trades with stored PnL. Never blended."""
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = [dict(r) for r in conn.execute(
            "SELECT id, signal_id, ticker, side, contracts, price_usd, pnl_usd,"
            " strategy_id, status FROM trades WHERE source='kalshi_demo'"
            " ORDER BY id")]
    finally:
        conn.close()
    closed = [r for r in rows if (r["status"] or "").lower() in ("closed", "settled")
              and r["pnl_usd"] is not None]
    open_ = [r for r in rows if r not in closed]
    cost = sum(float(r["contracts"] or 0) * float(r["price_usd"] or 0) for r in closed)
    pnl = sum(float(r["pnl_usd"]) for r in closed)
    return {
        "n_closed": len(closed),
        "n_open": len(open_),
        "cost_usd": round(cost, 4),
        "pnl_usd": round(pnl, 4),
        "roi": round(pnl / cost, 4) if cost > 0 else None,
        "closed": closed,
        "open": open_,
    }


def _md_table(headers: list[str], rows: list[list]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def render_roi_md(payload: dict) -> str:
    """Render ROI.md. Pure function of payload (except the stamp line)."""
    t = payload["totals"]
    rec = payload["recorded"]
    rank = payload["ranking"]          # roi_rank result dict
    sig = payload["signal_roi"]        # signal_roi payload dict
    st = sig["totals"]
    ranked = [g for g in rank["table"] if g["ranked"]]
    bonf = [g for g in ranked if "bonferroni_sig" in g["flags"]]
    agree = payload["cross_check"]
    L: list[str] = []
    L.append("# ROI — best signals by ROI (start here)")
    L.append("")
    L.append(f"_Generated {payload['generated_at']} by `python -m savehumanity.roi` "
             f"· DB sha256 `{payload['db_sha256'][:16]}…` · demo only, never real money._")
    L.append("")
    L.append("> **One rule for every row below:** 1 contract at the recorded signal "
             "price, held to verified settlement, net of fee. "
             "ROI = net PnL ÷ cost. Two independent code paths compute it; "
             "they must agree (see §1).")
    L.append("")
    L.append("## 0. The 30-second answer")
    L.append("")
    L.append(f"- **Actual demo profit so far: {_money(rec['pnl_usd'])}** on "
             f"${rec['cost_usd']:.2f} deployed across {rec['n_closed']} closed trade(s) "
             f"({_pct(rec['roi'])} ROI). {rec['n_open']} trade(s) still open — not counted as profit.")
    L.append(f"- **Counterfactual (what every settled signal would have returned): "
             f"{_money(t['net'])} on ${t['cost']:.2f} cost, ROI {_pct(t['roi'])}** "
             f"across {t['n']} settled signals ({t['wins']} wins). "
             f"Cross-check engine: {_pct(st['roi'])} on n={st['n']} — "
             f"{'AGREES' if agree['agrees'] else 'DISAGREES — see provenance'} "
             f"(Δ {agree['delta_pp']:+.2f}pp, fee treatment only).")
    L.append(f"- **Is it an edge? No.** p={t['p']:.3f} (Bonferroni-adjusted "
             f"{t['p_bonf']:.3f}), {len(bonf)} of {len(ranked)} ranked groups significant. "
             "Treat every top row below as a hypothesis, not a promise.")
    L.append(f"- **Sample:** {t['n']} settled of {payload['snapshot_rows']} stored signals "
             f"({payload['pending']} pending, {payload['excluded_synthetic']} synthetic excluded). "
             "The sample — not the strategy — is the constraint.")
    L.append("")
    L.append("## 1. Did we make money? (the only confusing part, fixed)")
    L.append("")
    L.append(_md_table(
        ["#", "What it is", "n", "Cost $", "Net $", "ROI", "Trust it?"],
        [
            ["R1", "Recorded demo trades (closed, PnL stored) — actual profit",
             rec["n_closed"], f"{rec['cost_usd']:.2f}", _money(rec["pnl_usd"]),
             _pct(rec["roi"]), "Yes — but n is tiny, so it ranks nothing yet"],
            ["R2", "Counterfactual flat-stake (`roi_rank`, assumed fee)",
             t["n"], f"{t['cost']:.2f}", _money(t["net"]), _pct(t["roi"]),
             "Best realized estimate; provisional at this n"],
            ["R3", "Counterfactual flat-stake (`signal_roi`, published fee)",
             st["n"], f"{st['staked_usd']:.2f}", _money(st["pnl_usd"]), _pct(st["roi"]),
             "Independent cross-check of R2"],
            ["R4", "Open/resting demo trades (exposure, not profit)",
             rec["n_open"], "—", "—", "—", "Never counted as zero or profit"],
        ]))
    L.append("")
    L.append("R1 is what happened. R2/R3 are what the signals would have done. "
             "Never add them together.")
    L.append("")
    L.append("## 2. Best signals by ROI (individual signals, ranked)")
    L.append("")
    L.append("Highest return per dollar staked. Cheap winning longshots always top "
             "this table — read the price column before believing any line.")
    L.append("")
    sig_rows = sig["rankings"]["signals"][:15]
    L.append(_md_table(
        ["#", "Signal", "Ticker", "Side", "Decision", "Gates", "Price $", "Outcome", "Net $", "ROI"],
        [[i + 1, f"#{r['signal_id']}", f"`{r['ticker']}`", r["side"], r["decision"],
          f"{r['gates_passed']}/{r['gates_total']}", f"${r['price_usd']:.2f}",
          "WIN" if r["won"] else "loss", _money(r["pnl_usd"]), _pct(r["roi"])]
         for i, r in enumerate(sig_rows)]))
    L.append("")
    L.append("Full ranked list (every settled signal): `data/roi/signal_roi_latest.csv` "
             "and `data/roi_dataset/signals_snapshot.csv`.")
    L.append("")
    L.append("## 3. Best strategies by ROI")
    L.append("")
    strat = [g for g in rank["table"] if g["dimension"] == "strategy"]
    strat.sort(key=lambda g: -(g["roi"] if g["roi"] is not None else -9e9))
    L.append(_md_table(
        ["Strategy", "n", "Win%", "ROI", "Model-implied ROI", "p", "Note"],
        [[f"`{g['group']}`", g["n"], _pct0(g["win_rate"], 0), _pct(g["roi"]),
          _pct(g["model_implied_roi"]),
          "–" if g["p"] is None else f"{g['p']:.3f}",
          g["aliases"] or g["flags"]] for g in strat]))
    L.append("")
    L.append("## 4. Best gate configurations by ROI")
    L.append("")
    L.append("Gate-count thresholds, EV thresholds and gate×EV combos, ranked by ROI. "
             "Nested rules are descriptive, not independent tests.")
    L.append("")
    L.append("### 4a. Top 10 ranked groups (any dimension)")
    L.append("")
    L.append(_md_table(
        ["#", "Dimension", "Group", "n", "Win%", "ROI", "p_bonf", "Flags"],
        [[g["rank"], g["dimension"], f"`{g['group']}`", g["n"], _pct0(g["win_rate"], 0),
          _pct(g["roi"]),
          "–" if g["p_bonf"] is None else f"{g['p_bonf']:.3f}", g["flags"]]
         for g in ranked[:10]]))
    L.append("")
    L.append("### 4b. Gates passed (cumulative)")
    L.append("")
    gate_rows = [g for g in rank["table"] if g["dimension"] == "gate_count_rule"]
    L.append(_md_table(
        ["Rule", "n", "Win%", "ROI", "p", "Flags"],
        [[f"`{g['group']}`", g["n"], _pct0(g["win_rate"], 0), _pct(g["roi"]),
          "–" if g["p"] is None else f"{g['p']:.3f}", g["flags"]] for g in gate_rows]))
    L.append("")
    L.append("### 4c. Worst 5 ranked groups (candidates to eliminate)")
    L.append("")
    L.append(_md_table(
        ["#", "Dimension", "Group", "n", "Win%", "ROI", "Flags"],
        [[g["rank"], g["dimension"], f"`{g['group']}`", g["n"], _pct0(g["win_rate"], 0),
          _pct(g["roi"]), g["flags"]] for g in ranked[-5:][::-1]]))
    L.append("")
    L.append("## 5. ROI by price band, category and decision")
    L.append("")
    for dim, title in (("price_band", "Entry price"), ("league", "League / category"),
                       ("decision", "System decision (BET vs REJECT)")):
        sub = [g for g in rank["table"] if g["dimension"] == dim]
        sub.sort(key=lambda g: g["group"])
        L.append(f"### {title}")
        L.append("")
        L.append(_md_table(
            ["Group", "n", "Win%", "ROI", "Flags"],
            [[f"`{g['group']}`", g["n"], _pct0(g["win_rate"], 0), _pct(g["roi"]), g["flags"]]
             for g in sub]))
        L.append("")
    L.append("## 6. Worst individual signals by ROI")
    L.append("")
    worst = sig["rankings"]["signals_worst"][:10]
    L.append(_md_table(
        ["Signal", "Ticker", "Price $", "Outcome", "Net $", "ROI"],
        [[f"#{r['signal_id']}", f"`{r['ticker']}`", f"${r['price_usd']:.2f}",
          "WIN" if r["won"] else "loss", _money(r["pnl_usd"]), _pct(r["roi"])]
         for r in worst]))
    L.append("")
    L.append("## 7. How to reproduce (no keys, no network, ~1 minute)")
    L.append("")
    L.append("```bash")
    L.append("pip install -r requirements.txt")
    L.append("python -m savehumanity.roi --check   # verify every number below (CI gate)")
    L.append("python -m savehumanity.roi            # regenerate ROI.md + all ROI artifacts")
    L.append("python3 -m savehumanity.signal_roi --explain <signal_id>  # trace one row by hand")
    L.append("```")
    L.append("")
    L.append("`--check` recomputes everything from `data/savehumanity.db` (opened "
             "`mode=ro`) and fails if any committed number drifted. The DB is never "
             "written by this command.")
    L.append("")
    L.append("## 8. Method in plain English")
    L.append("")
    L.append("- **Signal** = one stored model recommendation: ticker, side, price, "
             "model probability, 10 validation-gate results.")
    L.append("- **Outcome** = verified settlement only: S1 Kalshi exchange resolution "
             "> S3 main-DB verified final > S2 ESPN final (frozen resolver, "
             "lookahead-guarded). Unresolved = pending queue, never zero.")
    L.append("- **Fee** = `Config.fee_rate × price × (1−price)` per contract "
             "(ASSUMED, labelled everywhere). The `signal_roi` cross-check uses the "
             "published taker schedule instead — the gap between R2 and R3 is only "
             "this choice.")
    L.append("- **Synthetic fixtures** (`-SEED-` tickers) are counted and excluded, "
             "never scored.")
    L.append("- **Significance** = one-sample t-test on per-signal returns, "
             "Bonferroni over the ranked family; Wilson 95% CI on win rate. "
             "Walk-forward: best group on the earlier half is reported on the later half.")
    L.append("")
    L.append("## 9. Where to go next")
    L.append("")
    L.append("| Need | Go to |")
    L.append("|---|---|")
    L.append("| Full ranked-group detail (every dimension) | `reports/ROI_RANKING.md` |")
    L.append("| Reader page: calibration, gate diagnostics, coverage | `reports/SIGNAL_ROI_RANKING.md` |")
    L.append("| 20-line brief | `reports/ROI_BOTTOM_LINE.md` |")
    L.append("| Ladder-staked replay (R1–R6) | `reports/ROI_ANALYSIS.md` |")
    L.append("| Spreadsheet of every settled signal | `data/roi/signal_roi_latest.csv` |")
    L.append("| Frozen snapshot + ranking CSV/JSON | `data/roi_dataset/` |")
    L.append("| Method, worked fee arithmetic | `docs/ROI_IN_60_SECONDS.md` |")
    L.append("")
    L.append("## 10. Provenance")
    L.append("")
    L.append(f"- Spec: `{SPEC_ID}` · snapshot sha256 `{payload['snapshot_sha256']}`")
    L.append(f"- Snapshot rows: {payload['snapshot_rows']} · settle counts: "
             + ", ".join(f"{k} {v}" for k, v in sorted(payload["settle_counts"].items())))
    L.append(f"- `signal_roi` fingerprints: input `{sig['reproduce']['input_fingerprint'][:16]}…` "
             f"result `{sig['reproduce']['result_fingerprint'][:16]}…`")
    L.append(f"- Cross-check R2 vs R3: Δ {agree['delta_pp']:+.2f}pp "
             f"({'AGREES' if agree['agrees'] else 'DISAGREES'})")
    wf = rank.get("walk_forward")
    if wf:
        L.append(f"- Walk-forward: best early group `{wf['selected_dimension']}: "
                 f"{wf['selected_group']}` early {_pct(wf['early_roi'])} (n={wf['early_n']}) "
                 f"→ late {_pct(wf['late_roi'])} (n={wf['late_n']}) — {wf['verdict']}")
    L.append("")
    return "\n".join(L)


def build_payload(db_path: Path, finals_path: Path, dataset_dir: Path) -> dict:
    """Export snapshot, rank it, cross-check with signal_roi. Read-only on DB."""
    manifest = rr.export_snapshot(db_path, dataset_dir, finals_path)
    rows = rr.load_snapshot(dataset_dir / rr.SNAPSHOT_NAME)
    result = rr.rank_groups(rows)
    total_cost = sum(r["cost"] for r in rows)
    total_net = sum(r["net"] for r in rows)
    # Bonferroni family size is inside summarize; recompute headline p_bonf here.
    from .settlement_replay__sh5b82e809 import t_two_sided_p  # noqa: F401  (kept for parity)
    import statistics, math
    rets = [r["ret"] for r in rows]
    p_val = None
    if len(rets) >= 2:
        sd = statistics.stdev(rets)
        if sd > 0:
            p_val = rr.t_two_sided_p(statistics.fmean(rets) / (sd / math.sqrt(len(rets))),
                                     len(rets) - 1)
    sig = sr.build(db_path, finals_path)
    st = sig["totals"]
    delta_pp = 100 * ((total_net / total_cost if total_cost else 0) - (st["roi"] or 0))
    return {
        "spec": SPEC_ID,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db_sha256": rr._sha256_file(db_path),
        "snapshot_sha256": manifest["snapshot_sha256"],
        "snapshot_rows": manifest["snapshot_rows"],
        "settle_counts": manifest["settle_status_counts"],
        "recorded": recorded_trades(db_path),
        "ranking": result,
        "signal_roi": sig,
        "totals": {
            "n": len(rows),
            "wins": sum(r["win"] for r in rows),
            "cost": total_cost,
            "net": total_net,
            "roi": total_net / total_cost if total_cost else None,
            "p": p_val,
            "p_bonf": min(1.0, p_val * result["family_size"]) if p_val is not None else None,
        },
        "pending": st["pending"],
        "excluded_synthetic": st["excluded_synthetic"],
        "cross_check": {"delta_pp": round(delta_pp, 4), "agrees": abs(delta_pp) <= 1.0},
    }


def _write_ranking_outputs(payload: dict, dataset_dir: Path, ranking_md: Path) -> dict:
    hashes = rr.write_ranking(payload["ranking"], dataset_dir)
    snap_sha = payload["snapshot_sha256"]
    rank_manifest = {"spec": rr.SPEC_ID, "snapshot_sha256": snap_sha,
                     "min_n": rr.MIN_N, "family_size": payload["ranking"]["family_size"],
                     **hashes}
    (dataset_dir / "ranking_manifest.json").write_text(
        json.dumps(rank_manifest, indent=2, sort_keys=True) + "\n")
    # Full detail page (reports/ROI_RANKING.md) via the frozen renderer.
    import csv as _csv
    with open(dataset_dir / rr.SNAPSHOT_NAME, newline="", encoding="utf-8") as fh:
        all_rows = list(_csv.DictReader(fh))
    snap_manifest = json.loads((dataset_dir / "snapshot_manifest.json").read_text())
    rows = rr.load_snapshot(dataset_dir / rr.SNAPSHOT_NAME)
    report = rr.render_report(payload["ranking"], snap_manifest, snap_sha, rows,
                              {**hashes, "snapshot_sha256": snap_sha}, all_rows=all_rows)
    ranking_md.parent.mkdir(parents=True, exist_ok=True)
    ranking_md.write_text(report)
    return rank_manifest


def generate(db_path: Path = DEFAULT_DB, finals_path: Path = DEFAULT_FINALS,
             dataset_dir: Path = DEFAULT_DATASET, roi_md: Path = DEFAULT_ROI_MD,
             ranking_md: Path = DEFAULT_RANKING_MD,
             manifest_path: Path = DEFAULT_MANIFEST) -> dict:
    payload = build_payload(db_path, finals_path, dataset_dir)
    _write_ranking_outputs(payload, dataset_dir, ranking_md)
    text = render_roi_md(payload)
    roi_md.parent.mkdir(parents=True, exist_ok=True)
    roi_md.write_text(text)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps({
        "spec": SPEC_ID,
        "generated_at": payload["generated_at"],
        "db_sha256": payload["db_sha256"],
        "snapshot_sha256": payload["snapshot_sha256"],
        "roi_md_body_sha256": _body_hash(text),
        "signal_roi_input_fingerprint": payload["signal_roi"]["reproduce"]["input_fingerprint"],
        "signal_roi_result_fingerprint": payload["signal_roi"]["reproduce"]["result_fingerprint"],
        "cross_check": payload["cross_check"],
        "totals": {k: payload["totals"][k] for k in ("n", "wins", "cost", "net", "roi", "p", "p_bonf")},
    }, indent=2, sort_keys=True) + "\n")
    return payload


def check(db_path: Path = DEFAULT_DB, finals_path: Path = DEFAULT_FINALS,
          dataset_dir: Path = DEFAULT_DATASET, roi_md: Path = DEFAULT_ROI_MD,
          manifest_path: Path = DEFAULT_MANIFEST) -> int:
    """Recompute in a temp dir; fail if committed artifacts drifted."""
    if not roi_md.exists() or not manifest_path.exists():
        print("missing ROI.md or frontdoor manifest; run `python -m savehumanity.roi`",
              file=sys.stderr)
        return 2
    recorded = json.loads(manifest_path.read_text())
    with tempfile.TemporaryDirectory(prefix="roi_frontdoor_") as td:
        tmp = Path(td)
        payload = build_payload(db_path, finals_path, tmp / "dataset")
        text = render_roi_md(payload)
        drift = []
        if _body_hash(text) != recorded.get("roi_md_body_sha256"):
            drift.append("ROI.md body")
        if payload["signal_roi"]["reproduce"]["input_fingerprint"] != \
                recorded.get("signal_roi_input_fingerprint"):
            drift.append("signal_roi input_fingerprint")
        if payload["signal_roi"]["reproduce"]["result_fingerprint"] != \
                recorded.get("signal_roi_result_fingerprint"):
            drift.append("signal_roi result_fingerprint")
        if payload["snapshot_sha256"] != recorded.get("snapshot_sha256"):
            drift.append("snapshot_sha256")
        if not payload["cross_check"]["agrees"]:
            drift.append("cross_check R2 vs R3 >1pp")
    if drift:
        print(f"ROI FRONT DOOR DRIFT: {drift}", file=sys.stderr)
        print("Regenerate with `python -m savehumanity.roi` and commit in the same change.",
              file=sys.stderr)
        return 1
    print("ROI FRONT DOOR CHECK OK: ROI.md reproduces from the DB")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m savehumanity.roi",
                                 description="ROI front door: one page, ranked by ROI.")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--finals-db", default=str(DEFAULT_FINALS))
    ap.add_argument("--check", action="store_true",
                    help="verify committed ROI.md reproduces; writes nothing")
    ap.add_argument("--print", dest="print_md", action="store_true",
                    help="print ROI.md to stdout")
    args = ap.parse_args(argv)
    db, finals = Path(args.db), Path(args.finals_db)
    if args.check:
        return check(db, finals)
    if args.print_md:
        with tempfile.TemporaryDirectory(prefix="roi_print_") as td:
            payload = build_payload(db, finals, Path(td) / "dataset")
            print(render_roi_md(payload))
        return 0
    payload = generate(db, finals)
    t = payload["totals"]
    print(f"ROI front door: n={t['n']} net=${t['net']:+.2f} roi={_pct(t['roi'])} "
          f"cross-check Δ={payload['cross_check']['delta_pp']:+.2f}pp -> {DEFAULT_ROI_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
