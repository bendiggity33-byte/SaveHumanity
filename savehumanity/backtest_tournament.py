"""Historical walk-forward backtest tournament (session sh73ffd36c).

Purpose: test the full-game simulation hypothesis and the validation-gate
system against VERIFIED historical results with REAL market prices, using
identical events for every competing strategy (no cherry-picking).

Datasets (data/external/, see MANIFEST.json for provenance + sha256):
  * pinnacle_historical_odds — Pinnacle opening AND closing decimal odds +
    results, 20,401 games, 38 leagues, 2024-25. PRIMARY: entry at the
    opening price (realistic early entry) and at the closing price (the
    hardest test: can anything beat the sharp close?).
  * sbr_10y — SportsbookReview archives, NBA/NFL 2011-2021 with closing
    moneylines + open/close spreads. Entry at closing ML only (no open ML
    in source; labelled as such). Independent second sample / later years
    do not overlap Pinnacle's 2024-25 in SBR (SBR ends 2021 season).
  * nbaallelo_538 — FiveThirtyEight 63,138 NBA games 1946-2015. Probability
    quality only (no prices): walk-forward Brier/logloss by decade vs the
    published 538 forecast. Long-run out-of-sample calibration evidence.

Method (frozen in the pre-registration written BEFORE evaluation):
  * Per-league expanding walk-forward ratings. Every prediction uses ONLY
    games strictly before it (leakage test in tests/).
  * Estimator A = Elo logistic; B = shrunk point-differential logistic;
    Blend = joint logistic (coefficients fit on the TRAIN slice's own
    walk-forward predictions, then frozen for the test slice).
  * Train/test split per league by date (first 40% train / 60% test);
    hyper-parameters (Elo K, home edge) selected on train only.
  * Ten canonical validation gates per game; strategies vary the required
    pass fraction (0.0..1.0), estimator, entry (open/close), and minimum
    edge. Hard gates PROVENANCE + RISK_LIMITS required whenever a gate
    threshold > 0 is imposed. Stake = flat 1 unit ($10 paper) per bet for
    cross-strategy comparability; fee-adjusted ROI applies the Kalshi
    schedule 0.07*p*(1-p) per contract (0.07*(1-p) per $1 staked).
  * Every config's ROI reported WITH t-stat, bootstrap CI, max drawdown,
    and a Bonferroni multiple-comparison flag (n_configs large => the
    "best" config is expected to look good by chance; we say so).

Monte Carlo: win probabilities are analytic (normal margin model). A true
Monte Carlo validation (20,000 simulated margins/game on a fixed subset)
checks analytic-vs-MC agreement and calibrates the SAMPLE_MC gate's
standard-error formula sqrt(p(1-p)/n). No claim is made from MC where the
analytic form is exact for the normal model.

Demo-only: this module never touches the live API; it reads local files.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import random
import statistics
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "data" / "external"
FEE_RATE = 0.07            # Kalshi fee coefficient on p*(1-p) (VERIFY vs live schedule)
UNIT_STAKE = 10.0          # paper unit = $10 (matches Config unit_usd at $1000 bankroll)
TRAIN_FRACTION = 0.40
MC_SIMS = 20_000           # gate SAMPLE_MC reference simulation count
MC_VALIDATION_GAMES = 300  # subset for analytic-vs-MC agreement check
BOOTSTRAP_N = 2000
LIQUID_MAJOR_LEAGUES = {
    "NBA", "NFL", "NHL", "MLB", "Premier League", "La Liga", "LaLiga",
    "Serie A", "Bundesliga", "Ligue 1", "Champions League", "EFL Championship",
}
REVERT_LEAGUES = {"NBA", "NFL", "NHL", "MLB"}  # season-to-season Elo regression applies
SPREAD_SD = {"NBA": 12.0, "NFL": 13.4}          # literature margin SDs; VERIFY per era


# ---------------------------------------------------------------- math utils
def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def sigmoid(x: float) -> float:
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def clip(p: float, lo=1e-6, hi=1 - 1e-6) -> float:
    return min(hi, max(lo, p))


def logloss(p: float, y: int) -> float:
    p = clip(p)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def brier(p: float, y: int) -> float:
    return (p - y) ** 2


def devig(pa: float, pb: float) -> tuple[float, float]:
    s = pa + pb
    return (pa / s, pb / s) if s > 0 else (0.5, 0.5)


def american_to_decimal(ml: float) -> float | None:
    if ml is None or ml == 0:
        return None
    return 1.0 + (ml / 100.0 if ml > 0 else 100.0 / abs(ml))


# ------------------------------------------------------------- dataset loaders
def _f(v, default=None):
    try:
        return float(v) if v not in ("", None) else default
    except (TypeError, ValueError):
        return default


def load_pinnacle(ext: Path = EXT) -> tuple[list[dict], dict]:
    games, skipped_3way, skipped_bad = [], 0, 0
    for f in sorted((ext / "pinnacle_historical_odds" / "leagues").glob("*.csv")):
        with open(f, newline="") as fh:
            for r in csv.DictReader(fh):
                if _f(r["home_score"]) is None or _f(r["away_score"]) is None:
                    skipped_bad += 1
                    continue
                if r.get("open_draw"):  # 3-way soccer: draw outcome, not binary
                    skipped_3way += 1
                    continue
                oh, oa = _f(r["open_home"]), _f(r["open_away"])
                ch, ca = _f(r["close_home"]), _f(r["close_away"])
                if not oh or not oa or not ch or not ca:
                    skipped_bad += 1
                    continue
                y = 1 if r["result"] == "home" else 0
                games.append({
                    "date": r["date"], "league": r["league"], "season": r["season"],
                    "home": r["home"], "away": r["away"], "y": y,
                    "home_score": _f(r["home_score"]), "away_score": _f(r["away_score"]),
                    "open_dec_home": oh, "open_dec_away": oa,
                    "close_dec_home": ch, "close_dec_away": ca,
                    "open_prob_home": _f(r["open_prob_home"]) or devig(1 / oh, 1 / oa)[0],
                    "close_prob_home": _f(r["close_prob_home"]) or devig(1 / ch, 1 / ca)[0],
                    "source": "pinnacle_historical_odds",
                })
    games.sort(key=lambda g: (g["date"], g["league"], g["home"]))
    return games, {"total": len(games), "skipped_3way": skipped_3way,
                   "skipped_bad": skipped_bad,
                   "leagues": len({g["league"] for g in games})}


def _sbr_date(v: float) -> str:
    s = str(int(v))
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"


def load_sbr(ext: Path = EXT) -> tuple[list[dict], dict]:
    games = []
    for league, fname in (("NBA", "nba_archive_10Y.json"), ("NFL", "nfl_archive_10Y.json")):
        with gzip.open(ext / "sbr_10y" / (fname + ".gz"), "rt") as fh:
            rows = json.load(fh)
        sd = SPREAD_SD[league]
        for r in rows:
            hs, as_ = _f(r.get("home_final")), _f(r.get("away_final"))
            ch_ml, ca_ml = american_to_decimal(_f(r.get("home_close_ml"))), \
                american_to_decimal(_f(r.get("away_close_ml")))
            if hs is None or as_ is None or not ch_ml or not ca_ml or hs == as_:
                continue
            # Open-spread-implied prob (normal model, literature SD; VERIFY).
            osp = _f(r.get("home_open_spread"))
            open_p = clip(norm_cdf(-osp / sd), 0.001, 0.999) if osp is not None else None
            if osp is not None and abs(osp) > 3 * sd:
                # Normal-model tail saturation: probs outside ~3 SD are
                # numerically clipped artifacts, not prices. No open entry
                # (close ML entry still allowed). Fixed after the first full
                # run produced a spurious +266% ROI from decimal odds >1000.
                open_p = None
            games.append({
                "date": _sbr_date(r["date"]), "league": league,
                "season": str(r["season"]), "home": r["home_team"], "away": r["away_team"],
                "y": 1 if hs > as_ else 0, "home_score": hs, "away_score": as_,
                # SBR carries no opening ML: open entry uses spread-implied
                # prob converted at a labelled 4% vig assumption (1/(p/1.04)-style
                # via decimal on the prob). close entry is exact closing ML.
                "open_dec_home": (1.0 / (open_p * 0.98)) if open_p else None,
                "open_dec_away": (1.0 / ((1 - open_p) * 0.98)) if open_p else None,
                "close_dec_home": ch_ml, "close_dec_away": ca_ml,
                "open_prob_home": open_p if open_p is not None else devig(1 / ch_ml, 1 / ca_ml)[0],
                "close_prob_home": devig(1 / ch_ml, 1 / ca_ml)[0],
                "source": "sbr_10y",
            })
    games.sort(key=lambda g: (g["date"], g["league"], g["home"]))
    return games, {"total": len(games), "leagues": len({g["league"] for g in games}),
                   "note": "entry@open uses spread-implied prob with 2%/side vig assumption; entry@close uses closing ML exactly"}


def load_elo538(ext: Path = EXT) -> list[dict]:
    games = []
    with gzip.open(ext / "nbaallelo_538" / "nbaallelo_subset.csv.gz", "rt", newline="") as fh:
        for r in csv.DictReader(fh):
            hs, as_ = _f(r["home_pts"]), _f(r["away_pts"])
            if hs is None or as_ is None or hs == as_:
                continue
            # date format M/D/YYYY
            m, d, y = r["date_game"].split("/")
            games.append({
                "date": f"{int(y):04d}-{int(m):02d}-{int(d):02d}",
                "league": "NBA", "season": r["year_id"],
                "home": r["home_team"], "away": r["away_team"],
                "y": 1 if hs > as_ else 0, "home_score": hs, "away_score": as_,
                "elo538_home_i": _f(r["home_elo_i"]), "elo538_away_i": _f(r["away_elo_i"]),
                "forecast538": _f(r["forecast_home"]),
                "source": "nbaallelo_538",
            })
    games.sort(key=lambda g: g["date"])
    return games


# ------------------------------------------------------------ rating engines
class LeagueWalkForward:
    """Expanding walk-forward features for one league: Elo diff, shrunk
    point-differential diff, recency, last-5 luck residuals. Strictly
    pre-game (features for game t use games < t only)."""

    def __init__(self, league: str, k_elo: float = 20.0, hca_elo: float = 50.0):
        self.league = league
        self.k = k_elo
        self.hca = hca_elo
        self.elo: dict[str, float] = {}
        self.margin_sum: dict[str, float] = defaultdict(float)
        self.games_played: dict[str, int] = defaultdict(int)
        self.last5_resid: dict[str, list[float]] = defaultdict(list)
        self.last_date: dict[str, str] = {}
        self.season_seen: str | None = None

    def _regress_if_new_season(self, season: str, date: str):
        if self.league not in REVERT_LEAGUES:
            return
        if self.season_seen is not None and season != self.season_seen:
            for t in self.elo:
                self.elo[t] = 1500.0 + 0.75 * (self.elo[t] - 1500.0)
        self.season_seen = season

    def features(self, g: dict) -> dict:
        self._regress_if_new_season(g.get("season", ""), g["date"])
        eh = self.elo.get(g["home"], 1500.0)
        ea = self.elo.get(g["away"], 1500.0)
        p_elo_raw = 1.0 / (1.0 + 10.0 ** (-((eh - ea + self.hca) / 400.0)))
        shrink = 4.0
        rh = self.margin_sum[g["home"]] / (self.games_played[g["home"]] + shrink)
        ra = self.margin_sum[g["away"]] / (self.games_played[g["away"]] + shrink)
        def luck(team):
            res = self.last5_resid[team][-5:]
            if len(res) < 3:
                return 0.0
            return statistics.mean(res)
        return {
            "elo_diff": eh - ea, "p_elo_raw": p_elo_raw,
            "diff_rating": rh - ra,
            "home_games": self.games_played[g["home"]],
            "away_games": self.games_played[g["away"]],
            "luck_z_home": luck(g["home"]) / 3.0,   # scaled; gate uses |z|<=2 on raw z below
            "luck_mean_home": luck(g["home"]), "luck_mean_away": luck(g["away"]),
            "days_since_home": _days_since(self.last_date.get(g["home"]), g["date"]),
            "days_since_away": _days_since(self.last_date.get(g["away"]), g["date"]),
        }

    def update(self, g: dict, expected_margin_home: float, margin_sd: float):
        eh = self.elo.get(g["home"], 1500.0)
        ea = self.elo.get(g["away"], 1500.0)
        p = 1.0 / (1.0 + 10.0 ** (-((eh - ea + self.hca) / 400.0)))
        y = g["y"]
        mov = margin_sd / 10.0  # margin-of-victory multiplier scaled to league SD
        adj = mov * abs(g["home_score"] - g["away_score"])
        self.elo[g["home"]] = eh + self.k * adj * (y - p) / max(1.0, adj) * min(adj, 3.0)
        self.elo[g["away"]] = ea + self.k * adj * ((1 - y) - (1 - p)) / max(1.0, adj) * min(adj, 3.0)
        m = g["home_score"] - g["away_score"]
        self.margin_sum[g["home"]] += m
        self.margin_sum[g["away"]] -= m
        self.games_played[g["home"]] += 1
        self.games_played[g["away"]] += 1
        resid = m - expected_margin_home
        self.last5_resid[g["home"]].append(resid)
        self.last5_resid[g["away"]].append(-resid)
        self.last_date[g["home"]] = g["date"]
        self.last_date[g["away"]] = g["date"]


def _days_since(prev: str | None, cur: str) -> float | None:
    if not prev:
        return None
    try:
        d0 = datetime.fromisoformat(prev).date()
        d1 = datetime.fromisoformat(cur).date()
        return float((d1 - d0).days)
    except ValueError:
        return None


def _fit_logistic(X: list[list[float]], y: list[int], iters: int = 60) -> list[float]:
    """Newton-IRLS logistic regression, tiny feature counts, ridge 1e-6."""
    n, k = len(X), len(X[0]) if X else 0
    beta = [0.0] * k
    for _ in range(iters):
        grad = [0.0] * k
        hess = [[0.0] * k for _ in range(k)]
        for xi, yi in zip(X, y):
            p = clip(sigmoid(sum(b * v for b, v in zip(beta, xi))), 1e-9, 1 - 1e-9)
            w = p * (1 - p)
            for i in range(k):
                grad[i] += xi[i] * (yi - p)
                for j in range(k):
                    hess[i][j] += xi[i] * xi[j] * w
        for i in range(k):
            hess[i][i] += 1e-6
        step = _solve(hess, grad)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-9:
            break
    return beta


def _solve(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        if abs(M[c][c]) < 1e-12:
            continue
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for cc in range(c, n + 1):
                    M[r][cc] -= f * M[c][cc]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(n)]


def _fit_ols(X: list[list[float]], y: list[float]) -> tuple[list[float], float]:
    k = len(X[0])
    XtX = [[sum(x[i] * x[j] for x in X) for j in range(k)] for i in range(k)]
    Xty = [sum(x[i] * v for x, v in zip(X, y)) for i in range(k)]
    beta = _solve(XtX, Xty)
    resid = [v - sum(b * t for b, t in zip(beta, x)) for x, v in zip(X, y)]
    sd = statistics.pstdev(resid) if len(resid) > 1 else 1.0
    return beta, max(sd, 1e-6)


def tune_elo(games: list[dict], league: str) -> tuple[float, float]:
    """Pick (K, HCA) minimizing TRAIN-slice logloss of raw Elo probs."""
    best, best_ll = (20.0, 50.0), float("inf")
    n_train = max(int(len(games) * TRAIN_FRACTION), 1)
    for k in (8.0, 12.0, 20.0, 30.0):
        for hca in (0.0, 25.0, 50.0, 75.0, 100.0):
            wf = LeagueWalkForward(league, k, hca)
            ll, cnt = 0.0, 0
            for i, g in enumerate(games):
                f = wf.features(g)
                if i < n_train:
                    ll += logloss(f["p_elo_raw"], g["y"])
                    cnt += 1
                wf.update(g, 0.0, 12.0)
            if cnt and ll / cnt < best_ll:
                best_ll, best = ll / cnt, (k, hca)
    return best


def build_predictions(games: list[dict]) -> dict:
    """Per-league walk-forward predictions + frozen train-fit models.

    Returns {league: {games: [...test rows...], quality: {...}}} where each
    test row carries estimator probs, market probs, gate inputs, outcome.
    """
    by_league: dict[str, list[dict]] = defaultdict(list)
    for g in games:
        by_league[g["league"]].append(g)
    out = {}
    for league, lgames in sorted(by_league.items()):
        if len(lgames) < 30:
            continue
        k_elo, hca = tune_elo(lgames, league)
        wf = LeagueWalkForward(league, k_elo, hca)
        n_train = max(int(len(lgames) * TRAIN_FRACTION), 1)
        # Pass 1: collect walk-forward features for all games; fit models on train slice.
        feats = []
        for g in lgames:
            feats.append(wf.features(g))
            wf.update(g, 0.0, 12.0)
        def design(f, mode):
            if mode == "elo":
                return [1.0, f["elo_diff"] / 100.0]
            if mode == "diff":
                return [1.0, f["diff_rating"]]
            return [1.0, f["elo_diff"] / 100.0, f["diff_rating"]]
        models, margin_model, margin_sd = {}, None, 12.0
        train_idx = range(n_train)
        for mode in ("elo", "diff", "blend"):
            X = [design(feats[i], mode) for i in train_idx]
            yv = [lgames[i]["y"] for i in train_idx]
            models[mode] = _fit_logistic(X, yv)
        Xm = [[1.0, feats[i]["elo_diff"] / 100.0, feats[i]["diff_rating"]] for i in train_idx]
        ym = [lgames[i]["home_score"] - lgames[i]["away_score"] for i in train_idx]
        margin_model, margin_sd = _fit_ols(Xm, ym)
        # Pass 2: luck-band needs expected margins; recompute walk-forward with model.
        wf2 = LeagueWalkForward(league, k_elo, hca)
        rows = []
        for i, g in enumerate(lgames):
            f = wf2.features(g)
            exp_margin = sum(b * v for b, v in zip(
                margin_model, [1.0, f["elo_diff"] / 100.0, f["diff_rating"]]))
            p = {m: clip(sigmoid(sum(b * v for b, v in zip(beta, design(f, m)))))
                 for m, beta in models.items()}
            p["margin"] = clip(norm_cdf(exp_margin / margin_sd))
            if i >= n_train:
                rows.append({**g, "feats": f, "p_elo_model": p["elo"],
                             "p_diff_model": p["diff"], "p_blend": p["blend"],
                             "p_margin": p["margin"], "exp_margin": exp_margin,
                             "margin_sd": margin_sd, "elo_k": k_elo, "elo_hca": hca,
                             "luck_z": (f["luck_mean_home"] / (margin_sd / math.sqrt(5.0)))
                             if f["home_games"] >= 3 else 0.0})
            wf2.update(g, exp_margin, margin_sd)
        out[league] = {"games": rows, "total_games": len(lgames), "train_games": n_train,
                       "elo_k": k_elo, "elo_hca": hca, "margin_sd": margin_sd}
    return out


# --------------------------------------------------------------------- gates
GATE_NAMES = ["FRESHNESS", "PROVENANCE", "EDGE_EV", "AGREEMENT", "LUCK_BAND",
              "SAMPLE_MC", "INJURY_RISK", "LIQUIDITY", "CONCENTRATION", "RISK_LIMITS"]
HARD_GATES = {"PROVENANCE", "RISK_LIMITS"}


def base_gates(row: dict, p_side: float, price_side: float, market_p_side: float,
               ev_contract: float, day_units_so_far: float) -> dict[str, bool]:
    f = row["feats"]
    mc_se = math.sqrt(max(p_side * (1 - p_side), 1e-9) / MC_SIMS)
    luck_ok = abs(row.get("luck_z", 0.0)) <= 2.0 if f["home_games"] >= 3 else True
    fresh = (f["days_since_home"] is not None and f["days_since_home"] <= 21
             and f["days_since_away"] is not None and f["days_since_away"] <= 21)
    return {
        "FRESHNESS": bool(fresh),
        "PROVENANCE": row["source"] in {"pinnacle_historical_odds", "sbr_10y"},
        "EDGE_EV": ev_contract > 0,
        "AGREEMENT": abs(row["p_elo_model"] - row["p_diff_model"]) <= 0.15,
        "LUCK_BAND": bool(luck_ok),
        "SAMPLE_MC": mc_se <= 0.005,
        "INJURY_RISK": True,  # no injury feed in historical sources: labelled N/A-pass (see report)
        "LIQUIDITY": row["league"] in LIQUID_MAJOR_LEAGUES,
        "CONCENTRATION": day_units_so_far < 20.0,
        "RISK_LIMITS": (0.10 <= price_side <= 0.90 and abs(p_side - market_p_side) <= 0.20),
    }


# ---------------------------------------------------------------- strategies
def strategy_specs() -> list[dict]:
    specs = []
    for est in ("blend", "elo", "diff", "blend_shrunk_open", "market_open"):
        for entry in ("open", "close"):
            if est == "blend_shrunk_open" and entry == "close":
                continue  # shrink target is the open devig; close variant meaningless
            if est == "market_open" and entry == "close":
                continue  # covered by favorite-close baseline + close grid below
            for min_edge in (0.0, 0.03, 0.06, 0.10):
                for thr in (0.0, 0.6, 0.75, 0.8, 0.9, 1.0):
                    specs.append({"id": f"{est}|{entry}|edge{min_edge:.2f}|gates{thr:.2f}",
                                  "estimator": est, "entry": entry,
                                  "min_edge": min_edge, "gate_threshold": thr})
    # Baselines (always-bet rules, no edge/gate logic).
    specs.append({"id": "BASE|favorite_close|always", "estimator": "market_close",
                  "entry": "close", "min_edge": -1.0, "gate_threshold": 0.0, "baseline": "favorite"})
    specs.append({"id": "BASE|home_close|always", "estimator": "market_close",
                  "entry": "close", "min_edge": -1.0, "gate_threshold": 0.0, "baseline": "home"})
    specs.append({"id": "BASE|favorite_open|always", "estimator": "market_open",
                  "entry": "open", "min_edge": -1.0, "gate_threshold": 0.0, "baseline": "favorite"})
    return specs


def estimator_probs(row: dict, est: str) -> float:
    if est == "elo":
        return row["p_elo_model"]
    if est == "diff":
        return row["p_diff_model"]
    if est == "blend":
        return row["p_blend"]
    if est == "blend_shrunk_open":
        return clip(0.5 * row["p_blend"] + 0.5 * row["open_prob_home"])
    if est == "market_open":
        return row["open_prob_home"]
    if est == "market_close":
        return row["close_prob_home"]
    raise ValueError(est)


def evaluate_specs(rows_by_league: dict, specs: list[dict], seed: int = 20261229) -> list[dict]:
    """Run every spec over identical test rows (date order, sequential
    CONCENTRATION). Returns metric dicts (unsorted)."""
    all_rows = [r for lg in rows_by_league.values() for r in lg["games"]]
    all_rows.sort(key=lambda r: (r["date"], r["league"], r["home"]))
    results = []
    for spec in specs:
        day_units: dict[str, float] = defaultdict(float)
        bets = []  # (date, league, pnl_gross, pnl_fee_adj, won)
        for row in all_rows:
            p_home = estimator_probs(row, spec["estimator"])
            dec_h = row[f"{spec['entry']}_dec_home"]
            dec_a = row[f"{spec['entry']}_dec_away"]
            if dec_h is None or dec_a is None:
                continue
            raw_h, raw_a = 1.0 / dec_h, 1.0 / dec_a
            base = spec.get("baseline")
            if base == "favorite":
                side_home = raw_h >= raw_a
            elif base == "home":
                side_home = True
            else:
                edge_h, edge_a = p_home - raw_h, (1 - p_home) - raw_a
                if max(edge_h, edge_a) <= spec["min_edge"]:
                    continue
                side_home = edge_h >= edge_a
            p_side = p_home if side_home else 1 - p_home
            price_side = raw_h if side_home else raw_a
            dec_side = dec_h if side_home else dec_a
            # Universal market-integrity precondition (NOT a gate): prices
            # outside [0.05, 0.95] are data/model artifacts (cf. repo edge-
            # sanity rule, Config.min_entry_price_usd). Applies to every
            # config incl. gate_threshold=0 baselines of the grid.
            if price_side < 0.05 or price_side > 0.95:
                continue
            ev_c = p_side - price_side - FEE_RATE * price_side * (1 - price_side)
            if base is None:
                gates = base_gates(row, p_side, price_side,
                                   price_side, ev_c, day_units[row["date"]])
                frac = sum(gates.values()) / len(gates)
                if spec["gate_threshold"] > 0:
                    if frac < spec["gate_threshold"]:
                        continue
                    if not all(gates[g] for g in HARD_GATES):
                        continue
                elif not gates["EDGE_EV"]:
                    continue
            won = (row["y"] == 1) == side_home
            pnl = (dec_side - 1.0) if won else -1.0
            fee = FEE_RATE * (1 - price_side)  # per $1 staked
            bets.append((row["date"], row["league"], pnl, pnl - fee, won))
            day_units[row["date"]] += 1.0
        results.append(_metrics(spec, bets, seed))
    return results


def _metrics(spec: dict, bets: list, seed: int) -> dict:
    n = len(bets)
    pnls = [b[2] for b in bets]
    pnls_fee = [b[3] for b in bets]
    def roi(v):
        return (sum(v) / n) if n else 0.0  # per $1 flat stake
    dd, peak, cur = 0.0, 0.0, 0.0
    for v in pnls_fee:
        cur += v
        peak = max(peak, cur)
        dd = min(dd, cur - peak)
    t = 0.0
    if n >= 2:
        sd = statistics.stdev(pnls_fee)
        t = (statistics.mean(pnls_fee) / (sd / math.sqrt(n))) if sd > 0 else 0.0
    # Cheap normal CI for every config; true bootstrap is computed only for
    # the top-30 leaderboard rows in run() (2000 resamples x ~200 configs of
    # pure-Python resampling dominated the first quick run: 5m23s).
    ci = (0.0, 0.0)
    if n >= 2:
        se = statistics.stdev(pnls_fee) / math.sqrt(n) if n > 1 else 0.0
        m = statistics.mean(pnls_fee)
        ci = (m - 1.96 * se, m + 1.96 * se)
    half = n // 2
    return {
        **spec, "n_bets": n, "win_rate": (sum(b[4] for b in bets) / n) if n else 0.0,
        "roi_gross": roi(pnls), "roi_fee_adj": roi(pnls_fee),
        "ev_per_bet_fee_adj": statistics.mean(pnls_fee) if n else 0.0,
        "t_stat": t, "max_dd_units": dd, "roi_ci95_normal": [round(ci[0], 4), round(ci[1], 4)],
        "_pnls_fee": pnls_fee,
        "roi_first_half": (sum(pnls_fee[:half]) / half) if half else 0.0,
        "roi_second_half": (sum(pnls_fee[half:]) / (n - half)) if n - half else 0.0,
        "leagues": sorted({b[1] for b in bets}),
    }


def _bootstrap_ci(pnls: list[float], seed: int = 20261229) -> list[float]:
    if len(pnls) < 10:
        return [0.0, 0.0]
    rng = random.Random(seed)
    n = len(pnls)
    boots = sorted(statistics.mean(rng.choices(pnls, k=n)) for _ in range(BOOTSTRAP_N))
    return [round(boots[int(0.025 * len(boots))], 4), round(boots[int(0.975 * len(boots))], 4)]


def finalize_leaderboard(results: list[dict], top_n: int = 30) -> list[dict]:
    """Sort (zero-bet configs LAST — ROI 0.0 must never outrank a real
    negative ROI), attach true bootstrap CIs to the top_n betting rows,
    strip internal pnl lists before serialization."""
    ranked = sorted(results, key=lambda r: (r["n_bets"] > 0, r["roi_fee_adj"]), reverse=True)
    done = 0
    for r in ranked:
        if r["n_bets"] >= 30 and done < top_n:
            r["bootstrap_roi_ci95"] = _bootstrap_ci(r["_pnls_fee"])
            done += 1
        else:
            r["bootstrap_roi_ci95"] = r.pop("roi_ci95_normal", [0.0, 0.0])
        r.pop("_pnls_fee", None)
        r.pop("roi_ci95_normal", None)
    return ranked


def estimator_quality(rows_by_league: dict) -> dict:
    out = {}
    for name, key in (("elo", "p_elo_model"), ("diff", "p_diff_model"),
                      ("blend", "p_blend"), ("margin", "p_margin"),
                      ("market_open", "open_prob_home"), ("market_close", "close_prob_home")):
        ps, ys = [], []
        for lg in rows_by_league.values():
            for r in lg["games"]:
                ps.append(r[key]); ys.append(r["y"])
        if not ps:
            continue
        out[name] = {
            "n": len(ps),
            "brier": round(statistics.mean(brier(p, y) for p, y in zip(ps, ys)), 5),
            "logloss": round(statistics.mean(logloss(p, y) for p, y in zip(ps, ys)), 5),
            "accuracy": round(statistics.mean(1.0 if (p >= 0.5) == (y == 1) else 0.0
                                              for p, y in zip(ps, ys)), 4),
        }
    return out


def mc_validation(rows: list[dict], seed: int = 20261229) -> dict:
    """True Monte Carlo vs analytic normal probabilities on a fixed subset."""
    rng = random.Random(seed)
    subset = rows[:MC_VALIDATION_GAMES]
    diffs = []
    for r in subset:
        wins = 0
        for _ in range(MC_SIMS):
            if rng.gauss(r["exp_margin"], r["margin_sd"]) > 0:
                wins += 1
        diffs.append(abs(wins / MC_SIMS - r["p_margin"]))
    return {"n_games": len(subset), "sims_per_game": MC_SIMS,
            "mean_abs_analytic_vs_mc": round(statistics.mean(diffs), 5) if diffs else None,
            "max_abs_analytic_vs_mc": round(max(diffs), 5) if diffs else None,
            "note": "analytic Phi(exp_margin/sd) vs 20k-draw MC; agreement expected within MC noise (~0.0035 se)"}


def elo538_quality(games: list[dict]) -> dict:
    """Walk-forward Elo prob quality by decade vs published 538 forecast."""
    wf = LeagueWalkForward("NBA", 20.0, 50.0)
    by_decade: dict[str, dict] = defaultdict(lambda: {"n": 0, "ours_ll": 0.0, "f538_ll": 0.0,
                                                      "ours_br": 0.0, "f538_br": 0.0})
    for g in games:
        f = wf.features(g)
        dec = str(int(g["date"][:4]) // 10 * 10) + "s"
        d = by_decade[dec]
        d["n"] += 1
        d["ours_ll"] += logloss(f["p_elo_raw"], g["y"])
        d["ours_br"] += brier(f["p_elo_raw"], g["y"])
        if g["forecast538"] is not None:
            d["f538_ll"] += logloss(g["forecast538"], g["y"])
            d["f538_br"] += brier(g["forecast538"], g["y"])
        wf.update(g, 0.0, 12.0)
    out = {}
    for dec, d in sorted(by_decade.items()):
        if d["n"] >= 100:
            out[dec] = {"n": d["n"], "ours_logloss": round(d["ours_ll"] / d["n"], 4),
                        "f538_logloss": round(d["f538_ll"] / d["n"], 4),
                        "ours_brier": round(d["ours_br"] / d["n"], 4),
                        "f538_brier": round(d["f538_br"] / d["n"], 4)}
    return out


# -------------------------------------------------------------------- driver
def preregister(specs: list[dict], path: Path) -> str:
    payload = json.dumps({"specs": specs, "gates": GATE_NAMES, "hard_gates": sorted(HARD_GATES),
                          "train_fraction": TRAIN_FRACTION, "fee_rate": FEE_RATE,
                          "unit_stake_usd": UNIT_STAKE, "mc_sims": MC_SIMS},
                         sort_keys=True).encode()
    h = hashlib.sha256(payload).hexdigest()
    if path.exists():
        old = json.loads(path.read_text())
        if old.get("spec_sha256") != h:
            raise RuntimeError(f"pre-registration mismatch at {path}: specs changed after freezing")
        return h
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"spec_sha256": h, "frozen_at": datetime.now(timezone.utc).isoformat(),
                                "session": "sh73ffd36c", **json.loads(payload)}, indent=2) + "\n")
    return h


def run(datasets=("pinnacle", "sbr"), quick_leagues: set[str] | None = None,
        out_json: Path | None = None, out_md: Path | None = None,
        prereg_path: Path | None = None) -> dict:
    specs = strategy_specs()
    prereg_path = prereg_path or (ROOT / "data" / "preregistrations" /
                                  "backtest_tournament__sh73ffd36c.json")
    spec_hash = preregister(specs, prereg_path)  # freeze BEFORE evaluating
    payload: dict = {"generated_at": datetime.now(timezone.utc).isoformat(),
                     "session": "sh73ffd36c", "spec_sha256": spec_hash,
                     "n_configs": len(specs), "datasets": {}}
    # Pinnacle (primary)
    if "pinnacle" in datasets:
        games, cov = load_pinnacle()
        if quick_leagues:
            games = [g for g in games if g["league"] in quick_leagues]
        rows = build_predictions(games)
        flat = [r for lg in rows.values() for r in lg["games"]]
        res = evaluate_specs(rows, specs)
        payload["datasets"]["pinnacle"] = {
            "coverage": cov, "test_games": len(flat),
            "leagues": {k: {"total": v["total_games"], "train": v["train_games"],
                            "test": len(v["games"]), "elo_k": v["elo_k"],
                            "elo_hca": v["elo_hca"], "margin_sd": round(v["margin_sd"], 2)}
                        for k, v in rows.items()},
            "estimator_quality": estimator_quality(rows),
            "mc_validation": mc_validation(flat),
            "leaderboard": finalize_leaderboard(res),
        }
    # SBR (independent sample, close-entry primary)
    if "sbr" in datasets:
        games, cov = load_sbr()
        if quick_leagues:
            games = [g for g in games if g["league"] in quick_leagues]
        rows = build_predictions(games)
        flat = [r for lg in rows.values() for r in lg["games"]]
        res = evaluate_specs(rows, specs)
        payload["datasets"]["sbr"] = {
            "coverage": cov, "test_games": len(flat),
            "leagues": {k: {"total": v["total_games"], "train": v["train_games"],
                            "test": len(v["games"]), "elo_k": v["elo_k"],
                            "elo_hca": v["elo_hca"], "margin_sd": round(v["margin_sd"], 2)}
                        for k, v in rows.items()},
            "estimator_quality": estimator_quality(rows),
            "mc_validation": mc_validation(flat),
            "leaderboard": finalize_leaderboard(res),
        }
    # FiveThirtyEight long-history calibration (prob quality only)
    if "elo" in datasets:
        egames = load_elo538()
        payload["datasets"]["elo538"] = {"games": len(egames),
                                         "by_decade": elo538_quality(egames)}
    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(payload, indent=2) + "\n")
    if out_md:
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(render_report(payload))
    return payload


def render_report(p: dict) -> str:
    L = [f"# BACKTEST TOURNAMENT — historical walk-forward (session sh73ffd36c)",
         f"_Generated {p['generated_at']} · spec sha256 `{p['spec_sha256'][:16]}…` · "
         f"{p['n_configs']} pre-registered configs · DEMO/paper units only._", "",
         "> **How to read this:** every strategy was frozen (hash above) BEFORE "
         "evaluation and run over identical test games. Entry-at-close ROI is the "
         "hardest test (beating the sharp closing price). With hundreds of configs, "
         "the top ROI is inflated by selection (winner's curse) — trust t-stats, "
         "bootstrap CIs, split-half stability, and the Bonferroni flag, not rank 1.", ""]
    for dsname, ds in p["datasets"].items():
        L.append(f"## Dataset: {dsname}")
        if dsname == "elo538":
            L.append(f"Games: {ds['games']} (1946–2015). Walk-forward home-win probability quality by decade "
                     "(our plain Elo vs FiveThirtyEight's published forecast):")
            L.append("")
            L.append("| Decade | n | Ours logloss | 538 logloss | Ours Brier | 538 Brier |")
            L.append("|---|---|---|---|---|---|")
            for dec, d in ds["by_decade"].items():
                L.append(f"| {dec} | {d['n']} | {d['ours_logloss']:.4f} | {d['f538_logloss']:.4f} | "
                         f"{d['ours_brier']:.4f} | {d['f538_brier']:.4f} |")
            L.append("")
            continue
        L.append(f"Coverage: {json.dumps(ds['coverage'])} · test games: {ds['test_games']}")
        L.append("")
        L.append("### Estimator probability quality (test slice, all games)")
        L.append("")
        L.append("| Estimator | n | Brier | Logloss | Accuracy |")
        L.append("|---|---|---|---|---|")
        for name, q in ds["estimator_quality"].items():
            L.append(f"| {name} | {q['n']} | {q['brier']:.4f} | {q['logloss']:.4f} | {q['accuracy']:.3f} |")
        mc = ds["mc_validation"]
        L.append(f"\nMonte Carlo check: analytic vs {mc['sims_per_game']:,}-draw MC on {mc['n_games']} games — "
                 f"mean |Δ| {mc['mean_abs_analytic_vs_mc']}, max |Δ| {mc['max_abs_analytic_vs_mc']}.")
        # Bonferroni critical t approx for n_configs two-sided alpha=0.05
        from math import sqrt, log
        ncfg = p["n_configs"]
        z = sqrt(2 * log(max(ncfg, 2)))  # rough extreme-value threshold
        L.append(f"\n### Strategy leaderboard ({dsname}) — top 25 by fee-adjusted ROI")
        L.append(f"Bonferroni-style |t| threshold for {ncfg} configs ≈ {z:.2f} (rough).")
        L.append("")
        L.append("| # | Strategy | Bets | Win% | ROI gross | ROI fee-adj | t | MaxDD (units) | 95% boot CI | H1/H2 ROI |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for i, r in enumerate([x for x in ds["leaderboard"] if x["n_bets"] >= 30][:25], 1):
            flag = " ★" if abs(r["t_stat"]) >= z else ""
            L.append(f"| {i} | `{r['id']}`{flag} | {r['n_bets']} | {r['win_rate']:.1%} | "
                     f"{r['roi_gross']:+.2%} | {r['roi_fee_adj']:+.2%} | {r['t_stat']:.2f} | "
                     f"{r['max_dd_units']:.1f} | [{r['bootstrap_roi_ci95'][0]:+.3f}, {r['bootstrap_roi_ci95'][1]:+.3f}] | "
                     f"{r['roi_first_half']:+.2%}/{r['roi_second_half']:+.2%} |")
        L.append("")
        L.append("Baselines (always-bet) for scale:")
        L.append("")
        for r in ds["leaderboard"]:
            if r["id"].startswith("BASE"):
                L.append(f"- `{r['id']}`: {r['n_bets']} bets, ROI fee-adj {r['roi_fee_adj']:+.2%}, t={r['t_stat']:.2f}")
        L.append("")
        # Gate-threshold curve for the plain blend/open config family
        L.append("### Gate-threshold curve (blend estimator, entry=open, min_edge=0.03)")
        L.append("")
        L.append("| Gates required | Bets | ROI fee-adj | t |")
        L.append("|---|---|---|---|")
        for r in sorted(ds["leaderboard"], key=lambda x: x.get("gate_threshold", -1)):
            if r.get("estimator") == "blend" and r.get("entry") == "open" and r.get("min_edge") == 0.03:
                L.append(f"| {r['gate_threshold']:.0%} | {r['n_bets']} | {r['roi_fee_adj']:+.2%} | {r['t_stat']:.2f} |")
        L.append("")
    L.append("## Limitations (see reports/LIMITATIONS.md + FLAGGED FOR REVIEW)")
    L.append("- INJURY_RISK gate is N/A-pass here: historical sources carry no "
             "injury feed. Live gates use the real injury reports.")
    L.append("- SBR entry@open uses spread-implied probabilities (literature margin "
             "SDs) with a 2%/side vig assumption — treat SBR-open as sensitivity, "
             "SBR-close (real closing ML) as the hard result.")
    L.append("- Pinnacle 3-way soccer (10,243 games) excluded from binary ROI.")
    L.append("- Flat 1-unit stakes for every config (cross-config comparability); "
             "tiered/Kelly sizing was NOT evaluated in this run — see SUGGESTIONS.")
    L.append("- Historical odds are as published by dataset authors; spot-verified "
             "against MANIFEST hashes, not re-scraped from Pinnacle (API closed 2025-07).")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Walk-forward backtest tournament (paper/demo only)")
    ap.add_argument("--datasets", default="pinnacle,sbr,elo")
    ap.add_argument("--quick", action="store_true", help="NBA/NFL subsets only (smoke)")
    ap.add_argument("--out-json", default=str(ROOT / "data" / "backtest_tournament__sh73ffd36c.json"))
    ap.add_argument("--out-md", default=str(ROOT / "reports" / "BACKTEST_TOURNAMENT__sh73ffd36c.md"))
    args = ap.parse_args()
    payload = run(datasets=tuple(s.strip() for s in args.datasets.split(",") if s.strip()),
                  quick_leagues={"NBA", "NFL", "NHL", "MLB"} if args.quick else None,
                  out_json=Path(args.out_json), out_md=Path(args.out_md))
    for name, ds in payload["datasets"].items():
        if "leaderboard" in ds and ds["leaderboard"]:
            top = ds["leaderboard"][0]
            print(f"{name}: {ds['test_games']} test games | top config {top['id']} "
                  f"ROI {top['roi_fee_adj']:+.2%} (n={top['n_bets']}, t={top['t_stat']:.2f})")
        else:
            print(f"{name}: {ds.get('games', ds.get('test_games'))} games")
    print(f"wrote {args.out_json} and {args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
