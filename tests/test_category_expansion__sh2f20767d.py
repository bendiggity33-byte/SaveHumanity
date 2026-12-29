"""Session arena/2f20767d — category models, category gates, discovery
collector, weather-refresh defect fix, and sweep mechanics."""
from __future__ import annotations

import math
import sqlite3

import pytest

from savehumanity import category_models as cm
from savehumanity.category_gates import (
    CATEGORY_GATE_KEYS, GEO_BLOCKED_CATEGORIES, HARD_SETS,
    configs_for_category, evaluate_category_gates,
)
from savehumanity.config import Config, categorize_series
from savehumanity.kalshi_markets import (
    MENTIONS_RESEARCH_SERIES, POLITICS_RESEARCH_SERIES,
    RESEARCH_RESOLUTION_SERIES, discover_category_series, ingest_kalshi_markets,
    ingest_research_markets,
)
from savehumanity.db import connect as db_connect


def _full_ctx(**over):
    ctx = {
        "provenance_ok": True, "input_age_hours": 2.0, "agreement_value": 1.5,
        "edge_prob": 0.08, "ev_per_contract": 0.05, "spread_dollars": 0.03,
        "open_interest": 500, "seconds_to_close": 86400.0,
        "duplicate_client_order_id": False, "daily_risk_units_after": 1.0,
    }
    ctx.update(over)
    return ctx


# ---------------------------------------------------------------- models
def test_weather_prob_directions_and_range():
    assert cm.weather_prob(None, direction="above", threshold=65) is None
    assert cm.weather_prob(70, direction="above", threshold=65, lead_days=1) == pytest.approx(
        cm.norm_sf((65 - 70) / 2.5), abs=1e-9)
    p_between = cm.weather_prob(70, direction="between", threshold=68,
                                threshold_hi=72, lead_days=1)
    assert 0.5 < p_between < 0.65
    assert cm.weather_prob(70, direction="sideways", threshold=65) is None
    # sigma scales with lead and shrinks for Celsius contracts
    assert cm.weather_sigma(7) > cm.weather_sigma(0)
    assert cm.weather_sigma(1, unit="C") == pytest.approx(cm.weather_sigma(1, unit="F") * 5 / 9)


def test_gbm_threshold_monotone_and_expiry():
    p = cm.gbm_threshold_prob(100, strike=110, tau_years=30 / 365, category="Crypto")
    assert 0.1 < p < 0.5
    p_above = cm.gbm_threshold_prob(100, strike=90, tau_years=30 / 365, category="Crypto")
    assert p_above > p
    assert cm.gbm_threshold_prob(100, strike=90, tau_years=0) == 1.0
    assert cm.gbm_threshold_prob(None, strike=90, tau_years=1) is None
    p_between = cm.gbm_between_prob(100, lo=90, hi=110, tau_years=30 / 365, category="Finance")
    assert 0.3 < p_between < 0.97


def test_count_models_poisson_nb_and_consistency():
    # Poisson known values: P(X>=1|lam=2) = 1-e^-2
    assert cm.count_prob(None, direction="above", threshold=1, rate_lambda=2.0) == \
        pytest.approx(1 - math.exp(-2), abs=1e-9)
    assert cm.count_prob(None, direction="exactly", threshold=0, rate_lambda=2.0) == \
        pytest.approx(math.exp(-2), abs=1e-9)
    p_between = cm.count_prob(None, direction="between", threshold=80, threshold_hi=99,
                              rate_lambda=95)
    assert 0.55 < p_between < 0.72
    # NB chosen only with >=8 obs and overdispersion
    hist = [10, 30, 5, 25, 60, 12, 40, 8, 22, 90]
    est = cm.estimate_count_rate(hist)
    assert est["model"] == "negbin"
    assert cm.count_prob(hist, direction="above", threshold=20) is not None
    assert cm.estimate_count_rate([5, 5, 5])["model"] == "poisson"
    assert cm.count_prob(None, direction="above", threshold=3) is None  # no inputs


def test_election_and_approval_models():
    p_tossup = cm.election_win_prob({"A": 50, "B": 50}, candidate_a="A", candidate_b="B")
    assert p_tossup == pytest.approx(0.5, abs=1e-9)
    p_lead = cm.election_win_prob({"A": 54, "B": 46}, candidate_a="A", candidate_b="B")
    assert p_lead > 0.75
    # shrinkage: a wild poll average is pulled toward the prior
    assert cm.shrunk_poll_mean(70, 50) < 70
    p_apr = cm.approval_threshold_prob(44, direction="above", threshold=40)
    assert p_apr > 0.8
    assert cm.election_win_prob({"A": 52}, candidate_a="A", candidate_b="B") is None


