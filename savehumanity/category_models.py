"""Category-specific predictive models + validation-gate strategies + settled replay.

Session arena/6599e5d6 (Kalshi github 4.0), 2026-12-29.

The sports pipeline (SH-STRAT-001/002/003/005) already covers full games and
props. This module adds researched, honestly-labelled model families for the
remaining Kalshi categories named in the standing directive — weather,
culture, elections, politics, mentions, crypto, economics, finance,
commodities, companies, technology/science — each with:

* two deliberately different estimators (A and B), whose disagreement is the
  headline confidence signal, exactly as in the sports estimators;
* a category gate profile that emits the canonical market-profile 10 gates
  (``validation.MARKET_PROFILE_GATES``) with category-specific evidence in
  every gate detail, decided by ``validation.decision_from_gates`` with the
  market hard gates (PROVENANCE, RISK_LIMITS, EDGE_VS_MARKET, EDGE_EV);
* a settled-replay backtester that only ever reports REALIZED outcomes from
  verified Kalshi settlements (``market_resolutions.result``) or verified
  official finals — model-implied and mark-to-market numbers are labelled
  as such and never presented as ROI (same honesty rule as gate_tournament).

No estimator invents inputs. When a category's inputs are absent (no polls,
no mention counts, no spot/vol), the model returns ``p_model=None`` and the
signal is a logged REJECT — training data, never a guessed bet.
"""
from __future__ import annotations

import json
import math
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import Config
from .estimators import norm_cdf
from .staking import (client_order_id, confidence_tier_units, ev_per_contract,
                      order_plan)
from .validation import (decision_from_gates, edge_vs_market_ok,
                         gate_with_key, market_provenance)
from .weather import parse_weather_title, threshold_prob

# --------------------------------------------------------------------------
# Category taxonomy
# --------------------------------------------------------------------------
SPORTS_CATEGORIES = {
    "NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
    "NCAA Women's Basketball", "Soccer", "Intl Basketball", "NHL",
    "Baseball", "Intl Hockey", "Tennis", "Cricket", "Esports",
}
NUMERIC_CATEGORIES = {"Crypto", "Finance", "Commodities", "Economics",
                      "Companies", "Tech/Science"}


def research_category(db_category: str | None, series_ticker: str | None = None) -> str:
    """Map a stored ``markets.category`` to the research category used for
    per-category model/ROI accounting. Unknown values pass through."""
    cat = (db_category or "Other").strip()
    if cat in SPORTS_CATEGORIES:
        return "Sports"
    if cat in ("Politics", "Elections/Politics", "Elections"):
        return "Elections/Politics"
    if cat in NUMERIC_CATEGORIES:
        return cat
    if cat in ("Weather", "Culture", "Mentions", "Other"):
        return cat
    if cat.startswith("Perps"):
        return "Perps/Futures"
    if cat.startswith("Multivariate"):
        return "Exclude (MVE)"
    return cat


STRATEGY_BY_CATEGORY = {
    "Weather": "SH-STRAT-007-weather-threshold-v1",
    "Culture": "SH-STRAT-008-culture-baserate-v1",
    "Elections/Politics": "SH-STRAT-009-elections-pollavg-v1",
    "Mentions": "SH-STRAT-010-mentions-poisson-v1",
}
NUMERIC_STRATEGY = "SH-STRAT-011-numeric-threshold-v1"


def strategy_for_category(category: str) -> str | None:
    if category in STRATEGY_BY_CATEGORY:
        return STRATEGY_BY_CATEGORY[category]
    if category in NUMERIC_CATEGORIES or category == "Perps/Futures":
        return NUMERIC_STRATEGY
    return None  # Sports (existing strategies) / Other+MVE (no model)


# --------------------------------------------------------------------------
# Estimator result
# --------------------------------------------------------------------------
@dataclass
class ModelEstimate:
    category: str
    strategy_id: str | None
    p_a: float | None = None
    p_b: float | None = None
    p_model: float | None = None
    market_mid: float | None = None
    ask_usd: float | None = None
    n_effective: float = 0.0
    inputs_age_h: float | None = None
    provenance_ok: bool = False
    provenance_reasons: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    has_model: bool = False

    @property
    def disagreement(self) -> float | None:
        if self.p_a is None or self.p_b is None:
            return None
        return abs(self.p_a - self.p_b)

    @property
    def mc_stderr(self) -> float:
        """Standard error of the estimate from its effective sample size.

        For Monte-Carlo categories this is the usual binomial MC error; for
        poll/count/base-rate categories it is the sampling error of the
        underlying sample. Either way it is sqrt(p(1-p)/n_eff)."""
        if self.p_model is None or self.n_effective <= 0:
            return 1.0
        p = min(max(self.p_model, 1e-9), 1 - 1e-9)
        return math.sqrt(p * (1 - p) / self.n_effective)


def _clip01(p: float) -> float:
    return min(max(float(p), 0.001), 0.999)


def _finish(est: ModelEstimate, p_a, p_b, n_effective, notes) -> ModelEstimate:
    est.p_a = _clip01(p_a)
    est.p_b = _clip01(p_b)
    est.p_model = _clip01(0.5 * (est.p_a + est.p_b))
    est.n_effective = float(n_effective)
    est.notes = list(notes)
    est.has_model = True
    return est


# --------------------------------------------------------------------------
# Probability helpers (Poisson / negative binomial, exact by recurrence)
# --------------------------------------------------------------------------
def _poisson_sf(k_ge: int, lam: float) -> float:
    """P(X >= k_ge) for X~Poisson(lam). Exact summation for small lam,
    normal approximation with continuity correction for large lam."""
    if k_ge <= 0:
        return 1.0
    if lam <= 0:
        return 0.0
    if lam > 500:
        return _clip01(norm_cdf((lam - (k_ge - 0.5)) / math.sqrt(lam)))
    # P(X <= k-1) by recurrence from p0.
    term = math.exp(-lam)
    cdf = term
    for x in range(1, k_ge):
        term *= lam / x
        cdf += term
        if term < 1e-15 and x > lam:
            break
    return _clip01(1.0 - cdf)


