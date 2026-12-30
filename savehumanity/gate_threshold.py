"""Gate-threshold evaluation (session be3d297b, Priority 6).

Reads the resolved signals produced by ``signal_roi.build`` (read-only) and reports, for each
gate-count cutoff, the net ROI of the signals that clear it. It evaluates:

* the configured rule ``min_gate_fraction`` (config.py, currently 0.75 of 10 gates -> >= 8/10),
  with hard gates still required by the pipeline;
* the 50% and 100% alternatives the analysis module asks about;
* every single cutoff 1..10, so no threshold is chosen by looking only at the favourable one.

Honesty limits (also written into the output):
* The sample is the resolved signal set only (n is tens, not hundreds). Any ranking here is
  in-sample and cannot be called validated.
* The "chronological split" is a temporal pseudo-holdout. It is reported for transparency, not
  as out-of-sample evidence. A true OOS test needs more resolved signals than exist today.
* Counterfactual only: these are signals held to settlement at the recorded price, net of the
  published taker fee. They are not executed trades and are never blended with section A of the
  accounting report.

Deterministic: no randomness, no wall-clock fields in the payload.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import signal_roi

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "reports" / "GATE_THRESHOLD__be3d297b.json"
OUT_MD = ROOT / "reports" / "GATE_THRESHOLD__be3d297b.md"
CONFIGURED_FRACTION = 0.75


def _stats(rows: list[dict]) -> dict:
    """Same metric block as the signal pack (signal_roi.stats): ROI, t-test p, verdict."""
    if not rows:
        return {"n": 0, "wins": 0, "staked_usd": 0.0, "pnl_usd": 0.0, "roi": None,
                "p_value": None, "verdict": "NO DATA"}
    shaped = [{"id": r["signal_id"], "pnl_usd": float(r["pnl_usd"]), "stake_usd": float(r["stake_usd"]),
               "price_usd": float(r["price_usd"]), "evidence_ts": r.get("evidence_ts")} for r in rows]
    st = signal_roi.stats(shaped)
    return {"n": st["n"], "wins": st["wins"], "staked_usd": st["staked_usd"], "pnl_usd": st["pnl_usd"],
            "roi": st["roi"], "p_value": st["p_value"], "verdict": st["verdict"]}


def _need(fraction: float, total: int) -> int:
    """Smallest integer gate count k with k/total >= fraction (no float drift)."""
    import math
    return max(0, math.ceil(round(fraction * total, 9)))


def evaluate(signals: list[dict]) -> dict:
    """signals: resolved rows with gates_passed, gates_total, stake_usd, pnl_usd, won, signal_ts."""
    rows = [r for r in signals if r.get("gates_total")]
    if not rows:
        return {"n_resolved": 0, "cutoffs": [], "configured": None, "verdict": "NO RESOLVED SIGNALS"}
    total = int(rows[0]["gates_total"])
    rows = sorted(rows, key=lambda r: (str(r.get("signal_ts") or ""), int(r["signal_id"])))
    half = len(rows) // 2
    early, late = rows[:half], rows[half:]

    cutoffs = []
    for k in range(1, total + 1):
        sel = [r for r in rows if int(r["gates_passed"]) >= k]
        cutoffs.append({"min_gates": k, "fraction": round(k / total, 4),
                        "all": _stats(sel),
                        "early_half": _stats([r for r in early if int(r["gates_passed"]) >= k]),
                        "late_half": _stats([r for r in late if int(r["gates_passed"]) >= k])})

    def _at(fraction):
        k = _need(fraction, total)
        return next(c for c in cutoffs if c["min_gates"] == k)

    configured = _at(CONFIGURED_FRACTION)
    fifty = _at(0.5)
    hundred = _at(1.0)
    return {
        "n_resolved": len(rows), "gates_total": total,
        "chronological_split": {"early_n": len(early), "late_n": len(late),
                                "boundary_signal_ts": str(late[0].get("signal_ts")) if late else None},
        "configured_rule": {"min_gate_fraction": CONFIGURED_FRACTION,
                            "min_gates": configured["min_gates"], **configured["all"]},
        "alt_50pct": {"min_gates": fifty["min_gates"], **fifty["all"]},
        "alt_100pct": {"min_gates": hundred["min_gates"], **hundred["all"]},
        "cutoffs": cutoffs,
        "limits": [
            "In-sample only: the resolved sample is too small for a true out-of-sample test.",
            "The early/late split is a temporal pseudo-holdout, not validation evidence.",
            "Counterfactual, held-to-settlement, net of taker fee; not executed trades.",
        ],
    }


def build(db_path=None) -> dict:
    sig = signal_roi.build(db_path or signal_roi.DEFAULT_DB)
    resolved = sig["rankings"]["signals_all"]
    resolved = [r for r in resolved if r.get("roi") is not None or r.get("pnl_usd") is not None]
    res = evaluate(resolved)
    body = json.dumps(res, sort_keys=True, default=str)
    res["input_result_fingerprint"] = sig.get("reproduce", {}).get("result_fingerprint")
    res["payload_sha256"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return res


def _r(v):
    return '—' if v is None else f'{v:.4f}'


def render_md(p: dict) -> str:
    if not p.get("cutoffs"):
        return "# Gate threshold evaluation\n\nNo resolved signals.\n"
    L = ["# Gate threshold evaluation (be3d297b)", "",
         "Counterfactual, in-sample. Held to settlement at the recorded price, net of taker fee.",
         "Not executed trades; not out-of-sample validated (see limits).", "",
         f"Resolved signals: **{p['n_resolved']}** over **{p['gates_total']}** gates. "
         f"Payload `{p['payload_sha256'][:16]}`.", ""]
    c = p["configured_rule"]
    L += ["## Configured rule", "",
          f"`min_gate_fraction = {c['min_gate_fraction']}` -> at least **{c['min_gates']}/{p['gates_total']}** gates "
          f"(n={c['n']}, net ${c['pnl_usd']:.2f} on ${c['staked_usd']:.2f}, ROI {_r(c['roi'])}, p={_r(c['p_value'])}, {c['verdict']}).", "",
          "## Thresholds 50% and 100%", "",
          f"- 50% (>= {p['alt_50pct']['min_gates']}/{p['gates_total']}): n={p['alt_50pct']['n']}, ROI {p['alt_50pct']['roi']}",
          f"- 100% (>= {p['alt_100pct']['min_gates']}/{p['gates_total']}): n={p['alt_100pct']['n']}, ROI {p['alt_100pct']['roi']}", "",
          "## Every cutoff", "",
          "| min gates | n | wins | net P&L | ROI | p | verdict | early-half ROI (n) | late-half ROI (n) |",
          "|---:|---:|---:|---:|---:|---:|---|---|---|"]
    for r in p["cutoffs"]:
        a, e, l = r["all"], r["early_half"], r["late_half"]
        f = lambda s: f"{s['roi']} ({s['n']})" if s["roi"] is not None else f"— ({s['n']})"
        L.append(f"| {r['min_gates']} | {a['n']} | {a['wins']} | {a['pnl_usd']:.4f} | {_r(a['roi'])} | "
                 f"{_r(a['p_value'])} | {a['verdict']} | {f(e)} | {f(l)} |")
    L += ["", "## Limits", ""] + [f"- {x}" for x in p["limits"]] + [""]
    return "\n".join(L)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Gate-threshold evaluation (in-sample, counterfactual).")
    ap.add_argument("--db", default=str(signal_roi.DEFAULT_DB))
    ap.add_argument("--out-json", default=str(OUT_JSON))
    ap.add_argument("--out-md", default=str(OUT_MD))
    args = ap.parse_args(argv)
    p = build(args.db)
    Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_json).write_text(json.dumps(p, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    Path(args.out_md).write_text(render_md(p), encoding="utf-8")
    print(f"gate threshold report written: {args.out_md} (n={p.get('n_resolved')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
