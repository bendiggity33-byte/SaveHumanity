"""Dashboard data exports — strictly separated surfaces.

  * projection.json — SAFE TO PUBLISH NOW: estimator disagreement headline,
    blend underneath, sims, parlays (rho vs naive), luck z, injuries banner
    (revision + retrieval times), sharp moves, methodology flags.
  * bets.json — GATED SURFACE ONLY: candidates that passed >=75% gates
    (and mandatory gates), with sizing, reasoning, execution status.
These files are never merged; the HTML pages load exactly one of them.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..timeutil import now_iso


def _write(path: Path, doc: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    return path


def export_dashboard(*, out_dir: Path, projections: list[dict], bet_decisions: list[dict],
                     injuries_banner: dict | None = None, parlays: list[dict] | None = None,
                     sharp_moves: list[dict] | None = None, settlements: list[dict] | None = None,
                     data_label: str = "DEMO/evaluate-only — no live verified data in this snapshot") -> dict:
    gen = now_iso()
    proj = {
        "surface": "projection (safe to publish)",
        "generated_at": gen, "data_label": data_label,
        "headline_rule": "Estimator disagreement is the headline confidence; blends are reference only.",
        "projections": projections,
        "parlays": parlays or [],
        "injuries_banner": injuries_banner or {"note": "no injury snapshot loaded yet"},
        "sharp_moves": sharp_moves or [],
    }
    bets = {
        "surface": "bet (gated: >=75% of 10 gates + mandatory gates)",
        "generated_at": gen, "data_label": data_label,
        "bets": [d for d in bet_decisions if d.get("allows_trade")],
        "settlements": settlements or [],
    }
    trades = {
        "generated_at": gen, "data_label": data_label,
        "all_decisions": bet_decisions,
        "note": "Full audit list including REJECTED candidates with gate reasoning.",
    }
    paths = {
        "projection": _write(out_dir / "projection.json", proj),
        "bets": _write(out_dir / "bets.json", bets),
        "trades": _write(out_dir / "trades.json", trades),
    }
    return {"generated_at": gen, "paths": {k: str(v) for k, v in paths.items()}}
