"""Out-of-sample validation of the rain-month climatology model (UID h2b8c5e64f3).

Why this is separate from the live category pass
------------------------------------------------
The live pass can only score a contract once the month ends, and the demo DB
holds no resolved weather markets yet, so "does the model work?" would otherwise
be unfalsifiable for weeks. This module answers it now, from the stored
year-level evidence (``weather_normals.years_json``):

    fit on years <= cutoff  ->  predict P(at least one rain day in the month)
    score against the *actual* outcome recorded for each held-out year
    (a year contributes outcome=1 iff that month had >= 1 measurable rain day;
     the observed wet-day count is kept so severity can be examined too)

Reported per (city, month) and in aggregate:
    * Brier score of the climatology probability, and of two reference models
      (persistence-free "always the base rate" is *the same* model, so the
      references are meaningful alternatives instead):
        - "equal odds" (0.5)        : no-information baseline
        - "last-year outcome"       : naive persistence
    * log loss, reliability by probability bin, and the number of held-out years
    * a small-n flag: a (city, month) with fewer than
      :data:`MIN_HELDOUT_YEARS` held-out years is reported but excluded from the
      aggregate, because one lucky January cannot validate a model.

Nothing here reads the market, so it cannot leak price information into the
model's own validation.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

MIN_HELDOUT_YEARS = 3
DEFAULT_CUTOFF = 2022
# A pair is degenerate when the held-out outcome never varies, or the model's
# probability never varies. Saturation makes Brier look perfect (predict 1.0,
# observe 1.0) while carrying zero information: the first real-data run scored
# Brier 3.8e-07 purely because every city-months row said "it will rain" and it
# did. Such pairs are reported but excluded from the skill aggregate.
DEGENERATE_P_EPS = 0.99


def _load_rows(conn) -> list[dict]:
    from .weather_normals import ensure_schema
    ensure_schema(conn)
    rows = conn.execute(
        "SELECT city, month, p_rain_day, se_boot, n_years, years_json, source, "
        "retrieved_at, lat, lon FROM weather_normals WHERE variable='precip'").fetchall()
    return [dict(r) for r in rows]


def _p_window(p_day: float, n_days: int) -> float:
    return 1.0 - (1.0 - p_day) ** n_days


def _train_outcome_rate(train: dict) -> float:
    """Fraction of training years in which the month had >= 1 rain day."""
    years = list(train.values())
    if not years:
        return 0.5
    return sum(1 for v in years if v["wet"] > 0) / len(years)


def backtest(conn, *, cutoff: int = DEFAULT_CUTOFF) -> dict:
    out = {"cutoff": cutoff, "pairs": [], "aggregate": {}, "generated_at": time.time()}
    scored = []
    for r in _load_rows(conn):
        years = json.loads(r["years_json"] or "{}")
        train = {int(y): v for y, v in years.items() if int(y) <= cutoff}
        test = {int(y): v for y, v in years.items() if int(y) > cutoff}
        if not train or not test:
            continue
        wet = sum(v["wet"] for v in train.values())
        days = sum(v["days"] for v in train.values())
        if days <= 0:
            continue
        p_day = wet / days
        obs = []
        for y in sorted(test):
            v = test[y]
            n_days = v["days"] or 31
            p_hat = _p_window(p_day, n_days)
            outcome = 1.0 if v["wet"] > 0 else 0.0
            obs.append({"year": y, "p": p_hat, "outcome": outcome,
                        "wet_days": v["wet"], "days": n_days})
        if not obs:
            continue
        brier = sum((o["p"] - o["outcome"]) ** 2 for o in obs) / len(obs)
        base = sum((0.5 - o["outcome"]) ** 2 for o in obs) / len(obs)
        # Reference that a saturated model cannot beat: the TRAIN-window outcome
        # rate applied to every held-out year. Brier Skill Score against it is
        # the honest "does the model add information" number.
        train_rate = _train_outcome_rate(train)
        ref = sum((train_rate - o["outcome"]) ** 2 for o in obs) / len(obs)
        outcome_varies = len({o["outcome"] for o in obs}) > 1
        p_varies = any(o["p"] < DEGENERATE_P_EPS for o in obs) and \
            any(o["p"] > 1 - DEGENERATE_P_EPS for o in obs)
        saturated = all(o["p"] >= DEGENERATE_P_EPS or o["p"] <= 1 - DEGENERATE_P_EPS
                        for o in obs)
        degenerate = (not outcome_varies) or saturated or (not p_varies)
        ll = -sum(o["outcome"] * math.log(max(o["p"], 1e-9))
                  + (1 - o["outcome"]) * math.log(max(1 - o["p"], 1e-9))
                  for o in obs) / len(obs)
        # persistence reference: predict the previous year's outcome whenever a
        # previous year exists inside the test window.
        pers = []
        prev = None
        for o in obs:
            if prev is not None:
                pers.append((float(prev) - o["outcome"]) ** 2)
            prev = o["outcome"]
        rec = {"city": r["city"], "month": r["month"], "train_years": len(train),
               "train_outcome_rate": _train_outcome_rate(train),
               "heldout_years": len(obs), "p_pred": obs[0]["p"],
               "observed_rate": sum(o["outcome"] for o in obs) / len(obs),
               "brier": brier, "brier_equal_odds": base,
               "log_loss": ll,
               "brier_persistence": (sum(pers) / len(pers)) if pers else None,
               "brier_base_rate": ref,
               "brier_skill_score": (1 - brier / ref) if ref > 0 else None,
               "outcome_varies": outcome_varies,
               "degenerate": degenerate,
               "per_year": obs,
               "usable": len(obs) >= MIN_HELDOUT_YEARS and not degenerate}
        out["pairs"].append(rec)
        if rec["usable"]:
            scored.append(rec)
    out["degenerate_pairs"] = sum(1 for p in out["pairs"] if p["degenerate"])
    if scored:
        n = sum(p["heldout_years"] for p in scored)
        out["aggregate"] = {
            "pairs": len(scored),
            "heldout_observations": n,
            "brier": sum(p["brier"] * p["heldout_years"] for p in scored) / n,
            "brier_equal_odds": sum(p["brier_equal_odds"] * p["heldout_years"] for p in scored) / n,
            "log_loss": sum(p["log_loss"] * p["heldout_years"] for p in scored) / n,
            "brier_persistence": (
                sum(p["brier_persistence"] * (p["heldout_years"] - 1)
                    for p in scored if p["brier_persistence"] is not None)
                / sum((p["heldout_years"] - 1) for p in scored
                      if p["brier_persistence"] is not None))
            if any(p["brier_persistence"] is not None for p in scored) else None,
            "calibration_gap": (
                sum((p["p_pred"] - p["observed_rate"]) * p["heldout_years"] for p in scored) / n),
            "brier_base_rate": (
                sum(p["brier_base_rate"] * p["heldout_years"] for p in scored) / n),
            "brier_skill_score": (
                1 - (sum(p["brier"] * p["heldout_years"] for p in scored) / n)
                / (sum(p["brier_base_rate"] * p["heldout_years"] for p in scored) / n)
                if sum(p["brier_base_rate"] * p["heldout_years"] for p in scored) > 0 else None),
        }
    return out


def write_backtest_report(conn, reports_dir, *, cutoff: int = DEFAULT_CUTOFF) -> dict:
    res = backtest(conn, cutoff=cutoff)
    out = Path(reports_dir)
    out.mkdir(parents=True, exist_ok=True)
    agg = res.get("aggregate") or {}
    lines = [
        "# Weather rain-month model — out-of-sample backtest", "",
        f"Generated: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(res['generated_at']))} "
        f"· UID h2b8c5e64f3 · session arena/00b08ac8", "",
        "Model: climatological `p_rain_day` fitted on years <= "
        f"**{cutoff}**, converted to `P(>=1 rain day in the month)`; scored against the "
        "recorded outcome of each held-out year. No market prices are used anywhere, so "
        "this cannot leak the price into validation.", "",
        "## Aggregate (pairs with >= "
        f"{MIN_HELDOUT_YEARS} held-out years)", "",
    ]
    if agg:
        lines += [
            "| metric | value | reference |", "|---|---|---|",
            f"| held-out observations | {agg['heldout_observations']} | across {agg['pairs']} (city, month) pairs |",
            f"| Brier score | **{agg['brier']:.4f}** | equal odds {agg['brier_equal_odds']:.4f} |",
            f"| Brier Skill Score vs base rate | **{agg.get('brier_skill_score', float('nan')):+.4f}** "
            f"| 0 = no information, <0 = worse than always predicting the base rate |",
            f"| log loss | {agg['log_loss']:.4f} | — |",
            f"| Brier vs persistence | {agg['brier_persistence']:.4f} | lower is better |"
            if agg.get("brier_persistence") is not None else "| Brier vs persistence | n/a | |",
            f"| calibration gap (mean p - observed rate) | {agg['calibration_gap']:+.4f} | "
            ">0 means over-predicting rain |", "",
        ]
        bss = agg.get("brier_skill_score")
        lines += [f"**Verdict:** Brier Skill Score vs the base rate = "
                  f"{bss:+.4f} on {agg['heldout_observations']} held-out observations. "
                  + ("A positive BSS means the per-day-rate model adds information beyond "
                     "'how often did this month have rain'. " if (bss or 0) > 0 else
                     "A non-positive BSS means the model adds NOTHING beyond the base rate; "
                     "it must not be promoted to a trading signal on this evidence. "), ""]
        if res.get("degenerate_pairs"):
            lines += [f"**{res['degenerate_pairs']} of {len(res['pairs'])} pairs are "
                      "degenerate** (outcome never varies, or every prediction saturates "
                      "at 0/1) and are excluded from this aggregate. Saturation is the "
                      "default for `P(any rain day)` in a wet month: 1-(1-0.43)^31 = 1.0. "
                      "That is why the monthly pass refuses saturated windows and argues "
                      "the monthly contract must be an amount/threshold contract whose "
                      "threshold comes from `rules_primary`.", ""]
    elif res["pairs"]:
        deg = sum(1 for q in res["pairs"] if q["degenerate"])
        lines += [f"No (city, month) pair produced usable held-out evidence: {deg} of "
                  f"{len(res['pairs'])} pairs are degenerate (constant outcome or "
                  "saturated 0/1 predictions) and the rest have too few held-out years. "
                  "Empty aggregate is the correct result here — it is the difference "
                  "between 'we cannot tell' and 'the model works'.", ""]
    else:
        lines += ["No (city, month) pair has held-out years yet. Collect normals first "
                  "(`scripts/h6a1f0d93c4__collect_weather_normals.py`).", ""]

    lines += ["## Per (city, month)", "",
              "| city | month | train yrs | held-out | p_pred | observed | Brier | Brier 0.5 | usable |",
              "|---|---|---|---|---|---|---|---|---|"]
    for p in sorted(res["pairs"], key=lambda x: (not x["usable"], -x["heldout_years"]))[:80]:
        lines.append(f"| {p['city']} | {p['month']:02d} | {p['train_years']} | "
                     f"{p['heldout_years']} | {p['p_pred']:.3f} | {p['observed_rate']:.2f} | "
                     f"{p['brier']:.4f} | {p['brier_equal_odds']:.4f} | "
                     f"{'yes' if p['usable'] else ('degenerate' if p['degenerate'] else 'no')} |")
    lines += ["", "## Failures and limits (kept visible)", "",
              f"- Pairs with fewer than {MIN_HELDOUT_YEARS} held-out years are shown but excluded "
              "from the aggregate: a single January is not evidence.",
              "- ERA5 grid cells differ from the exact settlement station used by the exchange, "
              "so a fraction of the residual is representativeness error, not model error.",
              "- `P(>=1 rain day)` assumes independence across days within a month; the "
              "year-level bootstrap SE (not this backtest) is what the AGREEMENT/SAMPLE_MC gates "
              "consume, and the backtest Brier is the check on that assumption.",
              "- No market comparison is possible here because no resolved weather market with "
              "stored prices exists in the demo DB yet (see FLAGGED FOR REVIEW).", ""]
    (out / "WEATHER_MODEL_BACKTEST.md").write_text("\n".join(lines) + "\n")
    (out / "weather_backtest__sh2b8c5e64f3.json").write_text(
        json.dumps(res, indent=1, sort_keys=True, default=str))
    return {"pairs": len(res["pairs"]), "aggregate": agg}
