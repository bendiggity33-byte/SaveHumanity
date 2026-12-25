#!/usr/bin/env python3
"""sh_030118ca dashboard builder — projection/bet split dashboard.

The dashboard is split into two surfaces that are NEVER mixed:
  - Projection (safe to publish now): two-estimator disagreement headline +
    blended projection underneath + only verified-source claims.
  - Bet (gated): trades only when gates pass >= 75%; shown ONLY as a
    "considered / rejected" table. Bets are never auto-executed by the dashboard.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


def projection_surface(events: List[Dict]) -> List[str]:
    lines = ["<h2>Projection (safe to publish)</h2>",
             "<p>Headline = disagreement between the two estimators. Blend underneath. Never auto-executed.</p>",
             "<table><thead><tr><th>Event</th><th>Type</th><th>Estimator 1</th><th>Estimator 2</th><th>Disagreement</th><th>Blend</th></tr></thead><tbody>"]
    for e in events:
        lines.append(f"<tr><td>{e.get('event_id','?')}</td><td>{e.get('event_type','?')}</td>"
                     f"<td>{e.get('p_model', 0):.3f}</td><td>{e.get('p_mc', 0):.3f}</td>"
                     f"<td>{e.get('disagreement', 0)*100:.1f}pp</td>"
                     f"<td>{(e.get('p_model', 0) + e.get('p_mc', 0))/2:.3f}</td></tr>")
    lines.append("</tbody></table>")
    return lines


def bet_surface(trades: List[Dict]) -> List[str]:
    lines = ["<h2>Bet (gated)</h2>",
             "<p>Only trades whose gate pass-rate >= 75% appear here. Nothing executes automatically.</p>",
             "<table><thead><tr><th>Trade</th><th>Event</th><th>Market</th><th>Status</th><th>ROI</th></tr></thead><tbody>"]
    for t in trades:
        etype = t.get("event_type", "?")
        status = t.get("status", "?")
        roi = t.get("roi")
        roi_s = f"{roi:.3f}" if roi is not None else "—"
        lines.append(f"<tr><td>{t.get('trade_id','?')}</td><td>{t.get('event_id','?')}</td><td>{t.get('market','?')}</td><td>{status}</td><td>{roi_s}</td></tr>")
    lines.append("</tbody></table>")
    return lines


def build_dashboard(events: List[Dict], trades: List[Dict],
                    output_path: str, title: str = "sh_030118ca") -> str:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    settled = [t for t in trades if t.get("status") == "settled"]
    avg_roi = (sum(t.get("roi", 0) for t in settled) / len(settled)) if settled else None
    parts = []
    parts.append("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">")
    parts.append("<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">")
    parts.append(f"<title>{title} — research &amp; analysis dashboard</title>")
    parts.append("<style>body{font-family:system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#1f2937}")
    parts.append("table{width:100%;border-collapse:collapse;margin:1rem 0}th,td{padding:0.5rem;border-bottom:1px solid #e5e7eb;text-align:left}")
    parts.append("th{background:#f3f4f6}.badge{display:inline-block;padding:0.2rem 0.5rem;border-radius:0.25rem;background:#fef3c7;color:#92400e;font-size:0.75rem}")
    parts.append("h1{color:#111827}.projection-surface{background:#eff6ff;border-left:4px solid #3b82f6;padding:1rem}")
    parts.append(".bet-surface{background:#fffbeb;border-left:4px solid #f59e0b;padding:1rem}")
    parts.append("</style></head><body>")
    parts.append(f"<h1>{title}</h1>")
    parts.append(f"<p><span class=\"badge\">Session {title}</span> &middot; last updated {now} &middot; demo environment only — NOT real-money trading</p>")
    parts.append("<div class=\"projection-surface\">")
    parts.extend(projection_surface(events))
    parts.append("</div>")
    parts.append("<div class=\"bet-surface\">")
    parts.extend(bet_surface(trades))
    parts.append("</div>")
    parts.append("<h2>Aggregate metrics</h2><ul>")
    parts.append(f"<li>Estimated projection events: {len(events)}</li>")
    parts.append(f"<li>Open trades: {len([t for t in trades if t.get('status')=='open'])}</li>")
    parts.append(f"<li>Settled trades: {len(settled)}</li>")
    parts.append(f"<li>Avg ROI (settled): {avg_roi if avg_roi is not None else '—'}</li>")
    parts.append("</ul>")
    parts.append("<h2>Flagged for review (not blocked)</h2>")
    parts.append("<p>See docs/limitations_log__d6eb2bd909e42f47.md — full log of unverified items. ")
    parts.append("Two-estimator disagreement is the headline; blended estimate is the secondary signal.</p>")
    parts.append("</body></html>")
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    return output_path
