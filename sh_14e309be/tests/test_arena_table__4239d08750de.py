import os

from sh_14e309be import arena_table


def test_row_counts():
    rows = arena_table.rows_as_dicts()
    assert len(arena_table.ROWS) == 62
    assert sum(1 for r in rows if r["league"] == "NBA") == 30
    assert sum(1 for r in rows if r["league"] == "NFL") == 32
    # 30 NBA arenas + 30 unique NFL stadiums (MetLife + SoFi shared)
    assert len(arena_table.unique_venues()) == 60


def test_every_row_is_sourced():
    for r in arena_table.rows_as_dicts():
        assert r["osm_url"] or r["wikipedia_page"], r
        assert len(r["sources"]) >= 2, r
        assert r["collected_at"] == "2026-12-25"


def test_unique_team_rows():
    keys = [(r[0], r[1]) for r in arena_table.ROWS]
    assert len(keys) == len(set(keys))


def test_coordinates_in_plausible_range():
    for r in arena_table.rows_as_dicts():
        assert 24.0 <= r["lat"] <= 50.0, r
        assert -125.0 <= r["lon"] <= -65.0, r


def test_cross_checks_agree_within_100m():
    for venue, (_lat, _lon, delta_m) in arena_table.CROSS_CHECKS.items():
        assert delta_m <= 100, (venue, delta_m)


def test_haversine_known_distance():
    # OSM vs Wikipedia pin for Chase Center should be ~tens of meters.
    d = arena_table.haversine_m(37.7679001, -122.3874223,
                                37.76806, -122.38750)
    assert 10 <= d <= 40


def test_shared_stadiums_share_object():
    rows = arena_table.rows_as_dicts()
    giants = [r for r in rows if r["team_abbr"] == "NYG"][0]
    jets = [r for r in rows if r["team_abbr"] == "NYJ"][0]
    assert giants["osm_id"] == jets["osm_id"] == 24221553
    chargers = [r for r in rows
                if r["team_abbr"] == "LAC" and r["league"] == "NFL"][0]
    rams = [r for r in rows
            if r["team_abbr"] == "LAR" and r["league"] == "NFL"][0]
    assert chargers["osm_id"] == rams["osm_id"] == 860635712
    # The NBA LAC (Clippers) is a distinct venue (Intuit Dome).
    clippers = [r for r in rows
                if r["team_abbr"] == "LAC" and r["league"] == "NBA"][0]
    assert clippers["osm_id"] == 435997602


def test_delta_vs_flagged_finds_the_known_errors():
    import sh_14e309be.reportgen as rg
    path = os.path.join(rg.PKG_DIR, rg.FLAGGED_CSV)
    deltas = {d["token"]: d for d in arena_table.delta_vs_flagged(path)}
    # Old DAL pin was actually AT&T Stadium (Cowboys) — ~25 km off.
    assert deltas["DAL"]["delta_m"] > 5000
    assert "WRONG VENUE" in deltas["DAL"]["verdict"]
    # Old SFO pin was Levi's Stadium (49ers) — ~45 km from Chase Center.
    assert deltas["SFO"]["delta_m"] > 20000
    assert "WRONG VENUE" in deltas["SFO"]["verdict"]
    # BUF: new 2026 stadium, ~380 m from the old pin.
    assert 100 < deltas["BUF"]["delta_m"] < 1000
    # OKC pin was correct.
    assert deltas["OKC"]["delta_m"] < 50
    # College tokens documented, not silently dropped.
    assert any(d["verdict"].startswith("out-of-scope")
               for d in deltas.values())
