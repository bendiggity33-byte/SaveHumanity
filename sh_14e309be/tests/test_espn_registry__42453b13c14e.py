from sh_14e309be import espn_registry


def test_registry_shape():
    entries = espn_registry.entries_as_dicts()
    assert len(entries) >= 15
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids))
    for e in entries:
        assert e["status"] in {"verified-ok", "failed", "blocked"}
        assert e["url"].startswith("https://")
        assert e["evidence"]
        assert e["schema_notes"]
        assert e["verified_at"] == "2026-12-25"
        assert e["session"] == "arena-14e309be-savehumanity"


def test_summary_counts():
    s = espn_registry.summary()
    assert s["total"] == len(espn_registry.ENTRIES)
    assert s["verified_ok"] >= 12
    assert s["by_status"].get("failed", 0) >= 1  # standings documented
    assert s["by_status"].get("blocked", 0) >= 1  # stats.nba.com documented


def test_answer_to_issue_21_documented():
    blob = " ".join(e["schema_notes"] + " " + e["evidence"]
                    for e in espn_registry.ENTRIES)
    assert "traditional" in blob.lower() or "categories" in blob.lower()
    assert "opponent" in blob.lower()
    assert "advanced" in blob.lower()


def test_by_id():
    e = espn_registry.by_id("nominatim-search")
    assert e["provider"] == "openstreetmap"
    assert e["status"] == "verified-ok"