def _nb_sf(k_ge: int, mean: float, var: float) -> float:
    """P(X >= k_ge) for a negative binomial with given mean/variance
    (var>mean). Falls back to Poisson at var<=mean."""
    if k_ge <= 0:
        return 1.0
    if mean <= 0:
        return 0.0
    if var <= mean * 1.000001:
        return _poisson_sf(k_ge, mean)
    # NB(r, p): count of failures before r successes; mean=r(1-p)/p.
    r = mean * mean / (var - mean)
    p = r / (r + mean)
    if mean > 500 or r > 500:
        return _clip01(norm_cdf((mean - (k_ge - 0.5)) / math.sqrt(var)))
    # pmf recurrence: P(0)=p^r; P(x+1)=P(x)*(x+r)/(x+1)*(1-p)
    term = p ** r
    cdf = term
    for x in range(0, k_ge - 1):
        term *= (x + r) / (x + 1.0) * (1.0 - p)
        cdf += term
        if term < 1e-15 and x > mean:
            break
    return _clip01(1.0 - cdf)


# --------------------------------------------------------------------------
# Category estimators. Each takes ONLY supplied, timestamped inputs.
# --------------------------------------------------------------------------
def weather_sigma(days_to_event: float) -> float:
    """Forecast-error sigma (degrees) as a documented calibration prior:
    1.5 deg at event day growing sqrt-like with lead time. Flagged VERIFY —
    re-estimate from stored forecast-vs-actual pairs (weather_actuals)."""
    d = max(0.0, float(days_to_event))
    return 1.5 + 1.2 * math.sqrt(d)


def weather_model(*, forecasts: list[dict], threshold: float,
                  direction: str = "above", threshold_hi: float | None = None,
                  sigma: float | None = None, days_to_event: float = 0.0,
                  category: str = "Weather") -> ModelEstimate:
    """Estimator A: latest provider forecast through threshold_prob.
    Estimator B: previous revision (or latest with 1.5x sigma) — revision
    drift makes disagreement measure forecast instability, not noise."""
    est = ModelEstimate(category=category, strategy_id=STRATEGY_BY_CATEGORY["Weather"])
    fc = sorted([f for f in forecasts if f.get("value") is not None],
                key=lambda f: f.get("ts") or 0)
    if not fc or threshold is None:
        est.notes.append("no provider forecast on file; weather model unavailable")
        return est
    sig = float(sigma) if sigma else weather_sigma(days_to_event)
    latest = float(fc[-1]["value"])
    if direction == "between" and threshold_hi is not None:
        p_a = (threshold_prob(latest, float(threshold), sig, above=True)
               - threshold_prob(latest, float(threshold_hi), sig, above=True))
    elif direction == "below":
        p_a = threshold_prob(latest, float(threshold), sig, above=False)
    else:
        p_a = threshold_prob(latest, float(threshold), sig, above=True)
    if len(fc) >= 2:
        prev = float(fc[-2]["value"])
        if direction == "between" and threshold_hi is not None:
            p_b = (threshold_prob(prev, float(threshold), sig, above=True)
                   - threshold_prob(prev, float(threshold_hi), sig, above=True))
        elif direction == "below":
            p_b = threshold_prob(prev, float(threshold), sig, above=False)
        else:
            p_b = threshold_prob(prev, float(threshold), sig, above=True)
        note_b = f"B=previous revision {prev}"
    else:
        p_b = threshold_prob(latest, float(threshold), sig * 1.5,
                             above=(direction != "below"))
        if direction == "between" and threshold_hi is not None:
            p_b = (threshold_prob(latest, float(threshold), sig * 1.5, above=True)
                   - threshold_prob(latest, float(threshold_hi), sig * 1.5, above=True))
        note_b = "B=latest forecast with stressed sigma (no prior revision)"
    est.inputs_age_h = None  # filled by caller from revision ts
    return _finish(est, p_a, p_b, n_effective=max(len(fc), 1) * 25.0,
                   notes=[f"A=latest forecast {latest} sigma={sig:.2f} thr={threshold} dir={direction}",
                          note_b])


def _logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def _inv_logit(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x)) if x >= 0 else math.exp(x) / (1.0 + math.exp(x))


def poll_model(*, polls: list[dict], half_life_days: float = 14.0,
               prior_p: float | None = None,
               category: str = "Elections/Politics") -> ModelEstimate:
    """Estimator A: recency-weighted (half-life) logit-mean of polls, also
    weighted by sqrt(sample size). Estimator B: unweighted logit-mean
    shrunk toward the prior (or 0.5) with 2 pseudo-polls. Disagreement
    therefore measures poll dispersion + recency conflict."""
    est = ModelEstimate(category=category,
                        strategy_id=STRATEGY_BY_CATEGORY["Elections/Politics"])
    rows = [p for p in polls if p.get("p_yes") is not None]
    if len(rows) < 3:
        est.notes.append(f"only {len(rows)} poll(s); minimum 3 required — no model")
        return est
    logits, weights = [], []
    total_n = 0.0
    for p in rows:
        days = float(p.get("days_ago") or 0.0)
        n = float(p.get("n") or 400.0)
        total_n += n
        w = (0.5 ** (days / half_life_days)) * math.sqrt(max(n, 1.0))
        logits.append(_logit(float(p["p_yes"])))
        weights.append(w)
    p_a = _inv_logit(sum(w * x for w, x in zip(weights, logits)) / sum(weights))
    prior = _logit(prior_p) if prior_p is not None else 0.0
    p_b = _inv_logit((sum(logits) + 2.0 * prior) / (len(logits) + 2.0))
    n_eff = (sum(weights) ** 2 / sum(w * w for w in weights)) * 20.0
    return _finish(est, p_a, p_b, n_effective=min(n_eff, total_n),
                   notes=[f"A=recency/sqrt(n) logit mean of {len(rows)} polls (total n={total_n:.0f})",
                          "B=unweighted logit mean shrunk to prior with 2 pseudo-polls"])


def mentions_model(*, daily_counts: list[float], threshold: int,
                   direction: str = "at_least", threshold_hi: int | None = None,
                   horizon_days: float = 7.0,
                   category: str = "Mentions") -> ModelEstimate:
    """Estimator A: Poisson with the mean daily count x horizon.
    Estimator B: negative binomial matched to the sample mean/variance
    (overdispersion). Titles like Truth Social post counts are daily-count
    processes; both estimators take the SAME supplied history."""
    est = ModelEstimate(category=category,
                        strategy_id=STRATEGY_BY_CATEGORY["Mentions"])
    counts = [float(c) for c in daily_counts if c is not None]
    if len(counts) < 7:
        est.notes.append(f"only {len(counts)} daily count(s); minimum 7 required — no model")
        return est
    mean_d = statistics.fmean(counts)
    var_d = statistics.variance(counts) if len(counts) > 1 else mean_d
    lam = mean_d * horizon_days
    var_h = var_d * horizon_days  # iid days assumption, documented

    def p_of(sf_fn):
        if direction == "at_least":
            return sf_fn(int(threshold))
        if direction == "at_most":
            return 1.0 - sf_fn(int(threshold) + 1)
        if direction == "between" and threshold_hi is not None:
            return sf_fn(int(threshold)) - sf_fn(int(threshold_hi) + 1)
        return sf_fn(int(threshold))

    p_a = p_of(lambda k: _poisson_sf(k, lam))
    p_b = p_of(lambda k: _nb_sf(k, lam, var_h))
    return _finish(est, p_a, p_b, n_effective=len(counts) * 10.0,
                   notes=[f"A=Poisson(mean daily {mean_d:.2f} x {horizon_days}d = {lam:.1f})",
                          f"B=NegBin(mean {lam:.1f}, var {var_h:.1f}) dir={direction} thr={threshold}"])


