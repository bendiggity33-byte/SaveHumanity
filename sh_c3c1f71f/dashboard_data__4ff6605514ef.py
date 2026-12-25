"""dashboard_data — manifest + JSON artifacts for the dual-surface dashboard.

Surfaces are physically separate (never mixed):
  - projection surface (safe to publish now): estimator outputs, disagreement
    headline, sim outputs, weather fair values, parlays;
  - bet surface (gated): sealed picks, executed trades, ledger verification,
    ROI tables, limitations, flagged items.

Every artifact is hash-named; a manifest JSON lists current paths so the
static site needs no hardcoded filenames.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from . import uids

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
GEN_DIR = os.path.join(PKG_DIR, "data", "generated")
SITE_DATA_DIR = os.path.join(GEN_DIR, "site")


def _write(name: str, payload: Dict[str, Any]) -> str:
    os.makedirs(SITE_DATA_DIR, exist_ok=True)
    path = os.path.join(SITE_DATA_DIR, uids.unique_name(name, ".json", kind="site-data"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, sort_keys=True, indent=1)
    return path


def _rel(p: str) -> str:
    return os.path.relpath(p, PKG_DIR).replace(os.sep, "/")


def emit(bundle: Dict[str, Any], report_path: str) -> Dict[str, Any]:
    """Write the dashboard JSON artifacts + manifest; returns manifest."""
    now = int(time.time())
    proj = {
        "surface": "projection",
        "generated_at_s": now,
        "environment": bundle.get("environment"),
        "headline": "estimator disagreement",
        "candidates": bundle.get("projections", []),
        "weather": bundle.get("weather", {}).get("opportunities", []),
        "parlays": bundle.get("parlays", {}),
        "timeprice": bundle.get("timeprice", {}),
    }
    bets = {
        "surface": "bet",
        "generated_at_s": now,
        "environment": bundle.get("environment"),
        "portfolio": bundle.get("portfolio", {}),
        "trades": bundle.get("trades", []),
        "rejections": bundle.get("rejections", []),
        "gate_stats": bundle.get("gate_stats", []),
        "ledger": bundle.get("ledger", {}),
        "backtest_summary": {
            k: bundle.get("backtest", {}).get(k)
            for k in ("brier_A_power", "brier_B_market", "brier_blend",
                      "log_loss_blend", "blend_weights", "roi_total", "by_league",
                      "calibration_bins")},
        "luck": bundle.get("luck", {}),
        "jumps": bundle.get("jumps", []),
        "questions": bundle.get("questions", []),
        "limitations": bundle.get("limitations", []),
        "flagged": bundle.get("flagged", []),
        "selfimprove": bundle.get("selfimprove", {}),
    }
    p_proj = _write("dashboard-projection", proj)
    p_bets = _write("dashboard-bets", bets)
    manifest = {
        "generated_at_s": now,
        "environment": bundle.get("environment"),
        "run_id": bundle.get("run_id"),
        "settlement_stamp": bundle.get("ledger", {}).get("stamp", ""),
        "files": {
            "projection": _rel(p_proj),
            "bets": _rel(p_bets),
            "report_md": _rel(report_path) if report_path else None,
        },
        "notes": "projection surface is safe to publish; bet surface is gated "
                 "and never mixed into the projection file",
    }
    manifest_path = os.path.join(SITE_DATA_DIR, uids.unique_name(
        "dashboard-manifest", ".json", kind="site-data"))
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, sort_keys=True, indent=1)
    return {**manifest, "manifest_path": manifest_path}


def load_manifest() -> Optional[Dict[str, Any]]:
    if not os.path.isdir(SITE_DATA_DIR):
        return None
    candidates = [fn for fn in sorted(os.listdir(SITE_DATA_DIR))
                  if fn.startswith("dashboard-manifest__")]
    if not candidates:
        return None
    path = os.path.join(SITE_DATA_DIR, candidates[-1])
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def latest_json(kind_prefix: str) -> Optional[Dict[str, Any]]:
    if not os.path.isdir(GEN_DIR):
        return None
    for fn in sorted(os.listdir(GEN_DIR), reverse=True):
        if fn.startswith(kind_prefix) and fn.endswith(".json"):
            with open(os.path.join(GEN_DIR, fn), "r", encoding="utf-8") as f:
                return json.load(f)
    return None
