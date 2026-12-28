"""Gate-taxonomy crosswalk: the three ten-gate rosters, made auditable.

Session arena/6cc22927-savehumanity (Issue #211), answering open question
#12 in reports/OPEN_QUESTIONS.md: "Which gates are actually the persisted
ten?"  Three rosters coexist in the codebase:

* ``sports``        -- ``validation.evaluate_gates`` (official-schedule games)
* ``market_slate``  -- ``validation.evaluate_market_gates`` (SH-STRAT-005)
* ``legacy_context``-- ``gates.evaluate_gates`` (G01..G10 standalone API)

All three emit exactly ten weighted gates and require >=75% (8/10) plus the
hard gates, but they are NOT the same ten checks, and two thresholds differ
(the legacy context API is more permissive on spread/OI and EV).  This module
is the single published crosswalk: every legacy/display name maps to the
stable ``gate_key`` from ``validation.canonical_gate_key``, per-profile
rosters are re-exported from their owning modules (never redefined here),
and threshold differences that matter for audit are stated, not hidden.

This module changes no decision logic; it exists so reports and audits stop
guessing which ten gates a persisted row came from.
"""
from __future__ import annotations

from .validation import (
    ADVISORY_GATE_KEYS,
    CONTEXT_PROFILE_GATES,
    EXECUTION_PROFILE_GATES,
    MARKET_PROFILE_GATES,
    SPORT_PROFILE_GATES,
    canonical_gate_key,
)

# Hard gates are identical across every profile (provenance + risk limits).
HARD_GATE_KEYS: tuple[str, ...] = ("provenance", "risk_limits")

# The legacy G01..G10 display names (savehumanity/gates.py) -> canonical key,
# with the execution-profile counterpart where one exists.  ``None`` means the
# concept is weighted in legacy_context but only advisory (rest_travel) or
# absent (edge_vs_market is market-slate only) in the execution profiles.
LEGACY_G01_G10_CROSSWALK: tuple[dict, ...] = (
    {"gate_id": "G01", "legacy_name": "DATA_FRESHNESS", "gate_key": "freshness",
     "in_sports": True, "in_market_slate": True, "advisory": False,
     "threshold_note": "legacy: single 48h age limit; execution: per-feed SLAs "
                       "(schedule 24h, injuries 12h, stats 168h, market 1h)"},
    {"gate_id": "G02", "legacy_name": "PROVENANCE_VERIFIED", "gate_key": "provenance",
     "in_sports": True, "in_market_slate": True, "advisory": False, "hard": True,
     "threshold_note": "identical hard gate everywhere: official source + payload hash"},
    {"gate_id": "G03", "legacy_name": "EDGE_VS_MARKET", "gate_key": "edge_vs_market",
     "in_sports": False, "in_market_slate": True, "advisory": False,
     "threshold_note": "market-slate only; max-gap sanity (<=0.20) and ask>=0.10 apply there, "
                       "legacy API checks only edge>=0.03"},
    {"gate_id": "G04", "legacy_name": "EXPECTED_VALUE_AFTER_FEES", "gate_key": "edge_ev",
     "in_sports": True, "in_market_slate": True, "advisory": False,
     "threshold_note": "legacy: EV>0.00; execution: EV>=min_ev_per_contract_usd (0.03)"},
    {"gate_id": "G05", "legacy_name": "ESTIMATOR_AGREEMENT", "gate_key": "agreement",
     "in_sports": True, "in_market_slate": True, "advisory": False,
     "threshold_note": "same 0.15 cap; market-slate measures MC-vs-market-complement disagreement"},
    {"gate_id": "G06", "legacy_name": "LUCK_WITHIN_NOISE_BAND", "gate_key": "luck_band",
     "in_sports": True, "in_market_slate": False, "advisory": False,
     "threshold_note": "sports only (relied-on team inside |z|<=2); market slate has no team form"},
    {"gate_id": "G07", "legacy_name": "INJURY_STATUS_KNOWN", "gate_key": "injury_risk",
     "in_sports": True, "in_market_slate": False, "advisory": False,
     "threshold_note": "sports only (swing<=0.10 and no unpriced OUT); market slate has no injury feed"},
    {"gate_id": "G08", "legacy_name": "REST_AND_TRAVEL_COMPUTED", "gate_key": "rest_travel",
     "in_sports": False, "in_market_slate": False, "advisory": True,
     "threshold_note": "weighted ONLY in legacy_context; advisory (non-voting) in both execution profiles"},
    {"gate_id": "G09", "legacy_name": "LIQUIDITY", "gate_key": "liquidity",
     "in_sports": True, "in_market_slate": True, "advisory": False,
     "threshold_note": "legacy: spread<=0.10 and OI>0; execution: spread<=0.06 and OI>=50 "
                       "(market slate requires EVERY leg to pass)"},
    {"gate_id": "G10", "legacy_name": "RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES", "gate_key": "risk_limits",
     "in_sports": True, "in_market_slate": True, "advisory": False, "hard": True,
     "threshold_note": "identical hard gate everywhere: demo-only, 1-unit ladder, daily cap, no duplicate"},
)