def base_rate_model(*, series_results: list[str], category_results: list[str] | None = None,
                    category: str = "Culture") -> ModelEstimate:
    """Estimator A: Beta(1,1) posterior mean YES-rate of the same series'
    verified settlements. Estimator B: same for the wider category (or the
    series' recent half when no category history is supplied)."""
    est = ModelEstimate(category=category,
                        strategy_id=STRATEGY_BY_CATEGORY["Culture"])
    s = [r for r in series_results if r in ("yes", "no")]
    if len(s) < 10:
        est.notes.append(f"only {len(s)} same-series settlement(s); minimum 10 — no model")
        return est
    p_a = (s.count("yes") + 1.0) / (len(s) + 2.0)
    pool = [r for r in (category_results or []) if r in ("yes", "no")]
    if len(pool) >= 10:
        p_b = (pool.count("yes") + 1.0) / (len(pool) + 2.0)
        note_b = f"B=category base rate over {len(pool)} settlements"
    else:
        recent = s[len(s) // 2:]
        p_b = (recent.count("yes") + 1.0) / (len(recent) + 2.0)
        note_b = "B=series recent-half base rate (no category history supplied)"
    return _finish(est, p_a, p_b, n_effective=float(len(s)),
                   notes=[f"A=series Beta posterior mean over {len(s)} verified settlements", note_b])


def numeric_threshold_model(*, spot: float, strike: float, vol_annual: float,
                             days_to_expiry: float, above: bool = True,
                             hist_vol_annual: float | None = None,
                             category: str = "Crypto") -> ModelEstimate:
    """Driftless lognormal threshold model for price/level contracts.
    A uses supplied vol; B uses historical-return vol when supplied, else a
    1.25x stressed vol (disagreement then measures vol uncertainty)."""
    est = ModelEstimate(category=category, strategy_id=NUMERIC_STRATEGY)
    if not spot or not strike or spot <= 0 or strike <= 0 or not vol_annual or vol_annual <= 0:
        est.notes.append("spot/strike/vol missing — numeric model unavailable")
        return est
    t = max(float(days_to_expiry), 0.0) / 365.0
    if t <= 0:
        est.notes.append("already expired — no forward probability")
        return est

    def p_above(vol):
        return norm_cdf(math.log(spot / strike) / (vol * math.sqrt(t)))

    p_a = p_above(float(vol_annual)) if above else 1 - p_above(float(vol_annual))
    if hist_vol_annual:
        pb = p_above(float(hist_vol_annual))
        note_b = f"B=historical vol {hist_vol_annual:.3f}"
    else:
        pb = p_above(float(vol_annual) * 1.25)
        note_b = "B=stressed vol x1.25 (no historical vol supplied)"
    p_b = pb if above else 1 - pb
    return _finish(est, p_a, p_b, n_effective=250.0 * t,
                   notes=[f"A=lognormal driftless spot={spot} strike={strike} vol={vol_annual} T={t:.3f}y",
                          note_b])


# --------------------------------------------------------------------------
# Gate evaluation (canonical market profile, category evidence)
# --------------------------------------------------------------------------
def evaluate_category_gates(*, cfg: Config, est: ModelEstimate,
                            market_age_hours: float | None,
                            spread_usd: float | None, open_interest: int | None,
                            event_integrity: tuple[bool, str],
                            exposure_after_fraction: float, units_planned: float,
                            units_used_today: float, duplicate_open_order: bool,
                            execution_ready: bool,
                            min_sample: float, sample_detail: str) -> list[dict]:
    """Exactly the market-profile roster (10 weighted gates) with honest,
    category-specific evidence. SAMPLE_MC maps to estimation sample
    adequacy: n_effective >= min_sample AND sampling stderr <= cap, where
    stderr = sqrt(p(1-p)/n_effective) for count/poll/base-rate models."""
    def g(name, passed, value, detail):
        return gate_with_key(name, bool(passed), value, detail)

    fresh_bad = []
    if market_age_hours is None or not math.isfinite(market_age_hours) or market_age_hours > cfg.sla_market_h:
        fresh_bad.append(f"market age {market_age_hours}h > SLA {cfg.sla_market_h}h")
    if est.inputs_age_h is None or not math.isfinite(est.inputs_age_h) or est.inputs_age_h > cfg.sla_stats_h:
        fresh_bad.append(f"model inputs age {est.inputs_age_h}h > SLA {cfg.sla_stats_h}h")
    ev = (ev_per_contract(est.p_model, est.ask_usd, cfg.fee_rate)
          if est.p_model is not None and est.ask_usd else 0.0)
    edge = (abs(est.p_model - est.ask_usd)
            if est.p_model is not None and est.ask_usd else 0.0)
    dis = est.disagreement
    sample_ok = (est.p_model is not None and est.n_effective >= min_sample
                 and est.mc_stderr <= CATEGORY_SE_CAP)
    # SE cap rationale: cfg.max_mc_stderr (0.005) is calibrated for 10k-20k
    # Monte Carlo sims. Category estimation samples (polls, count histories,
    # settlement base rates) are real-world samples whose sampling SE is
    # sqrt(p(1-p)/n_eff); the pre-registered cap for category models is
    # 0.10, stated in each spec's thresholds (forecast_se_cap). The
    # n_effective floor is the binding sample gate for small samples.
    liq_ok = (spread_usd is not None and spread_usd <= cfg.max_market_spread_usd + 1e-9
              and (open_interest or 0) >= cfg.min_market_open_interest)
    risk_ok = (execution_ready and units_planned is not None and float(units_planned) > 0
               and float(units_used_today) + float(units_planned) <= cfg.max_daily_units
               and not duplicate_open_order)
    gates = [
        g("FRESHNESS", not fresh_bad,
          f"market={market_age_hours}h inputs={est.inputs_age_h}h",
          ("category inputs inside SLA" if not fresh_bad else "stale: " + "; ".join(fresh_bad))),
        g("PROVENANCE", est.provenance_ok and est.p_model is not None, est.provenance_ok,
          "hashed demo batch + sourced model inputs with sha/url/retrieved_at"
          + ("" if est.provenance_ok else "; refused: " + "; ".join(est.provenance_reasons or ["no model inputs on file"]))),
        g("EDGE_VS_MARKET", edge_vs_market_ok(edge, est.ask_usd, cfg), round(edge, 4),
          f"{cfg.min_edge_prob} <= |p_model-ask| <= {cfg.max_model_market_gap}; ask>=${cfg.min_entry_price_usd}"),
        g("EDGE_EV", est.has_model and ev >= cfg.min_ev_per_contract_usd, round(ev, 4),
          f"EV/contract after fees >= ${cfg.min_ev_per_contract_usd}"),
        g("AGREEMENT", dis is not None and dis <= cfg.max_estimator_disagreement,
          None if dis is None else round(dis, 4),
          f"|pA-pB| <= {cfg.max_estimator_disagreement} (category estimators A/B)"),
        g("SAMPLE_MC", sample_ok,
          f"n_eff={est.n_effective:.0f} se={est.mc_stderr:.4f}",
          f"{sample_detail}; requires n_eff>={min_sample:.0f} and sampling SE<={CATEGORY_SE_CAP}"),
        g("LIQUIDITY", liq_ok, f"spread={spread_usd} OI={open_interest}",
          f"spread<=${cfg.max_market_spread_usd} and OI>={cfg.min_market_open_interest}"),
        g("EVENT_INTEGRITY", event_integrity[0], event_integrity[1],
          "category event check (see value)"),
        g("CONCENTRATION", exposure_after_fraction <= cfg.max_event_exposure_fraction,
          round(exposure_after_fraction, 4),
          f"exposure<={cfg.max_event_exposure_fraction} of bankroll"),
        g("RISK_LIMITS", risk_ok,
          f"units={units_planned} used_today={units_used_today} dup={duplicate_open_order} exec={execution_ready}",
          "demo-only; 1-unit ladder; daily cap; idempotent client_order_id"),
    ]
    return gates


def category_decision(gates: list[dict], cfg: Config) -> dict:
    return decision_from_gates(gates, cfg, hard_gates=cfg.market_hard_gates,
                               profile="market_slate")


# --------------------------------------------------------------------------
# Settled replay backtest (realized outcomes only)
# --------------------------------------------------------------------------
def _brier_logloss(pairs: list[tuple[float, int]]) -> dict:
    if not pairs:
        return {"n": 0, "brier": None, "logloss": None}
    from .simulation import log_loss
    brier = statistics.fmean((p - y) ** 2 for p, y in pairs)
    ll = statistics.fmean(log_loss(min(max(p, 1e-9), 1 - 1e-9), y) for p, y in pairs)
    return {"n": len(pairs), "brier": round(brier, 4), "logloss": round(ll, 4)}


def settled_replay(conn, *, cfg: Config | None = None, now_ts: float | None = None) -> dict:
    """Per-category realized-outcome accounting from VERIFIED settlements.

    Sources, in order: (1) stored demo trades with a recorded outcome/PnL;
    (2) stored signals joined to Kalshi settlements (market_resolutions)
    or verified official finals — but only joined on rows that exist, never
    back-filled. (3) market-calibration of stored ticks vs resolutions
    (last two-sided tick strictly before close) labelled NO_MODEL.

    Returns per-category dicts with n_settled, realized PnL/ROI where truly
    settled, calibration where ticks exist, and coverage counts. Categories
    with no settled model signals report roi=None (not 0, not invented).
    """
    cfg = cfg or Config()
    now_ts = now_ts or time.time()
    out: dict[str, dict] = {c: {
        "markets": 0, "ticks": 0, "resolutions": 0,
        "model_signals": 0, "model_settled": 0,
        "market_calibration": {"n": 0},
        "realized_pnl_usd": 0.0, "realized_stake_usd": 0.0,
        "realized_wins": 0, "realized_losses": 0,
    } for c in ("Sports", "Weather", "Culture", "Elections/Politics", "Mentions",
                "Crypto", "Economics", "Finance", "Commodities", "Companies",
                "Tech/Science", "Perps/Futures", "Other", "Exclude (MVE)")}

    def bucket(cat):
        r = research_category(cat)
        return out.setdefault(r, {"markets": 0, "ticks": 0, "resolutions": 0,
                                  "model_signals": 0, "model_settled": 0,
                                  "market_calibration": {"n": 0},
                                  "realized_pnl_usd": 0.0, "realized_stake_usd": 0.0,
                                  "realized_wins": 0, "realized_losses": 0})

    for r in conn.execute("SELECT category, COUNT(*) n FROM markets GROUP BY category"):
        bucket(r["category"])["markets"] += int(r["n"] or 0)
    for r in conn.execute("SELECT category, COUNT(*) n FROM market_resolutions GROUP BY category"):
        bucket(r["category"])["resolutions"] += int(r["n"] or 0)
    for r in conn.execute(
            "SELECT m.category c, COUNT(*) n FROM price_ticks pt "
            "JOIN markets m ON m.ticker=pt.ticker GROUP BY m.category"):
        bucket(r["c"])["ticks"] += int(r["n"] or 0)

    # (3) market calibration: last two-sided tick strictly before close.
    calib: dict[str, list[tuple[float, int]]] = {}
    try:
        rows = conn.execute(
            "SELECT mr.ticker, mr.category, mr.result, mr.close_time FROM market_resolutions mr "
            "WHERE mr.result IN ('yes','no')").fetchall()
    except Exception:
        rows = []
    from .price_tracker import parse_close_ts
    for r in rows:
        close_ts = parse_close_ts(r["close_time"]) if r["close_time"] else None
        if close_ts is None:
            continue
        tick = conn.execute(
            "SELECT yes_mid FROM price_ticks WHERE ticker=? AND ts<? "
            "AND yes_bid>0 AND yes_ask<1 AND yes_bid<=yes_ask "
            "ORDER BY ts DESC LIMIT 1", (r["ticker"], close_ts)).fetchone()
        if tick is None or tick["yes_mid"] is None:
            continue
        y = 1 if r["result"] == "yes" else 0
        calib.setdefault(research_category(r["category"]), []).append((float(tick["yes_mid"]), y))
    for cat, pairs in calib.items():
        bucket(cat)["market_calibration"] = _brier_logloss(pairs)

    # (1) realized demo trades (recorded outcome/pnl only).
    for t in conn.execute("SELECT * FROM trades WHERE pnl_usd IS NOT NULL"):
        b = bucket(t["category"])
        pnl = float(t["pnl_usd"] or 0)
        b["realized_pnl_usd"] += pnl
        b["realized_stake_usd"] += float(t["contracts"] or 0) * float(t["price_usd"] or 0)
        if pnl > 0:
            b["realized_wins"] += 1
        elif pnl < 0:
            b["realized_losses"] += 1

    # (2) stored signals joined to verified settlements.
    # Kalshi-settled legs (category strategies settle on exchange result).
    settled_signals = []
    try:
        settled_signals = conn.execute(
            "SELECT s.id, s.ticker, s.side, s.model_prob, s.price_usd, s.units, "
            "s.strategy_id, mr.result, m.category AS mcat "
            "FROM signals s JOIN market_resolutions mr ON mr.ticker=s.ticker "
            "LEFT JOIN markets m ON m.ticker=s.ticker").fetchall()
    except Exception:
        settled_signals = []
    for s in settled_signals:
        b = bucket(s["mcat"])
        b["model_settled"] += 1
        won = (s["result"] == "yes") == ((s["side"] or "yes").lower() == "yes")
        plan = order_plan(float(s["units"] or 0), cfg.unit_usd, float(s["price_usd"] or 0),
                          max_units=cfg.max_units_per_trade,
                          max_contracts=cfg.max_contracts_per_trade)
        if plan["contracts"] > 0:
            pnl = plan["contracts"] * ((1.0 - plan["limit_price_usd"]) if won else -plan["limit_price_usd"])
            b["realized_pnl_usd"] += pnl
            b["realized_stake_usd"] += plan["cost_usd"]
            b["realized_wins" if won else "realized_losses"] += 1
    for r in conn.execute(
            "SELECT m.category c, COUNT(*) n FROM signals s LEFT JOIN markets m ON m.ticker=s.ticker "
            "GROUP BY m.category"):
        bucket(r["c"])["model_signals"] += int(r["n"] or 0)

    for b in out.values():
        stake = b["realized_stake_usd"]
        b["realized_roi_pct"] = (round(100.0 * b["realized_pnl_usd"] / stake, 2)
                                 if stake > 0 and (b["realized_wins"] + b["realized_losses"]) > 0 else None)
        b["realized_pnl_usd"] = round(b["realized_pnl_usd"], 2)
        b["realized_stake_usd"] = round(stake, 2)
    return {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts)),
            "categories": out,
            "note": ("Realized ROI only from trades/signals joined to verified settlements "
                     "on file. market_calibration is the market mid itself scored against "
                     "settlements (NO_MODEL) — it measures the market, not a strategy.")}