def test_culture_model_trend_and_fallback():
    hist = [1e6 * (1.1 ** i) for i in range(14)]
    p = cm.culture_count_prob(hist, direction="above", threshold=2.6e6)
    assert 0.4 < p < 0.85
    # short history falls back to the count model
    assert cm.culture_count_prob([10, 12, 11], direction="above", threshold=12) is not None
    assert cm.culture_count_prob(None, direction="above", threshold=1) is None


def test_calibration_metrics_and_platt_guardrail():
    assert cm.brier([(1.0, 1), (0.0, 0)]) == 0.0
    assert cm.logloss([(0.5, 1)]) == pytest.approx(math.log(2), abs=1e-5)
    assert cm.platt_fit([(0.9, 1)] * 10) is None  # <30 pairs: never fit
    pairs = [(0.9, 1)] * 25 + [(0.1, 0)] * 25
    ab = cm.platt_fit(pairs)
    assert ab is not None and ab[0] > 0
    bins = cm.calibration_bins([(0.05, 0)] * 5 + [(0.95, 1)] * 5)
    assert bins[0]["realised_freq"] == 0.0 and bins[-1]["realised_freq"] == 1.0


# ---------------------------------------------------------------- gates
def test_category_gate_roster_complete_and_keys():
    r = evaluate_category_gates("Weather", _full_ctx(), min_gates_passed=10)
    assert [g["gate_key"] for g in r["gates"]] == list(CATEGORY_GATE_KEYS)
    assert r["complete_gate_set"] and r["passed_gates"] == 10
    assert r["decision"] == "TRADE"
    # research mode never actionable
    assert r["actionable"] is False and r["research_only"] is True


def test_category_gate_na_is_never_a_pass():
    r = evaluate_category_gates("Crypto", _full_ctx(provenance_ok=None),
                                min_gates_passed=1, hard_gates=())
    assert r["complete_gate_set"] is False
    assert r["decision"] == "NO_TRADE"


def test_category_gate_hard_sets_and_k_sweep():
    # exactly 9 pass (freshness fails): k=9 passes, k=10 fails; STRICT hard set
    # needs EDGE_EV (passes) + PROVENANCE + RISK_LIMITS (pass) -> TRADE at k=9
    ctx = _full_ctx(input_age_hours=999.0, agreement_value=300.0)
    r9 = evaluate_category_gates("Crypto", ctx, min_gates_passed=9,
                                 hard_gates=HARD_SETS["STANDARD"])
    assert r9["passed_gates"] == 9 and r9["decision"] == "TRADE"
    r10 = evaluate_category_gates("Crypto", ctx, min_gates_passed=10,
                                  hard_gates=HARD_SETS["STANDARD"])
    assert r10["decision"] == "NO_TRADE"
    # hard-gate failure blocks even at k=1
    r_hard = evaluate_category_gates("Crypto", _full_ctx(ev_per_contract=-1.0, agreement_value=300.0),
                                     min_gates_passed=1, hard_gates=HARD_SETS["STRICT"])
    assert r_hard["decision"] == "NO_TRADE" and "EDGE_EV" in r_hard["hard_missing"]


def test_geo_blocked_categories_research_only_and_fail_closed_on_trade():
    for cat in ("Mentions", "Politics", "Culture", "Elections/Politics"):
        assert cat in GEO_BLOCKED_CATEGORIES
        r = evaluate_category_gates(cat, _full_ctx(), min_gates_passed=5, mode="trade")
        assert r["decision"] == "NO_TRADE"  # DEMO_ALLOWED fails closed
        r2 = evaluate_category_gates(cat, _full_ctx(), min_gates_passed=5, mode="research")
        assert r2["decision"] == "TRADE" and r2["actionable"] is False
    r = evaluate_category_gates("Crypto", _full_ctx(), min_gates_passed=5, mode="trade")
    assert r["actionable"] is True


