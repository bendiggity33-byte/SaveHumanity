# file-uid: 47241631929059f5 (over content excluding this line; see FILE_IDENTIFIERS.json)
"""Walk-forward backtesting and measured quantities the models are pinned to:

  * measured_home_win_rate: home edge is pinned to this, never freely fitted.
  * luck_z per team: (actual wins - expected wins)/sqrt(sum p(1-p)); |z|>2 is
    outside the noise band — publish-refusal rule in gates G08.
  * rest / back-to-back / 3-in-4 computed from the official schedule dates.
  * travel distance from data/arena_coordinates.csv (haversine).
  * walk-forward evaluation: expanding-window log-loss/Brier/ROI so a
    strategy is judged out-of-sample only (feeds G07 and self-improvement).
Historical rows are supplied by the caller from verified official results
(sports_data.official_results) — this module never invents history.
"""
from __future__ import annotations

import csv
import math
from datetime import date, datetime
from pathlib import Path

from .utils import clamp, haversine_miles, sigmoid


def _parse_date(s: str) -> date:
    return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()


def rest_profile(schedule_dates: list[str], game_date: str) -> dict:
    """Rest days, back-to-back and 3-in-4 from schedule dates (incl. game day)."""
    dates = sorted({_parse_date(d) for d in schedule_dates} | {_parse_date(game_date)})
    gd = _parse_date(game_date)
    prior = [d for d in dates if d < gd]
    rest_days = (gd - prior[-1]).days - 1 if prior else 3
    window4 = [d for d in dates if 0 <= (gd - d).days <= 3]
    return {"rest_days": rest_days, "back_to_back": rest_days == 0,
            "games_last_4_days": len(window4), "games_last_7_days": sum(1 for d in dates if 0 <= (gd - d).days <= 6),
            "three_in_four": len(window4) >= 3}


def load_arena_coordinates(csv_path: str | Path) -> dict[str, tuple[float, float]]:
    out = {}
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out[row["team_code"]] = (float(row["lat"]), float(row["lon"]))
    return out


def travel_miles(team_code: str, opp_code: str, coords: dict) -> float:
    if team_code not in coords or opp_code not in coords:
        return 0.0
    (la1, lo1), (la2, lo2) = coords[team_code], coords[opp_code]
    return haversine_miles(la1, lo1, la2, lo2)


def measured_home_win_rate(results: list[dict], league: str | None = None) -> dict:
    """One row per verified final: date, teams, final score, quarter scores."""
    rows = [r for r in results if (league is None or r.get("league") == league)]
    n = len(rows)
    hw = sum(1 for r in rows if r["home_score"] > r["away_score"])
    rate = hw / n if n else 0.5
    # Margin points implied by the measured rate under NBA-ish margin SD 13.5:
    # E[margin] ~ rate mapped through normal CDF inverse approximately.
    from statistics import NormalDist
    edge_pts = NormalDist().inv_cdf(clamp(rate, 0.02, 0.98)) * 13.5 if n >= 30 else None
    return {"league": league, "games": n, "home_wins": hw, "home_win_rate": round(rate, 4),
            "implied_home_edge_points": (round(edge_pts, 2) if edge_pts is not None else None),
            "sufficient_sample": n >= 30,
            "note": "Edge is PINNED to this measured rate; below 30 games we refuse to pin and fall back to the league prior (flagged)."}


