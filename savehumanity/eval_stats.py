"""Statistical evaluation helpers for probability forecasts (audit Priority 1 + 3).

Design rules (from the 2026-12-30 audit):

* **Unit of inference is the event, not the signal.** Two signals on the two
  legs of one NBA game, or a dozen weather strikes on one city-day, are not
  independent. Every interval here resamples *events* (clusters), so repeated
  signals cannot inflate significance.
* **Paired comparison.** Model-vs-market questions are answered with the
  paired difference of a per-observation loss on identical rows (same
  timestamp, same resolved outcome), with a cluster bootstrap CI.
* **Deterministic.** Bootstrap uses an explicit seed derived from the data
  fingerprint, so reruns give identical numbers.
* Pure Python (stdlib only). Inputs are plain lists; no I/O.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from collections import defaultdict
from typing import Callable, Hashable, Iterable, Sequence

EPS = 1e-6


def clip_prob(p: float) -> float:
    return min(max(float(p), EPS), 1.0 - EPS)


def brier(p: float, y: int) -> float:
    return (float(p) - int(y)) ** 2


def log_loss(p: float, y: int) -> float:
    p = clip_prob(p)
    return -(int(y) * math.log(p) + (1 - int(y)) * math.log(1 - p))


def wilson_ci(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float | None, float | None]:
    """95% Wilson score interval for a proportion (well-behaved at small n)."""
    if n <= 0:
        return (None, None)
    phat = successes / n
    denom = 1 + z * z / n
    centre = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def unique_events(keys: Iterable[Hashable]) -> int:
    return len(set(keys))


def calibration_table(probs: Sequence[float], ys: Sequence[int], n_bins: int = 5) -> list[dict]:
    """Equal-width bins on [0,1]. Returns per-bin n, mean forecast, realized rate."""
    bins = [[] for _ in range(n_bins)]
    for p, y in zip(probs, ys):
        i = min(int(clip_prob(p) * n_bins), n_bins - 1)
        bins[i].append((float(p), int(y)))
    out = []
    for i, b in enumerate(bins):
        if not b:
            out.append({"bin": f"[{i / n_bins:.2f},{(i + 1) / n_bins:.2f})", "n": 0,
                        "mean_forecast": None, "realized_rate": None})
            continue
        out.append({"bin": f"[{i / n_bins:.2f},{(i + 1) / n_bins:.2f})", "n": len(b),
                    "mean_forecast": sum(p for p, _ in b) / len(b),
                    "realized_rate": sum(y for _, y in b) / len(b)})
    return out


def expected_calibration_error(probs: Sequence[float], ys: Sequence[int], n_bins: int = 5) -> float | None:
    n = len(probs)
    if n == 0:
        return None
    tab = calibration_table(probs, ys, n_bins)
    return sum((r["n"] / n) * abs(r["mean_forecast"] - r["realized_rate"])
               for r in tab if r["n"]) 


def score_block(probs: Sequence[float], ys: Sequence[int]) -> dict:
    """Standard proper-score block for one forecaster on one sample."""
    n = len(probs)
    if n == 0:
        return {"n": 0}
    k = sum(1 for p, y in zip(probs, ys) if (p >= 0.5) == (y == 1))
    lo, hi = wilson_ci(k, n)
    return {
        "n": n,
        "brier": sum(brier(p, y) for p, y in zip(probs, ys)) / n,
        "log_loss": sum(log_loss(p, y) for p, y in zip(probs, ys)) / n,
        "accuracy": k / n,
        "accuracy_ci95": [lo, hi],
        "mean_forecast": sum(probs) / n,
        "realized_rate": sum(ys) / n,
        "ece_5bin": expected_calibration_error(probs, ys, 5),
    }


def _seed_from(obj) -> int:
    blob = json.dumps(obj, sort_keys=True, default=str).encode()
    return int.from_bytes(hashlib.sha256(blob).digest()[:8], "big")


def cluster_bootstrap_mean_diff(a_losses: Sequence[float], b_losses: Sequence[float],
                                clusters: Sequence[Hashable], *, n_boot: int = 4000,
                                seed: int | None = None, alpha: float = 0.05) -> dict:
    """Paired cluster bootstrap for mean(loss_a - loss_b).

    Negative means A has lower loss (better). Resamples EVENTS with
    replacement; every observation in a drawn event is kept. Returns the point
    estimate, percentile CI, and the bootstrap probability that A is no better
    than B (one-sided p for "A better").
    """
    if not (len(a_losses) == len(b_losses) == len(clusters)):
        raise ValueError("length mismatch")
    n = len(clusters)
    if n == 0:
        return {"n_obs": 0, "n_events": 0, "diff": None, "ci95": [None, None], "p_a_better": None}
    groups: dict[Hashable, list[int]] = defaultdict(list)
    for i, c in enumerate(clusters):
        groups[c].append(i)
    keys = sorted(groups, key=lambda k: str(k))
    d = [a_losses[i] - b_losses[i] for i in range(n)]
    point = sum(d) / n
    if seed is None:
        seed = _seed_from({"d": [round(x, 10) for x in d], "k": [str(k) for k in keys]})
    rng = random.Random(seed)
    m = len(keys)
    stats = []
    for _ in range(n_boot):
        tot = 0.0
        cnt = 0
        for _ in range(m):
            g = groups[keys[rng.randrange(m)]]
            for i in g:
                tot += d[i]
            cnt += len(g)
        stats.append(tot / cnt if cnt else 0.0)
    stats.sort()
    lo = stats[int((alpha / 2) * (n_boot - 1))]
    hi = stats[int((1 - alpha / 2) * (n_boot - 1))]
    p_a_better = sum(1 for s in stats if s >= 0) / n_boot  # share of resamples where A is NOT better
    return {"n_obs": n, "n_events": m, "diff": point, "ci95": [lo, hi],
            "p_a_better_bootstrap": 1.0 - p_a_better, "seed": seed, "n_boot": n_boot}


def chronological_split(rows: Sequence[dict], key: str = "ts", train_frac: float = 0.5) -> tuple[list, list]:
    """Earliest ``train_frac`` of rows (by ``key``) vs the remainder. Ties keep input order."""
    srt = sorted(rows, key=lambda r: (float(r[key]), str(r.get("id", ""))))
    cut = int(len(srt) * train_frac)
    return srt[:cut], srt[cut:]


def walk_forward_folds(rows: Sequence[dict], n_folds: int = 3, key: str = "ts") -> list[dict]:
    """Expanding-window folds: fold i trains on the first i/(n_folds+1) share and tests the next block.

    Models here are NOT refit between folds (their parameters are frozen), so
    the folds measure temporal stability of a fixed rule, not fitted skill.
    """
    srt = sorted(rows, key=lambda r: (float(r[key]), str(r.get("id", ""))))
    n = len(srt)
    out = []
    for i in range(1, n_folds + 1):
        lo = int(n * i / (n_folds + 1))
        hi = int(n * (i + 1) / (n_folds + 1))
        if hi <= lo:
            continue
        out.append({"fold": i, "test": srt[lo:hi], "train_n": lo})
    return out


def group_by(rows: Iterable[dict], key_fn: Callable[[dict], Hashable]) -> dict:
    out: dict = defaultdict(list)
    for r in rows:
        out[key_fn(r)].append(r)
    return dict(out)