def test_category_specific_gate_names_and_thresholds():
    r = evaluate_category_gates("Weather", _full_ctx(agreement_value=9.0),
                                min_gates_passed=1, hard_gates=())
    g03 = [g for g in r["gates"] if g["gate_key"] == "MODEL_AGREEMENT"][0]
    assert g03["name"] == "FORECAST_AGREEMENT" and g03["status"] == "FAIL"
    r = evaluate_category_gates("Elections/Politics",
                                _full_ctx(agreement_value=2.0, input_age_hours=400.0),
                                min_gates_passed=1, hard_gates=())
    by_key = {g["gate_key"]: g for g in r["gates"]}
    assert by_key["INPUT_FRESHNESS"]["name"] == "POLL_FRESHNESS"
    assert by_key["INPUT_FRESHNESS"]["status"] == "FAIL"          # 400h > 14d? no: 400h=16.7d > 14d
    assert by_key["MODEL_AGREEMENT"]["status"] == "FAIL"          # 2 polls < 3


def test_configs_grid_is_40_per_category():
    cfgs = configs_for_category("Weather")
    assert len(cfgs) == 40
    assert {c.min_gates_passed for c in cfgs} == set(range(1, 11))
    assert {c.hard_set_name for c in cfgs} == set(HARD_SETS)


def test_title_verified_category_mappings_added():
    cfg = Config()
    assert categorize_series("KXTRUMPENDORSEMENTS", cfg) == "Politics"
    assert categorize_series("KXMAMDANIEO", cfg) == "Politics"
    assert categorize_series("KXTRUMPVH", cfg) == "Politics"
    assert categorize_series("KXCOPPERD", cfg) == "Commodities"
    assert categorize_series("KXNORTHSTARSNOW", cfg) == "Weather"
    assert categorize_series("KXISRNLGAME", cfg) == "Soccer"
    # frozen mystery-series case stays Other (do not relitigate)
    assert categorize_series("KXQUICKSETTLE", cfg) == "Other"


# ---------------------------------------------------------------- discovery
class _EventsClient:
    def __init__(self, pages):
        self._pages = pages
        self.base_url = "https://external-api-read.demo.kalshi.co/trade-api/v2"

    def get_events(self, *, status="open", limit=100, cursor=None, series_ticker=None):
        return self._pages.pop(0) if self._pages else {"events": [], "cursor": ""}


def test_discover_category_series_groups_by_kalshi_category():
    client = _EventsClient([
        {"events": [
            {"category": "Elections", "series_ticker": "KXPRES", "event_ticker": "KXPRES-28"},
            {"category": "Sports", "series_ticker": "KXNBAGAME", "event_ticker": "KXNBAGAME-26"},
            {"category": "Mentions", "event_ticker": "KXTRUTHSOCIAL-27JAN02"},
        ], "cursor": "abc"},
        {"events": [
            {"category": "Entertainment", "series_ticker": "KXOSCARS", "event_ticker": "KXOSCARS-27"},
        ], "cursor": ""},
    ])
    found = discover_category_series(client, max_pages=5)
    assert found["KXPRES"] == "Elections"
    assert "KXNBAGAME" not in found
    assert found["KXTRUTHSOCIAL"] == "Mentions"  # derived from event ticker prefix
    assert found["KXOSCARS"] == "Entertainment"


def test_discover_fail_soft_without_get_events():
    class _Bare:
        pass
    assert discover_category_series(_Bare()) == {}


def test_research_series_constants_verified_and_resolutions_default():
    for s in POLITICS_RESEARCH_SERIES + MENTIONS_RESEARCH_SERIES:
        assert s.startswith("KX")
    # default resolution sweep includes sports + politics/mentions
    assert "KXNBAGAME" in RESEARCH_RESOLUTION_SERIES
    assert "KXTRUTHSOCIAL" in RESEARCH_RESOLUTION_SERIES
    assert "KXTRUMPACT" in RESEARCH_RESOLUTION_SERIES


class _SeriesMarketsClient:
    """Fake client: get_markets honours series_ticker; get_events discovers."""
    base_url = "https://external-api-read.demo.kalshi.co/trade-api/v2"

    def get_events(self, *, status="open", limit=100, cursor=None, series_ticker=None):
        return {"events": [
            {"category": "Elections", "series_ticker": "KXPRES", "event_ticker": "KXPRES-28"},
        ], "cursor": ""}

    def get_markets(self, *, status="open", limit=100, cursor=None, series_ticker=None,
                    event_ticker=None, mve_filter=None):
        if series_ticker == "KXPRES":
            return {"markets": [{
                "ticker": "KXPRES-28-D", "event_ticker": "KXPRES-28",
                "series_ticker": "KXPRES", "title": "Will the Democratic Party win?",
                "yes_bid_dollars": "0.48", "yes_ask_dollars": "0.52",
                "last_price_dollars": "0.50", "open_interest_fp": "1000",
                "volume_fp": "5000", "close_time": "2028-11-07T15:00:00Z",
            }], "cursor": ""}
        return {"markets": [], "cursor": ""}


