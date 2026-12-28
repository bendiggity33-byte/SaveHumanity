"""Deflated Sharpe ratio — the multiple-testing correction (S-40-03).

Why this exists
---------------
The leaderboard already reports a Bonferroni-adjusted p-value, but that only
corrects a *mean* test one strategy at a time. It does not answer the question
this project's history makes unavoidable: **the best of hundreds of tried
configurations will look good even if every one of them is coin-flipping.**
Sessions 1.0–3.0 each crowned a champion that later turned out to be an
artefact (mirror pair, mid-price fills, cent-rounded fees). The deflated
Sharpe ratio (Bailey & López de Prado, *Journal of Portfolio Management*
2014) prices that selection effect directly.

Formulas (Bailey & López de Prado 2014; variance expansion after Mertens 2002)
------------------------------------------------------------------------------
Probabilistic Sharpe ratio against a benchmark ``SR*``::

    PSR(SR*) = Φ( (SR − SR*)·√(n−1) / √( 1 − γ3·SR + (γ4−1)/4·SR² ) )

with ``γ3`` the skewness and ``γ4`` the *raw* kurtosis (normal = 3) of the
return series, ``n`` the number of observations and ``Φ`` the normal CDF.
For normally distributed returns this reduces to the familiar
``√(1 + SR²/2)`` denominator — the test suite pins that identity.

Expected maximum Sharpe under the null (no skill, N independent trials)::

    SR0 = √V · [ (1−γ)·Φ⁻¹(1 − 1/N) + γ·Φ⁻¹(1 − 1/(N·e)) ]

with ``γ ≈ 0.5772`` (Euler–Mascheroni), ``V`` the cross-sectional variance of
the trial Sharpes and ``N`` the number of configurations searched. The
**deflated Sharpe ratio** is ``DSR = PSR(SR0)``: the probability that the
strategy's true Sharpe exceeds the best-of-N-by-chance benchmark.

Deliberate choices for this dataset
----------------------------------
* **Event-level series, not trade-level.** Trades inside one event (or, for
  settlement strategies, decision points inside one market) are not
  independent (D-40-06: 721 settlement decisions = 35 events). PnL is summed
  per ``event_id`` — per ``ticker`` for settlement strategies — and the
  moments are computed on that series. This shrinks ``n`` to something closer
  to the independent count and widens every interval appropriately.
* **No annualisation.** Trades arrive irregularly; the Sharpe here is per
  event-observation, as in `metrics.Summary.sharpe_per_trade`.
* **N is the nominal search count** handed in by the caller (the CLI passes
  the same ``n_tests`` used for the Bonferroni correction: every ladder level
  of every roster strategy plus every sweep configuration). Correlated
  configurations (mirror twins, adjacent gate counts) are counted as if
  independent, which *over*-deflates — the conservative direction, stated
  rather than hidden.
* ``V`` is the sample variance of the roster's own Sharpes — the standard
  Bailey–López de Prado estimator when the full trial history is the roster
  at hand — estimated only from trials with at least ``MIN_OBS_FOR_VARIANCE``
  event observations. A Sharpe computed from 2 observations is not a trial
  result; letting it into ``V`` would let the noisiest estimate in the roster
  set the benchmark for everyone else. (With heterogeneous trial lengths
  ``V`` also absorbs *real* dispersion between strategies — cost structures
  differ — which makes SR0 conservative; §4e of the report therefore also
  quotes a null-theory sensitivity variant.)

A strategy "survives" when ``DSR >= 0.95``. Survival is necessary, not
sufficient: it says the result is unlikely to be pure selection luck, not
that the cost model is right (see the maker stress test, §4d).
"""
from __future__ import annotations

import math
from collections import defaultdict
from statistics import NormalDist

_NORM = NormalDist()
EULER_GAMMA = 0.5772156649015329
DSR_SURVIVAL_THRESHOLD = 0.95
#: Minimum event observations for a trial's Sharpe to enter the cross-trial
#: variance behind SR0. Mirrors leaderboard.MIN_RANK_TRADES=30: below this a
#: Sharpe estimate is mostly sampling noise and would corrupt the benchmark.
MIN_OBS_FOR_VARIANCE = 30


def norm_cdf(z: float) -> float:
    return _NORM.cdf(z)


def norm_ppf(p: float) -> float:
    return _NORM.inv_cdf(p)


