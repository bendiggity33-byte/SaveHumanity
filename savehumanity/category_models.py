"""Category-specific probability estimators (session sh_dc830b0c, 2026-12-29).

The sports estimators (``estimators.py`` / ``market_slate.py``) price games.
The standing directive additionally requires tested models for weather,
culture, elections/politics, mentions, crypto, economics, finance,
commodities, companies and tech/science. This module supplies one honest
estimator pair per category family. Design rules (mirrors the sports path):

* **Never fabricate.** Missing inputs return ``None`` components; the caller
  records NA/FAIL gates and a REJECT/projection, never a guessed probability.
* **Two estimators, disagreement is the confidence signal.** Every family
  returns ``p_a`` and ``p_b`` built from *different* inputs or spreads, plus
  their disagreement. The blend is the plain mean, clipped to [0.02, 0.98].
* **Analytic probabilities, simulated stderr.** Probabilities are closed-form
  (normal CDF / beta posterior mean). ``mc_stderr`` is the Bernoulli Monte
  Carlo stderr of the blend at the frozen simulation count, computed by
  actually drawing samples (seeded) — it measures simulation noise only and
  never changes the analytic probability.
* **Provenance is carried, not asserted.** Each estimate reports the source
  rows it used (forecast revision id/source, tick count/window, resolution
  counts) so gates and reports can audit it.

Families
--------
weather    A: tight forecast-distribution sigma (ensemble-like).
           B: wide sigma (climatology-inflated). Same latest forecast value,
           different dispersion assumptions — the forecast analogue of the
           sports estimators' disagreement.
price_dyn  For crypto/finance/commodities/economics/companies threshold
           markets whose underlying level is not stored: models of the YES
           price process itself from ``price_ticks``.
           A: drift-momentum extrapolation to close (random walk with
           estimated drift/vol, reflected into [0,1]).
           B: mean-reversion to the observed window mean.
           Both are deliberately weak baselines; the walk-forward backtest in
           ``category_research`` measures them against persistence.
poll       Elections/politics approval/threshold markets: A uses a tight
           poll sd, B a wide sd (house-effects / undecided inflation).
base_rate  Culture/mentions (and any series with settlement history):
           A = series-level Laplace-smoothed YES rate from verified
           ``market_resolutions``; B = category-level rate. Requires
           ``min_n`` settlements for A, else A is None.

Strategy mapping (frozen in ``strategies_prereg/SH-CAT-*.json``):
weather -> SH-CAT-004-weather-forecast-v1, price_dyn -> SH-CAT-005/006/007
by category, poll -> SH-CAT-008-politics-poll-v1,
base_rate -> SH-CAT-009-culture-mention-base-rate-v1.
"""
from __future__ import annotations

import math
import random
import statistics

from .config import Config
from .estimators import norm_cdf
from .staking import ev_per_contract

CLIP_LO, CLIP_HI = 0.02, 0.98

# Category -> (family, strategy_id). Sport categories are intentionally
# absent: they are priced by market_slate/simulation, not here.
CATEGORY_STRATEGIES: dict[str, tuple[str, str]] = {
    "Weather": ("weather", "SH-CAT-004-weather-forecast-v1"),
    "Crypto": ("price_dyn", "SH-CAT-005-crypto-price-dynamics-v1"),
    "Perps/Futures": ("price_dyn", "SH-CAT-005-crypto-price-dynamics-v1"),
    "Finance": ("price_dyn", "SH-CAT-006-finance-threshold-dynamics-v1"),
    "Commodities": ("price_dyn", "SH-CAT-006-finance-threshold-dynamics-v1"),
    "Economics": ("price_dyn", "SH-CAT-007-economics-threshold-dynamics-v1"),
    "Companies": ("price_dyn", "SH-CAT-006-finance-threshold-dynamics-v1"),
    "Tech/Science": ("price_dyn", "SH-CAT-006-finance-threshold-dynamics-v1"),
    "Politics": ("poll", "SH-CAT-008-politics-poll-v1"),
    "Elections/Politics": ("poll", "SH-CAT-008-politics-poll-v1"),
    "Culture": ("base_rate", "SH-CAT-009-culture-mention-base-rate-v1"),
    "Mentions": ("base_rate", "SH-CAT-009-culture-mention-base-rate-v1"),
}


