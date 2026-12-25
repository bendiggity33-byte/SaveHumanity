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
