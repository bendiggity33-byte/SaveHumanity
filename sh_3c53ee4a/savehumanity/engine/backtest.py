"""Walk-forward backtesting + gate ablation (the self-improvement evidence).

Inputs are settled decision records: prob_model (as estimated BEFORE the
event), price paid, side outcome, per-gate pass/fail. Outputs per strategy:
  * log-loss / Brier vs the market prior (out-of-sample, chronological)
  * ROI on 1-unit standardised stakes
  * gate ablation: win-rate & ROI split by pass/pass-fail of each gate —
    a gate whose failures win as often as its passes is a candidate for
    removal; a gate whose passes strongly outperform is kept. Suggestions
    are generated from these numbers, never from intuition alone.
"""
from __future__ import annotations

from ..stats_math import brier, log_loss, pearson


def _roi(records: list[dict]) -> float:
    stake = sum(r.get("stake_usd", 1.0) for r in records)
    pnl = sum(r.get("pnl_usd", 0.0) for r in records)
    return pnl / stake if stake > 0 else 0.0


def evaluate_strategy(records: list[dict]) -> dict:
    """records: {prob_model, prob_market, price, won(bool side won), stake_usd, pnl_usd, gates{Gi:bool}}"""
    recs = sorted(records, key=lambda r: r.get("ts_iso", ""))
    n = len(recs)
    if n == 0:
        return {"n": 0, "status": "no settled trades yet"}
    half = n // 2
    oos = recs[half:] or recs  # second half = out-of-sample walk-forward slice
    ll_model = sum(log_loss(r["prob_model"], r["won"]) for r in oos) / len(oos)
    ll_mkt = sum(log_loss(r["prob_market"], r["won"]) for r in oos if r.get("prob_market") is not None) / max(1, sum(1 for r in oos if r.get("prob_market") is not None))
    br = sum(brier(r["prob_model"], r["won"]) for r in oos) / len(oos)
    ablation = {}
    gate_ids = set()
    for r in recs:
        gate_ids.update((r.get("gates") or {}).keys())
    for g in sorted(gate_ids):
        passed = [r for r in recs if (r.get("gates") or {}).get(g)]
        failed = [r for r in recs if (r.get("gates") or {}).get(g) is False]
        ablation[g] = {
            "pass_n": len(passed), "pass_winrate": (sum(r["won"] for r in passed) / len(passed)) if passed else None,
            "pass_roi": _roi(passed), "fail_n": len(failed),
            "fail_winrate": (sum(r["won"] for r in failed) / len(failed)) if failed else None,
            "fail_roi": _roi(failed),
        }
    xs = [r["prob_model"] for r in recs]
    ys = [1.0 if r["won"] else 0.0 for r in recs]
    return {
        "n": n, "oos_slice_n": len(oos),
        "oos_log_loss_model": round(ll_model, 4), "oos_log_loss_market": round(ll_mkt, 4) if ll_mkt else None,
        "oos_brier": round(br, 4), "roi_all": round(_roi(recs), 4),
        "prob_outcome_correlation": round(pearson(xs, ys), 4),
        "gate_ablation": ablation,
        "beats_market_oos": (ll_model < ll_mkt) if ll_mkt else None,
    }


def rank_strategies(evals: dict[str, dict]) -> list[dict]:
    rows = [{"strategy_id": k, **v} for k, v in evals.items()]
    return sorted(rows, key=lambda r: (r.get("roi_all") if isinstance(r.get("roi_all"), (int, float)) else -9), reverse=True)
