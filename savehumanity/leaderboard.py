"""Permanent strategy leaderboard (DEMO book) — read-only over the canonical DB.

Session arena/e2ac4cdc-savehumanity ("Kalshi github 4.0"). The directive asks for a
permanent leaderboard that ranks every strategy by ROI, win rate, expected value,
statistical significance, drawdown, risk-reward, and performance by validation-gate
count and by category. This module computes exactly those metrics from the
``trades`` table (Kalshi-demo orders only) and the per-signal ``validation_gates``
rows that record how many of the ten gates each signal passed.

Rules encoded here (not negotiable, they mirror docs/02_validation_gates.md):

* Only SETTLED/CLOSED trades with a recorded ``pnl_usd`` count toward ROI.
  Resting or open trades are reported as exposure, never as zero-PnL results.
* A strategy is ``RANKED`` only when it has ``MIN_RANKED_N`` settled trades.
  Below that it is ``PROVISIONAL`` and sorted below every ranked strategy, so a
  single lucky trade cannot top the board.
* Significance is a one-sample t-statistic on per-trade PnL (no annualisation).
* Two books are never blended: this module reads only ``trades`` with
  ``source='kalshi_demo'``. The hash-chained ledger book is out of scope here.
* The database is opened read-only (``mode=ro``). Nothing is written to it.

Snapshots are appended to ``data/strategy_leaderboard_history.jsonl`` with a
SHA-256 over the canonical trade set, so an unchanged set never appends twice.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import time
from collections import defaultdict
from pathlib import Path
from typing import Iterable

MIN_RANKED_N = 30          # settled trades needed before a strategy can be ranked
SETTLED_STATUSES = {"closed", "settled"}
DEMO_SOURCE = "kalshi_demo"


def _f(v):
    return None if v is None else float(v)


def load_trades(conn: sqlite3.Connection) -> list[dict]:
    """Return demo trades joined with their signal's gate pass/total counts."""
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT t.id, t.signal_id, t.ticker, t.side, t.contracts, t.price_usd,
               t.units, t.strategy_id, t.category, t.league, t.status,
               t.pnl_usd, t.placed_at, t.settled_at, t.source,
               (SELECT COUNT(*) FROM validation_gates g
                  WHERE g.signal_id = t.signal_id AND g.passed = 1) AS gates_passed,
               (SELECT COUNT(*) FROM validation_gates g
                  WHERE g.signal_id = t.signal_id) AS gates_total
          FROM trades t
         WHERE t.source = ?
         ORDER BY t.id
        """,
        (DEMO_SOURCE,),
    ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["gates_passed"] = int(d["gates_passed"] or 0)
        d["gates_total"] = int(d["gates_total"] or 0)
        out.append(d)
    return out


def trade_set_sha256(trades: Iterable[dict]) -> str:
    """Stable hash over the fields that determine the leaderboard."""
    keys = ("id", "strategy_id", "category", "status", "pnl_usd", "contracts",
            "price_usd", "gates_passed", "settled_at")
    canon = [[t.get(k) for k in keys] for t in sorted(trades, key=lambda x: x["id"])]
    return hashlib.sha256(json.dumps(canon, sort_keys=True).encode()).hexdigest()


def _max_drawdown(pnls_in_order: list[float]) -> float:
    """Largest peak-to-trough decline of cumulative PnL, in dollars (>= 0)."""
    peak = cum = 0.0
    worst = 0.0
    for p in pnls_in_order:
        cum += p
        peak = max(peak, cum)
        worst = max(worst, peak - cum)
    return round(worst, 4)


def metrics_for(trades: list[dict]) -> dict:
    """Compute the full metric block for one group of trades."""
    n_all = len(trades)
    settled = [t for t in trades
               if (t.get("status") or "").lower() in SETTLED_STATUSES
               and t.get("pnl_usd") is not None]
    settled_ids = {t["id"] for t in settled}
    resting = [t for t in trades if t["id"] not in settled_ids]
    settled.sort(key=lambda t: (t.get("settled_at") or 0, t["id"]))
    pnls = [float(t["pnl_usd"]) for t in settled]
    stakes = [float(t["contracts"] or 0) * float(t["price_usd"] or 0) for t in settled]
    n = len(pnls)
    total_pnl = round(sum(pnls), 4)
    total_stake = round(sum(stakes), 4)
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    mean = total_pnl / n if n else None
    if n >= 2:
        var = sum((p - mean) ** 2 for p in pnls) / (n - 1)
        sd = math.sqrt(var)
        t_stat = mean / (sd / math.sqrt(n)) if sd > 0 else None
    else:
        sd = t_stat = None
    avg_win = sum(wins) / len(wins) if wins else None
    avg_loss = sum(losses) / len(losses) if losses else None
    risk_reward = (avg_win / abs(avg_loss)) if (avg_win is not None and avg_loss) else None
    status = "RANKED" if n >= MIN_RANKED_N else "PROVISIONAL"
    return {
        "n_trades": n_all,
        "n_settled": n,
        "n_resting": len(resting),
        "resting_exposure_usd": round(sum(float(t["contracts"] or 0) * float(t["price_usd"] or 0)
                                          for t in resting), 4),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": round(len(wins) / n, 4) if n else None,
        "total_pnl_usd": total_pnl if n else None,
        "staked_usd": total_stake if n else None,
        "roi": round(total_pnl / total_stake, 4) if n and total_stake > 0 else None,
        "expected_value_per_trade_usd": round(mean, 4) if n else None,
        "pnl_stdev_usd": round(sd, 4) if sd is not None else None,
        "t_stat": round(t_stat, 3) if t_stat is not None else None,
        "max_drawdown_usd": _max_drawdown(pnls) if n else None,
        "avg_win_usd": round(avg_win, 4) if avg_win is not None else None,
        "avg_loss_usd": round(avg_loss, 4) if avg_loss is not None else None,
        "risk_reward": round(risk_reward, 3) if risk_reward is not None else None,
        "status": status,
    }


def _group(trades: list[dict], key) -> dict:
    buckets: dict = defaultdict(list)
    for t in trades:
        buckets[key(t)].append(t)
    return {k: metrics_for(v) for k, v in sorted(buckets.items(), key=lambda kv: str(kv[0]))}


def build_leaderboard(trades: list[dict]) -> dict:
    """Rank strategies and break performance down by gate count and category."""
    strategies = _group(trades, lambda t: t.get("strategy_id") or "UNKNOWN")
    ranked = []
    for sid, m in strategies.items():
        ranked.append({"strategy_id": sid, **m})

    def sort_key(row):
        eligible = row["status"] == "RANKED"
        roi = row["roi"] if row["roi"] is not None else float("-inf")
        return (0 if eligible else 1, -roi, -row["n_settled"], row["strategy_id"])

    ranked.sort(key=sort_key)
    for i, row in enumerate(ranked, 1):
        row["rank"] = i
    return {
        "min_ranked_n": MIN_RANKED_N,
        "n_trades_total": len(trades),
        "strategies": ranked,
        "by_gates_passed": _group(trades, lambda t: f"{t['gates_passed']}/{t['gates_total'] or 10}"),
        "by_category": _group(trades, lambda t: t.get("category") or "UNKNOWN"),
        "by_gates_and_strategy": {
            f"{sid} | {g}": metrics_for(v)
            for (sid, g), v in sorted(_pair_groups(trades).items())
        },
    }


def _pair_groups(trades):
    buckets: dict = defaultdict(list)
    for t in trades:
        buckets[(t.get("strategy_id") or "UNKNOWN",
                 f"{t['gates_passed']}/{t['gates_total'] or 10}")].append(t)
    return buckets


def _fmt(v, pct=False, money=False, digits=4):
    if v is None:
        return "—"
    if pct:
        return f"{v * 100:.1f}%"
    if money:
        return f"${v:+.2f}"
    if isinstance(v, float):
        return f"{v:.{digits}g}" if abs(v) < 1e-3 and v != 0 else f"{v:.3f}"
    return str(v)


def render_markdown(board: dict, *, generated_at: str, trade_hash: str) -> str:
    lines = [
        "# STRATEGY LEADERBOARD — Kalshi DEMO book",
        "",
        f"_Generated {generated_at} by `savehumanity/leaderboard.py` · trade-set SHA-256 `{trade_hash[:16]}…` · "
        f"source: canonical DB `trades` (`source='kalshi_demo'`), opened read-only._",
        "",
        "> **Demo money only.** ROI uses settled/closed trades only. Resting trades are exposure, not results.",
        f"> A strategy is **RANKED** only with ≥{board['min_ranked_n']} settled trades; otherwise it is "
        "**PROVISIONAL** and sorted below every ranked strategy. t-stat is a one-sample test on per-trade PnL.",
        "",
        "## 1. Strategy ranking",
        "",
        "| Rank | Strategy | Status | Trades | Settled | Resting | Win rate | PnL $ | ROI | EV/trade $ | t-stat | Max DD $ | Risk:Reward |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in board["strategies"]:
        lines.append(
            f"| {r['rank']} | `{r['strategy_id']}` | {r['status']} | {r['n_trades']} | {r['n_settled']} | "
            f"{r['n_resting']} | {_fmt(r['win_rate'], pct=True)} | {_fmt(r['total_pnl_usd'], money=True)} | "
            f"{_fmt(r['roi'], pct=True)} | {_fmt(r['expected_value_per_trade_usd'], money=True)} | "
            f"{_fmt(r['t_stat'])} | {_fmt(r['max_drawdown_usd'], money=True)} | {_fmt(r['risk_reward'])} |"
        )
    if not board["strategies"]:
        lines.append("| — | no demo trades in DB | — | 0 | 0 | 0 | — | — | — | — | — | — | — |")

    lines += ["", "## 2. Performance by validation-gate count", "",
              "| Gates passed | Trades | Settled | Win rate | PnL $ | ROI | Status |",
              "|---|---|---|---|---|---|---|"]
    for g, m in board["by_gates_passed"].items():
        lines.append(f"| {g} | {m['n_trades']} | {m['n_settled']} | {_fmt(m['win_rate'], pct=True)} | "
                     f"{_fmt(m['total_pnl_usd'], money=True)} | {_fmt(m['roi'], pct=True)} | {m['status']} |")

    lines += ["", "## 3. Performance by category", "",
              "| Category | Trades | Settled | Win rate | PnL $ | ROI | Status |",
              "|---|---|---|---|---|---|---|"]
    for c, m in board["by_category"].items():
        lines.append(f"| {c} | {m['n_trades']} | {m['n_settled']} | {_fmt(m['win_rate'], pct=True)} | "
                     f"{_fmt(m['total_pnl_usd'], money=True)} | {_fmt(m['roi'], pct=True)} | {m['status']} |")

    lines += ["", "## 4. Strategy × gate-count cells", "",
              "| Strategy | Gates | Trades | Settled | Resting exposure $ | Status |",
              "|---|---|---|---|---|---|"]
    for k, m in board["by_gates_and_strategy"].items():
        sid, g = k.split(" | ")
        lines.append(f"| `{sid}` | {g} | {m['n_trades']} | {m['n_settled']} | "
                     f"{_fmt(m['resting_exposure_usd'], money=True)} | {m['status']} |")

    lines += ["", "## 5. Reading this board", "",
              "- With the current demo book every strategy is PROVISIONAL. Ranks are ordering "
              "only and must not be used to promote or retire a strategy.",
              "- Settled-trade counts come from `trades.status` ∈ {closed, settled} with a recorded "
              "`pnl_usd`. Overdue resting trades are listed as exposure until a verified settlement "
              "or an exit path closes them (see reports/TRADE_ANALYSIS_STRATEGY_RESEARCH.md).",
              "- Gate counts come from `validation_gates` rows per signal. A trade with no gate rows "
              "is shown as `0/10` and is a data-quality flag, not a 0-gate pass.",
              "- **Simple ROI rankings live in `reports/ROI_RANKINGS.md`** "
              "(`python -m savehumanity.roi`, reproducible + `--verify-only`): it "
              "reconciles this recorded book (Book A) against hold-to-settlement "
              "replay of BET signals (Book B) and every settled signal at "
              "1 contract (Book C), and ranks groups/signals by ROI. "
              "See also `reports/SETTLEMENT_REPLAY__sh5b82e809.md`.",
              ""]
    return "\n".join(lines)


def append_history(history_path: Path, *, trade_hash: str, board: dict, generated_at: str) -> bool:
    """Append a snapshot unless the trade-set hash equals the last recorded one."""
    history_path.parent.mkdir(parents=True, exist_ok=True)
    last = None
    if history_path.exists():
        for line in history_path.read_text().splitlines():
            if line.strip():
                last = json.loads(line)
    if last and last.get("trade_set_sha256") == trade_hash:
        return False
    entry = {
        "generated_at": generated_at,
        "trade_set_sha256": trade_hash,
        "n_trades_total": board["n_trades_total"],
        "leader": board["strategies"][0]["strategy_id"] if board["strategies"] else None,
        "strategies": [{k: r[k] for k in ("rank", "strategy_id", "status", "n_settled",
                                           "total_pnl_usd", "roi", "win_rate")}
                       for r in board["strategies"]],
    }
    with history_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
    return True


def run(db_path: Path, out_dir: Path, history_path: Path | None = None) -> dict:
    uri = f"file:{db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        trades = load_trades(conn)
    finally:
        conn.close()
    generated_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    trade_hash = trade_set_sha256(trades)
    board = build_leaderboard(trades)
    out_dir.mkdir(parents=True, exist_ok=True)
    md = render_markdown(board, generated_at=generated_at, trade_hash=trade_hash)
    (out_dir / "STRATEGY_LEADERBOARD.md").write_text(md, encoding="utf-8")
    payload = {"generated_at": generated_at, "trade_set_sha256": trade_hash, **board}
    (out_dir / "strategy_leaderboard.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")
    appended = False
    if history_path is not None:
        appended = append_history(history_path, trade_hash=trade_hash, board=board,
                                  generated_at=generated_at)
    return {"n_trades": len(trades), "strategies": len(board["strategies"]),
            "trade_set_sha256": trade_hash, "history_appended": appended}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--history", default="data/strategy_leaderboard_history.jsonl")
    args = ap.parse_args(argv)
    result = run(Path(args.db), Path(args.out_dir), Path(args.history) if args.history else None)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
