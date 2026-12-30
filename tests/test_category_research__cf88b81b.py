"""Offline tests for the non-sports category research layer (issue #302, session cf88b81b).

No network. The DB tests use a temporary synthetic sqlite file; the one real-DB
test is read-only and skips when the store is absent.
"""
import gzip
import hashlib
import json
import os
import sqlite3

import pytest

from savehumanity import category_research__cf88b81b as cr

PREREG = os.path.join(os.path.dirname(__file__), "..", "strategies_prereg",
                      "PREREG_cf88b81b_category_calibration.json")
REAL_DB = os.path.join(os.path.dirname(__file__), "..", "data", "savehumanity.db")


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# --- prereg lock-step -------------------------------------------------------
def test_prereg_constants_match_module():
    spec = json.load(open(PREREG))
    c = spec["constants"]
    assert c["MIN_N"] == cr.MIN_N
    assert c["MIN_TWO_SIDED_SHARE"] == cr.MIN_TWO_SIDED_SHARE
    assert c["primary_horizon_minutes"] == cr.PRIMARY_HORIZON
    assert c["horizons_minutes"] == list(cr.HORIZONS)
    assert c["bootstrap_resamples"] == cr.BOOTSTRAP_RESAMPLES
    assert c["bootstrap_seed"] == cr.BOOTSTRAP_SEED
    # prereg keeps the 403 message label ("Tech and Science"); the module uses Kalshi's
    # category label ("Science and Technology"). Normalise the alias before comparing.
    alias = {"Tech and Science": "Science and Technology"}
    prereg_block = {alias.get(x, x) for x in spec["universe_and_eligibility"]["documented_runner_block"]}
    assert prereg_block == set(cr.DOCUMENTED_RUNNER_BLOCK) | {"Sports"}


def test_prereg_has_five_hypotheses_and_frozen_status():
    spec = json.load(open(PREREG))
    assert [h["id"] for h in spec["hypotheses"]] == ["H-C1", "H-C2", "H-C3", "H-C4", "H-C5"]
    assert spec["status"].startswith("FROZEN")


# --- category normalisation & block policy ----------------------------------
@pytest.mark.parametrize("raw,expected", [
    ("Weather", "Climate and Weather"),
    ("Climate and Weather", "Climate and Weather"),
    ("Finance", "Financials"),
    ("Tech/Science", "Science and Technology"),
    ("Tech and Science", "Science and Technology"),
    ("Politics", "Politics"),
    ("", "Unknown"),
    (None, "Unknown"),
    ("NBA", "OUT_OF_SCOPE"),
    ("Sports", "OUT_OF_SCOPE"),
    ("Esports", "OUT_OF_SCOPE"),
    ("Multivariate (MVE)", "OUT_OF_SCOPE"),
    ("harrison-test", "OUT_OF_SCOPE"),
    ("Weird Label", "Weird Label"),
])
def test_canonical_category(raw, expected):
    assert cr.canonical_category(raw) == expected


def test_runner_block_policy():
    assert cr.runner_block_status("Politics") == "documented_runner_block"
    assert cr.runner_block_status("Mentions") == "documented_runner_block"
    assert cr.runner_block_status("Science and Technology") == "documented_runner_block"
    assert cr.runner_block_status("Entertainment") == "unverified_conservative"
    assert cr.runner_block_status("Crypto") == "not_documented"


# --- two-sided rule (same as #87) ------------------------------------------
@pytest.mark.parametrize("bid,ask,expected", [
    (0.0, 0.0, False),
    (0.0, 0.5, False),       # empty bid side
    (0.5, 1.0, False),       # ask at 1 is not a live quote
    (0.6, 0.4, False),       # crossed
    (0.4, 0.6, True),
    (0.01, 0.99, True),      # stub quotes pass the frozen rule (sensitivity tracks spread)
    (None, 0.5, False),
    ("x", 0.5, False),
    (float("nan"), 0.5, False),
])
def test_two_sided_rule(bid, ask, expected):
    assert cr.is_two_sided(bid, ask) is expected


# --- statistics ------------------------------------------------------------
def test_wilson_ci_known_value():
    lo, hi = cr.wilson_ci(50, 100)
    assert lo == pytest.approx(0.4038, abs=1e-3)
    assert hi == pytest.approx(0.5962, abs=1e-3)


def test_wilson_ci_empty():
    assert cr.wilson_ci(0, 0) == (0.0, 1.0)


