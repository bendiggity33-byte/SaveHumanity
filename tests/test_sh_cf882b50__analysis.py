"""Session sh_cf882b50: valid-book jump detection must reject the empty-book
and placeholder-book artifacts that dominate the stored price_moves feed."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "sh_cf882b50_analysis", ROOT / "scripts" / "sh_cf882b50__jump_slate_weather_analysis.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def test_valid_mid_rejects_empty_and_placeholder_books():
    assert MOD.valid_mid(0.0, 0.0) is None      # no book yet -> mid 0.00 artifact
    assert MOD.valid_mid(0.0, 1.0) is None      # one-sided placeholder -> 0.50 ghost
    assert MOD.valid_mid(0.01, 1.0) is None     # placeholder -> 0.505 ghost
    assert MOD.valid_mid(0.99, 1.0) is None     # terminal book, not a news jump
    assert MOD.valid_mid(0.40, 0.90) is None    # wider than max valid spread
    assert MOD.valid_mid(0.60, 0.40) is None    # crossed book
    assert MOD.valid_mid(0.48, 0.52) == 0.50    # genuine two-sided book


def test_detect_jumps_ignores_empty_book_artifact():
    # 0/0 book ticking to 0.985 (the stored-feed pattern) must NOT register.
    ticks = [
        ("T1", 1000.0, 0.0, 0.0, 100000.0),
        ("T1", 1100.0, 0.98, 0.99, 99900.0),
        ("T1", 1200.0, 0.97, 0.99, 99800.0),
    ]
    assert MOD.detect_jumps(ticks) == []


def test_detect_jumps_finds_genuine_move_and_clusters():
    ticks = [
        ("T1", 1000.0, 0.48, 0.52, 50000.0),
        ("T1", 1300.0, 0.68, 0.72, 49700.0),   # +0.20 mid jump
        ("T1", 1500.0, 0.73, 0.77, 49500.0),   # +0.05: below threshold
        ("T1", 9000.0, 0.10, 0.14, 41000.0),   # dt>1800 from prev: no jump
    ]
    clusters = MOD.detect_jumps(ticks)
    assert len(clusters) == 1
    c = clusters[0]
    assert c["ticker"] == "T1"
    assert c["peak_delta_usd"] == 0.2
    assert c["direction"] == "up"
    assert MOD.match_news(c, MOD.NEWS_TRIGGERS) is None  # unknown ticker


def test_classify_price_moves_buckets_artifacts():
    rows = [
        {"from_price": 0.0, "to_price": 0.985, "move_usd": 0.985, "news_status": "NO_NEWS_FOUND"},
        {"from_price": 0.58, "to_price": 0.995, "move_usd": 0.415, "news_status": "LINKED"},
        {"from_price": 0.40, "to_price": 0.55, "move_usd": 0.15, "news_status": "NO_NEWS_FOUND"},
    ]
    out = MOD.classify_price_moves(rows)
    assert out["from_zero_empty_book_artifact"] == 1
    assert out["to_terminal_099_resolution"] == 1
    assert out["genuine_midrange_move"] == 1
    assert out["news_linked"] == 1
    assert out["total"] == 3


def test_news_triggers_have_sources():
    for t in MOD.NEWS_TRIGGERS:
        assert t["sources"], t["ticker_prefix"]
        assert all(u.startswith("https://") for u in t["sources"])
