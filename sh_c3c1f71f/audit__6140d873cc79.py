"""audit — run log, connection-failure log, limitation log, flagged items.

Every pipeline run appends structured records here; nothing is silently
dropped. "If a connection fails, log the issue and continue other meaningful
work" is implemented as audit.log_failure() + non-fatal exceptions upstream.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List

from . import uids

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PKG_DIR, "data", "generated")
AUDIT_DIR = os.path.join(DATA_DIR, "audit")

LIMITATIONS: List[Dict[str, Any]] = [
    {
        "id": "LIM-EGRESS-KALSHI",
        "title": "Sandbox cannot reach the Kalshi demo API",
        "detail": ("Outbound network from this build sandbox is restricted to "
                   "github.com/api.github.com/codeload.github.com/PyPI hosts. "
                   "https://external-api.demo.kalshi.co and https://demo-api.kalshi.co "
                   "both failed (connection refused/DNS blocked). Live demo calls therefore "
                   "run only inside GitHub Actions workflows with repo secrets "
                   "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY; the in-sandbox pipeline runs the "
                   "identical code path against the local mock exchange and stamps every "
                   "artifact environment=mock-sandbox."),
        "status": "open",
        "workaround": "Actions workflows (auth-check / research-cycle / live-tracker) execute live; artifacts committed back carry environment=live-actions.",
    },
    {
        "id": "LIM-SECRETS",
        "title": "KALSHI_KEY_ID / KALSHI_PRIVATE_KEY repo secrets not settable from sandbox",
        "detail": ("gh secret list returns HTTP 403 (token lacks admin:secrets via API from "
                   "this integration token). The repo owner must add the two secrets once; "
                   "workflows then authenticate for real. No secret values are ever committed."),
        "status": "open",
        "workaround": "Manual one-time secret setup by repo owner; auth-check workflow verifies and reports.",
    },
    {
        "id": "LIM-SPORTS-EGRESS",
        "title": "Official sports/ weather feeds unreachable from sandbox",
        "detail": ("stats.nba.com / site.api.espn.com / api.weather.gov are not reachable "
                   "from the sandbox; collectors ship with recorded fixtures (clearly labeled "
                   "status=fixture) and run live inside GitHub Actions (data-refresh workflow)."),
        "status": "open",
        "workaround": "data-refresh workflow runs collectors with full egress and records per-source status.",
    },
    {
        "id": "LIM-GH-PROJECTS",
        "title": "GitHub Projects (v2) board creation unavailable in this sandbox CLI",
        "detail": ("gh 2.23 has no `gh project` command and the GraphQL token in the sandbox "
                   "does not expose projectsV2. Issue #35 (and per-task issues) serve as the "
                   "coordination board with status labels; flagged for manual Project import."),
        "status": "open",
        "workaround": "Issues used as coordination records; integration agent may create the Project.",
    },
]


def _ensure_dirs() -> None:
    os.makedirs(AUDIT_DIR, exist_ok=True)


def _path(kind: str) -> str:
    _ensure_dirs()
    fname = uids.unique_name(f"audit-{kind}", ".jsonl", kind=f"audit-{kind}")
    return os.path.join(AUDIT_DIR, fname)


def record(kind: str, event: str, **fields: Any) -> Dict[str, Any]:
    """Append one audit record; returns the record for logging."""
    rec = {"t_s": int(time.time()), "kind": kind, "event": event, **fields}
    p = _path(kind)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    return rec


def log_failure(component: str, detail: str, **extra: Any) -> Dict[str, Any]:
    """Connection/step failure — logged, never fatal to the whole cycle."""
    return record("failures", "failure", component=component, detail=detail, **extra)


def log_trade_event(event: str, **fields: Any) -> Dict[str, Any]:
    return record("trades", event, **fields)


def limitations_block() -> List[Dict[str, Any]]:
    return LIMITATIONS


def read_all(kind: str) -> List[Dict[str, Any]]:
    p = _path(kind)
    if not os.path.exists(p):
        return []
    with open(p, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def flagged_items() -> List[Dict[str, Any]]:
    """Open flags surfaced in reports and the dashboard (Flagged for Review)."""
    return [
        {"id": "FLAG-WS-AUTH", "title": "WebSocket v2 login handshake",
         "detail": ("WS auth verified structurally from Kalshi official starter code "
                    "(signed GET /trade-api/ws/v2 headers on handshake), but not exercised "
                    "against the live demo endpoint from this sandbox."),
         "source": "https://github.com/Kalshi/kalshi-starter-code-python"},
        {"id": "FLAG-ORDER-SCHEMA", "title": "Demo order payload schema",
         "detail": ("Modern unified-book payload (POST /portfolio/events/orders, bid/ask, "
                    "price in dollars) is primary; a legacy yes/no payload fallback exists. "
                    "Which schema the demo host accepts is confirmed by the first live "
                    "Actions run (auth-check + one 1-contract probe)."),
         "source": "https://github.com/ryanfrigo/kalshi-ai-trading-bot"},
        {"id": "FLAG-ARENA-COORDS", "title": "Arena coordinate table provenance",
         "detail": ("Coordinates compiled from general venue knowledge, not re-fetched "
                    "from an official source in this sandbox; refresh task queued in the "
                    "data-refresh workflow."),
         "source": "sh_c3c1f71f/data/arena-coordinates CSV"},
        {"id": "FLAG-NEWS-LINKS", "title": "Jump news attribution",
         "detail": ("Price jumps >= $0.10 are logged with candidate news-search links; "
                    "automated attribution needs a search API key not present."),
         "source": "tracker module"},
    ]