def moments(values: list[float]) -> dict:
    """Mean, sample sd (ddof=1), Sharpe, skew and kurtosis of a PnL series.

    Skew/kurtosis use population central moments (Fisher–Pearson
    standardised, no small-sample bias correction) — the convention in the
    Bailey–López de Prado formulas. Kurtosis is reported both raw
    (normal = 3, what the formula consumes) and excess (normal = 0, what
    humans quote).
    """
    n = len(values)
    if n == 0:
        return {"n": 0, "mean": 0.0, "sd": 0.0, "sharpe": 0.0,
                "skew": 0.0, "kurtosis": 3.0, "kurtosis_excess": 0.0}
    mu = sum(values) / n
    m2 = sum((v - mu) ** 2 for v in values) / n
    if m2 <= 0 or n < 2:
        return {"n": n, "mean": round(mu, 6), "sd": 0.0, "sharpe": 0.0,
                "skew": 0.0, "kurtosis": 3.0, "kurtosis_excess": 0.0}
    m3 = sum((v - mu) ** 3 for v in values) / n
    m4 = sum((v - mu) ** 4 for v in values) / n
    sd = math.sqrt(m2 * n / (n - 1))  # sample sd, matching metrics._stdev
    kurt_raw = m4 / (m2 ** 2)
    return {
        "n": n,
        "mean": round(mu, 6),
        "sd": round(sd, 6),
        "sharpe": round(mu / sd, 6) if sd > 0 else 0.0,
        "skew": round(m3 / (m2 ** 1.5), 6),
        "kurtosis": round(kurt_raw, 6),
        "kurtosis_excess": round(kurt_raw - 3.0, 6),
    }


def probabilistic_sharpe(sharpe: float, benchmark: float, n: int,
                         skew: float, kurtosis_excess: float) -> float:
    """PSR(SR*) — probability the true Sharpe exceeds ``benchmark``."""
    if n < 2:
        return 0.5 if sharpe == benchmark else (1.0 if sharpe > benchmark else 0.0)
    raw_kurt = kurtosis_excess + 3.0
    var_term = 1.0 - skew * sharpe + (raw_kurt - 1.0) / 4.0 * sharpe ** 2
    # Mertens' expansion is a variance and must be positive; extreme skew
    # estimates can drive it non-positive on tiny samples. Floor it rather
    # than return NaN — the floor only binds where the estimate is garbage.
    var_term = max(var_term, 1e-12)
    z = (sharpe - benchmark) * math.sqrt(n - 1) / math.sqrt(var_term)
    return norm_cdf(z)


def expected_max_sharpe(n_trials: int, var_sharpes: float) -> float:
    """E[max Sharpe] under the null for ``n_trials`` independent trials."""
    if n_trials <= 1 or var_sharpes <= 0:
        return 0.0
    z1 = norm_ppf(1.0 - 1.0 / n_trials)
    z2 = norm_ppf(1.0 - 1.0 / (n_trials * math.e))
    return math.sqrt(var_sharpes) * ((1.0 - EULER_GAMMA) * z1 + EULER_GAMMA * z2)


def event_level_pnls(trials, *, group_by_ticker: bool = False) -> list[float]:
    """Sum per-contract PnL into one observation per independent unit.

    Accepts `Trial` objects or `as_row()` dicts. Grouping by ticker is the
    settlement-family choice: several decision points of the same market are
    one market, however many lead times were sampled (D-40-06).
    """
    grouped: dict[str, float] = defaultdict(float)
    for t in trials:
        if isinstance(t, dict):
            key = t["ticker"] if group_by_ticker else t["event_id"]
            grouped[key] += float(t["pnl"])
        else:
            key = t.ticker if group_by_ticker else t.event_id
            grouped[key] += float(t.pnl)
    return list(grouped.values())


def deflated_for_series(values: list[float], *, n_trials: int,
                        expected_max: float) -> dict:
    """Full PSR/DSR record for one strategy's event-level PnL series."""
    m = moments(values)
    psr = probabilistic_sharpe(m["sharpe"], 0.0, m["n"], m["skew"], m["kurtosis_excess"])
    dsr = probabilistic_sharpe(m["sharpe"], expected_max, m["n"], m["skew"], m["kurtosis_excess"])
    return {
        "basis": "event_level",
        "n_obs": m["n"],
        "mean_per_event_usd": m["mean"],
        "sd_per_event_usd": m["sd"],
        "sharpe_per_event": m["sharpe"],
        "skew": m["skew"],
        "kurtosis_excess": m["kurtosis_excess"],
        "psr_vs_zero": round(psr, 6),
        "expected_max_sharpe": round(expected_max, 6),
        "n_trials": int(n_trials),
        "dsr": round(dsr, 6),
        "survives_deflation": bool(dsr >= DSR_SURVIVAL_THRESHOLD),
    }


