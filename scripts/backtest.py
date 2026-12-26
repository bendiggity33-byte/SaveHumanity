#!/usr/bin/env python3
"""Walk-forward OOS backtest CLI. Writes reports/BACKTEST_OOS.md + data/backtest_latest.json.
Usage: python scripts/backtest.py [--league NBA]"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings, ROOT
from savehumanity.db import connect
from savehumanity.analysis import walkforward_oos, prop_walkforward, staking_study, gate_sensitivity

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--league", default="NBA"); a = ap.parse_args()
    s = Settings(); c = connect(s.db_path)
    wf = walkforward_oos(c, a.league)
    L = [f"# Walk-Forward OOS Backtest — {a.league}", "",
         "Leakage-free: every prediction uses only games before it. See docs/SCIENTIFIC_METHOD.md.", "",
         f"- Scored games: {wf.get('n_scored')} of {wf.get('n_verified_total')} verified finals",
         f"- Source rows: {wf.get('source_rows_note')}", ""]
    if wf.get("ll_blend") is not None:
        L += ["| Estimator | Log-loss ↓ | Brier ↓ |", "|---|---|---|",
              f"| A (efficiency) | {wf['ll_a']:.4f} | {wf['brier_a']:.4f} |",
              f"| B (Elo/logit) | {wf['ll_b']:.4f} | {wf['brier_b']:.4f} |",
              f"| Blend | {wf['ll_blend']:.4f} | {wf['brier_blend']:.4f} |", "",
              f"- Paired t (blend−A log-loss): {wf['t_blend_minus_a']} (negative ⇒ blend better; |t|≳2 suggestive)",
              f"- Paired t (blend−B log-loss): {wf['t_blend_minus_b']}",
              f"- Mean estimator disagreement: {wf.get('mean_disagreement')}", "",
              "## Calibration (blend deciles)", "| Bin | n | Mean predicted | Empirical rate |", "|---|---|---|---|"]
        for b in wf.get("calibration_blend", []):
            L.append(f"| {b['bin']} | {b['n']} | {b['mean_pred']} | {b['empirical_rate']} |")
        L += ["", "## Verdict vs promotion rule (docs/SCIENTIFIC_METHOD.md)",
              "Promote only if n≥100, blend log-loss < min(A,B), and calibration bins (n≥20) within 0.08. "
              "This report states the numbers; the promotion decision is recorded via a new pre-registration version, never by editing history."]
    else:
        L.append("Insufficient verified finals for walk-forward scoring (need prior-games per team ≥5 and ≥10 prior home games). Live Actions collection fills this.")
    try:
        pw = prop_walkforward(c, a.league)
        L += ["", f"## Player-prop walk-forward — {a.league}", "",
              f"- Scored prop-games: {pw.get('n_scored')} · log-loss {pw.get('ll_over_model')} · Brier {pw.get('brier_over_model')} · base over-rate {pw.get('base_rate_over')}",
              f"- 9-of-10 flagged: {pw.get('flagged_9of10')}  vs unflagged: {pw.get('unflagged')}",
              "Question answered by this table: does the 9-of-10 flag beat its own predicted probability out-of-sample? If realized < predicted, the flag is overfit to the proxy line."]
        wf["prop_walkforward"] = pw
    except Exception as e:
        L += ["", f"Prop walk-forward unavailable: {e}"]
    (ROOT / "data").mkdir(exist_ok=True)
    try:
        sk = staking_study(c, a.league)
        L += ["", f"## Staking study — {a.league} ({sk['market']})", "",
              f"Gates-passed signals simulated: {sk['n_gates_passed_signals']}", "",
              "| Policy | n | Units staked | P&L (units) | ROI % | Win rate | Max DD (u) |", "|---|---|---|---|---|---|---|"]
        for name, srow in sk["policies"].items():
            if srow.get("n"): L.append(f"| {name} | {srow['n']} | {srow['units_staked']} | {srow['pnl_units']} | {srow['roi_pct']} | {srow['win_rate']} | {srow['max_drawdown_units']} |")
        L += ["", "Tier calibration (confidence tiers): " + json.dumps(sk["tier_calibration"])]
        wf["staking_study"] = sk
    except Exception as e:
        L.append(f"\nStaking study unavailable: {e}")
    try:
        gs = gate_sensitivity(c, a.league)
        L += ["", f"## Gate-threshold sensitivity — {a.league} (flat 1u, fee-net, synthetic prices)", "",
              "| Thresholds | n signals | P&L units | ROI % |", "|---|---|---|---|"]
        for k, v in gs["grid"].items():
            L.append(f"| {k} | {v['n']} | {v['pnl_units']} | {v['roi_pct']} |")
        L.append("\nNote: sensitivity on n<100 signals is exploratory; promotion requires the OOS protocol in docs/SCIENTIFIC_METHOD.md.")
        wf["gate_sensitivity"] = gs
    except Exception as e:
        L.append(f"\nGate sensitivity unavailable: {e}")
    wf.pop("scored_all", None)  # keep JSON artefact small; staking study consumed it in-process
    out = ROOT / "reports" / "BACKTEST_OOS.md"; out.write_text("\n".join(L), encoding="utf-8")
    (ROOT / "data" / "backtest_latest.json").write_text(json.dumps(wf, indent=2), encoding="utf-8")
    print(f"scored={wf.get('n_scored')} ll_blend={wf.get('ll_blend')} -> {out}")
    return 0

if __name__ == "__main__": raise SystemExit(main())
