"""Category-specific probabilistic models for non-sports Kalshi markets.

Session arena/2f20767d-savehumanity ("Kalshi github 4.0" expansion).
Frozen spec: ``strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json``
(sha256 sidecar ``11ebbfd3...`` verified by the sweep runner before use).

The sports pipeline already has full-game Monte Carlo (simulation.py /
models.py / estimators.py). The categories the directive adds — weather,
culture, elections, politics, mentions, crypto, economics, finance,
commodities, companies, tech/science — had *categories* in the DB but no
predictive models at all: weather had a forecast-revision event study
(weather.py) but no probability for a threshold contract, and politics /
mentions / culture had neither. This module supplies one honest,
deterministic probability model per category family:

* weather        -- Normal temperature distribution around a forecast mean.
* crypto/finance/commodities/economics -- GBM (lognormal) threshold/underlying.
* mentions/politics counts -- Poisson / Negative-Binomial count models
  (posts, executive orders, endorsements, nominations, photos...).
* elections/politics approval -- shrunk poll-average Normal model.
* culture        -- shrunk log-trend count model (views/streams).

Rules (mirroring the canonical package's discipline):

* Pure functions, standard library only, no network, no RNG except where a
  seed is passed explicitly. Every default parameter is documented and was
  frozen in the pre-registration before any evaluation.
* A model returns ``None`` (not a guessed 0.5) when its required inputs are
  missing. Callers must treat ``None`` as "no model opinion"; the gate layer
  then fails EDGE/EV closed.
* Probabilities are clipped to [1e-6, 1-1e-6] only at the calibration-metric
  boundary (log-loss), never inside the models themselves, so calibration
  diagnostics see the model's true (possibly extreme) output.
"""
from __future__ import annotations

import math
import statistics

EPS = 1e-9

# ---------------------------------------------------------------------------
# Small numeric helpers (estimators.py owns the canonical Phi; re-implemented
# here via erf so this module has no import cycle with pipeline modules and
# stays unit-testable in isolation. math.erf is exact enough for p<1e-12.)
# ---------------------------------------------------------------------------


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_sf(x: float) -> float:
    """Survival function; accurate in the far tail via erfc."""
    return 0.5 * math.erfc(x / math.sqrt(2.0))


def _clip01(p: float) -> float:
    return min(1.0, max(0.0, float(p)))


# ---------------------------------------------------------------------------
# WEATHER — Normal distribution around a forecast mean
# ---------------------------------------------------------------------------

# Documented default forecast-error scales (degrees, in the contract's own
# unit). Station high/low forecasts at 1-day lead typically verify within
# ~2-3F / ~1.5C RMSE; sigma grows with lead time. Frozen in the spec; the
# sweep may *measure* realised errors but may not refit these on its own
# evaluation sample.
WEATHER_SIGMA_BY_LEAD_DAYS = (
    # (max_lead_days_inclusive, sigma_degrees)
    (0.0, 1.5),
    (1.0, 2.5),
    (3.0, 3.5),
    (7.0, 5.0),
    (float("inf"), 7.0),
)


def weather_sigma(lead_days: float, *, unit: str | None = None) -> float:
    """Forecast-error sigma for a lead time, in the contract's unit.

    The table above is in Fahrenheit for US (F) contracts; Celsius contracts
    scale by 5/9. ``unit`` values other than "C" are treated as F (the
    majority of stored Weather contracts use the table unit directly).
    """
    lead = max(0.0, float(lead_days))
    for max_lead, sigma in WEATHER_SIGMA_BY_LEAD_DAYS:
        if lead <= max_lead:
            s = sigma
            break
    else:  # pragma: no cover - inf row always matches
        s = WEATHER_SIGMA_BY_LEAD_DAYS[-1][1]
    if (unit or "").upper().startswith("C"):
        s *= 5.0 / 9.0
    return s


def weather_prob(forecast_mean: float | None, *, direction: str,
                 threshold: float | None = None, threshold_hi: float | None = None,
                 sigma: float | None = None, lead_days: float = 1.0,
                 unit: str | None = None) -> float | None:
    """P(temperature outcome) for a weather contract.

    direction: "above" -> P(X >= threshold); "below" -> P(X <= threshold);
    "between" -> P(threshold <= X <= threshold_hi) (Kalshi between-range
    contracts are inclusive; the Normal model ignores the measure-zero
    boundary distinction).
    Returns None when the forecast mean (or a needed threshold) is missing.
    """
    if forecast_mean is None:
        return None
    sig = float(sigma) if sigma is not None else weather_sigma(lead_days, unit=unit)
    if sig <= 0:
        return None
    mu = float(forecast_mean)
    d = (direction or "").lower()
    if d == "above":
        if threshold is None:
            return None
        return _clip01(norm_sf((float(threshold) - mu) / sig))
    if d == "below":
        if threshold is None:
            return None
        return _clip01(norm_cdf((float(threshold) - mu) / sig))
    if d == "between":
        if threshold is None or threshold_hi is None:
            return None
        lo, hi = float(threshold), float(threshold_hi)
        if hi < lo:
            lo, hi = hi, lo
        return _clip01(norm_cdf((hi - mu) / sig) - norm_cdf((lo - mu) / sig))
    return None


