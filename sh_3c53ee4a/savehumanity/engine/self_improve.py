"""Self-improvement loop: turn backtest evidence into tested suggestions.

Rule (strict): a suggestion is only emitted with (a) the measured numbers
behind it and (b) a falsifiable test. Low-performing gates/strategies are
proposed for removal ONLY on ablation evidence; nothing is auto-applied to
live thresholds — changes are logged for review and applied by committing
a new preregistration version (the audit-friendly path).
"""
from __future__ import annotations


def generate_suggestions(strategy_evals: dict[str, dict], *, min_n: int = 20) -> list[dict]:
    suggestions: list[dict] = []
    for sid, ev in strategy_evals.items():
        n = ev.get("n", 0)
        if n < min_n:
            suggestions.append({
                "strategy_id": sid, "kind": "collect_more_data",
                "evidence": f"only n={n} settled trades (<{min_n} minimum for inference)",
                "proposal": "Keep the strategy in evaluate-only mode; do not tune thresholds on noise.",
                "test": "Re-evaluate once n>=20 settled trades exist.",
            })
            continue
        if ev.get("beats_market_oos") is False:
            suggestions.append({
                "strategy_id": sid, "kind": "demote_strategy",
                "evidence": f"OOS log-loss model={ev.get('oos_log_loss_model')} vs market={ev.get('oos_log_loss_market')} (n={n})",
                "proposal": "Suspend live sizing for this strategy; keep as projection-only until a revised preregistration beats the market anchor OOS.",
                "test": "Walk-forward log-loss on the next 20 settled events must beat the market prior.",
            })
        for gate, ab in (ev.get("gate_ablation") or {}).items():
            pw, fw = ab.get("pass_winrate"), ab.get("fail_winrate")
            if pw is not None and fw is not None and ab.get("pass_n", 0) >= 10 and ab.get("fail_n", 0) >= 10:
                if fw >= pw:
                    suggestions.append({
                        "strategy_id": sid, "kind": "gate_review", "gate": gate,
                        "evidence": f"{gate} pass winrate={pw:.2f} (n={ab['pass_n']}) vs fail winrate={fw:.2f} (n={ab['fail_n']}) — gate is not discriminating",
                        "proposal": f"Candidate for removal/rework of {gate} in next preregistration version.",
                        "test": "Ablation on next 20 settled events: fail-group winrate must stay < pass-group before removal is confirmed.",
                    })
                elif pw - fw >= 0.20:
                    suggestions.append({
                        "strategy_id": sid, "kind": "gate_keep", "gate": gate,
                        "evidence": f"{gate} pass winrate={pw:.2f} vs fail={fw:.2f} (spread {(pw-fw):.2f})",
                        "proposal": f"Keep {gate}; it is carrying measurable signal.",
                        "test": "Spread remains >=0.10 on the next 20 settled events.",
                    })
    if not suggestions:
        suggestions.append({
            "strategy_id": "*", "kind": "no_action",
            "evidence": "no strategy reached minimum sample or no ablation trigger fired",
            "proposal": "Continue collection; revisit after next settlement batch.",
            "test": "n/a",
        })
    return suggestions


# Standing improvement backlog (human/agent-authored candidates). Each is
# implemented as a testable experiment, not an opinion. Status is updated
# in docs/SUGGESTIONS_LOG.md as evidence arrives.
STANDING_IDEAS = [
    {"id": "IMP-01", "idea": "Calibrate Kalshi fee model against realised demo fills",
     "test": "Compare modelled fee vs fill fees over >=30 fills; refit fee_per_dollar if |error|>15%."},
    {"id": "IMP-02", "idea": "Raise gate pass prevalence study: trades at exactly 8/10 vs 10/10 ROI",
     "test": "Split settled trades by pass_fraction bands; if 8/10 band ROI<=0 with n>=20, raise threshold to 0.9 in new prereg version."},
    {"id": "IMP-03", "idea": "Weather: measure price reaction lag to NWS forecast revisions",
     "test": "Join NWS revision timestamps to Kalshi ticks; estimate minutes-to-half-reaction; add as gate G3b feature if lag>0 stable."},
    {"id": "IMP-04", "idea": "Injury-minute redistribution: validate simulated prop means vs actuals on Out-star games",
     "test": "Backtest prop sims on games where a teammate was Out; report mean absolute error vs no-adjustment baseline."},
    {"id": "IMP-05", "idea": "Closing-line value (CLV) tracking as primary strategy KPI",
     "test": "Record model prob vs closing devigged prob for every settled pick; strategies with positive mean CLV over n>=20 are promoted."},
    {"id": "IMP-06", "idea": "Weather estimator semantics + sd calibration: daily-extreme first, then per-city sd",
     "test": "Turn-9 diagnosis (n=168): 'above' diff -0.086 (beats market), 'below' +1.98, interval +0.585 — errors concentrate where hourpoint temp != settlement extreme. Step 1: daymax/daymin variant (aggregates now tracked) must collapse below/interval diffs at n>=20 resolved-with-aggregates. Step 2: fit per-city sd from NWS station observations (KNYC/KMDW/KMIA/KLAX, 7d window) vs snapshot forecasts — joins use only prior-issue FULL-DAY (>=20h) forecast extremes from forecast_extremes.jsonl (turn-11 coverage fix; partial-day joins excluded). If neither closes >=50% of the latest-per-market gap (+0.585), weather stays research-only."},
]
