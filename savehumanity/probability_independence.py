"""Probability independence: one canonical decomposition + honest scoring.

THE BUG THIS MODULE FIXES (audit, 2026-12-30)
---------------------------------------------
``signals.model_prob`` historically stored ``p_final`` — the
*market-anchored blend* of the independent model with the market price
(``blend_with_market`` in pipeline.py / market_slate.py). Every downstream
"model vs market" comparison that read ``model_prob`` (signal_roi.calibration,
analysis.calibration, deep_analysis.calibration) therefore(a) partly compared
the market with itself, flattering the model, and (b) could never detect that
the *independent* model loses to the market. The pipeline's own OOS scorer
already documented the circularity and avoided ``signals.model_prob`` by
reading ``simulations.blended_home_win`` instead — but that workaround was
never applied to the signal-level reports, and market-slate signals had no
stored independent probability at all.

CANONICAL TAXONOMY (every emitted probability is exactly one of these)
---------------------------------------------------------------------
- ``estimator_a`` / ``estimator_b`` / ``estimator_c`` — individual estimator
  outputs. A = margin model, B = player/drive Monte Carlo (or winpct logit
  for the market slate), C = pythagorean winpct logit (research only).
- ``independent_model_prob`` — the market-free model probability. By the
  project's standing convention this is ``0.5 * (A + B)`` (the pre-market
  estimator mean historically stored in ``simulations.blended_home_win``).
  It must be computable from estimators alone; the market price must not
  enter it anywhere.
- ``market_prob`` — the market-implied probability at the same decision
  timestamp (executable ask side, or the stored mid where that is the
  recorded reference). Never an estimator.
- ``market_anchored_prob`` (a.k.a. the blended/decision probability,
  historically ``p_final`` / ``signals.model_prob``) —
  ``w * independent + (1 - w) * market`` with weights fitted on
  out-of-sample log-loss. This is a *decision* probability: it may size and
  gate bets, but it must NEVER be presented or scored as the independent
  model prediction.

LEGACY ROWS
-----------
Rows emitted before this module have ``model_prob`` = the market-anchored
blend for moneyline/market-slate strategies (SH-STRAT-001/005) and the raw
independent simulation for player props (SH-STRAT-002). Reconstruction of
the independent probability for legacy rows lives in
:func:`reconstruct_legacy_independent` (simulations join for 001, parsed
``estA=/estB=`` reason text for 005, identity for 002). Reconstructed values
carry their provenance in ``prob_source`` and are scored separately from
natively stored independent probabilities; a legacy blended value is never
silently relabelled as independent.

SCORING DISCIPLINE
------------------
- Model and market are scored on the SAME rows, at the SAME timestamps,
  against the SAME resolved outcomes (:func:`score_predictions`).
- Predictions at/after the outcome timestamp are leakage and are excluded
  (and counted) before scoring.
- Repeated signals on one event are one statistical cluster. Headline
  uncertainty comes from the event-cluster bootstrap
  (:func:`event_cluster_bootstrap_ci`), never from treating signals as
  independent Bernoulli trials.
- Blend weights are only ever fitted on a chronological train window and
  scored on a later test window (:func:`walk_forward_blend_evaluation`).

Pure stdlib. Deterministic: every randomised procedure takes an explicit
seed. No network, no DB writes (loaders open read-only).
"""
from __future__ import annotations

import json
import math
import random
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Sequence

__all__ = [
    "ProbabilityDecomposition",
    "decompose_probabilities",
    "validate_decomposition",
    "is_independent_decomposition",
    "score_predictions",
    "score_source",
    "event_cluster_bootstrap_ci",
    "paired_brier_diff_cluster_ci",
    "walk_forward_splits",
    "fit_blend_weight",
    "walk_forward_blend_evaluation",
    "leakage_audit",
    "reconstruct_legacy_independent",
    "load_settled_signal_rows",
    "event_key_for_row",
]

EPS = 1e-12
# Blend clipping used by simulation.blend_with_market; validation tolerates it.
_BLEND_CLIP_TOL = 0.002


def _clip01(p: float) -> float:
    return min(max(float(p), 0.0), 1.0)


def _logloss_one(p: float, y: int) -> float:
    p = min(max(float(p), EPS), 1.0 - EPS)
    return -(y * math.log(p) + (1 - y) * math.log(1.0 - p))


@dataclass(frozen=True)
class ProbabilityDecomposition:
    """One probability, decomposed. See module docstring for the taxonomy."""

    estimator_a: float | None = None
    estimator_b: float | None = None
    estimator_c: float | None = None
    independent_model_prob: float | None = None
    market_prob: float | None = None
    market_anchored_prob: float | None = None
    weight_model: float | None = None
    weight_market: float | None = None
    prediction_ts: float | None = None
    event_id: str | None = None
    prob_source: str = "emitted_v2"


