"""24/7 tracking: price×time slope, jump detection ≥ $0.10, news links."""
from sh_arena8804f45e.tracking import EventTrack, JUMP_THRESHOLD_CENTS, synthetic_series


def mk(series):
    t = EventTrack("E1", "BTC above 100k", "crypto", "KXBTC")
    for ts, px in series:
        t.observe(ts, px, 10, "test")
    return t


def test_jump_detection_threshold():
    t = mk([(0, 50), (3600, 55), (7200, 66), (10800, 65)])
    assert len(t.news_links) == 1
    j = t.news_links[0]
    assert j["delta_cents"] == 11 and j["direction"] == "up"
    assert j["news_search"].startswith("https://news.google.com/search?q=")
    assert j["news_check"] == "unverified_search_url"


def test_no_jump_below_threshold():
    t = mk([(0, 50), (3600, 55), (7200, 59)])
    assert t.news_links == []
    assert (59 - 50) < JUMP_THRESHOLD_CENTS     # 9c < 10c threshold


def test_downward_jump_flagged():
    t = mk([(0, 70), (3600, 58)])
    assert t.news_links[0]["direction"] == "down"
    assert t.news_links[0]["delta_cents"] == -12


def test_time_price_slope():
    t = mk([(0, 40), (3600, 42), (7200, 44), (10800, 46)])
    tp = t.time_price()
    assert tp["n"] == 4
    assert abs(tp["slope_cents_per_hour"] - 2.0) < 0.05
    assert tp["range_cents"] == [40, 46]


def test_insufficient_observations():
    t = mk([(0, 40)])
    assert t.time_price()["slope_cents_per_hour"] is None


def test_resolution_requires_yes_or_no():
    t = mk([(0, 40), (3600, 45)])
    try:
        t.settle("won", {}, "src")
        raise AssertionError("should have raised")
    except ValueError:
        pass
    t.settle("yes", {"btc": 101000}, "https://www.cfbenchmarks.com/")
    d = t.to_dict()
    assert d["resolution"] == "yes" and d["settlement_source"].startswith("https://")


def test_synthetic_series_injectable_jump():
    s = synthetic_series(50, 24, drift=0, noise=0.0, jump_at=5, jump=15)
    assert s[5][1] - s[4][1] == 15
