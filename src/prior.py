"""Market-anchored prior: blend the model probability with the closing line.

The blend weight is MEASURED on out-of-sample settled pairs by minimising log-loss.
With fewer than ``min_n`` pairs there is no measured weight, so the function
returns None and the caller must not use a blended prior.
"""
from __future__ import annotations

import math
from typing import Sequence


def log_loss(p: float, y: int) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def blend(model_p: float, closing_p: float, w: float) -> float:
    return w * model_p + (1.0 - w) * closing_p


def fit_blend_weight(model_ps: Sequence[float], closing_ps: Sequence[float],
                     outcomes: Sequence[int], *, min_n: int = 100, step: float = 0.01) -> dict | None:
    n = len(outcomes)
    if n < min_n or not (len(model_ps) == len(closing_ps) == n):
        return None
    best = None
    k = int(round(1 / step))
    for i in range(k + 1):
        w = i * step
        loss = sum(log_loss(blend(m, c, w), y) for m, c, y in zip(model_ps, closing_ps, outcomes)) / n
        if best is None or loss < best[1]:
            best = (w, loss)
    w, loss = best
    model_loss = sum(log_loss(m, y) for m, y in zip(model_ps, outcomes)) / n
    closing_loss = sum(log_loss(c, y) for c, y in zip(closing_ps, outcomes)) / n
    return {"w_model": round(w, 2), "n": n, "oos_logloss_blend": round(loss, 5),
            "oos_logloss_model": round(model_loss, 5), "oos_logloss_closing": round(closing_loss, 5)}
