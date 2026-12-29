"""ROI analysis, one page anyone can read — and one command anyone can re-run.

Session arena/6cae3694-savehumanity ("Kalshi github 4.0"). The standing
directive asks to (a) make the ROI analysis simple to understand, (b) make
the results reproducible end-to-end, and (c) rank the best signals by ROI.

This module is the single front door. It is deliberately boring:

* It only READS the committed databases (``mode=ro``). It never writes to
  them, never places orders, never touches the network.
* Every number in ``reports/ROI_ANALYSIS.md`` is computed here from
  ``data/savehumanity.db`` (+ ``data/savehumanity.sqlite3`` for the ESPN
  finals fallback). Nothing is copied by hand.
* The run emits a content-addressed payload (``data/roi_rankings__*.json``)
  whose ``payload_sha256`` fingerprints every number in the report.
  ``--check`` recomputes everything and fails loudly if the committed
  artifacts drifted from the committed databases — that is the
  reproducibility gate, and it is wired into CI
  (``.github/workflows/roi-reproduce__sh6cae3694.yml``).
* Fees use the project's frozen ASSUMED rate (7% of price*(1-price) per
  contract). It is labeled ASSUMED everywhere it appears.

Honesty rules (same as the settlement replay it builds on):

* REALIZED numbers come only from actual outcomes: actual demo trades
  (recorded PnL) or hold-to-settlement replay of signals against verified
  resolutions/finals.
* MODEL-IMPLIED numbers (frozen model probabilities) are hypotheses, not
  profit, and are linked to — never blended with — realized numbers.
* The settled sample spans a limited number of distinct games; configs were
  searched over a grid. No configuration here is promotable at this sample
  size. See the report's honesty notes.

CLI (the one command):

    python3 -m savehumanity.roi_rank__sh6cae3694            # regenerate everything
    python3 -m savehumanity.roi_rank__sh6cae3694 --check    # verify committed artifacts match
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sqlite3
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

from .config import Config
from .gate_tournament import load_signals, signal_qualifies
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    frozen_grid,
    resolve_signal,
    stake_bet,
    summarize_bets,
)
from .validation import canonical_gate_key

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_FINALS = ROOT / "data" / "savehumanity.sqlite3"
DEFAULT_MD = ROOT / "reports" / "ROI_ANALYSIS.md"
DEFAULT_CSV = ROOT / "data" / "signal_roi_rankings__sh6cae3694.csv"
DEFAULT_JSON = ROOT / "data" / "roi_rankings__sh6cae3694.json"
DEFAULT_HISTORY = ROOT / "data" / "roi_history__b6306190.jsonl"

# Fingerprint contract (same vocabulary as savehumanity/signal_roi.py):
#   input_fingerprint  — the rows the analysis consumed (settled signals with
#                        their resolution evidence, recorded demo trades, counts).
#                        Changes only when consumed data changes.
#   result_fingerprint — every number the analysis produced. Changes when the
#                        data OR the code/assumptions change.
#   payload_sha256     — hash of the two above; the single pass/fail value.
# Raw file hashes and paths are RECORDED for audit but are NOT fingerprinted:
# the live DB is rewritten by automation (new price ticks, ledger rows) and a
# byte hash would fail although no ROI number moved (see FLAGGED-REVIEW).
INPUT_KEYS = ("settled_signals", "demo_trades", "counts")
INFORMATIONAL_KEYS = ("ran_at_epoch", "ran_at_iso", "db_path", "db_sha256",
                      "finals_path", "finals_sha256")
FINGERPRINT_KEYS = ("input_fingerprint", "result_fingerprint", "payload_sha256")
FINGERPRINT_CONTRACT = ("input_fingerprint = rows consumed; result_fingerprint = numbers "
                        "produced; payload_sha256 = hash of both (pass/fail). Raw DB/finals "
                        "file hashes are informational and excluded.")

FEE_RATE = 0.07  # ASSUMED (project frozen assumption); labeled in outputs


# ---------------------------------------------------------------------------
# small pure helpers
# ---------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical_sha(obj) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def payload_fingerprints(payload: dict) -> dict:
    """Input / result / combined fingerprints (see the contract above).

    * ``input_fingerprint``  hashes ``INPUT_KEYS`` — what was consumed.
    * ``result_fingerprint`` hashes every other non-informational key.
    * ``payload_sha256``     hashes both.

    Wall-clock fields and raw file hashes are excluded everywhere, so two runs
    over the same consumed rows give identical fingerprints, and an unrelated
    DB write (new price ticks, ledger rows) does not flip the check.
    """
    excluded = set(INFORMATIONAL_KEYS) | set(FINGERPRINT_KEYS)
    inputs = {k: payload[k] for k in INPUT_KEYS if k in payload}
    results = {k: v for k, v in payload.items()
               if k not in excluded and k not in INPUT_KEYS}
    input_fp = _canonical_sha(inputs)
    result_fp = _canonical_sha(results)
    return {"input_fingerprint": input_fp,
            "result_fingerprint": result_fp,
            "payload_sha256": _canonical_sha({"input": input_fp, "result": result_fp})}


def payload_fingerprint(payload: dict) -> str:
    """Single combined fingerprint (``payload_sha256``)."""
    return payload_fingerprints(payload)["payload_sha256"]


def _rel(path) -> str:
    """Repo-relative path when inside the repo, else the path as given (never raises)."""
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def roi_pct(net_pnl: float, cost: float) -> float | None:
    """Net ROI on deployed capital, in percent. None when nothing was staked."""
    if cost is None or cost <= 0:
        return None
    return round(100.0 * net_pnl / cost, 2)


def iso_day(ts) -> str:
    if ts is None:
        return "????-??-??"
    try:
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError, OverflowError, OSError):
        return "????-??-??"


def _fmt_pct(v, digits: int = 1) -> str:
    return "n/a" if v is None else f"{v:+.{digits}f}%"


def _fmt_usd(v, digits: int = 2) -> str:
    return "n/a" if v is None else f"${v:+.{digits}f}"


def _fmt_plain_usd(v, digits: int = 2) -> str:
    return "n/a" if v is None else f"${v:.{digits}f}"


def gates_passed(sig: dict) -> int:
    return sum(1 for k, v in (sig.get("gates") or {}).items() if v)


def ladder_rows(signals: list[dict], base: Config) -> list[dict]:
    """Replay the real 1-unit staking ladder on every settled signal.

    Returns one row per settled signal (plus the counterfactual stake the
    ladder would have assigned), sorted best-ROI-first with $ PnL as the
    tie-break. Rows with zero assigned contracts are kept, flagged, and
    ranked last — silently dropping them would inflate the leaderboard.
    """
    rows = []
    for sig in signals:
        win = bool(sig.get("win"))
        bet = stake_bet(sig, win, base)
        px = float(sig["price_usd"])
        fee_pc = fee_per_contract(px, base.fee_rate)
        one_gross = (1.0 if win else 0.0) - px
        one_net = one_gross - fee_pc
        row = {
            "signal_id": sig.get("id"),
            "ts": sig.get("ts"),
            "date": iso_day(sig.get("ts")),
            "ticker": sig.get("ticker"),
            "strategy_id": sig.get("strategy_id"),
            "side": (sig.get("side") or "yes").lower(),
            "decision": sig.get("decision"),
            "model_prob": round(float(sig["model_prob"]), 4)
            if sig.get("model_prob") is not None else None,
            "price_usd": px,
            "win": win,
            "source": sig.get("source"),
            "gates_passed": gates_passed(sig),
            # 1-contract baseline
            "one_contract_net_usd": round(one_net, 4),
            "one_contract_roi_pct": roi_pct(one_net, px),
            # ladder replay (what the system would have staked)
            "ladder": None,
        }
        if bet is not None:
            cost = float(bet["cost_usd"])
            net = float(bet["net_pnl_usd"])
            row["ladder"] = {
                "contracts": bet["contracts"],
                "units": bet["units"],
                "tier": bet["tier"],
                "limit_price_usd": bet["price"],
                "cost_usd": round(cost, 4),
                "gross_pnl_usd": round(float(bet["gross_pnl_usd"]), 4),
                "fee_usd": round(float(bet["fee_usd"]), 4),
                "net_pnl_usd": round(net, 4),
                "roi_pct": roi_pct(net, cost),
            }
        rows.append(row)
    rows.sort(key=lambda r: (
        r["ladder"] is None,                       # unstaked rows last
        -(r["ladder"]["roi_pct"] if r["ladder"] and r["ladder"]["roi_pct"] is not None else -1e18),
        -(r["ladder"]["net_pnl_usd"] if r["ladder"] else -1e18),
        r["signal_id"] or 0))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def dedup_best_per_ticker(rows: list[dict]) -> list[dict]:
    """First (best-ROI) ladder row per ticker — duplicate emissions of the
    same event across cycles do not count twice."""
    seen, out = set(), []
    for r in rows:
        t = r["ticker"]
        if t in seen:
            continue
        seen.add(t)
        out.append(r)
    return out


def trade_counterfactuals(conn, ctx, sources, base: Config) -> list[dict]:
    """Actual demo trades: recorded exit PnL vs hold-to-settlement replay
    (counterfactual, at recorded entry price/contracts; fee ASSUMED)."""
    signal_game = {r["id"]: r["game_id"] for r in conn.execute(
        "SELECT id, game_id FROM signals").fetchall()}
    out = []
    for t in conn.execute("SELECT * FROM trades ORDER BY id").fetchall():
        t = dict(t)
        row = {"trade_id": t["id"], "ticker": t["ticker"], "side": t["side"],
               "contracts": t["contracts"], "price_usd": t["price_usd"],
               "status": t["status"], "strategy_id": t["strategy_id"],
               "recorded_pnl_usd": t["pnl_usd"],
               "placed_at": t["placed_at"], "placed_day": iso_day(t["placed_at"]),
               "hold_net_usd": None, "hold_status": "unresolved"}
        ref = {"ticker": t["ticker"], "side": t["side"], "ts": t["placed_at"],
               "game_id": signal_game.get(t.get("signal_id"))
               or ctx.get("markets", {}).get(t["ticker"], {}).get("game_id")}
        status, detail = resolve_signal(ref, ctx, sources=sources,
                                        seed_exclude=False)
        if status == "settled":
            n = int(t["contracts"] or 0)
            px = float(t["price_usd"])
            win = bool(detail["win"])
            gross = n * ((1.0 if win else 0.0) - px)
            fee = n * fee_per_contract(px, base.fee_rate)
            row["hold_net_usd"] = round(gross - fee, 2)
            row["hold_status"] = "settled:" + str(detail.get("source"))
            row["hold_win"] = win
        else:
            row["hold_status"] = status
        out.append(row)
    return out


def _slice_stats(rows: list[dict]) -> dict:
    """Aggregate a list of settled-signal rows (ladder replay)."""
    staked = [r for r in rows if r["ladder"]]
    cost = sum(r["ladder"]["cost_usd"] for r in staked)
    net = sum(r["ladder"]["net_pnl_usd"] for r in staked)
    wins = sum(1 for r in rows if r["win"])
    return {"n": len(rows), "staked": len(staked),
            "win_rate": round(wins / len(rows), 4) if rows else None,
            "cost_usd": round(cost, 2), "net_pnl_usd": round(net, 2),
            "roi_pct": roi_pct(net, cost)}


def _group_by(rows: list[dict], keyfn) -> list[tuple[str, list[dict]]]:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(str(keyfn(r)), []).append(r)
    return sorted(groups.items(), key=lambda kv: (-sum(
        (x["ladder"]["net_pnl_usd"] if x["ladder"] else 0.0) for x in kv[1]), kv[0]))


def compute(db_path: Path, finals_path: Path | None, base: Config | None = None) -> dict:
    """Recompute every number from scratch (read-only)."""
    base = base or Config()
    db_sha = _sha256_file(db_path) if db_path.exists() else None
    finals_sha = (_sha256_file(finals_path)
                  if finals_path and Path(finals_path).exists() else None)
    sources = ("resolutions", "finals")

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        ctx = build_settlement_index(conn, finals_path, want_finals=True)
        markets = {r["ticker"]: dict(r) for r in conn.execute(
            "SELECT ticker, category, league FROM markets").fetchall()}
        gate_names = {r["signal_id"]: [] for r in conn.execute(
            "SELECT DISTINCT signal_id FROM validation_gates").fetchall()}
        for r in conn.execute(
                "SELECT signal_id, gate_name, passed FROM validation_gates").fetchall():
            gate_names.setdefault(r["signal_id"], []).append(
                (canonical_gate_key(r["gate_name"]), bool(r["passed"])))
        trades = trade_counterfactuals(conn, ctx, sources, base)
    finally:
        conn.close()

    settled, counts = [], {"signals_total": len(signals)}
    wins = 0
    settle_ts_by_id: dict[int, float] = {}
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=sources,
                                        seed_exclude=True)
        if status == "settled" and not (
                sig.get("price_usd") is not None
                and 0.0 < float(sig["price_usd"]) < 1.0):
            status, detail = "bad_price", {}
        counts[status] = counts.get(status, 0) + 1
        if status != "settled":
            continue
        item = dict(sig)
        item.update(detail)
        if detail.get("evidence_ts") is not None:
            settle_ts_by_id[sig["id"]] = float(detail["evidence_ts"])
        settled.append(item)
        wins += 1 if item["win"] else 0
    counts["settled"] = len(settled)

    signal_category = {}
    for s in settled:
        m = markets.get(s.get("ticker") or "")
        signal_category[s["id"]] = (m or {}).get("category") or "unknown"

    rows = ladder_rows(settled, base)
    for r in rows:
        r["category"] = signal_category.get(r["signal_id"], "unknown")

    bet_rows = [r for r in rows if r["decision"] == "BET"]
    settled_bet = _slice_stats(bet_rows)
    settled_all = _slice_stats(rows)
    dedup = dedup_best_per_ticker([r for r in rows if r["ladder"]])
    dedup_bet = dedup_best_per_ticker([r for r in bet_rows if r["ladder"]])

    ladder_all_net = sum(r["ladder"]["net_pnl_usd"] for r in rows if r["ladder"])
    ladder_all_cost = sum(r["ladder"]["cost_usd"] for r in rows if r["ladder"])
    one_contract_net = sum(r["one_contract_net_usd"] for r in rows)
    distinct_games = len({s.get("game_id") for s in settled if s.get("game_id")})
    distinct_tickers = len({s.get("ticker") for s in settled if s.get("ticker")})

    # frozen 144-config grid, realized settlement (same helpers as the
    # frozen replay; reused, not re-derived, so the two agree)
    ts_all = sorted(float(s["ts"]) for s in settled if s.get("ts") is not None)
    median_ts = statistics.median(ts_all) if ts_all else None

    def _ladder_bets(rows_in):
        bets, skipped = [], 0
        for r in rows_in:
            b = stake_bet(r, bool(r["win"]), base)
            if b is None:
                skipped += 1
            else:
                bets.append(b)
        return bets, skipped

    grid_rows = []
    for cfg in frozen_grid():
        part = [s for s in settled if signal_qualifies(s, cfg)]
        bets, skipped = _ladder_bets(part)
        summ = summarize_bets(bets, median_ts, settle_ts_by_id)
        summ.update({"config": cfg.name,
                     "skipped_no_contracts": skipped})
        grid_rows.append(summ)

    def _grid_key(r):
        return (0 if r["stable"] else 1, -(r["total_net_pnl_usd"] or 0.0),
                -(r["n_bets"] or 0))

    grid_ranked = sorted([g for g in grid_rows if g["n_bets"] > 0], key=_grid_key)
    n_stable = sum(1 for g in grid_rows if g["stable"])
    n_net_positive = sum(1 for g in grid_rows if (g["total_net_pnl_usd"] or 0) > 0)
    alpha = 0.05 / 144
    n_bonf = sum(1 for g in grid_rows
                 if g["p_value"] is not None and g["p_value"] < alpha)

    # slices of the settled set (ladder replay economics + raw win rate)
    by_gates = [(f"{k}/10", _slice_stats(v)) for k, v in _group_by(
        rows, lambda r: r["gates_passed"])]
    by_category = [(k, _slice_stats(v)) for k, v in _group_by(
        rows, lambda r: r["category"])]
    by_side = [(k, _slice_stats(v)) for k, v in _group_by(
        rows, lambda r: r["side"])]
    by_decision = [(k, _slice_stats(v)) for k, v in _group_by(
        rows, lambda r: r["decision"])]
    by_strategy = [(k, _slice_stats(v)) for k, v in _group_by(
        rows, lambda r: r["strategy_id"])]

    # recorded demo trades: headline realized numbers
    recorded = [t for t in trades
                if t["status"] in ("settled", "closed") and t["recorded_pnl_usd"] is not None]
    rec_cost = sum((t["contracts"] or 0) * (t["price_usd"] or 0) for t in recorded)
    rec_pnl = sum(t["recorded_pnl_usd"] for t in recorded)
    hold = [t for t in trades if t["hold_net_usd"] is not None]
    hold_net = sum(t["hold_net_usd"] for t in hold)
    hold_wins = sum(1 for t in hold if t.get("hold_win"))

    payload = {
        "report": "ROI_ANALYSIS",
        "generator": "savehumanity.roi_rank__sh6cae3694",
        "spec_note": ("content-addressed; --check recomputes from the committed "
                      "databases and compares payload_sha256"),
        "ran_at_epoch": time.time(),
        "ran_at_iso": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fee_rate_assumed": FEE_RATE,
        "fee_label": "ASSUMED (price*(1-price) per contract); not verified vs live fee schedule",
        "db_path": _rel(db_path),
        "db_sha256": db_sha,
        "finals_path": _rel(finals_path) if finals_path else None,
        "finals_sha256": finals_sha,
        "sources": list(sources),
        "counts": counts,
        "distinct_settled_games": distinct_games,
        "distinct_settled_tickers": distinct_tickers,
        "wins": wins,
        "headline": {
            "recorded_trades_n": len(recorded),
            "recorded_cost_usd": round(rec_cost, 2),
            "recorded_pnl_usd": round(rec_pnl, 2),
            "recorded_roi_pct": roi_pct(rec_pnl, rec_cost),
            "hold_to_settlement_n": len(hold),
            "hold_to_settlement_wins": hold_wins,
            "hold_to_settlement_net_usd": round(hold_net, 2),
            "stored_bet": _slice_stats(bet_rows) | {
                "n_bets": settled_bet["staked"]},
            "all_settled_ladder": _slice_stats(rows) | {
                "n_bets": settled_all["staked"]},
            "one_contract_net_total_usd": round(one_contract_net, 2),
            "ladder_all_cost_usd": round(ladder_all_cost, 2),
            "ladder_all_net_usd": round(ladder_all_net, 2),
            "ladder_all_roi_pct": roi_pct(ladder_all_net, ladder_all_cost),
        },
        "settled_signals": rows,
        "stored_bet_dedup_per_ticker": _slice_stats(dedup_bet) | {"n_bets": len(dedup_bet)},
        "settled_dedup_per_ticker": _slice_stats(dedup) | {"n_bets": len(dedup)},
        "by_gates_passed": [{"gates": k, **v} for k, v in by_gates],
        "by_category": [{"category": k, **v} for k, v in by_category],
        "by_side": [{"side": k, **v} for k, v in by_side],
        "by_decision": [{"decision": k, **v} for k, v in by_decision],
        "by_strategy": [{"strategy_id": k, **v} for k, v in by_strategy],
        "gate_grid": {
            "n_configs": len(grid_rows),
            "n_with_bets": len(grid_ranked),
            "n_stable": n_stable,
            "n_net_positive": n_net_positive,
            "bonferroni_alpha": alpha,
            "n_bonferroni_significant": n_bonf,
            "top10": [{
                "config": g["config"], "n_bets": g["n_bets"],
                "win_rate": g["win_rate"],
                "net_pnl_usd": g["total_net_pnl_usd"],
                "roi_pct": g["roi_on_cost_net_pct"],
                "max_drawdown_usd": g["max_drawdown_usd"],
                "p_value": g["p_value"], "stable": g["stable"]}
                for g in grid_ranked[:10]],
        },
        "demo_trades": trades,
    }
    payload["fingerprint_contract"] = FINGERPRINT_CONTRACT
    payload.update(payload_fingerprints(payload))
    return payload


# ---------------------------------------------------------------------------
# rendering: CSV / JSON / Markdown
# ---------------------------------------------------------------------------

CSV_COLUMNS = [
    "rank", "signal_id", "date", "ticker", "strategy_id", "category",
    "side", "decision", "gates_passed", "model_prob", "price_usd", "win",
    "source", "contracts", "units", "cost_usd", "net_pnl_usd", "roi_pct",
    "one_contract_net_usd", "one_contract_roi_pct",
]


def render_csv(payload: dict) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for r in payload["settled_signals"]:
        lad = r["ladder"] or {}
        w.writerow([
            r["rank"], r["signal_id"], r["date"], r["ticker"],
            r["strategy_id"], r.get("category"), r["side"], r["decision"],
            r["gates_passed"], r["model_prob"], r["price_usd"],
            1 if r["win"] else 0, r["source"],
            lad.get("contracts"), lad.get("units"),
            lad.get("cost_usd"), lad.get("net_pnl_usd"), lad.get("roi_pct"),
            r["one_contract_net_usd"], r["one_contract_roi_pct"],
        ])
    return buf.getvalue()


def render_json(payload: dict) -> str:
    return json.dumps(payload, indent=2, sort_keys=False, default=str) + "\n"


def _slice_table(rows: list[dict], key_col: str, limit: int | None = None) -> list[str]:
    out = [f"| {key_col} | n | staked | win rate | cost $ | ladder net $ | ladder ROI |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for r in (rows if limit is None else rows[:limit]):
        win = f"{100 * r['win_rate']:.1f}%" if r.get("win_rate") is not None else "n/a"
        out.append(
            f"| `{r[key_col]}` | {r['n']} | {r['staked']} | {win} | "
            f"{r['cost_usd']:.2f} | {r['net_pnl_usd']:+.2f} | {_fmt_pct(r['roi_pct'])} |")
    return out


def render_markdown(payload: dict) -> str:
    h = payload["headline"]
    counts = payload["counts"]
    g = payload["gate_grid"]
    trades = payload["demo_trades"]
    rows = payload["settled_signals"]
    dedup_bet = payload["stored_bet_dedup_per_ticker"]
    dedup_all = payload["settled_dedup_per_ticker"]
    lines: list[str] = []
    A = lines.append

    A("# ROI ANALYSIS — simple, reproducible, ranked by ROI")
    A("")
    A(f"_Generated by `python3 -m savehumanity.roi_rank__sh6cae3694` · run at {payload['ran_at_iso']} · "
      f"DB sha256 `{(payload['db_sha256'] or 'missing')[:16]}…` · "
      f"payload sha256 `{payload['payload_sha256'][:16]}…` · "
      f"sources: Kalshi resolutions (S1) + ESPN/main-DB finals (S2/S3) · "
      f"fee ASSUMED {payload['fee_rate_assumed']}×price×(1−price)._")
    A("")
    A("> **Read this first.** This is the one-page front door to the project's ROI "
      "analysis. Every number below is recomputed from the committed databases by "
      "one command (see **How to reproduce**). Real money is never involved — "
      "Kalshi **demo** only. Where results are not statistically trustworthy, the "
      "report says so in plain words instead of hiding it.")
    A("")
    A("## 0. The 30-second version")
    A("")
    sb = h["stored_bet"]
    al = h["all_settled_ladder"]
    A(f"- **Actual demo trades that are closed with a recorded PnL: "
      f"{h['recorded_trades_n']} trade(s), {_fmt_usd(h['recorded_pnl_usd'])} on "
      f"${h['recorded_cost_usd']:.2f} deployed "
      f"({_fmt_pct(h['recorded_roi_pct'])} ROI).** This is the only number that is "
      f"literally \"profit\". It is small; it means nothing yet.")
    A(f"- **Hold-to-settlement counterfactual on those same trades: "
      f"{_fmt_plain_usd(h['hold_to_settlement_net_usd'])} net over "
      f"{h['hold_to_settlement_n']} resolved trade(s) "
      f"({h['hold_to_settlement_wins']} wins).** (Counterfactual — recorded exits stand as stored.)")
    A(f"- **Signals the system actually emitted as BET, replayed at settlement "
      f"with the real 1-unit staking ladder: {sb['n_bets']} bets, "
      f"{_fmt_usd(sb['net_pnl_usd'])} net on ${sb['cost_usd']:.2f} cost "
      f"({_fmt_pct(sb['roi_pct'])} ROI), {100*(sb['win_rate'] or 0):.1f}% win rate.** "
      f"Statistically indistinguishable from break-even (frozen v2 replay reported "
      f"p≈0.83 at n=10).")
    A(f"- **ALL settled signals replayed through the ladder: {al['n_bets']} bets, "
      f"{_fmt_usd(al['net_pnl_usd'])} net on ${al['cost_usd']:.2f} "
      f"({_fmt_pct(al['roi_pct'])} ROI).** One-contract baseline over the same set: "
      f"{_fmt_usd(h['one_contract_net_total_usd'])} total.")
    A(f"- **Gate-configuration grid (144 frozen configs, realized settlement): "
      f"{g['n_stable']} STABLE, {g['n_net_positive']}/{g['n_with_bets']} with-bets "
      f"configurations net-positive, {g['n_bonferroni_significant']} "
      f"Bonferroni-significant.** No configuration is promotable at this sample size.")
    A(f"- Settled sample: **n={counts.get('settled', 0)} signals across "
      f"{payload['distinct_settled_games']} games / "
      f"{payload['distinct_settled_tickers']} tickers** "
      f"({counts.get('signals_total', 0)} stored signals total; "
      f"{counts.get('seed_excluded', 0)} synthetic seed signals excluded; "
      f"{counts.get('unresolved_no_evidence', 0)} lack evidence).")
    A("")
    A("**Bottom line: nothing here is a discovered edge.** The ranking below tells you "
      "which signals/configs *would have* made money historically; it does not predict "
      "future profit. Treat every ROI figure as a hypothesis until ≥30 distinct settled "
      "games accumulate (see `reports/SETTLEMENT_REPLAY__sh5b82e809.md`).")
    A("")

    A("## 1. Which \"ROI\" are you looking at? (the only confusing part, fixed)")
    A("")
    A("| # | Name | What it means | Trust it? |")
    A("|---|---|---|---|")
    A(f"| R1 | **Recorded demo ROI** | Actual closed Kalshi-demo trades with a stored exit PnL, ROI on deployed capital | Yes — but n={h['recorded_trades_n']}, so it ranks nothing yet |")
    A("| R2 | **Hold-to-settlement counterfactual** | What those same trades would have returned if held to resolution (verified outcomes, ASSUMED fee) | Directionally useful, still small n |")
    A(f"| R3 | **Stored-BET ladder replay ROI** | Settled signals the system would have staked (1-unit confidence ladder), settled at verified outcomes | Best available realized estimate; n={sb['n_bets']} — provisional |")
    A("| R4 | **All-settled ladder replay ROI** | Same replay over *every* settled signal regardless of decision | Diagnostic of the whole signal stream |")
    A("| R5 | **Per-contract baseline** | 1 contract per settled signal, symmetric YES/NO | Diagnostic; ignores staking ladder |")
    A("| R6 | **Model-implied ROI (leaderboard)** | Frozen model probabilities × EV, *no outcomes involved* | **Not profit.** Hypothesis ranking only — see `reports/STRATEGY_LEADERBOARD__sh4b843912.md` |")
    A("")
    A("If you remember one sentence: **R1/R2 are what happened; R3/R4 are what the "
      "system would have done; R6 is what the model hopes.** Never mix them in one table "
      "— this report keeps them separated by construction.")
    A("")

    A("## 2. Headline table (R1–R5, computed from `data/savehumanity.db`)")
    A("")
    A("| Metric | n | Wins | Cost $ | Net $ | ROI |")
    A("|---|---:|---:|---:|---:|---:|")
    A(f"| R1 recorded demo trades (closed, PnL stored) | {h['recorded_trades_n']} | — | "
      f"{h['recorded_cost_usd']:.2f} | {h['recorded_pnl_usd']:+.2f} | {_fmt_pct(h['recorded_roi_pct'])} |")
    A(f"| R2 hold-to-settlement counterfactual (resolved trades) | {h['hold_to_settlement_n']} | "
      f"{h['hold_to_settlement_wins']} | — | {h['hold_to_settlement_net_usd']:+.2f} | see note† |")
    A(f"| R3 stored-BET ladder replay | {sb['staked']} | {sb['n'] and round((sb['win_rate'] or 0)*sb['n'])}/{sb['n']} | "
      f"{sb['cost_usd']:.2f} | {sb['net_pnl_usd']:+.2f} | {_fmt_pct(sb['roi_pct'])} |")
    A(f"| R4 all-settled ladder replay | {al['staked']} | {payload['wins']}/{al['n']} | "
      f"{al['cost_usd']:.2f} | {al['net_pnl_usd']:+.2f} | {_fmt_pct(al['roi_pct'])} |")
    A(f"| R5 one-contract baseline (all settled) | {counts.get('settled', 0)} | "
      f"{payload['wins']}/{counts.get('settled', 0)} | — | {h['one_contract_net_total_usd']:+.2f} | n/a |")
    A("")
    A("† R2 cost basis equals recorded cost; net is shown without a re-derived ROI because the "
      "counterfactual reuses recorded entry prices (see `reports/SETTLEMENT_REPLAY__sh5b82e809.md`).")
    A(f"Per-ticker dedup sensitivity — R3: {dedup_bet['staked']} bets, "
      f"{_fmt_usd(dedup_bet['net_pnl_usd'])} on ${dedup_bet['cost_usd']:.2f} "
      f"({_fmt_pct(dedup_bet['roi_pct'])}); R4: {dedup_all['staked']} bets, "
      f"{_fmt_usd(dedup_all['net_pnl_usd'])} on ${dedup_all['cost_usd']:.2f} "
      f"({_fmt_pct(dedup_all['roi_pct'])}). Dedup keeps the best-ROI row per ticker.")
    A("")

    A("## 3. Best signals by ROI — the ranked table you asked for")
    A("")
    A("Every settled signal, ranked by **realized ladder ROI** (net PnL ÷ ladder cost, "
      "hold-to-settlement, verified outcomes). Full machine-readable version: "
      "`data/signal_roi_rankings__sh6cae3694.csv`.")
    A("")
    bet_ranked = [r for r in rows if r["decision"] == "BET"]
    A("### 3a. Signals emitted as BET (the system's own picks), ranked")
    A("")
    A("| # | signal | date | ticker | side | gates | px $ | contracts | cost $ | net $ | ROI | result |")
    A("|---:|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    for i, r in enumerate(bet_ranked, 1):
        lad = r["ladder"] or {}
        A(f"| {i} | {r['signal_id']} | {r['date']} | `{r['ticker']}` | {r['side']} | "
          f"{r['gates_passed']}/10 | {r['price_usd']:.2f} | {lad.get('contracts', 0)} | "
          f"{lad.get('cost_usd', 0):.2f} | {lad.get('net_pnl_usd', 0):+.2f} | "
          f"{_fmt_pct(lad.get('roi_pct'))} | {'WIN' if r['win'] else 'loss'} |")
    A("")
    A("### 3b. Top 15 of ALL settled signals by ladder ROI")
    A("")
    A("| rank | signal | date | ticker | side | decision | gates | px $ | net $ | ROI | result |")
    A("|---:|---:|---|---|---|---|---:|---:|---:|---:|---|")
    for r in rows[:15]:
        lad = r["ladder"] or {}
        net = lad.get("net_pnl_usd")
        roi = lad.get("roi_pct")
        A(f"| {r['rank']} | {r['signal_id']} | {r['date']} | `{r['ticker']}` | {r['side']} | "
          f"{r['decision']} | {r['gates_passed']}/10 | {r['price_usd']:.2f} | "
          f"{_fmt_usd(net)} | {_fmt_pct(roi)} | {'WIN' if r['win'] else 'loss'} |")
    A("")
    A(f"All {len(rows)} settled signals are in the CSV; unstaked rows (ladder assigned "
      "0 contracts) rank last by construction. Small-cost rows can show extreme ROI% — "
      "read the `contracts` and `cost` columns before believing any single line.")
    A("")

    A("## 4. Best gate configurations by realized ROI (frozen 144-config grid)")
    A("")
    A("Same frozen grid as `strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json` — "
      "600 grid points searched would be p-hacking; 144 was frozen before outcomes were "
      "joined. Ranked STABLE-first, then net PnL. **Zero configs are STABLE; "
      f"{g['n_bonferroni_significant']} are Bonferroni-significant "
      f"(α={g['bonferroni_alpha']:.6f}).** Top 10 of {g['n_with_bets']} with-bet configs:")
    A("")
    A("| # | config | n | win% | net $ | ROI | maxDD $ | p | stable |")
    A("|---:|---|---:|---:|---:|---:|---:|---:|:--:|")
    for i, c in enumerate(g["top10"], 1):
        win = f"{100 * c['win_rate']:.1f}" if c["win_rate"] is not None else "n/a"
        A(f"| {i} | `{str(c['config']).replace('|', chr(92) + '|')}` | {c['n_bets']} | {win} | "
          f"{c['net_pnl_usd']:+.2f} | {_fmt_pct(c['roi_pct'])} | "
          f"{c['max_drawdown_usd']:.2f} | {c['p_value'] if c['p_value'] is not None else 'n/a'} | "
          f"{'yes' if c['stable'] else 'no'} |")
    A("")
    A("These ROI% values come from the same handful of games seen from both legs; they are "
      "**not** promotable. The pre-registration guardrails (STABLE + Bonferroni) exist "
      "precisely so this section cannot be read as an edge.")
    A("")

    A("## 5. Best strategies")
    A("")
    A("### 5a. Realized (settled signals & the demo ledger)")
    A("")
    lines += _slice_table(payload["by_strategy"], "strategy_id")
    A("")
    A("| Recorded trades by strategy | placed | closed/settled | recorded PnL $ |")
    A("|---|---:|---:|---:|")
    strat_t: dict[str, dict] = {}
    for t in trades:
        s = strat_t.setdefault(t["strategy_id"] or "?", {"n": 0, "closed": 0, "pnl": 0.0})
        s["n"] += 1
        if t["status"] in ("settled", "closed"):
            s["closed"] += 1
            s["pnl"] += t["recorded_pnl_usd"] or 0.0
    for k, v in sorted(strat_t.items()):
        A(f"| `{k}` | {v['n']} | {v['closed']} | {v['pnl']:+.2f} |")
    A("")
    A("### 5b. Model-implied (NOT profit — hypothesis ranking)")
    A("")
    A("Model-implied ROI rankings live in `reports/STRATEGY_LEADERBOARD__sh4b843912.md` "
      "(gate_tournament, 432 configs × stored signals, frozen model probabilities, "
      "walk-forward STABLE flag). Those numbers assume the model is right; the realized "
      "columns above are the calibration check on that assumption. At "
      f"n={counts.get('settled', 0)} settled signals, treat R6 rankings as research leads, "
      "never as bets.")
    A("")

    A("## 6. Slices of the settled set (realized, ladder staking)")
    A("")
    A("### 6a. By decision (should the system have bet these?)")
    lines += _slice_table(payload["by_decision"], "decision")
    A("")
    A("### 6b. By gates passed")
    lines += _slice_table(payload["by_gates_passed"], "gates")
    A("")
    A("### 6c. By category (markets join)")
    lines += _slice_table(payload["by_category"], "category")
    A("")
    A("### 6d. By side")
    lines += _slice_table(payload["by_side"], "side")
    A("")

    A("## 7. How to reproduce (one command, ~5 seconds, no network)")
    A("")
    A("```bash")
    A("git checkout arena/6cae3694-savehumanity     # or main after merge")
    A("pip install -r requirements.txt")
    A("python3 -m savehumanity.roi_rank__sh6cae3694             # regenerate all artifacts")
    A("python3 -m savehumanity.roi_rank__sh6cae3694 --check     # CI gate: committed artifacts == recomputed")
    A("bash scripts/reproduce_roi.sh                # convenience wrapper (bash)")
    A("```")
    A("")
    A("Inputs (committed; SHA-256 printed by the run):")
    A(f"- `data/savehumanity.db` — `{payload['db_sha256']}`")
    A(f"- `data/savehumanity.sqlite3` — `{payload['finals_sha256']}` (ESPN finals fallback, S2)")
    A("- Settlement linkage rules S1→S3→S2: frozen in `strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json`")
    A("- Staking ladder: `savehumanity/staking.py` (confidence-tier units, whole-cent limit price)")
    A("")
    A("Expected output of `--check`: `REPRODUCE OK` and exit code 0. The check compares two "
      "fingerprints: the **input fingerprint** (the signal, resolution and trade rows the analysis "
      "consumed) and the **result fingerprint** (every number produced). A new price tick or ledger "
      "row does NOT fail the check, because the raw DB bytes are informational only. A new settled "
      "signal, a changed resolution, a fee/ladder/resolver change, or a code change DOES fail it, "
      "and the failure message says which kind of drift it is. Regenerate with the first command "
      "and commit the refreshed artifacts in the same PR.")
    A("")
    A("Determinism notes: the tables contain no wall-clock fields (run timestamp is excluded "
      "from `payload_sha256`); ranks are total orders with explicit tie-breakers; CSV uses "
      "LF line endings and UTF-8. Windows: `python -m savehumanity.roi_rank__sh6cae3694` is the canonical "
      "entry point and is fully cross-platform; `scripts/reproduce_roi.sh` is bash sugar "
      "for CI/Unix (use the module directly on Windows cmd/PowerShell).")
    A("")
    A("CI: `.github/workflows/roi-reproduce__sh6cae3694.yml` runs `--check` plus "
      "`tests/test_roi_rank__sh6cae3694.py` on every push/PR.")
    A("")

    A("## 8. What would change this ranking (and what won't)")
    A("")
    A("- **More settled games** — the single binding constraint. Knee of the curve is ≥30 "
      "distinct settled games; until then every ROI% here is a hypothesis.")
    A("- **Live exits** — recorded PnL (R1) requires the live/exit path to close trades; "
      "most of the book is still resting/executed.")
    A("- **Category coverage** — settled set is ~all NBA moneylines; weather/politics/mentions "
      "have no settlements yet, so their rankings do not exist yet.")
    A("- **Fee verification** — 7% of price×(1−price) is ASSUMED; verify against the live "
      "Kalshi fee schedule before sizing anything from R3/R4.")
    A("- **Model recalibration** — if model Brier stops beating market Brier on settled "
      "signals, no gate configuration will rescue ROI; see calibration in the settlement replay.")
    A("- **What won't help:** loosening gates to raise n (adds noise, not edge), or picking "
      "the top row of a 144-config grid and calling it validated (Bonferroni exists for a reason).")
    A("")

    A("## 9. Reproduce-me appendix (audit trail)")
    A("")
    A(f"- generator: `savehumanity/roi_rank__sh6cae3694.py` (this file's `payload_sha256` covers every number)")
    A(f"- input hashes: main DB `{payload['db_sha256']}`; finals DB `{payload['finals_sha256']}`")
    A(f"- counts: `{json.dumps(counts, sort_keys=True)}`")
    A(f"- distinct settled games={payload['distinct_settled_games']}, tickers={payload['distinct_settled_tickers']}, wins={payload['wins']}/{counts.get('settled', 0)}")
    A(f"- grid: {g['n_configs']} configs, {g['n_stable']} STABLE, {g['n_net_positive']} net-positive, {g['n_bonferroni_significant']} Bonferroni-significant (α={g['bonferroni_alpha']:.6f})")
    A(f"- input fingerprint (rows consumed): `{payload['input_fingerprint']}`")
    A(f"- result fingerprint (numbers produced): `{payload['result_fingerprint']}`")
    A(f"- payload sha256 (pass/fail = hash of input + result; wall-clock and raw file hashes excluded): `{payload['payload_sha256']}`")
    A("- related frozen artifacts: `reports/SETTLEMENT_REPLAY__sh5b82e809.md`, "
      "`data/settlement_replay__sh5b82e809.json`, `strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json`(+`.sha256`), "
      "`reports/STRATEGY_LEADERBOARD__sh4b843912.md`, `reports/RANKINGS.md`")
    A("- limitations & flagged review: `LIMITATIONS_AND_FLAGGED_REVIEW.md` (2026-12-29 sh6cae3694 section)")
    A("- parallel implementation on main (additive, kept separate by repo convention): "
      "`reports/ROI_RANKING.md` + `savehumanity/roi_rank.py` + `data/roi_dataset/` "
      "+ `.github/workflows/roi-ranking-check.yml` (PR #333, session sh2d33ae93) — "
      "flat-stake ranking with an export/snapshot manifest design and walk-forward check. "
      "This pack differs: staking-ladder economics, recorded demo trades, gate/category slices, "
      "and the R1–R6 recorded-vs-counterfactual taxonomy. Compare both; they share no code.")
    A("")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# IO + CLI
# ---------------------------------------------------------------------------

def _normalize_md(text: str) -> str:
    import re
    return re.sub(r"run at [^ ·]+ ·", "run at <VOLATILE> ·", text)


def _mask_raw(text: str, raw_values) -> str:
    """Blank the informational raw-file hashes (full and 16-char display form)
    so a DB that gained unrelated rows does not fail the Markdown comparison.
    Fingerprinted values (payload/input/result) are NOT masked."""
    for v in raw_values:
        if v:
            text = text.replace(v, "<raw-file-sha256>")
            text = text.replace(v[:16], "<raw-file-sha256>")
    return _normalize_md(text)


def _write_all(payload: dict, md_path: Path, csv_path: Path, json_path: Path) -> None:
    md_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(render_markdown(payload), encoding="utf-8", newline="\n")
    csv_path.write_text(render_csv(payload), encoding="utf-8", newline="\n")
    json_path.write_text(render_json(payload), encoding="utf-8", newline="\n")


def history_entry(payload: dict) -> dict:
    """Compact, comparable snapshot of one run (for the permanent leaderboard history)."""
    h = payload["headline"]
    return {
        "ran_at_iso": payload["ran_at_iso"],
        "input_fingerprint": payload["input_fingerprint"],
        "result_fingerprint": payload["result_fingerprint"],
        "settled": payload["counts"].get("settled", 0),
        "games": payload["distinct_settled_games"],
        "one_contract_net_usd": h["one_contract_net_total_usd"],
        "stored_bet_roi_pct": h["stored_bet"]["roi_pct"],
        "stored_bet_n": h["stored_bet"]["n"],
        "all_settled_ladder_roi_pct": h["all_settled_ladder"]["roi_pct"],
        "stable_configs": payload["gate_grid"]["n_stable"],
        "bonferroni_significant_configs": payload["gate_grid"]["n_bonferroni_significant"],
    }


def append_history(payload: dict, path: Path = DEFAULT_HISTORY) -> bool:
    """Append one line per DISTINCT result fingerprint (an unchanged run never duplicates).

    The file is the audit trail for "did the ranking move, and when" — it is
    append-only and never rewritten.
    """
    seen = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                seen.add(json.loads(line).get("result_fingerprint"))
    if payload["result_fingerprint"] in seen:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(history_entry(payload), sort_keys=True) + "\n")
    return True


def check(md_path: Path, csv_path: Path, json_path: Path,
          db_path: Path, finals_path: Path | None) -> int:
    """Recompute from the committed DBs and compare against committed artifacts."""
    failures: list[str] = []
    payload = compute(db_path, finals_path)
    committed: dict = {}

    if not json_path.exists():
        failures.append(f"missing {json_path}")
    else:
        committed = json.loads(json_path.read_text(encoding="utf-8"))
        # Name the drifted fingerprint so a reader knows what kind of change it is.
        meaning = {
            "input_fingerprint": "consumed rows changed (signals, resolutions, trades or counts)",
            "result_fingerprint": "numbers changed with the same consumed rows (code or assumption drift)",
            "payload_sha256": "combined fingerprint changed",
        }
        for name in FINGERPRINT_KEYS:
            if committed.get(name) != payload[name]:
                failures.append(
                    f"{name} mismatch: committed {committed.get(name)} != "
                    f"recomputed {payload[name]} — {meaning[name]}")

    if not csv_path.exists():
        failures.append(f"missing {csv_path}")
    else:
        if csv_path.read_text(encoding="utf-8") != render_csv(payload):
            failures.append(f"CSV mismatch: {csv_path}")

    if not md_path.exists():
        failures.append(f"missing {md_path}")
    else:
        committed_raw = [committed.get("db_sha256"), committed.get("finals_sha256")]
        fresh_raw = [payload["db_sha256"], payload["finals_sha256"]]
        if _mask_raw(md_path.read_text(encoding="utf-8"), committed_raw) != \
                _mask_raw(render_markdown(payload), fresh_raw):
            failures.append(f"Markdown mismatch: {md_path}")

    print(f"input fingerprint : {payload['input_fingerprint']}")
    print(f"result fingerprint: {payload['result_fingerprint']}")
    print(f"payload sha256    : {payload['payload_sha256']}")
    print(f"(informational) db sha256: {payload['db_sha256']}  "
          f"finals sha256: {payload['finals_sha256']}")
    if failures:
        print("REPRODUCE FAILED:")
        for f in failures:
            print(f"  - {f}")
        print("Regenerate with `python3 -m savehumanity.roi_rank__sh6cae3694` and commit the "
              "refreshed artifacts in the same change.")
        return 1
    print("REPRODUCE OK: committed artifacts match the committed databases.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Regenerate (or --check) the simple ROI report, the "
                    "per-signal ROI ranking CSV/JSON. Read-only on the DBs.")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--finals", type=Path, default=DEFAULT_FINALS)
    ap.add_argument("--out-md", type=Path, default=DEFAULT_MD)
    ap.add_argument("--out-csv", type=Path, default=DEFAULT_CSV)
    ap.add_argument("--out-json", type=Path, default=DEFAULT_JSON)
    ap.add_argument("--check", action="store_true",
                    help="verify committed artifacts match recomputation; exit 1 on drift")
    args = ap.parse_args(argv)

    if args.check:
        return check(args.out_md, args.out_csv, args.out_json, args.db, args.finals)

    payload = compute(args.db, args.finals)
    _write_all(payload, args.out_md, args.out_csv, args.out_json)
    if append_history(payload, DEFAULT_HISTORY):
        print(f"appended history: {_rel(DEFAULT_HISTORY)}")
    counts = payload["counts"]
    print(f"wrote {args.out_md.relative_to(ROOT) if args.out_md.is_absolute() else args.out_md}")
    print(f"wrote {args.out_csv.relative_to(ROOT) if args.out_csv.is_absolute() else args.out_csv}")
    print(f"wrote {args.out_json.relative_to(ROOT) if args.out_json.is_absolute() else args.out_json}")
    print(f"settled={counts.get('settled', 0)} "
          f"games={payload['distinct_settled_games']} "
          f"payload_sha256={payload['payload_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