# Concepts weighted in an execution profile but absent from legacy G01..G10.
EXECUTION_ONLY_GATES: tuple[dict, ...] = (
    {"gate_key": "sample_mc", "profiles": ("sports", "market_slate"),
     "note": "simulation count >= min_simulations and MC stderr <= max; legacy API has no MC gate"},
    {"gate_key": "concentration", "profiles": ("sports", "market_slate"),
     "note": "per-event exposure incl. new trade <= 20% bankroll; legacy API folds this into G10 daily cap"},
    {"gate_key": "event_integrity", "profiles": ("market_slate",),
     "note": "exactly two complementary legs, one batch, equal future close; no legacy counterpart"},
)


def normalize_gate_name(name: str) -> str:
    """Stable canonical key for any display/legacy/G-id-adjacent gate name."""
    return canonical_gate_key(name)


def classify_profile(gate_keys) -> str:
    """Name the roster a set of canonical keys belongs to.

    Returns ``sports``, ``market_slate``, ``legacy_context``, or ``unknown``
    (any roster that is not exactly one published ten-gate profile -- e.g. a
    partial or mixed audit extract).  Advisory keys (rest_travel in execution
    profiles) are ignored for classification.
    """
    keys = {normalize_gate_name(k) for k in (gate_keys or [])}
    # Execution profiles treat rest_travel as advisory (excluded); the legacy
    # context roster weights it, so it is excluded only for that comparison.
    weighted = keys - set(ADVISORY_GATE_KEYS)
    for profile, roster in EXECUTION_PROFILE_GATES.items():
        if weighted == set(roster):
            return profile
    if keys == set(CONTEXT_PROFILE_GATES):
        return "legacy_context"
    return "unknown"


def profile_table() -> list[dict]:
    """Per-profile gate rosters with hard/advisory flags, for reports."""
    rows: list[dict] = []
    for profile, roster in (
        ("sports", SPORT_PROFILE_GATES),
        ("market_slate", MARKET_PROFILE_GATES),
        ("legacy_context", CONTEXT_PROFILE_GATES),
    ):
        for key in roster:
            rows.append({
                "profile": profile,
                "gate_key": key,
                "hard": key in HARD_GATE_KEYS,
                "advisory": key in ADVISORY_GATE_KEYS,
            })
    return rows


def crosswalk_markdown() -> str:
    """Markdown crosswalk table (G01..G10 + execution-only gates)."""
    lines = [
        "| ID | Legacy (gates.py) name | Canonical gate_key | sports | market_slate | legacy_context | Hard/Advisory | Threshold difference vs execution |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in LEGACY_G01_G10_CROSSWALK:
        flags = []
        if row.get("hard"):
            flags.append("HARD")
        if row.get("advisory"):
            flags.append("ADVISORY in execution")
        legacy_weighted = row["gate_key"] in CONTEXT_PROFILE_GATES
        lines.append(
            f"| {row['gate_id']} | {row['legacy_name']} | `{row['gate_key']}` "
            f"| {'yes' if row['in_sports'] else '—'} "
            f"| {'yes' if row['in_market_slate'] else '—'} "
            f"| {'yes' if legacy_weighted else '—'} "
            f"| {', '.join(flags) or '—'} | {row['threshold_note']} |"
        )
    for row in EXECUTION_ONLY_GATES:
        lines.append(
            f"| — | (execution only) | `{row['gate_key']}` "
            f"| {'yes' if 'sports' in row['profiles'] else '—'} "
            f"| {'yes' if 'market_slate' in row['profiles'] else '—'} | — | — | {row['note']} |"
        )
    return "\n".join(lines)