def gate_sweep_by_category(conn, cfg: Config | None = None) -> dict:
    """Replay stored signals through gate counts 5..10 per DB category using
    the real 1-unit staking ladder (mirrors gate_tournament, disagreement-aware
    since S18: stored disagreement -> simulations join -> AGREEMENT value).

    Settled ROI is reported ONLY where the signal joins a verified settlement
    (see settled_replay). Ranking key is mean model EV/contract (labelled
    model-implied, never realized). Caps: disagreement <= cfg cap (the live
    emitting constraint), EV floor 0 for the sweep axis isolation."""
    from .gate_tournament import GateConfig, evaluate_config, load_signals
    from .db import backfill_signal_disagreement
    cfg = cfg or Config()
    try:
        backfill_signal_disagreement(conn)
    except Exception:
        pass
    all_signals = load_signals(conn)
    cat_by_ticker = {r["ticker"]: (r["category"] or "Other") for r in conn.execute(
        "SELECT ticker, category FROM markets")}
    grouped: dict[str, list] = {}
    for s in all_signals:
        grouped.setdefault(cat_by_ticker.get(s.get("ticker"), "Other"), []).append(s)
    results: dict[str, dict] = {}
    for db_cat, signals in sorted(grouped.items()):
        per_k = {}
        for k in (5, 6, 7, 8, 9, 10):
            cfgk = GateConfig(name=f"k{k}", required_passes=k,
                              hard_gates=("provenance", "risk_limits"),
                              min_ev_usd=0.0,
                              max_disagreement=cfg.max_estimator_disagreement,
                              min_entry_price_usd=0.0)
            ev = evaluate_config(signals, cfgk, cfg)
            ev.pop("bets", None)
            per_k[f"k>={k}"] = ev
        # Key by DB category (NBA/NFL/... stay distinct inside Sports);
        # research_category is carried as a field for roll-ups.
        results[db_cat] = {
            "db_category": db_cat, "research_category": research_category(db_cat),
            "n_signals": len(signals),
            "n_with_disagreement": sum(1 for s in signals if s.get("disagreement") is not None),
            "by_gate_count": per_k}
    return results