def test_brier_known_values():
    assert cr.brier([0.5, 1.0], [1, 1]) == pytest.approx(0.125)
    assert cr.brier([0.0, 0.0], [1, 0]) == pytest.approx(0.5)


def test_bootstrap_is_deterministic():
    vals = [0.1, -0.2, 0.3, 0.0, 0.05]
    assert cr.bootstrap_mean_ci(vals) == cr.bootstrap_mean_ci(vals)


def test_reliability_bins_fields():
    bins = cr.reliability_bins([0.55] * 20, [1] * 15 + [0] * 5)
    b = bins[5]
    assert b["n"] == 20 and b["yes_rate"] == 0.75 and b["mean_mid"] == 0.55
    assert b["mean_mid_inside_wilson"] is True
    assert bins[0]["n"] == 0


# --- hypotheses ------------------------------------------------------------
def test_c1_insufficient_below_min_n():
    h = cr.hypothesis_c1([0.9] * 10, [1] * 10)
    assert h["status"] == "INSUFFICIENT_N" and h["required_n"] == cr.MIN_N


def test_c1_supported_when_mids_informative():
    mids = [0.9] * 60 + [0.1] * 60
    ys = [1] * 60 + [0] * 60
    h = cr.hypothesis_c1(mids, ys)
    assert h["status"] == "EVALUATED_SUPPORTED"
    assert h["diff_ci95"][1] < 0


def test_c1_falsified_when_mid_is_uninformative():
    mids = [0.5] * 120
    ys = [1] * 60 + [0] * 60
    h = cr.hypothesis_c1(mids, ys)
    assert h["status"] == "EVALUATED_FALSIFIED"


def test_c2_supported_when_calibrated():
    mids = [0.3] * 200
    ys = [1] * 60 + [0] * 140
    assert cr.hypothesis_c2(mids, ys)["status"] == "EVALUATED_SUPPORTED"


def test_c2_falsified_when_miscalibrated():
    mids = [0.3] * 200
    ys = [1] * 150 + [0] * 50  # yes-rate 0.75 vs mid 0.3
    assert cr.hypothesis_c2(mids, ys)["status"] == "EVALUATED_FALSIFIED"


def test_c3_ordering_and_common_set():
    base = {}
    for h, quality in ((15, 0.95), (60, 0.8), (1440, 0.6)):
        base[h] = {}
        for i in range(150):
            y = i % 2
            mid = quality if y == 1 else 1 - quality
            base[h][f"T{i}"] = (mid, y)
    assert cr.hypothesis_c3(base)["status"] == "EVALUATED_SUPPORTED"
    base[15] = {}
    assert cr.hypothesis_c3(base)["status"] == "INSUFFICIENT_N"


def test_c5_longshot_fade_band():
    # band mids 0.10, yes-rate 0.02 -> yes minus mid negative -> SUPPORTED per prereg
    mids = [0.10] * 60
    ys = [1] + [0] * 59
    h = cr.hypothesis_c5(mids, ys)
    assert h["status"] == "EVALUATED_SUPPORTED" and h["yes_minus_mid"] < 0


def test_c5_insufficient_outside_band():
    h = cr.hypothesis_c5([0.5] * 200, [1] * 100 + [0] * 100)
    assert h["status"] == "INSUFFICIENT_N"


# --- eligibility -----------------------------------------------------------
def test_eligibility_blocked_category_never_eligible():
    e = cr.eligibility("Politics", 10_000, 1.0)
    assert e["status"] == "RESEARCH_ONLY" and "runner_block" in e["reasons"][0]


def test_eligibility_requires_n_and_share():
    assert cr.eligibility("Crypto", 150, 0.5)["status"] == "ELIGIBLE_FOR_STRATEGY_TEST"
    assert cr.eligibility("Crypto", 68, 0.5)["status"] == "RESEARCH_ONLY"
    assert cr.eligibility("Crypto", 150, 0.1)["status"] == "RESEARCH_ONLY"
    assert cr.eligibility("Crypto", 150, None)["status"] == "RESEARCH_ONLY"


# --- read-only DB side (synthetic store) ------------------------------------
SCHEMA = """
create table markets(ticker text primary key, category text, source text);
create table price_ticks(id integer primary key, ticker text, ts real, seconds_to_close real,
  yes_bid real, yes_ask real, yes_mid real, last_price real, source text);
create table price_moves(id integer primary key, ticker text, ts real, from_price real,
  to_price real, move_usd real, news_urls text, news_status text, notes text);
create table market_resolutions(ticker text primary key, series_ticker text, category text,
  title text, result text, close_time text, settlement_ts text, source text, retrieved_at text);
"""


