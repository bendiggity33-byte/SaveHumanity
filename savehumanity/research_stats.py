"""Cluster-aware research statistics for SaveHumanity (canonical).

Why this module exists (2026-12-30 audit, arena/0b42067a):

The research record repeatedly counted *signals* as if they were
independent observations. In the canonical DB a single seed game carries
80 stored signals and 15 near-identical simulations, so an n=80 "sample"
can be one event observed 80 times. Every significance statement built on
raw signal counts (t-stats, ROI rankings, "model beats market") is
therefore inflated.

This module is the single, stdlib-only implementation of the corrections:

* :func:`event_seed` — reproducible event-specific Monte Carlo seeds
  (the same base seed + same event id always gives the same stream; two
  different events never share one constant stream).
* Proper scores with explicit bases: :func:`brier`, :func:`log_loss`,
  :func:`accuracy_half`, :func:`expected_calibration_error`.
* :func:`score_probabilities` — score one or more named probability
  columns (estimator A / B / C / independent blend / market /
  market-anchored blend) against the SAME resolved outcomes, reporting
  raw n AND unique-event n side by side.
* :func:`dedup_latest_per_event` / :func:`dedup_earliest_per_event` —
  one record per event for calibration (latest pre-event prediction is
  the closest honest representative; the raw signal count is still
  reported separately by callers).
* :func:`cluster_bootstrap_ci` / :func:`paired_diff_cluster_ci` —
  event-clustered bootstrap confidence intervals for paired score
  differences (model minus market). Clusters are resampled whole, so
  repeated signals on one event cannot manufacture significance.
* :func:`cluster_robust_se_mean` — cluster-robust standard error for a
  mean (e.g. per-signal PnL) with event clusters.
* :func:`walk_forward_folds` — chronological folds over event time
  (never shuffled): fold k is scored with statistics fitted only on
  earlier folds by the caller.
* :func:`find_lookahead` — predictions whose timestamp is not strictly
  before the outcome-evidence timestamp are leakage and must be excluded
  from every out-of-sample claim.

Nothing here fabricates data: empty inputs return n=0 with None scores,
exactly like :mod:`savehumanity.simulation.calibration_report`.
"""
from __future__ import annotations

import hashlib
import math
import random
import statistics
from collections import defaultdict

EPS = 1e-12


# ---------------------------------------------------------------------------
# Deterministic event-specific seeds
# ---------------------------------------------------------------------------
def event_seed(base_seed: int, event_id: str) -> int:
    """Reproducible per-event RNG seed derived from (base_seed, event_id).

    SHA-256 of ``f"{base_seed}:{event_id}"``, first 8 bytes as an unsigned
    int, folded into ``random.Random``'s comfortable range. Properties the
    simulation layer needs:

    * same event + same base seed -> identical stream on every machine
      (reproducibility);
    * different events -> uncorrelated streams (a single constant seed,
      the old behaviour, replayed the *same* pace/noise sequence for
      every game in a slate);
    * the base seed stays the documented, versioned experiment knob
      (``Config.rng_seed`` / ``SH_RNG_SEED``).
    """
    material = f"{int(base_seed)}:{event_id}".encode("utf-8")
    digest = hashlib.sha256(material).digest()
    return int.from_bytes(digest[:8], "big") % (2 ** 31)


def clip_prob(p: float, eps: float = 1e-6) -> float:
    return min(max(float(p), eps), 1.0 - eps)


# ---------------------------------------------------------------------------
# Proper scores (one source of truth; other modules delegate or mirror)
# ---------------------------------------------------------------------------
def brier(p: float, y: int) -> float:
    return (clip_prob(p, 0.0) - float(y)) ** 2


def log_loss(p: float, y: int, eps: float = EPS) -> float:
    p = clip_prob(p, eps)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def accuracy_half(p: float, y: int) -> float:
    return 1.0 if (float(p) >= 0.5) == bool(y) else 0.0


def _score_fn(name: str):
    return {"brier": brier, "logloss": log_loss, "accuracy": accuracy_half}[name]


def _mean(xs: list[float]) -> float | None:
    return round(statistics.fmean(xs), 6) if xs else None


