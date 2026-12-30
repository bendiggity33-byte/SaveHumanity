"""Event-clustered statistics for repeated-signal research.

Why this module exists
----------------------
A Kalshi game produces several markets (both teams' moneyline, totals, props),
and the pipeline re-evaluates every market on every cycle. The stored signal
table therefore contains many rows that describe the SAME underlying event
(the same game outcome). Treating each row as an independent Bernoulli trial
inflates ``n``, shrinks standard errors and manufactures significance.

Example from the canonical DB (2026-12-30 audit, finding F5): 351 stored
signals refer to 85 distinct tickers and 43 distinct games.

Conventions (all deliberate, all documented in the functions below)
-------------------------------------------------------------------
* **Event key** — the Kalshi ``event_ticker`` (e.g. ``KXNBAGAME-26DEC25PHILAL``),
  which groups both sides of one game. Falls back to dropping the last
  ``-SEGMENT`` of the market ticker, then to the raw ticker.
* **Scoring unit** — one observation per *market* (ticker): the FIRST recorded
  signal for that market. Using the first avoids selecting the best-looking
  re-evaluation after the fact.
* **Clustering** — inference is done on *events*: per-event PnL totals feed a
  t-test; bootstrap resamples whole events, never individual signals.
* **Determinism** — every bootstrap uses a fixed seed, so a reader who reruns
  the code on the same rows gets the same interval to the last digit.

Nothing here touches the database. Callers pass plain dict rows.
"""
from __future__ import annotations

import math
import random
from collections import OrderedDict
from typing import Callable, Iterable, Sequence

BOOTSTRAP_RESAMPLES = 2000
BOOTSTRAP_SEED = 20261230
Z95 = 1.959963984540054


# ---------------------------------------------------------------------------
# keys
# ---------------------------------------------------------------------------
def event_key_from_ticker(ticker: str | None) -> str:
    """Event key derived purely from a market ticker.

    ``KXNBAGAME-26DEC25PHILAL-LAL`` -> ``KXNBAGAME-26DEC25PHILAL`` (both sides of
    the same game share it). A ticker with no ``-`` is its own event.
    """
    if not ticker:
        return "UNKNOWN"
    t = str(ticker).strip()
    if t.count("-") >= 2:
        return t.rsplit("-", 1)[0]
    return t


def event_key(row: dict) -> str:
    """Preferred event key for a row: explicit ``event_ticker``, then ticker."""
    ev = row.get("event_ticker")
    if ev:
        return str(ev)
    return event_key_from_ticker(row.get("ticker"))


# ---------------------------------------------------------------------------
# primitive helpers
# ---------------------------------------------------------------------------
def _mean(xs: Sequence[float]) -> float:
    return sum(xs) / len(xs)