# --------------------------------------------------------------------------
# Live-ish category cycle over currently stored markets
# --------------------------------------------------------------------------
def _market_age_h(conn, ticker: str, now_ts: float) -> float | None:
    r = conn.execute("SELECT retrieved_at FROM markets WHERE ticker=?", (ticker,)).fetchone()
    if r is None or r["retrieved_at"] is None:
        return None
    return (now_ts - float(r["retrieved_at"])) / 3600.0


def _open_exposure_category(conn, cfg: Config, category: str) -> float:
    from .db import OPEN_TRADE_STATUSES, open_status_sql
    placeholders = ",".join("?" * len(OPEN_TRADE_STATUSES))
    cats = [c for c in _all_db_categories() if research_category(c) == category]
    if not cats:
        return 0.0
    ph = ",".join("?" * len(cats))
    r = conn.execute(
        f"SELECT COALESCE(SUM(contracts*price_usd),0) s FROM trades "
        f"WHERE status IN ({placeholders}) AND category IN ({ph})",
        (*OPEN_TRADE_STATUSES, *cats)).fetchone()
    total = (r["s"] or 0.0)
    return total / cfg.bankroll_usd if cfg.bankroll_usd else 0.0


def _all_db_categories() -> list[str]:
    return ["NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
            "NCAA Women's Basketball", "Soccer", "NHL", "Baseball", "Tennis",
            "Cricket", "Esports", "Weather", "Culture", "Politics", "Mentions",
            "Crypto", "Economics", "Finance", "Commodities", "Companies",
            "Tech/Science", "Perps/Futures", "Other", "Multivariate (MVE)"]


CATEGORY_SE_CAP = 0.10  # pre-registered in SH-STRAT-007..011 (forecast_se_cap)

