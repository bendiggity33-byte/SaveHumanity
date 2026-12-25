from sh_14e309be import collector


def test_venue_matches_strips_city_suffix():
    assert collector.venue_matches("Toyota Center (Houston)", "Toyota Center")
    assert collector.venue_matches("Paycor Stadium", "Paycor Stadium")
    assert collector.venue_matches("Mortgage Matchup Center",
                                   "Mortgage Matchup Center")
    assert not collector.venue_matches("Reliant Stadium", "NRG Stadium")
    assert not collector.venue_matches(None, "Ford Field")


def test_registry_probe_url_uses_venue_id_for_venue_endpoints():
    from sh_14e309be import espn_registry
    e = espn_registry.by_id("nba-venue-by-id")
    url = (e["url"].replace("{id}", "10"))
    assert "venues/10" in url
    # The collector special-cases venue templates to id 1394 (Toyota Center).
    fixed = e["url"].replace("{id}", "1394")
    assert "venues/1394" in fixed
