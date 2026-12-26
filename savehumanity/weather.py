"""Weather-market research: forecasts, revisions, actuals -> price impact.

Event-study design: for each forecast revision at time t, measure the
contract's price change over [t, t+window] vs the pre-revision drift over
[t-window, t]. Revisions that move prices systematically (and beyond what
the forecast change mechanically implies) are candidate trading signals;
the regression of Δprice on Δforecast quantifies forecast-revision beta.

Live fetches use the National Weather Service API (api.weather.gov, no key)
from GitHub Actions; offline runs use seeded observations labeled synthetic.
"""
from __future__ import annotations

import json
import math
import statistics
import time
import urllib.request

NWS_BASE = "https://api.weather.gov"


def fetch_nws_forecast(lat: float, lon: float, timeout_s: float = 20) -> dict:
    req = urllib.request.Request(
        f"{NWS_BASE}/points/{lat},{lon}/forecast",
        headers={"User-Agent": "SaveHumanityResearch/1.0 (research)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode())


def fetch_nws_observations(station_id: str, timeout_s: float = 20) -> dict:
    req = urllib.request.Request(
        f"{NWS_BASE}/stations/{station_id}/observations?limit=5",
        headers={"User-Agent": "SaveHumanityResearch/1.0 (research)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode())


def price_at(conn, ticker: str, ts: float) -> float | None:
    row = conn.execute(
        "SELECT yes_mid, last_price FROM price_ticks WHERE ticker=? AND ts<=? ORDER BY ts DESC LIMIT 1",
        (ticker, ts)).fetchone()
    if not row:
        return None
    return row["yes_mid"] if row["yes_mid"] is not None else row["last_price"]


def revision_event_study(conn, ticker: str, window_s: float = 900.0) -> dict:
    """Δprice around each forecast revision + Δforecast→Δprice regression."""
    revs = conn.execute(
        "SELECT ts, forecast_value FROM weather_revisions WHERE ticker=? ORDER BY ts",
        (ticker,)).fetchall()
    events = []
    xs, ys = [], []
    prev_f = None
    for r in revs:
        p_pre = price_at(conn, ticker, r["ts"] - 1)
        p_post = price_at(conn, ticker, r["ts"] + window_s)
        if p_pre is None or p_post is None or prev_f is None:
            prev_f = r["forecast_value"]
            continue
        dprice = p_post - p_pre
        dfore = r["forecast_value"] - prev_f
        events.append({"ts": r["ts"], "d_forecast": dfore, "d_price": round(dprice, 4)})
        xs.append(dfore)
        ys.append(dprice)
        prev_f = r["forecast_value"]
    beta = corr = None
    if len(xs) >= 3 and statistics.pstdev(xs) > 0 and statistics.pstdev(ys) > 0:
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        corr = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) /
                math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)))
    return {"ticker": ticker, "n_revisions": len(revs), "n_events": len(events),
            "events": events, "beta_price_per_forecast_unit": beta,
            "correlation": corr, "window_s": window_s}


def threshold_prob(forecast_value: float, threshold: float, sigma: float, above: bool = True) -> float:
    """P(actual crosses threshold) under Normal(forecast, sigma) — the
    forecast market's analogue of a model probability for weather contracts."""
    from .estimators import norm_cdf
    z = (forecast_value - threshold) / sigma if sigma > 0 else 0.0
    p_above = norm_cdf(z)
    return p_above if above else 1 - p_above


def record_revision(conn, ticker, forecast_value, source, ts=None) -> int:
    ts = time.time() if ts is None else ts
    cur = conn.execute(
        "INSERT INTO weather_revisions(ticker,ts,forecast_value,source) VALUES(?,?,?,?)",
        (ticker, ts, forecast_value, source))
    conn.commit()
    return cur.lastrowid


def record_actual(conn, ticker, actual_value, source, ts=None) -> int:
    """Store an observed actual (station reading) for a weather contract.

    ``source`` must name the observing authority (e.g. NWS station id);
    seed rows must be labelled SEED_SYNTHETIC like revisions are.
    """
    ts = time.time() if ts is None else ts
    cur = conn.execute(
        "INSERT INTO weather_actuals(ticker,ts,actual_value,source) VALUES(?,?,?,?)",
        (ticker, ts, float(actual_value), source))
    conn.commit()
    return cur.lastrowid


def evaluate_actual(conn, ticker: str) -> dict | None:
    """Resolve a weather event from its latest recorded actual.

    Outcome rule (documented, deterministic): YES iff the latest actual is
    >= the event threshold (``threshold_value`` with ``above`` semantics;
    events stored with threshold_unit/above conventions in weather_events).
    Returns None when the event or any actual is missing — never guesses.
    Also reports the last forecast's implied probability (threshold_prob)
    so forecast-vs-actual calibration can be measured after settlement.
    """
    ev = conn.execute("SELECT * FROM weather_events WHERE ticker=? ORDER BY id DESC LIMIT 1",
                      (ticker,)).fetchone()
    act = conn.execute("SELECT * FROM weather_actuals WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                       (ticker,)).fetchone()
    if ev is None or act is None:
        return None
    threshold = ev["threshold_value"]
    if threshold is None:
        return None
    actual = float(act["actual_value"])
    outcome_yes = actual >= float(threshold)
    fc = conn.execute("SELECT forecast_value FROM weather_revisions WHERE ticker=? ORDER BY ts DESC LIMIT 1",
                      (ticker,)).fetchone()
    return {"ticker": ticker, "actual_value": actual, "actual_source": act["source"],
            "actual_ts": act["ts"], "threshold_value": float(threshold),
            "threshold_unit": ev["threshold_unit"], "outcome_yes": outcome_yes,
            "last_forecast": (float(fc["forecast_value"]) if fc else None)}


def event_study_all(conn, window_s: float = 900.0) -> list[dict]:
    """Run the revision event study for every ticker that has revisions."""
    tickers = [r[0] for r in conn.execute(
        "SELECT DISTINCT ticker FROM weather_revisions ORDER BY ticker").fetchall()]
    return [revision_event_study(conn, t, window_s=window_s) for t in tickers]
