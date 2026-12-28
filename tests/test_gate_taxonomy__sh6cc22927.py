"""Gate-taxonomy crosswalk tests (session sh_6cc22927, Issue #211)."""
from savehumanity.config import Config, categorize_series
from savehumanity.gate_taxonomy import (
    CONTEXT_PROFILE_GATES, EXECUTION_ONLY_GATES, HARD_GATE_KEYS,
    LEGACY_G01_G10_CROSSWALK, crosswalk_markdown, classify_profile,
    normalize_gate_name, profile_table,
)
from savehumanity.gates import evaluate_gates as legacy_evaluate
from savehumanity.validation import (
    EXECUTION_PROFILE_GATES, canonical_gate_key,
)


def test_every_legacy_g_name_maps_to_its_crosswalk_key():
    assert [r["gate_id"] for r in LEGACY_G01_G10_CROSSWALK] == [f"G{i:02d}" for i in range(1, 11)]
    for row in LEGACY_G01_G10_CROSSWALK:
        assert canonical_gate_key(row["legacy_name"]) == row["gate_key"]


def test_profiles_are_ten_distinct_gates_each():
    for roster in EXECUTION_PROFILE_GATES.values():
        assert len(roster) == 10 and len(set(roster)) == 10
    assert len(CONTEXT_PROFILE_GATES) == 10 and len(set(CONTEXT_PROFILE_GATES)) == 10


def test_hard_gates_present_in_every_profile():
    for roster in list(EXECUTION_PROFILE_GATES.values()) + [CONTEXT_PROFILE_GATES]:
        assert set(HARD_GATE_KEYS) <= set(roster)


def test_legacy_api_emits_exactly_the_crosswalked_keys():
    ctx = {"retrieved_at_iso": "2026-12-28T00:00:00+00:00", "provenance_ok": True,
           "edge": 0.1, "ev_per_contract": 0.1, "estimator_disagreement": 0.05,
           "luck_z_home": 0.1, "luck_z_away": -0.2, "injury_status_known": True,
           "rest_diff_days": 0, "travel_miles_diff": 100, "spread_dollars": 0.02,
           "open_interest": 500, "demo_only_confirmed": True,
           "duplicate_client_order_id": False, "daily_risk_units_after": 1.0}
    result = legacy_evaluate(ctx)
    emitted = [g["gate_key"] for g in result["gates"]]
    assert emitted == [r["gate_key"] for r in LEGACY_G01_G10_CROSSWALK]
    assert classify_profile(emitted) == "legacy_context"


def test_classify_profile_and_normalize():
    assert classify_profile(EXECUTION_PROFILE_GATES["sports"]) == "sports"
    assert classify_profile(EXECUTION_PROFILE_GATES["market_slate"]) == "market_slate"
    assert classify_profile(["FRESHNESS", "BOGUS"]) == "unknown"
    assert normalize_gate_name("PROVENANCE_VERIFIED") == "provenance"
    assert normalize_gate_name("RISK_LIMITS_DEMO_ONLY_NO_DUPLICATES") == "risk_limits"


def test_crosswalk_markdown_and_profile_table_cover_all_keys():
    md = crosswalk_markdown()
    for row in LEGACY_G01_G10_CROSSWALK:
        assert row["legacy_name"] in md and f"`{row['gate_key']}`" in md
    for row in EXECUTION_ONLY_GATES:
        assert row["gate_key"] in md
    table = profile_table()
    assert len(table) == 30  # 3 profiles x 10 gates
    assert {r["gate_key"] for r in table if r["hard"]} == set(HARD_GATE_KEYS)


def test_snowm_series_categorize_as_weather():
    cfg = Config()
    assert categorize_series("KXDCSNOWM", cfg) == "Weather"
    assert categorize_series("KXBOSSNOWM-27JAN", cfg) == "Weather"
    # mystery/joke series stays Other; real prefixes unaffected
    assert categorize_series("KXQUICKSETTLE", cfg) == "Other"
    assert categorize_series("KXHIGH", cfg) == "Weather"
    assert categorize_series("KXNBAGAME", cfg) == "NBA"
    assert categorize_series("KXVLEAGUE1SPREAD", cfg) == "Soccer"
    assert categorize_series("KXARTISTSTREAMSY", cfg) == "Culture"