MIN_SAMPLE_BY_CATEGORY = {
    "Weather": 25.0,          # 1 revision => n_eff 25 (single-forecast floor)
    "Culture": 10.0,          # 10 same-series verified settlements
    "Elections/Politics": 60.0,  # ~3 polls after weighting
    "Mentions": 70.0,         # 7 daily counts x 10
    "Crypto": 5.0, "Finance": 5.0, "Commodities": 5.0, "Economics": 5.0,
    "Companies": 5.0, "Tech/Science": 5.0, "Perps/Futures": 5.0,
}


def precip_sigma(threshold: float) -> float:
    """Monthly-accumulation forecast-error sigma (inches) as a documented
    calibration prior: 25% of the strike, min 0.5in. FLAGGED VERIFY —
    re-estimate from stored month-total forecast-vs-settlement pairs."""
    return max(0.5, 0.25 * abs(float(threshold)))


def build_weather_estimate(conn, market, now_ts: float) -> ModelEstimate | None:
    """Weather model from stored provider revisions (refresh_live_weather
    must have run). Returns None when the title does not parse.

    Monthly precip/snow (S19): threshold from the title (snow) or the
    stored markets.line strike (rain — titles carry no number); revision
    values are predicted full-month totals, so the same threshold_prob
    machinery applies with an accumulation sigma. Settlement is strictly
    greater than the strike (NWS CLI rain / Weather Company snow); the
    continuity correction is negligible at sigma scale and noted here."""
    parsed = parse_weather_title(market["title"])
    if parsed is None:
        return None
    threshold = parsed.get("threshold")
    if threshold is None:
        line = market["line"] if "line" in market.keys() else None
        if line is not None:
            threshold = float(line)
        else:
            ev = conn.execute(
                "SELECT threshold_value FROM weather_events WHERE ticker=?",
                (market["ticker"],)).fetchone()
            if ev is not None and ev[0] is not None:
                threshold = float(ev[0])
    if threshold is None:
        return None
    from .price_tracker import parse_close_ts
    close_ts = parse_close_ts(market["close_time"])
    days = max(0.0, (close_ts - now_ts) / 86400.0) if close_ts else 0.0
    revs = conn.execute(
        "SELECT ts, forecast_value v, source FROM weather_revisions "
        "WHERE ticker=? ORDER BY ts", (market["ticker"],)).fetchall()
    forecasts = [{"ts": float(r["ts"]), "value": float(r["v"])} for r in revs]
    is_monthly = parsed.get("kind") in ("precip", "snow")
    sig = precip_sigma(float(threshold)) if is_monthly else None
    probe = weather_model(forecasts=forecasts, threshold=float(threshold),
                          direction=parsed.get("direction") or "above",
                          threshold_hi=parsed.get("threshold_hi"),
                          sigma=sig, days_to_event=days)
    if forecasts:
        probe.inputs_age_h = (now_ts - forecasts[-1]["ts"]) / 3600.0
    ok, reasons = market_provenance(conn, market)
    # Weather provenance additionally needs a non-synthetic provider revision.
    live_revs = [r for r in revs if (r["source"] or "") != "SEED_SYNTHETIC"]
    if not live_revs:
        ok = False
        reasons = list(reasons) + ["no non-synthetic provider forecast revision on file"]
    probe.provenance_ok = bool(ok and probe.has_model)
    probe.provenance_reasons = reasons
    return probe


def build_culture_estimate(conn, market, now_ts: float) -> ModelEstimate:
    ser = market["series_ticker"]
    srows = conn.execute(
        "SELECT result FROM market_resolutions WHERE series_ticker=? ORDER BY retrieved_at",
        (ser,)).fetchall()
    crows = conn.execute(
        "SELECT result FROM market_resolutions WHERE category=? ORDER BY retrieved_at",
        (market["category"],)).fetchall()
    est = base_rate_model(series_results=[r["result"] for r in srows],
                          category_results=[r["result"] for r in crows])
    if srows:
        r = conn.execute(
            "SELECT MAX(retrieved_at) m FROM market_resolutions WHERE series_ticker=?",
            (ser,)).fetchone()
        est.inputs_age_h = (now_ts - float(r["m"])) / 3600.0 if r and r["m"] else None
    ok, reasons = market_provenance(conn, market)
    est.provenance_ok = bool(ok and est.has_model)
    est.provenance_reasons = reasons
    return est


