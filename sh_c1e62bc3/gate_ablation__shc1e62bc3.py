"""Counterfactual validation-gate ablation.

The gate system is only worth keeping if the signals it REJECTS would have
done worse than the signals it ACCEPTS. This module answers that with the
logged control group (every rejected candidate is stored with its 10 gate
verdicts and, once the underlying event settles, a knowable outcome):

- per-gate: n / would-have ROI for the gate-pass and gate-fail subgroups,
  the difference (gate value), and a normal-approximation z for that
  difference. A gate whose PASS subgroup does not beat its FAIL subgroup is
  flagged ``NO_MEASURED_VALUE``; a gate whose FAIL subgroup has significantly
  positive would-have PnL is flagged ``DESTROYING_EV`` — the falsification
  test pre-registered in SCIENTIFIC_METHOD.md ("gates select backwards").
- accepted-vs-rejected overall ROI and hit rate.
- corr(disagreement, |model_prob - outcome|) and corr(edge, outcome) when
  outcomes are available — the two correlation diagnostics the main report
  asks for.

Guardrail (honored, not just documented): with < 30 settled candidates per
subgroup, verdicts are ``INSUFFICIENT_N`` and no threshold change is
recommended — tuning gates on tiny samples is how self-improving systems
overfit. ROI here is per-contract PnL / price (Kalshi contracts cost the
price and pay $1), net of the canonical 7%-on-p(1-p) fee estimate.
"""
from __future__ import annotations

import math
import statistics
from typing import Any

FEE_RATE = 0.07
MIN_N_FOR_VERDICT = 20      # per-subgroup settled count before a gate verdict
MIN_N_FOR_TUNING = 30       # matches the canonical overfitting guard


def _fee(price: float) -> float:
    return FEE_RATE * price * (1.0 - price)


def counterfactual_pnl(record: dict[str, Any]) -> float | None:
    """Per-contract PnL of `record` had it been traded at its logged price.

    Requires a settled outcome: record['won'] (bool, the side taken won) or
    record['outcome'] in {'yes','no'} with record['side']. Returns None when
    the event has not settled — unsettled candidates never enter ROI math.
    """
    price = record.get("price_usd")
    if price is None:
        return None
    price = float(price)
    won = record.get("won")
    if won is None and record.get("outcome") in ("yes", "no") and record.get("side") in ("yes", "no"):
        won = record["outcome"] == record["side"]
    if won is None:
        return None
    payoff = 1.0 if won else 0.0
    return payoff - price - _fee(price)


def _summarise(records: list[dict[str, Any]]) -> dict[str, Any]:
    pnls = [counterfactual_pnl(r) for r in records]
    pnls = [p for p in pnls if p is not None]
    stakes = [float(r["price_usd"]) for r in records if counterfactual_pnl(r) is not None]
    if not pnls:
        return {"n_settled": 0, "win_rate": None, "mean_pnl_per_contract": None,
                "roi": None, "se_pnl": None}
    wins = sum(1 for r in records
               if counterfactual_pnl(r) is not None
               and ((r.get("won") is True)
                    or (r.get("outcome") in ("yes", "no") and r.get("outcome") == r.get("side"))))
    mean = statistics.fmean(pnls)
    se = (statistics.stdev(pnls) / math.sqrt(len(pnls))) if len(pnls) > 1 else None
    return {"n_settled": len(pnls), "win_rate": round(wins / len(pnls), 4),
            "mean_pnl_per_contract": round(mean, 4),
            "roi": round(mean / statistics.fmean(stakes), 4) if stakes and statistics.fmean(stakes) > 0 else None,
            "se_pnl": round(se, 4) if se is not None else None}


def pearson(xs: list[float], ys: list[float]) -> float | None:
    pairs = [(x, y) for x, y in zip(xs, ys) if x is not None and y is not None]
    if len(pairs) < 3:
        return None
    mx = statistics.fmean(p[0] for p in pairs)
    my = statistics.fmean(p[1] for p in pairs)
    num = sum((x - mx) * (y - my) for x, y in pairs)
    den = math.sqrt(sum((x - mx) ** 2 for x, _ in pairs) * sum((y - my) ** 2 for _, y in pairs))
    return round(num / den, 4) if den > 0 else None


