"""Isolated end-to-end research cycle (session sh-c1e62bc3).

Reads the canonical pipeline DB READ-ONLY, then:
  1. replays every logged signal with its 10 gate verdicts + reasoning
     (the control group — rejections are data, not discards);
  2. runs counterfactual gate ablation on settled candidates;
  3. runs the injury-flow simulation for every game with player data
     (pre-game statuses + in-game exit hazard), feeding Gate G7 analysis;
  4. writes a TRADE ANALYSIS & STRATEGY RESEARCH report (isolation-scoped,
     content-addressed name) + a dashboard JSON with projection/bet surfaces
     strictly separated;
  5. performs the read-only Kalshi DEMO auth check when credentials are in
     the environment (never fails the cycle, never places an order).

Usage (from repo root):
  python -m sh_c1e62bc3.run_cycle__shc1e62bc3 --db data/savehumanity.db --out sh_c1e62bc3/artifacts
If --db is absent, a fresh seed-mode canonical pipeline is run into the
output dir first (synthetic provenance, bets impossible by design).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sh_c1e62bc3.injury_flow__shc1e62bc3 import simulate_game_flow  # noqa: E402
from sh_c1e62bc3.gate_ablation__shc1e62bc3 import ablate, questions_from_ablation  # noqa: E402


def _ro_connect(db: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _load_records(conn: sqlite3.Connection) -> list[dict]:
    gates: dict[int, dict] = {}
    for r in conn.execute("SELECT signal_id, gate_name, passed FROM validation_gates"):
        gates.setdefault(r["signal_id"], {})[r["gate_name"]] = bool(r["passed"])
    trades = {}
    try:
        for r in conn.execute("SELECT signal_id, side, outcome, pnl_usd, status FROM trades"):
            trades[r["signal_id"]] = dict(r)
    except sqlite3.Error:
        pass
    records = []
    for r in conn.execute("SELECT * FROM signals ORDER BY id"):
        rec = dict(r)
        rec["gates"] = gates.get(rec["id"], {})
        t = trades.get(rec["id"])
        if t and t.get("outcome") in ("yes", "no"):
            rec["outcome"] = t["outcome"]
            rec["pnl_usd"] = t.get("pnl_usd")
        records.append(rec)
    return records


def _injury_flow_by_game(conn: sqlite3.Connection, n_sims: int, hazard: float) -> list[dict]:
    injuries_by_player: dict[str, str] = {}
    try:
        for r in conn.execute("SELECT player, status FROM injuries"):
            injuries_by_player[r["player"]] = r["status"]
    except sqlite3.Error:
        pass
    players_by_team: dict[str, list[dict]] = {}
    for r in conn.execute("SELECT * FROM players"):
        players_by_team.setdefault(r["team"], []).append(dict(r))
    # base scoring level per team from canonical team_stats if present
    base_by_team: dict[str, float] = {}
    try:
        for r in conn.execute("SELECT * FROM team_stats"):
            gp = r["games_played"] or 1
            base_by_team[r["team"]] = (r["points_for"] or 0) / gp
    except Exception:
        pass
    out = []
    for g in conn.execute("SELECT * FROM games"):
        home, away = players_by_team.get(g["home_team"], []), players_by_team.get(g["away_team"], [])
        if not home or not away:
            continue
        injuries = {p["name"]: injuries_by_player[p["name"]]
                    for p in home + away if p["name"] in injuries_by_player}
        sim = simulate_game_flow(
            home, away, injuries,
            home_base_ppg=base_by_team.get(g["home_team"], 110.0),
            away_base_ppg=base_by_team.get(g["away_team"], 110.0),
            league=g["league"], n_sims=n_sims,
            in_game_exit_prob_per_period=hazard,
        )
        sim.update({"game_id": g["game_id"], "home_team": g["home_team"],
                    "away_team": g["away_team"], "source": g["source"]})
        out.append(sim)
    return out


def _auth_probe() -> dict:
    """Read-only Kalshi demo auth check via the canonical module (GET-only).
    Absent credentials are a logged limitation, not a cycle failure."""
    has = bool(os.environ.get("KALSHI_KEY_ID") and os.environ.get("KALSHI_PRIVATE_KEY"))
    if not has:
        return {"ran": False, "reason": "KALSHI_KEY_ID/KALSHI_PRIVATE_KEY not in environment "
                                        "(sandbox cannot list repo secrets; Actions provides them). "
                                        "Read-only check must run in GitHub Actions first."}
    try:
        proc = subprocess.run([sys.executable, "-m", "savehumanity.auth_check"],
                              capture_output=True, text=True, timeout=60, cwd=str(ROOT))
        tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-3:]
        return {"ran": True, "exit_code": proc.returncode, "tail": tail}
    except Exception as exc:  # network egress blocked etc. — log and continue
        return {"ran": True, "error": f"{type(exc).__name__}: {exc}"}


def _md_table(headers: list[str], rows: list[list]) -> str:
    s = "| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |\n"
    s += "".join("| " + " | ".join(str(c) for c in r) + " |\n" for r in rows)
    return s


def build_report(records, ablation, flows, auth, generated_at) -> str:
    L = []
    L.append("# TRADE ANALYSIS & STRATEGY RESEARCH — session sh-c1e62bc3\n")
    L.append(f"_Generated {generated_at} UTC by `sh_c1e62bc3/run_cycle__shc1e62bc3.py` "
             f"(GitHub claim #118). Canonical system: `savehumanity/`. This cycle only READS "
             f"the canonical DB; it places no orders._\n")
    L.append("> **Kalshi DEMO only.** Real-money trading is hard-disabled canonically. "
             f"Read-only auth probe: `{json.dumps(auth)[:400]}`\n")
    settled = ablation["n_settled"]
    L.append("## 1. Every candidate decision, with reasoning (accepted AND rejected)\n")
    rows = [[r["id"], r.get("strategy_id", "")[:28], r.get("ticker", ""),
             r.get("side", ""), f"{r.get('model_prob') or 0:.3f}", f"${r.get('price_usd') or 0:.2f}",
             f"{(sum(1 for v in r['gates'].values() if v))}/{len(r['gates'])}",
             r.get("decision", ""), (r.get("decision_reason") or "")[:160]]
            for r in records]
    L.append(_md_table(["#", "Strategy", "Ticker", "Side", "Model p", "Price", "Gates", "Decision", "Reasoning (truncated)"], rows))
    L.append(f"\nCandidates: {ablation['n_candidates']} · settled with knowable outcome: {settled} · "
             f"accepted ROI: {ablation['accepted']['roi']} · rejected would-have ROI: "
             f"{ablation['rejected_would_have']['roi']}\n")
    if settled == 0:
        L.append("> ⚠️ **No settled candidates in this DB** — ablation is structurally ready but "
                 "statistically empty. ROI rankings below therefore show INSUFFICIENT_N rather "
                 "than fabricated numbers. Settlement requires verified official finals joined to "
                 "placed demo trades (Actions live cycle).\n")
    L.append("## 2. Gate ablation — which of the 10 gates earn their place?\n")
    L.append(_md_table(["Gate", "Pass n", "Pass ROI", "Fail n", "Fail ROI", "Value/contract", "z", "Verdict"],
                       [[g["gate"], g["pass"]["n_settled"], g["pass"]["roi"], g["fail"]["n_settled"],
                         g["fail"]["roi"], g["value_per_contract"], g["z"], g["verdict"]]
                        for g in ablation["gates"]]))
    L.append(f"\nFlags: {ablation['flags'] or 'none'}. Tuning: {ablation['tuning_note']}.\n")
    L.append(f"corr(disagreement, |error|) = {ablation['corr_disagreement_abs_error']} · "
             f"corr(EV, outcome) = {ablation['corr_edge_outcome']}\n")
    L.append("## 3. Rankings — best-performing trades & event types\n")
    L.append(_md_table(["Group", "Settled n", "Win rate", "ROI", "Verdict"],
                       [["accepted (all)", ablation["accepted"]["n_settled"], ablation["accepted"]["win_rate"],
                         ablation["accepted"]["roi"], "OK" if settled >= 30 else "INSUFFICIENT_N"],
                        ["rejected would-have (all)", ablation["rejected_would_have"]["n_settled"],
                         ablation["rejected_would_have"]["win_rate"], ablation["rejected_would_have"]["roi"],
                         "control group"]]))
    L.append("\n_Per-event-type ranking activates automatically once settled trades carry "
             "category/league labels with n≥30 per cell; cells below that are not ranked._\n")
    L.append("## 4. Injury-flow impact (pre-game status + in-game exit hazard)\n")
    L.append(_md_table(["Game", "Src", "Win p healthy→injured", "Swing (pp)", "With exit hazard (pp)",
                        "Points cost mean [P10,P90]", "Top cost player"],
                       [[f["game_id"][:34], "SEED" if "SEED" in str(f["source"]) else "live",
                         f"{f['sim_win_prob_healthy']:.3f}→{f['sim_win_prob_injured']:.3f}",
                         f["win_prob_swing_pp_pregame"], f["win_prob_swing_pp_with_hazard"],
                         f"{f['paired_points_cost_distribution']['mean']} "
                         f"[{f['paired_points_cost_distribution']['p10']},{f['paired_points_cost_distribution']['p90']}]",
                         (f["player_attribution"][0]["player"] + " " + f["player_attribution"][0]["status"])
                         if f["player_attribution"] else "—"]
                        for f in flows] or [["—", "—", "no games with player data", "—", "—", "—", "—"]]))
    for f in flows:
        L.append(f"\n- **{f['game_id']}** P(home leads after period q) healthy "
                 f"{f['trajectory_healthy_lead_prob']} vs injured {f['trajectory_injured_lead_prob']}; "
                 f"pre-game points cost home {f['pregame_points_cost_home']} / away "
                 f"{f['pregame_points_cost_away']}; hazard cost {f['hazard_points_cost_distribution']}; "
                 f"MC SE {f['monte_carlo_se_win_prob']}; exit-risk players: home "
                 f"{f['top_home_exit_risk_player']}, away {f['top_away_exit_risk_player']}.")
    L.append("\n## 5. Questions whose answers most increase performance\n")
    qs = questions_from_ablation(ablation)
    for i, q in enumerate(qs, 1):
        L.append(f"{i}. {q}")
    n = len(qs)
    L.append(f"{n + 1}. Does the in-game exit hazard (Section 4) widen the swing distribution enough "
             "that Gate G7 should price QUESTIONABLE stars at their hazard-adjusted win prob "
             "rather than the pre-game prob? Test: paired-sim swing P90 vs the G7 injury-risk "
             "threshold on settled games.")
    L.append(f"{n + 2}. Time-price: conditional on seconds-to-close, does price converge to the "
             "injury-adjusted model prob, or does the market under-react to late injury news? "
             "Test: bin |price − model| by injury-revision recency in price_ticks.")
    L.append("\n## 6. Limitations for manual review\n")
    L.append("- Seed DB ⇒ synthetic provenance: every ROI cell is empty by design; nothing here "
             "is a performance claim. Live numbers require the Actions cycle with demo secrets.")
    L.append(f"- Auth probe: {auth}")
    L.append("- Replacement efficiency (0.85), exit hazard as a flat per-period probability, and "
             "per-period normal margins are documented assumptions to calibrate OOS.")
    L.append("- NCAA MBB modeled in 2 half-periods; quarter detail collapses accordingly.")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=None)
    ap.add_argument("--out", default=str(HERE / "artifacts"))
    ap.add_argument("--n-sims", type=int, default=4000)
    ap.add_argument("--exit-hazard", type=float, default=0.02,
                    help="per-period probability a team's top available player exits (scenario)")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    db = Path(args.db) if args.db else None
    if db is None or not db.exists():
        db = out / "cycle__shc1e62bc3.db"
        from savehumanity.pipeline import run_pipeline
        run_pipeline(mode="seed", db_path=db, artifact_root=out / "root")
    conn = _ro_connect(db)
    records = _load_records(conn)
    ablation = ablate(records)
    flows = _injury_flow_by_game(conn, args.n_sims, args.exit_hazard)
    auth = _auth_probe()
    now = datetime.now(timezone.utc).isoformat()
    report = build_report(records, ablation, flows, auth, now)
    digest = hashlib.sha256(report.encode()).hexdigest()[:16]
    report_path = out / f"TRADE_ANALYSIS_AND_STRATEGY_RESEARCH__sh-{digest}.md"
    report_path.write_text(report, encoding="utf-8")
    payload = {
        "generated_at": now, "session": "arena/c1e62bc3-savehumanity",
        "auth_probe": auth, "ablation": ablation,
        "injury_flows": flows,
        # strictly separated surfaces: bets only ever carry gated/placed trades
        "projection_surface": [
            {"game_id": f["game_id"], "home_win_prob_injured": f["sim_win_prob_injured"],
             "swing_pp": f["win_prob_swing_pp_pregame"], "source": f["source"]} for f in flows],
        "bet_surface": [
            {"id": r["id"], "ticker": r.get("ticker"), "decision": r.get("decision"),
             "units": r.get("units"), "price_usd": r.get("price_usd"),
             "gates_passed": sum(1 for v in r["gates"].values() if v),
             "gates_total": len(r["gates"])} for r in records],
        "report": report_path.name,
    }
    (out / f"dashboard_data__sh-{digest}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"report": report_path.name, "n_candidates": ablation["n_candidates"],
                      "n_settled": ablation["n_settled"], "n_games_flow": len(flows),
                      "flags": ablation["flags"], "auth_ran": auth.get("ran")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
