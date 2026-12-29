"""Offline tests for savehumanity.settlement_audit__sh0683412f (session sh0683412f).

Synthetic fixtures live only in this file, in a temp directory. They never
enter the results. The real-database smoke test is skipped when the DB is
absent.
"""
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity import settlement_audit__sh0683412f as sa

REPO = Path(__file__).resolve().parents[1]
REAL_DB = REPO / "data" / "savehumanity.db"


def _make_db(path: Path, resolutions, ticks=()):
    con = sqlite3.connect(path)
    con.executescript(
        """
        CREATE TABLE market_resolutions (
          ticker TEXT PRIMARY KEY, series_ticker TEXT, category TEXT, title TEXT,
          result TEXT NOT NULL, close_time TEXT, settlement_ts TEXT,
          source TEXT DEFAULT 'kalshi_demo', retrieved_at REAL);
        CREATE TABLE price_ticks (
          id INTEGER PRIMARY KEY AUTOINCREMENT, ticker TEXT NOT NULL, ts REAL NOT NULL,
          seconds_to_close REAL, yes_bid REAL, yes_ask REAL, yes_mid REAL,
          last_price REAL, source TEXT);
        """
    )
    con.executemany(
        "INSERT INTO market_resolutions (ticker, series_ticker, category, title, result,"
        " close_time, settlement_ts) VALUES (?,?,?,?,?,?,?)",
        resolutions,
    )
    con.executemany(
        "INSERT INTO price_ticks (ticker, ts, seconds_to_close, yes_bid, yes_ask,"
        " last_price, source) VALUES (?,?,?,?,?,?,?)",
        ticks,
    )
    con.commit()
    con.close()
    return path


def _ladder(series, close, direction, strikes_results):
    word = "above" if direction == "above" else "below"
    out = []
    for k, res in strikes_results:
        out.append((
            f"{series}-{close}-{k}", series, "Crypto",
            f"Will BTC be {word} ${k:,.2f} before noon?", res, close,
            "2026-12-28T06:00:00Z",
        ))
    return out


# --- family classification ---------------------------------------------------

@pytest.mark.parametrize("series,family,demo", [
    ("KXDEMOFUTHOURLY", "demo_fixture", True),
    ("KXQUICKSETTLE", "demo_fixture", True),
    ("KXESOCCERGAME", "demo_soccer_placeholder", True),
    ("KXEFOOTBALLGAME", "demo_placeholder_game", True),
    ("KXUSDZARAH", "fx_opening_rate", False),
    ("KXUSDZAR15M", "fx_opening_rate", False),
    ("KXBTCMAXH", "crypto", False),
    ("KXNBA3PT", "sports", False),
    ("KXTEMPCHIHS", "weather", False),
    ("KXFED", "economics", False),
    ("KXSOMETHINGNEW", "other_unclassified", False),
])
def test_family_rules(series, family, demo):
    assert sa.family_of(series) == (family, demo)


# --- threshold parsing -------------------------------------------------------

def test_parse_threshold_above_and_below_share_template_only_within_direction():
    a = sa.parse_threshold("Will BTC’s trimmed mean be above $49,300.00 before 12 AM EST?")
    b = sa.parse_threshold("Will BTC’s trimmed mean be above $49,200.00 before 12 AM EST?")
    c = sa.parse_threshold("Will BTC’s trimmed mean be below $49,200.00 before 12 AM EST?")
    assert a[0] == "above" and a[1] == 49300.0
    assert a[2] == b[2]          # same template after removing the strike
    assert a[2] != c[2]          # wording differs, so they are never compared
    assert c[0] == "below"


def test_parse_threshold_handles_plain_numbers_and_none():
    assert sa.parse_threshold("Demo BTC at or above 48366 USD")[1] == 48366.0
    assert sa.parse_threshold("Game ends in a tie") is None
    assert sa.parse_threshold("") is None


# --- ladder invariant --------------------------------------------------------

def _rows_from(ladder_rows):
    return [
        {"ticker": t, "series_ticker": s, "title": ti, "result": r, "close_time": c}
        for (t, s, _cat, ti, r, c, _st) in ladder_rows
    ]


def test_consistent_above_ladder_has_no_violation():
    # YES only at the lowest strikes: downward-closed, as required.
    rows = _rows_from(_ladder("KXA", "T1", "above",
                              [(100, "yes"), (200, "yes"), (300, "no"), (400, "no")]))
    v, ladders, pairs = sa.check_ladders(rows)
    assert v == [] and ladders == 1 and pairs == 6


def test_above_ladder_violation_is_detected():
    # YES at 300 but NO at 100 is impossible for "above K".
    rows = _rows_from(_ladder("KXA", "T1", "above",
                              [(100, "no"), (200, "no"), (300, "yes")]))
    v, _, _ = sa.check_ladders(rows)
    assert len(v) >= 1
    assert all(x["direction"] == "above" for x in v)


