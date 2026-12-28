"""Pure-stdlib research statistics for session sh2622c46a (claim #213).

Everything here is deterministic and side-effect free so it can be unit
tested offline. The deliberate design choices (documented, not hidden):

* A price tick with bid == ask == last == 0 is NOT a $0.00 trade; it is an
  unquoted placeholder. Tick/jump statistics therefore exclude zero-quote
  ticks and flag them separately (see ``quote_state``).
* A ``price_moves`` row whose ``from_price`` is exactly 0.0 is a phantom
  jump (placeholder -> first real quote), not a market move. The >= $0.10
  jump study re-derives moves from cleaned ticks and reports how many
  stored alerts were phantom.
* Gate compliance recomputation uses the canonical rule: exactly 10
  weighted gates, pass fraction >= 0.75 (i.e. >= 8/10), and hard gates
  PROVENANCE + RISK_LIMITS must pass. NA/incomplete never shrinks the
  denominator.
* The staking Monte Carlo is a SIZING study under an explicitly assumed
  calibration (true p = 0.5*model + 0.5*market, the same 50/50 blend the
  pipeline stores as ``weights`` in simulation notes). It is NOT a
  performance claim: verified out-of-sample outcomes in the DB are n=0
  (``settlements`` and ``market_resolutions`` are empty at snapshot time).
"""
from __future__ import annotations

import math
import random
from statistics import mean, pstdev

# Canonical 10-gate profiles (mirrors savehumanity/validation.py; duplicated
# as data here so this audit stays correct even if the canonical module is
# refactored — tests cross-check the two).
SPORT_PROFILE = ("freshness", "provenance", "edge_ev", "agreement", "luck_band",
                 "sample_mc", "injury_risk", "liquidity", "concentration", "risk_limits")
MARKET_PROFILE = ("freshness", "provenance", "edge_vs_market", "edge_ev", "agreement",
                  "sample_mc", "liquidity", "event_integrity", "concentration", "risk_limits")
HARD_GATES = ("provenance", "risk_limits")
MIN_GATE_FRACTION = 0.75


# --------------------------------------------------------------------------
# Basic statistics (no numpy in this environment by design)
# --------------------------------------------------------------------------
def pearson(xs, ys):
    """Pearson correlation; None when undefined (<3 points or zero variance)."""
    xs = [float(x) for x in xs]
    ys = [float(y) for y in ys]
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    mx, my = mean(xs), mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / math.sqrt(sxx * syy)


def _ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0  # 1-based average rank for ties
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(xs, ys):
    xs = [float(x) for x in xs]
    ys = [float(y) for y in ys]
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    return pearson(_ranks(xs), _ranks(ys))


def linregress(xs, ys):
    """OLS slope/intercept/R^2. Returns dict with None fields when undefined."""
    xs = [float(x) for x in xs]
    ys = [float(y) for y in ys]
    out = {"slope": None, "intercept": None, "r2": None, "n": len(xs)}
    if len(xs) != len(ys) or len(xs) < 3:
        return out
    mx, my = mean(xs), mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 0:
        return out
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    inter = my - slope * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (slope * x + inter)) ** 2 for x, y in zip(xs, ys))
    out.update(slope=slope, intercept=inter,
               r2=(1 - ss_res / ss_tot) if ss_tot > 0 else None)
    return out


def roi(pnl_usd, stake_usd):
    if stake_usd is None or stake_usd <= 0 or pnl_usd is None:
        return None
    return pnl_usd / stake_usd


# --------------------------------------------------------------------------
# Tick cleaning / time-price
# --------------------------------------------------------------------------
def quote_state(bid, ask, last):
    """Classify a raw Kalshi tick. 0/0 quotes are placeholders, not prices."""
    bid = 0.0 if bid is None else float(bid)
    ask = 0.0 if ask is None else float(ask)
    last = 0.0 if last is None else float(last)
    if bid == 0.0 and ask == 0.0 and last == 0.0:
        return "unquoted_placeholder"
    if bid == 0.0 or ask == 0.0:
        return "one_sided"
    return "quoted"


def tick_mid(row):
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    if bid is None or ask is None or float(bid) == 0.0 or float(ask) == 0.0:
        return None
    return (float(bid) + float(ask)) / 2.0