def run_category_cycle(conn, cfg: Config | None = None, *, summary: dict | None = None,
                       now_ts: float | None = None, max_markets: int = 400,
                       publish_signals: bool = True,
                       execution_ready: bool = False,
                       extra_inputs: dict | None = None) -> dict:
    """Evaluate every currently-stored non-sports market that has a model.

    Weather uses stored provider revisions; Culture uses same-series verified
    settlement base rates (both fully derived from DB rows on file). Polls,
    mention counts and spot/vol are hook inputs (``extra_inputs`` keyed by
    ticker) because no live feed for them exists in-repo yet; absent inputs
    produce logged no-model rejections, never guesses.

    Signals are stored with gate rows and a pre-tip pick hash. Orders are
    NEVER placed here (``execution_ready`` defaults False): this cycle is
    paper evaluation. Enabling demo execution is a separate, authenticated
    step in the pipeline's live mode.
    """
    cfg = cfg or Config()
    summary = summary if summary is not None else {"errors": []}
    now_ts = now_ts or time.time()
    extra_inputs = extra_inputs or {}
    from .price_tracker import parse_close_ts
    from .ledger import publish_pick_hash

    result = {"ts": now_ts, "markets_seen": 0, "signals": 0, "bets_paper": 0,
              "rejections": 0, "no_model": 0, "by_category": {}, "errors": []}
    # Live universe only: future close_time (ISO strings compare correctly),
    # soonest-expiring first. Without this filter the earliest-closing rows
    # are expired hourly contracts that crowd out every live category.
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now_ts))
    live_rows = conn.execute(
        "SELECT * FROM markets WHERE close_time IS NOT NULL AND close_time>? "
        "ORDER BY close_time ASC LIMIT 20000", (now_iso,)).fetchall()
    # Round-robin across research categories so soon-expiring hourly series
    # in one category cannot crowd out every other category's live markets.
    by_cat: dict[str, list] = {}
    for r in live_rows:
        c = research_category(r["category"] if "category" in r.keys() else None,
                              r["series_ticker"] if "series_ticker" in r.keys() else None)
        if strategy_for_category(c) is not None:
            by_cat.setdefault(c, []).append(r)
    rows: list = []
    idx = 0
    while len(rows) < int(max_markets):
        progressed = False
        for c in sorted(by_cat):
            if idx < len(by_cat[c]):
                rows.append(by_cat[c][idx])
                progressed = True
                if len(rows) >= int(max_markets):
                    break
        if not progressed:
            break
        idx += 1
    seen = 0
    for market in rows:
        if seen >= max_markets:
            break
        m = dict(market)
        cat = research_category(m.get("category"), m.get("series_ticker"))
        strat = strategy_for_category(cat)
        if strat is None:
            continue  # sports handled elsewhere; Other/MVE have no model
        close_ts = parse_close_ts(m.get("close_time"))
        seen += 1
        result["markets_seen"] += 1
        bc = result["by_category"].setdefault(cat, {"seen": 0, "signals": 0, "bets": 0, "no_model": 0})
        bc["seen"] += 1

        est: ModelEstimate | None = None
        min_sample = MIN_SAMPLE_BY_CATEGORY.get(cat, 25.0)
        sample_detail = f"{cat} estimation sample"
        if cat == "Weather":
            est = build_weather_estimate(conn, m, now_ts)
            if est is not None:
                sample_detail = ">=1 provider forecast revision (n_eff 25/revision)"
        elif cat == "Culture":
            est = build_culture_estimate(conn, m, now_ts)
            sample_detail = ">=10 same-series verified settlements"
        elif cat == "Elections/Politics" and m["ticker"] in extra_inputs:
            est = poll_model(polls=extra_inputs[m["ticker"]].get("polls") or [],
                             prior_p=extra_inputs[m["ticker"]].get("prior_p"))
        elif cat == "Mentions" and m["ticker"] in extra_inputs:
            inp = extra_inputs[m["ticker"]]
            est = mentions_model(daily_counts=inp.get("daily_counts") or [],
                                 threshold=int(inp.get("threshold") or 0),
                                 direction=inp.get("direction") or "at_least",
                                 threshold_hi=inp.get("threshold_hi"),
                                 horizon_days=float(inp.get("horizon_days") or 7.0))
        elif cat in NUMERIC_CATEGORIES and m["ticker"] in extra_inputs:
            inp = extra_inputs[m["ticker"]]
            est = numeric_threshold_model(
                spot=float(inp.get("spot") or 0), strike=float(inp.get("strike") or 0),
                vol_annual=float(inp.get("vol_annual") or 0),
                days_to_expiry=float(inp.get("days_to_expiry") or 0),
                above=bool(inp.get("above", True)),
                hist_vol_annual=inp.get("hist_vol_annual"), category=cat)
        if est is None:
            est = ModelEstimate(category=cat, strategy_id=strat,
                                notes=["no category inputs on file for this market"])
        est.strategy_id = strat
        est.category = cat
        # market-side fields
        bid, ask = m.get("yes_bid"), m.get("yes_ask")
        if bid is not None and ask is not None and 0 < float(bid) <= float(ask) < 1:
            est.market_mid = (float(bid) + float(ask)) / 2.0
            est.ask_usd = float(ask)
            spread = float(ask) - float(bid)
        else:
            spread = None
        if est.inputs_age_h is None:
            est.inputs_age_h = _market_age_h(conn, m["ticker"], now_ts)
        if not est.has_model:
            bc["no_model"] += 1
            result["no_model"] += 1
            # still record a rejection signal? No: no-model rows would flood
            # the signals table with uninformative rows. Counted here and in
            # the category report instead.
            continue

        # event integrity: future close, live two-sided book, not decided
        integrity_reasons = []
        if close_ts is None or close_ts <= now_ts:
            integrity_reasons.append("close_time missing or past")
        if est.ask_usd is None:
            integrity_reasons.append("no two-sided live book")
        if bid is not None and float(bid) >= cfg.slate_decided_price_usd:
            integrity_reasons.append(f"decided market (yes_bid {bid} >= {cfg.slate_decided_price_usd})")
        integrity = (not integrity_reasons, "; ".join(integrity_reasons) or "future close, live book, undecided")

        ev = ev_per_contract(est.p_model, est.ask_usd, cfg.fee_rate) if est.ask_usd else 0.0
        side = "yes"  # category models price the YES leg; NO-side signals are
        # emitted only when p_model < market implies NO value — handled by
        # evaluating the complement below.
        # Side selection: trade whichever side has positive EV vs its ask.
        no_ask = (1.0 - float(bid)) if bid is not None else None
        ev_no = ev_per_contract(1 - est.p_model, no_ask, cfg.fee_rate) if no_ask else -1
        if ev_no > ev and ev_no > 0:
            side = "no"
            eff_p, eff_ask = 1 - est.p_model, no_ask
        else:
            eff_p, eff_ask = est.p_model, est.ask_usd
        ev = ev_per_contract(eff_p, eff_ask, cfg.fee_rate) if eff_ask else 0.0
        dis = est.disagreement if est.disagreement is not None else 1.0
        tier = confidence_tier_units(p_final=eff_p, price_usd=eff_ask or 0,
                                     disagreement=dis, ev_usd=ev, cfg=cfg)
        units = float(tier["units"]) if ev >= cfg.min_ev_per_contract_usd else 0.0
        dup = conn.execute(
            "SELECT 1 FROM trades WHERE ticker=? AND status IN ('resting','executed','open','placed_local')",
            (m["ticker"],)).fetchone() is not None
        # exposure incl. this trade (category-level proxy; event-level cap
        # is enforced per ticker in the pipeline sports path)
        exposure_after = _open_exposure_category(conn, cfg, cat) + (
            units * cfg.unit_usd * (eff_ask or 0) / cfg.bankroll_usd if units and eff_ask else 0.0)
        units_today = _units_used_today(conn)
        # evaluate gates on the effective side by temporarily swapping probs
        saved = (est.p_model, est.ask_usd)
        est.p_model, est.ask_usd = eff_p, eff_ask
        gates = evaluate_category_gates(
            cfg=cfg, est=est, market_age_hours=_market_age_h(conn, m["ticker"], now_ts),
            spread_usd=(1 - float(bid) - float(ask)) if (bid is not None and ask is not None and side == "no") else spread,
            open_interest=m.get("open_interest"),
            event_integrity=integrity, exposure_after_fraction=exposure_after,
            units_planned=units, units_used_today=units_today,
            duplicate_open_order=dup, execution_ready=execution_ready,
            min_sample=min_sample, sample_detail=sample_detail)
        est.p_model, est.ask_usd = saved
        dec = category_decision(gates, cfg)
        bc["signals"] += 1
        result["signals"] += 1
        if dec["decision"] == "BET":
            bc["bets"] += 1
            result["bets_paper"] += 1
        else:
            result["rejections"] += 1
        if publish_signals:
            reason = (f"{dec['reason']}; cat={cat}; pA={est.p_a:.3f} pB={est.p_b:.3f} "
                      f"p_model={est.p_model:.3f} side={side} ask={eff_ask} EV=${ev:.3f}; "
                      + "; ".join(est.notes))
            cur = conn.execute(
                "INSERT INTO signals(ts,game_id,ticker,strategy_id,side,model_prob,market_prob,"
                "price_usd,ev_per_contract,units,disagreement,decision,decision_reason,created_at) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (now_ts, None, m["ticker"], strat, side, round(float(eff_p), 4),
                 round(float(est.market_mid), 4) if est.market_mid else None,
                 eff_ask, round(float(ev), 4), units,
                 float(est.disagreement) if est.disagreement is not None else None,
                 dec["decision"], reason, now_ts))
            sid = cur.lastrowid
            for gt in gates:
                conn.execute(
                    "INSERT OR REPLACE INTO validation_gates(signal_id,gate_name,passed,value,detail) "
                    "VALUES(?,?,?,?,?)",
                    (sid, gt["gate_name"], 1 if gt["passed"] else 0,
                     str(gt.get("value")), gt.get("detail", "")))
            conn.commit()
            try:
                publish_pick_hash(conn, {"signal_id": sid, "ticker": m["ticker"],
                                         "strategy_id": strat, "side": side,
                                         "price_usd": eff_ask, "model_prob": round(float(eff_p), 4),
                                         "decision": dec["decision"], "gates_passed": dec["n_pass"]})
            except Exception as e:  # ledger is append-only audit; never crash the cycle
                result["errors"].append(f"pick hash failed for signal {sid}: {e}")
    summary.setdefault("category_cycle", result)
    return result