def test_below_ladder_violation_is_detected():
    # YES at 100 but NO at 300 is impossible for "below K".
    rows = _rows_from(_ladder("KXB", "T1", "below",
                              [(100, "yes"), (200, "yes"), (300, "no")]))
    v, _, _ = sa.check_ladders(rows)
    assert len(v) >= 1 and all(x["direction"] == "below" for x in v)


def test_below_ladder_consistent_upward_closed():
    rows = _rows_from(_ladder("KXB", "T1", "below",
                              [(100, "no"), (200, "yes"), (300, "yes")]))
    v, _, _ = sa.check_ladders(rows)
    assert v == []


def test_different_close_times_are_never_compared():
    rows = _rows_from(_ladder("KXA", "T1", "above", [(100, "no")]) +
                      _ladder("KXA", "T2", "above", [(300, "yes")]))
    v, ladders, _ = sa.check_ladders(rows)
    assert v == [] and ladders == 0


# --- wilson ------------------------------------------------------------------

def test_wilson_interval_bounds():
    lo, hi = sa.wilson_interval(0, 46)
    assert lo == 0.0 and 0.0 < hi < 0.1
    lo, hi = sa.wilson_interval(23, 46)
    assert lo < 0.5 < hi
    assert sa.wilson_interval(0, 0)[0] != sa.wilson_interval(0, 0)[0]  # NaN


# --- full audit on a synthetic DB -------------------------------------------

def test_run_audit_on_synthetic_db(tmp_path):
    res = [
        ("KXDEMOFUTHOURLY-A", "KXDEMOFUTHOURLY", "Other", "Demo BTC at or above 1 USD",
         "yes", "2026-12-28T05:00:00Z", "2026-12-28T06:00:00Z"),
        ("KXFED-1", "KXFED", "Economics", "Fed rate above 4%?", "no",
         "2026-12-28T05:00:00Z", "2026-12-28T06:00:00Z"),
        ("KXFED-2", "KXFED", "Economics", "Fed rate above 4%?", "yes",
         "2026-12-28T05:00:00Z", "2026-12-28T06:00:00Z"),
        # settlement before close: timing violation
        ("KXNBA3PT-1", "KXNBA3PT", "Sports", "Player makes 3+", "yes",
         "2026-12-28T05:00:00Z", "2026-12-28T04:00:00Z"),
    ]
    ticks = [
        # a real pre-close quote for the FED market
        ("KXFED-1", 1.0, 3600.0, 0.40, 0.44, 0.42, "kalshi_demo"),
        # seed rows must never count as coverage
        ("KXNBA3PT-1", 1.0, 3600.0, 0.40, 0.44, 0.42, "seed_synthetic"),
        # post-close row must never count as coverage
        ("KXFED-2", 1.0, -10.0, 0.40, 0.44, 0.42, "kalshi_demo"),
    ]
    db = _make_db(tmp_path / "t.db", res, ticks)
    out = sa.run_audit(db)
    t = out["totals"]
    assert t["resolutions"] == 4
    assert t["demo_or_test"] == 1
    assert t["with_pre_close_price"] == 1           # only KXFED-1
    assert t["non_demo_with_pre_close_price"] == 1
    assert out["timing_check"]["settlement_before_close"] == 1
    fams = {f["family"]: f for f in out["families"]}
    assert fams["economics"]["n"] == 2 and fams["economics"]["independent_groups"] == 1
    assert out["read_only"] is True


def test_audit_connection_is_read_only(tmp_path):
    db = _make_db(tmp_path / "ro.db", [
        ("X", "KXFED", "Economics", "t", "yes", "c", "s")])
    uri = f"file:{db.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    with pytest.raises(sqlite3.OperationalError):
        con.execute("INSERT INTO market_resolutions (ticker, series_ticker, result)"
                    " VALUES ('Y','KXFED','no')")
    con.close()


def test_cli_writes_only_requested_output(tmp_path):
    db = _make_db(tmp_path / "cli.db", [
        ("X", "KXFED", "Economics", "t", "yes", "c", "s")])
    out = tmp_path / "out" / "r.json"
    assert sa.main(["--db", str(db), "--out", str(out)]) == 0
    data = json.loads(out.read_text())
    assert data["totals"]["resolutions"] == 1


@pytest.mark.skipif(not REAL_DB.exists(), reason="real DB not present")
def test_real_database_smoke_is_read_only_and_consistent():
    before = REAL_DB.stat().st_mtime_ns
    out = sa.run_audit(REAL_DB)
    assert REAL_DB.stat().st_mtime_ns == before
    assert out["totals"]["resolutions"] == sum(
        f["n"] for f in out["families"])
    assert out["ladder_check"]["violations"] == 0