def clip(p: float | None) -> float | None:
    if p is None:
        return None
    return min(CLIP_HI, max(CLIP_LO, float(p)))


def blend(p_a: float | None, p_b: float | None) -> float | None:
    """Mean of available estimators (clipped); None when neither exists."""
    vals = [clip(v) for v in (p_a, p_b) if v is not None]
    if not vals:
        return None
    return clip(sum(vals) / len(vals))


def disagreement(p_a: float | None, p_b: float | None) -> float | None:
    if p_a is None or p_b is None:
        return None
    return abs(float(p_a) - float(p_b))


def mc_stderr(p: float | None, n_sims: int, seed: int = 20261229) -> float | None:
    """Bernoulli MC stderr around an analytic probability (seeded draws)."""
    if p is None or n_sims <= 0:
        return None
    rng = random.Random(seed)
    hits = sum(1 for _ in range(n_sims) if rng.random() < p)
    phat = hits / n_sims
    return math.sqrt(max(phat * (1.0 - phat), 0.0) / n_sims)


def _finish(family: str, p_a, p_b, evidence: dict, cfg: Config | None = None,
            seed: int = 20261229) -> dict:
    cfg = cfg or Config()
    p_final = blend(p_a, p_b)
    return {
        "family": family,
        "p_a": clip(p_a), "p_b": clip(p_b), "p_final": p_final,
        "disagreement": disagreement(p_a, p_b),
        "mc_stderr": mc_stderr(p_final, cfg.n_simulations, seed),
        "n_sims": cfg.n_simulations,
        "evidence": evidence,
    }


# ---------------------------------------------------------------------------
# Weather: forecast-distribution threshold probabilities
# ---------------------------------------------------------------------------
def weather_sigmas(lead_days: float, unit: str | None) -> tuple[float, float]:
    """(tight, wide) forecast sigmas in the title's unit.

    Tight assumes a good short-range ensemble; wide inflates for
    climatology/model error. Both grow with lead time. Fahrenheit titles
    carry ~9/5 the celsius dispersion; values are VERIFY constants (the
    revision event study in weather.py measures realised revision sizes).
    """
    lead = max(0.0, float(lead_days or 0.0))
    scale = 1.8 if (unit or "C").upper().startswith("F") else 1.0
    tight = (1.2 + 0.8 * lead) * scale
    wide = (2.6 + 1.6 * lead) * scale
    return tight, wide


def _threshold_prob(forecast: float, threshold: float, sigma: float,
                    direction: str | None, threshold_hi: float | None = None) -> float:
    if direction == "between" and threshold_hi is not None:
        return norm_cdf((threshold_hi - forecast) / sigma) - norm_cdf((threshold - forecast) / sigma)
    p_above = norm_cdf((forecast - threshold) / sigma)
    return p_above if direction != "below" else 1.0 - p_above


def weather_estimate(forecast_value: float | None, *, threshold: float | None,
                     threshold_hi: float | None = None, direction: str | None = "above",
                     lead_days: float = 0.0, unit: str | None = None,
                     forecast_source: str = "", forecast_ts: float | None = None,
                     cfg: Config | None = None) -> dict:
    """P(threshold crossed) under tight/wide forecast distributions."""
    ev = {"forecast_value": forecast_value, "threshold": threshold,
          "direction": direction, "lead_days": lead_days,
          "forecast_source": forecast_source, "forecast_ts": forecast_ts}
    if forecast_value is None or threshold is None:
        ev["missing"] = "forecast or threshold unavailable"
        return _finish("weather", None, None, ev, cfg)
    tight, wide = weather_sigmas(lead_days, unit)
    ev["sigma_tight"], ev["sigma_wide"] = round(tight, 3), round(wide, 3)
    p_a = _threshold_prob(float(forecast_value), float(threshold), tight, direction, threshold_hi)
    p_b = _threshold_prob(float(forecast_value), float(threshold), wide, direction, threshold_hi)
    return _finish("weather", p_a, p_b, ev, cfg)


