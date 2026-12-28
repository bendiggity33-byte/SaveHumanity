"""Weather programme (IMP-03 machinery): NWS forecast revisions vs Kalshi
weather contract prices.

Model (transparent, preregistered in STRAT-WEATHER-REV@v1):
  * A market settles on an observable (e.g. temperature at a station,
    precipitation) crossing a threshold written in the market rules.
  * Each NWS forecast issue gives a probability for that observable via a
    Normal forecast-error model: P(obs crosses T) from forecast mean f and
    error sd (config, refined from verification stats as data accrues).
  * A REVISION (new issue vs previous issue for the same valid time) that
    shifts the implied probability by >= preregistered threshold is a
    candidate signal IF the contract price has not yet moved most of the
    way (the lag hypothesis).
  * Lag measurement: for historical revision events joined to tick series,
    estimate minutes until price reaches halfway to its post-revision level
    ('half-reaction time'). IMP-03 test harness lives here so the claim is
    measured, never asserted.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..stats_math import brier, clamp, log_loss, norm_cdf

DEFAULT_FORECAST_SD_F = 3.5   # °F forecast error sd — CONFIG ASSUMPTION, refine w/ verification data
DEFAULT_REVISION_THRESHOLD = 0.08  # probability shift (preregistered)
# A forecast day needs >=20 hourly points to count as full-day coverage in
# IMP-06 calibration joins (partial-day extremes are biased by construction).
FULL_DAY_MIN_HOURS = 20


@dataclass
class RevisionEvent:
    valid_iso: str
    issued_iso: str
    old_prob: float
    new_prob: float
    shift: float


def prob_threshold_cross(forecast_value: float, threshold: float, *, above: bool = True,
                         sd: float = DEFAULT_FORECAST_SD_F) -> float:
    """P(observed crosses threshold) under Normal(forecast, sd)."""
    if sd <= 0:
        raise ValueError("sd must be positive")
    z = (forecast_value - threshold) / sd
    return clamp(norm_cdf(z) if above else norm_cdf(-z), 0.001, 0.999)


def prob_interval_cross(forecast_value: float, lo: float, hi: float, *,
                        sd: float = DEFAULT_FORECAST_SD_F) -> float:
    """P(lo <= observed < hi) under Normal(forecast, sd).

    Boundary inclusivity is immaterial under the continuous model; the
    market's own rules text governs settlement (gate G10)."""
    if sd <= 0 or hi <= lo:
        raise ValueError("need sd>0 and hi>lo")
    p = norm_cdf((hi - forecast_value) / sd) - norm_cdf((lo - forecast_value) / sd)
    return clamp(p, 0.001, 0.999)


def revision_events_interval(old_forecast: list[dict], new_forecast: list[dict], *,
                             lo: float, hi: float,
                             sd: float = DEFAULT_FORECAST_SD_F,
                             value_key: str = "temperature_f") -> list[RevisionEvent]:
    """Per-valid-time interval-probability revisions between two issues."""
    def idx(rows: list[dict]) -> dict[str, float]:
        return {r["start_iso"]: float(r[value_key]) for r in rows
                if r.get("start_iso") and r.get(value_key) is not None}
    o, n = idx(old_forecast), idx(new_forecast)
    out: list[RevisionEvent] = []
    for t in sorted(set(o) & set(n)):
        p_old = prob_interval_cross(o[t], lo, hi, sd=sd)
        p_new = prob_interval_cross(n[t], lo, hi, sd=sd)
        out.append(RevisionEvent(valid_iso=t, issued_iso="", old_prob=p_old, new_prob=p_new,
                                 shift=p_new - p_old))
    return out


def revision_events(old_forecast: list[dict], new_forecast: list[dict], *,
                    threshold_value: float, above: bool = True,
                    sd: float = DEFAULT_FORECAST_SD_F,
                    value_key: str = "temperature_f") -> list[RevisionEvent]:
    """Per-valid-time probability revisions between two NWS hourly issues."""
    def idx(rows: list[dict]) -> dict[str, float]:
        return {r["start_iso"]: float(r[value_key]) for r in rows
                if r.get("start_iso") and r.get(value_key) is not None}
    o, n = idx(old_forecast), idx(new_forecast)
    out: list[RevisionEvent] = []
    for t in sorted(set(o) & set(n)):
        p_old = prob_threshold_cross(o[t], threshold_value, above=above, sd=sd)
        p_new = prob_threshold_cross(n[t], threshold_value, above=above, sd=sd)
        out.append(RevisionEvent(valid_iso=t, issued_iso="", old_prob=p_old, new_prob=p_new,
                                 shift=p_new - p_old))
    return out