def score_one(probs: list[float], outcomes: list[int], *, bins: int = 10) -> dict:
    """Full score block for one probability column vs resolved outcomes."""
    n = len(probs)
    if n == 0:
        return {"n": 0, "brier": None, "logloss": None, "accuracy": None,
                "ece": None, "mean_pred": None, "obs_rate": None}
    ys = [int(y) for y in outcomes]
    ece_num = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        members = [(p, y) for p, y in zip(probs, ys)
                   if (lo <= p < hi) or (b == bins - 1 and p == 1.0)]
        if members:
            mp = statistics.fmean(p for p, _ in members)
            obs = statistics.fmean(y for _, y in members)
            ece_num += len(members) * abs(mp - obs)
    return {
        "n": n,
        "brier": _mean([brier(p, y) for p, y in zip(probs, ys)]),
        "logloss": _mean([log_loss(p, y) for p, y in zip(probs, ys)]),
        "accuracy": _mean([accuracy_half(p, y) for p, y in zip(probs, ys)]),
        "ece": round(ece_num / n, 6),
        "mean_pred": _mean([float(p) for p in probs]),
        "obs_rate": _mean([float(y) for y in ys]),
    }


def unique_events(records: list[dict], event_key: str = "event_id") -> int:
    return len({str(r.get(event_key)) for r in records
                if r.get(event_key) is not None})


def score_probabilities(records: list[dict], prob_keys: list[str], *,
                        outcome_key: str = "y",
                        event_key: str = "event_id") -> dict:
    """Score every named probability column against the same outcomes.

    ``records``: [{<prob_key>: float|None, ..., outcome_key: 0/1,
    event_key: str, ts: float}]. A record contributes to a column only
    when that column's probability is present (paired comparisons must
    intersect columns explicitly — see :func:`paired_diff_cluster_ci`).
    Each block reports ``n`` (records), ``n_unique_events`` and the raw
    multiplicity ``mean_signals_per_event`` so repetition is visible.
    """
    out: dict[str, dict] = {}
    for key in prob_keys:
        pairs = [(float(r[key]), int(r[outcome_key]), r)
                 for r in records
                 if r.get(key) is not None and r.get(outcome_key) is not None]
        block = score_one([p for p, _, _ in pairs], [y for _, y, _ in pairs])
        ev = {str(r.get(event_key)) for _, _, r in pairs if r.get(event_key) is not None}
        block["n_unique_events"] = len(ev)
        block["mean_signals_per_event"] = (
            round(len(pairs) / len(ev), 4) if ev else None)
        out[key] = block
    return out


# ---------------------------------------------------------------------------
# De-duplication: one representative record per event
# ---------------------------------------------------------------------------
def dedup_per_event(records: list[dict], *, event_key: str = "event_id",
                    ts_key: str = "ts", keep: str = "latest") -> list[dict]:
    """Collapse repeated records to one per event.

    ``keep="latest"`` (default) keeps the record with the greatest ts —
    the prediction closest to event start, i.e. the one a real decision
    would have used last. ``keep="earliest"`` keeps the first. Records
    without an event id are kept as-is (each is its own singleton) and
    never silently dropped. Output order is deterministic (by event id,
    then ts).
    """
    if keep not in ("latest", "earliest"):
        raise ValueError(f"keep must be 'latest' or 'earliest', got {keep!r}")
    best: dict[str, dict] = {}
    singletons: list[dict] = []
    for r in records:
        ev = r.get(event_key)
        if ev is None:
            singletons.append(r)
            continue
        k = str(ev)
        cur = best.get(k)
        if cur is None:
            best[k] = r
            continue
        ts_r = r.get(ts_key) or 0.0
        ts_c = cur.get(ts_key) or 0.0
        if (keep == "latest" and ts_r > ts_c) or (keep == "earliest" and ts_r < ts_c):
            best[k] = r
    return sorted(best.values(), key=lambda r: (str(r.get(event_key)),
                                                r.get(ts_key) or 0.0)) + singletons


# ---------------------------------------------------------------------------
# Cluster bootstrap + cluster-robust inference
# ---------------------------------------------------------------------------
def _clusters(records: list[dict], event_key: str) -> dict[str, list[int]]:
    groups: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(records):
        ev = r.get(event_key)
        groups[str(ev) if ev is not None else f"__singleton_{i}__"].append(i)
    return dict(groups)


