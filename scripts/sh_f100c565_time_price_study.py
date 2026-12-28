#!/usr/bin/env python3
"""Streaming time-price microstructure & resolutions study (session sh_f100c565).

Reads (strictly read-only):
  - data/sh8b3f2a9c_8753329b_time_price.jsonl
  - data/sh8b3f2a9c_74c494d2_resolutions.jsonl

Outputs:
  - data/sh_f100c565_time_price_study.json
  - reports/sh_f100c565_TIME_PRICE_AND_RESOLUTIONS_STUDY.md
"""
from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TICKS_PATH = ROOT / "data" / "sh8b3f2a9c_8753329b_time_price.jsonl"
RES_PATH = ROOT / "data" / "sh8b3f2a9c_74c494d2_resolutions.jsonl"
OUT_JSON = ROOT / "data" / "sh_f100c565_time_price_study.json"
OUT_MD = ROOT / "reports" / "sh_f100c565_TIME_PRICE_AND_RESOLUTIONS_STUDY.md"
SESSION_ID = "sh_f100c565"


def ticker_prefix(ticker: str) -> str:
    return ticker.split("-", 1)[0] if "-" in ticker else ticker


def to_float(val) -> float | None:
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def main() -> None:
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Load resolutions first
    resolutions: dict[str, dict] = {}
    res_outcome_counts: Counter[str] = Counter()
    res_prefix_counts: Counter[str] = Counter()
    with RES_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            tk = row.get("ticker", "")
            if not tk:
                continue
            outcome = (row.get("resolved_yes_no") or row.get("result") or "").lower()
            resolutions[tk] = {
                "outcome": outcome,
                "status": row.get("status", ""),
                "detected_at": row.get("detected_at", ""),
                "price_usd": to_float(row.get("price_usd")),
            }
            res_outcome_counts[outcome or "unknown"] += 1
            res_prefix_counts[ticker_prefix(tk)] += 1

    # 2. Stream ticks
    total_ticks = 0
    bad_lines = 0
    min_ts = None
    max_ts = None
    prefix_counts: Counter[str] = Counter()
    tickers_seen: set[str] = set()
    spreads: list[float] = []

    # Per-ticker tracking (lightweight: only keep last price + pending jump check + first/last for resolved)
    last_price: dict[str, float] = {}
    pending_jump: dict[str, float] = {}  # last jump delta for reversion check
    jump_count = 0
    jump_up = 0
    jump_down = 0
    jump_reverted = 0
    jump_continued = 0
    jump_flat = 0
    jump_by_prefix: Counter[str] = Counter()
    top_jumps: list[dict] = []

    first_tick_resolved: dict[str, tuple[int, float]] = {}
    last_tick_resolved: dict[str, tuple[int, float]] = {}

    with TICKS_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                bad_lines += 1
                continue
            total_ticks += 1
            tk = row.get("ticker", "")
            if not tk:
                continue
            tickers_seen.add(tk)
            pref = ticker_prefix(tk)
            prefix_counts[pref] += 1

            ts = row.get("ts")
            if isinstance(ts, (int, float)):
                min_ts = ts if min_ts is None else min(min_ts, ts)
                max_ts = ts if max_ts is None else max(max_ts, ts)

            bid = to_float(row.get("yes_bid_dollars"))
            ask = to_float(row.get("yes_ask_dollars"))
            if bid is not None and ask is not None and ask >= bid and len(spreads) < 50000:
                spreads.append(ask - bid)

            p = to_float(row.get("price_usd"))
            if p is None:
                p = to_float(row.get("last_price_dollars"))
            if p is None:
                continue

            # Track resolved ticker first/last price for Brier calibration
            if tk in resolutions and isinstance(ts, (int, float)):
                if tk not in first_tick_resolved or ts < first_tick_resolved[tk][0]:
                    first_tick_resolved[tk] = (int(ts), p)
                if tk not in last_tick_resolved or ts > last_tick_resolved[tk][0]:
                    last_tick_resolved[tk] = (int(ts), p)

            # Check reversion/continuation of previous >= $0.10 jump
            if tk in pending_jump and tk in last_price:
                prev_delta = pending_jump.pop(tk)
                next_delta = p - last_price[tk]
                if abs(next_delta) < 1e-6:
                    jump_flat += 1
                elif (prev_delta > 0 and next_delta < 0) or (prev_delta < 0 and next_delta > 0):
                    jump_reverted += 1
                else:
                    jump_continued += 1

            # Detect new >= $0.10 jump
            if tk in last_price:
                delta = p - last_price[tk]
                if abs(delta) >= 0.10:
                    jump_count += 1
                    jump_by_prefix[pref] += 1
                    if delta > 0:
                        jump_up += 1
                    else:
                        jump_down += 1
                    pending_jump[tk] = delta
                    if len(top_jumps) < 20 or abs(delta) > abs(top_jumps[-1]["delta"]):
                        top_jumps.append(
                            {
                                "ticker": tk,
                                "ts": ts,
                                "from": round(last_price[tk], 4),
                                "to": round(p, 4),
                                "delta": round(delta, 4),
                            }
                        )
                        top_jumps.sort(key=lambda x: abs(x["delta"]), reverse=True)
                        top_jumps = top_jumps[:20]

            last_price[tk] = p

    # 3. Brier score on resolved tickers (first observed price vs last observed price)
    brier_first: list[float] = []
    brier_last: list[float] = []
    for tk, info in resolutions.items():
        if info["outcome"] not in ("yes", "no"):
            continue
        y = 1.0 if info["outcome"] == "yes" else 0.0
        if tk in first_tick_resolved:
            brier_first.append((first_tick_resolved[tk][1] - y) ** 2)
        if tk in last_tick_resolved:
            brier_last.append((last_tick_resolved[tk][1] - y) ** 2)

    checked = jump_reverted + jump_continued + jump_flat
    payload = {
        "session_id": SESSION_ID,
        "generated_at_utc": now_utc,
        "sources": [
            "data/sh8b3f2a9c_8753329b_time_price.jsonl",
            "data/sh8b3f2a9c_74c494d2_resolutions.jsonl",
        ],
        "ticks": {
            "total": total_ticks,
            "bad_lines": bad_lines,
            "distinct_tickers": len(tickers_seen),
            "min_ts": min_ts,
            "max_ts": max_ts,
            "top_prefixes": prefix_counts.most_common(12),
            "spread_sample_n": len(spreads),
            "spread_mean_usd": round(statistics.mean(spreads), 4) if spreads else None,
            "spread_median_usd": round(statistics.median(spreads), 4) if spreads else None,
        },
        "jumps_ge_010": {
            "total": jump_count,
            "up": jump_up,
            "down": jump_down,
            "reverted_next_tick": jump_reverted,
            "continued_next_tick": jump_continued,
            "flat_next_tick": jump_flat,
            "reversion_rate": round(jump_reverted / checked, 4) if checked else None,
            "continuation_rate": round(jump_continued / checked, 4) if checked else None,
            "top_prefixes": jump_by_prefix.most_common(10),
            "top_jumps": top_jumps[:10],
        },
        "resolutions": {
            "total_resolved_tickers": len(resolutions),
            "by_outcome": dict(res_outcome_counts),
            "top_prefixes": res_prefix_counts.most_common(10),
            "matched_with_ticks": len(brier_first),
            "brier_first_observed": round(statistics.mean(brier_first), 4) if brier_first else None,
            "brier_last_observed": round(statistics.mean(brier_last), 4) if brier_last else None,
        },
    }

    raw = json.dumps(payload, indent=2)
    OUT_JSON.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    lines = [
        "# Time-Price Microstructure & Resolutions Study",
        "",
        f"- **Session ID:** `{SESSION_ID}`",
        f"- **Generated (UTC):** `{now_utc}`",
        f"- **Payload JSON:** `data/sh_f100c565_time_price_study.json` (SHA-256 prefix: `{sha}`)",
        "- **Sources:** `data/sh8b3f2a9c_8753329b_time_price.jsonl`, `data/sh8b3f2a9c_74c494d2_resolutions.jsonl`",
        "",
        "## 1. Archive Overview",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Total ticks streamed | {total_ticks:,} |",
        f"| Corrupt/unparsed lines | {bad_lines:,} |",
        f"| Distinct tickers | {len(tickers_seen):,} |",
        f"| Timestamp span (epoch s) | `{min_ts}` → `{max_ts}` |",
        f"| Mean / Median bid-ask spread (USD) | `${payload['ticks']['spread_mean_usd']}` / `${payload['ticks']['spread_median_usd']}` |",
        "",
        "## 2. Top Series Prefixes by Tick Count",
        "",
        "| Series Prefix | Ticks |",
        "|---|---:|",
    ]
    for pref, cnt in prefix_counts.most_common(12):
        lines.append(f"| `{pref}` | {cnt:,} |")

    lines += [
        "",
        "## 3. Intraday Price Jumps (≥ $0.10): Mean Reversion vs. Continuation",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Total ≥ $0.10 jumps | {jump_count:,} |",
        f"| Up jumps / Down jumps | {jump_up:,} / {jump_down:,} |",
        f"| Next-tick reverted | {jump_reverted:,} ({(payload['jumps_ge_010']['reversion_rate'] or 0)*100:.1f}%) |",
        f"| Next-tick continued | {jump_continued:,} ({(payload['jumps_ge_010']['continuation_rate'] or 0)*100:.1f}%) |",
        f"| Next-tick flat | {jump_flat:,} |",
        "",
        "| Rank | Ticker | From | To | Delta (USD) |",
        "|---:|---|---:|---:|---:|",
    ]
    for i, j in enumerate(top_jumps[:10], 1):
        lines.append(f"| {i} | `{j['ticker']}` | ${j['from']:.3f} | ${j['to']:.3f} | {j['delta']:+.3f} |")

    lines += [
        "",
        "## 4. Resolved Markets & Calibration (Brier Score)",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Resolved tickers | {len(resolutions):,} |",
        f"| Outcomes | `{dict(res_outcome_counts)}` |",
        f"| Matched with tick archive | {len(brier_first):,} |",
        f"| Brier score (first observed price) | `{payload['resolutions']['brier_first_observed']}` |",
        f"| Brier score (last observed price) | `{payload['resolutions']['brier_last_observed']}` |",
        "",
    ]

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT_JSON} (sha256:{sha})")
    print(f"Wrote {OUT_MD} ({len(lines)} lines)")
    print(
        f"Ticks: {total_ticks:,} | Tickers: {len(tickers_seen):,} | "
        f"Jumps >=$0.10: {jump_count:,} | Resolved: {len(resolutions):,}"
    )


if __name__ == "__main__":
    main()
