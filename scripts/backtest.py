#!/usr/bin/env python3
"""Walk-forward OOS backtest CLI. Writes reports/BACKTEST_OOS.md + data/backtest_latest.json.
Usage: python scripts/backtest.py [--league NBA]"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings, ROOT
from savehumanity.db import connect
from savehumanity.analysis import walkforward_oos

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
    out = ROOT / "reports" / "BACKTEST_OOS.md"; out.write_text("\n".join(L), encoding="utf-8")
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "backtest_latest.json").write_text(json.dumps(wf, indent=2), encoding="utf-8")
    print(f"scored={wf.get('n_scored')} ll_blend={wf.get('ll_blend')} -> {out}")
    return 0

if __name__ == "__main__": raise SystemExit(main())