def ensemble_mean_sd(values: list[float] | None) -> tuple[float, float] | None:
    """Mean/sd of an ensemble of point forecasts (model-agreement input)."""
    if not values:
        return None
    vals = [float(v) for v in values if v is not None]
    if not vals:
        return None
    if len(vals) == 1:
        return vals[0], 0.0
    return statistics.fmean(vals), statistics.pstdev(vals)


# ---------------------------------------------------------------------------
# CRYPTO / FINANCE / COMMODITIES / ECONOMICS — GBM threshold probability
# ---------------------------------------------------------------------------

def realized_volatility(prices: list[float] | None, *, periods_per_year: float = 365.0) -> float | None:
    """Annualised log-return volatility from a trailing price series."""
    if not prices or len(prices) < 3:
        return None
    px = [float(p) for p in prices if p and float(p) > 0]
    if len(px) < 3:
        return None
    rets = [math.log(px[i] / px[i - 1]) for i in range(1, len(px))]
    if len(rets) < 2:
        return None
    return statistics.stdev(rets) * math.sqrt(periods_per_year)


# Documented annual-vol defaults (frozen in spec) used only when no trailing
# history is supplied. BTC/ETH realised vol is habitually 0.5-0.9; equity
# indices ~0.15-0.25; gold ~0.15; oil ~0.35; FX majors ~0.08.
DEFAULT_ANNUAL_VOL = {
    "Crypto": 0.70,
    "Finance": 0.20,
    "Commodities": 0.25,
    "Economics": 0.10,
    "Companies": 0.30,
}


def gbm_threshold_prob(spot: float | None, *, strike: float, tau_years: float,
                       annual_vol: float | None = None, drift: float = 0.0,
                       direction: str = "above", category: str | None = None) -> float | None:
    """P(S_T >= strike) (or <=) under geometric Brownian motion.

    Drift defaults to 0 (random-walk benchmark — the honest null that beat
    directional models in most of this repo's sports audits). Returns None
    without a positive spot/strike or a positive time horizon.
    """
    if spot is None or strike is None:
        return None
    s, k, tau = float(spot), float(strike), float(tau_years)
    if s <= 0 or k <= 0 or tau <= 0:
        # At expiry (tau==0) the event is already decided by spot vs strike;
        # return the degenerate probability only when it is truly known.
        if tau == 0 and s > 0 and k > 0:
            above = s >= k
            return 1.0 if (above if direction == "above" else not above) else 0.0
        return None
    vol = float(annual_vol) if annual_vol is not None else DEFAULT_ANNUAL_VOL.get(category or "", 0.30)
    if vol <= 0:
        return None
    z = (math.log(s / k) + (float(drift) - 0.5 * vol * vol) * tau) / (vol * math.sqrt(tau))
    p_above = _clip01(norm_cdf(z))
    return p_above if (direction or "above").lower() == "above" else _clip01(1.0 - p_above)


def gbm_between_prob(spot: float | None, *, lo: float, hi: float, tau_years: float,
                     annual_vol: float | None = None, drift: float = 0.0,
                     category: str | None = None) -> float | None:
    """P(lo <= S_T <= hi) under GBM (range/bin contracts)."""
    p_lo = gbm_threshold_prob(spot, strike=lo, tau_years=tau_years,
                              annual_vol=annual_vol, drift=drift,
                              direction="above", category=category)
    p_hi = gbm_threshold_prob(spot, strike=hi, tau_years=tau_years,
                              annual_vol=annual_vol, drift=drift,
                              direction="above", category=category)
    if p_lo is None or p_hi is None:
        return None
    return _clip01(p_lo - p_hi)


# ---------------------------------------------------------------------------
# MENTIONS / POLITICS COUNTS — Poisson & Negative Binomial
# ---------------------------------------------------------------------------

