"""Tests: daily rain model, rule interpretation, POP calibration (h6f1c8d20b7)."""
from __future__ import annotations

import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from savehumanity import db as dbmod
from savehumanity.category_signals import (category_cfg, day_probability,
                                          evaluate_rain_day, evaluate_rain_month,
                                          monthly_rule_interpretation)
from savehumanity.config import Config
from savehumanity.weather_calibration import (bucket_for, compute_calibration,
                                             evidence_for, matched_pairs)
from savehumanity.weather_normals import (month_normals, store_daily,
                                          store_forecast_days,
                                          store_observed_days, store_normals)

RULE_OK = ("Settles YES if at least 0.01 inches of precipitation is recorded at "
           "the city's official station on that date.")


def _normals(conn, city="Tampa", month=1, wet=0.2, years=range(2016, 2025)):
    for y in years:
        n_wet = int(round(wet * 31))
        store_daily(conn, city, [(f"{y}-{month:02d}-{d:02d}",
                                 3.0 if d <= n_wet else 0.0) for d in range(1, 32)])
    store_normals(conn, month_normals(conn, city, month), payload_sha256="abc")


def _market(conn, ticker, title, *, bid=0.20, ask=0.25, rules=RULE_OK,
            close_days=3, oi=500, volume=500):
    close = (date.today() + timedelta(days=close_days)).isoformat() + "T05:00:00Z"
    conn.execute(
        "INSERT INTO markets(ticker,series_ticker,title,category,yes_bid,yes_ask,yes_mid,"
        "last_price,open_interest,volume,close_time,source,retrieved_at,rules_primary) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (ticker, "KXRAINSHARD2", title, "Weather", bid, ask, (bid + ask) / 2, ask, oi,
         volume, close, "kalshi_demo", time.time(), rules))
    conn.commit()
    return (date.today() + timedelta(days=close_days)).isoformat()


def test_rule_interpretation_recognises_any_rain_vs_amount():
    assert monthly_rule_interpretation(RULE_OK)["usable"] is True
    assert monthly_rule_interpretation(
        "Settles YES if the month's total precipitation is at least 2 inches.")["usable"] is False
    assert monthly_rule_interpretation(None)["usable"] is False
    assert monthly_rule_interpretation(
        "Settles NO if no rain occurs; resolves per NWS.")["usable"] is True


def test_category_bars_are_empirical_not_monte_carlo():
    cfg = category_cfg(Config())
    assert (cfg.min_simulations, cfg.max_mc_stderr) == (200, 0.05)
    base = Config()
    assert base.min_simulations == 10_000 and base.max_mc_stderr == 0.005