def cluster_bootstrap_ci(records: list[dict], values: list[float], *,
                         event_key: str = "event_id", n_boot: int = 1000,
                         seed: int = 20261230, alpha: float = 0.05) -> dict:
    """Percentile CI for the mean of ``values`` resampling EVENTS whole.

    Deterministic for a fixed ``seed`` and input order. With a single
    cluster the interval degenerates to the point estimate and
    ``n_clusters`` makes the weakness visible — callers must not read
    significance into it.
    """
    n = len(values)
    if n == 0:
        return {"n": 0, "n_clusters": 0, "mean": None, "ci_lo": None,
                "ci_hi": None, "n_boot": 0}
    groups = _clusters(records, event_key)
    keys = sorted(groups)
    point = statistics.fmean(values)
    if len(keys) < 2 or n_boot <= 0:
        return {"n": n, "n_clusters": len(keys), "mean": round(point, 6),
                "ci_lo": round(point, 6), "ci_hi": round(point, 6),
                "n_boot": 0}
    rng = random.Random(seed)
    boot_means = []
    for _ in range(n_boot):
        total, cnt = 0.0, 0
        for _k in range(len(keys)):
            chosen = keys[rng.randrange(len(keys))]
            for idx in groups[chosen]:
                total += values[idx]
                cnt += 1
        boot_means.append(total / cnt if cnt else point)
    boot_means.sort()
    lo_i = min(n_boot - 1, max(0, int(alpha / 2 * n_boot)))
    hi_i = min(n_boot - 1, max(0, int((1 - alpha / 2) * n_boot) - 1))
    return {"n": n, "n_clusters": len(keys), "mean": round(point, 6),
            "ci_lo": round(boot_means[lo_i], 6),
            "ci_hi": round(boot_means[hi_i], 6), "n_boot": n_boot}


def paired_diff_cluster_ci(records: list[dict], prob_a: str, prob_b: str, *,
                           score: str = "brier", outcome_key: str = "y",
                           event_key: str = "event_id", n_boot: int = 1000,
                           seed: int = 20261230) -> dict:
    """CI for mean(score(prob_a) - score(prob_b)) on PAIRED records.

    Only records carrying BOTH probabilities and a resolved outcome are
    used, so model-vs-market comparisons always share one sample.
    Negative values favour ``prob_a`` for brier/logloss; for accuracy the
    sign convention is the same raw difference (higher is better for a).
    """
    if score not in ("brier", "logloss", "accuracy"):
        raise ValueError(f"unknown score {score!r}")
    fn = _score_fn(score)
    paired = [r for r in records
              if r.get(prob_a) is not None and r.get(prob_b) is not None
              and r.get(outcome_key) is not None]
    if not paired:
        return {"n": 0, "n_clusters": 0, "score": score,
                "prob_a": prob_a, "prob_b": prob_b, "mean_diff": None,
                "ci_lo": None, "ci_hi": None, "a_better": None}
    diffs = [fn(float(r[prob_a]), int(r[outcome_key]))
             - fn(float(r[prob_b]), int(r[outcome_key])) for r in paired]
    ci = cluster_bootstrap_ci(paired, diffs, event_key=event_key,
                              n_boot=n_boot, seed=seed)
    # For error scores (brier/logloss) lower wins; for accuracy higher wins.
    better = (ci["ci_hi"] is not None and ci["ci_hi"] < 0) if score != "accuracy" \
        else (ci["ci_lo"] is not None and ci["ci_lo"] > 0)
    return {"n": ci["n"], "n_clusters": ci["n_clusters"], "score": score,
            "prob_a": prob_a, "prob_b": prob_b,
            "mean_diff": ci["mean"], "ci_lo": ci["ci_lo"], "ci_hi": ci["ci_hi"],
            "n_boot": ci["n_boot"],
            "a_better_ci_excludes_zero": bool(better)}


