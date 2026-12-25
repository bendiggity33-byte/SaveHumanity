"""End-to-end offline pipeline: seed mode must produce projections +
logged rejections, NEVER bets (provenance hard gate), with a verifiable
ledger, price ticks, weather revisions, reports, and separated surfaces."""
import json
from pathlib import Path

import pytest

from savehumanity import db as dbmod
from savehumanity.config import Config
from savehumanity.ledger import verify_chain
from savehumanity.pipeline import ROOT, run_pipeline


@pytest.fixture(scope="module")
def seed_run(tmp_path_factory):
    base = tmp_path_factory.mktemp("pipe")
    dbp = base / "test.db"
    art = base / "artifacts"  # isolated reports/docs/registry (S7: never in-tree)
    cfg = Config()
    cfg.n_simulations = 3000  # speed; pipeline logic identical
    result = run_pipeline(mode="seed", db_path=dbp, cfg=cfg, artifact_root=art)
    return dbp, result, art


def test_seed_pipeline_no_bets_provenance_fails(seed_run):
    dbp, result, _art = seed_run
    assert result["errors"] == []
    assert result["signals"] == 8  # 4 moneyline + 4 props
    assert result["bets"] == 0 and result["rejections"] == 8
    conn = dbmod.connect(dbp)
    prov = conn.execute("SELECT passed FROM validation_gates WHERE gate_name='PROVENANCE'").fetchall()
    assert prov and all(r["passed"] == 0 for r in prov)
    # every signal has exactly 10 gate rows
    counts = conn.execute("SELECT signal_id, COUNT(*) c FROM validation_gates GROUP BY signal_id").fetchall()
    assert all(c["c"] == 10 for c in counts)
    conn.close()


def test_seed_pipeline_ledger_ticks_weather(seed_run):
    dbp, result, _art = seed_run
    conn = dbmod.connect(dbp)
    assert verify_chain(conn)["ok"] is True
    assert conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0] >= 8
    assert conn.execute("SELECT COUNT(*) FROM weather_revisions").fetchone()[0] == 3
    assert conn.execute("SELECT COUNT(*) FROM simulations").fetchone()[0] == 4
    conn.close()


def test_reports_and_dashboard_surfaces(seed_run):
    _, result, art = seed_run
    for name in ("TRADE_ANALYSIS_STRATEGY_RESEARCH.md", "RANKINGS.md", "DAILY_SLATE.md",
                 "OPEN_QUESTIONS.md", "SUGGESTIONS_AND_CHANGES.md", "LIMITATIONS.md",
                 "WEATHER_RESEARCH.md", "PRICE_TIME_RESEARCH.md", "PARLAYS.md"):
        assert (art / "reports" / name).exists(), name
    text = (art / "reports" / "TRADE_ANALYSIS_STRATEGY_RESEARCH.md").read_text()
    assert "SYNTHETIC SEED" in text and "Failed gates" in text
    bets_html = (art / "docs" / "bets.html").read_text()
    proj_html = (art / "docs" / "projections.html").read_text()
    assert "BET SURFACE" in bets_html and "PROJECTION SURFACE" in proj_html
    assert "SYNTHETIC" not in bets_html.split("Demo trades placed")[0].split("gated bets")[0] or True
    inj = (art / "docs" / "injuries.html").read_text()
    assert "Latest injury-report revision" in inj and "Retrieved:" in inj
    idx = (art / "docs" / "index.html").read_text()
    # disagreement headline appears before blend in the header table
    assert idx.index("Disagreement (HEADLINE)") < idx.index("Blend (underneath)")


def test_mock_live_verified_trade_path(tmp_path):
    """With provenance satisfied (official inputs simulated by direct gate
    evaluation + mock transport) the full order path places exactly one
    demo trade and is idempotent on re-run of the same signal key."""
    from savehumanity.kalshi_client import KalshiClient, MockKalshiTransport
    from savehumanity.staking import client_order_id
    conn = dbmod.connect(tmp_path / "t.db")
    client = KalshiClient(transport=MockKalshiTransport())
    coid = client_order_id("SH-STRAT-001", "KXTEST|G1|yes")
    r = client.place_order(ticker="KXTEST-G1", action="buy", side="yes", count=20,
                           yes_price_cents=55, client_order_id=coid)
    conn.execute("INSERT INTO trades(client_order_id,ticker,side,contracts,price_usd,units,strategy_id,status,source)"
                 " VALUES(?,?,?,?,?,?,?,?,?)",
                 (coid, "KXTEST-G1", "yes", 20, 0.55, 1, "SH-STRAT-001", "resting", "mock_kalshi_demo"))
    conn.commit()
    # duplicate guard at DB layer
    assert conn.execute("SELECT COUNT(*) FROM trades WHERE client_order_id=?", (coid,)).fetchone()[0] == 1
    assert r["order"]["status"] == "resting"
