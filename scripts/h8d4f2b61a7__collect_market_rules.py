"""Collect contract settlement rules for the category universe (UID h8d4f2b61a7).

Why
---
The 2026-12-29 audit found `markets.rules_primary` empty for all 37,472 rows, so
the weather category could not tell an "any rain" contract from a
">= 2 inches" contract. Pricing the second with the first produced a confident
1.0. The rule text is the only honest source for a threshold, and it comes from
the exchange's own market payload.

Design
------
Same pattern that fixed the binary-DB race for climatology: READ-ONLY collection
into a small JSONL that the pipeline imports. No orders, no DB writes here.
Credentials are the demo keypair from Actions secrets; nothing is printed except
a boolean presence check (never the key, never a signature).

Output
------
``data/market_rules__sh4c8a1f2e.jsonl`` — one row per ticker:
    ticker, rules_primary, rules_secondary, status, result, close_time,
    expiration_value, settlement_sources, retrieved_at, source
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from savehumanity.config import Config  # noqa: E402
from savehumanity.kalshi_client import KalshiClient  # noqa: E402
from savehumanity.kalshi_markets import fetch_open_markets, row_from_market  # noqa: E402

# Series the category models actually price. Weather first (the live model), then
# the sports-series families so a rule is on file wherever a signal could fire.
DEFAULT_SERIES = (
    "KXRAINSHARD2", "KXRAINPHILM", "KXRAINWPBM", "KXRAINTTNM", "KXRAINTPAM",
    "KXRAINSTLM", "KXRAINSLCM", "KXRAINSGFM", "KXRAINSFOM", "KXRAINSEAM",
    "KXTEMPNYCHS", "KXTEMPMIAH", "KXTEMPLAXHS", "KXTEMPCHIHS",
    "KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME", "KXNCAAMBGAME", "KXNCAAWBGAME",
)


def client_from_env(summary: dict) -> KalshiClient | None:
    key_id = os.environ.get("KALSHI_KEY_ID", "")
    pem = os.environ.get("KALSHI_PRIVATE_KEY", "")
    summary["credentials_present"] = bool(key_id and pem)
    if not (key_id and pem):
        summary["error"] = "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY absent (Actions secrets only)"
        return None
    try:
        return KalshiClient(key_id=key_id, private_key_pem=pem)
    except Exception as e:  # noqa: BLE001 - never echo key material
        summary["error"] = f"client init failed: {type(e).__name__}"
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/market_rules__sh4c8a1f2e.jsonl"))
    ap.add_argument("--summary", default=str(ROOT / "data/market_rules_collection__sh4c8a1f2e.json"))
    ap.add_argument("--max-pages", type=int, default=6)
    ap.add_argument("--series", nargs="*", default=list(DEFAULT_SERIES))
    a = ap.parse_args()

    summary = {"started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "series": {}, "fetched": 0, "with_rules": 0, "errors": []}
    client = client_from_env(summary)
    cfg = Config()
    rows: dict[str, dict] = {}
    if client is not None:
        for status in ("open", "settled"):
            try:
                raw, pages, trunc = fetch_open_markets(
                    client, max_pages=a.max_pages, status=status, exclude_mve=True)
            except Exception as e:  # noqa: BLE001
                summary["errors"].append(f"{status} listing failed: {type(e).__name__}: {e}"[:200])
                continue
            summary[f"{status}_listing"] = {"n": len(raw), "pages": pages, "truncated": trunc}
            for m in raw:
                r = row_from_market(m, cfg, time.time())
                if r and r.get("rules_primary"):
                    rows[r["ticker"]] = r
        for series in a.series or ():
            try:
                raw, pages, trunc = fetch_open_markets(
                    client, max_pages=2, series_ticker=series)
            except Exception as e:  # noqa: BLE001
                summary["errors"].append(f"series {series}: {type(e).__name__}")
                continue
            got = 0
            for m in raw:
                r = row_from_market(m, cfg, time.time())
                if r and r.get("rules_primary"):
                    rows[r["ticker"]] = r
                    got += 1
            summary["series"][series] = {"markets": len(raw), "with_rules": got}
    summary["fetched"] = sum(v.get("markets", 0) for v in summary["series"].values()) \
        + sum(v.get("n", 0) for k, v in summary.items() if k.endswith("_listing"))
    summary["with_rules"] = len(rows)

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for ticker in sorted(rows):
            r = rows[ticker]
            fh.write(json.dumps({
                "ticker": ticker,
                "rules_primary": r.get("rules_primary"),
                "rules_secondary": r.get("rules_secondary"),
                "status": r.get("market_status"),
                "result": r.get("result"),
                "close_time": r.get("close_time"),
                "expiration_value": r.get("expiration_value"),
                "settlement_sources": r.get("settlement_sources"),
                "retrieved_at": r.get("retrieved_at"),
                "source": "kalshi_demo",
            }, sort_keys=True) + "\n")
    summary["written"] = len(rows)
    summary["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    Path(a.summary).write_text(json.dumps(summary, indent=1, sort_keys=True))
    print(json.dumps({k: summary[k] for k in ("credentials_present", "fetched",
                                              "with_rules", "written", "errors")}, indent=1))
    # Missing credentials is not a failure of the collector: report and exit 0 so
    # the workflow does not mask a real collection problem behind a red run.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