# ---------------------------------------------------------------------------
# Price dynamics: YES-price process models from stored ticks
# ---------------------------------------------------------------------------
def _clean_prices(prices: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """(ts, price) sorted, finite, strictly inside (0,1), deduped by ts."""
    out = []
    last_ts = None
    for ts, px in sorted(prices):
        if px is None or not math.isfinite(float(px)):
            continue
        px = float(px)
        if not (0.0 < px < 1.0) or ts == last_ts:
            continue
        out.append((float(ts), px))
        last_ts = ts
    return out


def price_dynamics_estimate(prices: list[tuple[float, float]], *,
                            close_ts: float | None, now_ts: float,
                            min_ticks: int = 20, cfg: Config | None = None,
                            seed: int = 20261229) -> dict:
    """Monte-Carlo the YES price to close under drift vs mean-reversion.

    A (drift): Gaussian random walk in *logit* space with per-second
    drift/vol estimated from observed increments. Drift is soft-shrunk by
    its standard error and total displacement capped (logit units): the
    v1 raw-price drift saturated paths at 0/1 and scored MAE 0.355
    walk-forward vs 0.035 persistence (session sh_dc830b0c) — this fix is
    the measured response, re-judged by the same backtest.
    B (mean-reversion): logit paths pulled toward the window logit-mean.
    For binary contracts the terminal price is 1/0 at settlement, so the
    tradable model output is E[terminal YES price] under each process:
    p_a / p_b are those means. Both are price-process extrapolations,
    labelled weak baselines and judged walk-forward against persistence.
    """
    ev = {"n_ticks_used": 0}
    clean = _clean_prices(prices)
    ev["n_ticks_used"] = len(clean)
    if len(clean) < min_ticks:
        ev["missing"] = f"only {len(clean)} usable ticks (<{min_ticks})"
        return _finish("price_dyn", None, None, ev, cfg)
    if close_ts is None or float(close_ts) <= now_ts:
        ev["missing"] = "close_time missing or past"
        return _finish("price_dyn", None, None, ev, cfg)
    ts_list = [t for t, _ in clean]
    px_list = [p for _, p in clean]
    increments = [px_list[i] - px_list[i - 1] for i in range(1, len(px_list))]
    dts = [ts_list[i] - ts_list[i - 1] for i in range(1, len(ts_list))]
    total_dt = sum(d for d in dts if d > 0)
    if total_dt <= 0 or not increments:
        ev["missing"] = "degenerate tick timestamps"
        return _finish("price_dyn", None, None, ev, cfg)
    def logit(p: float) -> float:
        p = min(0.999, max(0.001, p))
        return math.log(p / (1.0 - p))

    def sigmoid(x: float) -> float:
        return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, x))))

    xs = [logit(p) for p in px_list]
    x_increments = [xs[i] - xs[i - 1] for i in range(1, len(xs))]
    drift = sum(x_increments) / total_dt  # logit units per second
    scaled = [inc / math.sqrt(dt) for inc, dt in zip(x_increments, dts) if dt > 0]
    vol = statistics.pstdev(scaled) if len(scaled) > 1 else 0.0
    tau = float(close_ts) - now_ts
    # Soft-shrink drift by its SE (SE of mean increment rate) and cap total
    # expected displacement at 1.5 logit units over the remaining horizon.
    se_drift = vol / math.sqrt(total_dt) if total_dt > 0 else abs(drift)
    shrink = max(0.0, 1.0 - se_drift / abs(drift)) if drift else 0.0
    drift_shrunk = drift * shrink
    cap = 1.5
    if abs(drift_shrunk) * tau > cap:
        drift_shrunk = math.copysign(cap / tau, drift_shrunk)
    mean_x = statistics.fmean(xs)
    current = px_list[-1]
    steps = 100
    dt_step = tau / steps
    rng = random.Random(seed)
    term_a, term_b = [], []
    kappa = 0.02  # mean-reversion strength per step in logit space (VERIFY via backtest)
    for _ in range(2000):
        xa = xb = xs[-1]
        for _s in range(steps):
            xa += drift_shrunk * dt_step + vol * math.sqrt(dt_step) * rng.gauss(0, 1)
            xb += kappa * (mean_x - xb) + vol * math.sqrt(dt_step) * rng.gauss(0, 1)
        term_a.append(sigmoid(xa))
        term_b.append(sigmoid(xb))
    p_a = sum(term_a) / len(term_a)
    p_b = sum(term_b) / len(term_b)
    ev.update({"drift_logit_per_s": drift, "drift_shrunk_per_s": drift_shrunk,
               "drift_shrink_factor": shrink, "vol_logit_per_sqrt_s": vol,
               "mean_price": statistics.fmean(px_list),
               "current_price": current, "tau_s": tau,
               "window_s": ts_list[-1] - ts_list[0]})
    return _finish("price_dyn", p_a, p_b, ev, cfg)