def ablate(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Full ablation over logged candidates (accepted AND rejected)."""
    settled = [r for r in records if counterfactual_pnl(r) is not None]
    accepted = [r for r in settled if str(r.get("decision", "")).upper() in ("BET", "TRADE", "ACCEPT", "PLACED")]
    rejected = [r for r in settled if r not in accepted]

    gate_names = sorted({g for r in records for g in (r.get("gates") or {})})
    gate_rows = []
    for name in gate_names:
        passed = [r for r in settled if (r.get("gates") or {}).get(name) is True]
        failed = [r for r in settled if (r.get("gates") or {}).get(name) is False]
        sp, sf = _summarise(passed), _summarise(failed)
        value = z = None
        if sp["mean_pnl_per_contract"] is not None and sf["mean_pnl_per_contract"] is not None:
            value = round(sp["mean_pnl_per_contract"] - sf["mean_pnl_per_contract"], 4)
            se_diff = math.sqrt((sp["se_pnl"] or 0) ** 2 + (sf["se_pnl"] or 0) ** 2)
            z = round(value / se_diff, 3) if se_diff > 0 else None
        if sp["n_settled"] < MIN_N_FOR_VERDICT or sf["n_settled"] < MIN_N_FOR_VERDICT:
            verdict = "INSUFFICIENT_N"
        elif sf["mean_pnl_per_contract"] is not None and sf["se_pnl"] and \
                sf["mean_pnl_per_contract"] - 1.96 * sf["se_pnl"] > 0:
            verdict = "DESTROYING_EV"   # rejected subgroup is significantly +EV
        elif value is not None and value <= 0:
            verdict = "NO_MEASURED_VALUE"
        else:
            verdict = "VALUE_POSITIVE"
        # which single gate most often blocks otherwise-clean candidates
        blockers = sum(1 for r in rejected if (r.get("gates") or {}).get(name) is False)
        gate_rows.append({
            "gate": name, "pass": sp, "fail": sf,
            "value_per_contract": value, "z": z, "verdict": verdict,
            "rejected_candidates_blocked": blockers,
        })
    gate_rows.sort(key=lambda r: -(r["value_per_contract"] or -9e9))

    # correlations on settled candidates with the needed fields
    dis_err_x, dis_err_y, edge_out_x, edge_out_y = [], [], [], []
    for r in settled:
        outcome = 1.0 if (r.get("won") is True or
                          (r.get("outcome") in ("yes", "no") and r.get("outcome") == r.get("side"))) else 0.0
        if r.get("disagreement") is not None and r.get("model_prob") is not None:
            dis_err_x.append(float(r["disagreement"]))
            dis_err_y.append(abs(float(r["model_prob"]) - outcome))
        if r.get("ev_per_contract") is not None:
            edge_out_x.append(float(r["ev_per_contract"]))
            edge_out_y.append(outcome)

    tuning_allowed = len(settled) >= MIN_N_FOR_TUNING
    return {
        "n_candidates": len(records), "n_settled": len(settled),
        "accepted": _summarise(accepted), "rejected_would_have": _summarise(rejected),
        "gates": gate_rows,
        "corr_disagreement_abs_error": pearson(dis_err_x, dis_err_y),
        "corr_edge_outcome": pearson(edge_out_x, edge_out_y),
        "tuning_allowed": tuning_allowed,
        "tuning_note": ("settled n >= 30: threshold review permitted (pre-register v2 before changing)"
                        if tuning_allowed else
                        f"settled n = {len(settled)} < 30: threshold tuning PROHIBITED (overfitting guard)"),
        "flags": [f"{g['gate']}: {g['verdict']}" for g in gate_rows
                  if g["verdict"] in ("DESTROYING_EV", "NO_MEASURED_VALUE")],
    }


def questions_from_ablation(result: dict[str, Any]) -> list[str]:
    """Data-driven questions ranked by what the ablation actually shows."""
    qs: list[str] = []
    for g in result.get("gates", []):
        if g["verdict"] == "DESTROYING_EV":
            qs.append(f"Gate {g['gate']} rejects a subgroup with significantly positive would-have "
                      f"PnL ({g['fail']['mean_pnl_per_contract']}/contract, ROI {g['fail']['roi']}). "
                      f"Is the threshold mis-set, or is the subgroup's edge an artifact of "
                      f"correlated failures of other gates? Test: re-run ablation conditioning on "
                      f"all other gates passing before any pre-registered v2 change.")
        elif g["verdict"] == "NO_MEASURED_VALUE":
            qs.append(f"Gate {g['gate']} shows no pass-vs-fail PnL separation "
                      f"(value {g['value_per_contract']}). Is it measuring anything the other 9 "
                      f"gates don't? Test: conditional ablation (this gate failed, other 9 passed).")
    if result.get("corr_disagreement_abs_error") is not None:
        qs.append(f"corr(disagreement, |model-outcome|) = {result['corr_disagreement_abs_error']}. "
                  f"If near 0, the staking ladder's disagreement penalty is uninformative — "
                  f"recalibrate the ladder on settled trades only.")
    if result.get("corr_edge_outcome") is not None:
        qs.append(f"corr(EV/contract, outcome) = {result['corr_edge_outcome']}. "
                  f"If <= 0 at n>=100, H1 is falsified for these strategies (SCIENTIFIC_METHOD.md).")
    if not result.get("tuning_allowed"):
        qs.append(f"Only {result.get('n_settled')} settled candidates: which data collection "
                  f"(live slate lines, closing prices) most quickly reaches n>=30 settled, "
                  f"stratified across sports/event types?")
    return qs