def cluster_robust_se_mean(values: list[float], records: list[dict], *,
                           event_key: str = "event_id") -> dict:
    """Cluster-robust (CR0) SE for a mean with event clusters.

    Returns {mean, se_clustered, se_iid, n, n_clusters, t_clustered}.
    When every cluster is a singleton this reduces to the IID SE, which
    is the correct behaviour — clustering only ever *widens* honest
    uncertainty when events repeat.
    """
    n = len(values)
    if n == 0:
        return {"mean": None, "se_clustered": None, "se_iid": None,
                "n": 0, "n_clusters": 0, "t_clustered": None}
    mean = statistics.fmean(values)
    groups = _clusters(records, event_key)
    # CR0 meat: sum over clusters of (sum of residuals within cluster)^2
    meat = 0.0
    for idxs in groups.values():
        s = sum(values[i] - mean for i in idxs)
        meat += s * s
    var_cl = meat / (n * n) if n else 0.0
    # small-sample inflation G/(G-1) when computable
    g = len(groups)
    if g > 1:
        var_cl *= g / (g - 1)
    se_cl = math.sqrt(max(var_cl, 0.0))
    if n >= 2:
        sd = statistics.stdev(values)
        se_iid = sd / math.sqrt(n)
    else:
        se_iid = None
    t_cl = (mean / se_cl) if se_cl and se_cl > 0 else None
    return {"mean": round(mean, 6),
            "se_clustered": round(se_cl, 6) if se_cl else None,
            "se_iid": round(se_iid, 6) if se_iid is not None else None,
            "n": n, "n_clusters": g,
            "t_clustered": round(t_cl, 4) if t_cl is not None else None}


# ---------------------------------------------------------------------------
# Walk-forward (chronological, never shuffled)
# ---------------------------------------------------------------------------
def walk_forward_folds(records: list[dict], *, n_folds: int = 2,
                       ts_key: str = "ts",
                       event_key: str = "event_id") -> list[dict]:
    """Split records into chronological folds by EVENT time.

    Each fold is {fold: i, ts_min, ts_max, n, n_unique_events, records}.
    An event never straddles folds: its fold is set by its earliest
    record timestamp, so repeated signals on one event cannot leak
    across a train/test boundary. Folds are contiguous time blocks —
    expanding-window evaluation is the caller's job over these blocks
    (fold 0 trains, fold 1 tests, ...).
    """
    if n_folds < 1:
        raise ValueError("n_folds must be >= 1")
    if not records:
        return []
    earliest: dict[str, float] = {}
    for r in records:
        ev = str(r.get(event_key)) if r.get(event_key) is not None else f"__s_{id(r)}"
        ts = float(r.get(ts_key) or 0.0)
        if ev not in earliest or ts < earliest[ev]:
            earliest[ev] = ts
    ordered_events = sorted(earliest.items(), key=lambda kv: (kv[1], kv[0]))
    n_ev = len(ordered_events)
    fold_of_event: dict[str, int] = {}
    for i, (ev, _ts) in enumerate(ordered_events):
        fold_of_event[ev] = min(n_folds - 1, i * n_folds // max(n_ev, 1))
    folds: list[list[dict]] = [[] for _ in range(n_folds)]
    for r in records:
        ev = str(r.get(event_key)) if r.get(event_key) is not None else f"__s_{id(r)}"
        folds[fold_of_event.get(ev, 0)].append(r)
    out = []
    for i, fold in enumerate(folds):
        if not fold:
            continue
        tss = [float(r.get(ts_key) or 0.0) for r in fold]
        out.append({"fold": i, "ts_min": min(tss), "ts_max": max(tss),
                    "n": len(fold),
                    "n_unique_events": unique_events(fold, event_key),
                    "records": fold})
    return out


# ---------------------------------------------------------------------------
# Leakage guard
# ---------------------------------------------------------------------------
def find_lookahead(records: list[dict], *, pred_ts_key: str = "ts",
                   evidence_ts_key: str = "evidence_ts") -> list[dict]:
    """Records whose prediction is NOT strictly before its evidence ts.

    A prediction made at/after the moment the outcome evidence existed
    cannot be out-of-sample. Callers exclude (and count) these records;
    this function never mutates its input. Records missing either
    timestamp cannot be cleared and are reported with reason
    ``missing_timestamp`` when ``evidence_ts_key`` exists on the record
    shape but is None (explicit unknown), and skipped silently when the
    key is absent entirely (legacy records carry no evidence column).
    """
    bad = []
    for r in records:
        if evidence_ts_key not in r:
            continue
        ev_ts = r.get(evidence_ts_key)
        pred_ts = r.get(pred_ts_key)
        if ev_ts is None or pred_ts is None:
            bad.append({**r, "_lookahead_reason": "missing_timestamp"})
        elif float(pred_ts) >= float(ev_ts):
            bad.append({**r, "_lookahead_reason": "prediction_not_before_evidence"})
    return bad
