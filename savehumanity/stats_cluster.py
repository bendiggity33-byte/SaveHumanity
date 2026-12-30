"""Event-clustered statistical inference (2026-12-30, arena/5a241b77).

Repeated signals on the SAME event are not independent observations: on
the canonical DB 63 resolved signals collapse to 16 unique events, so any
per-signal t-test/BH correction overstates the effective sample roughly
4x and manufactures significance. This module provides the correct unit
of analysis:

* :func:`cluster_bootstrap_ci` — resample EVENTS (clusters) with
  replacement, keeping every signal of a drawn event together; returns a
  percentile CI for the mean (or a ratio statistic via ``statistic=``).
* :func:`summarize_clustered` — n signals, n unique events, naive SE vs
  cluster-robust SE, design effect and effective sample size, so reports
  can show exactly how much apparent precision clustering removes.
* Win-rate intervals remain in ``signal_roi.wilson`` (per-signal unit);
  for clustered samples prefer the bootstrap CI above at the event unit.

Everything is pure/stdlib and deterministic given ``seed``. No synthetic
data is ever substituted for real observations: empty/clusterless inputs
return nulls, mirroring simulation.calibration_report's honesty rule.
"""
from __future__ import annotations

import math
import random
import statistics
from collections import defaultdict


def cluster_key(row: dict) -> str:
    """The independent unit for a signal/trade row: an explicit ``cluster``
    field wins (probability_audit rows carry one), then event ticker, then
    the linked game, then the ticker. Signals sharing a key share an
    outcome driver and must be resampled together."""
    return (row.get("cluster") or row.get("event_ticker") or row.get("game_id")
            or row.get("ticker") or "UNKNOWN")


def _group(rows: list[dict], key_fn) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[str(key_fn(r))].append(r)
    return dict(groups)


def cluster_bootstrap_ci(rows: list[dict], value_fn, *, n_boot: int = 2000,
                         seed: int = 20261230, alpha: float = 0.05,
                         statistic=None, key_fn=cluster_key) -> dict:
    """Percentile bootstrap CI resampling clusters (events) with replacement.

    ``value_fn(row) -> float`` extracts the per-row value; the default
    statistic is the mean over rows. Pass ``statistic(rows) -> float`` for
    ratio estimators (e.g. ROI = sum pnl / sum stake) — it receives the
    resampled ROW LIST (with cluster multiplicities), so ratio-of-sums is
    computed correctly under resampling.
    """
    rows = [r for r in rows if value_fn(r) is not None]
    groups = _group(rows, key_fn)
    keys = sorted(groups)
    if not rows or not keys:
        return {"n": 0, "n_clusters": 0, "estimate": None, "ci_low": None,
                "ci_high": None, "n_boot": 0, "method": "cluster_bootstrap"}
    if statistic is None:
        def statistic(sample):
            return statistics.fmean(value_fn(r) for r in sample)
    estimate = statistic(rows)
    if len(keys) == 1:
        # One cluster: resampling cannot express uncertainty. Return the
        # point estimate with a null CI rather than a fake zero-width one.
        return {"n": len(rows), "n_clusters": 1, "estimate": _round(estimate),
                "ci_low": None, "ci_high": None, "n_boot": 0,
                "method": "cluster_bootstrap_single_cluster_no_ci"}
    rng = random.Random(seed)
    stats = []
    for _ in range(n_boot):
        sample: list[dict] = []
        for _i in range(len(keys)):
            sample.extend(groups[keys[rng.randrange(len(keys))]])
        v = statistic(sample)
        if v is not None and math.isfinite(v):
            stats.append(v)
    if not stats:
        return {"n": len(rows), "n_clusters": len(keys), "estimate": _round(estimate),
                "ci_low": None, "ci_high": None, "n_boot": 0,
                "method": "cluster_bootstrap"}
    stats.sort()
    lo_i = min(len(stats) - 1, max(0, int(math.floor((alpha / 2) * len(stats)))))
    hi_i = min(len(stats) - 1, max(0, int(math.ceil((1 - alpha / 2) * len(stats))) - 1))
    return {"n": len(rows), "n_clusters": len(keys), "estimate": _round(estimate),
            "ci_low": _round(stats[lo_i]), "ci_high": _round(stats[hi_i]),
            "n_boot": len(stats), "method": "cluster_bootstrap"}


def summarize_clustered(rows: list[dict], value_fn, *, key_fn=cluster_key) -> dict:
    """Naive vs cluster-aware precision for a per-row value.

    effective_n = n / design_effect, with the design effect estimated from
    the between/within variance decomposition (ICC-based, Kish-style):
    DEFF = 1 + (m_bar - 1) * ICC where m_bar is mean cluster size. When
    every cluster has size 1, DEFF = 1 and effective_n == n exactly.
    """
    vals = [(str(key_fn(r)), float(value_fn(r))) for r in rows
            if value_fn(r) is not None]
    n = len(vals)
    groups = _group([{"_k": k, "_v": v} for k, v in vals], lambda r: r["_k"])
    n_clusters = len(groups)
    if n == 0:
        return {"n": 0, "n_clusters": 0, "mean": None, "naive_se": None,
                "cluster_se": None, "design_effect": None, "effective_n": 0}
    xs = [v for _k, v in vals]
    mean = statistics.fmean(xs)
    naive_se = (statistics.stdev(xs) / math.sqrt(n)) if n > 1 else 0.0
    if n_clusters == 1 or n == 1:
        return {"n": n, "n_clusters": n_clusters, "mean": _round(mean),
                "naive_se": _round(naive_se), "cluster_se": None,
                "design_effect": None, "effective_n": float(n_clusters)}
    # One-way random-effects ICC (method of moments).
    grand = mean
    ssb = sum(len(g) * (statistics.fmean([r["_v"] for r in g]) - grand) ** 2
              for g in groups.values())
    ssw = sum(sum((r["_v"] - statistics.fmean([x["_v"] for x in g])) ** 2
                  for r in g) for g in groups.values())
    dfb = n_clusters - 1
    dfw = n - n_clusters
    msb = ssb / dfb if dfb > 0 else 0.0
    msw = ssw / dfw if dfw > 0 else 0.0
    sizes = [len(g) for g in groups.values()]
    m_bar = n / n_clusters
    n0 = (n - sum(s * s for s in sizes) / n) / dfb if dfb > 0 else 0.0
    icc = 0.0
    if n0 > 0 and (msb + (n0 - 1) * msw) > 0:
        icc = (msb - msw) / (msb + (n0 - 1) * msw)
    icc = min(max(icc, 0.0), 1.0)
    deff = 1.0 + (m_bar - 1.0) * icc
    effective_n = n / deff if deff > 0 else float(n)
    # Cluster-robust (CR0) SE for the mean: sqrt of the sandwich estimator.
    meat = sum((sum(r["_v"] for r in g) - len(g) * mean) ** 2 for g in groups.values())
    cluster_var = meat / (n * n) * (n_clusters / max(n_clusters - 1, 1))
    return {"n": n, "n_clusters": n_clusters, "mean": _round(mean),
            "naive_se": _round(naive_se),
            "cluster_se": _round(math.sqrt(cluster_var)),
            "icc": _round(icc), "design_effect": _round(deff),
            "effective_n": round(effective_n, 2)}


def _round(v):
    if v is None:
        return None
    if isinstance(v, float) and not math.isfinite(v):
        return None
    return round(float(v), 6)