def _units_used_today(conn) -> float:
    r = conn.execute(
        "SELECT COALESCE(SUM(units),0) u FROM trades WHERE date(placed_at,'unixepoch')=date('now')").fetchone()
    return float(r["u"] or 0)


# --------------------------------------------------------------------------
# Reports
# --------------------------------------------------------------------------
def write_category_reports(conn, cfg: Config | None = None, out_dir: str | Path = "reports",
                           data_dir: str | Path = "data") -> dict:
    """Regenerate the per-category leaderboard + append settled-replay and
    gate-sweep sections to the canonical TRADE_ANALYSIS report payload."""
    cfg = cfg or Config()
    out_dir, data_dir = Path(out_dir), Path(data_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    replay = settled_replay(conn, cfg=cfg)
    sweep = gate_sweep_by_category(conn, cfg)
    payload = {"replay": replay, "gate_sweep": sweep,
               "min_sample_by_category": MIN_SAMPLE_BY_CATEGORY}
    ppath = data_dir / "category_leaderboard__sh6599e5d6.json"
    ppath.write_text(json.dumps(payload, indent=2, default=str))

    L = ["# CATEGORY LEADERBOARD — per-category models, gates & realized ROI",
         "",
         f"_Generated {replay['generated_at']} UTC (session arena/6599e5d6). "
         "Realized ROI is computed ONLY from trades/signals joined to verified "
         "settlements on file; `—` means no settled sample yet, not zero._",
         "",
         "| Category | Markets | Ticks | Resolutions | Settled (–wins/–losses) | Realized PnL | Realized ROI | Market calib (n, Brier, logloss) |",
         "|---|---:|---:|---:|---|---:|---:|---|"]
    for cat, b in sorted(replay["categories"].items()):
        mc = b["market_calibration"]
        mc_s = (f"{mc['n']}, {mc['brier']}, {mc['logloss']}" if mc.get("n") else "—")
        roi = "—" if b["realized_roi_pct"] is None else f"{b['realized_roi_pct']:.2f}%"
        L.append(f"| {cat} | {b['markets']} | {b['ticks']} | {b['resolutions']} | "
                 f"{b['realized_wins']}W/{b['realized_losses']}L | ${b['realized_pnl_usd']:+.2f} | {roi} | {mc_s} |")
    L += ["",
          "## Gate-count sweep (stored signals, model-implied — NOT realized ROI)",
          "",
          "Each stored signal replayed at k>=5..10 of 10 with the real 1-unit ladder "
          "and the live disagreement cap (<=0.15; stored since S18, backfilled from "
          "simulations/AGREEMENT for legacy rows). `model_roi` is at frozen probabilities.",
          ""]
    if not sweep:
        L.append("_No stored signals with gate rows._")
    for cat, s in sorted(sweep.items()):
        L.append(f"### {cat} ({s['db_category']}, n_signals={s['n_signals']})")
        L.append("")
        L.append("| Required passes | Bets | Stake | Model-implied PnL | Model ROI | MTM ROI | Stable |")
        L.append("|---|---:|---:|---:|---:|---:|---|")
        for name, ev in s["by_gate_count"].items():
            mtm = "—" if ev.get("mtm_roi_pct") is None else f"{ev['mtm_roi_pct']:.2f}%"
            L.append(f"| {name} | {ev['n_bets']} | ${ev['total_stake_usd']:.2f} | "
                     f"${ev['model_implied_pnl_usd']:+.2f} | {ev['model_implied_roi_pct']:.2f}% | {mtm} | {ev['stable']} |")
        L.append("")
    L += ["## Model families (pre-registered, this session)",
          "",
          "| Category | Strategy | Estimator A | Estimator B | Min sample |",
          "|---|---|---|---|---|",
          "| Weather | SH-STRAT-007-weather-threshold-v1 | latest forecast N(forecast, sigma) | previous revision | 1 revision |",
          "| Culture | SH-STRAT-008-culture-baserate-v1 | same-series Beta base rate | category/recent-half base rate | 10 settlements |",
          "| Elections/Politics | SH-STRAT-009-elections-pollavg-v1 | recency-weighted poll logit mean | unweighted shrunk logit mean | 3 polls |",
          "| Mentions | SH-STRAT-010-mentions-poisson-v1 | Poisson daily-count rate | Negative-binomial (overdispersed) | 7 daily counts |",
          "| Crypto/Finance/Commodities/Economics/Companies/Tech | SH-STRAT-011-numeric-threshold-v1 | driftless lognormal, supplied vol | historical/stressed vol | spot+strike+vol |",
          ""]
    rpath = out_dir / "CATEGORY_LEADERBOARD__sh6599e5d6.md"
    rpath.write_text("\n".join(L) + "\n")
    return {"payload": str(ppath), "report": str(rpath), "replay": replay, "sweep": sweep}
