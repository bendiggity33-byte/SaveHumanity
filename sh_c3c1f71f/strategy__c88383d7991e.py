"""strategy — strategy registry + pre-registration freezer.

A strategy may not place its first bet until a pre-registration file is
frozen: signal definition, thresholds, universe, and the EXACT settlement
rule. The freeze is recorded in the hash-chained ledger, so any post-hoc
change is detectable. Structural changes require a NEW preregistration;
bounded parameter changes are allowed only via the self-improvement loop
with recorded OOS evidence.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from . import uids
from .model_core import canonical, sha256_hex

PKG_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(PKG_DIR, "config")
PREREG_DIR = os.path.join(PKG_DIR, "data", "generated", "preregistrations")

REQUIRED_FIELDS = ("id", "name", "event_type", "signal", "entry_thresholds",
                   "exit_rules", "universe", "settlement_rule", "sizing")


def load_strategies(config_dir: str = CONFIG_DIR) -> List[Dict[str, Any]]:
    for fn in sorted(os.listdir(config_dir)):
        if fn.startswith("strategies__") and fn.endswith(".json"):
            with open(os.path.join(config_dir, fn), "r", encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError("strategies config missing")


def load_limits(config_dir: str = CONFIG_DIR) -> Dict[str, Any]:
    for fn in sorted(os.listdir(config_dir)):
        if fn.startswith("limits__") and fn.endswith(".json"):
            with open(os.path.join(config_dir, fn), "r", encoding="utf-8") as f:
                return json.load(f)
    return {}


def validate_strategy_def(s: Dict[str, Any]) -> List[str]:
    missing = [f for f in REQUIRED_FIELDS if f not in s or s[f] in (None, "", [], {})]
    return [f"missing required preregistration field: {f}" for f in missing]


def freeze_preregistration(strategy: Dict[str, Any],
                           ledger_append=None) -> Dict[str, Any]:
    """Freeze a pre-registration file BEFORE the strategy's first bet.

    Returns {ok, path, content_hash, error}. The hash covers ONLY the
    strategy definition (id, signal, thresholds, universe, settlement rule)
    so freezing is idempotent across time; metadata (frozen_at, session) is
    stored outside the hashed definition. If a prereg file for the strategy
    id already exists, its definition hash must match exactly or the freeze
    is refused (tamper signal).
    """
    os.makedirs(PREREG_DIR, exist_ok=True)
    problems = validate_strategy_def(strategy)
    if problems:
        return {"ok": False, "error": "; ".join(problems), "path": None, "content_hash": None}
    definition = {k: strategy[k] for k in strategy}
    chash = sha256_hex(canonical(definition))
    existing = find_prereg(strategy["id"])
    if existing is not None:
        with open(existing, "r", encoding="utf-8") as f:
            prev = json.load(f)
        if prev.get("content_hash") != chash:
            return {"ok": False, "error": "preregistration already exists with different "
                    f"definition (tamper signal): {existing}", "path": existing,
                    "content_hash": chash, "tamper": True}
        return {"ok": True, "path": existing, "content_hash": chash, "already_frozen": True}
    record = {"definition": definition,
              "frozen_at_s": int(time.time()),
              "session": "arena-c3c1f71f-savehumanity",
              "content_hash": chash}
    path = os.path.join(PREREG_DIR, uids.unique_name(
        f"prereg-{strategy['id']}", ".json", kind="prereg"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(record, f, sort_keys=True, indent=1)
    if ledger_append is not None:
        ledger_append("prereg", {"strategy": strategy["id"], "content_hash": chash,
                                 "path": path, "frozen_at_s": record["frozen_at_s"]})
    return {"ok": True, "path": path, "content_hash": chash, "already_frozen": False}


def find_prereg(strategy_id: str) -> Optional[str]:
    if not os.path.isdir(PREREG_DIR):
        return None
    slug = uids.slugify(strategy_id)
    for fn in sorted(os.listdir(PREREG_DIR)):
        if fn.startswith(f"prereg-{slug}__") and fn.endswith(".json"):
            return os.path.join(PREREG_DIR, fn)
    return None


def verify_preregistrations() -> Dict[str, Any]:
    """Re-hash every frozen definition; mismatches are tamper flags."""
    out = {"checked": 0, "ok": 0, "tampered": []}
    if not os.path.isdir(PREREG_DIR):
        return out
    for fn in sorted(os.listdir(PREREG_DIR)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(PREREG_DIR, fn)
        with open(path, "r", encoding="utf-8") as f:
            record = json.load(f)
        stored = record.get("content_hash")
        recomputed = sha256_hex(canonical(record.get("definition", {})))
        out["checked"] += 1
        if stored == recomputed:
            out["ok"] += 1
        else:
            out["tampered"].append({"path": path, "stored": stored,
                                    "recomputed": recomputed})
    return out
