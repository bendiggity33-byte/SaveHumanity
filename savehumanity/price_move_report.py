"""Honest >= $0.10 move feed + audit report (UID h3f7a2c95d1).

The directive asks to "investigate the relationship between time and price,
including sudden movements of $0.10 or greater and relevant news". That is only
meaningful if a logged move is a real repricing. The audit found 79% of the
historical feed was opening-book/warmup artifacts, so the feed is labelled at
write time (``price_tracker.label_moves``) and this report publishes both the
real series and the artifact accounting, never one without the other.
"""
from __future__ import annotations

import json
import time
from pathlib import Path


def _fmt_ts(ts) -> str:
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(float(ts)))
    except (TypeError, ValueError):
        return "?"


def write_price_move_report(conn, reports_dir) -> dict:
    from .price_tracker import label_moves, real_moves, time_price_decay
    stats = label_moves(conn)
    real = real_moves(conn, limit=60)
    decay = time_price_decay(conn)
    out = Path(reports_dir)
    out.mkdir(parents=True, exist_ok=True)
    lines = [
        "# PRICE MOVE AUDIT — how many '>=$0.10 moves' are real?", "",
        f"Generated: {_fmt_ts(time.time())} · UID h3f7a2c95d1 · session arena/00b08ac8", "",
        "## Headline", "",
        f"- Logged moves: **{stats['n']}**",
        f"- Classified REAL_MOVE: **{stats['real_moves']}** "
        f"({(stats['real_moves'] / stats['n'] * 100 if stats['n'] else 0):.1f}%)",
        f"- Artifacts: **{stats['artifacts']}** "
        f"({(stats['artifacts'] / stats['n'] * 100 if stats['n'] else 0):.1f}%)", "",
        "| class | count | meaning |", "|---|---|---|",
        f"| OPEN_BOOK_ARTIFACT | {stats['by_class'].get('OPEN_BOOK_ARTIFACT', 0)} | first quote of an empty book (0/0) 'jumping' to ~0.50 when it fills |",
        f"| WARMUP | {stats['by_class'].get('WARMUP', 0)} | series younger than the 600 s baseline window |",
        f"| YOUNG_SERIES | {stats['by_class'].get('YOUNG_SERIES', 0)} | baseline is the first tick of a <=3-tick series |",
        f"| NO_BASELINE | {stats['by_class'].get('NO_BASELINE', 0)} | baseline precedes an established series |",
        f"| REAL_MOVE | {stats['by_class'].get('REAL_MOVE', 0)} | baseline was an established live quote |", "",
        "## Largest real moves (news attribution verbatim)", "",
        "| ticker | when | from | to | move | news |", "|---|---|---|---|---|---|",
    ]
    for m in real:
        lines.append(f"| `{m['ticker']}` | {_fmt_ts(m['ts'])} | {m['from_price']:.3f} | "
                     f"{m['to_price']:.3f} | {m['move_usd']:+.3f} | {m['news_status']} |")
    if not real:
        lines.append("| — | no REAL_MOVE rows yet | | | | |")
    lines += ["", "## Time-vs-price (|Δmid| per hour by time-to-close bucket)", "",
              "| bucket | hours to close | n obs | mean \\|Δ\\|/h | median \\|Δ\\|/h |",
              "|---|---|---|---|---|"]
    for b in decay:
        lines.append(f"| {b['bucket']} | {b['ttc_lo_h']} – {b['ttc_hi_h']} | {b['n_obs']} | "
                     f"{b['mean_abs_move_per_h']:.4f} | {b['median_abs_move_per_h']:.4f} |")
    if decay:
        lo, hi = decay[0], decay[-1]
        lines += ["", f"Closest-to-close bucket moves {lo['mean_abs_move_per_h']:.4f} per hour vs "
                  f"{hi['mean_abs_move_per_h']:.4f} far from close "
                  f"(x{(lo['mean_abs_move_per_h'] / hi['mean_abs_move_per_h'] if hi['mean_abs_move_per_h'] else float('nan')):.1f}). "
                  f"Empty-book ticks skipped: {lo.get('empty_book_ticks')} of "
                  f"{lo.get('ticks_examined')}."]
    lines += ["", "## Method", "",
              "`classify_move` (savehumanity/price_tracker.py) decides the class from the stored tick "
              "series: an empty-book reference quote (from_price <= 0.005), a series younger than "
              "600 s, a <=3-tick series, or a baseline preceding the series. Only REAL_MOVE rows are "
              "counted as market events. Labels are persisted on the row so every consumer reads the "
              "same verdict.", "",
              "Artifact accounting is published on purpose: an unlabelled feed overstates market "
              "events by ~4x.", ""]
    (out / "PRICE_MOVE_AUDIT.md").write_text("\n".join(lines) + "\n")
    (out / "price_move_audit__sh3f7a2c95d1.json").write_text(
        json.dumps({"stats": stats, "n_real_shown": len(real), "decay": decay},
                   indent=1, sort_keys=True, default=str))
    return {"reported_moves": stats["n"], "real_moves": stats["real_moves"],
            "artifacts": stats["artifacts"]}
