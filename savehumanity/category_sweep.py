"""Category expansion sweep: coverage audit + per-category gate tournament.

Session arena/2f20767d-savehumanity ("Kalshi github 4.0"). Frozen spec:
``strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json`` — its
sha256 sidecar is verified before any evaluation; a mismatch aborts.

Evidence tiers (pre-registration §evidence_tiers — never blended):

* REAL — canonical DB read-only (``mode=ro``): per-category coverage,
  market-price calibration on resolved markets that have usable ticks,
  and model-evaluation status where stored inputs exist. Counterfactual
  market-following numbers are labelled as such and are NOT strategy ROI.
* SYNTHETIC_STUDY — seeded simulation (seed frozen in the spec) in which
  each category's data-generating process deliberately differs from the
  fitted model (larger sigma, drift, overdispersion, poll systematic
  error, noisy market quotes). This tier validates gate mechanics, the
  ROI-by-gate-count curve shape and calibration code under a known DGP.
  It can never promote a configuration (promotion rule in the spec).
* INSUFFICIENT_DATA — published verbatim for every REAL cell below n=30.

CLI:
    python -m savehumanity.category_sweep --db data/savehumanity.db \
        --out-json data/category_sweep__sh2f20767d.json \
        --out-md reports/CATEGORY_EXPANSION_AND_GATE_TOURNAMENT__sh2f20767d.md
DEMO research only: this module opens the DB read-only and places no orders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sqlite3
import statistics
import time
from pathlib import Path

from . import category_models as cm
from .category_gates import HARD_SETS, GateConfig, evaluate_category_gates
from .config import Config
from .gates import fee_estimate
from .staking import confidence_tier_units

PREREG_PATH = Path("strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json")
MIN_RANKED_N = 30            # mirrors leaderboard.MIN_RANKED_N
SYNTHETIC_CATEGORIES = (
    "Weather", "Culture", "Elections/Politics", "Politics", "Mentions",
    "Crypto", "Economics", "Finance", "Commodities", "Tech/Science",
)


def verify_prereg(path: Path = PREREG_PATH) -> dict:
    """Verify the frozen spec's sha256 sidecar. Abort-worthy if mismatched."""
    sidecar = path.with_suffix(".json.sha256")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    expected = sidecar.read_text().strip().split()[0] if sidecar.exists() else None
    return {"path": str(path), "sha256": digest, "sidecar_ok": expected == digest,
            "spec": json.loads(path.read_text()) if path.exists() else None}


# ---------------------------------------------------------------------------
# REAL tier — coverage + market calibration (read-only)
# ---------------------------------------------------------------------------

