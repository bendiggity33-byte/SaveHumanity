"""Statistical helpers for forecast evaluation with event clustering.

Why this module exists
----------------------
A Kalshi slate produces several signals per game (YES on one team, the
complementary leg on the other, sometimes several prop markets). Those signals
share one outcome, so treating them as independent observations inflates the
sample size and the significance of any edge. Every interval and p-value here
therefore resamples at the **event** level (cluster bootstrap), and every
result reports both the signal count and the unique-event count.

Pure functions, stdlib only, deterministic for a given ``seed``.

Conventions
-----------
* ``p`` is a probability that the YES outcome occurs; ``y`` is 0/1.
* Log loss clips ``p`` to ``[eps, 1-eps]`` so a 0/1 forecast cannot produce
  an infinite score; the clip is reported with every result.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Hashable, Iterable, Sequence

Z95 = 1.959963984540054
DEFAULT_EPS = 1e-6
DEFAULT_BOOTSTRAP = 2000
DEFAULT_SEED = 20261230


def brier(p: float, y: int) -> float:
    return (float(p) - int(y)) ** 2


def log_loss(p: float, y: int, eps: float = DEFAULT_EPS) -> float:
    q = min(max(float(p), eps), 1.0 - eps)
    return -(int(y) * math.log(q) + (1 - int(y)) * math.log(1.0 - q))


def wilson_interval(k: int, n: int, z: float = Z95) -> tuple[float | None, float | None]:
    """Wilson score interval for a binomial proportion. ``(None, None)`` if n=0."""
    if n <= 0:
        return (None, None)
    phat = k / n
    denom = 1.0 + z * z / n
    centre = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def calibration_bins(ps: Sequence[float], ys: Sequence[int], n_bins: int = 5) -> dict:
    """Equal-width calibration table plus expected calibration error (ECE).

    ECE = sum_b (n_b / N) * |mean(p in b) - observed rate in b|. Empty bins are
    listed with ``n=0`` so a reader can see coverage gaps.
    """
    buckets = [[] for _ in range(n_bins)]
    for p, y in zip(ps, ys):
        idx = min(int(float(p) * n_bins), n_bins - 1)
        buckets[max(idx, 0)].append((float(p), int(y)))
    total = sum(len(b) for b in buckets)
    out, ece = [], 0.0
    for i, b in enumerate(buckets):
        lo, hi = i / n_bins, (i + 1) / n_bins
        if not b:
            out.append({"lo": round(lo, 4), "hi": round(hi, 4), "n": 0,
                        "mean_p": None, "observed_rate": None})
            continue
        mean_p = sum(p for p, _ in b) / len(b)
        rate = sum(y for _, y in b) / len(b)
        ece += (len(b) / total) * abs(mean_p - rate)
        out.append({"lo": round(lo, 4), "hi": round(hi, 4), "n": len(b),
                    "mean_p": round(mean_p, 4), "observed_rate": round(rate, 4)})
    return {"bins": out, "ece": round(ece, 4) if total else None, "n": total}


def _cluster_sums(values: Sequence[float], clusters: Sequence[Hashable]):
    sums: dict = defaultdict(float)
    counts: dict = defaultdict(int)
    for v, c in zip(values, clusters):
        sums[c] += float(v)
        counts[c] += 1
    keys = sorted(sums.keys(), key=lambda k: str(k))  # deterministic order
    return keys, [sums[k] for k in keys], [counts[k] for k in keys]


def cluster_bootstrap_mean(values: Sequence[float], clusters: Sequence[Hashable], *,
                           n_boot: int = DEFAULT_BOOTSTRAP, seed: int = DEFAULT_SEED,
                           alpha: float = 0.05) -> dict:
    """Mean of ``values`` with an event-clustered percentile bootstrap CI.

    Clusters (events) are resampled with replacement; each resample keeps every
    observation of a drawn cluster together. Returns point estimate, CI, the
    number of observations and the number of unique clusters.
    """
    n = len(values)
    if n == 0:
        return {"mean": None, "ci_lo": None, "ci_hi": None, "n": 0, "n_events": 0}
    keys, sums, counts = _cluster_sums(values, clusters)
    m = len(keys)
    point = sum(sums) / n
    if m < 2:
        return {"mean": round(point, 6), "ci_lo": None, "ci_hi": None, "n": n, "n_events": m,
                "note": "fewer than 2 events: no interval"}
    rng = random.Random(seed)
    boots = []
    for _ in range(n_boot):
        s = c = 0
        for _ in range(m):
            j = rng.randrange(m)
            s += sums[j]
            c += counts[j]
        boots.append(s / c)
    boots.sort()
    lo = boots[int((alpha / 2) * n_boot)]
    hi = boots[min(n_boot - 1, int((1 - alpha / 2) * n_boot))]
    return {"mean": round(point, 6), "ci_lo": round(lo, 6), "ci_hi": round(hi, 6),
            "n": n, "n_events": m}


def cluster_bootstrap_paired_diff(a: Sequence[float], b: Sequence[float],
                                  clusters: Sequence[Hashable], *,
                                  n_boot: int = DEFAULT_BOOTSTRAP,
                                  seed: int = DEFAULT_SEED) -> dict:
    """Event-clustered paired comparison of two per-observation losses.

    ``a`` and ``b`` must be aligned (same observation order, identical
    outcomes). The statistic is mean(a - b): a negative value means ``a`` has
    the lower (better) loss. ``p_two_sided`` is the bootstrap sign test
    2*min(P(d<=0), P(d>=0)) (capped at 1), an approximation reported with its
    event count so readers can judge its reliability.
    """
    if len(a) != len(b) or len(a) != len(clusters):
        raise ValueError("paired inputs must have identical length")
    d = [x - y for x, y in zip(a, b)]
    res = cluster_bootstrap_mean(d, clusters, n_boot=n_boot, seed=seed)
    if res["n"] == 0 or res.get("ci_lo") is None:
        res["p_two_sided"] = None
        return res
    keys, sums, counts = _cluster_sums(d, clusters)
    m = len(keys)
    rng = random.Random(seed + 1)  # independent stream from the CI above
    le = ge = 0
    for _ in range(n_boot):
        s = c = 0
        for _ in range(m):
            j = rng.randrange(m)
            s += sums[j]
            c += counts[j]
        mean = s / c
        if mean <= 0:
            le += 1
        if mean >= 0:
            ge += 1
    p = 2 * min(le, ge) / n_boot
    res["p_two_sided"] = round(min(1.0, p), 4)
    return res


def event_count(clusters: Iterable[Hashable]) -> int:
    return len(set(clusters))


def max_drawdown(pnl_sequence: Sequence[float]) -> float:
    """Largest peak-to-trough decline of the cumulative sum (>= 0)."""
    peak = running = 0.0
    worst = 0.0
    for x in pnl_sequence:
        running += float(x)
        peak = max(peak, running)
        worst = max(worst, peak - running)
    return round(worst, 6)