def decompose_probabilities(
    *,
    estimator_a: float | None = None,
    estimator_b: float | None = None,
    estimator_c: float | None = None,
    independent_model_prob: float | None = None,
    market_prob: float | None = None,
    blend_weight_model: float | None = None,
    market_anchored_prob: float | None = None,
    prediction_ts: float | None = None,
    event_id: str | None = None,
    prob_source: str = "emitted_v2",
) -> ProbabilityDecomposition:
    """Build a decomposition, deriving fields instead of trusting callers.

    ``independent_model_prob`` defaults to the standing convention
    ``0.5 * (A + B)`` (or the single available estimator). The
    market-anchored probability is derived from the weights when given;
    a caller may also pass it explicitly (e.g. the clipped output of
    ``blend_with_market``), in which case :func:`validate_decomposition`
    checks it against the weights.
    """
    a = None if estimator_a is None else _clip01(estimator_a)
    b = None if estimator_b is None else _clip01(estimator_b)
    c = None if estimator_c is None else _clip01(estimator_c)
    indep = independent_model_prob
    if indep is None:
        vals = [v for v in (a, b) if v is not None]
        indep = sum(vals) / len(vals) if vals else None
    else:
        indep = _clip01(indep)
    mkt = None if market_prob is None else _clip01(market_prob)
    w_m = w_k = anchor = None
    if blend_weight_model is not None:
        w_m = min(max(float(blend_weight_model), 0.0), 1.0)
        w_k = 1.0 - w_m
    if market_anchored_prob is not None:
        anchor = _clip01(market_anchored_prob)
    elif indep is not None and mkt is not None and w_m is not None:
        anchor = _clip01(w_m * indep + w_k * mkt)
        anchor = min(max(anchor, 0.001), 0.999)  # blend_with_market clip
    return ProbabilityDecomposition(
        estimator_a=a, estimator_b=b, estimator_c=c,
        independent_model_prob=indep, market_prob=mkt,
        market_anchored_prob=anchor, weight_model=w_m, weight_market=w_k,
        prediction_ts=None if prediction_ts is None else float(prediction_ts),
        event_id=None if event_id is None else str(event_id),
        prob_source=prob_source)


def validate_decomposition(d: ProbabilityDecomposition) -> list[str]:
    """Return integrity problems (empty = valid). Never raises."""
    problems: list[str] = []
    named = [("estimator_a", d.estimator_a), ("estimator_b", d.estimator_b),
             ("estimator_c", d.estimator_c),
             ("independent_model_prob", d.independent_model_prob),
             ("market_prob", d.market_prob),
             ("market_anchored_prob", d.market_anchored_prob)]
    for name, v in named:
        if v is not None and not (0.0 <= float(v) <= 1.0):
            problems.append(f"{name} outside [0,1]: {v!r}")
    if d.independent_model_prob is not None and d.estimator_a is not None \
            and d.estimator_b is not None:
        expect = 0.5 * (d.estimator_a + d.estimator_b)
        if abs(d.independent_model_prob - expect) > 1e-9:
            problems.append(
                f"independent_model_prob {d.independent_model_prob:.6f} != "
                f"0.5*(A+B)={expect:.6f}: the independent probability must be "
                "derived from the estimators alone")
    if d.independent_model_prob is not None and d.estimator_a is None \
            and d.estimator_b is None:
        problems.append("independent_model_prob present without any estimator "
                        "input: cannot prove market independence")
    if d.weight_model is not None and d.weight_market is not None:
        if abs(d.weight_model + d.weight_market - 1.0) > 1e-9:
            problems.append("blend weights do not sum to 1")
    if d.market_anchored_prob is not None and d.independent_model_prob is not None \
            and d.market_prob is not None and d.weight_model is not None:
        expect = d.weight_model * d.independent_model_prob \
            + d.weight_market * d.market_prob
        if abs(d.market_anchored_prob - expect) > _BLEND_CLIP_TOL:
            problems.append(
                f"market_anchored_prob {d.market_anchored_prob:.6f} != weighted "
                f"blend {expect:.6f} (tol {_BLEND_CLIP_TOL})")
    return problems


def is_independent_decomposition(d: ProbabilityDecomposition) -> bool:
    return d.independent_model_prob is not None and not validate_decomposition(d)


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
def _ece(pairs: Sequence[tuple[float, int]], bins: int = 10) -> float | None:
    if not pairs:
        return None
    total = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        members = [(p, y) for p, y in pairs
                   if (lo <= p < hi) or (b == bins - 1 and p == 1.0)]
        if members:
            mp = sum(p for p, _ in members) / len(members)
            obs = sum(y for _, y in members) / len(members)
            total += len(members) * abs(mp - obs)
    return total / len(pairs)


def calibration_bins(pairs: Sequence[tuple[float, int]], bins: int = 10) -> list[dict]:
    out = []
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        members = [(p, y) for p, y in pairs
                   if (lo <= p < hi) or (b == bins - 1 and p == 1.0)]
        if not members:
            continue
        out.append({"lo": round(lo, 2), "hi": round(hi, 2), "n": len(members),
                    "mean_pred": round(sum(p for p, _ in members) / len(members), 4),
                    "obs_rate": round(sum(y for _, y in members) / len(members), 4)})
    return out