def luck_z_scores(games: list[dict]) -> dict[str, dict]:
    """games: each with home/away codes, pregame home_win_prob (model, pre-result),
    home_win (bool). Returns per-team z of (actual - expected) wins."""
    agg: dict[str, dict] = {}

    def touch(t):
        return agg.setdefault(t, {"actual": 0.0, "expected": 0.0, "var": 0.0, "games": 0})

    for g in games:
        p = clamp(float(g["home_win_prob"]), 0.001, 0.999)
        hw = 1.0 if g["home_win"] else 0.0
        h, a = touch(g["home"]), touch(g["away"])
        h["actual"] += hw; h["expected"] += p; h["var"] += p * (1 - p); h["games"] += 1
        a["actual"] += 1 - hw; a["expected"] += 1 - p; a["var"] += p * (1 - p); a["games"] += 1
    out = {}
    for t, v in agg.items():
        sd = math.sqrt(v["var"]) if v["var"] > 0 else 1.0
        z = (v["actual"] - v["expected"]) / sd
        out[t] = {"games": v["games"], "actual_wins": v["actual"], "expected_wins": round(v["expected"], 2),
                  "luck_z": round(z, 3), "outside_noise_band": abs(z) > 2.0,
                  "interpretation": ("outside |z|>2 noise band" if abs(z) > 2 else "inside noise band")}
    return out


def logloss(p: float, y: int) -> float:
    p = clamp(p, 1e-9, 1 - 1e-9)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def evaluate_predictions(preds: list[dict]) -> dict:
    """preds: {home_win_prob, market_home_prob, home_win, price_usd (optional, for ROI
    of buying the model's side at market price), selection_prob...}.
    ROI here is gross (before Kalshi fees, which are ~2c/contract at peak)."""
    if not preds:
        return {"n": 0}
    ll_m = sum(logloss(p["home_win_prob"], 1 if p["home_win"] else 0) for p in preds) / len(preds)
    ll_mkt = None
    if all(p.get("market_home_prob") is not None for p in preds):
        ll_mkt = sum(logloss(p["market_home_prob"], 1 if p["home_win"] else 0) for p in preds) / len(preds)
    brier = sum((p["home_win_prob"] - (1 if p["home_win"] else 0)) ** 2 for p in preds) / len(preds)
    acc = sum(1 for p in preds if (p["home_win_prob"] >= 0.5) == bool(p["home_win"])) / len(preds)
    roi = None
    if all(p.get("price_usd") is not None for p in preds):
        pnl = stake = 0.0
        for p in preds:
            side_yes = p["home_win_prob"] >= 0.5
            price = p["price_usd"] if side_yes else 1 - p["price_usd"]
            win = bool(p["home_win"]) == side_yes
            stake += price
            pnl += (1 - price) if win else -price
        roi = pnl / stake if stake else 0.0
    # calibration by decile of predicted prob
    buckets = {}
    for p in preds:
        b = min(9, int(p["home_win_prob"] * 10))
        buckets.setdefault(b, []).append(p)
    calib = []
    for b in sorted(buckets):
        ps = buckets[b]
        calib.append({"bucket": f"{b/10:.1f}-{(b+1)/10:.1f}", "n": len(ps),
                      "mean_pred": round(sum(x["home_win_prob"] for x in ps) / len(ps), 3),
                      "actual_freq": round(sum(1 for x in ps if x["home_win"]) / len(ps), 3)})
    return {"n": len(preds), "logloss_model": round(ll_m, 4),
            "logloss_market": (round(ll_mkt, 4) if ll_mkt is not None else None),
            "brier": round(brier, 4), "accuracy": round(acc, 4),
            "roi_buy_model_side_gross": (round(roi, 4) if roi is not None else None),
            "beats_market_logloss": (ll_m < ll_mkt if ll_mkt is not None else None),
            "calibration": calib}


def walk_forward(rows: list[dict], predict_fn, min_train: int = 20) -> dict:
    """Expanding-window: predict game i using only rows < i. predict_fn(train, row)->prob.
    row must contain home_win + market_home_prob for scoring."""
    preds = []
    for i in range(min_train, len(rows)):
        try:
            p = predict_fn(rows[:i], rows[i])
        except Exception:
            continue
        if p is None:
            continue
        preds.append({"home_win_prob": p, "market_home_prob": rows[i].get("market_home_prob"),
                      "home_win": rows[i]["home_win"], "price_usd": rows[i].get("market_home_prob")})
    ev = evaluate_predictions(preds)
    ev["walk_forward"] = True
    ev["min_train"] = min_train
    return ev