# ---------------------------------------------------------------------------
# Polls: elections / politics approval & threshold markets
# ---------------------------------------------------------------------------
def poll_estimate(poll_value: float | None, *, threshold: float | None,
                  direction: str | None = "below", days_to_close: float = 0.0,
                  poll_sd: float = 2.5, cfg: Config | None = None) -> dict:
    """P(poll average crosses threshold) under tight/wide poll sds.

    A: stated poll_sd (sampling). B: sd inflated by house/turnout effects,
    growing with days to close. ``direction`` semantics mirror titles
    ("below 37.4", "above X", "at least X" -> above).
    """
    ev = {"poll_value": poll_value, "threshold": threshold,
          "direction": direction, "days_to_close": days_to_close, "poll_sd": poll_sd}
    if poll_value is None or threshold is None:
        ev["missing"] = "no poll value or threshold supplied"
        return _finish("poll", None, None, ev, cfg)
    days = max(0.0, float(days_to_close or 0.0))
    sd_a = max(0.3, float(poll_sd))
    sd_b = sd_a * (1.5 + 0.15 * days)
    ev["sd_a"], ev["sd_b"] = round(sd_a, 3), round(sd_b, 3)

    def prob(sd: float) -> float:
        z = (float(poll_value) - float(threshold)) / sd
        p_above = norm_cdf(z)
        return 1.0 - p_above if direction == "below" else p_above

    return _finish("poll", prob(sd_a), prob(sd_b), ev, cfg)


# ---------------------------------------------------------------------------
# Base rates: culture / mentions from verified settlement history
# ---------------------------------------------------------------------------
def _laplace(yes: int, n: int) -> float:
    return (yes + 1.0) / (n + 2.0)


def base_rate_estimate(series_yes: int, series_n: int, category_yes: int,
                       category_n: int, *, min_series_n: int = 20,
                       cfg: Config | None = None) -> dict:
    """A = series YES rate (needs >= min_series_n settlements), B = category rate."""
    ev = {"series_yes": series_yes, "series_n": series_n,
          "category_yes": category_yes, "category_n": category_n,
          "min_series_n": min_series_n}
    p_a = _laplace(series_yes, series_n) if series_n >= min_series_n else None
    p_b = _laplace(category_yes, category_n) if category_n > 0 else None
    if p_a is None:
        ev["missing_a"] = f"series settlements {series_n} < {min_series_n}"
    return _finish("base_rate", p_a, p_b, ev, cfg)


def estimate_ev(p_final: float | None, price_usd: float | None,
                cfg: Config | None = None) -> float | None:
    cfg = cfg or Config()
    if p_final is None or price_usd is None:
        return None
    return ev_per_contract(float(p_final), float(price_usd), cfg.fee_rate)
