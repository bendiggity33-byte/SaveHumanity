"""CLI: python -m sh_8b476043 [--db data/savehumanity.db] [--out DIR]
[--as-of-ts EPOCH] [--slate-date YYYY-MM-DD]

Read-only against the DB (SQLite mode=ro). The only network attempt is an
unauthenticated GET of the public demo markets endpoint (no keys read,
no order ever sent); failures are logged into the payload and the run
continues — a failed connection never blocks the research.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request
from pathlib import Path

from .report__sh8b476043 import (build_payload, render_daily_slate,
                                 render_dashboard_html, render_trade_report)

ROOT = Path(__file__).resolve().parent.parent
DEMO_PUBLIC_URL = "https://external-api-read.demo.kalshi.co/trade-api/v2/markets?limit=1"


def auth_probe(timeout_s=15):
    """Read-only, unauthenticated reachability probe. Never sends orders,
    never reads key material; reports only error class/string."""
    env_names = sorted(k for k in os.environ if k.startswith("KALSHI_"))
    result = {"env_key_names_present": env_names,
              "note": "names only; values are never read or printed by this pack",
              "demo_url": DEMO_PUBLIC_URL, "attempted_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        req = urllib.request.Request(DEMO_PUBLIC_URL, headers={"User-Agent": "SaveHumanityResearch-sh8b476043/1.0"})
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            body = resp.read(2000).decode("utf-8", "replace")
            result.update({"status": "REACHABLE", "http_status": resp.status,
                           "body_prefix": body[:200]})
    except Exception as e:  # noqa: BLE001 - logged, run continues by design
        result.update({"status": "UNREACHABLE_FROM_SANDBOX",
                       "error": f"{type(e).__name__}: {e}"})
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description="sh8b476043 read-only research pack")
    ap.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "artifacts__sh8b476043"))
    ap.add_argument("--as-of-ts", type=float, default=None,
                    help="epoch seconds for seconds-to-close math (default: now)")
    ap.add_argument("--slate-date", default="2026-12-26")
    ap.add_argument("--skip-probe", action="store_true")
    args = ap.parse_args(argv)

    as_of = args.as_of_ts or time.time()
    payload = build_payload(args.db, as_of_ts=as_of, slate_date=args.slate_date)
    payload["kalshi_demo_probe"] = ({"status": "SKIPPED"} if args.skip_probe else auth_probe())

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "payload__sh8b476043.json").write_text(json.dumps(payload, indent=1, default=str) + "\n")
    (out / "TRADE_ANALYSIS__sh8b476043.md").write_text(render_trade_report(payload))
    (out / "DAILY_SLATE__sh8b476043.md").write_text(render_daily_slate(payload))
    (out / "dashboard__sh8b476043.html").write_text(render_dashboard_html(payload))
    summary = {
        "generated_at_utc": payload["generated_at_utc"],
        "signals": payload["gates"]["n_signals"],
        "bets": payload["gates"]["stored_bets"],
        "gate_decision_mismatches": payload["gates"]["n_mismatches"],
        "staking_violations_over_cap": payload["staking"]["legacy_v1_over_cap_signals"],
        "trades": len(payload["staking"]["trades"]),
        "settled_trades": sum(1 for t in payload["staking"]["trades"] if t["status"] == "settled"),
        "valid_tick_share_pct": payload["time_price"]["valid_share_pct"],
        "valid_only_jumps_ge_10c_1h": payload["time_price"]["jumps_ge_10c_valid_only_within_1h"],
        "sports_full_game_today": len(payload["slate"]["sports_full_game_today"]),
        "sports_props_today": len(payload["slate"]["sports_props_today"]),
        "weather_closing_today": payload["weather"]["weather_closing_2026_12_26"],
        "kalshi_demo_probe_status": payload["kalshi_demo_probe"]["status"],
        "artifacts": sorted(p.name for p in out.iterdir()),
    }
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
