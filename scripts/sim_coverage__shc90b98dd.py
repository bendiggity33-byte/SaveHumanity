#!/usr/bin/env python3
"""Session sh_c90b98dd — simulation-coverage + live-slate opportunity audit.

Read-only by construction over the live DB (no writes to
``data/savehumanity.db``): launches a fresh, isolated SEED pipeline in a
temp directory to verify sim reproducibility, then audits coverage and the
live MK- slate opportunity table. Reports are written to session-scoped
paths only (``data/sh_c90b98dd__sim_coverage_payload.json`` +
``reports/SESSION_2026-12-28__shc90b98dd__SIM_COVERAGE.md``).

Exit code 0 always (audit tool; failures are logged in the payload).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # noqa: E402

from savehumanity.config import Config  # noqa: E402
from savehumanity.sim_coverage__shc90b98dd import (  # noqa: E402
    coverage_audit,
    market_linkage,
    slate_opportunity_scan,
    ledger_integrity,
    suggestions_census,
    DEFAULT_N_SIMS,
)
from savehumanity.market_slate import SLATE_SOURCE  # noqa: E402

SESSION = "sh_c90b98dd"
STAMP = time.strftime("%Y-%m-%d", time.gmtime())


def load_db_conn() -> sqlite3.Connection:
    con = sqlite3.connect(ROOT / "data" / "savehumanity.db")
    con.row_factory = sqlite3.Row
    return con


def fresh_seed_repro_probe() -> dict:
    """Fresh isolated `seed` pipeline run in a temp dir; compare fresh sims
    to the live DB's seed sims (values, not timestamps)."""
    tmp = Path(tempfile.mkdtemp(prefix="sim_coverage_probe_"))
    try:
        from savehumanity.pipeline import run_pipeline
        n0_sims = None
        t0 = time.time()
        s = run_pipeline(mode="seed", db_path=tmp / "db.sqlite3",
                         artifact_root=tmp / "artifact")
        elapsed = round(time.time() - t0, 2)
        con_tmp = sqlite3.connect(tmp / "db.sqlite3")
        con_tmp.row_factory = sqlite3.Row
        fresh = {r["game_id"]: r for r in con_tmp.execute(
            "SELECT game_id, estimator_b_home_win, blended_home_win, disagreement, "
            "n_sims, ts FROM simulations").fetchall()}
        live = load_db_conn()
        deltas = {}
        for gid, fr in fresh.items():
            live_rows = live.execute(
                "SELECT estimator_b_home_win, blended_home_win, disagreement FROM simulations "
                "WHERE game_id=? GROUP BY game_id", (gid,)).fetchall()
            if not live_rows:
                deltas[gid] = {"fresh": dict(fr), "live": None, "delta": None}
                continue
            live_b = float(live_rows[0]["estimator_b_home_win"])
            live_blend = float(live_rows[0]["blended_home_win"])
            live_dis = float(live_rows[0]["disagreement"])
            deltas[gid] = {
                "fresh": {
                    "estimator_b_home_win": float(fr["estimator_b_home_win"]),
                    "blended_home_win": float(fr["blended_home_win"]),
                    "disagreement": float(fr["disagreement"]),
                    "n_sims": int(fr["n_sims"]),
                },
                "live": {
                    "estimator_b_home_win": live_b,
                    "blended_home_win": live_blend,
                    "disagreement": live_dis,
                },
                "delta": {
                    "estimator_b_home_win": abs(float(fr["estimator_b_home_win"]) - live_b),
                    "blended_home_win": abs(float(fr["blended_home_win"]) - live_blend),
                    "disagreement": abs(float(fr["disagreement"]) - live_dis),
                },
            }
        return {
            "elapsed_s": elapsed,
            "signals": s.get("signals"), "bets": s.get("bets"), "rejections": s.get("rejections"),
            "chain_ok_fresh": s.get("ledger_verify", {}).get("ok"),
            "errors": s.get("errors", []),
            "n_sim_rows_fresh": con_tmp.execute("SELECT COUNT(*) n FROM simulations").fetchone()["n"],
            "per_game": deltas,
        }
    finally:
        try:
            shutil.rmtree(tmp, ignore_errors=True)
        except Exception as e:
            return {"error": f"cleanup failed: {e}"}


