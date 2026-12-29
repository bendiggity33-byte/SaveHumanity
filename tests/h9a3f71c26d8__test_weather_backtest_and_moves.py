"""Tests: weather OOS backtest + persisted price-move labels (UID h9a3f71c26d8)."""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from savehumanity import db as dbmod
from savehumanity.price_move_report import write_price_move_report
from savehumanity.price_tracker import label_moves, real_moves
from savehumanity.weather_backtest import backtest, write_backtest_report
from savehumanity.weather_normals import month_normals, store_daily, store_normals


def _seed(conn, city, month, base, seed):
    rng = random.Random(seed)
    for y in range(2016, 2026):
        wet = sum(1 for _ in range(31) if rng.random() < base)
        store_daily(conn, city, [(f"{y}-{month:02d}-{d:02d}",
                                 3.0 if d <= wet else 0.0) for d in range(1, 32)])
    store_normals(conn, month_normals(conn, city, month), payload_sha256="x")


def test_backtest_scores_only_heldout_years(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    # Dry, marginal January (p_rain_day ~0.025 -> P(any rain day) ~0.55): the
    # outcome actually varies across held-out years, which is the only regime in
    # which a climatology prediction can be scored at all.
    _seed(conn, "Tampa", 1, 0.025, 1)
    res = backtest(conn, cutoff=2022)
    pair = res["pairs"][0]
    assert pair["train_years"] == 7 and pair["heldout_years"] == 3
    assert all(o["year"] > 2022 for o in pair["per_year"])
    assert 0.0 <= pair["brier"] <= 1.0
    assert pair["usable"] is True
    agg = res["aggregate"]
    assert agg["heldout_observations"] == 3
    assert 0.0 < agg["brier"] < agg["brier_equal_odds"]


def test_backtest_marks_small_holdout_unusable(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    rng = random.Random(3)
    for y in range(2016, 2026):
        wet = sum(1 for _ in range(31) if rng.random() < 0.3)
        store_daily(conn, "Denver", [(f"{y}-01-{d:02d}", 3.0 if d <= wet else 0.0)
                                     for d in range(1, 32)])
    store_normals(conn, month_normals(conn, "Denver", 1), payload_sha256="x")
    res = backtest(conn, cutoff=2024)
    assert res["pairs"][0]["heldout_years"] == 1
    assert res["pairs"][0]["usable"] is False
    assert res["aggregate"] == {}, "a single held-out year must not enter the aggregate"


def test_saturated_model_is_flagged_degenerate_not_skilful(tmp_path):
    """Real-data finding (2026-12-29): every wet-city January predicted 1.000 and
    observed 1.00, so Brier was 4e-07 — perfect-looking and worthless. The
    backtest must call that degenerate and keep it out of the skill aggregate."""
    conn = dbmod.connect(tmp_path / "t.db")
    _seed(conn, "Seattle", 1, 0.55, 11)      # rains on most days every January
    res = backtest(conn, cutoff=2022)
    pair = res["pairs"][0]
    assert pair["p_pred"] > 0.99
    assert pair["degenerate"] is True and pair["usable"] is False
    assert res["aggregate"] == {}
    assert res["degenerate_pairs"] == 1
    md = write_backtest_report(conn, tmp_path / "reports") and         (tmp_path / "reports" / "WEATHER_MODEL_BACKTEST.md").read_text()
    assert "degenerate" in md and "Empty aggregate is the correct result" in md


def test_backtest_report_written(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _seed(conn, "Tampa", 1, 0.025, 5)
    out = tmp_path / "reports"
    stats = write_backtest_report(conn, out)
    md = (out / "WEATHER_MODEL_BACKTEST.md").read_text()
    assert stats["pairs"] == 1
    assert "out-of-sample backtest" in md and "Brier" in md
    assert "No market prices are used" in md


def _tick(conn, ticker, ts, bid, ask):
    mid = (bid + ask) / 2 if bid and ask and bid < ask else None
    conn.execute("INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,yes_mid,last_price) "
                 "VALUES(?,?,?,?,?,?)", (ticker, ts, bid, ask, mid, ask))


def _move(conn, ticker, ts, frm, to):
    conn.execute("INSERT INTO price_moves(ticker,ts,from_price,to_price,move_usd,news_status) "
                 "VALUES(?,?,?,?,?,?)", (ticker, ts, frm, to, to - frm, "NO_NEWS_FOUND"))


def test_move_labels_persist_and_filter(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    # Real move: established, two-sided book for >10 min before the jump.
    for i in range(6):
        _tick(conn, "REAL-T", 1000 + i * 300, 0.40, 0.42)
    _tick(conn, "REAL-T", 4000, 0.55, 0.57)
    _move(conn, "REAL-T", 4000, 0.41, 0.56)
    # Artifact: first tick is an empty book, then it fills.
    _tick(conn, "ART-T", 1000, 0.0, 0.0)
    _tick(conn, "ART-T", 1300, 0.48, 0.52)
    _move(conn, "ART-T", 1300, 0.0, 0.50)
    stats = label_moves(conn)
    assert stats["n"] == 2 and stats["real_moves"] == 1 and stats["artifacts"] == 1
    rows = {r[0]: r[1] for r in conn.execute(
        "SELECT ticker, move_class FROM price_moves").fetchall()}
    assert rows["REAL-T"] == "REAL_MOVE" and rows["ART-T"] == "OPEN_BOOK_ARTIFACT"
    assert [m["ticker"] for m in real_moves(conn)] == ["REAL-T"]
    rep = write_price_move_report(conn, tmp_path / "reports")
    assert rep["real_moves"] == 1 and rep["artifacts"] == 1
    md = (tmp_path / "reports" / "PRICE_MOVE_AUDIT.md").read_text()
    assert "Classified REAL_MOVE" in md and "REAL-T" in md
