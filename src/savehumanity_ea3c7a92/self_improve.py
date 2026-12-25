"""Self-improvement loop: measure each gate's lift (pass vs fail win-rate) and
each event type's ROI; PROPOSE changes with evidence. A gate may only be
proposed for removal with n>=20 settled in each bucket (else INSUFFICIENT_DATA).
Proposals are written to the suggestions log for review; nothing auto-deletes
a gate silently — the log entry is the audit trail (docs/06)."""
from __future__ import annotations

def evaluate(trades: list[dict], min_n: int = 20) -> dict:
    settled = [t for t in trades if t.get("settlement") == "SETTLED"]
    gate_rows = []
    gate_ids = sorted({gr["gate_id"] for t in settled for gr in t.get("gates", [])})
    for gid in gate_ids:
        pas = [t for t in settled if any(gr["gate_id"]==gid and gr["status"]=="pass" for gr in t.get("gates",[]))]
        fail = [t for t in settled if any(gr["gate_id"]==gid and gr["status"]=="fail" for gr in t.get("gates",[]))]
        def wr(xs): return round(sum(1 for x in xs if x.get("won"))/len(xs),4) if xs else None
        lift = None
        if pas and fail: lift = round(wr(pas)-wr(fail),4)
        proposal = "KEEP"
        if lift is not None and lift < -0.05 and len(pas) >= min_n and len(fail) >= min_n:
            proposal = "PROPOSE_REMOVE_OR_INVERT: gate pass bucket underperforms fail bucket by >5pts with adequate n"
        elif lift is None or len(pas) < min_n or len(fail) < min_n:
            proposal = "INSUFFICIENT_DATA: keep gate, collect more settled samples (counterfactuals of rejected trades required)"
        gate_rows.append({"gate_id": gid, "n_pass": len(pas), "winrate_pass": wr(pas),
                          "n_fail": len(fail), "winrate_fail": wr(fail), "lift": lift, "proposal": proposal})
    return {"settled_n": len(settled), "gates": gate_rows,
            "rules": ["Remove low performers only with n>=20/bucket and negative lift; log every change in docs/06.",
                      "New strategy ideas must beat the market-prior blend on OOS log-loss before replacing an estimator."]}
