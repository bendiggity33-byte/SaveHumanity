"""Injury report tracker: store every report with its timestamp, diff
consecutive reports to detect status changes, and expose the revision +
retrieval times for the dashboard banner.

Injuries feed the simulator as minutes/production adjustments: a player
losing minutes redistributes production to teammates, and the win
probability swing is measured per game.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

from h3ddd1ed648b__config import data_path


def store_report(pdf_bytes: bytes, revision_time: float, retrieval_time: float) -> dict:
    """Store one injury PDF (bytes) with timestamps. Returns its index row."""
    digest = hashlib.sha256(pdf_bytes).hexdigest()
    index_path = data_path("injury_reports_index")
    index = json.loads(index_path.read_text()) if index_path.exists() else {"reports": []}
    row = {
        "sha256": digest,
        "bytes": len(pdf_bytes),
        "revision_time": revision_time,
        "retrieval_time": retrieval_time,
        "stored_at": time.time(),
    }
    index["reports"].append(row)
    index["revision_time"] = revision_time
    index["retrieval_time"] = retrieval_time
    index_path.write_text(json.dumps(index, indent=2))
    return row


def diff_reports(prev: dict[str, str], curr: dict[str, str]) -> list[dict]:
    """Diff two {player: status} maps. Returns status-change rows."""
    changes = []
    for player in sorted(set(prev) | set(curr)):
        if prev.get(player) != curr.get(player):
            changes.append({
                "player": player,
                "from": prev.get(player, "not_listed"),
                "to": curr.get(player, "not_listed"),
                "detected_at": time.time(),
            })
    return changes


def injury_adjustment(player: dict, team: str) -> dict:
    """Convert an injury status into a simulator points adjustment.

    OUT starters cost ~2.5 points, Questionable ~0.8, minutes losses
    scale linearly. Production redistributes to teammates (net effect
    is negative because replacement production is less efficient).
    """
    status = player.get("status", "active")
    minutes_share = player.get("minutes_share", 0.0)
    if status == "out":
        delta = -2.5 * max(minutes_share, 0.15)
    elif status == "questionable":
        delta = -0.8 * max(minutes_share, 0.10)
    elif status == "doubtful":
        delta = -1.5 * max(minutes_share, 0.12)
    else:
        delta = 0.0
    return {"team": team, "player": player.get("name", "unknown"), "points_delta": round(delta, 2)}
