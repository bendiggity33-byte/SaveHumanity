#!/usr/bin/env python3
"""Price-as-function-of-time study -> reports/TIME_PRICE_STUDY.md (slope, corr, autocorr, vol)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from savehumanity.config import Settings
from savehumanity.db import connect
from savehumanity.analysis import time_price_study

def main() -> int:
    s = Settings(); c = connect(s.db_path)
    st = time_price_study(c)
    L = ["# Time–Price Study (Kalshi demo ticks)", "",
         "Slope = OLS $/hour of yes-mid vs epoch seconds. Autocorr lag-1 > 0 ⇒ momentum-like; < 0 ⇒ mean-reversion-like. No claim is made for tickers listed as insufficient.", ""]
    if st["tickers_scored"]:
        L += ["| Ticker | n | Span h | Slope $/h | Corr(t,p) | Autocorr₁ | Mean |Δtick| | First→Last $ |", "|---|---|---|---|---|---|---|---|"]
        for r in st["tickers_scored"]:
            L.append(f"| {r['ticker']} | {r['n']} | {r['span_hours']} | {r['slope_usd_per_hour']:.4f} | {r['corr_time_price']:.3f} | {r['autocorr_lag1']:.3f} | {r['mean_abs_tick_move']:.4f} | {r['first_mid']}→{r['last_mid']} |")
    else:
        L.append("No ticker has enough ticks yet (live collection runs in GitHub Actions; sandbox egress blocked — see LIMITATIONS L1).")
    if st["insufficient"]:
        L += ["", "## Insufficient ticks (<10)", *[f"- {x['ticker']}: n={x['n']}" for x in st["insufficient"][:30]]]
    out = Path(__file__).resolve().parents[1] / "reports" / "TIME_PRICE_STUDY.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"scored={len(st['tickers_scored'])} insufficient={len(st['insufficient'])} -> {out}")
    return 0

if __name__ == "__main__": raise SystemExit(main())