def null_theory_benchmark(deflated_records: list[dict], *, n_trials: int) -> tuple[float, float]:
    """Sensitivity variant: SR0 if every trial were null.

    Under H0 each trial's Sharpe estimate has variance ≈ ``1/(n−1)`` (the
    Mertens kurtosis term multiplies SR² and vanishes at SR=0), so the
    cross-trial variance is estimated from trial *lengths* rather than trial
    *results*: ``V = mean(1/(n_i−1))`` over trials with enough observations.
    This ignores the real dispersion between strategies that the primary
    estimator absorbs into ``V``, so it is the anti-conservative bound —
    quoted in the report precisely so the reader can see how much of the
    deflation verdict is estimator choice. Returns ``(sr0, variance)``.
    """
    ns = [int(r["n_obs"]) for r in deflated_records
          if int(r.get("n_obs", 0)) >= MIN_OBS_FOR_VARIANCE]
    if not ns:
        return 0.0, 0.0
    var = sum(1.0 / (n - 1) for n in ns) / len(ns)
    return expected_max_sharpe(int(n_trials), var), var


def attach_deflated_sharpe(results: list[dict], *, n_trials: int) -> dict:
    """Attach a ``deflated`` record to every result carrying event moments.

    ``results`` are `run_strategy` dicts whose ``event_return_moments`` were
    computed from the event-level series. Idempotent: re-attaching (the CLI
    re-runs this with the full search count after sweeping) overwrites with
    the new ``n_trials`` — the moments themselves never change.
    """
    pool_all = [float((r.get("event_return_moments") or {})["sharpe"])
                for r in results
                if ((r.get("event_return_moments") or {}).get("n", 0) >= 2)]
    pool = [float((r.get("event_return_moments") or {})["sharpe"])
            for r in results
            if ((r.get("event_return_moments") or {}).get("n", 0) >= MIN_OBS_FOR_VARIANCE)]
    variance_basis = f"n_obs>={MIN_OBS_FOR_VARIANCE}"
    if len(pool) < 2:  # tiny synthetic rosters in tests: fall back to all series
        pool, variance_basis = pool_all, "n_obs>=2 (fallback)"
    if len(pool) >= 2:
        mu = sum(pool) / len(pool)
        var = sum((s - mu) ** 2 for s in pool) / (len(pool) - 1)
    else:
        var = 0.0
    sr0 = expected_max_sharpe(int(n_trials), var)
    summary = {
        "n_trials": int(n_trials),
        "n_strategies_with_series": len(pool_all),
        "n_sharpes_in_variance": len(pool),
        "variance_basis": variance_basis,
        "variance_of_sharpes": round(var, 8),
        "expected_max_sharpe": round(sr0, 6),
        "survival_threshold": DSR_SURVIVAL_THRESHOLD,
    }
    for r in results:
        m = r.get("event_return_moments")
        if not m:
            continue
        psr = probabilistic_sharpe(float(m["sharpe"]), 0.0, int(m["n"]),
                                   float(m["skew"]), float(m["kurtosis_excess"]))
        dsr = probabilistic_sharpe(float(m["sharpe"]), sr0, int(m["n"]),
                                   float(m["skew"]), float(m["kurtosis_excess"]))
        r["deflated"] = {
            "basis": "event_level",
            "n_obs": int(m["n"]),
            "sharpe_per_event": round(float(m["sharpe"]), 6),
            "skew": round(float(m["skew"]), 6),
            "kurtosis_excess": round(float(m["kurtosis_excess"]), 6),
            "psr_vs_zero": round(psr, 6),
            "expected_max_sharpe": round(sr0, 6),
            "n_trials": int(n_trials),
            "dsr": round(dsr, 6),
            "survives_deflation": bool(dsr >= DSR_SURVIVAL_THRESHOLD),
        }
    return summary