def score_source(pairs: Sequence[tuple[float, int]]) -> dict:
    """Proper scores for one (prob, outcome) source. Empty -> nulls, n=0."""
    pairs = [(_clip01(p), int(y)) for p, y in pairs]
    if not pairs:
        return {"n": 0, "brier": None, "logloss": None, "accuracy": None,
                "ece": None, "mean_prob": None, "bins": []}
    n = len(pairs)
    return {
        "n": n,
        "brier": round(sum((p - y) ** 2 for p, y in pairs) / n, 5),
        "logloss": round(sum(_logloss_one(p, y) for p, y in pairs) / n, 5),
        "accuracy": round(sum(1 for p, y in pairs
                              if (p >= 0.5) == (y == 1)) / n, 5),
        "ece": round(_ece(pairs), 5) if _ece(pairs) is not None else None,
        "mean_prob": round(sum(p for p, _ in pairs) / n, 5),
        "bins": calibration_bins(pairs),
    }


def event_key_for_row(row: dict) -> str:
    """Statistical cluster identity: one underlying event, many signals."""
    for key in ("event_id", "game_id"):
        v = row.get(key)
        if v:
            return str(v)
    ticker = str(row.get("ticker") or "UNKNOWN")
    # Kalshi event tickers are the market ticker minus the final leg segment.
    return ticker.rsplit("-", 1)[0] if "-" in ticker else ticker


def leakage_audit(rows: Sequence[dict]) -> dict:
    """Count rows that cannot be scored honestly.

    A row leaks if its prediction timestamp is at/after the outcome
    timestamp. Rows without a prediction timestamp cannot be placed before
    the outcome and are counted separately (excluded in strict scoring).
    """
    total = len(rows)
    after = missing_ts = 0
    for r in rows:
        ts, ots = r.get("ts"), r.get("outcome_ts")
        if ts is None:
            missing_ts += 1
        elif ots is not None and float(ts) >= float(ots):
            after += 1
    return {"n_rows": total, "prediction_at_or_after_outcome": after,
            "missing_prediction_ts": missing_ts}


def _usable_rows(rows: Sequence[dict]) -> tuple[list[dict], dict]:
    audit = leakage_audit(rows)
    kept = []
    for r in rows:
        if r.get("y") is None:
            continue
        ts, ots = r.get("ts"), r.get("outcome_ts")
        if ts is None:
            continue  # strict: unplaceable predictions never enter headlines
        if ots is not None and float(ts) >= float(ots):
            continue
        kept.append(r)
    return kept, audit


def _dedupe(rows: list[dict], mode: str | None) -> list[dict]:
    if mode is None:
        return rows
    by_event: dict[str, dict] = {}
    for r in rows:
        k = event_key_for_row(r)
        cur = by_event.get(k)
        if cur is None:
            by_event[k] = r
        elif mode == "first" and float(r["ts"]) < float(cur["ts"]):
            by_event[k] = r
        elif mode == "latest" and float(r["ts"]) > float(cur["ts"]):
            by_event[k] = r
        elif mode not in ("first", "latest"):
            raise ValueError(f"unknown dedupe mode: {mode!r}")
    return [by_event[k] for k in sorted(by_event)]


def score_predictions(rows: Sequence[dict], *, dedupe: str | None = None) -> dict:
    """Score independent vs market vs blended on identical rows/timestamps.

    Row schema: ``{y, ts, outcome_ts?, event_id|game_id|ticker,
    p_independent, p_market, p_blended?, estimator_a?, estimator_b?}`` —
    all probabilities on the SAME side (the side the outcome refers to).
    """
    kept, audit = _usable_rows(rows)
    kept = _dedupe(kept, dedupe)
    out: dict = {
        "n": len(kept),
        "n_events": len({event_key_for_row(r) for r in kept}),
        "leakage": audit,
        "deduped_per_event": dedupe,
        "sources": {},
        "paired_diff": {},
    }
    keys = {"independent": "p_independent", "market": "p_market",
            "blended": "p_blended", "estimator_a": "estimator_a",
            "estimator_b": "estimator_b"}
    paired: list[tuple[int, float, float]] = []  # (y, p_ind, p_mkt)
    for label, key in keys.items():
        pairs = [(float(r[key]), int(r["y"])) for r in kept if r.get(key) is not None]
        out["sources"][label] = score_source(pairs)
    for r in kept:
        if r.get("p_independent") is not None and r.get("p_market") is not None:
            paired.append((int(r["y"]), float(r["p_independent"]),
                           float(r["p_market"])))
    if paired:
        out["paired_diff"] = {
            "n_paired": len(paired),
            "brier_independent_minus_market": round(
                sum((pi - y) ** 2 - (pm - y) ** 2 for y, pi, pm in paired) / len(paired), 5),
            "logloss_independent_minus_market": round(
                sum(_logloss_one(pi, y) - _logloss_one(pm, y)
                    for y, pi, pm in paired) / len(paired), 5),
            "note": "negative = independent model beats market (lower is better)",
        }
    else:
        out["paired_diff"] = {"n_paired": 0,
                              "brier_independent_minus_market": None,
                              "logloss_independent_minus_market": None}
    return out


