import json
import os

from sh_dcdc714b import state_store, uids


def _evt(ticker="KXDTEST-A", t=1000, price=50):
    return {"t": t, "ticker": ticker, "price": price, "src": "ws"}


def test_append_dedup_and_flush(tmp_path):
    store = state_store.TickStore(str(tmp_path), today="20261225")
    assert store.append(_evt())
    assert not store.append(_evt())  # identical (ticker, t, price)
    assert store.append(_evt(t=1001))
    assert store.append(_evt(ticker="KXDTEST-B", t=1000))
    assert store.stats["kept"] == 3
    assert store.stats["deduped"] == 1
    store.flush()
    path = store.ticks_path()
    assert os.path.exists(path)
    assert uids.is_hashed_name(os.path.basename(path))
    with open(path, encoding="utf-8") as fh:
        rows = [json.loads(ln) for ln in fh]
    assert len(rows) == 3


def test_resume_same_day_does_not_duplicate(tmp_path):
    store1 = state_store.TickStore(str(tmp_path), today="20261225")
    store1.append(_evt(t=2000))
    store1.append(_evt(t=2001))
    store1.flush()

    store2 = state_store.TickStore(str(tmp_path), today="20261225")
    assert store2.stats["kept"] == 2  # loaded today's rows
    assert not store2.append(_evt(t=2000))  # dedup across restart
    assert store2.append(_evt(t=2002))
    store2.flush()
    summary = store2.day_summary()
    assert summary["rows"] == 3
    assert summary["t_min"] == 2000 and summary["t_max"] == 2002
    assert "KXDTEST-A" in summary["tickers"]


def test_day_rotation_creates_new_file(tmp_path):
    store = state_store.TickStore(str(tmp_path), today="20261225")
    store.append(_evt(t=10))
    store.flush()
    day1 = store.ticks_path()
    store.today = "20261226"
    store.append(_evt(t=20))
    store.flush()
    day2 = store.ticks_path()
    assert day1 != day2
    assert os.path.exists(day1) and os.path.exists(day2)


def test_prune_old_days(tmp_path):
    for day in ("20261220", "20261221", "20261222", "20261225"):
        store = state_store.TickStore(str(tmp_path), today=day,
                                      keep_days=2)
        store.append(_evt(t=1))
        store.flush()
    # keep_days=2 → only the two most recent days survive.
    remaining = sorted(fn for fn in os.listdir(tmp_path)
                       if fn.startswith("ticks-"))
    assert [fn.split("__")[0].removeprefix("ticks-") for fn in remaining] == \
        ["20261222", "20261225"]


def test_raw_sample_capped(tmp_path):
    store = state_store.TickStore(str(tmp_path), today="20261225",
                                  raw_sample_cap=3)
    for i in range(6):
        store.append_raw(f'{{"i": {i}}}')
    store.flush()
    with open(store.raw_path(), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    assert len(lines) == 3
    # A second process resumes the cap correctly (no new raw rows).
    store2 = state_store.TickStore(str(tmp_path), today="20261225",
                                   raw_sample_cap=3)
    store2.append_raw('{"i": 99}')
    store2.flush()
    with open(store2.raw_path(), encoding="utf-8") as fh:
        assert len(fh.read().splitlines()) == 3


def test_stats_file_written(tmp_path):
    store = state_store.TickStore(str(tmp_path), today="20261225")
    store.append(_evt(t=5))
    store.flush()
    assert os.path.exists(store.stats_path())
    with open(store.stats_path(), encoding="utf-8") as fh:
        snap = json.load(fh)
    assert snap["rows_total"] == 1
    assert snap["day"] == "20261225"
    assert snap["session"] == "arena-dcdc714b-savehumanity"