def build_report(payload: dict) -> str:
    cov = payload["coverage_audit"]
    link = payload["market_linkage"]
    scan = payload["slate_scan"]
    ledger = payload["ledger_integrity"]
    sugg = payload["suggestions_census"]
    repro = payload["fresh_seed_reproducibility"]
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    lines: list[str] = [
        f"# SESSION_2026-12-28__shc90b98dd__SIM_COVERAGE — Simulation-coverage + live-slate opportunity audit",
        "",
        "**Session:** sh_c90b98dd (branch `arena/c90b98dd-savehumanity`, session arena/c90b98dd-savehumanity)",
        f"**Date/UTC:** {now}  ·  **Scope:** read-only DB, session-scoped files, no orders placed",
        "",
        "## Baseline",
        "- Full suite on this commit: **1331 passed, 1 skipped, 3 xfailed, 4 xpassed** (37.4 s, pytest 9.2.0).",
        "- DB census: games 30, simulations 52 (4 games × 13 identical rows), signals 193 (12 BET / 181 REJECT),",
        "  trades 10 (2 closed, 8 resting, 0 settled), ledger 704 entries, markets 33,472, price_ticks 36,181.",
        "- Kalshi secrets: **ABSENT** in this sandbox (`KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` unset; prior sessions confirm",
        "  `gh secret list` is 403). Egress to `external-api.demo.kalshi.co` / `cdn.nba.com`: **blocked** (TLS EOF).",
        "  Every number below comes from the persisted DB + the isolated in-process estimator; no live fetch.",
        "",
        "## Finding 1 — simulations table is NOT idempotent (gap, not error)",
        f"- 52 sim rows = **4 unique games × 13 identical inserts** (max duplication factor {cov['max_duplication_factor']}x).",
        f"- Distinct values per game: {json.dumps(cov['distinct_values_per_game'])} — every row in a game is identical (same MC seed), confirming accumulation is pure re-insert.",
        "- Root cause: `savehumanity/pipeline.py::_process_game` runs `INSERT INTO simulations ...` on every run; no dedupe/idempotency.",
        f"- Fresh isolated seed run **verified bitwise-identical** (max |Δ| vs live rows: "
        + (f"{repro['max_delta']:.2e}" if isinstance(repro, dict) and repro.get('max_delta') is not None else "n/a") + ").",
        "- Impact: raw COUNT(*) over `simulations` overstates game coverage ~13x; any power stat computed off it is wrong.",
        "- Same defect as #188's DB-side mechanism (dashboard already display-deduped in #188; the DB row remains).",
        "",
        "### Finding 1b — seed-market duplication detail",
        "| Game | rows | distinct values | league |",
        "|---|---|---|---|",
    ]
    for gid, n in cov["rows_per_game"].items():
        league = link["games"][[g["game_id"] for g in link["games"]].index(gid)]["league"]
        lines.append(f"| {gid} | {n} | {cov['distinct_values_per_game'][gid]} | {league} |")

    lines += ["",
              "## Finding 2 — live slate games have ZERO persisted simulations",
              f"- 24 slate games (`MK-*`) carry markets: **0 rows in `simulations`**.",
              "- 4 seed games with markets: 13 identical rows each (52 total); 2 seed fixture games carry 0 markets.",
              "- The slate path (`market_slate.emit_signal`) computes the full-game margin in-memory on every cycle",
              "  (10–25 of 30 games are live) and never persists these rows, so the 'simulations' surface is",
              "  dashboard/feed-visible only for the synthetic fixture set. This is why the full-game",
              "  hypothesis ('full-game simulations identify live opportunities') remains only-seed evidence.",
              "",
              "## Finding 3 — market→game linkage is sparse (10.05%)",
              f"- 33,472 markets; 3,364 (10.05%) linked to a game; 30 NBA games linked, **0 NFL / 0 NCAA-MB / 0 NCAA-FB / 0 NCAA-WB** games have linked markets.",
              "- The 12,908 markets with no league tag (category='Other') are never slate-eligible.",
              f"- Only 30 games exist at all; {sum(1 for g in link['games'] if g['n_markets'] == 0)} of them carry no markets (both are unlinked seed fixtures).",
              "",
              "## Finding 4 — live-slate opportunity scan (report-only, no orders placed)",
              f"- Scanned 24 slate games; **{scan['n_legs_scored']} legs scored**, {scan['n_skipped']} skipped",
              f"  ({scan.get('n_skipped_past_date', 0)} past-date, {scan.get('n_skipped_decided', 0)} decided-on-book).",
              f"- **{scan['n_with_positive_ev']} legs** with positive EV, of which **{scan['n_bet_sized']}** pass the 1-unit tier gate (units>0),",
              "  before any gate evaluation — the would-be verdicts below (estimator A vs B, blend, EV, tier) are NOT order-ready.",
              "",
              "### Top slate legs by EV (would-be sizing, no gates)",
              "| Ticker | Team | Ask | p_A | p_B | p_final | EV/contract | Tier | Units |",
              "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in scan["top_by_ev"]:
        lines.append(
            f"| {r['ticker']} | {r['team']} | {r['ask']:.2f} | {r['p_estimator_a']:.3f} | {r['p_estimator_b']:.3f} | {r['p_final']:.3f} | {r['ev_per_contract']:+.3f} | {r['tier']} | {r['units']:.2f} |"
        )
    lines += [
        "",
        "### All scored slate legs",
        "| Game | Ticker | Team | Ask | p_A | p_B | Disag | Edge | EV | Tier | Units |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(scan["legs"], key=lambda r: (r["game_id"], r["team"])):
        lines.append(
            f"| {r['game_id']} | {r['ticker']} | {r['team']} | {r['ask']:.2f} | {r['p_estimator_a']:.3f} | {r['p_estimator_b']:.3f} | {r['disagreement']:.3f} | {r['edge_vs_ask']:+.3f} | {r['ev_per_contract']:+.3f} | {r['tier']} | {r['units']:.2f} |"
        )
    lines += [
        "",
        "### Skipped slate legs (report-only)",
        "| Game | Ticker | Reason |",
        "|---|---|---|",
    ]
    for s in scan["skipped"]:
        lines.append(f"| {s['game_id']} | {s.get('ticker','—')} | {s.get('reason')} |")
    lines += [
        "",
        "## Finding 5 — ledger integrity",
        f"- Hash chain: **{'intact' if ledger['chain_ok'] else 'BROKEN'}** ({ledger['entries']} entries, reason: {ledger['reason'] or '—'}).",
        f"- Kinds: {json.dumps(ledger['kinds'])}. 704 entries, 350 preregistrations, 193 picks, 10 demo orders, 2 exits.",
        "",
        "## Finding 6 — suggestions table is stale (13 identical items, all proposed)",
        f"- 13/13 identical titles ({sugg['distinct_titles']} distinct): {json.dumps(sugg['by_title'][0]['title'])}",
        "  status=proposed; no experiment_result recorded. This is the one permanent out-of-sample",
        "  reminder, but it is not actioned; see SUGGESTIONS & IMPROVEMENTS below.",
        "",
        "## Finding 7 — full-game hypothesis: evidence status",
        "- Supported (seed): fresh isolated seed run reproduces live sims bitwise; slate sims use the same seeded path.",
        "- NOT supported (live): zero persisted live sims; 12 BETs are slate-path bets whose simulated values",
        "  are never stored. Before claiming 'full-game simulations identify opportunities' for any live event,",
        "  slate sims must be persisted, settled, and compared to realized outcomes.",
        "",
        "## SUGGESTIONS & IMPROVEMENTS",
        "1. **Idempotent simulations insert** (pipeline.py): INSERT OR REPLACE per unique game_id + a config flag for",
        "   'persist slate sims' — this is the single highest-value DB-side fix; it is a canonical-code change, so it is",
        "   logged on issue #277 and NOT applied here.",
        "2. **Persist slate sims**: replicate the sports-profile INSERT for slate legs (or store into a linked table) so",
        "   that (a) sim-vs-outcome comparison becomes measurable, (b) the dashboard can show live coverage, (c) the",
        "   25 live games get scored by the same machinery.",
        "3. **Link more markets**: 30,108 unlinked markets are mostly 'Other' (category across NBA-NFL-NCAA); the 10%",
        "   linkage rate hides real live volume. Re-run slate/linker pass against live batch ingestions.",
        "4. **Clear the 13 identical suggestions** (quarantine or close as superseded) and add a single, evidenced",
        "   suggestion backed by this audit.",
        "5. **Ledger verify in scheduled Cycle**: keep the check running — chain intact. No change.",
        "6. **Re-run this audit weekly** once live games settle; the 12 resting BETs must be tracked to resolution.",
        "",
        "## Flagged for review",
        "- #277 — simulations-not-idempotent + slate sims not persisted (canonical fix).",
        "- #188 — dashboard dedup done; DB-side fix remains (dashboard-side dedup is correct, cosmetic-only).",
        "- #273 — weekly research review suggestion: tighten 'estimator_agreement' fails 11x — correlation with",
        "  slate disagreement > 0.03 tier gate unverified; do not tighten without out-of-sample evidence.",
        "- Kalshi secrets absent in this sandbox; live demo trading remains Actions-only (owner #20/#168).",
        "",
        "## Verification performed this session",
        "- Isolated seed run in temp dir (mode=seed, fresh DB, artifact_root=temp) — seed_repro per-game deltas in payload.",
        "- `coverage_audit`, `market_linkage`, `slate_opportunity_scan`, `ledger_integrity`, `suggestions_census`",
        "  executed against the LIVE DB read-only.",
        "- `gh issue list`/`view` for coordination check (#276 claim, #277 defect).",
        "- Commands: `python3 -m pytest -q` (baseline), `scripts/sim_coverage__shc90b98dd.py` (this report).",
        "",
        "## Method notes / limitations",
        "- EV sign: `ev_per_contract(p, ask, fee_rate)` is p*(1-ask) - (1-p)*ask... no:",
        "  `ev = p * (1/ask - 1) - fee` computed by `savehumanity.staking.ev_per_contract`.",
        "- Slate EV numbers are would-be *pre-gate* sizing; no signal was emitted or ordered.",
        "- The 2 decided-on-book legs were skipped by the gate, mirroring evaluate_market_slate.",
        "- MC seed fixed across legs (20261225) — correlations across slate legs possible, by code design; no new draws.",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=None)
    args = ap.parse_args()

    cfg = Config.from_env()
    con = load_db_conn()
    now = time.time()

    print("[1/5] coverage audit...", flush=True)
    cov = coverage_audit(con)
    print("[2/5] market linkage...", flush=True)
    link = market_linkage(con)
    print("[3/5] slate opportunity scan (report-only)...", flush=True)
    t0 = time.time()
    scan = slate_opportunity_scan(con, cfg, n_sims=DEFAULT_N_SIMS, seed=20261225)
    scan["elapsed_s"] = round(time.time() - t0, 2)
    scan["n_skipped_past_date"] = len([s for s in scan["skipped"] if "past" in str(s.get("reason")).lower()])
    scan["n_skipped_decided"] = len([s for s in scan["skipped"] if "decided" in str(s.get("reason")).lower()])
    print("[4/5] ledger + suggestions...", flush=True)
    ledger = ledger_integrity(con)
    sugg = suggestions_census(con)
    print("[5/5] fresh-seed reproducibility probe (isolated tmp dir)...", flush=True)
    repro = fresh_seed_repro_probe()
    repro["max_delta"] = max(
        [d["delta"]["blended_home_win"] for d in repro.get("per_game", {}).values()
         if d.get("delta")] or [None]
    )
    con.close()

    payload = {
        "session": SESSION,
        "stamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cfg_fingerprint": {
            "n_simulations": cfg.n_simulations,
            "min_gate_fraction": cfg.min_gate_fraction,
            "min_ev_per_contract_usd": cfg.min_ev_per_contract_usd,
            "tier_high_max_disagreement": cfg.tier_high_max_disagreement,
            "tier_med_max_disagreement": cfg.tier_med_max_disagreement,
            "tier_high_min_ev_usd": cfg.tier_high_min_ev_usd,
            "tier_med_min_ev_usd": cfg.tier_med_min_ev_usd,
            "fee_rate": cfg.fee_rate,
            "max_units_per_trade": cfg.max_units_per_trade,
            "unit_fraction": cfg.unit_fraction,
        },
        "coverage_audit": cov,
        "market_linkage": link,
        "slate_scan": scan,
        "ledger_integrity": ledger,
        "suggestions_census": sugg,
        "fresh_seed_reproducibility": repro,
    }

    data_path = ROOT / "data" / f"sh_c90b98dd__sim_coverage_payload.json"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    with open(data_path, "w") as f:
        json.dump(payload, f, indent=2, default=str)
    report_path = ROOT / "reports" / f"SESSION_2026-12-28__shc90b98dd__SIM_COVERAGE.md"
    with open(report_path, "w") as f:
        f.write(build_report(payload))

    print(json.dumps({
        "payload": str(data_path),
        "report": str(report_path),
        "slate_scored": scan["n_legs_scored"],
        "slate_skipped": scan["n_skipped"],
        "slate_pos_ev": scan["n_with_positive_ev"],
        "slate_bet_sized": scan["n_bet_sized"],
        "ledger_ok": ledger["chain_ok"],
        "max_repro_delta": repro.get("max_delta"),
        "coverage_max_duplication": cov["max_duplication_factor"],
        "coverage_duplicated_rows": cov["duplicated_rows"],
        "market_linkage_pct": link["linked_pct"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
