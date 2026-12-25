"""Injury ingestion: archive with timestamp + sha256, consecutive diffs."""
from sh_arena8804f45e.data_sources import (diff_injury_reports, save_injury_pdf,
                                       rest_profile, travel_profile, travel_km,
                                       Game, provenance_gate, Provenance)

A = ("PLAYER | TEAM | STATUS | REASON\n"
     "Jayson Tatum | BOS | Probable | Left ankle sprain\n"
     "Jimmy Butler | GSW | Questionable | Right knee tendinitis\n")
B = ("PLAYER | TEAM | STATUS | REASON\n"
     "Jayson Tatum | BOS | Available | Left ankle sprain\n"
     "Jimmy Butler | GSW | Out | Right knee tendinitis\n")


def test_diff_detects_status_changes():
    d = diff_injury_reports(A, B)
    assert d["n_changes"] == 2
    for prev, curr in d["status_changes"].values():
        assert prev in ("Probable", "Questionable")
        assert curr in ("Available", "Out")


def test_diff_identical_reports_is_empty():
    assert diff_injury_reports(A, A)["n_changes"] == 0


def test_archive_has_timestamp_and_hash(tmp_path):
    p, h = save_injury_pdf(B.encode(), tmp_path, "20261225T081500Z")
    assert p.exists() and p.suffix == ".pdf"
    meta = p.with_suffix(".json").read_text()
    assert h in meta and "retrieved_at" in meta and "source" in meta


def test_archive_is_content_addressed(tmp_path):
    p1, h1 = save_injury_pdf(A.encode(), tmp_path, "t1")
    p2, h2 = save_injury_pdf(A.encode(), tmp_path, "t2")
    # same bytes -> same content hash; the timestamp stays in the slug
    assert h1 == h2 and p1.name.split("__")[0] == p2.name.split("__")[0]
    assert p1.exists() and p2.exists()


def test_rest_profile_b2b_and_3_in_4():
    games = [Game("2026-12-22", "BOS", "MIA", 100, 90, {}, "final"),
             Game("2026-12-23", "BOS", "NYK", 100, 90, {}, "final"),
             Game("2026-12-24", "BOS", "LAL", 100, 90, {}, "final")]
    r = rest_profile("BOS", "2026-12-25", games)
    assert r["b2b"] is True and r["in_3_of_4"] is True


def test_rest_profile_needs_prior_games():
    r = rest_profile("XXX", "2026-12-25", [])
    assert r["rest_days"] is None and r["note"]


def test_travel_distance_known_route():
    km = travel_km("BOS", "LAL")
    assert 4100 < km < 4400           # Boston -> Los Angeles ≈ 4 170 km


def test_travel_profile_from_last_venue():
    games = [Game("2026-12-22", "NYK", "MIA", 100, 90, {}, "final")]
    t = travel_profile("MIA", "BOS", "2026-12-25", games)
    assert t["from"] == "NYK" and t["travel_km"] and t["to"] == "BOS"


def test_provenance_gate_flags_missing_and_stale():
    from datetime import datetime, timezone, timedelta
    ok = Provenance("a", "https://x", datetime.now(timezone.utc).isoformat())
    stale = Provenance("b", "https://y",
                       (datetime.now(timezone.utc) - timedelta(days=5)).isoformat(),
                       stale=True)
    g = provenance_gate([ok, stale], 48)
    assert not g["passed"] and g["stale"] == ["b"]
    assert provenance_gate([ok], 48)["passed"]


def test_status_never_leaks_across_teams():
    from sh_arena8804f45e.data_sources import injury_impact_from_text
    txt = "Jayson Tatum BOS Out ankle Jimmy Butler GSW Questionable knee"
    imp = injury_impact_from_text(txt, ["BOS", "GSW"])
    assert imp["BOS"]["status_counts"] == {"Out": 1}
    assert imp["GSW"]["status_counts"] == {"Questionable": 1}


def test_injury_pdf_url_matches_official_pattern():
    from sh_arena8804f45e.data_sources import injury_pdf_candidates
    urls = injury_pdf_candidates("2026-12-25")
    assert urls[0] == ("https://ak-static.cms.nba.com/referee/injury/"
                       "Injury-Report_2026-12-25_08_00AM.pdf")
    assert all(u.startswith("https://ak-static.cms.nba.com/referee/injury/") for u in urls)


def test_pdf_text_extraction_is_best_effort_not_fabricated():
    from sh_arena8804f45e.data_sources import pdf_extract_text
    assert pdf_extract_text(b"not a pdf") == ""
    assert pdf_extract_text(b"%PDF-1.4 stream (BOS) Tj endstream") != ""