@pytest.fixture()
def synthetic_db(tmp_path):
    p = tmp_path / "store.db"
    c = sqlite3.connect(p)
    c.executescript(SCHEMA)
    c.executemany("insert into markets values (?,?,?)", [
        ("CRY-A", "Crypto", "kalshi_demo"),
        ("POL-A", "Politics", "kalshi_demo"),
        ("NBA-A", "NBA", "kalshi_demo"),
        ("SEED-X", "Crypto", "seed_synthetic"),
        ("TST-A", "harrison-test", "kalshi_demo"),
    ])
    # CRY-A: two live quotes 0.40 -> 0.55 (jump 0.15), one dead book
    ticks = [
        # (ticker, ts, seconds_to_close, yes_bid, yes_ask, yes_mid, last_price, source)
        ("CRY-A", 1.0, 900, 0.38, 0.42, 0.40, 0.40, "kalshi_demo"),
        ("CRY-A", 2.0, 800, 0.53, 0.57, 0.55, 0.55, "kalshi_demo"),
        ("CRY-A", 3.0, 700, 0.0, 0.0, 0.0, 0.0, "kalshi_demo"),
        ("POL-A", 1.0, 100, 0.10, 0.90, 0.5, 0.5, "kalshi_demo"),  # wide stub
        ("NBA-A", 1.0, 100, 0.40, 0.42, 0.41, 0.41, "kalshi_demo"),
        ("SEED-X", 1.0, 100, 0.40, 0.42, 0.41, 0.41, "seed_synthetic"),
    ]
    c.executemany("insert into price_ticks(ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source) "
                  "values (?,?,?,?,?,?,?,?)", ticks)
    c.execute("insert into price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,notes) "
              "values ('CRY-A',2,0.40,0.55,0.15,'[]','NO_NEWS_FOUND','')")
    c.execute("insert into price_moves(ticker,ts,from_price,to_price,move_usd,news_urls,news_status,notes) "
              "values ('SEED-X',2,0.40,0.55,0.15,'[]','LINKED','')")
    c.execute("insert into market_resolutions values ('CRY-A','KXBTC','Crypto','t','no','','', 'kalshi_demo','')")
    c.execute("insert into market_resolutions values ('SEED-X','KXBTC','Crypto','t','yes','','', 'seed_synthetic','')")
    c.commit()
    c.close()
    return str(p)


def test_db_stats_counts_and_exclusions(synthetic_db):
    stats = cr.db_category_stats(synthetic_db)
    assert "OUT_OF_SCOPE" not in stats
    assert "Unknown" not in stats or stats["Unknown"]["markets"] == 0
    crypto = stats["Crypto"]
    assert crypto["markets"] == 1                  # seed row excluded
    assert crypto["ticks"] == 3                     # seed tick excluded
    assert crypto["two_sided_ticks"] == 2
    assert crypto["mid_jumps_ge_010"] == 1          # 0.40 -> 0.55
    assert crypto["price_moves_ge_010"] == 1        # seed move excluded
    assert crypto["news_status_of_moves"] == {"NO_NEWS_FOUND": 1}
    assert crypto["resolutions"] == {"no": 1}       # seed resolution excluded
    assert stats["Politics"]["median_spread_usd"] == pytest.approx(0.8)
    assert stats["Politics"]["tight_two_sided_tick_share_sensitivity"] == 0.0


def test_db_is_read_only_and_hash_unchanged(synthetic_db):
    before = _sha(synthetic_db)
    cr.db_category_stats(synthetic_db)
    assert _sha(synthetic_db) == before
    conn = cr._ro_connect(synthetic_db)
    with pytest.raises(sqlite3.OperationalError):
        conn.execute("insert into markets values ('X','Crypto','kalshi_demo')")
    conn.close()


# --- settled-entries side (synthetic gz files) ------------------------------
def _write_gz(path, rows):
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def _entry(ticker, cat, h, status, bid=None, ask=None, result="yes", reason=""):
    e = {"ticker": ticker, "category": cat, "horizon_min": h, "status": status,
         "result": result, "reason": reason, "entry": None}
    if status == "ok":
        e["entry"] = {"yes_bid": bid, "yes_ask": ask}
    return e