def _sample_sd(xs: Sequence[float]) -> float | None:
    n = len(xs)
    if n < 2:
        return None
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta (modified Lentz, Numerical Recipes 6.4)."""
    fpmin = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > fpmin else fpmin)
    h = d
    for m in range(1, 400):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > fpmin else fpmin)
        c = 1.0 + aa / (c if abs(c) > fpmin else fpmin)
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > fpmin else fpmin)
        c = 1.0 + aa / (c if abs(c) > fpmin else fpmin)
        de = d * c
        h *= de
        if abs(de - 1.0) < 3e-14:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    bt = math.exp(lbt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t_stat: float | None, df: int) -> float | None:
    """Exact two-sided Student-t p-value: P(|T_df| >= |t|) = I_{df/(df+t^2)}(df/2, 1/2).

    Used instead of the normal approximation because event counts are small
    (often < 30); the normal tail understates the p-value there.
    """
    if t_stat is None or df is None or df < 1:
        return None
    x = df / (df + float(t_stat) ** 2)
    p = min(1.0, max(0.0, _betai(df / 2.0, 0.5, x)))
    return float(f"{p:.6g}")  # significant digits: tiny p-values must not round to 0.0


def two_sided_p_normal(t_stat: float | None) -> float | None:
    """Two-sided normal-approximation p-value (kept for reference; prefer t_two_sided_p)."""
    if t_stat is None:
        return None
    return round(math.erfc(abs(t_stat) / math.sqrt(2.0)), 6)


def wilson_interval(k: int, n: int, z: float = Z95) -> tuple[float | None, float | None]:
    if n <= 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)


def _percentile(sorted_xs: Sequence[float], q: float) -> float:
    """Linear-interpolation percentile on an already sorted list (q in [0,1])."""
    if not sorted_xs:
        raise ValueError("empty")
    pos = q * (len(sorted_xs) - 1)
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sorted_xs[lo]
    return sorted_xs[lo] + (sorted_xs[hi] - sorted_xs[lo]) * (pos - lo)


# ---------------------------------------------------------------------------
# clustering
# ---------------------------------------------------------------------------
def group_by_event(rows: Iterable[dict],
                   key: Callable[[dict], str] = event_key) -> "OrderedDict[str, list[dict]]":
    out: "OrderedDict[str, list[dict]]" = OrderedDict()
    for r in rows:
        out.setdefault(str(key(r)), []).append(r)
    return out


def first_per_market(rows: Iterable[dict], order_key: str = "ts",
                     market_key: str = "ticker") -> list[dict]:
    """One row per market: the earliest recorded signal for that market.

    Ties are broken by ``id`` so the choice is reproducible.
    """
    ordered = sorted(rows, key=lambda r: (float(r.get(order_key) or 0.0), r.get("id") or 0))
    seen: set[str] = set()
    out = []
    for r in ordered:
        m = str(r.get(market_key))
        if m in seen:
            continue
        seen.add(m)
        out.append(r)
    return out


def count_unique(rows: Iterable[dict], key: Callable[[dict], str] = event_key) -> dict:
    """Signal count vs. market count vs. event count — the three numbers a
    reader needs to judge how much independent information a sample holds."""
    rows = list(rows)
    return {
        "signals": len(rows),
        "unique_markets": len({str(r.get("ticker")) for r in rows}),
        "unique_events": len({str(key(r)) for r in rows}),
    }


# ---------------------------------------------------------------------------
# event-clustered ROI
# ---------------------------------------------------------------------------
def _event_totals(groups: "OrderedDict[str, list[dict]]") -> list[tuple[str, float, float, int]]:
    out = []
    for ev, rs in groups.items():
        pnl = sum(float(r["pnl_usd"]) for r in rs)
        stake = sum(float(r["stake_usd"]) for r in rs)
        out.append((ev, pnl, stake, len(rs)))
    return out


def clustered_roi(rows: Iterable[dict], key: Callable[[dict], str] = event_key,
                  resamples: int = BOOTSTRAP_RESAMPLES,
                  seed: int = BOOTSTRAP_SEED) -> dict:
    """ROI and its uncertainty with signals clustered by event.

    Requires resolved rows carrying ``pnl_usd`` and ``stake_usd`` (the same
    contract used by ``signal_roi``).

    * ``t_stat`` / ``p_value``: t-test on per-EVENT net PnL (mean vs 0). Each
      event is one observation, so 30 repeated signals on one game count once.
    * ``roi_ci95``: percentile bootstrap that resamples whole events. ROI is
      ``sum(pnl)/sum(stake)`` over the resampled events.
    * ``naive_p_value``: the signal-level p-value that ignores clustering, kept
      only so the inflation can be shown side by side.
    * p-values are exact Student-t (df = clusters - 1), not normal approximations.
    """
    rows = list(rows)
    n_sig = len(rows)
    groups = group_by_event(rows, key)
    evs = _event_totals(groups)
    n_ev = len(evs)
    empty = {"signals": n_sig, "unique_events": n_ev, "roi": None, "roi_ci95": [None, None],
             "pnl_usd": None, "stake_usd": None, "t_stat": None, "p_value": None,
             "naive_p_value": None, "signals_per_event": None, "bootstrap_resamples": 0,
             "seed": seed}
    if n_sig == 0:
        return empty

    pnl_total = sum(float(r["pnl_usd"]) for r in rows)
    stake_total = sum(float(r["stake_usd"]) for r in rows)
    roi = pnl_total / stake_total if stake_total > 0 else None

    ev_pnl = [e[1] for e in evs]
    sd_ev = _sample_sd(ev_pnl)
    t_ev = (_mean(ev_pnl) / (sd_ev / math.sqrt(n_ev))) if (sd_ev and sd_ev > 0) else None

    sig_pnl = [float(r["pnl_usd"]) for r in rows]
    sd_sig = _sample_sd(sig_pnl)
    t_naive = (_mean(sig_pnl) / (sd_sig / math.sqrt(n_sig))) if (sd_sig and sd_sig > 0) else None

    lo = hi = None
    if n_ev >= 2 and stake_total > 0 and resamples > 0:
        rng = random.Random(seed)
        stats_out = []
        for _ in range(resamples):
            p = s = 0.0
            for _ in range(n_ev):
                _, ep, es, _ = evs[rng.randrange(n_ev)]
                p += ep
                s += es
            if s > 0:
                stats_out.append(p / s)
        if stats_out:
            stats_out.sort()
            lo = round(_percentile(stats_out, 0.025), 4)
            hi = round(_percentile(stats_out, 0.975), 4)

    return {
        "signals": n_sig,
        "unique_events": n_ev,
        "signals_per_event": round(n_sig / n_ev, 2),
        "pnl_usd": round(pnl_total, 6),
        "stake_usd": round(stake_total, 6),
        "roi": round(roi, 4) if roi is not None else None,
        "roi_ci95": [lo, hi],
        "t_stat": round(t_ev, 3) if t_ev is not None else None,
        "p_value": t_two_sided_p(t_ev, n_ev - 1),
        "df": n_ev - 1,
        "naive_p_value": t_two_sided_p(t_naive, n_sig - 1),
        "bootstrap_resamples": resamples if lo is not None else 0,
        "seed": seed,
    }


# ---------------------------------------------------------------------------
# probability scoring with clustered uncertainty
# ---------------------------------------------------------------------------
def _clip(p: float) -> float:
    return min(max(float(p), 1e-6), 1 - 1e-6)


def brier(p: float, y: int) -> float:
    return (float(p) - y) ** 2


def log_loss_one(p: float, y: int) -> float:
    q = _clip(p)
    return -(y * math.log(q) + (1 - y) * math.log(1 - q))


def score_paired(rows: Sequence[dict], p_a_key: str, p_b_key: str, y_key: str,
                 key: Callable[[dict], str] = event_key,
                 resamples: int = BOOTSTRAP_RESAMPLES,
                 seed: int = BOOTSTRAP_SEED) -> dict:
    """Compare two probability forecasts on the SAME outcomes and rows.

    Reports Brier and log-loss for A and B, accuracy, and the paired
    difference (A minus B; negative = A better) with a 95% percentile
    bootstrap interval that resamples events. A forecast-skill claim is only
    supported when that interval excludes zero.
    """
    usable = [r for r in rows
              if r.get(p_a_key) is not None and r.get(p_b_key) is not None and r.get(y_key) is not None]
    n = len(usable)
    groups = group_by_event(usable, key)
    n_ev = len(groups)
    empty = {"n_markets": n, "unique_events": n_ev, "brier_a": None, "brier_b": None,
             "logloss_a": None, "logloss_b": None, "accuracy_a": None, "accuracy_b": None,
             "brier_diff_a_minus_b": None, "brier_diff_ci95": [None, None],
             "logloss_diff_a_minus_b": None, "logloss_diff_ci95": [None, None],
             "bootstrap_resamples": 0, "seed": seed}
    if n == 0:
        return empty

    def per_row(r):
        y = int(r[y_key])
        pa, pb = float(r[p_a_key]), float(r[p_b_key])
        return (brier(pa, y), brier(pb, y), log_loss_one(pa, y), log_loss_one(pb, y),
                1.0 if (pa >= 0.5) == (y == 1) else 0.0,
                1.0 if (pb >= 0.5) == (y == 1) else 0.0)

    ev_items = []
    for ev, rs in groups.items():
        sums = [0.0] * 6
        for r in rs:
            vals = per_row(r)
            for i, v in enumerate(vals):
                sums[i] += v
        ev_items.append((sums, len(rs)))

    tot = [0.0] * 6
    for sums, c in ev_items:
        for i in range(6):
            tot[i] += sums[i]
    m = [t / n for t in tot]
    d_brier = [s[0] - s[1] for s, _ in ev_items]
    d_ll = [s[2] - s[3] for s, _ in ev_items]

    lo_b = hi_b = lo_l = hi_l = None
    if n_ev >= 2 and resamples > 0:
        rng = random.Random(seed)
        bs, ls = [], []
        for _ in range(resamples):
            sb = sl = 0.0
            cnt = 0
            for _ in range(n_ev):
                j = rng.randrange(n_ev)
                sums, c = ev_items[j]
                sb += sums[0] - sums[1]
                sl += sums[2] - sums[3]
                cnt += c
            bs.append(sb / cnt)
            ls.append(sl / cnt)
        bs.sort()
        ls.sort()
        lo_b, hi_b = round(_percentile(bs, 0.025), 5), round(_percentile(bs, 0.975), 5)
        lo_l, hi_l = round(_percentile(ls, 0.025), 5), round(_percentile(ls, 0.975), 5)

    _ = (d_brier, d_ll)  # per-event differences retained for transparency in callers
    return {
        "n_markets": n,
        "unique_events": n_ev,
        "brier_a": round(m[0], 5), "brier_b": round(m[1], 5),
        "logloss_a": round(m[2], 5), "logloss_b": round(m[3], 5),
        "accuracy_a": round(m[4], 4), "accuracy_b": round(m[5], 4),
        "brier_diff_a_minus_b": round(m[0] - m[1], 5),
        "brier_diff_ci95": [lo_b, hi_b],
        "logloss_diff_a_minus_b": round(m[2] - m[3], 5),
        "logloss_diff_ci95": [lo_l, hi_l],
        "bootstrap_resamples": resamples if lo_b is not None else 0,
        "seed": seed,
    }


def calibration_bins(rows: Sequence[dict], p_key: str, y_key: str, bins: int = 5) -> list[dict]:
    """Reliability table. Bins are equal-width on [0,1]; ``n`` counts markets."""
    out = []
    usable = [r for r in rows if r.get(p_key) is not None and r.get(y_key) is not None]
    for i in range(bins):
        lo, hi = i / bins, (i + 1) / bins
        sel = [r for r in usable
               if lo <= float(r[p_key]) < hi or (i == bins - 1 and float(r[p_key]) == 1.0)]
        if not sel:
            continue
        mp = _mean([float(r[p_key]) for r in sel])
        ob = _mean([float(r[y_key]) for r in sel])
        out.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": len(sel),
                    "mean_pred": round(mp, 4), "observed": round(ob, 4),
                    "gap": round(ob - mp, 4)})
    return out


def expected_calibration_error(bins: Sequence[dict]) -> float | None:
    n = sum(b["n"] for b in bins)
    if n == 0:
        return None
    return round(sum(b["n"] / n * abs(b["gap"]) for b in bins), 5)


def describe_sample(n_events: int, min_events: int = 30) -> str:
    """Plain-English evidence tier, based on UNIQUE EVENTS not signals."""
    if n_events <= 0:
        return "NO DATA"
    if n_events < 10:
        return "NO EVIDENCE (fewer than 10 unique events)"
    if n_events < min_events:
        return f"DIRECTIONAL ONLY ({n_events} unique events < {min_events})"
    return f"TESTABLE ({n_events} unique events)"


# ---------------------------------------------------------------------------
# one-position-per-event counterfactuals
# ---------------------------------------------------------------------------
def one_position_per_event(rows: Iterable[dict], rule: str = "first",
                           key: Callable[[dict], str] = event_key) -> list[dict]:
    """Collapse each event to ONE signal, using only information known at signal time.

    * ``first``        – the earliest recorded signal on the event.
    * ``max_edge``     – the signal with the largest ex-ante edge
      ``model_prob - price_usd`` (both fields are stored when the signal is made).
      The outcome is never used to choose.

    This is a counterfactual policy evaluation. It does not describe trades that
    were placed.
    """
    groups = group_by_event(rows, key)
    out = []
    for _, rs in groups.items():
        if rule == "first":
            pick = min(rs, key=lambda r: (float(r.get("ts") or 0.0), r.get("id") or 0))
        elif rule == "max_edge":
            def edge(r):
                mp = r.get("model_prob")
                pr = r.get("price_usd")
                if mp is None or pr is None:
                    return -math.inf
                return float(mp) - float(pr)
            pick = max(rs, key=lambda r: (edge(r), -(r.get("id") or 0)))
        else:
            raise ValueError(f"unknown rule {rule!r}")
        out.append(pick)
    return out