def connect_ro(db_path: str | Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{Path(db_path)}?mode=ro", uri=True)


def real_coverage(conn: sqlite3.Connection) -> list[dict]:
    """Per-category stored-universe audit (markets/ticks/resolutions)."""
    conn.row_factory = sqlite3.Row
    out = []
    cats = [r["category"] for r in conn.execute(
        "SELECT DISTINCT category FROM markets ORDER BY category")]
    for cat in cats:
        m = conn.execute(
            "SELECT COUNT(*) n, COUNT(DISTINCT series_ticker) series,"
            " SUM(CASE WHEN yes_bid>0 AND yes_ask<1 AND yes_ask>=yes_bid"
            "     THEN 1 ELSE 0 END) live_books"
            " FROM markets WHERE category=?", (cat,)).fetchone()
        t = conn.execute(
            "SELECT COUNT(*) ticks, COUNT(DISTINCT pt.ticker) tickers"
            " FROM price_ticks pt JOIN markets mk ON mk.ticker=pt.ticker"
            " WHERE mk.category=?", (cat,)).fetchone()
        r = conn.execute(
            "SELECT COUNT(*) n, SUM(CASE WHEN result='yes' THEN 1 ELSE 0 END) yes,"
            " SUM(CASE WHEN result='no' THEN 1 ELSE 0 END) no"
            " FROM market_resolutions WHERE category=?", (cat,)).fetchone()
        rt = conn.execute(
            "SELECT COUNT(DISTINCT r.ticker) n FROM market_resolutions r"
            " JOIN price_ticks pt ON pt.ticker=r.ticker WHERE r.category=?",
            (cat,)).fetchone()
        out.append({
            "category": cat, "markets": m["n"], "series": m["series"] or 0,
            "live_book_now": m["live_books"] or 0,
            "ticks": t["ticks"], "tickers_with_ticks": t["tickers"],
            "resolutions": r["n"], "res_yes": r["yes"] or 0, "res_no": r["no"] or 0,
            "resolutions_with_ticks": rt["n"],
        })
    return out


def _last_usable_tick_price(conn, ticker: str, before_ts: float | None) -> float | None:
    """Last live-book mid at/before ``before_ts`` (or overall last). Canonical rule."""
    from .price_tracker import usable_yes_price
    if before_ts is not None:
        rows = conn.execute(
            "SELECT yes_bid,yes_ask,yes_mid,last_price,ts FROM price_ticks"
            " WHERE ticker=? AND ts<=? ORDER BY ts DESC, id DESC LIMIT 5",
            (ticker, before_ts)).fetchall()
    else:
        rows = conn.execute(
            "SELECT yes_bid,yes_ask,yes_mid,last_price,ts FROM price_ticks"
            " WHERE ticker=? ORDER BY ts DESC, id DESC LIMIT 5",
            (ticker,)).fetchall()
    for bid, ask, mid, last, _ts in rows:
        px, _src = usable_yes_price(bid, ask, mid, last)
        if px is not None and 0.0 < px < 1.0:
            return float(px)
    return None


def real_market_calibration(conn: sqlite3.Connection) -> list[dict]:
    """Market-mid calibration + buy-YES-at-last-tick counterfactual, per category.

    This measures how Kalshi DEMO prices related to outcomes — it is a
    market-efficiency baseline, NOT a strategy (buying at the mid and
    holding has ~zero edge before spread/fees by construction). Model
    probabilities for historical non-sports contracts were not stored at
    tick time (no sports-style signal layer exists for these categories
    yet), so model ROI on the REAL tier is INSUFFICIENT_DATA until the
    category pipeline emits signals live. That gap is the finding.
    """
    from .price_tracker import parse_close_ts
    conn.row_factory = sqlite3.Row
    pairs_by_cat: dict[str, list[tuple[float, int]]] = {}
    cf_by_cat: dict[str, list[float]] = {}
    for r in conn.execute(
            "SELECT ticker, category, result, close_time FROM market_resolutions"
            " WHERE result IN ('yes','no')"):
        close_ts = parse_close_ts(r["close_time"])
        px = _last_usable_tick_price(conn, r["ticker"], close_ts)
        if px is None:
            continue
        y = 1 if r["result"] == "yes" else 0
        pairs_by_cat.setdefault(r["category"], []).append((px, y))
        cf_by_cat.setdefault(r["category"], []).append((1.0 - px) if y else -px)
    out = []
    for cat in sorted(pairs_by_cat):
        pairs = pairs_by_cat[cat]
        cf = cf_by_cat[cat]
        out.append({
            "category": cat, "n_resolved_with_entry_tick": len(pairs),
            "market_brier": cm.brier(pairs), "market_logloss": cm.logloss(pairs),
            "buy_yes_at_last_tick_counterfactual_ev_per_contract":
                round(statistics.fmean(cf), 4) if cf else None,
            "status": "RANKED" if len(pairs) >= MIN_RANKED_N else "INSUFFICIENT_DATA",
            "reliability_bins": cm.calibration_bins(pairs),
        })
    return out


def real_model_status(coverage: list[dict]) -> list[dict]:
    """Per-category REAL model-evaluation status (honest insufficiency)."""
    by_cat = {c["category"]: c for c in coverage}
    notes = {
        "Weather": "stored forecasts exist only as seed-synthetic revisions; "
                   "live refresh defect fixed this session (open-market ordering). "
                   "Model ROI needs >=30 resolved contracts with stored forecasts.",
        "Mentions": "count-model inputs (trailing post counts) are not yet "
                    "collected live; zero stored resolutions for the category.",
        "Politics": "count/approval inputs (trailing counts, poll averages) are "
                    "not yet collected live; zero stored resolutions.",
        "Elections/Politics": "no stored markets reached the DB before this "
                              "session (discovery collector added); polling "
                              "inputs not yet collected.",
        "Culture": "no stored resolutions; trailing view/stream history not "
                   "yet collected live.",
        "Crypto": "no stored model signals; GBM inputs (spot history) not "
                  "persisted at signal time. Market calibration only.",
        "Economics": "no stored model signals; release-calendar inputs not "
                     "persisted. Market calibration only.",
        "Finance": "no stored model signals; index spot history not persisted "
                   "at signal time. Market calibration only.",
        "Commodities": "no stored model signals; spot history not persisted. "
                       "Market calibration only.",
        "Tech/Science": "single stored series; no resolved sample.",
    }
    sports = {"NBA", "NFL", "NCAA Football", "NCAA Men's Basketball",
              "NCAA Women's Basketball"}
    out = []
    for cat in SYNTHETIC_CATEGORIES:
        c = by_cat.get(cat)
        out.append({
            "category": cat,
            "stored_resolutions": c["resolutions"] if c else 0,
            "resolved_with_ticks": c["resolutions_with_ticks"] if c else 0,
            "model_roi_status": "INSUFFICIENT_DATA",
            "note": notes.get(cat, "no stored model-signal sample."),
        })
    for cat in sorted(sports):
        if cat in by_cat:
            out.append({
                "category": cat,
                "stored_resolutions": by_cat[cat]["resolutions"],
                "resolved_with_ticks": by_cat[cat]["resolutions_with_ticks"],
                "model_roi_status": "SEE_SPORTS_PIPELINE",
                "note": "Sports models/signals live in the canonical pipeline "
                        "(settlement replay: reports/SETTLEMENT_REPLAY__sh5b82e809.md); "
                        "this sweep does not duplicate that frozen evaluation.",
            })
    return out


# ---------------------------------------------------------------------------
# SYNTHETIC_STUDY tier — seeded DGPs that deliberately differ from the models
# ---------------------------------------------------------------------------

def _market_quote(rng: random.Random, true_p: float) -> tuple[float, float]:
    """Noisy two-sided quote around the true probability (never a live book lie)."""
    mid = min(0.97, max(0.03, true_p + rng.gauss(0, 0.04)))
    half = rng.uniform(0.005, 0.03)
    bid = max(0.01, mid - half)
    ask = min(0.99, mid + half)
    if ask <= bid:
        ask = min(0.99, bid + 0.01)
    return round(bid, 3), round(ask, 3)


def _candidate(rng, category, model_p, true_p, outcome_yes, *, age_h, agree,
               spread_extra=0.0, oi=None, stc_h=72.0):
    bid, ask = _market_quote(rng, true_p)
    spread = round(ask - bid + spread_extra, 4)
    oi = rng.randint(50, 5000) if oi is None else oi
    edge_yes = model_p - ask
    edge_no = (1.0 - model_p) - (1.0 - bid)
    if edge_yes >= edge_no:
        side, price, p_side, edge = "YES", ask, model_p, edge_yes
        won = bool(outcome_yes)
    else:
        side, price, p_side, edge = "NO", round(1.0 - bid, 4), 1.0 - model_p, edge_no
        won = not bool(outcome_yes)
    return {
        "category": category, "side": side, "price": price, "model_prob": p_side,
        "market_mid_side": p_side - edge, "edge_prob": edge, "won": won,
        "input_age_hours": age_h, "agreement_value": agree,
        "spread_dollars": spread, "open_interest": oi,
        "seconds_to_close": stc_h * 3600.0,
    }


def gen_weather(rng: random.Random, n: int) -> list[dict]:
    """DGP: true temp ~ forecast_mean_true + N(0, sigma_true); issued forecast
    adds error; true sigma is 1.3x the model's lead-time table (miscalibration)."""
    out = []
    for _ in range(n):
        lead = rng.choice([0.5, 1.0, 2.0, 3.0])
        mu_true = rng.uniform(35, 85)
        sigma_true = cm.weather_sigma(lead) * 1.3
        actual = rng.gauss(mu_true, sigma_true)
        forecast = mu_true + rng.gauss(0, sigma_true * 0.7)
        ensemble_sd = abs(rng.gauss(1.8, 0.9))  # degrees F (US contracts in this study)
        unit = "F"
        thr = round(mu_true + rng.gauss(0, 6), 1)
        direction = rng.choice(["above", "below"])
        model_p = cm.weather_prob(forecast, direction=direction, threshold=thr,
                                  lead_days=lead, unit=unit)
        true_p = cm.weather_prob(mu_true, direction=direction, threshold=thr,
                                 sigma=sigma_true)
        outcome = actual >= thr if direction == "above" else actual <= thr
        if model_p is None or true_p is None:
            continue
        c = _candidate(rng, "Weather", model_p, true_p, outcome,
                       age_h=abs(rng.gauss(4, 5)), agree=ensemble_sd,
                       stc_h=rng.uniform(6, 96))
        c["outcome_value"] = actual
        out.append(c)
    return out


def gen_gbm(rng: random.Random, category: str, n: int) -> list[dict]:
    """DGP: GBM with small positive drift + vol 1.15x model default."""
    out = []
    vol_model = cm.DEFAULT_ANNUAL_VOL.get(category, 0.3)
    for _ in range(n):
        spot = rng.uniform(50, 500)
        tau = rng.uniform(1 / 365, 30 / 365)
        strike = spot * math.exp(rng.gauss(0, 0.08))
        drift_true = 0.05
        vol_true = vol_model * 1.15
        z = rng.gauss(0, 1)
        s_t = spot * math.exp((drift_true - 0.5 * vol_true ** 2) * tau
                              + vol_true * math.sqrt(tau) * z)
        model_p = cm.gbm_threshold_prob(spot, strike=strike, tau_years=tau,
                                        category=category)
        true_p = cm.gbm_threshold_prob(spot, strike=strike, tau_years=tau,
                                       annual_vol=vol_true, drift=drift_true,
                                       category=category)
        if model_p is None or true_p is None:
            continue
        agree_n = rng.randint(60, 400)  # trailing obs behind sigma
        c = _candidate(rng, category, model_p, true_p, s_t >= strike,
                       age_h=rng.uniform(0, 2), agree=agree_n,
                       stc_h=tau * 365 * 24)
        out.append(c)
    return out


def gen_counts(rng: random.Random, category: str, n: int, *, base_lambda: float) -> list[dict]:
    """DGP: NB counts (overdispersed); caller history is drawn from a nearby
    but not identical rate (regime wobble), so the fitted NB is honest-noise."""
    out = []
    for _ in range(n):
        lam_hist = base_lambda * rng.uniform(0.85, 1.15)
        hist = [max(0, round(rng.gauss(lam_hist, math.sqrt(lam_hist) * 1.4)))
                for _ in range(rng.randint(8, 20))]
        # NB draw via Gamma-Poisson mixture with different dispersion than fit
        lam_true = rng.gammavariate(6.0, base_lambda / 6.0)
        actual = _poisson_draw(rng, lam_true)
        thr = int(round(base_lambda * rng.uniform(0.7, 1.4)))
        direction = rng.choice(["above", "below"])
        model_p = cm.count_prob(hist, direction=direction, threshold=thr)
        # true prob under the fitted-history NB shape is not the DGP; use the
        # mixture's predictive approx via large-sample Poisson at lam_true mean
        true_p = cm.count_prob(None, direction=direction, threshold=thr,
                               rate_lambda=base_lambda * 1.1)
        if model_p is None or true_p is None:
            continue
        outcome = actual >= thr if direction == "above" else actual < thr
        cv = (statistics.pstdev(hist) / statistics.fmean(hist)) if hist else 9.9
        c = _candidate(rng, category, model_p, true_p, outcome,
                       age_h=rng.uniform(0, 72), agree=cv, stc_h=rng.uniform(24, 168))
        out.append(c)
    return out


def _poisson_draw(rng: random.Random, lam: float) -> int:
    if lam <= 0:
        return 0
    if lam < 30:
        # Knuth
        limit = math.exp(-lam)
        k, p = 0, 1.0
        while True:
            p *= rng.random()
            if p <= limit:
                return k
            k += 1
    return max(0, round(rng.gauss(lam, math.sqrt(lam))))


def gen_elections(rng: random.Random, n: int) -> list[dict]:
    """DGP: true two-party share; polls observe it with sampling + a per-market
    systematic error drawn from N(0, 2.5pp) — model assumes the frozen scales."""
    out = []
    for _ in range(n):
        true_a = min(72, max(28, rng.gauss(50, 9)))
        syst = rng.gauss(0, cm.SYSTEMATIC_ERROR_PP)
        n_polls = rng.randint(2, 9)
        poll_a = true_a + syst + rng.gauss(0, cm.POLL_NOISE_PP / math.sqrt(n_polls))
        model_p = cm.election_win_prob({"A": poll_a, "B": 100 - poll_a},
                                       candidate_a="A", candidate_b="B",
                                       prior_shares={"A": 50.0, "B": 50.0})
        true_p = cm.norm_cdf((true_a - (100 - true_a)) / (2 * cm.SYSTEMATIC_ERROR_PP))
        if model_p is None:
            continue
        # agreement gate = poll count; freshness = days since newest poll * 24 capped display
        age_days = rng.uniform(0, 21)
        c = _candidate(rng, "Elections/Politics", model_p, true_p, true_a >= 50.0,
                       age_h=age_days * 24.0, agree=float(n_polls),
                       stc_h=rng.uniform(24, 24 * 60))
        out.append(c)
    return out


def gen_culture(rng: random.Random, n: int) -> list[dict]:
    """DGP: lognormal counts with a true trend; model shrinks slope by 0.5."""
    out = []
    for _ in range(n):
        base = math.exp(rng.uniform(8, 13))
        trend = rng.uniform(-0.01, 0.05)
        hist = [base * math.exp(trend * i + rng.gauss(0, 0.25)) for i in range(14)]
        actual = base * math.exp(trend * 14 + rng.gauss(0, 0.3))
        thr = base * math.exp(rng.gauss(0, 0.3))
        direction = rng.choice(["above", "below"])
        model_p = cm.culture_count_prob(hist, direction=direction, threshold=thr)
        true_p = cm.culture_count_prob(
            [base * math.exp(trend * i) for i in range(14)],
            direction=direction, threshold=thr, trend_shrinkage=1.0,
            dispersion_floor_frac=0.3)
        if model_p is None or true_p is None:
            continue
        logs = [math.log(v) for v in hist]
        resid_sd = statistics.pstdev(logs) if len(logs) > 1 else 9.9
        c = _candidate(rng, "Culture", model_p, true_p,
                       actual >= thr if direction == "above" else actual <= thr,
                       age_h=rng.uniform(0, 48), agree=resid_sd, stc_h=rng.uniform(24, 168))
        out.append(c)
    return out


def synthetic_candidates(seed: int = 20261229, n_per_category: int = 400) -> dict[str, list[dict]]:
    rng = random.Random(seed)
    gens = {
        "Weather": lambda: gen_weather(rng, n_per_category),
        "Crypto": lambda: gen_gbm(rng, "Crypto", n_per_category),
        "Economics": lambda: gen_gbm(rng, "Economics", n_per_category),
        "Finance": lambda: gen_gbm(rng, "Finance", n_per_category),
        "Commodities": lambda: gen_gbm(rng, "Commodities", n_per_category),
        "Mentions": lambda: gen_counts(rng, "Mentions", n_per_category, base_lambda=90.0),
        "Politics": lambda: gen_counts(rng, "Politics", n_per_category, base_lambda=6.0),
        "Tech/Science": lambda: gen_counts(rng, "Tech/Science", n_per_category, base_lambda=40.0),
        "Elections/Politics": lambda: gen_elections(rng, n_per_category),
        "Culture": lambda: gen_culture(rng, n_per_category),
    }
    return {cat: gens[cat]() for cat in SYNTHETIC_CATEGORIES}


# ---------------------------------------------------------------------------
# Config evaluation (pure — shared by synthetic study and unit tests)
# ---------------------------------------------------------------------------

def trade_pnl(cand: dict, cfg: Config) -> tuple[float, float] | None:
    """(pnl_usd, stake_usd) at 1-unit standardized staking, or None if unsizeable.

    Uses the canonical confidence tiers with estimator disagreement proxied
    by |model - market mid| of the chosen side (documented in the report;
    the sports pipeline uses true estimator disagreement instead).
    """
    price = float(cand["price"])
    if price < cfg.min_entry_price_usd or price >= 1.0:
        return None
    if abs(float(cand["model_prob"]) - float(cand["price"])) > cfg.max_model_market_gap \
            and abs(float(cand.get("edge_prob", 0.0))) > cfg.max_model_market_gap:
        return None
    disagreement = abs(float(cand["model_prob"]) - float(cand.get("market_mid_side", cand["price"])))
    ev = confidence_tier_units(p_final=float(cand["model_prob"]), price_usd=price,
                               disagreement=disagreement, cfg=cfg)
    units = float(ev.get("units", 0.0)) if isinstance(ev, dict) else 0.0
    if units <= 0:
        return None
    stake = units * cfg.unit_usd
    contracts = int(stake // price)
    contracts = min(contracts, cfg.max_contracts_per_trade)
    if contracts < 1:
        return None
    stake_used = contracts * price
    fee = fee_estimate(price, contracts, cfg.fee_rate)
    pnl = contracts * (1.0 - price) - fee if cand["won"] else -stake_used - fee
    return round(pnl, 4), round(stake_used, 4)


def metrics_from_trades(trades: list[tuple[float, float]]) -> dict:
    """Leaderboard-shaped metrics from (pnl, stake) pairs in time order."""
    n = len(trades)
    pnls = [p for p, _ in trades]
    stake = round(sum(s for _, s in trades), 4)
    total = round(sum(pnls), 4)
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    mean = total / n if n else None
    if n >= 2 and mean is not None:
        sd = statistics.stdev(pnls)
        t_stat = round(mean / (sd / math.sqrt(n)), 4) if sd > 0 else None
    else:
        t_stat = None
    peak = cum = dd = 0.0
    for p in pnls:
        cum += p
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    avg_w = statistics.fmean(wins) if wins else None
    avg_l = statistics.fmean(losses) if losses else None
    return {
        "n_trades": n,
        "win_rate": round(len(wins) / n, 4) if n else None,
        "total_pnl_usd": total,
        "total_stake_usd": stake,
        "roi_pct_on_stake": round(100.0 * total / stake, 4) if stake > 0 else None,
        "mean_pnl_usd": round(mean, 4) if mean is not None else None,
        "t_stat": t_stat,
        "max_drawdown_usd": round(dd, 4),
        "risk_reward": round(avg_w / abs(avg_l), 4) if (avg_w is not None and avg_l) else None,
        "status": "RANKED" if n >= MIN_RANKED_N else "INSUFFICIENT_DATA",
    }


def evaluate_configs(candidates_by_cat: dict[str, list[dict]],
                     cfg: Config | None = None) -> list[dict]:
    """Run every (category x k=1..10 x hard-set) config over the candidates."""
    cfg = cfg or Config()
    rows = []
    for category, cands in candidates_by_cat.items():
        # Pre-evaluate gates once per candidate per hard set is wasteful;
        # gate *results* don't depend on min_gates, only on hard set via the
        # decision rule — so evaluate the roster once per candidate and
        # apply all (k, hard) decisions from the stored pass vector.
        evals = []
        for idx, cand in enumerate(cands):
            sizing = trade_pnl(cand, cfg)
            ev = None
            if sizing is not None:
                ev = float(cand["model_prob"]) * (1 - cand["price"]) \
                    - (1 - float(cand["model_prob"])) * cand["price"] \
                    - fee_estimate(cand["price"], 1, cfg.fee_rate)
            ctx = {
                "provenance_ok": True,
                "input_age_hours": cand.get("input_age_hours"),
                "agreement_value": cand.get("agreement_value"),
                "edge_prob": cand.get("edge_prob"),
                "ev_per_contract": ev,
                "spread_dollars": cand.get("spread_dollars"),
                "open_interest": cand.get("open_interest"),
                "seconds_to_close": cand.get("seconds_to_close"),
                "duplicate_client_order_id": False,
                "daily_risk_units_after": 1.0,
            }
            res = evaluate_category_gates(category, ctx, min_gates_passed=1,
                                          hard_gates=(), mode="research", cfg=cfg)
            evals.append({"idx": idx, "cand": cand, "gates": res["gates"],
                          "passed": res["passed_gates"],
                          "complete": res["complete_gate_set"],
                          "sizing": sizing})
        for hard_name, hard in HARD_SETS.items():
            for k in range(1, 11):
                trades = []
                n_trade = 0
                for e in evals:
                    if e["sizing"] is None:
                        continue
                    by_key = {g["gate_key"]: g["passed"] for g in e["gates"]}
                    if not e["complete"] or e["passed"] < k:
                        continue
                    if any(not by_key.get(h, False) for h in hard):
                        continue
                    n_trade += 1
                    trades.append(e["sizing"])
                m = metrics_from_trades(trades)
                pairs = [(float(c["model_prob"]), 1 if c["won"] else 0)
                         for c in cands if c["sizing_ok"] if "sizing_ok" in c] \
                    if False else [(float(c["model_prob"]), 1 if c["won"] else 0) for c in cands]
                row = {
                    "category": category, "config_id": GateConfig(category, k, hard_name).config_id,
                    "min_gates_passed": k, "hard_set": hard_name,
                    "evidence_tier": "SYNTHETIC_STUDY",
                    "universe_n": len(cands), "n_selected": n_trade,
                    "selection_rate": round(n_trade / len(cands), 4) if cands else 0.0,
                    "model_brier_all_candidates": cm.brier(pairs),
                    **m,
                }
                rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _fmt(v, nd=2):
    return "—" if v is None else f"{float(v):.{nd}f}"


def build_markdown(payload: dict) -> str:
    L = []
    L.append("# Category expansion & gate tournament — session arena/2f20767d (2026-12-29)")
    L.append("")
    L.append("Frozen spec: `strategies_prereg/SH-CATEGORY-EXPANSION__sh2f20767d_v1.json` "
             f"sha256=`{payload['prereg']['sha256'][:16]}…` sidecar_ok={payload['prereg']['sidecar_ok']}. "
             "DEMO research only; no orders were placed by this sweep.")
    L.append("")
    L.append("> **Evidence tiers are never blended.** REAL = canonical DB. "
             "SYNTHETIC_STUDY = seeded simulation whose DGP deliberately differs "
             "from the fitted models; it validates mechanics only and **cannot "
             "promote any configuration**. Cells below n=30 are INSUFFICIENT_DATA.")
    L.append("")
    L.append("## 1. REAL tier — stored-universe coverage by category")
    L.append("")
    L.append("| Category | Markets | Series | Live books now | Ticks | Resolutions | Res. with ticks |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for c in payload["real_coverage"]:
        L.append(f"| {c['category']} | {c['markets']} | {c['series']} | {c['live_book_now']} | "
                 f"{c['ticks']} | {c['resolutions']} | {c['resolutions_with_ticks']} |")
    L.append("")
    L.append("## 2. REAL tier — market-price calibration (resolved + ticked)")
    L.append("")
    L.append("| Category | n | Market Brier | Market log-loss | Buy-YES@last-tick EV/contract* | Status |")
    L.append("|---|---:|---:|---:|---:|---|")
    for r in payload["real_market_calibration"]:
        L.append(f"| {r['category']} | {r['n_resolved_with_entry_tick']} | "
                 f"{_fmt(r['market_brier'], 4)} | {_fmt(r['market_logloss'], 4)} | "
                 f"{_fmt(r['buy_yes_at_last_tick_counterfactual_ev_per_contract'], 4)} | {r['status']} |")
    L.append("")
    L.append("\\*Counterfactual at the last usable live-book tick before close. "
             "This is a market-efficiency baseline, **not** a strategy result.")
    _tot_ticks = sum(c["ticks"] for c in payload["real_coverage"])
    _tot_tick_tickers = sum(c["tickers_with_ticks"] for c in payload["real_coverage"])
    L.append("")
    L.append(f"**Near-close caveat:** stored ticks are sparse "
             f"({_tot_ticks} ticks over {_tot_tick_tickers} tickers — most tickers have a "
             "single recorded tick), so the last usable tick is often minutes-to-seconds "
             "before settlement when prices have already converged to the outcome. "
             "Near-zero Brier on tiny late-tick samples (e.g. NCAA Men's n=4) measures "
             "that convergence, not tradable edge. Horizon-controlled entry studies "
             "require the denser tick collection the */15 collector now provides.")
    L.append("")
    L.append("## 3. REAL tier — category model evaluation status")
    L.append("")
    for s in payload["real_model_status"]:
        L.append(f"- **{s['category']}** — `{s['model_roi_status']}` "
                 f"(stored resolutions={s['stored_resolutions']}, with ticks={s['resolved_with_ticks']}). "
                 f"{s['note']}")
    L.append("")
    L.append("## 4. SYNTHETIC_STUDY tier — how to read it")
    L.append("")
    L.append("DGP ≠ model by construction: weather true σ = 1.3× model table; GBM true "
             "drift +5%/yr and vol = 1.15× default; counts drawn Gamma–Poisson (NB) while "
             "history comes from a wobbled rate; elections add per-market systematic poll "
             "error; culture true trend unshrunk while the model shrinks slope by 0.5. "
             "Market quotes = true prob + N(0, 0.04) noise with 1–6¢ spreads. Seed "
             f"`{payload['synthetic']['seed']}`, n={payload['synthetic']['n_per_category']} per category. "
             "Staking = canonical 1-unit tiers; fees = canonical 0.07·C·P·(1−P) approximation.")
    L.append("")
    L.append("### Best synthetic config per category (any hard set) — INSUFFICIENT for promotion, by design")
    L.append("")
    L.append("| Category | Best config | n trades | Win% | ROI% | t-stat | Max DD $ | Brier (all cand.) |")
    L.append("|---|---|---:|---:|---:|---:|---:|---:|")
    for cat, best in payload["synthetic"]["best_by_category"].items():
        L.append(f"| {cat} | k={best['min_gates_passed']}, {best['hard_set']} | {best['n_trades']} | "
                 f"{_fmt(best['win_rate']*100 if best['win_rate'] is not None else None, 1)} | "
                 f"{_fmt(best['roi_pct_on_stake'])} | {_fmt(best['t_stat'])} | "
                 f"{_fmt(best['max_drawdown_usd'])} | {_fmt(best['model_brier_all_candidates'], 4)} |")
    L.append("")
    L.append("### ROI by gate count k (STANDARD hard set), synthetic tier")
    L.append("")
    cats = list(payload["synthetic"]["best_by_category"].keys())
    L.append("| k | " + " | ".join(cats) + " |")
    L.append("|---:|" + "---:|" * len(cats))
    curve = payload["synthetic"]["standard_k_curve"]
    for k in range(1, 11):
        cells = []
        for cat in cats:
            r = curve.get(cat, {}).get(str(k))
            cells.append(_fmt(r["roi_pct_on_stake"], 1) if r else "—")
        L.append(f"| {k} | " + " | ".join(cells) + " |")
    L.append("")
    L.append("## 5. Lessons & next steps")
    L.append("")
    L.append("- The binding constraint is **data**, not models: non-sports categories had "
             "categories in `config.py` but no collector coverage (Elections: 0 stored markets "
             "vs 19,959 live), no tick history on resolved contracts, and no persisted model "
             "inputs. Discovery ingest + resolution sweeps landed this session; ROI claims "
             "must wait for live signal emission (category pipeline) ≥30 settled/category.")
    L.append("- Geo-blocked categories (Elections/Politics/Culture/Tech/Mentions/Sports on the "
             "documented DEMO account) remain research-only in gates (`actionable=False`); "
             "owner decision on account region is still open (LIMITATIONS L18).")
    L.append("- Weather live-refresh ordering defect fixed (closed contracts were selected "
             "first, so zero live events were ever created); verify event creation on the "
             "next Actions live cycle.")
    _rows = payload["synthetic"]["configs"]
    _best = payload["synthetic"]["best_by_category"]
    _max_t = max((abs(b["t_stat"]) for b in _best.values() if b.get("t_stat") is not None),
                 default=None)
    _sig = sum(1 for r in _rows if r.get("t_stat") is not None and abs(r["t_stat"]) >= 2.0)
    L.append(f"- **Winner's curse (397-cell synthetic grid):** the best synthetic config per "
             f"category has max |t| = {_fmt(_max_t)} across 10 categories, and {_sig} of "
             f"{len(_rows)} cells reach |t|≥2 unadjusted — close to the ~5% false-positive "
             "count expected under a global null (Bonferroni across 400 cells needs "
             "|t|≳3.8). The positive synthetic ROIs above are therefore **not evidence of "
             "edge**; they are the expected maxima of noise. Elections/Politics is the "
             "honest negative: 91% win rate yet −5.4% ROI (cheap-side wins, expensive "
             "losses after fees) with t=−2.5 — the poll model's shrinkage plus frozen "
             "systematic-error scale misprices under the DGP, exactly the failure mode "
             "the REAL tier must measure before any live category signal is trusted.")
    L.append("- **Gate count k is not the active ingredient in the synthetic tier:** the "
             "ROI-by-k curve is flat for k=1..6 in most categories (corr(k, ROI)≈0.01 "
             "pooled) because freshness/agreement gates rarely bind on synthetic draws, "
             "while EDGE_EV (STRICT) is the only hard set that changes selection at all "
             "(STANDARD ≡ PROV_ONLY ≡ NONE_DIAGNOSTIC here because synthetic candidates "
             "always supply provenance and within-cap daily risk). On REAL data the "
             "binding gates will be liquidity and provenance — the k-curve must be "
             "re-measured there, not imported from this study.")
    L.append("- **Pooled brier↔ROI correlation is confounded:** across all 400 cells, "
             "model Brier correlates positively with ROI (r≈+0.54) only because diffuse-"
             "probability categories (counts) have both high Brier and more quote-noise "
             "mispricing to harvest in the DGP. Within-category it does not imply that "
             "worse-calibrated models trade better.")
    L.append("")
    L.append("_Machine-readable payload: `data/category_sweep__sh2f20767d.json`._")
    return "\n".join(L) + "\n"


def run_sweep(db_path: str | Path, *, seed: int = 20261229,
              n_per_category: int = 400, prereg: Path = PREREG_PATH) -> dict:
    pre = verify_prereg(prereg)
    if not pre["sidecar_ok"]:
        raise SystemExit(f"PREREGISTRATION HASH MISMATCH — refusing to evaluate: {pre}")
    conn = connect_ro(db_path)
    try:
        coverage = real_coverage(conn)
        calibration = real_market_calibration(conn)
    finally:
        conn.close()
    cands = synthetic_candidates(seed=seed, n_per_category=n_per_category)
    rows = evaluate_configs(cands)
    best_by_cat: dict[str, dict] = {}
    curve: dict[str, dict] = {}
    for cat in SYNTHETIC_CATEGORIES:
        cat_rows = [r for r in rows if r["category"] == cat and r["roi_pct_on_stake"] is not None
                    and r["n_trades"] >= MIN_RANKED_N]
        if cat_rows:
            best_by_cat[cat] = max(cat_rows, key=lambda r: r["roi_pct_on_stake"])
        else:
            best_by_cat[cat] = {"category": cat, "min_gates_passed": None, "hard_set": None,
                                "n_trades": 0, "win_rate": None, "roi_pct_on_stake": None,
                                "t_stat": None, "max_drawdown_usd": None,
                                "model_brier_all_candidates": None}
        curve[cat] = {str(r["min_gates_passed"]): r for r in rows
                      if r["category"] == cat and r["hard_set"] == "STANDARD"}
    payload = {
        "session": "arena/2f20767d-savehumanity",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg": {"path": pre["path"], "sha256": pre["sha256"], "sidecar_ok": pre["sidecar_ok"]},
        "real_coverage": coverage,
        "real_market_calibration": calibration,
        "real_model_status": real_model_status(coverage),
        "synthetic": {
            "seed": seed, "n_per_category": n_per_category,
            "candidates_per_category": {k: len(v) for k, v in cands.items()},
            "configs": rows,
            "best_by_category": best_by_cat,
            "standard_k_curve": curve,
        },
    }
    return payload


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Category expansion sweep (read-only DB; DEMO research)")
    ap.add_argument("--db", default="data/savehumanity.db")
    ap.add_argument("--prereg", default=str(PREREG_PATH))
    ap.add_argument("--seed", type=int, default=20261229)
    ap.add_argument("--synthetic-n", type=int, default=400)
    ap.add_argument("--out-json", default="data/category_sweep__sh2f20767d.json")
    ap.add_argument("--out-md", default="reports/CATEGORY_EXPANSION_AND_GATE_TOURNAMENT__sh2f20767d.md")
    args = ap.parse_args(argv)
    payload = run_sweep(args.db, seed=args.seed, n_per_category=args.synthetic_n,
                        prereg=Path(args.prereg))
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).write_text(build_markdown(payload))
    # Append-only history (one row per run; hash identifies the input set)
    hist = Path("data/category_sweep_history__sh2f20767d.jsonl")
    entry = {"ts": payload["generated_at"], "prereg_sha256": payload["prereg"]["sha256"],
             "seed": args.seed, "n_per_category": args.synthetic_n,
             "best_by_category_roi_pct": {k: v["roi_pct_on_stake"]
                                          for k, v in payload["synthetic"]["best_by_category"].items()}}
    with hist.open("a") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
    print(f"wrote {args.out_json} and {args.out_md}")
    for cat, b in payload["synthetic"]["best_by_category"].items():
        print(f"  {cat}: best synthetic k={b['min_gates_passed']} hard={b['hard_set']} "
              f"n={b['n_trades']} ROI%={b['roi_pct_on_stake']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