# ---------------------------------------------------------------------------
# Event-cluster bootstrap + walk-forward
# ---------------------------------------------------------------------------
def _clusters(rows: Sequence[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(event_key_for_row(r), []).append(r)
    return groups


def event_cluster_bootstrap_ci(
    rows: Sequence[dict],
    statistic: Callable[[list[dict]], float],
    *,
    n_boot: int = 2000,
    seed: int = 20261230,
    alpha: float = 0.05,
) -> dict:
    """Percentile CI resampling whole events, never individual signals.

    ``statistic(rows) -> float`` is evaluated on each resampled multiset of
    events (all signals of a sampled event included, however many times the
    event is drawn). Fewer than 2 events -> CI is None with a reason; a
    one-event sample can never manufacture significance.
    """
    kept, _ = _usable_rows(rows)
    groups = _clusters(kept)
    keys = sorted(groups)
    point = statistic(kept) if kept else None
    base = {"n_rows": len(kept), "n_events": len(keys), "n_boot": n_boot,
            "seed": seed, "point_estimate": point, "ci95": None,
            "ci_lo": None, "ci_hi": None, "note": ""}
    if len(keys) < 2 or point is None:
        base["note"] = ("fewer than 2 independent events: cluster CI undefined; "
                        "report descriptively only, never as significant")
        return base
    rng = random.Random(seed)
    stats: list[float] = []
    for _ in range(n_boot):
        sample: list[dict] = []
        for _i in range(len(keys)):
            sample.extend(groups[keys[rng.randrange(len(keys))]])
        v = statistic(sample)
        if v is not None and math.isfinite(float(v)):
            stats.append(float(v))
    if not stats:
        base["note"] = "statistic undefined on resamples"
        return base
    stats.sort()
    lo_i = int((alpha / 2) * len(stats))
    hi_i = min(len(stats) - 1, int((1 - alpha / 2) * len(stats)))
    base.update({"ci_lo": round(stats[lo_i], 5), "ci_hi": round(stats[hi_i], 5),
                 "ci95": [round(stats[lo_i], 5), round(stats[hi_i], 5)],
                 "note": "percentile CI over event-cluster resamples "
                         f"({len(stats)} valid bootstraps)"})
    return base


def _paired_brier_diff(sample: list[dict]) -> float | None:
    pairs = [(int(r["y"]), float(r["p_independent"]), float(r["p_market"]))
             for r in sample
             if r.get("p_independent") is not None and r.get("p_market") is not None]
    if not pairs:
        return None
    return sum((pi - y) ** 2 - (pm - y) ** 2 for y, pi, pm in pairs) / len(pairs)


def paired_brier_diff_cluster_ci(rows: Sequence[dict], **kw) -> dict:
    """Cluster CI for (independent Brier − market Brier); <0 favours model."""
    return event_cluster_bootstrap_ci(rows, _paired_brier_diff, **kw)


def walk_forward_splits(rows: Sequence[dict], *, n_splits: int = 5) -> list[tuple[list[dict], list[dict]]]:
    """Expanding-window chronological splits at EVENT granularity.

    Events (by earliest prediction ts) are cut into ``n_splits + 1``
    contiguous blocks; split i trains on blocks[0..i] and tests on
    block[i+1]. An event never straddles train/test, and every test row is
    strictly later than every train event. Rows without timestamps are
    excluded (they cannot be ordered honestly).
    """
    kept = [r for r in rows if r.get("ts") is not None and r.get("y") is not None]
    groups = _clusters(kept)
    ordered = sorted(groups, key=lambda k: min(float(r["ts"]) for r in groups[k]))
    if len(ordered) < 2:
        return []
    n_blocks = n_splits + 1
    blocks: list[list[str]] = [[] for _ in range(n_blocks)]
    for i, k in enumerate(ordered):
        blocks[min(n_blocks - 1, i * n_blocks // len(ordered))].append(k)
    splits = []
    for i in range(n_splits):
        train_keys = [k for b in blocks[: i + 1] for k in b]
        test_keys = blocks[i + 1]
        if not train_keys or not test_keys:
            continue
        train = [r for k in train_keys for r in groups[k]]
        test = [r for k in test_keys for r in groups[k]]
        splits.append((train, test))
    return splits


def fit_blend_weight(train_rows: Sequence[dict], *,
                     model_key: str = "p_independent",
                     market_key: str = "p_market",
                     step: float = 0.01) -> dict:
    """Grid-search the log-loss-optimal blend weight ON TRAIN ROWS ONLY."""
    rows = [r for r in train_rows
            if r.get(model_key) is not None and r.get(market_key) is not None
            and r.get("y") is not None]
    if not rows:
        return {"w_model": None, "n_train": 0, "train_logloss_blend": None,
                "train_logloss_model": None, "train_logloss_market": None}
    best_w, best_ll = 0.5, float("inf")
    w = 0.0
    while w <= 1.0 + 1e-12:
        ll = sum(_logloss_one(w * float(r[model_key]) + (1 - w) * float(r[market_key]),
                              int(r["y"])) for r in rows) / len(rows)
        if ll < best_ll:
            best_ll, best_w = ll, round(w, 10)
        w += step
    return {
        "w_model": best_w, "w_market": round(1.0 - best_w, 10),
        "n_train": len(rows),
        "train_logloss_blend": round(best_ll, 5),
        "train_logloss_model": round(sum(_logloss_one(float(r[model_key]), int(r["y"]))
                                         for r in rows) / len(rows), 5),
        "train_logloss_market": round(sum(_logloss_one(float(r[market_key]), int(r["y"]))
                                          for r in rows) / len(rows), 5),
        "grid_step": step,
    }


def walk_forward_blend_evaluation(rows: Sequence[dict], *,
                                  n_splits: int = 5) -> dict:
    """Fit blend weights in the past; score model/market/blend in the future.

    Every test score uses a weight fitted only on strictly earlier events,
    so the blended number is an honest out-of-sample forecast, not an
    in-sample curve fit.
    """
    folds = []
    pooled: dict[str, list[tuple[float, int]]] = {"independent": [], "market": [],
                                                  "blended_train_weighted": []}
    for i, (train, test) in enumerate(walk_forward_splits(rows, n_splits=n_splits)):
        fit = fit_blend_weight(train)
        w = fit["w_model"]
        fold = {"fold": i + 1, "n_train": len(train), "n_test": len(test),
                "n_test_events": len({event_key_for_row(r) for r in test}),
                "fit": fit, "test": {}}
        for label, key in (("independent", "p_independent"), ("market", "p_market")):
            pairs = [(float(r[key]), int(r["y"])) for r in test if r.get(key) is not None]
            fold["test"][label] = score_source(pairs)
            pooled[label].extend(pairs)
        if w is not None:
            pairs = []
            for r in test:
                if r.get("p_independent") is not None and r.get("p_market") is not None:
                    pairs.append((w * float(r["p_independent"])
                                  + (1 - w) * float(r["p_market"]), int(r["y"])))
            fold["test"]["blended_train_weighted"] = score_source(pairs)
            pooled["blended_train_weighted"].extend(pairs)
        else:
            fold["test"]["blended_train_weighted"] = score_source([])
        folds.append(fold)
    return {"n_folds": len(folds), "folds": folds,
            "pooled_out_of_sample": {k: score_source(v) for k, v in pooled.items()},
            "note": "blend weights fitted per-fold on earlier events only; "
                    "pooled scores cover every out-of-sample test row once"}


# ---------------------------------------------------------------------------
# Legacy reconstruction + read-only DB loading
# ---------------------------------------------------------------------------
_ESTA_RE = re.compile(r"estA=([0-9]*\.?[0-9]+)")
_ESTB_RE = re.compile(r"estB=([0-9]*\.?[0-9]+)")


_DISAGREE_RE = re.compile(r"disagreement=([0-9]*\.?[0-9]+)")


def reconstruct_legacy_components(signal: dict, simulations_by_game: dict | None = None,
                                  home_team_by_game: dict | None = None) -> dict:
    """Best honest reconstruction of a legacy signal's probability components.

    Returns ``{independent, estimator_a, estimator_b, source}`` on the
    signalled-side scale:

    - ``native_independent_column`` — the v2 columns already carry it.
    - ``prop_identity`` — SH-STRAT-002 props never blended; ``model_prob``
      already IS the independent simulation probability.
    - ``simulations_join`` — SH-STRAT-001: ``simulations.blended_home_win``
      (the pre-market A+B mean) from the latest simulation of the same game
      at/before the signal, flipped when the signalled YES leg is the away
      team (per the simulation notes / game home team).
    - ``reason_rounded_estA_estB`` — SH-STRAT-005-v2: mean of the ``estA=`` /
      ``estB=`` values printed (3dp) in the decision reason. Approximate;
      scored with that caveat, never presented as natively stored.
    - ``v1_algebraic_from_disagreement`` — SH-STRAT-005-v1 used the market
      complement AS estimator B, so its "model" was never market-free and
      no independent probability exists to reconstruct. What CAN be recovered
      is estimator A (the market-free margin MC): v1 stored blended
      ``p_final = w*0.5*(pA+m) + (1-w)*m`` and printed
      ``disagreement = |pA - m|`` (4dp) in the reason. The blend is a convex
      combination, so ``sign(pA-m) == sign(p_final-m)`` resolves the sign
      ambiguity, giving ``pA = m +/- disagreement`` with the reconstruction
      accepted only if the implied weight ``w`` lies in [0, 1]. The result
      is returned as ``estimator_a`` with ``independent=None`` — scoring it
      as "the v1 independent model" would mislabel a market-contaminated
      average.
    - ``unreconstructable`` — no honest path; caller must exclude the row
      from independent-vs-market headlines rather than reuse the blend.
    """
    out = {"independent": None, "estimator_a": None, "estimator_b": None,
           "source": "unreconstructable"}
    if signal.get("independent_model_prob") is not None:
        out.update({"independent": float(signal["independent_model_prob"]),
                    "estimator_a": signal.get("estimator_a_prob"),
                    "estimator_b": signal.get("estimator_b_prob"),
                    "source": "prop_identity"
                    if signal.get("prob_kind") == "prop_identity"
                    else "native_independent_column"})
        return out
    strat = str(signal.get("strategy_id") or "")
    model_prob = signal.get("model_prob")
    if "SH-STRAT-002" in strat and model_prob is not None:
        out.update({"independent": float(model_prob), "source": "prop_identity"})
        return out
    if "SH-STRAT-001" in strat and simulations_by_game:
        sim = simulations_by_game.get(signal.get("game_id") or "")
        if isinstance(sim, list):  # all sims of the game: latest at/before signal
            sig_ts = signal.get("ts")
            eligible = [s for s in sim
                        if sig_ts is None or s.get("ts") is None or float(s["ts"]) <= float(sig_ts)]
            sim = (eligible[-1] if eligible else sim[0]) if sim else None
        if sim and sim.get("blended_home_win") is not None:
            p_home = float(sim["blended_home_win"])
            # Side conversion: pipeline signals are YES on one moneyline leg.
            # sim notes record which team the YES leg backs.
            yes_team = None
            try:
                notes = json.loads(sim.get("notes") or "{}")
                yes_team = notes.get("moneyline_yes_team")
            except (TypeError, ValueError):
                pass
            home_team = (home_team_by_game or {}).get(signal.get("game_id") or "")
            side = str(signal.get("side") or "yes").lower()
            flipped = bool(yes_team and home_team and yes_team != home_team)

            def to_side(p_home_val):
                p = (1.0 - float(p_home_val)) if flipped else float(p_home_val)
                return _clip01(p if side == "yes" else 1.0 - p)

            out.update({
                "independent": to_side(p_home),
                "estimator_a": to_side(sim["estimator_a_home_win"])
                if sim.get("estimator_a_home_win") is not None else None,
                "estimator_b": to_side(sim["estimator_b_home_win"])
                if sim.get("estimator_b_home_win") is not None else None,
                "source": "simulations_join"})
            return out
    reason = str(signal.get("decision_reason") or "")
    ma, mb = _ESTA_RE.search(reason), _ESTB_RE.search(reason)
    if ma and mb:
        ea, eb = float(ma.group(1)), float(mb.group(1))
        out.update({"independent": _clip01(0.5 * (ea + eb)),
                    "estimator_a": ea, "estimator_b": eb,
                    "source": "reason_rounded_estA_estB"})
        return out
    # SH-STRAT-005-v1 algebraic estimator-A reconstruction (see docstring).
    pf = signal.get("model_prob")
    m = signal.get("market_prob")
    md = _DISAGREE_RE.search(reason)
    d_val = float(md.group(1)) if md else signal.get("_agreement_disagreement")
    if pf is not None and m is not None and d_val is not None:
        pf_f, m_f, d = float(pf), float(m), float(d_val)
        if d > 0 and abs(pf_f - m_f) > 1e-12 and abs(pf_f - m_f) <= 0.5 * d + 0.002:
            sign = 1.0 if pf_f > m_f else -1.0
            p_a = m_f + sign * d
            # implied blend weight on the v1 model average 0.5*(pA+m)
            denom = 0.5 * (p_a + m_f) - m_f
            w = (pf_f - m_f) / denom if abs(denom) > 1e-12 else None
            if 0.0 <= p_a <= 1.0 and w is not None and -0.05 <= w <= 1.05:
                out.update({"independent": None, "estimator_a": _clip01(p_a),
                            "estimator_b": None,
                            "source": "v1_algebraic_from_disagreement"})
                return out
    return out


def reconstruct_legacy_independent(signal: dict, simulations_by_game: dict | None = None,
                                   home_team_by_game: dict | None = None) -> tuple[float | None, str]:
    """``(independent_prob, source)`` — thin wrapper over the components API."""
    comp = reconstruct_legacy_components(signal, simulations_by_game, home_team_by_game)
    return comp["independent"], comp["source"]


def backfill_legacy_independent_probs(conn: sqlite3.Connection, *, dry_run: bool = False) -> dict:
    """Populate v2 probability columns on legacy signals. Explicit + idempotent.

    Only rows whose ``prob_kind`` is still a legacy marker (or NULL) are
    touched; already-classified rows are never rewritten. Each reconstructed
    value carries its provenance in ``prob_kind`` (see
    :func:`reconstruct_legacy_components`). ``blended_prob`` receives the
    legacy ``model_prob`` (the market-anchored decision probability) for
    blended strategies so nothing is lost; ``model_prob`` itself is NOT
    rewritten — the historical record stays byte-identical, and the v2
    columns are the honest read path from now on.
    """
    sig_cols = _columns(conn, "signals")
    for col in ("independent_model_prob", "blended_prob", "estimator_a_prob",
                "estimator_b_prob", "estimator_c_prob", "prob_kind"):
        if col not in sig_cols:
            raise ValueError(f"signals.{col} missing: run db.connect() migration first")
    sims_by_game: dict[str, list[dict]] = {}
    if _table_exists(conn, "simulations"):
        cols = _columns(conn, "simulations")
        if "blended_home_win" in cols:
            a_col = "estimator_a_home_win" if "estimator_a_home_win" in cols else "NULL"
            b_col = "estimator_b_home_win" if "estimator_b_home_win" in cols else "NULL"
            for r in conn.execute(
                    f"SELECT game_id, ts, blended_home_win, "
                    f"{a_col} AS estimator_a_home_win, "
                    f"{b_col} AS estimator_b_home_win, notes "
                    "FROM simulations ORDER BY ts"):
                sims_by_game.setdefault(r["game_id"], []).append(dict(r))
    home_by_game = {}
    if _table_exists(conn, "games"):
        for r in conn.execute("SELECT game_id, home_team FROM games"):
            home_by_game[r["game_id"]] = r["home_team"]
    disagreement_by_signal: dict[int, float] = {}
    if _table_exists(conn, "validation_gates"):
        for r in conn.execute(
                "SELECT signal_id, gate_name, value FROM validation_gates"):
            if str(r["gate_name"] or "").upper() in ("AGREEMENT", "ESTIMATOR_AGREEMENT"):
                try:
                    disagreement_by_signal[int(r["signal_id"])] = float(r["value"])
                except (TypeError, ValueError):
                    pass
    # "prop_identity" rows are terminal: prop signals' v1 emission stored
    # model_prob = simulated p(over) -- genuinely independent already -- and
    # the first backfill pass set independent_model_prob = model_prob. They
    # are NEVER rewritten again (reconstruct_legacy_components would return
    # the same source with independent=model_prob, so re-running would be a
    # no-op per row but noisy in counts; terminal keeps reruns at 0).
    # Blended-strategy markers are rewritten only while some component is
    # still NULL.
    rows = [dict(r) for r in conn.execute(
        "SELECT * FROM signals WHERE prob_kind IS NULL "
        "OR prob_kind='legacy_market_blended'")]
    counts: dict[str, int] = {"examined": len(rows), "updated": 0}
    for s in rows:
        s = dict(s)
        if s["id"] in disagreement_by_signal:
            s["_agreement_disagreement"] = disagreement_by_signal[s["id"]]
        comp = reconstruct_legacy_components(s, sims_by_game, home_by_game)
        counts[comp["source"]] = counts.get(comp["source"], 0) + 1
        blended = s.get("blended_prob")
        if blended is None and comp["source"] != "prop_identity":
            blended = s.get("model_prob")  # legacy model_prob = the blend
        counts["updated"] += 1
        if dry_run:
            continue
        conn.execute(
            "UPDATE signals SET independent_model_prob=?, estimator_a_prob=?, "
            "estimator_b_prob=?, blended_prob=?, prob_kind=? WHERE id=?",
            (comp["independent"],
             comp["estimator_a"] if comp["estimator_a"] is not None else s.get("estimator_a_prob"),
             comp["estimator_b"] if comp["estimator_b"] is not None else s.get("estimator_b_prob"),
             blended, comp["source"], s["id"]))
    if not dry_run:
        conn.commit()
    counts["dry_run"] = dry_run
    return counts


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()
    return row is not None


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}


def load_settled_signal_rows(db_path: str | Path) -> dict:
    """Settled signal scoring rows (read-only), with independent reconstruction.

    Outcome = the signalled side won, from ``market_resolutions`` (yes/no on
    the ticker's YES leg). Seed-synthetic tickers are excluded (they never
    settle; including them would fabricate outcomes). Probabilities are put
    on the signalled-side scale: ``y=1`` iff the backed side won, and every
    ``p_*`` is P(backed side wins) at signal time. The market probability is
    the execution-price reference stored at signal time — blended legacy
    ``model_prob`` is kept ONLY as ``p_blended_legacy``.
    """
    from .db import connect_readonly
    conn = connect_readonly(db_path)
    try:
        sig_cols = _columns(conn, "signals")
        has_indep = "independent_model_prob" in sig_cols
        has_blended = "blended_prob" in sig_cols
        extra = ""
        if has_indep:
            extra += ", s.independent_model_prob"
        if has_blended:
            extra += ", s.blended_prob"
        if "estimator_a_prob" in sig_cols:
            extra += ", s.estimator_a_prob"
        if "estimator_b_prob" in sig_cols:
            extra += ", s.estimator_b_prob"
        sigs = [dict(r) for r in conn.execute(
            f"SELECT s.id, s.ts, s.game_id, s.ticker, s.strategy_id, s.side, "
            f"s.model_prob, s.market_prob, s.price_usd, s.decision, "
            f"s.decision_reason{extra} FROM signals s ORDER BY s.id")]
        resolutions = {}
        if _table_exists(conn, "market_resolutions"):
            for r in conn.execute(
                    "SELECT ticker, result, settlement_ts FROM market_resolutions "
                    "WHERE result IN ('yes','no')"):
                resolutions[r["ticker"]] = dict(r)
        sims_by_game: dict[str, dict] = {}
        if _table_exists(conn, "simulations"):
            cols = _columns(conn, "simulations")
            bc = "blended_home_win" if "blended_home_win" in cols else None
            if bc:
                a_col = "estimator_a_home_win" if "estimator_a_home_win" in cols else "NULL"
                b_col = "estimator_b_home_win" if "estimator_b_home_win" in cols else "NULL"
                for r in conn.execute(
                        f"SELECT game_id, ts, {bc} AS blended_home_win, "
                        f"{a_col} AS estimator_a_home_win, "
                        f"{b_col} AS estimator_b_home_win, notes "
                        "FROM simulations ORDER BY ts"):
                    sims_by_game.setdefault(r["game_id"], []).append(dict(r))
        home_by_game = {}
        if _table_exists(conn, "games"):
            for r in conn.execute("SELECT game_id, home_team FROM games"):
                home_by_game[r["game_id"]] = r["home_team"]
        # AGREEMENT gate values carry |A-B| for EVERY signal (the v1 reason
        # string only prints it when a stake was taken) — the fallback
        # disagreement source for algebraic reconstruction.
        disagreement_by_signal: dict[int, float] = {}
        if _table_exists(conn, "validation_gates"):
            for r in conn.execute(
                    "SELECT signal_id, gate_name, value FROM validation_gates"):
                if str(r["gate_name"] or "").upper() in ("AGREEMENT", "ESTIMATOR_AGREEMENT"):
                    try:
                        disagreement_by_signal[int(r["signal_id"])] = float(r["value"])
                    except (TypeError, ValueError):
                        pass
    finally:
        conn.close()

    rows: list[dict] = []
    counts = {"signals": len(sigs), "seed_excluded": 0, "unresolved": 0,
              "settled": 0, "unreconstructable": 0}
    source_counts: dict[str, int] = {}
    for s in sigs:
        ticker = str(s.get("ticker") or "")
        if "-SEED-" in ticker or "SEED" in ticker.split("-"):
            counts["seed_excluded"] += 1
            continue
        res = resolutions.get(ticker)
        if not res:
            counts["unresolved"] += 1
            continue
        side = str(s.get("side") or "yes").lower()
        y = 1 if side == str(res["result"]).lower() else 0
        s = dict(s)
        if s["id"] in disagreement_by_signal:
            s["_agreement_disagreement"] = disagreement_by_signal[s["id"]]
        comp = reconstruct_legacy_components(s, sims_by_game, home_by_game)
        p_indep, src = comp["independent"], comp["source"]
        counts["settled"] += 1
        source_counts[src] = source_counts.get(src, 0) + 1
        if p_indep is None and comp["estimator_a"] is None:
            counts["unreconstructable"] += 1
        # outcome_ts: settlement timestamp when stored; else None (the
        # signal ts itself is pre-close by construction of the emit path,
        # and signal_roi's lookahead guard is the calendar-level check).
        ots = None
        if res.get("settlement_ts"):
            try:
                ots = float(res["settlement_ts"])
            except (TypeError, ValueError):
                ots = None
        rows.append({
            "signal_id": s["id"], "ticker": ticker,
            "event_id": s.get("game_id") or ticker.rsplit("-", 1)[0],
            "game_id": s.get("game_id"), "strategy_id": s.get("strategy_id"),
            "ts": None if s.get("ts") is None else float(s["ts"]),
            "outcome_ts": ots, "y": y,
            "p_independent": p_indep,
            "p_market": None if s.get("market_prob") is None else float(s["market_prob"]),
            "p_blended": (float(s["blended_prob"]) if has_blended and s.get("blended_prob") is not None
                          else (float(s["model_prob"]) if s.get("model_prob") is not None else None)),
            "p_blended_legacy": float(s["model_prob"]) if s.get("model_prob") is not None else None,
            "estimator_a": comp["estimator_a"] if comp["estimator_a"] is not None
            else (s.get("estimator_a_prob") if "estimator_a_prob" in s else None),
            "estimator_b": comp["estimator_b"] if comp["estimator_b"] is not None
            else (s.get("estimator_b_prob") if "estimator_b_prob" in s else None),
            "price_usd": s.get("price_usd"), "decision": s.get("decision"),
            "independent_source": src,
        })
    return {"rows": rows, "counts": counts, "independent_sources": source_counts}