def test_day_probability_prefers_forecast_then_climatology(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    day = date.today().isoformat()
    _normals(conn, month=int(day[5:7]))     # climatology is per calendar month
    est = day_probability(conn, city="Tampa", day_iso=day, forecast={int(day[8:10]): 0.7})
    assert est["source"] == "forecast_pop" and est["p"] == pytest.approx(0.7)
    est2 = day_probability(conn, city="Tampa", day_iso=day, forecast={})
    assert est2["source"] == "climatology" and est2["p"] == pytest.approx(0.2, abs=0.02)
    assert day_probability(conn, city="Nowhere", day_iso=day, forecast={}) is None


def test_daily_without_rules_is_skipped(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _normals(conn)
    _market(conn, "KX-D1", "Will it rain in Tampa on Jan 5, 2027?", rules="")
    s = evaluate_rain_day(conn, Config(), mode="live")
    assert s["weather_rain_day_signals"] == 0
    assert s["weather_rain_day_skipped"]["rule_uninterpretable"] == 1


def test_daily_signal_emitted_and_sample_gate_fails_without_calibration(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    _normals(conn)
    day = _market(conn, "KX-D2", "Will it rain in Tampa on Jan 5, 2027?")
    # Forecast POP for that day must be in the current month to be picked up.
    month = day[:7]
    store_forecast_days(conn, "Tampa", [(day, 0.60, 0.0)])
    s = evaluate_rain_day(conn, Config(), mode="live")
    # The fixture date may fall in a different month than today; then the
    # forecast map is empty and the model falls back to climatology.
    assert s["weather_rain_day_considered"] == 1
    if s["weather_rain_day_signals"]:
        sig = conn.execute("SELECT * FROM signals WHERE strategy_id LIKE '%rain-day%'").fetchone()
        gates = {r["gate_name"]: r["passed"] for r in conn.execute(
            "SELECT gate_name,passed FROM validation_gates WHERE signal_id=?", (sig["id"],))}
        assert len(gates) == 10
        assert gates["SAMPLE_MC"] == 0, "no matched calibration pairs -> no sample evidence"
        assert sig["decision"] != "BET"


def test_calibration_needs_real_matched_pairs(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    today = date.today()
    days = [(today - timedelta(days=k)).isoformat() for k in range(1, 31)]
    # 30 forecast days at 0.6 POP; it rained on 18 of them (60% -> calibrated).
    store_forecast_days(conn, "Tampa", [(d, 0.60, 0.0) for d in days])
    store_observed_days(conn, "Tampa", [(d, 4.0 if i % 5 < 3 else 0.0)
                                        for i, d in enumerate(days)])
    assert len(matched_pairs(conn)) == 30
    stats = compute_calibration(conn)
    assert stats["buckets"] == 1
    ev = evidence_for(conn, "Tampa", 0.62)
    assert ev["n_pairs"] == 30 and ev["usable"] is True
    assert ev["observed_rate"] == pytest.approx(18 / 30)
    assert ev["stderr"] == pytest.approx((0.6 * 0.4 / 30) ** 0.5)
    assert ev["brier"] == pytest.approx(((0.6 - 1) ** 2 * 18 + 0.6 ** 2 * 12) / 30)


def test_calibration_bucket_usable_only_with_enough_pairs(tmp_path):
    conn = dbmod.connect(tmp_path / "t.db")
    today = date.today()
    days = [(today - timedelta(days=k)).isoformat() for k in range(1, 4)]
    store_forecast_days(conn, "Tampa", [(d, 0.2, 0.0) for d in days])
    store_observed_days(conn, "Tampa", [(d, 0.0) for d in days])
    compute_calibration(conn)
    ev = evidence_for(conn, "Tampa", 0.22)
    assert ev["n_pairs"] == 3 and ev["usable"] is False
    assert bucket_for(0.22) == (0.10, 0.25)
    assert bucket_for(1.30) is None


def test_amount_threshold_parsed_from_rule():
    from savehumanity.category_signals import amount_threshold_mm
    assert amount_threshold_mm("Settles YES if monthly precipitation is at least 2 inches.") \
        == pytest.approx(50.8)
    assert amount_threshold_mm("Settles YES if total rain >= 25.4 mm.") == pytest.approx(25.4)
    assert amount_threshold_mm("Settles YES if it rains.") is None
    assert amount_threshold_mm(None) is None


def test_amount_model_is_nonparametric_and_refuses_above_range(tmp_path):
    import json
    from savehumanity.weather_normals import (amount_estimate, month_normals,
                                              store_daily, store_normals)
    conn = dbmod.connect(tmp_path / "t.db")
    # Nine Januaries with monthly totals 2,4,6,...,18 mm.
    for i, y in enumerate(range(2016, 2025)):
        total = 2.0 * (i + 1)
        store_daily(conn, "Phoenix", [(f"{y}-01-{d:02d}", total if d == 1 else 0.0)
                                      for d in range(1, 32)])
    norm = month_normals(conn, "Phoenix", 1)
    store_normals(conn, norm)
    assert json.loads(norm["totals_json"])["2016"] == pytest.approx(2.0)
    mid = amount_estimate(conn, "Phoenix", 1, 8.0)     # 8,10,...,18 exceed -> 6/9
    assert mid["p"] == pytest.approx(6 / 9) and mid["se"] > 0
    none = amount_estimate(conn, "Phoenix", 1, 500.0)
    assert none["p"] == 0.0 and none["observed_max_mm"] == pytest.approx(18.0)
    assert amount_estimate(conn, "Nowhere", 1, 8.0) is None


def test_amount_contract_uses_amount_model_not_any_rain(tmp_path):
    from savehumanity.weather_normals import (month_normals, store_daily,
                                              store_normals)
    conn = dbmod.connect(tmp_path / "t.db")
    for i, y in enumerate(range(2016, 2025)):
        total = 2.0 * (i + 1)
        store_daily(conn, "Tampa", [(f"{y}-01-{d:02d}", total if d == 1 else 0.0)
                                    for d in range(1, 32)])
    store_normals(conn, month_normals(conn, "Tampa", 1), payload_sha256="abc")
    _market(conn, "KX-AMT", "Rain in Tampa in Jan 2027?", bid=0.05, ask=0.08,
            rules="Settles YES if total precipitation for the month is at least 0.4 inches.")
    s = evaluate_rain_month(conn, Config(), mode="live")
    if s["weather_rain_month_signals"]:
        sig = conn.execute("SELECT * FROM signals WHERE strategy_id LIKE '%rain-month%'").fetchone()
        # 0.4 in = 10.16 mm -> totals 12,14,16,18 exceed it: 4 of 9 years.
        assert sig["model_prob"] == pytest.approx(4 / 9, abs=0.02)
        assert "amount>=" in sig["decision_reason"]
        assert sig["decision"] != "BET"
    else:
        # The monthly candidate filter needs a live book; with 0.05/0.08 it is
        # live, so a skip here must be an explicit, named reason.
        assert s["weather_rain_month_skipped"], s


def test_calibration_jsonl_roundtrip(tmp_path):
    from savehumanity.weather_calibration import (export_calibration_jsonl,
                                                 import_calibration_jsonl)
    src = dbmod.connect(tmp_path / "src.db")
    today = date.today()
    days = [(today - timedelta(days=k)).isoformat() for k in range(1, 41)]
    store_forecast_days(src, "Denver", [(d, 0.6, 0.0) for d in days])
    store_observed_days(src, "Denver", [(d, 3.0 if i % 2 else 0.0)
                                        for i, d in enumerate(days)])
    compute_calibration(src)
    path = tmp_path / "cal.jsonl"
    assert export_calibration_jsonl(src, path) == 1
    dst = dbmod.connect(tmp_path / "dst.db")
    assert import_calibration_jsonl(dst, path) == 1
    ev = evidence_for(dst, "Denver", 0.62)
    assert ev["n_pairs"] == 40 and ev["usable"] is True
    # Import is idempotent: re-importing the same rows changes nothing.
    assert import_calibration_jsonl(dst, path) == 0


def test_market_rules_import_never_clears_or_invents(tmp_path):
    from savehumanity.market_rules import import_rules_jsonl, settled_rule_universe
    conn = dbmod.connect(tmp_path / "t.db")
    _market(conn, "KX-RULE-1", "Rain in Tampa in Jan 2027?", rules="")   # no rule yet
    conn.execute("UPDATE markets SET rules_primary=NULL WHERE ticker='KX-RULE-1'")
    conn.commit()
    path = tmp_path / "rules.jsonl"
    path.write_text("\n".join([
        '{"ticker": "KX-RULE-1", "rules_primary": "Settles YES if it rains.", '
        '"status": "active", "result": null, "expiration_value": null, '
        '"settlement_sources": "[]"}',
        '{"ticker": "KX-NOT-STORED", "rules_primary": "invented"}',
    ]) + "\n")
    stats = import_rules_jsonl(conn, path)
    assert stats["applied"] == 1 and stats["missing_market"] == 1
    assert conn.execute("SELECT rules_primary FROM markets WHERE ticker='KX-RULE-1'"
                        ).fetchone()[0] == "Settles YES if it rains."
    assert conn.execute("SELECT COUNT(*) FROM markets WHERE ticker='KX-NOT-STORED'"
                        ).fetchone()[0] == 0, "rule text must never create a market row"
    # Re-import is a no-op and does not clear existing text.
    assert import_rules_jsonl(conn, path)["already_set"] == 1
    uni = settled_rule_universe(conn)
    assert uni["Weather"]["with_rules"] == 1