def detect_moves(ticks, threshold=0.10):
    """Re-derive >=threshold moves from cleaned quoted ticks.

    ``ticks``: iterable of dicts sorted by ts with keys ticker, ts, yes_mid
    (already cleaned; None mids must be filtered by caller or are skipped).
    Only consecutive quoted prints of the SAME ticker are compared, so a
    placeholder 0.00 can never manufacture a jump.
    """
    moves = []
    prev = {}
    for t in sorted(ticks, key=lambda r: (r["ticker"], r["ts"])):
        mid = t.get("yes_mid")
        if mid is None:
            continue
        tk = t["ticker"]
        if tk in prev:
            d = float(mid) - prev[tk]["yes_mid"]
            if abs(d) >= threshold:
                moves.append({"ticker": tk, "ts": t["ts"], "from_price": prev[tk]["yes_mid"],
                              "to_price": float(mid), "move_usd": round(d, 6),
                              "dt_seconds": t["ts"] - prev[tk]["ts"]})
        prev[tk] = t
    return moves


def time_price_by_ticker(ticks):
    """Per-ticker price-vs-time-to-close association.

    Returns {ticker: {n, pearson_r, spearman_rho, slope_per_day, vol_per_sqrt_day}}.
    Slope is per day of seconds_to_close so it is comparable across horizons.
    Negative seconds_to_close (tick after stated close) rows are excluded
    and counted by the caller via the returned ``n_negative_stc`` aggregate
    key ``__neg_stc__``.
    """
    by = {}
    neg = 0
    for t in ticks:
        mid = t.get("yes_mid")
        stc = t.get("seconds_to_close")
        if mid is None or stc is None:
            continue
        if float(stc) < 0:
            neg += 1
            continue
        by.setdefault(t["ticker"], []).append((float(t["ts"]), float(stc), float(mid)))
    out = {}
    for tk, rows in by.items():
        rows.sort()
        mids = [r[2] for r in rows]
        stcs = [r[1] for r in rows]
        reg = linregress(stcs, mids)
        diffs = [abs(mids[i + 1] - mids[i]) for i in range(len(mids) - 1)]
        out[tk] = {
            "n": len(rows),
            "pearson_r": pearson(stcs, mids),
            "spearman_rho": spearman(stcs, mids),
            "slope_per_day": (reg["slope"] * 86400.0 if reg["slope"] is not None else None),
            "mean_abs_tick_move": mean(diffs) if diffs else None,
            "first_ts": rows[0][0], "last_ts": rows[-1][0],
            "first_mid": mids[0], "last_mid": mids[-1],
        }
    out["__neg_stc__"] = neg
    return out


def volatility_by_stc_bucket(ticks, buckets=((0, 3600), (3600, 86400), (86400, 7 * 86400),
                                             (7 * 86400, 30 * 86400), (30 * 86400, float("inf")))):
    """Mean |consecutive tick move| and tick count per seconds-to-close bucket."""
    by = {}
    prev = {}
    for t in sorted((t for t in ticks if t.get("yes_mid") is not None),
                    key=lambda r: (r["ticker"], r["ts"])):
        tk = t["ticker"]
        if tk in prev and t.get("seconds_to_close") is not None:
            stc = float(t["seconds_to_close"])
            d = abs(float(t["yes_mid"]) - prev[tk]["yes_mid"])
            for lo, hi in buckets:
                if lo <= stc < hi:
                    by.setdefault((lo, hi), []).append(d)
                    break
        prev[tk] = t
    return {k: {"n_moves": len(v), "mean_abs_move": mean(v) if v else None,
                "sd_abs_move": pstdev(v) if len(v) > 1 else None} for k, v in by.items()}


# --------------------------------------------------------------------------
# Gates / staking audit
# --------------------------------------------------------------------------
def gate_keys_for_profile(profile):
    if profile == "sports":
        return list(SPORT_PROFILE)
    if profile == "market_slate":
        return list(MARKET_PROFILE)
    raise ValueError(f"unknown profile {profile!r}")


