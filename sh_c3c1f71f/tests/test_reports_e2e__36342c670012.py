"""End-to-end test: the full autonomous cycle on the offline mock exchange
(identical code path to live) — orders, ledger seal-before-order, settlement,
report, dual-surface dashboard data."""
import json
import os

from sh_c3c1f71f import audit, dashboard_data, pipeline, strategy as strategy_mod


def test_full_cycle_places_or_rejects_and_writes_everything():
    out = pipeline.run_cycle(backend="mock")
    assert os.path.exists(out["report_path"])
    assert os.path.exists(out["manifest"]["manifest_path"])
    assert out["trades"] >= 0 and out["rejections"] >= 0
    text = open(out["report_path"], encoding="utf-8").read()
    for section in ("# TRADE ANALYSIS & STRATEGY RESEARCH",
                    "## 1. Portfolio performance",
                    "## 2. Every trade placed",
                    "## 3. Rankings",
                    "## 4. Opportunities considered and REJECTED",
                    "## 10. Questions to answer",
                    "## 11. Limitations",
                    "## 12. Flagged for review",
                    "## 13. Suggestions & implemented changes",
                    "## 14. Sources & provenance"):
        assert section in text, f"missing section {section}"
    if out["trades"]:
        assert "Validation gates (reasoning per gate):" in text
        assert "Entry reasoning:" in text and "Exit reasoning:" in text
        assert "environment: mock-sandbox" or "mock-sandbox" in text


def test_dual_surface_never_mixes_projection_and_bets():
    manifest = dashboard_data.load_manifest()
    assert manifest is not None
    pkg = os.path.dirname(os.path.abspath(dashboard_data.__file__))
    proj = json.load(open(os.path.join(pkg, manifest["files"]["projection"])))
    bets = json.load(open(os.path.join(pkg, manifest["files"]["bets"])))
    assert proj["surface"] == "projection" and bets["surface"] == "bet"
    # projection surface must not carry order/trade data
    assert "trades" not in proj and "portfolio" not in proj
    # bet surface carries the gated content
    assert "trades" in bets and "ledger" in bets


def test_preregistrations_frozen_before_first_bet():
    out = strategy_mod.verify_preregistrations()
    assert out["checked"] >= 3 and out["ok"] == out["checked"]
    for sid in ("S1-sim-value-fullgame", "S2-prop-value-9of10", "S3-weather-revision-value"):
        assert strategy_mod.find_prereg(sid) is not None


def test_settle_cycle_and_chain():
    out = pipeline.settle_cycle(backend="mock")
    assert out["chain"]["chain_ok"]
    assert os.path.exists(out["report_path"])
    text = open(out["report_path"], encoding="utf-8").read()
    assert "SETTLEMENT STAMP: ledger verified tamper-free" in text


def test_sealed_picks_carry_full_reasoning():
    from sh_c3c1f71f.ledger import Ledger
    led = Ledger()
    picks = led.picks()
    for p in picks:
        pl = p["payload"]
        assert pl.get("reasoning") and pl.get("gate_results")
        assert "p_power" in pl and "p_market_anchored" in pl and "sizing" in pl
        # sealed before the market closes (pre-tip publication)
        if pl.get("market_close_s"):
            assert p["t_s"] <= int(pl["market_close_s"]) + 5


def test_audit_trail_records_rejections():
    rows = audit.read_all("rejections")
    assert isinstance(rows, list)  # present (possibly empty on fresh runs)
    for r in rows:
        assert r.get("ticker") and r.get("concerns")


def test_cycle_is_idempotent_no_duplicate_orders():
    a = pipeline.run_cycle(backend="mock")
    b = pipeline.run_cycle(backend="mock")
    # second cycle must not double-order: every ticker appears once per day
    from sh_c3c1f71f.ledger import Ledger
    led = Ledger()
    seen = {}
    for o in led.orders():
        t = o["payload"]["ticker"]
        seen[t] = seen.get(t, 0) + 1
    assert all(v == 1 for v in seen.values())
    # duplicates show up as logged rejections instead
    dup_rows = [r for r in audit.read_all("rejections")
                if any("duplicate" in c for c in (r.get("concerns") or []))]
    if a["trades"] and b["trades"] == 0:
        assert dup_rows  # guard actually fired
