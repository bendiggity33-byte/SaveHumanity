from sh_c3c1f71f import timeprice, tracker
from sh_c3c1f71f.kalshi_api import KalshiClient
from sh_c3c1f71f.model_core import MarketSnapshot


def test_snapshot_rows_carry_price_usd_and_epoch_seconds():
    c = KalshiClient(backend="mock")
    now = c.mock.now_s
    c.mock.upsert_market("KXTRACK-1", "tracked", "generic", 40, now + 7200, 0.4)
    out = tracker.record_snapshot(c, now_s=now)
    row = [r for r in out["rows"] if r["ticker"] == "KXTRACK-1"][0]
    assert row["t_s"] == now and row["price_c"] == 40
    assert abs(row["price_usd"] - 0.40) < 1e-9
    assert row["t_iso"].endswith("Z")


def test_jump_detection_10c_and_news_links():
    series = [
        {"ticker": "A", "t_s": 100, "price_c": 50, "event_type": "crypto",
         "title": "BTC up"},
        {"ticker": "A", "t_s": 200, "price_c": 63, "event_type": "crypto",
         "title": "BTC up"},
        {"ticker": "A", "t_s": 300, "price_c": 60, "event_type": "crypto",
         "title": "BTC up"},
        {"ticker": "B", "t_s": 100, "price_c": 50, "event_type": "sports",
         "title": "KAN beats DUKE"},
        {"ticker": "B", "t_s": 200, "price_c": 52, "event_type": "sports",
         "title": "KAN beats DUKE"},
    ]
    import json, os, tempfile
    with tempfile.TemporaryDirectory() as td:
        old = tracker.TRACK_DIR
        tracker.TRACK_DIR = td
        try:
            series_path = tracker._series_path()
            with open(series_path, "w") as f:
                for r in series:
                    f.write(json.dumps(r) + "\n")
            jumps = tracker.detect_jumps()
            assert len(jumps) == 1
            j = jumps[0]
            assert j["ticker"] == "A" and j["delta_c"] == 13
            assert j["attribution_status"] == "pending-news-review"
            assert j["news_links"] and all("http" in l["url"] for l in j["news_links"])
        finally:
            tracker.TRACK_DIR = old


def test_market_stats_and_mean_reversion():
    pts = [{"t_s": 0, "price_c": 50}, {"t_s": 900, "price_c": 55},
           {"t_s": 1800, "price_c": 53}, {"t_s": 2700, "price_c": 51},
           {"t_s": 3600, "price_c": 52}]
    st = timeprice.market_stats(pts)
    assert st["enough"] and st["n"] == 5
    assert st["start_price_c"] == 50 and st["end_price_c"] == 52
    assert st["drift_c_per_h"] == 2.0
    assert st["n_jumps_ge_10c"] == 0
    assert st["ar1"] < 0  # alternating -> negative autocorrelation


def test_aggregate_by_event_type():
    series = []
    for i, t in enumerate(range(0, 5400, 1800)):
        series.append({"ticker": "X1", "t_s": t, "price_c": 50 + i,
                       "event_type": "weather", "title": "x"})
        series.append({"ticker": "X2", "t_s": t, "price_c": 30 - i,
                       "event_type": "crypto", "title": "y"})
    agg = timeprice.aggregate_by_event_type(series)
    assert set(agg) == {"weather", "crypto"}
    assert agg["weather"]["enough"] and agg["crypto"]["n_markets"] == 1


def test_convergence_study_buckets():
    series = [{"ticker": "Z", "t_s": 0, "price_c": 20},
              {"ticker": "Z", "t_s": 3500, "price_c": 60}]
    conv = timeprice.convergence_study(series, {"Z": 7200})
    buckets = [c["bucket_h_to_settlement"] for c in conv]
    assert "0-1h" in buckets or "1-3h" in buckets