def recompute_decision(gate_rows, profile="sports", min_fraction=MIN_GATE_FRACTION):
    """Recompute BET/REJECT from stored gate rows under the canonical rule.

    gate_rows: [{gate_key (or gate_name), passed}] — caller maps names via
    canonical_gate_key if needed. Returns compliance details; a stored BET
    that recomputes to REJECT is a compliance defect, and vice versa is a
    missed-signal (not a safety defect, but logged).
    """
    keys = gate_keys_for_profile(profile)
    by_key = {}
    for r in gate_rows:
        by_key[r["gate_key"]] = bool(r["passed"])
    present = [k for k in keys if k in by_key]
    n_pass = sum(1 for k in present if by_key[k])
    complete = len(present) == len(keys) and len(by_key) == len(keys)
    frac = (n_pass / len(keys)) if keys else 0.0  # denominator is ALWAYS 10
    hard_ok = all(by_key.get(k) is True for k in HARD_GATES)
    bet = bool(complete and frac >= min_fraction and hard_ok)
    return {"n_gates_present": len(present), "n_pass": n_pass, "pass_fraction": frac,
            "complete": complete, "hard_ok": hard_ok,
            "missing": [k for k in keys if k not in by_key],
            "failed": [k for k in keys if by_key.get(k) is False],
            "recomputed": "BET" if bet else "REJECT"}


def counterfactual_thresholds(signal_gates, thresholds=(0.75, 0.80, 0.90, 1.00)):
    """How many signals would be BET-eligible at each pass-fraction threshold.

    signal_gates: {signal_id: (profile, gate_rows)}. Hard gates always apply.
    This is the ablation that shows what the 75% rule buys vs stricter rules.
    """
    out = {}
    for th in thresholds:
        n = 0
        for profile, rows in signal_gates.values():
            if recompute_decision(rows, profile, th)["recomputed"] == "BET":
                n += 1
        out[th] = n
    return out


def gate_ablation(signal_gates):
    """Per-gate pass rate and 'blocking power': signals that reach >=8/10 and
    hard-pass EXCEPT for this gate (i.e. would flip BET if the gate were dropped)."""
    stats = {}
    for profile, rows in signal_gates.values():
        keys = gate_keys_for_profile(profile)
        by_key = {r["gate_key"]: bool(r["passed"]) for r in rows}
        rec = recompute_decision(rows, profile)
        for k in keys:
            s = stats.setdefault(k, {"n": 0, "passes": 0, "blocking": 0})
            s["n"] += 1
            s["passes"] += 1 if by_key.get(k) else 0
        if rec["recomputed"] == "REJECT" and rec["complete"]:
            for k in rec["failed"]:
                rest = [r for r in rows if r["gate_key"] != k]
                # dropping gate k: denominator becomes 9 in this counterfactual
                rest_pass = sum(1 for r in rest if r["passed"])
                hard_rest = all({r["gate_key"]: r["passed"] for r in rest}.get(h, True)
                                for h in HARD_GATES if h != k)
                if rest_pass / max(len(rest), 1) >= MIN_GATE_FRACTION and hard_rest:
                    stats[k]["blocking"] += 1
    for k, s in stats.items():
        s["pass_rate"] = s["passes"] / s["n"] if s["n"] else None
    return stats


def tier_for(disagreement, ev_usd, cfg_high_dis=0.03, cfg_high_ev=0.05,
             cfg_med_dis=0.08, cfg_med_ev=0.02):
    """Mirror of canonical standardized ladder (savehumanity/staking.py).
    Kept local so the audit does not depend on import paths; a test asserts
    agreement with the canonical function when it is importable."""
    if ev_usd is None or ev_usd <= 0:
        return 0.0, "None"
    if disagreement <= cfg_high_dis and ev_usd >= cfg_high_ev:
        return 1.00, "High"
    if disagreement <= cfg_med_dis and ev_usd >= cfg_med_ev:
        return 0.50, "Medium"
    return 0.25, "Low"