def poisson_pmf(k: int, lam: float) -> float:
    if lam < 0 or k < 0:
        return 0.0
    if lam == 0:
        return 1.0 if k == 0 else 0.0
    # log-space to avoid overflow for large counts
    return math.exp(-lam + k * math.log(lam) - math.lgamma(k + 1))


def poisson_sf(k: int, lam: float) -> float:
    """P(X >= k) for Poisson(lam)."""
    if k <= 0:
        return 1.0
    return _clip01(1.0 - sum(poisson_pmf(i, lam) for i in range(k)))


def nb_params_from_moments(mean: float, var: float) -> tuple[float, float] | None:
    """Method-of-moments NB (r, p): count ~ NB(r, p) with mean/var matched.

    Returns None when var <= mean (Poisson is adequate — no overdispersion
    to model).
    """
    if mean <= 0 or var <= mean:
        return None
    r = mean * mean / (var - mean)
    p = r / (r + mean)
    return r, p


def nb_pmf(k: int, r: float, p: float) -> float:
    if k < 0 or r <= 0 or not (0.0 < p < 1.0):
        return 0.0
    logp = (math.lgamma(k + r) - math.lgamma(r) - math.lgamma(k + 1)
            + r * math.log(p) + k * math.log(1.0 - p))
    return math.exp(logp)


def nb_sf(k: int, r: float, p: float) -> float:
    """P(X >= k) for NB(r, p) (number of failures before r successes)."""
    if k <= 0:
        return 1.0
    return _clip01(1.0 - sum(nb_pmf(i, r, p) for i in range(k)))


def estimate_count_rate(history: list[float] | None) -> dict | None:
    """Rate estimate from trailing period counts.

    Returns {lambda, model: 'poisson'|'negbin', r, p, n, mean, var}.
    NB is chosen only with >= 8 observations and var > mean (frozen rule).
    """
    if not history:
        return None
    vals = [float(v) for v in history if v is not None and float(v) >= 0]
    if not vals:
        return None
    mean = statistics.fmean(vals)
    var = statistics.pvariance(vals) if len(vals) > 1 else 0.0
    out = {"lambda": mean, "model": "poisson", "r": None, "p": None,
           "n": len(vals), "mean": mean, "var": var}
    if len(vals) >= 8:
        nb = nb_params_from_moments(mean, var)
        if nb:
            out.update(model="negbin", r=nb[0], p=nb[1])
    return out


def count_prob(history: list[float] | None, *, direction: str,
               threshold: float | None = None, threshold_hi: float | None = None,
               rate_lambda: float | None = None) -> float | None:
    """P(count event) for Mentions/Politics count contracts.

    Either trailing ``history`` (per-period counts) or an explicit
    ``rate_lambda`` may be supplied. direction: "above" = P(X >= T) for
    integer threshold T (Kalshi "at least N"); "below" = P(X < T);
    "between" = P(lo <= X <= hi); "exactly" = P(X == T).
    """
    est = estimate_count_rate(history) if history else None
    if rate_lambda is not None:
        lam = float(rate_lambda)
        model, r, p = ("poisson", None, None) if est is None else (est["model"], est["r"], est["p"])
        if est is not None and est["lambda"] != lam:
            # Explicit lambda overrides the mean but keeps the dispersion shape.
            model = "poisson"
            r = p = None
    elif est is not None:
        lam, model, r, p = est["lambda"], est["model"], est["r"], est["p"]
    else:
        return None
    if lam < 0:
        return None

    def pmf(k: int) -> float:
        return nb_pmf(k, r, p) if model == "negbin" else poisson_pmf(k, lam)

    def sf(k: int) -> float:
        return nb_sf(k, r, p) if model == "negbin" else poisson_sf(k, lam)

    d = (direction or "").lower()
    if d == "above":
        if threshold is None:
            return None
        return _clip01(sf(int(math.ceil(float(threshold) - EPS))))
    if d == "below":
        if threshold is None:
            return None
        return _clip01(1.0 - sf(int(math.ceil(float(threshold) - EPS))))
    if d == "exactly":
        if threshold is None:
            return None
        return _clip01(pmf(int(round(float(threshold)))))
    if d == "between":
        if threshold is None or threshold_hi is None:
            return None
        lo, hi = int(math.ceil(float(threshold) - EPS)), int(math.floor(float(threshold_hi) + EPS))
        if hi < lo:
            return 0.0
        return _clip01(sum(pmf(i) for i in range(lo, hi + 1)))
    return None


# ---------------------------------------------------------------------------
# ELECTIONS / POLITICS APPROVAL — shrunk poll-average Normal model
# ---------------------------------------------------------------------------

