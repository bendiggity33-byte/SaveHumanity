"""Pre-registered analysis of settled Kalshi DEMO markets (issue #280, session arena/04453c81).

Implements ``strategies_prereg/PREREG_sh04453c81_settled_gate_sweep.json`` exactly as frozen.
Read-only: consumes ``data/settled_history/*`` written by ``settled_history__sh04453c81`` and
writes one JSON result plus one Markdown report.  No network, no credentials, no orders.

Design (see the spec for the authoritative wording):
* Universe: settled binary markets with a decided result and a two-sided entry quote at
  the horizon.  Chronological split by close time: first 60% TRAIN, last 40% TEST.
* Strategies S0-S3 use executable prices (buy YES at ask, buy NO at 1 - bid), 1 contract each,
  gross of fees.  S3's calibration bins are fitted on TRAIN only.
* Gates G1-G4 are cumulative (k = 0..4).  TEST is the single out-of-sample result.
* Verdict per (strategy, k): SUPPORTED only if the Bonferroni-adjusted bootstrap lower
  bound > 0, n_test >= 200, and the mean is positive in both halves of TEST.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import sys
from collections import defaultdict
from datetime import datetime, timezone

from .settled_history__sh04453c81 import (
    ENTRIES_PATH, MARKETS_PATH, _read_gz_jsonl, utc_now_iso,
)

PREREG_PATH = os.path.join("strategies_prereg", "PREREG_sh04453c81_settled_gate_sweep.json")
RESULT_JSON = os.path.join("data", "settled_history", "analysis__sh04453c81.json")
REPORT_MD = os.path.join("reports", "SETTLED_GATE_SWEEP__sh04453c81.md")

PRIMARY_HORIZON = 60
SECONDARY_HORIZONS = (15, 1440)
TRAIN_FRACTION = 0.6
BOOTSTRAP_N = 2000
SEED = 20261228
CAL_MIN_N = 30
CAL_EDGE = 0.05
LONG_LO, LONG_HI = 0.03, 0.15
FAV_LO, FAV_HI = 0.85, 0.97
SPREAD_MAX = 0.04
PRICE_LO, PRICE_HI = 0.05, 0.95
MIN_N_SUPPORTED = 200
STRATEGIES = ("S0_always_yes_control", "S1_longshot_fade", "S2_favorite_follow", "S3_calibration_gap")
GATE_LEVELS = (0, 1, 2, 3, 4)
N_CONFIGS = len(STRATEGIES) * len(GATE_LEVELS)  # 20 -> Bonferroni denominator
ALPHA = 0.05
Z_95 = 1.959963984540054


def _eps(x: float) -> float:
    return x + 1e-9


def wilson(k: int, n: int, z: float = Z_95):
    if n == 0:
        return (None, None)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def load_universe(root: str = ".", horizon_min: int = PRIMARY_HORIZON):
    """Return (records, exclusions) for one horizon. Records are chronological by close time."""
    markets = {r["ticker"]: r for r in _read_gz_jsonl(os.path.join(root, MARKETS_PATH))}
    entries = _read_gz_jsonl(os.path.join(root, ENTRIES_PATH))
    # Keep the LAST attempt per (ticker, horizon) so a re-run supersedes an earlier failure.
    latest = {}
    for e in entries:
        if e.get("horizon_min") == horizon_min:
            latest[e["ticker"]] = e
    exclusions: dict = defaultdict(int)
    records = []
    for ticker, e in latest.items():
        m = markets.get(ticker)
        if m is None:
            exclusions["market_missing_from_snapshot"] += 1
            continue
        if m.get("result") not in ("yes", "no"):
            exclusions["result_not_yes_no"] += 1
            continue
        life = (m.get("close_epoch") or 0) - (m.get("open_epoch") or 0)
        if life < 2 * horizon_min * 60:
            exclusions["market_life_under_2x_horizon"] += 1
            continue
        if e.get("status") != "ok" or not e.get("entry"):
            exclusions[f"entry:{e.get('reason') or e.get('status')}"] += 1
            continue
        ent = e["entry"]
        bid, ask = ent["yes_bid"], ent["yes_ask"]
        if not (0 < bid <= ask < 1):
            exclusions["not_two_sided_at_entry"] += 1
            continue
        records.append({
            "ticker": ticker, "category": m.get("category") or "unknown",
            "close_epoch": m["close_epoch"], "open_epoch": m["open_epoch"],
            "yes": m["result"] == "yes", "yes_bid": bid, "yes_ask": ask,
            "yes_mid": (bid + ask) / 2.0, "volume": m.get("volume") or 0.0,
            "entry_end_ts": ent["end_ts"], "candle_period_min": e.get("candle_period_min"),
            "sampler": e.get("sampler_version") or "v1_recent_first",
        })
    records.sort(key=lambda r: (r["close_epoch"], r["ticker"]))
    return records, dict(sorted(exclusions.items()))


def split_train_test(records):
    cut = int(math.floor(len(records) * TRAIN_FRACTION))
    return records[:cut], records[cut:]


def fit_calibration(train):
    """10 equal-width bins on yes_mid -> empirical TRAIN YES rate.

    A bin with fewer than CAL_MIN_N train markets pools outward (alternating neighbours,
    nearest first) until the pooled group reaches CAL_MIN_N; the group rate is used for every
    bin in it.  If the whole train set cannot reach CAL_MIN_N the bin has no rate (None).
    """
    counts = [0] * 10
    yes = [0] * 10
    for r in train:
        b = min(int(r["yes_mid"] * 10), 9)
        counts[b] += 1
        yes[b] += 1 if r["yes"] else 0
    q = [None] * 10
    for i in range(10):
        if counts[i] >= CAL_MIN_N:
            q[i] = yes[i] / counts[i]
            continue
        group = [i]
        n, k = counts[i], yes[i]
        step = 1
        while n < CAL_MIN_N and (i - step >= 0 or i + step <= 9):
            for j in (i - step, i + step):
                if 0 <= j <= 9 and n < CAL_MIN_N:
                    group.append(j)
                    n += counts[j]
                    k += yes[j]
            step += 1
        q[i] = (k / n) if n >= CAL_MIN_N else None
    return q, counts


def _bin(mid: float) -> int:
    return min(int(mid * 10), 9)


def gates_pass(r, cost: float, horizon_min: int, k: int) -> bool:
    if k >= 1 and not (r["yes_ask"] - r["yes_bid"] <= _eps(SPREAD_MAX)):   # G1 liquid book
        return False
    if k >= 2 and not (r["volume"] > 0):                                    # G2 traded market
        return False
    if k >= 3 and not (PRICE_LO <= cost <= PRICE_HI):                       # G3 price band
        return False
    if k >= 4 and not (r["entry_end_ts"] - r["open_epoch"] >= 2 * horizon_min * 60):  # G4 life
        return False
    return True


def propose(strategy: str, r, q):
    """Return (side, cost) or None. Executable prices only."""
    if strategy == "S0_always_yes_control":
        return ("YES", r["yes_ask"])
    if strategy == "S1_longshot_fade":
        if LONG_LO <= r["yes_mid"] <= LONG_HI:
            return ("NO", 1.0 - r["yes_bid"])
        return None
    if strategy == "S2_favorite_follow":
        if FAV_LO <= r["yes_mid"] <= FAV_HI:
            return ("YES", r["yes_ask"])
        return None
    if strategy == "S3_calibration_gap":
        qb = q[_bin(r["yes_mid"])]
        if qb is None:
            return None
        if qb - r["yes_ask"] >= CAL_EDGE - 1e-12:
            return ("YES", r["yes_ask"])
        if r["yes_bid"] - qb >= CAL_EDGE - 1e-12:  # (1 - q) - (1 - bid) >= edge
            return ("NO", 1.0 - r["yes_bid"])
        return None
    raise ValueError(strategy)


def trades_for(records, strategy: str, k: int, horizon_min: int, q):
    out = []
    for r in records:
        p = propose(strategy, r, q)
        if p is None:
            continue
        side, cost = p
        if cost <= 0:
            continue
        if not gates_pass(r, cost, horizon_min, k):
            continue
        win = (side == "YES" and r["yes"]) or (side == "NO" and not r["yes"])
        payout = 1.0 if win else 0.0
        out.append({"ticker": r["ticker"], "category": r["category"], "close_epoch": r["close_epoch"],
                    "side": side, "cost": cost, "win": win, "net": payout - cost,
                    "ret": (payout - cost) / cost})
    return out


def bootstrap_means(values, seed: int = SEED, n_boot: int | None = None):
    """Sorted bootstrap distribution of the mean (seeded, reproducible)."""
    n_boot = BOOTSTRAP_N if n_boot is None else n_boot
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(n_boot):
        means.append(sum(rng.choices(values, k=n)) / n)
    means.sort()
    return means


def _quantile(sorted_means, q: float):
    idx = min(len(sorted_means) - 1, max(0, int(math.floor(q * len(sorted_means)))))
    return sorted_means[idx]


def summarise(trades, horizon_min: int, with_ci: bool = True):
    n = len(trades)
    if n == 0:
        return {"n": 0}
    wins = sum(1 for t in trades if t["win"])
    rets = [t["ret"] for t in trades]
    nets = [t["net"] for t in trades]
    mean_ret = sum(rets) / n
    if with_ci:
        boot = bootstrap_means(rets)
        lo95, hi95 = _quantile(boot, 0.025), _quantile(boot, 0.975)
        # Two-sided Bonferroni over N_CONFIGS: level 1 - alpha/N, lower tail = (alpha/N)/2.
        bonf_lo = _quantile(boot, (ALPHA / N_CONFIGS) / 2)
    else:
        lo95 = hi95 = bonf_lo = None
    cum, peak, mdd = 0.0, 0.0, 0.0
    for x in sorted(trades, key=lambda t: (t["close_epoch"], t["ticker"])):
        cum += x["net"]
        peak = max(peak, cum)
        mdd = min(mdd, cum - peak)
    by_cat = defaultdict(list)
    for t in trades:
        by_cat[t["category"]].append(t["ret"])
    wlo, whi = wilson(wins, n)
    return {
        "n": n, "wins": wins, "win_rate": wins / n, "win_rate_ci95": [wlo, whi],
        "mean_return": mean_ret, "mean_return_ci95": [lo95, hi95],
        "mean_return_ci_bonferroni_lower": bonf_lo,
        "net_pnl_per_contract_total": sum(nets), "mean_net_per_contract": sum(nets) / n,
        "max_drawdown_per_contract": mdd,
        "break_even_fee_per_contract": sum(nets) / n,  # fee that would zero the gross edge (<=0 means no edge pre-fee)
        "mean_cost": sum(t["cost"] for t in trades) / n,
        "by_category": {c: {"n": len(v), "mean_return": sum(v) / len(v)} for c, v in sorted(by_cat.items())},
        "horizon_min": horizon_min,
    }


def halves(trades):
    ordered = sorted(trades, key=lambda t: (t["close_epoch"], t["ticker"]))
    mid = len(ordered) // 2
    a, b = ordered[:mid], ordered[mid:]
    mean = lambda xs: (sum(t["ret"] for t in xs) / len(xs)) if xs else None  # noqa: E731
    return mean(a), mean(b)


def calibration_report(records):
    bins = []
    for i in range(10):
        bucket = [r for r in records if _bin(r["yes_mid"]) == i]
        n = len(bucket)
        yes = sum(1 for r in bucket if r["yes"])
        mean_mid = (sum(r["yes_mid"] for r in bucket) / n) if n else None
        lo, hi = wilson(yes, n)
        flag = None
        if n and lo is not None:
            if mean_mid < lo:
                flag = "yes_rate_above_CI"
            elif mean_mid > hi:
                flag = "yes_rate_below_CI"
        bins.append({"bin": f"[{i/10:.1f},{(i+1)/10:.1f})", "n": n,
                     "mean_mid": mean_mid, "yes_rate": (yes / n) if n else None,
                     "yes_rate_ci95": [lo, hi], "flag": flag})
    brier = (sum((r["yes_mid"] - (1.0 if r["yes"] else 0.0)) ** 2 for r in records) / len(records)) if records else None
    brier_base = (sum((0.5 - (1.0 if r["yes"] else 0.0)) ** 2 for r in records) / len(records)) if records else None
    lb = [r for r in records if LONG_LO <= r["yes_mid"] <= LONG_HI]
    lb_yes = sum(1 for r in lb if r["yes"])
    lb_mid = (sum(r["yes_mid"] for r in lb) / len(lb)) if lb else None
    return {"n": len(records), "brier_entry_mid": brier, "brier_naive_0p5": brier_base,
            "bins": bins,
            "longshot_band": {"lo": LONG_LO, "hi": LONG_HI, "n": len(lb),
                              "yes_rate": (lb_yes / len(lb)) if lb else None,
                              "yes_rate_ci95": list(wilson(lb_yes, len(lb))),
                              "mean_mid": lb_mid}}


def base_rates(root: str = ".", top_series: int = 20) -> dict:
    """Descriptive YES base rates of TRADED, decided settled markets (snapshot = traded rows only)."""
    rows = [r for r in _read_gz_jsonl(os.path.join(root, MARKETS_PATH))
            if r.get("result") in ("yes", "no") and (r.get("volume") or 0) > 0]

    def table(key, limit=None):
        agg = defaultdict(lambda: [0, 0])
        for r in rows:
            k = r.get(key) or "unknown"
            agg[k][0] += 1
            agg[k][1] += 1 if r["result"] == "yes" else 0
        items = sorted(agg.items(), key=lambda kv: (-kv[1][0], kv[0]))
        if limit:
            items = items[:limit]
        out = []
        for k, (n, y) in items:
            lo, hi = wilson(y, n)
            out.append({"key": k, "n": n, "yes": y, "yes_rate": y / n, "ci95": [lo, hi]})
        return out

    return {"n_traded_decided": len(rows), "by_category": table("category"),
            "by_series_top": table("series_ticker", top_series)}


def hypothesis_status(result: dict) -> list[str]:
    """Plain-language status of H1-H5, computed from the frozen tests (no free-text judgement)."""
    p = result["horizons"][str(PRIMARY_HORIZON)]
    out = []
    cal = p["calibration_all"]
    flagged = [b["bin"] for b in cal["bins"] if b["flag"]]
    out.append("- **H1 calibration (entry mids inside Wilson CIs):** "
               + ("REJECTED in " + str(len(flagged)) + " bin(s): " + ", ".join(flagged) if flagged
                  else "not rejected (every bin contains its mean mid)")
               + ". Bins with a flag are listed in §2.")
    lb = cal["longshot_band"]
    if lb["yes_rate_ci95"][0] is None:
        out.append("- **H2 longshot overpricing:** no data.")
    else:
        inside = lb["yes_rate_ci95"][0] <= lb["mean_mid"] <= lb["yes_rate_ci95"][1]
        out.append("- **H2 longshot overpricing (YES resolves less often than priced in [0.03, 0.15]):** "
                   + ("NOT established" if inside else "ESTABLISHED")
                   + f" — YES rate {_fmt(lb['yes_rate'])} vs mean mid {_fmt(lb['mean_mid'])}, "
                   + f"CI [{_fmt(lb['yes_rate_ci95'][0])}, {_fmt(lb['yes_rate_ci95'][1])}], n={lb['n']}.")
    briers = {h: result["horizons"][str(h)]["calibration_all"]["brier_entry_mid"] for h in (15, 60, 1440)}
    ordered = all(v is not None for v in briers.values()) and briers[15] < briers[60] < briers[1440]
    out.append("- **H3 horizon (Brier 15m < 60m < 1440m):** "
               + ("consistent with the ordering" if ordered else "NOT consistent with the predicted ordering")
               + " (descriptive: universes differ) — "
               + ", ".join(f"{h}m {_fmt(briers[h])}" for h in (15, 60, 1440)) + ".")
    mono = result["h4_gate_monotonicity"]
    nd = [k for k, v in mono.items() if v["non_decreasing"]]
    out.append("- **H4 gate count (test mean non-decreasing in k):** non-decreasing for "
               + (", ".join(nd) if nd else "no strategy") + "; the other strategies are not monotone in k.")
    s0 = p["sweep"]["S0_always_yes_control"]["0"]["test"]
    ci = s0.get("mean_return_ci95") or [None, None]
    if ci[0] is None:
        out.append("- **H5 base rate (control at zero EV):** no data.")
    else:
        verdict = ("REJECTED — the control's 95% CI excludes zero"
                   if (ci[1] < 0 or ci[0] > 0) else "not rejected")
        out.append(f"- **H5 base rate (always-YES control has zero mean return):** {verdict}; "
                   f"mean {_fmt(s0.get('mean_return'))}, CI [{_fmt(ci[0])}, {_fmt(ci[1])}], n={s0.get('n')}.")
    return out


def run_analysis(root: str = ".") -> dict:
    result = {"generated_at": utc_now_iso(), "prereg": PREREG_PATH,
              "base_rates_traded": base_rates(root),
              "horizons": {}, "verdicts": []}
    try:
        with open(os.path.join(root, PREREG_PATH), "rb") as fh:
            result["prereg_file_sha256"] = hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        result["prereg_file_sha256"] = None

    for horizon in (PRIMARY_HORIZON,) + SECONDARY_HORIZONS:
        records, exclusions = load_universe(root, horizon)
        train, test = split_train_test(records)
        q, train_counts = fit_calibration(train)
        by_sampler: dict = defaultdict(int)
        for r in records:
            by_sampler[r["sampler"]] += 1
        block = {"universe_n": len(records), "exclusions": exclusions,
                 "universe_by_sampler": dict(sorted(by_sampler.items())),
                 "train_n": len(train), "test_n": len(test),
                 "train_period": _period(train), "test_period": _period(test),
                 "calibration_train_bins": {"counts": train_counts, "q": q},
                 "calibration_all": calibration_report(records),
                 "sweep": {}}
        for s in STRATEGIES:
            block["sweep"][s] = {}
            for k in GATE_LEVELS:
                tr_trades = trades_for(train, s, k, horizon, q)
                te_trades = trades_for(test, s, k, horizon, q)
                h1, h2 = halves(te_trades)
                summ_te = summarise(te_trades, horizon)
                block["sweep"][s][str(k)] = {
                    "train": summarise(tr_trades, horizon, with_ci=False),
                    "test": summ_te,
                    "test_half_means": [h1, h2],
                }
                if horizon == PRIMARY_HORIZON:
                    ok_n = summ_te.get("n", 0) >= MIN_N_SUPPORTED
                    lb = summ_te.get("mean_return_ci_bonferroni_lower")
                    pos_halves = (h1 is not None and h2 is not None and h1 > 0 and h2 > 0)
                    supported = bool(ok_n and lb is not None and lb > 0 and pos_halves)
                    result["verdicts"].append({
                        "strategy": s, "gates_k": k, "n_test": summ_te.get("n", 0),
                        "mean_return_test": summ_te.get("mean_return"),
                        "bonferroni_lower": lb, "half_means": [h1, h2],
                        "verdict": "SUPPORTED" if supported else "NOT SUPPORTED"})
        result["horizons"][str(horizon)] = block

    mono = {}
    primary = result["horizons"][str(PRIMARY_HORIZON)]["sweep"]
    for s in STRATEGIES:
        seq = [primary[s][str(k)]["test"].get("mean_return") for k in GATE_LEVELS]
        vals = [v for v in seq if v is not None]
        mono[s] = {"test_mean_by_k": seq,
                   "non_decreasing": (all(vals[i + 1] >= vals[i] for i in range(len(vals) - 1))
                                      if len(vals) == len(seq) else None)}
    result["h4_gate_monotonicity"] = mono
    return result


def _period(records):
    if not records:
        return None
    a = datetime.fromtimestamp(records[0]["close_epoch"], tz=timezone.utc).date().isoformat()
    b = datetime.fromtimestamp(records[-1]["close_epoch"], tz=timezone.utc).date().isoformat()
    return [a, b]


def _fmt(x, pct=False, nd=4):
    if x is None:
        return "–"
    if pct:
        return f"{x*100:.1f}%"
    return f"{x:.{nd}f}"


def render_report(result: dict) -> str:
    L = []
    add = L.append
    add("# Settled-market gate sweep — pre-registered analysis (issue #280)")
    add("")
    add(f"_Generated {result['generated_at']} · prereg `{PREREG_PATH}` (file sha256 `{result.get('prereg_file_sha256')}`)_")
    add("")
    add("**Venue:** Kalshi DEMO public market data only (GET). **Stake:** 1 contract per trade, gross of fees. "
        "**Split:** chronological 60/40 by close time; TEST is the single out-of-sample result.")
    add("")
    p = result["horizons"][str(PRIMARY_HORIZON)]
    add("## 1. Data coverage (primary horizon 60 min)")
    add("")
    add(f"- Universe (settled binary, decided, two-sided entry quote, life ≥ 2× horizon): **{p['universe_n']}** markets")
    add(f"- TRAIN n={p['train_n']} ({p['train_period']}) · TEST n={p['test_n']} ({p['test_period']})")
    add(f"- Universe by sampler version: `{json.dumps(p.get('universe_by_sampler', {}), sort_keys=True)}` (v1 = recent-first, v2 = volume-first; see addendum)")
    add(f"- Exclusions: `{json.dumps(p['exclusions'], sort_keys=True)}`")
    add("")
    br = result.get("base_rates_traded", {})
    add("### Base rates of traded settled markets (descriptive, not a strategy)")
    add("")
    add(f"Decided, traded (volume > 0) settled markets persisted in the snapshot: **{br.get('n_traded_decided', 0)}**. "
        "Untraded markets are counted in the run log, not here.")
    add("")
    add("| Category | n | YES | YES rate | 95% Wilson CI |")
    add("|---|---:|---:|---:|---|")
    for row in br.get("by_category", []):
        lo, hi = row["ci95"]
        add(f"| {row['key']} | {row['n']} | {row['yes']} | {_fmt(row['yes_rate'])} | [{_fmt(lo)}, {_fmt(hi)}] |")
    add("")
    add("Top series by traded count:")
    add("")
    add("| Series | n | YES rate | 95% Wilson CI |")
    add("|---|---:|---:|---|")
    for row in br.get("by_series_top", []):
        lo, hi = row["ci95"]
        add(f"| {row['key']} | {row['n']} | {_fmt(row['yes_rate'])} | [{_fmt(lo)}, {_fmt(hi)}] |")
    add("")
    add("## 2. Calibration of entry mids (H1, H3)")
    add("")
    cal = p["calibration_all"]
    add(f"- Brier(entry mid) = **{_fmt(cal['brier_entry_mid'])}** vs naive 0.5 baseline {_fmt(cal['brier_naive_0p5'])} (n={cal['n']})")
    add("")
    add("| Bin | n | mean mid | YES rate | 95% Wilson CI | flag |")
    add("|---|---:|---:|---:|---|---|")
    for b in cal["bins"]:
        ci = b["yes_rate_ci95"]
        ci_s = f"[{_fmt(ci[0])}, {_fmt(ci[1])}]" if ci[0] is not None else "–"
        add(f"| {b['bin']} | {b['n']} | {_fmt(b['mean_mid'])} | {_fmt(b['yes_rate'])} | {ci_s} | {b['flag'] or ''} |")
    lb = cal["longshot_band"]
    add("")
    add(f"- Longshot band [{lb['lo']:.2f}, {lb['hi']:.2f}] (H2): n={lb['n']}, YES rate {_fmt(lb['yes_rate'])} "
        f"vs mean mid {_fmt(lb['mean_mid'])}, Wilson CI {_fmt(lb['yes_rate_ci95'][0])}–{_fmt(lb['yes_rate_ci95'][1])}")
    add("")
    add("### Horizon comparison (H3)")
    add("")
    add("| Horizon (min) | universe n | Brier(entry mid) | naive 0.5 |")
    add("|---:|---:|---:|---:|")
    for h in (15, 60, 1440):
        b = result["horizons"][str(h)]["calibration_all"]
        add(f"| {h} | {b['n']} | {_fmt(b['brier_entry_mid'])} | {_fmt(b['brier_naive_0p5'])} |")
    add("")
    add("_Caveat: horizons use different universes (different life and two-sided requirements), so H3 is descriptive._")
    add("")
    add("## 3. Verdicts (primary horizon, TEST, 20 configurations)")
    add("")
    add("SUPPORTED requires: bootstrap lower bound at the Bonferroni level (α/20) > 0, n_test ≥ 200, mean > 0 in both TEST halves.")
    add("")
    add("| Strategy | Gates k | n test | mean return | Bonferroni lower | half means | verdict |")
    add("|---|---:|---:|---:|---:|---|---|")
    for v in result["verdicts"]:
        hm = v["half_means"]
        add(f"| {v['strategy']} | {v['gates_k']} | {v['n_test']} | {_fmt(v['mean_return_test'])} | "
            f"{_fmt(v['bonferroni_lower'])} | {_fmt(hm[0])} / {_fmt(hm[1])} | **{v['verdict']}** |")
    add("")
    n_sup = sum(1 for v in result["verdicts"] if v["verdict"] == "SUPPORTED")
    add(f"**Supported configurations: {n_sup} of {len(result['verdicts'])}.**")
    add("")
    add("> **Read with the robustness note.** The SUPPORTED label above is the frozen, mechanical result. "
        "Post-hoc diagnostics (`reports/SETTLED_ROBUSTNESS__sh04453c81.md`, not part of the verdict) show that the "
        "S1 TEST result covers two calendar days, is 99.7% Sports, and has a negative TRAIN mean net. Treat it as "
        "fragile and **not promoted**. Gates G2 (volume>0) and G4 (life ≥2× horizon) are already enforced by the "
        "universe filter, so k=2 duplicates k=1 and k=4 duplicates k=3. The gate-count sweep therefore has three "
        "distinct configurations (k=0, 1, 3).")
    add("")
    add("## 4. Sweep detail (primary horizon)")
    add("")
    add("| Strategy | k | TRAIN n | TRAIN mean | TEST n | TEST win rate | TEST mean return | 95% CI | net/contract | max DD/contract | break-even fee/contract |")
    add("|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|")
    for s in STRATEGIES:
        for k in GATE_LEVELS:
            cell = p["sweep"][s][str(k)]
            tr, te = cell["train"], cell["test"]
            ci = te.get("mean_return_ci95") or [None, None]
            ci_s = f"[{_fmt(ci[0])}, {_fmt(ci[1])}]" if ci[0] is not None else "–"
            add(f"| {s} | {k} | {tr.get('n', 0)} | {_fmt(tr.get('mean_return'))} | {te.get('n', 0)} | "
                f"{_fmt(te.get('win_rate'), pct=True)} | {_fmt(te.get('mean_return'))} | {ci_s} | "
                f"{_fmt(te.get('mean_net_per_contract'))} | {_fmt(te.get('max_drawdown_per_contract'))} | "
                f"{_fmt(te.get('break_even_fee_per_contract'))} |")
    add("")
    add("## 5. H4 gate monotonicity (descriptive, TEST mean return by k = 0..4)")
    add("")
    for s, m in result["h4_gate_monotonicity"].items():
        seq = ", ".join(_fmt(x) for x in m["test_mean_by_k"])
        add(f"- {s}: [{seq}] · non-decreasing: **{m['non_decreasing']}**")
    add("")
    add("## 6. Hypotheses status (computed from the tests above)")
    add("")
    for line in hypothesis_status(result):
        add(line)
    add("")
    add("## 7. Limitations (pre-registered, plus data-run notes)")
    add("")
    add("- DEMO venue only; results describe the DEMO book, not production Kalshi.")
    add("- Fees excluded. Read `break_even_fee_per_contract` and `mean_net_per_contract`, not an assumed fee. "
        "The two columns are equal by definition (a flat 1-contract gross edge: the break-even fee is the mean net), so the break-even column is redundant, not an independent result.")
    add("- Bootstrap intervals resample trades i.i.d. Trades that close together share outcomes, so these intervals are too narrow. Day-clustered intervals are in the robustness report (not estimable with 2 TEST days).")
    add("- The pre-registered gate sweep is not independent across gates (G2 and G4 are non-binding given the universe filter). Fixing this needs a new pre-registration, so the frozen code is not changed here.")
    add("- `mean_return` is (payout − cost)/cost, which is unbounded for cheap contracts. Cells with a very low entry cost (no price floor below k=3) can show very large ratios (e.g. the S3 TRAIN cell). Compare cells on net per contract and drawdown too.")
    add("- Candle granularity differs by market life (1-minute vs 60-minute); see `candle_period_min` in the entries file.")
    add("- Sampling: v1 (recent-first, archived as run 52245687336) then v2 (volume-first, addendum). The universe pools both; §1 reports the split by sampler version. A v2 result describes the high-volume segment, not thin markets.")
    add("- The snapshot keeps traded rows only; untraded markets are counted in the run log (`run_listed_*`), not in these tables.")
    add("- Listing caps (1,000 market pages and 1,000 event pages) may still truncate the listing. The flags are in the run log.")
    add("- Zero-volume markets are not candle-sampled (they have no quotes and would be excluded at the entry rule anyway).")
    add("- No strategy in this file is a recommendation. Results are research evidence only.")
    add("")
    return "\n".join(L) + "\n"


def write_outputs(result: dict, root: str = "."):
    jpath = os.path.join(root, RESULT_JSON)
    rpath = os.path.join(root, REPORT_MD)
    os.makedirs(os.path.dirname(jpath), exist_ok=True)
    os.makedirs(os.path.dirname(rpath), exist_ok=True)
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
        fh.write("\n")
    with open(rpath, "w", encoding="utf-8") as fh:
        fh.write(render_report(result))
    return jpath, rpath


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Pre-registered settled-market gate sweep (read-only).")
    p.add_argument("--root", default=".")
    args = p.parse_args(argv)
    result = run_analysis(args.root)
    jpath, rpath = write_outputs(result, args.root)
    print(json.dumps({"json": jpath, "report": rpath,
                      "primary_universe_n": result["horizons"][str(PRIMARY_HORIZON)]["universe_n"],
                      "supported": sum(1 for v in result["verdicts"] if v["verdict"] == "SUPPORTED")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