def half_reaction_minutes(ticks: list[dict], event_epoch_s: int, *,
                          pre_price: float, post_price: float,
                          max_minutes: float = 24 * 60) -> float | None:
    """Minutes from a revision event until price first reaches the halfway
    point between pre- and post-revision levels. None if never reached
    within the window (or the move was ~zero — nothing to react to)."""
    total = post_price - pre_price
    if abs(total) < 1e-9:
        return None
    half = pre_price + total / 2.0
    for t in sorted(ticks, key=lambda r: r["ts_epoch_s"]):
        if t["ts_epoch_s"] < event_epoch_s:
            continue
        mins = (t["ts_epoch_s"] - event_epoch_s) / 60.0
        if mins > max_minutes:
            break
        if (total > 0 and t["price_usd"] >= half) or (total < 0 and t["price_usd"] <= half):
            return round(mins, 2)
    return None


def price_at(ticks: list[dict], epoch_s: int) -> float | None:
    """Last tick price at or before epoch_s (as-of join, never look-ahead)."""
    best = None
    for t in ticks:
        if t["ts_epoch_s"] <= epoch_s:
            best = t["price_usd"]
    return best


def measure_lags(events: list[dict], ticks: list[dict]) -> list[dict]:
    """events: {event_epoch_s, old_prob, new_prob}; ticks: price series.

    For each material revision, take price just before the event and the
    price 6h after as reference post level, then measure half-reaction.
    Output feeds IMP-03: if median lag is ~0, the lag hypothesis is dead
    and STRAT-WEATHER-REV should be retired by its own prereg rule."""
    out = []
    st = sorted(ticks, key=lambda r: r["ts_epoch_s"])
    for e in events:
        t0 = int(e["event_epoch_s"])
        pre = price_at(st, t0)
        post = price_at(st, t0 + 6 * 3600)
        if pre is None or post is None:
            continue
        lag = half_reaction_minutes(st, t0, pre_price=pre, post_price=post)
        out.append({"event_epoch_s": t0, "prob_shift": e.get("new_prob", 0) - e.get("old_prob", 0),
                    "pre_price": pre, "post_price_6h": post, "half_reaction_minutes": lag})
    lags = sorted(o["half_reaction_minutes"] for o in out if o["half_reaction_minutes"] is not None)
    median = lags[len(lags) // 2] if lags else None
    return {"events": out, "n_with_lag": len(lags), "median_half_reaction_minutes": median}


def score_weather_probs(pairs) -> dict:
    """Out-of-sample scoring of tracked weather model probabilities.

    pairs: iterable of (prob_model, prob_market, outcome_yes). Returns
    mean log-loss / Brier for model vs market — the numbers gate G5
    needs (n>=20 and model <= market) before any weather trade can be
    justified. Unresolved or unpriced rows never enter `pairs`."""
    rows = [(clamp(float(pm), 0.001, 0.999), clamp(float(pk), 0.001, 0.999), bool(o))
            for pm, pk, o in pairs]
    if not rows:
        return {"n": 0, "model_logloss": None, "market_logloss": None,
                "model_brier": None, "market_brier": None,
                "note": "no resolved tracked weather markets yet"}
    n = len(rows)
    return {
        "n": n,
        "model_logloss": round(sum(log_loss(pm, o) for pm, _, o in rows) / n, 4),
        "market_logloss": round(sum(log_loss(pk, o) for _, pk, o in rows) / n, 4),
        "model_brier": round(sum(brier(pm, o) for pm, _, o in rows) / n, 4),
        "market_brier": round(sum(brier(pk, o) for _, pk, o in rows) / n, 4),
        "note": "tracked model probs vs contemporaneous market mid, resolved outcomes only",
    }


def calibration_stats(rows: list[dict]) -> dict:
    """Per-city forecast-error statistics from calibration rows
    (forecast day extremes minus observed day extremes, °F).
    Population sd; sd is None below n=3 (too thin to quote).
    Rows without full-day forecast coverage (fc_hours < FULL_DAY_MIN_HOURS,
    incl. legacy turn-10 rows lacking the field) are excluded: their
    forecast extremes covered only part of the day."""
    by_city: dict[str, dict[str, list[float]]] = {}
    for r in rows or []:
        if r.get("err_max_f") is None or r.get("err_min_f") is None:
            continue
        if (r.get("fc_hours") or 0) < FULL_DAY_MIN_HOURS:
            continue
        g = by_city.setdefault(r.get("city", "?"), {"max": [], "min": []})
        g["max"].append(float(r["err_max_f"]))
        g["min"].append(float(r["err_min_f"]))
    def _stats(xs):
        if not xs:
            return None, None
        mean = sum(xs) / len(xs)
        if len(xs) < 3:
            return round(mean, 2), None
        var = sum((x - mean) ** 2 for x in xs) / len(xs)
        return round(mean, 2), round(var ** 0.5, 2)
    out = {}
    for city, g in sorted(by_city.items()):
        b_max, sd_max = _stats(g["max"])
        b_min, sd_min = _stats(g["min"])
        out[city] = {"n": len(g["max"]), "bias_max_f": b_max, "sd_max_f": sd_max,
                     "bias_min_f": b_min, "sd_min_f": sd_min}
    return out


def _row_prob_variant(row: dict, *, source: str, sd: float = DEFAULT_FORECAST_SD_F):
    """Recompute a tracked row's probability under a variant forecast source:
    'hourpoint' (as tracked), 'daymax' (daily max for above/interval,
    daily min for below). Returns None when the needed aggregate is absent."""
    if source == "daymax":
        if row.get("kind") == "threshold" and row.get("threshold_above") is False:
            f = row.get("forecast_day_min_f")
        else:
            f = row.get("forecast_day_max_f")
        if f is None:
            return None
    else:
        f = row.get("forecast_f")
        if f is None:
            return None
    f = float(f)
    if row.get("kind") == "threshold":
        return prob_threshold_cross(f, float(row["threshold_f"]),
                                    above=bool(row.get("threshold_above", True)), sd=sd)
    if row.get("kind") == "interval":
        return prob_interval_cross(f, float(row["lo_f"]), float(row["hi_f"]), sd=sd)
    return None


def diagnose_oos(prob_rows: list[dict], outcomes: dict) -> dict:
    """Variant OOS diagnosis over persisted tracks (turn-9).

    outcomes: {ticker: 'yes'|'no'}. Variants:
      all_rows        — every joined row (current G5 definition)
      latest_per_market — last tracked row per ticker only (dedupes repeat
                          tracking of the same market across runs)
      daymax          — prob recomputed from forecast daily max/min
                          (settlement-extreme semantics) instead of the
                          single-hourpoint temperature; all rows, deduped
                          to latest-per-market for comparability
    Also breaks all_rows log-loss difference (model-market) down by kind,
    threshold direction, and lead-time bucket. Pure function over dicts.
    """
    from datetime import datetime, timezone

    def _lead_h(row):
        try:
            t0 = datetime.fromisoformat(str(row.get("ts_iso", "")).replace("Z", "+00:00"))
            t1 = datetime.fromisoformat(str(row.get("valid_iso", "")).replace("Z", "+00:00"))
            if t0.tzinfo is None:
                t0 = t0.replace(tzinfo=timezone.utc)
            if t1.tzinfo is None:
                t1 = t1.replace(tzinfo=timezone.utc)
            return (t1 - t0).total_seconds() / 3600.0
        except Exception:
            return None

    joined = []
    for r in prob_rows:
        out = outcomes.get(r.get("ticker", ""))
        if out not in ("yes", "no") or r.get("price_mid") is None or r.get("prob_model") is None:
            continue
        joined.append((r, out == "yes"))
    def _score(pairs):
        if not pairs:
            return {"n": 0, "model_logloss": None, "market_logloss": None, "diff": None}
        s = score_weather_probs(pairs)
        return {"n": s["n"], "model_logloss": s["model_logloss"],
                "market_logloss": s["market_logloss"],
                "diff": round(s["model_logloss"] - s["market_logloss"], 4)
                        if s["model_logloss"] is not None else None}
    all_rows = _score([(float(r["prob_model"]), float(r["price_mid"]), y) for r, y in joined])
    # latest row per ticker (rows are append-ordered by run; later wins)
    latest: dict[str, tuple] = {}
    for r, y in joined:
        latest[r["ticker"]] = (r, y)
    latest_rows = list(latest.values())
    latest_score = _score([(float(r["prob_model"]), float(r["price_mid"]), y) for r, y in latest_rows])
    daymax_pairs = []
    daymax_excluded = 0
    for r, y in latest_rows:
        p = _row_prob_variant(r, source="daymax")
        if p is None:
            daymax_excluded += 1
            continue
        daymax_pairs.append((p, float(r["price_mid"]), y))
    daymax_score = _score(daymax_pairs)
    daymax_score["excluded_no_aggregate"] = daymax_excluded
    # Breakdowns on all_rows: mean per-row (model_ll - market_ll) by group.
    def _by(keyfn):
        groups: dict[str, list[float]] = {}
        for r, y in joined:
            k = keyfn(r)
            if k is None:
                continue
            d = log_loss(clamp(float(r["prob_model"]), 0.001, 0.999), y) \
                - log_loss(clamp(float(r["price_mid"]), 0.001, 0.999), y)
            groups.setdefault(k, []).append(d)
        return {k: {"n": len(v), "mean_diff": round(sum(v) / len(v), 4)}
                for k, v in sorted(groups.items())}
    def _kind(r):
        return r.get("kind") or "?"
    def _direction(r):
        if r.get("kind") == "interval":
            return "interval"
        return "above" if r.get("threshold_above", True) else "below"
    def _lead_bucket(r):
        h = _lead_h(r)
        if h is None:
            return None
        return "<12h" if h < 12 else ("12-36h" if h <= 36 else ">36h")
    return {
        "all_rows": all_rows,
        "latest_per_market": latest_score,
        "daymax_latest": daymax_score,
        "by_kind": _by(_kind),
        "by_direction": _by(_direction),
        "by_lead": _by(_lead_bucket),
        "note": "diagnosis only — G5 scoring definition unchanged (all_rows) until a "
                "preregistration amendment; variants show where the model loses.",
    }
