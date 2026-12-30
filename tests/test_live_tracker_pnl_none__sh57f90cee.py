"""Regression tests for live tracker crashes and empty TRACKED_TICKERS.

Observed live failure (2026-12-30, run 52781712007):
`_merged_records()` sets `r["pnl"] = None` for every unsettled evaluation,
and `live_opportunities()` called `_r.get("pnl", {}).get("settled")`, which
returns None (the key exists) and raises AttributeError. The same unsafe
pattern existed in the canonical `savehumanity/analysis.py`.

Empty TRACKED_TICKERS previously triggered 7 speculative market API calls
and a hollow success report; the live tracker now fails closed.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from savehumanity import analysis as canonical_analysis
from savehumanity_534a81c9 import pipeline as legacy_pipeline
from savehumanity_534a81c9.config import Settings
from savehumanity_534a81c9.ledger import Ledger


def _record(**kw):
    base = {
        "id": 1, "decision": "NO_TRADE", "side": "yes", "strategy_id": "s",
        "event_family": "NBA", "market_prob": 0.5, "model_prob": 0.55,
        "price_dollars": 0.5, "contracts": 0,
        "estimator_disagreement": 0.2, "ev_per_contract": 0.0,
        "pnl": None,  # explicit null: the exact shape that crashed production
    }
    base.update(kw)
    return base


def test_canonical_analysis_survives_null_pnl():
    out = canonical_analysis.analyse_trades([_record(), _record(synthetic=True)])
    assert out["settled"] == 0
    assert out["synthetic_excluded"]["settled"] == 0
    assert canonical_analysis.generate_suggestions(out, [_record()]) is not None


def test_canonical_analysis_null_pnl_with_high_disagreement():
    rows = [_record(estimator_disagreement=0.25) for _ in range(16)]
    out = canonical_analysis.analyse_trades(rows)
    assert out["settled"] == 0
    assert canonical_analysis.generate_suggestions(out, rows) is not None


def test_legacy_live_opportunities_survives_null_pnl_on_real_ledger_shape():
    """Reproduce production ledger shape: EVALUATION rows have no pnl key,
    `_merged_records` sets pnl=None, then `live_opportunities` scores them."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ev = _record()
        ev.pop("pnl")
        ev["pick_id"] = "p1"
        ledger = Ledger(td)
        ledger.append("EVALUATION", ev)
        settings = Settings.from_env()
        merged = legacy_pipeline._merged_records(ledger, settings)
        assert any(r.get("pnl") is None for r in merged)
        # Must not raise AttributeError on .get("settled")
        projections, records = legacy_pipeline.live_opportunities(
            settings, ledger, None, {}, {}, [])
        assert projections == [] and records == []


def test_legacy_settle_from_feed_handles_null_pnl(monkeypatch):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ev = _record(decision="TRADE", contracts=10, pick_id="p1",
                     event_label="A vs B", outcome_evidence={})
        ledger = Ledger(td)
        ledger.append("EVALUATION", ev)
        settings = Settings.from_env()
        feed = [{"date": "2026-12-30", "event_label": "A vs B",
                 "home_score": "100", "away_score": "90",
                 "source_url": "https://example.invalid/feed",
                 "retrieved_at": "2026-12-30T00:00:00Z",
                 "sha256": "a" * 64}]
        # Eligibility fails (no order attempt) -> _settle_record returns record
        # with pnl=None; settle_from_feed must not dereference None.
        assert legacy_pipeline.settle_from_feed(ledger, settings, feed, client=None) == 0


def test_empty_tickers_fails_closed_without_api_calls(monkeypatch):
    calls = []

    class DummyClient:
        def get_markets(self, **kw):
            calls.append(kw)
            return {"markets": []}

        def auth_check(self):
            calls.append("auth")
            return {"checked_at": "now", "balance": {}}

    monkeypatch.setattr(legacy_pipeline, "KalshiDemoClient", lambda *a, **k: DummyClient())
    monkeypatch.setattr(legacy_pipeline, "Settings", type("S", (), {"from_env": staticmethod(lambda: Settings.from_env())}))
    rc = legacy_pipeline.main(["--mode", "live", "--require-tickers",
                               "--tickers", "   ", "--branch", "test"])
    assert rc == 2
    assert calls == []


def test_run_live_empty_tickers_makes_no_market_polls(monkeypatch):
    calls = []

    class DummyClient:
        def get_markets(self, **kw):
            calls.append(kw)
            return {"markets": []}

        def auth_check(self):
            return {"checked_at": "now", "balance": {}}

    monkeypatch.setattr(legacy_pipeline, "collectors", type("C", (), {
        "espn_scoreboard": staticmethod(lambda *a, **k: (None, {})),
        "read_results_feed": staticmethod(lambda *a, **k: []),
    }))
    monkeypatch.setattr(legacy_pipeline, "fetch_injuries_live", lambda *a, **k: {})
    monkeypatch.setattr(legacy_pipeline, "live_opportunities", lambda *a, **k: ([], []))
    monkeypatch.setattr(legacy_pipeline, "live_props", lambda *a, **k: ([], [], [], 0.0))
    monkeypatch.setattr(legacy_pipeline, "live_weather", lambda *a, **k: ({}, ""))
    monkeypatch.setattr(legacy_pipeline, "settle_from_feed", lambda *a, **k: 0)
    with tempfile.TemporaryDirectory() as td:
        ledger = Ledger(Path(td))
        settings = Settings.from_env()
        limitations: list[str] = []
        out = legacy_pipeline.run_live(settings, ledger, DummyClient(), [], limitations, [])
        assert out["tracking"] == {}
        assert calls == []
        assert any("No TRACKED_TICKERS" in m for m in limitations)
        assert any("no_tickers_configured" in (e["payload"])
                   for e in ledger.entries if e["type"] == "FINDING")