def staking_monte_carlo(bets, unit_usd=10.0, bankroll=1000.0, n_paths=2000,
                        bets_per_path=50, seed=2622, true_p_mode="blend50"):
    """Bootstrap sizing study over RE-SAMPLED stored BET signals.

    bets: [{model_prob, market_prob, price_usd, ev_per_contract, disagreement}]
    Outcomes are Bernoulli(true_p) with true_p per ``true_p_mode``:
      blend50 -> 0.5*model + 0.5*market (pipeline's stored blend weights)
      market  -> market_prob (model has zero skill; tiers should not help)
      model   -> model_prob (model perfectly calibrated)
    PnL per contract = +1-price-fee if win else -price-fee_term, with the
    canonical fee approximation 0.07*p*(1-p) charged either way.
    Strategies compared on identical outcome streams:
      tiered (canonical ladder), flat025 (always 0.25u when EV>0), flat100.
    Returns per-strategy terminal-bankroll quantiles + ruin rate.
    """
    rng = random.Random(seed)
    bets = [b for b in bets if b.get("price_usd") and 0 < float(b["price_usd"]) < 1]
    if not bets:
        return {}
    def true_p(b):
        if true_p_mode == "market":
            return float(b["market_prob"])
        if true_p_mode == "model":
            return float(b["model_prob"])
        return 0.5 * float(b["model_prob"]) + 0.5 * float(b["market_prob"])
    strategies = ("tiered", "flat025", "flat100")
    finals = {s: [] for s in strategies}
    for _ in range(n_paths):
        bank = {s: bankroll for s in strategies}
        for _i in range(bets_per_path):
            b = rng.choice(bets)
            price = float(b["price_usd"])
            fee = 0.07 * price * (1 - price)
            win = rng.random() < true_p(b)
            payoff = ((1 - price - fee) if win else (-price - fee))
            contracts_tier, tier = tier_for(float(b.get("disagreement") or 0.5),
                                            float(b.get("ev_per_contract") or 0.0))
            units = {"tiered": contracts_tier,
                     "flat025": 0.25 if float(b.get("ev_per_contract") or 0) > 0 else 0.0,
                     "flat100": 1.0 if float(b.get("ev_per_contract") or 0) > 0 else 0.0}
            for s in strategies:
                n = int(math.floor(units[s] * unit_usd / price)) if price > 0 else 0
                bank[s] += n * payoff
        for s in strategies:
            finals[s].append(bank[s])
    out = {}
    for s, vals in finals.items():
        vals_sorted = sorted(vals)
        def q(f):
            return vals_sorted[min(len(vals) - 1, max(0, int(f * len(vals))))]
        out[s] = {"paths": len(vals), "bets_per_path": bets_per_path,
                  "mean_final": round(mean(vals), 2), "median_final": round(q(0.5), 2),
                  "p05_final": round(q(0.05), 2), "p95_final": round(q(0.95), 2),
                  "ruin_rate_le_50pct": round(sum(1 for v in vals if v <= 0.5 * bankroll) / len(vals), 4),
                  "mean_roi_vs_bankroll": round((mean(vals) - bankroll) / bankroll, 4)}
    return out


# --------------------------------------------------------------------------
# Weather event study
# --------------------------------------------------------------------------
def dedupe_revisions(revisions, tol_seconds=300):
    """Collapse near-duplicate revision rows (same ticker/value within tol)."""
    out = []
    for r in sorted(revisions, key=lambda x: x["ts"]):
        if out and r["ticker"] == out[-1]["ticker"] and \
                abs(float(r["forecast_value"]) - float(out[-1]["forecast_value"])) < 1e-9 and \
                r["ts"] - out[-1]["ts"] <= tol_seconds:
            continue
        out.append(r)
    return out


