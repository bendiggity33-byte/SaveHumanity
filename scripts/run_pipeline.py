#!/usr/bin/env python3
"""Run one autonomous cycle. Usage: python scripts/run_pipeline.py [--mode synthetic|auto] [--demo-trades]"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings
from savehumanity.pipeline import run_cycle
from savehumanity.db import connect
from savehumanity.reports import build_reports, build_master_links

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="auto")
    ap.add_argument("--demo-trades", action="store_true", help="also requires KALSHI_ALLOW_DEMO_TRADES=1 env")
    a = ap.parse_args()
    s = Settings()
    if a.demo_trades: s.allow_demo_trading = True
    summary = run_cycle(s, mode=a.mode)
    c = connect(s.db_path)
    from savehumanity.pipeline import ensure_preregistrations  # noqa
    built = build_reports(c, summary)
    summary["reports"] = built
    try:
        import subprocess
        br = subprocess.run(["git","branch","--show-current"],capture_output=True,text=True).stdout.strip() or "main"
    except Exception: br = "main"
    ml = build_master_links(branch=br); summary["master_links"] = str(ml)
    print(json.dumps(summary, default=str, indent=2)[:12000])
    print("REPORT:", built["report"]); print("DASHBOARD:", built["dashboard"])
    return 0

if __name__ == "__main__": raise SystemExit(main())
