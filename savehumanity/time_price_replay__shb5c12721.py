"""Time-price jump reversal/continuation replay & dual-estimator diagnostics (sh_b5c12721).

Read-only analytics over `price_ticks`, `price_moves`, and `simulations` in `data/savehumanity.db`.
Uses Python stdlib only. Does not place orders or mutate canonical tables.

Outputs:
  - data/time_price_replay__shb5c12721__results.json
  - reports/TIME_PRICE_REPLAY_2026-12-28__shb5c12721.md
"""
from __future__ import annotations

import bisect
import json
import math
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from savehumanity.strategy_bench__shb5c12721 import (
    DEFAULT_DB,
    SESSION_ID,
    max_drawdown,
    mean,
    stdev,
    wilson_ci,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_JSON_OUT = REPO_ROOT / "data" / "time_price_replay__shb5c12721__results.json"
DEFAULT_MD_OUT = REPO_ROOT / "reports" / "TIME_PRICE_REPLAY_2026-12-28__shb5c12721.md"


def pearson_corr(xs: List[float], ys: List[float]) -> Optional[float]:
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return None
    return num / (dx * dy)


def move_bucket(abs_move: float) -> str:
    if abs_move >= 0.40:
        return ">=0.40"
    if abs_move >= 0.25:
        return "0.25-0.39"
    if abs_move >= 0.10:
        return "0.10-0.24"
    return "<0.10"


def _summarize_deltas(deltas: List[float]) -> Dict[str, Any]:
    if not deltas:
        return {"n": 0, "win_rate_pct": None, "wilson_95_ci": None, "mean_pnl": None, "cum_pnl": 0.0, "max_drawdown": 0.0}
    wins = sum(1 for d in deltas if d > 0)
    lo, hi = wilson_ci(wins, len(deltas))
    return {
        "n": len(deltas),
        "wins": wins,
        "win_rate_pct": round(100.0 * wins / len(deltas), 2),
        "wilson_95_ci": [round(lo, 4), round(hi, 4)] if lo is not None and hi is not None else None,
        "mean_pnl": round(sum(deltas) / len(deltas), 5),
        "cum_pnl": round(sum(deltas), 4),
        "max_drawdown": round(max_drawdown(deltas), 4),
    }


def replay_price_jumps(conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.cursor()
    # Load valid ticks grouped by ticker, ordered by ts
    tick_rows = cur.execute(
        """
        SELECT ticker, ts, yes_mid, last_price
        FROM price_ticks
        WHERE (yes_mid IS NOT NULL AND yes_mid > 0 AND yes_mid < 1)
           OR (last_price IS NOT NULL AND last_price > 0 AND last_price < 1)
        ORDER BY ticker ASC, ts ASC
        """
    ).fetchall()

    ticks_ts: Dict[str, List[float]] = defaultdict(list)
    ticks_px: Dict[str, List[float]] = defaultdict(list)
    for tkr, ts, mid, last in tick_rows:
        if ts is None:
            continue
        px = float(mid) if (mid is not None and 0.0 < float(mid) < 1.0) else float(last)
        ticks_ts[str(tkr)].append(float(ts))
        ticks_px[str(tkr)].append(px)

    moves = cur.execute(
        "SELECT ticker, ts, from_price, to_price, move_usd FROM price_moves ORDER BY ts ASC"
    ).fetchall()

    fade_next: List[float] = []
    follow_next: List[float] = []
    fade_final: List[float] = []
    follow_final: List[float] = []

    by_bucket_fade: Dict[str, List[float]] = defaultdict(list)
    by_dir_fade: Dict[str, List[float]] = defaultdict(list)
    matched = 0
    unmatched = 0

    for tkr, ts, _from_p, to_p, move_usd in moves:
        tkr_s = str(tkr)
        if ts is None or to_p is None or move_usd is None or tkr_s not in ticks_ts:
            unmatched += 1
            continue
        ts_list = ticks_ts[tkr_s]
        px_list = ticks_px[tkr_s]
        idx = bisect.bisect_right(ts_list, float(ts))
        if idx >= len(ts_list):
            unmatched += 1
            continue
        matched += 1
        mv = float(move_usd)
        sign = 1.0 if mv > 0 else -1.0
        entry = float(to_p)
        nxt = px_list[idx]
        fin = px_list[-1]

        # 1-unit mark-to-market change: follow profits if price continues in `sign` direction
        d_next_follow = sign * (nxt - entry)
        d_next_fade = -d_next_follow
        d_fin_follow = sign * (fin - entry)
        d_fin_fade = -d_fin_follow

        follow_next.append(d_next_follow)
        fade_next.append(d_next_fade)
        follow_final.append(d_fin_follow)
        fade_final.append(d_fin_fade)

        bkt = move_bucket(abs(mv))
        by_bucket_fade[bkt].append(d_fin_fade)
        by_dir_fade["UP" if mv > 0 else "DOWN"].append(d_fin_fade)

    return {
        "tickers_with_ticks": len(ticks_ts),
        "total_valid_ticks": len(tick_rows),
        "total_moves": len(moves),
        "matched_with_subsequent_tick": matched,
        "unmatched_no_subsequent_tick": unmatched,
        "next_tick": {
            "fade": _summarize_deltas(fade_next),
            "follow": _summarize_deltas(follow_next),
        },
        "final_tick": {
            "fade": _summarize_deltas(fade_final),
            "follow": _summarize_deltas(follow_final),
        },
        "fade_final_by_bucket": {k: _summarize_deltas(v) for k, v in sorted(by_bucket_fade.items())},
        "fade_final_by_direction": {k: _summarize_deltas(v) for k, v in sorted(by_dir_fade.items())},
    }


def analyze_simulations(conn: sqlite3.Connection) -> Dict[str, Any]:
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT estimator_a_home_win, estimator_b_home_win, disagreement,
               blended_home_win, market_home_win, final_home_win, n_sims, inj_swing
        FROM simulations
        """
    ).fetchall()
    if not rows:
        return {"total_simulations": 0}

    est_a = [float(r[0]) for r in rows if r[0] is not None]
    est_b = [float(r[1]) for r in rows if r[1] is not None]
    disagree = [float(r[2]) for r in rows if r[2] is not None]
    blended = [float(r[3]) for r in rows if r[3] is not None]
    market = [float(r[4]) for r in rows if r[4] is not None]
    inj = [abs(float(r[7])) for r in rows if r[7] is not None]

    paired_bm = [(float(r[3]), float(r[4])) for r in rows if r[3] is not None and r[4] is not None]
    corr_bm = pearson_corr([p[0] for p in paired_bm], [p[1] for p in paired_bm])

    paired_ab = [(float(r[0]), float(r[1])) for r in rows if r[0] is not None and r[1] is not None]
    corr_ab = pearson_corr([p[0] for p in paired_ab], [p[1] for p in paired_ab])

    return {
        "total_simulations": len(rows),
        "mean_estimator_a": round(mean(est_a), 4) if est_a else None,
        "mean_estimator_b": round(mean(est_b), 4) if est_b else None,
        "mean_disagreement": round(mean(disagree), 4) if disagree else None,
        "std_disagreement": round(stdev(disagree), 4) if disagree else None,
        "max_disagreement": round(max(disagree), 4) if disagree else None,
        "corr_estimator_a_b": round(corr_ab, 4) if corr_ab is not None else None,
        "corr_blended_market": round(corr_bm, 4) if corr_bm is not None else None,
        "mean_abs_inj_swing": round(mean(inj), 4) if inj else None,
        "max_abs_inj_swing": round(max(inj), 4) if inj else None,
    }


def render_markdown(payload: Dict[str, Any]) -> str:
    jp = payload["jump_replay"]
    sm = payload["simulations"]
    lines: List[str] = [
        f"# TIME-PRICE JUMP REPLAY & DUAL-ESTIMATOR DIAGNOSTICS — {payload['generated_at']}",
        "",
        f"**Session:** `{SESSION_ID}` · **Mode:** Read-only Kalshi DEMO replay · **DB:** `data/savehumanity.db`",
        "",
        "## Jump Replay Summary (`price_moves` × `price_ticks`)",
        "",
        f"- **Tickers w/ valid ticks:** {jp['tickers_with_ticks']:,} ({jp['total_valid_ticks']:,} ticks)",
        f"- **Price moves evaluated:** {jp['total_moves']:,} (matched w/ subsequent tick: {jp['matched_with_subsequent_tick']:,}, unmatched: {jp['unmatched_no_subsequent_tick']:,})",
        "",
        "### Fade (Mean-Reversion) vs Follow (Momentum) — 1-Unit Mark-to-Market",
        "",
        "| Horizon | Strategy | n | Win Rate | 95% Wilson CI | Mean PnL ($) | Cum. PnL ($) | Max DD ($) |",
        "|---|---|---:|---:|---|---:|---:|---:|",
    ]
    for horizon_key, horizon_label in [("next_tick", "Next Tick"), ("final_tick", "Final Tick")]:
        for strat_key, strat_label in [("fade", "Fade Jump"), ("follow", "Follow Jump")]:
            st = jp[horizon_key][strat_key]
            wr = f"{st['win_rate_pct']:.1f}%" if st["win_rate_pct"] is not None else "—"
            ci = f"[{st['wilson_95_ci'][0]:.3f}, {st['wilson_95_ci'][1]:.3f}]" if st["wilson_95_ci"] else "—"
            mp = f"{st['mean_pnl']:.4f}" if st["mean_pnl"] is not None else "—"
            lines.append(
                f"| {horizon_label} | {strat_label} | {st['n']} | {wr} | {ci} | {mp} | {st['cum_pnl']:.3f} | {st['max_drawdown']:.3f} |"
            )

    lines.extend(
        [
            "",
            "### Fade Jump (Final Tick) by Move Size Bucket",
            "",
            "| Bucket | n | Win Rate | Mean PnL ($) | Cum. PnL ($) | Max DD ($) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for bkt, st in jp["fade_final_by_bucket"].items():
        wr = f"{st['win_rate_pct']:.1f}%" if st["win_rate_pct"] is not None else "—"
        mp = f"{st['mean_pnl']:.4f}" if st["mean_pnl"] is not None else "—"
        lines.append(f"| `{bkt}` | {st['n']} | {wr} | {mp} | {st['cum_pnl']:.3f} | {st['max_drawdown']:.3f} |")

    lines.extend(
        [
            "",
            "### Fade Jump (Final Tick) by Direction",
            "",
            "| Direction | n | Win Rate | Mean PnL ($) | Cum. PnL ($) | Max DD ($) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for d, st in jp["fade_final_by_direction"].items():
        wr = f"{st['win_rate_pct']:.1f}%" if st["win_rate_pct"] is not None else "—"
        mp = f"{st['mean_pnl']:.4f}" if st["mean_pnl"] is not None else "—"
        lines.append(f"| {d} | {st['n']} | {wr} | {mp} | {st['cum_pnl']:.3f} | {st['max_drawdown']:.3f} |")

    lines.extend(
        [
            "",
            "## Dual-Estimator Simulation Diagnostics",
            "",
            f"- **Simulations analyzed:** {sm.get('total_simulations', 0)}",
            f"- **Mean Estimator A:** {sm.get('mean_estimator_a')} · **Mean Estimator B:** {sm.get('mean_estimator_b')}",
            f"- **Corr(Estimator A, Estimator B):** {sm.get('corr_estimator_a_b')}",
            f"- **Corr(Blended, Market):** {sm.get('corr_blended_market')}",
            f"- **Mean disagreement:** {sm.get('mean_disagreement')} (std: {sm.get('std_disagreement')}, max: {sm.get('max_disagreement')})",
            f"- **Mean |injury swing|:** {sm.get('mean_abs_inj_swing')} (max: {sm.get('max_abs_inj_swing')})",
            "",
            "## Notes & Limitations",
            "",
            "- Replay PnL is **mark-to-market on observed ticks** (no slippage/fees deducted); treat as hypothesis screening before live demo execution.",
            "- Unmatched moves have no subsequent valid tick in `price_ticks` yet — expand tick-collection frequency in GitHub Actions to raise match rate.",
            "",
        ]
    )
    return "\n".join(lines)


def run_replay(
    db_path: Path = DEFAULT_DB,
    json_out: Path = DEFAULT_JSON_OUT,
    md_out: Path = DEFAULT_MD_OUT,
) -> Dict[str, Any]:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        payload = {
            "session_id": SESSION_ID,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "jump_replay": replay_price_jumps(conn),
            "simulations": analyze_simulations(conn),
        }
    finally:
        conn.close()

    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.write_text(render_markdown(payload), encoding="utf-8")
    return payload


if __name__ == "__main__":
    res = run_replay()
    jp = res["jump_replay"]
    print(
        f"Replay complete: {jp['matched_with_subsequent_tick']}/{jp['total_moves']} moves matched, "
        f"{res['simulations']['total_simulations']} sims -> {DEFAULT_MD_OUT.name}"
    )