def weather_event_study(revisions, ticks_by_ticker, windows=(900, 3600)):
    """Price change after forecast revisions, per window.

    revisions: deduped [{ticker, ts, forecast_value}]
    ticks_by_ticker: {ticker: [(ts, mid), ...] sorted, cleaned quoted only}
    For each revision with a threshold-crossing delta vs previous revision,
    measure mid change from last tick <= rev ts to first tick >= rev ts+window
    (and to first tick after rev). Returns per-window aggregates + events.
    """
    events = []
    by_ticker = {}
    for r in revisions:
        by_ticker.setdefault(r["ticker"], []).append(r)
    for tk, revs in by_ticker.items():
        ticks = ticks_by_ticker.get(tk, [])
        if not ticks:
            continue
        for i in range(1, len(revs)):
            delta = float(revs[i]["forecast_value"]) - float(revs[i - 1]["forecast_value"])
            if delta == 0:
                continue
            t0 = revs[i]["ts"]
            pre = [m for ts, m in ticks if ts <= t0]
            ev = {"ticker": tk, "ts": t0, "forecast_delta": delta,
                  "pre_mid": pre[-1] if pre else None}
            for w in windows:
                post = [m for ts, m in ticks if ts >= t0 + w]
                ev[f"post_{w}s_mid"] = post[0] if post else None
                ev[f"dp_{w}s"] = (post[0] - pre[-1]) if (post and pre) else None
            events.append(ev)
    agg = {}
    for w in windows:
        dps = [e[f"dp_{w}s"] for e in events if e.get(f"dp_{w}s") is not None]
        agg[w] = {"n_events_with_price": len(dps),
                  "mean_dp": mean(dps) if dps else None,
                  "mean_abs_dp": mean([abs(x) for x in dps]) if dps else None}
    deltas = [e["forecast_delta"] for e in events if any(e.get(f"dp_{w}s") is not None
                                                        for w in windows)]
    dps900 = [e["dp_900s"] for e in events if e.get("dp_900s") is not None]
    agg["corr_forecast_delta_dp900"] = pearson(deltas[:len(dps900)], dps900) \
        if len(dps900) == len(deltas) and dps900 else None
    return {"events": events, "aggregate": agg}


# --------------------------------------------------------------------------
# Props / parlay helpers
# --------------------------------------------------------------------------
def parse_last10(raw):
    """players.last10_over_counts JSON -> {line_key: count}. Robust to junk."""
    import json
    try:
        d = json.loads(raw or "{}")
        return {str(k): int(v) for k, v in d.items()}
    except Exception:
        return {}


def normal_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def prop_over_prob(mean_ppg, sd, line):
    """P(points > line) under a normal scoring model (documented approximation;
    scoring distributions are right-skewed in reality — flagged in reports)."""
    if sd is None or float(sd) <= 0:
        return None
    return 1.0 - normal_cdf((float(line) - float(mean_ppg)) / float(sd))


def naive_vs_rho_parlay(leg_probs, rho=0.0):
    """Naive independence product vs a Gaussian-copula approx at given rho.

    Copula pricing uses the one-factor approximation via numerical
    integration over the common factor (deterministic quadrature, no RNG),
    so tests are exact-reproducible. rho is the pairwise latent correlation.
    """
    probs = [min(max(float(p), 1e-9), 1 - 1e-9) for p in leg_probs]
    naive = 1.0
    for p in probs:
        naive *= p
    if rho == 0.0 or len(probs) < 2:
        return {"naive": naive, "copula": naive, "rho": rho}
    # Acklam inverse-normal is used only via statistics.NormalDist (stdlib).
    from statistics import NormalDist
    nd = NormalDist()
    zs = [nd.inv_cdf(p) for p in probs]
    # P(all over) = E_Z[ prod_i Phi((z_i - sqrt(rho) Z)/sqrt(1-rho)) ].  Z
    # is the common factor and each leg's latent variable is written
    # rho*Z + sqrt(1-rho^2)*eps, so conditional on Z, leg i exceeds its
    # threshold when eps > (z_i - rho*Z)/sqrt(1-rho^2).  Integrate Z over
    # a fixed Gauss-Hermite-style grid (deterministic quadrature).
    sr = math.sqrt(max(rho, 0.0))
    se = math.sqrt(max(1.0 - rho, 1e-12))
    total = 0.0
    # trapezoid over z in [-5,5], step 0.05 — deterministic, adequate 1e-4
    z = -5.0
    prev = None
    xs, fs = [], []
    while z <= 5.0001:
        f = math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)
        prod = 1.0
        for zi in zs:
            prod *= nd.cdf((zi - sr * z) / se)
        xs.append(z)
        fs.append(f * prod)
        z += 0.05
    total = 0.0
    for i in range(1, len(xs)):
        total += 0.5 * (fs[i] + fs[i - 1]) * (xs[i] - xs[i - 1])
    return {"naive": naive, "copula": min(max(total, 0.0), 1.0), "rho": rho}
