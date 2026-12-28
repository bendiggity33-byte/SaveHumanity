#!/usr/bin/env python3
"""Session arena/b43229d2 (claim #195) — max-execution session report builder.

READ-ONLY against data/savehumanity.db. Computes, from canonical-module
helpers (never hand-rolled money math):
  * every-trade table with entry/exit reasoning (the main-focus report core)
  * best-trade / best-event-type rankings (realized = settled + exited,
    synthetic fixtures excluded per #108)
  * gate ablation (pass rate per gate over all evaluated signals)
  * 1-unit confidence standardization re-priced on the LATEST signal per
    ticker (canonical staking.confidence_tier_units; Kelly cross-check only)
  * time x price census (ticks, >=$0.10 moves, news-attribution status)
  * weather revision census
  * open questions (deep_analysis) + flagged limitations

Writes reports/SESSION_2026-12-28__shb43229d2__MAXEXEC.md and
data/shb43229d2__session_payload.json. No network, no trades, no DB writes.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from savehumanity.config import Config  # noqa: E402
from savehumanity.db import rows  # noqa: E402
from savehumanity.reports import _category_ranking, _trade_stats  # noqa: E402
from savehumanity.staking import confidence_tier_units  # noqa: E402
from savehumanity.deep_analysis import build_payload as deep_build_payload  # noqa: E402

DB = ROOT / "data" / "savehumanity.db"
REPORT = ROOT / "reports" / "SESSION_2026-12-28__shb43229d2__MAXEXEC.md"
PAYLOAD = ROOT / "data" / "shb43229d2__session_payload.json"


def _table(headers, data):
    if not data:
        return "_No rows._\n"
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in data:
        out.append("| " + " | ".join(str(x).replace("|", "/") for x in r) + " |")
    return "\n".join(out) + "\n"


def main() -> int:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cfg = Config()
    payload: dict = {"session": "arena/b43229d2-savehumanity", "claim_issue": 195}

    census = {}
    for t in ("games", "simulations", "signals", "validation_gates", "trades",
              "price_ticks", "price_moves", "markets", "ledger", "injuries",
              "injury_diffs", "weather_revisions", "weather_actuals",
              "market_resolutions", "preregistrations"):
        try:
            census[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        except Exception as e:  # noqa: BLE001
            census[t] = f"ERR {e}"
    payload["census"] = census

    stats = _trade_stats(conn)
    payload["trade_stats"] = {k: v for k, v in stats.items() if k != "synthetic_excluded"}
    cat_rank = _category_ranking(conn)
    payload["category_ranking"] = cat_rank

    trades = rows(conn, "SELECT * FROM trades ORDER BY id")
    payload["trades"] = [
        {k: t[k] for k in ("id", "ticker", "side", "contracts", "price_usd", "units",
                           "strategy_id", "category", "league", "status", "outcome",
                           "pnl_usd", "kalshi_order_id")} for t in trades]

    # Gate ablation over every evaluated signal.
    ablation = rows(conn,
                    "SELECT gate_name, COUNT(*) n, SUM(passed) passed FROM validation_gates"
                    " GROUP BY gate_name ORDER BY gate_name")
    for a in ablation:
        a["pass_rate_pct"] = round(100.0 * a["passed"] / a["n"], 1) if a["n"] else 0.0
    payload["gate_ablation"] = ablation
    payload["signals_by_decision"] = rows(
        conn, "SELECT decision, COUNT(*) n FROM signals GROUP BY decision")

    # 1-unit standardization on latest signal per ticker.
    latest = rows(conn, "SELECT * FROM signals ORDER BY id DESC")
    seen, tiers = set(), []
    # latest disagreement per game (first seen in DESC order wins)
    latest_dis: dict = {}
    for r in rows(conn, "SELECT game_id, disagreement FROM simulations ORDER BY id DESC"):
        latest_dis.setdefault(r["game_id"], r["disagreement"])
    for s in latest:
        key = (s["ticker"], s["side"])
        if not s["ticker"] or key in seen:
            continue
        seen.add(key)
        dis = latest_dis.get(s["game_id"])  # None when no simulation exists for the game
        if s["model_prob"] is None or s["price_usd"] is None:
            continue
        tier = confidence_tier_units(
            p_final=float(s["model_prob"]), price_usd=float(s["price_usd"]),
            disagreement=float(dis) if dis is not None else 9.99, cfg=cfg)
        tiers.append({"ticker": s["ticker"], "game_id": s["game_id"], "side": s["side"],
                      "decision": s["decision"], "model_prob": s["model_prob"],
                      "price_usd": s["price_usd"], "disagreement": dis,
                      "tier": tier["tier"], "units": tier["units"],
                      "kelly_crosscheck": round(tier.get("kelly") or 0.0, 4)})
    payload["latest_signal_staking"] = tiers

    tp = {
        "ticks": census.get("price_ticks"),
        "moves_ge_010": census.get("price_moves"),
        "moves_by_news_status": rows(conn, "SELECT news_status, COUNT(*) n FROM price_moves"
                                           " GROUP BY news_status ORDER BY n DESC"),
        "tickers_with_ticks": conn.execute(
            "SELECT COUNT(DISTINCT ticker) FROM price_ticks").fetchone()[0],
        "resolutions_by_result": rows(conn, "SELECT result, COUNT(*) n FROM market_resolutions"
                                            " GROUP BY result"),
    }
    payload["time_price"] = tp

    payload["weather_revisions"] = rows(
        conn, "SELECT ticker, forecast_value, source, ts FROM weather_revisions ORDER BY ts DESC LIMIT 30")

    # Deep-analysis payload (calibration, coverage, questions) — read-only.
    try:
        deep = deep_build_payload(DB, cfg)
        payload["deep_time_price"] = deep.get("time_price")
        payload["deep_calibration"] = deep.get("calibration")
        payload["deep_category_coverage"] = deep.get("category_coverage")
        payload["open_questions"] = deep.get("open_questions")
    except Exception as e:  # noqa: BLE001
        payload["deep_error"] = str(e)

    # Duplicate-simulation census (the #188 evidence, derived live).
    payload["sim_rows_per_game_top"] = rows(
        conn, "SELECT game_id, COUNT(*) n FROM simulations GROUP BY game_id ORDER BY n DESC LIMIT 10")

    conn.close()
    PAYLOAD.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")

    L = ["# SESSION 2026-12-28 — arena/b43229d2 · MAXEXEC report (claim #195)",
         "",
         "> Generated by `scripts/maxexec_report__shb43229d2.py` (read-only DB). "
         "Kalshi **DEMO only**. Numbers below are computed by canonical helpers "
         "(`reports._trade_stats`, `_category_ranking`, `staking.confidence_tier_units`, "
         "`deep_analysis.build_payload`) over `data/savehumanity.db` at generation time — "
         "re-run the script to refresh. Payload: `data/shb43229d2__session_payload.json`.",
         "",
         "## DB census (live archive counts)", _table(["Table", "Rows"], sorted(census.items())),
         "## Portfolio — realized performance (settled + exited; synthetic excluded #108)",
         f"- Settled: {stats['settled']} · PnL ${stats['pnl']:.2f} · ROI {stats['roi_pct']:.1f}% · "
         f"win rate {stats['win_rate']:.1%}",
         f"- Exited (closed by rule): {stats['exited']} · Realized n={stats['realized_n']} · "
         f"PnL ${stats['realized_pnl']:.2f} · ROI {stats['realized_roi_pct']:.1f}% · Open: {stats['open']}",
         "",
         "## Ranking — best event types (realized ROI; n<5 flagged unreliable)",
         _table(["Category", "n", "Wins", "Exited", "PnL $", "Cost $", "ROI %", "Win rate", "Reliable"],
                [[c["category"], c["n"], c["wins"], c["exited"], round(c["pnl"], 2),
                  round(c["cost"], 2), round(c["roi_pct"], 1), round(c["win_rate"], 3), c["reliable"]]
                 for c in cat_rank]),
         "## Every trade (entry reasoning on file in DB `entry_reason`; exit reasoning logged per cycle)",
         _table(["ID", "Ticker", "Side", "Qty", "Price $", "Units", "Strategy", "Category", "Status", "Outcome", "PnL $"],
                [[t["id"], t["ticker"], t["side"], t["contracts"], t["price_usd"], t["units"],
                  t["strategy_id"], t["category"], t["status"], t["outcome"] or "—",
                  t["pnl_usd"] if t["pnl_usd"] is not None else "—"] for t in trades]),
         "## Signals by decision", _table(["Decision", "n"], [[r["decision"], r["n"]] for r in payload["signals_by_decision"]]),
         "## Gate ablation — pass rate per gate (all evaluated signals; rejections are research data)",
         _table(["Gate", "n", "Passed", "Pass %"], [[a["gate_name"], a["n"], a["passed"], a["pass_rate_pct"]] for a in ablation]),
         "## 1-unit confidence standardization — LATEST signal per ticker re-priced",
         "Ladder: High 1.00u (disagreement ≤0.03 & EV≥$0.05) · Medium 0.50u (≤0.08 & EV≥$0.02) · "
         "Low 0.25u (EV>0) · None 0u. Kelly is a logged cross-check only and never sizes above 1 unit. "
         "Unknown disagreement (no simulation for the game) is priced as 9.99 → can earn at most Low.",
         _table(["Ticker", "Decision", "Model p", "Price $", "Disagree", "Tier", "Units", "Kelly x-check"],
                [[t["ticker"], t["decision"], t["model_prob"], t["price_usd"],
                  t["disagreement"] if t["disagreement"] is not None else "—",
                  t["tier"], t["units"], t["kelly_crosscheck"]] for t in tiers]),
         "## Time × price census",
         f"- Ticks stored: {tp['ticks']} across {tp['tickers_with_ticks']} tickers · "
         f"≥$0.10 moves flagged: {tp['moves_ge_010']}",
         _table(["News status", "Moves"], [[r["news_status"], r["n"]] for r in tp["moves_by_news_status"]]),
         _table(["Resolution result", "n"], [[r["result"], r["n"]] for r in tp["resolutions_by_result"]]),
         "## Weather revisions (latest 30; forecast-vs-actual event study in reports/WEATHER_RESEARCH.md)",
         "**FLAGGED:** every weather_revisions row currently in the canonical DB has source `SEED_SYNTHETIC` — no live NWS revision has been persisted yet, so no live forecast-revision price study is possible from this table until a live cycle runs in Actions.",
         _table(["Ticker", "Forecast", "Source", "Epoch ts"], [[r["ticker"], r["forecast_value"], r["source"], r["ts"]] for r in payload["weather_revisions"]]),
         "## Duplicate-simulation evidence behind defect #188 (rows per game, top 10)",
         _table(["Game", "Sim rows"], [[r["game_id"], r["n"]] for r in payload["sim_rows_per_game_top"]]),
         ]
    qs = payload.get("open_questions") or []
    L.append("## Open questions that would most increase performance (from deep_analysis)")
    if qs:
        for q in qs:
            L.append(f"- {q.get('question', q) if isinstance(q, dict) else q}")
    else:
        L.append("- (none emitted; see reports/OPEN_QUESTIONS.md)")
    L += ["",
          "## This session's changes (claim #195)",
          "1. **#188 dashboard dedup** — `savehumanity/dashboard.py`: latest simulation per game and "
          "latest signal per (ticker, side, strategy) only; all-history totals printed honestly. "
          "Regression tests: `tests/test_dashboard_dedup_ledger_export__shb43229d2.py`.",
          "2. **#182 persistence** — canonical workflow commit step rewritten: fresh whole-file commit "
          "on latest origin (never rebase the binary DB) + TEXT-ONLY fallback commit + DB uploaded "
          "as workflow artifact + read-only demo-order reconcile step + `ledger.export_ledger_jsonl` "
          "text mirror of the hash chain. NOTE: run 52013461482 itself still needs a human/Actions "
          "reconcile of Kalshi DEMO orders vs DB before any live re-dispatch — this session did NOT "
          "dispatch live mode.",
          "3. **Brittle-test repair** — exact-count assertions on the live append-only archives "
          "replaced with invariants (counts now move 17↔27 records, 1→12 settled trades by design).",
          "4. **Registry regeneration** — `file_registry.json` rebuilt (repo-relative SHA-256 registry).",
          "",
          "## Live-environment findings this session (honest, sandbox-bounded)",
          "- Kalshi DEMO auth-check: `authenticated: false` — `KALSHI_KEY_ID`/`KALSHI_PRIVATE_KEY` are "
          "NOT present in this sandbox (they belong in GitHub Actions secrets; `gh secret list` → 403 "
          "for this token). Pipeline degrades gracefully and logs; no order path poisons.",
          "- Egress from this sandbox to `external-api.demo.kalshi.co`, `cdn.nba.com` → TLS EOF "
          "(blocked); `api.github.com` reachable. Live verification therefore belongs to the "
          "read-only Actions auth-check workflow — a sibling run (`Kalshi Demo Auth Check (read-only)`) "
          "completed success on 2026-12-28, consistent with secrets being configured at repo level.",
          "- Other parallel sessions were active on this repo during this session "
          "(arena/bd51306d, arena/3c53ee4a, arena/e2f2e383) — scopes kept non-overlapping per claim #195.",
          "",
          "## Limitations & flagged for review",
          "- #182 reconciliation of run 52013461482 remains OPEN (needs Actions UI + Kalshi DEMO "
          "portfolio read with secrets). The code path that lost artifacts is fixed; the historical "
          "unknown-orders question is not retroactively answerable from this sandbox.",
          "- Canonical DB remains a tracked binary (13MB) — now safe from rebase loss, but text "
          "exports (`data/ledger_export.jsonl`) are the durable audit mirror.",
          "- ~73 workflows accumulated from parallel sessions; consolidation owned by other claims "
          "(#71 lineage) — untouched here except the canonical cycle file.",
          "- Realized n is small (see census): ROI rankings are directional, not statistically "
          "reliable until settled n grows; every ranking row carries its n and a reliability flag.",
          ]
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {REPORT} and {PAYLOAD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
