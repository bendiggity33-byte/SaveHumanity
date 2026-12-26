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


# ---------------------------------------------------------------------------
# Actuals: the "unexpected weather" half of the brief. Forecasts and revisions
# were already captured; actual observations were not, so nothing could measure
# how a surprise moves a threshold contract.
# ---------------------------------------------------------------------------
def record_actual(conn, ticker: str, actual_value: float, source: str,
                  ts: float | None = None, *, payload_sha256: str | None = None) -> int:
    """Store one observed value for a weather contract (provenance optional)."""
    ts = time.time() if ts is None else ts
    cur = conn.execute(
        "INSERT INTO weather_actuals(ticker,ts,actual_value,source) VALUES(?,?,?,?)",
        (ticker, ts, float(actual_value), source))
    conn.commit()
    return cur.lastrowid


def _observation_value(obs: dict) -> tuple[float | None, str | None]:
    """Pull a °F/°C value out of an NWS observation payload (best-effort)."""
    props = (obs or {}).get("properties") or {}
    for key in ("temperature", "maxTemperatureLast24Hours", "minTemperatureLast24Hours"):
        bag = props.get(key) or {}
        if isinstance(bag, dict) and bag.get("value") is not None:
            return float(bag["value"]), bag.get("unitCode")
    return None, None


def ingest_nws_actuals(conn, ticker: str, station_id: str, *, convert_c_to_f: bool = True,
                       fetch=None, summary: dict | None = None) -> list[dict]:
    """Fetch the latest NWS observations for `station_id` into weather_actuals.

    Network-dependent: fails soft and logs to the run summary so an offline run
    never breaks a cycle. Every stored row carries source
    ``nws_observations:<station>`` so actuals are never confused with forecasts.
    """
    fetch = fetch or fetch_nws_observations
    out: list[dict] = []
    if summary is not None:
        summary.setdefault("weather_actuals", 0)
    try:
        payload = fetch(station_id)
    except Exception as e:  # noqa: BLE001 - never break a cycle on weather IO
        if summary is not None:
            summary.setdefault("errors", []).append(f"nws observations {station_id}: {e}")
        return out
    for obs in (payload or {}).get("features") or []:
        value, unit = _observation_value(obs)
        if value is None:
            continue
        if convert_c_to_f and unit and "degC" in str(unit):
            value = value * 9.0 / 5.0 + 32.0
        ts = None
        stamp = ((obs or {}).get("properties") or {}).get("timestamp")
        if stamp:
            try:
                from .price_tracker import parse_close_ts
                ts = parse_close_ts(stamp)
            except Exception:  # noqa: BLE001
                ts = None
        record_actual(conn, ticker, value, f"nws_observations:{station_id}", ts)
        out.append({"ticker": ticker, "value": round(value, 2), "ts": ts})
    if summary is not None:
        summary["weather_actuals"] = summary.get("weather_actuals", 0) + len(out)
    return out


def forecast_error_study(conn, ticker: str, window_s: float = 3600.0) -> dict:
    """Surprise = |actual − last forecast|, and the price move it produced.

    For each actual observation: the reference forecast is the newest revision
    at or before it; the price move is measured from the last two-sided tick
    before the actual to the last two-sided tick inside ``window_s`` after it.
    A positive relationship between surprise and |Δprice| is the "unexpected
    weather moves contracts" effect the brief asks about; a null is reported as
    a null.
    """
    actuals = conn.execute(
        "SELECT ts, actual_value, source FROM weather_actuals WHERE ticker=? ORDER BY ts",
        (ticker,)).fetchall()
    events, xs, ys = [], [], []
    for a in actuals:
        f = conn.execute(
            "SELECT ts, forecast_value FROM weather_revisions WHERE ticker=? AND ts<=? "
            "ORDER BY ts DESC LIMIT 1", (ticker, a["ts"])).fetchone()
        if f is None:
            continue
        p_pre = price_at(conn, ticker, a["ts"] - 1)
        p_post = price_at(conn, ticker, a["ts"] + window_s)
        surprise = float(a["actual_value"]) - float(f["forecast_value"])
        dprice = None if (p_pre is None or p_post is None) else round(p_post - p_pre, 4)
        events.append({"ts": a["ts"], "forecast": f["forecast_value"],
                       "actual": a["actual_value"], "surprise": round(surprise, 4),
                       "d_price": dprice, "source": a["source"]})
        if dprice is not None:
            xs.append(abs(surprise))
            ys.append(abs(dprice))
    corr = None
    if len(xs) >= 3 and statistics.pstdev(xs) > 0 and statistics.pstdev(ys) > 0:
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        corr = round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 4) if den else None
    return {"ticker": ticker, "actuals": len(actuals), "events": events,
            "corr_surprise_vs_abs_dprice": corr,
            "mean_surprise": (round(statistics.fmean(e["surprise"] for e in events), 4)
                              if events else None),
            "max_surprise": (round(max(abs(e["surprise"]) for e in events), 4) if events else None),
            "window_s": window_s}