def test_ingest_research_markets_includes_discovered_series(tmp_path):
    conn = db_connect(tmp_path / "t.db")
    summary: dict = {}
    n = ingest_research_markets(conn, _SeriesMarketsClient(), Config(), summary,
                                max_pages=1, series_max_pages=1, discovery_max_pages=2)
    assert n >= 1
    row = conn.execute("SELECT category, series_ticker FROM markets WHERE ticker='KXPRES-28-D'").fetchone()
    assert row is not None and row["series_ticker"] == "KXPRES"
    assert summary["discovered_category_series_total"] >= 1
    conn.close()


def test_ingest_global_skip_still_fetches_extra_series(tmp_path):
    conn = db_connect(tmp_path / "t.db")
    summary: dict = {}
    n = ingest_kalshi_markets(conn, _SeriesMarketsClient(), Config(), summary,
                              max_pages=1, sports_series=(), include_global=False,
                              extra_series=("KXPRES",))
    assert n == 1
    conn.close()


# ---------------------------------------------------------------- weather fix
def test_refresh_live_weather_processes_open_markets_first(tmp_path):
    """Regression: ASC-by-close ordering selected only closed contracts,
    so zero live weather events were ever created in production."""
    from savehumanity.weather import refresh_live_weather
    conn = db_connect(tmp_path / "w.db")
    now = 1_798_000_000.0  # 2026-12-31-ish
    import datetime
    def iso(ts):
        return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    # 300 already-closed Tokyo contracts (would fill the old LIMIT window)
    for i in range(300):
        rows.append((f"CLOSED-{i}", "Will the maximum temperature in Tokyo on Dec 26, 2026 be 12° or above?",
                     iso(now - 86400)))
    # one open contract closing soon
    rows.append(("OPEN-1", "Will the maximum temperature in Tokyo on Dec 31, 2026 be 12° or above?",
                 iso(now + 3600)))
    conn.executemany(
        "INSERT INTO markets(ticker,event_ticker,series_ticker,title,category,close_time,source,retrieved_at)"
        " VALUES(?,'E','S',?,'Weather',?,'kalshi_demo',0)", rows)
    conn.commit()

    def fake_fetcher(lat, lon, kind, unit):
        return {"value": 15.0, "provider": "Fake"}

    s = refresh_live_weather(conn, forecast_fetcher=fake_fetcher, max_tickers=10, now_ts=now)
    assert s["skipped_closed"] >= 300
    assert s["events_created"] >= 1
    ev = conn.execute("SELECT ticker FROM weather_events WHERE ticker='OPEN-1'").fetchone()
    assert ev is not None
    conn.close()


# ---------------------------------------------------------------- sweep
def test_sweep_mechanics_on_synthetic_candidates():
    from savehumanity.category_sweep import evaluate_configs, metrics_from_trades
    cands = {"Weather": [{
        "category": "Weather", "side": "YES", "price": 0.40, "model_prob": 0.60,
        "market_mid_side": 0.42, "edge_prob": 0.20, "won": True,
        "input_age_hours": 1.0, "agreement_value": 1.0, "spread_dollars": 0.02,
        "open_interest": 1000, "seconds_to_close": 3600.0,
    }]}
    rows = evaluate_configs(cands)
    assert len(rows) == 40
    strict10 = [r for r in rows if r["hard_set"] == "STRICT" and r["min_gates_passed"] == 10][0]
    assert strict10["n_trades"] == 1 and strict10["total_pnl_usd"] > 0
    none1 = [r for r in rows if r["hard_set"] == "NONE_DIAGNOSTIC" and r["min_gates_passed"] == 1][0]
    assert none1["evidence_tier"] == "SYNTHETIC_STUDY"
    m = metrics_from_trades([(5.0, 10.0), (-5.0, 10.0), (5.0, 10.0)])
    assert m["win_rate"] == pytest.approx(2 / 3, abs=1e-3)
    assert m["status"] == "INSUFFICIENT_DATA"


def test_verify_prereg_sidecar(tmp_path):
    from savehumanity.category_sweep import verify_prereg, PREREG_PATH
    out = verify_prereg(PREREG_PATH)
    if PREREG_PATH.exists():
        assert out["sidecar_ok"] is True
        assert len(out["sha256"]) == 64