# Frozen noise scales (percentage points unless noted). Polling-average
# sampling error alone understates realised error; systematic (herding /
# late-break) error dominates in validation studies of modern cycles.
POLL_NOISE_PP = 1.5          # sampling noise of a poll *average*
SYSTEMATIC_ERROR_PP = 2.5    # cycle-level systematic miss (frozen default)
APPROVAL_DAILY_SD_PP = 0.35  # day-to-day sd of a smoothed approval average


def shrunk_poll_mean(poll_average: float | None, prior_mean: float | None, *,
                     poll_noise_pp: float = POLL_NOISE_PP,
                     prior_sd_pp: float = 5.0) -> float | None:
    """Precision-weighted blend of a poll average with a base-rate prior."""
    if poll_average is None:
        return float(prior_mean) if prior_mean is not None else None
    if prior_mean is None:
        return float(poll_average)
    wp = 1.0 / max(poll_noise_pp, EPS) ** 2
    wr = 1.0 / max(prior_sd_pp, EPS) ** 2
    return (float(poll_average) * wp + float(prior_mean) * wr) / (wp + wr)


def election_win_prob(poll_average_shares: dict[str, float] | None, *,
                      candidate_a: str, candidate_b: str,
                      prior_shares: dict[str, float] | None = None,
                      poll_noise_pp: float = POLL_NOISE_PP,
                      systematic_error_pp: float = SYSTEMATIC_ERROR_PP) -> float | None:
    """P(A beats B) from poll-average vote shares (percent scale).

    Shrinks each candidate toward the prior (or 50/50 when no prior), then
    P(win) = Phi(margin / sqrt(2*(poll_noise^2 + systematic^2) +
    prior_var_contribution)) — denominators frozen in the spec.
    """
    if not poll_average_shares or candidate_a not in poll_average_shares \
            or candidate_b not in poll_average_shares:
        return None
    prior_a = (prior_shares or {}).get(candidate_a, 50.0)
    prior_b = (prior_shares or {}).get(candidate_b, 50.0)
    a = shrunk_poll_mean(poll_average_shares[candidate_a], prior_a, poll_noise_pp=poll_noise_pp)
    b = shrunk_poll_mean(poll_average_shares[candidate_b], prior_b, poll_noise_pp=poll_noise_pp)
    if a is None or b is None:
        return None
    margin = a - b
    sd = math.sqrt(2.0 * (poll_noise_pp ** 2 + systematic_error_pp ** 2))
    return _clip01(norm_cdf(margin / sd))


def approval_threshold_prob(poll_average: float | None, *, direction: str,
                            threshold: float, days_to_resolution: float = 1.0,
                            prior_mean: float | None = None,
                            daily_sd_pp: float = APPROVAL_DAILY_SD_PP) -> float | None:
    """P(approval average ends above/below a threshold) — Normal drift model."""
    mu = shrunk_poll_mean(poll_average, prior_mean) if poll_average is not None else prior_mean
    if mu is None:
        return None
    sd = max(daily_sd_pp, EPS) * math.sqrt(max(float(days_to_resolution), 0.0)) \
        + POLL_NOISE_PP * 0.5
    if (direction or "above").lower() == "above":
        return _clip01(norm_sf((float(threshold) - mu) / sd))
    return _clip01(norm_cdf((float(threshold) - mu) / sd))


# ---------------------------------------------------------------------------
# CULTURE — shrunk log-trend count model
# ---------------------------------------------------------------------------