def test_settled_calibration_sports_excluded_and_counts(tmp_path):
    rows = []
    for i in range(120):
        rows.append(_entry(f"S{i}", "Sports", 60, "ok", 0.4, 0.42, "yes" if i % 2 else "no"))
    for i in range(130):
        rows.append(_entry(f"C{i}", "Crypto", 60, "ok", 0.29, 0.31, "yes" if i < 40 else "no"))
    rows.append(_entry("C-ex", "Crypto", 60, "excluded", reason="not_two_sided_at_entry"))
    rows.append(_entry("C-nc", "Crypto", 60, "excluded", reason="no_candle_before_horizon"))
    markets = [{"ticker": "C0", "category": "Crypto"}]
    cal = cr.settled_calibration(rows, markets)
    assert cal["_out_of_scope_entries_excluded"] == 120
    assert "Sports" not in cal and "OUT_OF_SCOPE" not in cal
    c = cal["Crypto"]
    assert c["entries_usable_by_horizon"]["60"] == 130
    assert c["entries_not_two_sided_60m"] == 1
    assert c["entries_no_candle_60m"] == 1
    assert c["hypotheses"]["H-C4"]["two_sided_share_60m"] == pytest.approx(130 / 131, abs=1e-4)
    # 40 YES at mid 0.30 + 90 NO: mid beats the naive 0.5 on the pooled Brier
    assert c["hypotheses"]["H-C1"]["status"] == "EVALUATED_SUPPORTED"
    assert c["hypotheses"]["H-C1"]["diff_brier_mid_minus_naive"] < 0
    assert c["settled_markets_listed"] == 1
    # the Sports rows never reach a category
    assert c["entries_usable_by_horizon"]["60"] == 130


def test_run_writes_outputs_and_never_touches_db(synthetic_db, tmp_path):
    settled = tmp_path / "settled"
    settled.mkdir()
    _write_gz(settled / "entries__sh04453c81.jsonl.gz", [_entry("C1", "Crypto", 60, "ok", 0.4, 0.42, "yes")])
    before = _sha(synthetic_db)
    out_json = tmp_path / "out" / "r.json"
    out_md = tmp_path / "out" / "r.md"
    rep = cr.run(synthetic_db, str(settled), "deadbeef", str(out_json), str(out_md),
                 generated_at="2026-12-29T00:00:00Z")
    assert _sha(synthetic_db) == before
    data = json.loads(out_json.read_text())
    assert data["inputs"]["settled_source_commit"] == "deadbeef"
    assert data["categories"]["Crypto"]["eligibility"]["status"] == "RESEARCH_ONLY"
    md = out_md.read_text()
    assert "Pre-registered hypotheses" in md and "Crypto" in md
    assert rep["generated_at_utc"] == "2026-12-29T00:00:00Z"


def test_real_store_read_only_smoke():
    if not os.path.exists(REAL_DB):
        pytest.skip("stored DB not present")
    before = _sha(REAL_DB)
    stats = cr.db_category_stats(REAL_DB)
    assert _sha(REAL_DB) == before
    assert isinstance(stats, dict) and stats
    assert "OUT_OF_SCOPE" not in stats


def test_cluster_bootstrap_widens_vs_row_when_rows_are_dependent():
    # One event with 50 rows all at +1, plus 10 events at 0. Row-level data looks
    # precise; cluster-level data is what it is. Cluster CI must contain the cluster mean.
    from savehumanity import category_research__cf88b81b as m
    clusters = {"E0": (50.0, 50)}
    for i in range(1, 11):
        clusters[f"E{i}"] = (0.0, 1)
    mean, lo, hi = m.cluster_bootstrap_mean_ci(clusters, resamples=500, seed=1)
    assert abs(mean - (50.0 / 60.0)) < 1e-9
    assert lo <= mean <= hi
    assert hi - lo > 0


def test_cluster_bootstrap_empty_returns_none():
    from savehumanity import category_research__cf88b81b as m
    assert m.cluster_bootstrap_mean_ci({}) == (None, None, None)


def test_diagnostics_counts_clusters_and_zero_volume():
    from savehumanity import category_research__cf88b81b as m
    rows = [
        ("A-1", 0.5, 1, 0.02, 10.0),
        ("A-2", 0.4, 0, 0.02, 0.0),
        ("B-1", 0.6, 1, 0.02, 5.0),
    ]
    event_of = {"A-1": "EV_A", "A-2": "EV_A", "B-1": "EV_B"}
    d = m._diagnostics(rows, event_of)
    assert d["n"] == 3
    assert d["n_clusters"] == 2
    assert abs(d["zero_volume_share"] - 1 / 3) < 1e-4
    assert d["largest_cluster_share"] == round(2 / 3, 4)
