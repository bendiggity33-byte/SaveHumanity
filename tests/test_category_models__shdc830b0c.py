"""Category estimators + research runner safety (session sh_dc830b0c)."""
import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from savehumanity.category_models import (base_rate_estimate, blend, clip,
                                          poll_estimate,
                                          price_dynamics_estimate,
                                          weather_estimate)
from savehumanity.category_research import (build_projections, coverage_audit,
                                            emit_signals, gate_sweep,
                                            walk_forward_price_backtest)
from savehumanity.config import Config
from savehumanity.db import connect


def test_weather_below_and_between():
    est = weather_estimate(30.0, threshold=32.0, direction="below", lead_days=1.0)
    assert 0.5 < est["p_final"] < 1.0
    est2 = weather_estimate(30.0, threshold=28.0, threshold_hi=31.0,
                            direction="between", lead_days=0.0)
    assert 0.0 < est2["p_final"] < 1.0
    assert est2["disagreement"] is not None


def test_weather_missing_inputs_never_fabricate():
    est = weather_estimate(None, threshold=32.0)
    assert est["p_final"] is None and est["p_a"] is None
    est = weather_estimate(30.0, threshold=None)
    assert est["p_final"] is None


def test_price_dynamics_requires_ticks_and_future_close():
    cfg = Config()
    ticks = [(1_000_000.0 + i * 60, 0.5) for i in range(30)]
    est = price_dynamics_estimate(ticks, close_ts=1_010_000.0, now_ts=1_001_700.0, cfg=cfg)
    assert est["p_final"] is not None and 0.02 <= est["p_final"] <= 0.98
    few = price_dynamics_estimate(ticks[:5], close_ts=1_010_000.0, now_ts=1_000_300.0, cfg=cfg)
    assert few["p_final"] is None
    past = price_dynamics_estimate(ticks, close_ts=1_000_000.0, now_ts=1_001_700.0, cfg=cfg)
    assert past["p_final"] is None


def test_poll_and_base_rate():
    est = poll_estimate(38.0, threshold=37.4, direction="below", days_to_close=2.0, poll_sd=1.5)
    assert est["p_final"] is not None and est["p_final"] < 0.5  # poll above threshold
    assert poll_estimate(None, threshold=37.4)["p_final"] is None
    br = base_rate_estimate(15, 20, 40, 100)
    assert br["p_a"] == pytest.approx(16 / 22)
    thin = base_rate_estimate(2, 3, 40, 100)
    assert thin["p_a"] is None and thin["p_b"] is not None
    assert blend(None, None) is None
    assert clip(5.0) == 0.98


def _seed_db(tmp_path):
    path = tmp_path / "cat.db"
    conn = connect(path)
    # hashed demo batch ingestion so market_provenance can pass
    conn.execute(
        "INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,record_count,notes) "
        "VALUES('kalshi_demo','https://external-api.demo.kalshi.co/trade-api/v2/markets',?,?,'kalshi_demo_markets',10,'pages=1')",
        (1_700_000_000.0, "a" * 64))
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,yes_bid,yes_ask,"
        "yes_mid,last_price,open_interest,close_time,source,retrieved_at) VALUES"
        "('KXHIGH-TEST-1','KXHIGH-TEST','KXHIGH','Will the maximum temperature in Tokyo on Dec 30, 2026 be 10° or above?','Weather',0.40,0.44,0.42,0.42,500,'2026-12-30T15:00:00Z','kalshi_demo',?)",
        (1_700_000_000.0,))
    conn.execute(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,yes_bid,yes_ask,"
        "yes_mid,last_price,open_interest,close_time,source,retrieved_at) VALUES"
        "('KXBTC-TEST-1','KXBTC-TEST','KXBTC','BTC above 100k?','Crypto',0.48,0.52,0.50,0.50,500,'2027-01-02T00:00:00Z','kalshi_demo',?)",
        (1_700_000_000.0,))
    conn.execute(
        "INSERT INTO weather_revisions(ticker,ts,forecast_value,source) VALUES('KXHIGH-TEST-1',?,11.0,'Open-Meteo')",
        (1_700_000_000.0,))
    for i in range(30):
        conn.execute(
            "INSERT INTO price_ticks(ticker,ts,yes_bid,yes_ask,yes_mid,last_price,source) "
            "VALUES('KXBTC-TEST-1',?,?,0.52,0.50,0.50,'kalshi_demo')",
            (1_700_000_000.0 + i * 3600, 0.48))
    conn.commit()
    return conn


def test_research_runner_never_bets_and_emits_rejects(tmp_path):
    conn = _seed_db(tmp_path)
    cfg = Config()
    now_ts = 1_700_000_000.0 + 7200
    built = build_projections(conn, cfg, now_ts)
    # Follow-up: category_research skips dead books; seed tickers are live.
    proj = built["projections"]
    by_ticker = {p["ticker"]: p for p in proj}
    assert "KXHIGH-TEST-1" in by_ticker
    for p in proj:
        assert p["decision"] == "REJECT"  # execution_ready=False by design
        assert p["gates_passed"] <= 10
        assert len(p["gates"]) == 10
    info = emit_signals(conn, cfg, proj, now_ts)
    assert info["inserted"] == len(proj)
    rows = conn.execute("SELECT decision FROM signals").fetchall()
    assert rows and all(r[0] == "REJECT" for r in rows)
    assert conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    # dedupe within the hour
    info2 = emit_signals(conn, cfg, proj, now_ts + 60)
    assert info2["inserted"] == 0 and info2["skipped_dedup"] == len(proj)


def test_gate_sweep_and_coverage_shapes(tmp_path):
    conn = _seed_db(tmp_path)
    cfg = Config()
    now_ts = 1_700_000_000.0 + 7200
    cov = coverage_audit(conn, now_ts)
    assert cov["Weather"]["n_markets"] == 1 and cov["Weather"]["live_book"] == 1
    built = build_projections(conn, cfg, now_ts)
    sweep = gate_sweep(built["projections"])
    assert set(sweep["required_passes"]) == {f">={k}/10" for k in range(5, 11)}
    bt = walk_forward_price_backtest(conn, cfg, min_ticks=24)
    assert isinstance(bt["per_category"], dict)


def test_preregistrations_frozen_hashes():
    files = sorted(Path("strategies_prereg").glob("PREREG_SH-CAT-*_v1.0.0.json"))
    assert len(files) == 6
    for f in files:
        doc = json.loads(f.read_text(encoding="utf-8"))
        stored = doc.pop("preregistration_sha256")
        canon = json.dumps(doc, sort_keys=True).encode()
        assert hashlib.sha256(canon).hexdigest() == stored
        assert Path(str(f) + ".sha256").read_text().strip() == stored
        assert len(doc["gates"]) == 10 and doc["min_gate_fraction"] == 0.75
        assert all(h in doc["gates"] for h in doc["hard_gates"])