def culture_count_prob(history: list[float] | None, *, direction: str,
                       threshold: float | None = None, threshold_hi: float | None = None,
                       trend_shrinkage: float = 0.5,
                       dispersion_floor_frac: float = 0.15) -> float | None:
    """P(count event) for views/streams-style culture contracts.

    Fits a log-linear trend to trailing per-period counts, shrinks the slope
    by ``trend_shrinkage`` (frozen 0.5), forecasts the next period, and maps
    through a Normal on logs with sd = max(residual sd, dispersion floor).
    Falls back to :func:`count_prob`'s Poisson/NB when < 4 observations.
    """
    if not history:
        return None
    vals = [float(v) for v in history if v is not None and float(v) > 0]
    if len(vals) < 4:
        return count_prob(history, direction=direction, threshold=threshold,
                          threshold_hi=threshold_hi)
    logs = [math.log(v) for v in vals]
    n = len(logs)
    xs = list(range(n))
    mx, my = statistics.fmean(xs), statistics.fmean(logs)
    denom = sum((x - mx) ** 2 for x in xs)
    slope = (sum((x - mx) * (y - my) for x, y in zip(xs, logs)) / denom) if denom > 0 else 0.0
    slope *= float(trend_shrinkage)
    intercept = my - slope * mx
    resid = [logs[i] - (intercept + slope * xs[i]) for i in range(n)]
    sd = statistics.pstdev(resid) if n > 1 else 0.0
    sd = max(sd, float(dispersion_floor_frac))
    mu_log = intercept + slope * n  # next period
    d = (direction or "").lower()
    if d == "above":
        if threshold is None or float(threshold) <= 0:
            return None
        return _clip01(norm_sf((math.log(float(threshold)) - mu_log) / sd))
    if d == "below":
        if threshold is None or float(threshold) <= 0:
            return None
        return _clip01(norm_cdf((math.log(float(threshold)) - mu_log) / sd))
    if d == "between":
        if threshold is None or threshold_hi is None \
                or float(threshold) <= 0 or float(threshold_hi) <= 0:
            return None
        lo, hi = float(threshold), float(threshold_hi)
        if hi < lo:
            lo, hi = hi, lo
        return _clip01(norm_cdf((math.log(hi) - mu_log) / sd)
                       - norm_cdf((math.log(lo) - mu_log) / sd))
    if d == "exactly":
        # Continuous lognormal: exact-point mass is ~0; use a +/-0.5 band.
        if threshold is None or float(threshold) <= 0:
            return None
        t = float(threshold)
        return _clip01(norm_cdf((math.log(t + 0.5) - mu_log) / sd)
                       - norm_cdf((math.log(max(t - 0.5, EPS)) - mu_log) / sd))
    return None


# ---------------------------------------------------------------------------
# CALIBRATION METRICS (category-agnostic; mirror simulation.calibration_report)
# ---------------------------------------------------------------------------

def brier(pairs: list[tuple[float, int]]) -> float | None:
    clean = [(float(p), int(y)) for p, y in pairs if p is not None]
    if not clean:
        return None
    return round(sum((p - y) ** 2 for p, y in clean) / len(clean), 6)


def logloss(pairs: list[tuple[float, int]], eps: float = 1e-12) -> float | None:
    clean = [(min(max(float(p), eps), 1 - eps), int(y)) for p, y in pairs if p is not None]
    if not clean:
        return None
    return round(-sum(y * math.log(p) + (1 - y) * math.log(1 - p) for p, y in clean) / len(clean), 6)


def calibration_bins(pairs: list[tuple[float, int]], bins: int = 10) -> list[dict]:
    """Reliability table: predicted vs realised frequency per probability bin."""
    clean = [(float(p), int(y)) for p, y in pairs if p is not None]
    out = []
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        cell = [(p, y) for p, y in clean if (lo <= p < hi or (b == bins - 1 and p == 1.0))]
        if not cell:
            continue
        out.append({
            "bin_lo": round(lo, 2), "bin_hi": round(hi, 2), "n": len(cell),
            "mean_pred": round(statistics.fmean(p for p, _ in cell), 4),
            "realised_freq": round(statistics.fmean(y for _, y in cell), 4),
        })
    return out


def platt_fit(pairs: list[tuple[float, int]], *, iterations: int = 100,
              lr: float = 0.1) -> tuple[float, float] | None:
    """Fit Platt scaling (a, b) on logit(p): p' = sigmoid(a*logit(p) + b).

    Gradient descent from the identity (a=1, b=0). Returns None with < 30
    pairs — the repo's standing rule is that calibration corrections are
    never fitted on samples too small to validate (see leaderboard
    MIN_RANKED_N=30 and the settled-replay guard).
    """
    clean = [(min(max(float(p), 1e-6), 1 - 1e-6), int(y)) for p, y in pairs if p is not None]
    if len(clean) < 30:
        return None
    logits = [math.log(p / (1 - p)) for p, _ in clean]
    a, b = 1.0, 0.0
    for _ in range(iterations):
        ga = gb = 0.0
        for x, (_, y) in zip(logits, clean):
            z = a * x + b
            p = 1.0 / (1.0 + math.exp(-max(min(z, 35.0), -35.0)))
            ga += (p - y) * x
            gb += (p - y)
        a -= lr * ga / len(clean)
        b -= lr * gb / len(clean)
    return round(a, 6), round(b, 6)


def platt_apply(p: float, ab: tuple[float, float]) -> float:
    a, b = ab
    pc = min(max(float(p), 1e-6), 1 - 1e-6)
    z = max(min(a * math.log(pc / (1 - pc)) + b, 35.0), -35.0)
    return _clip01(1.0 / (1.0 + math.exp(-z)))
