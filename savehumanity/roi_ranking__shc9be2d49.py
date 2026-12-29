"""ROI ranking of stored signals — one reproducible command (session shc9be2d49).

What it answers, in plain terms:
  * If we had bought 1 contract of YES at each stored signal's price, what
    would have happened once Kalshi settled the market?  (realized ROI)
  * Which signal groups (strategy x gate decision x league) earned the most
    ROI, and how much evidence sits behind each number?
  * Did the validation gates (BET vs REJECT) pick better signals than the
    raw signal stream?

Rules that keep the numbers honest:
  * Read-only sqlite; stdlib only; no network.  Same DB bytes -> same report.
  * Synthetic SEED rows (game_id 'SEED-*') are excluded.  Only signals whose
    ticker has a Kalshi resolution (yes/no) are settled.  Everything else is
    reported as "unsettled" with counts — never imputed.
  * The same market is often emitted many times (85 tickers / 297 signals).
    The PRIMARY view keeps only the first signal per ticker, so repeats do not
    inflate n.  The ALL-SIGNALS view is shown beside it for transparency.
  * Fees are an ASSUMPTION (0.07 * p * (1-p) per contract, the project's frozen
    assumption); gross ROI is shown alongside net.
  * Groups below MIN_N distinct tickers are listed but NOT ranked.
  * Bootstrap CI / p-value use a fixed seed, so reruns are identical.

Reproduce:
    python -m savehumanity.roi_ranking__shc9be2d49
    # or:  scripts/reproduce_roi.sh
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sqlite3
from collections import defaultdict
from pathlib import Path

FEE_RATE = 0.07          # ASSUMED Kalshi-style fee coefficient (same as settlement replay)
MIN_N = 5                # minimum distinct tickers before a group may be ranked
BOOT_ITERS = 2000
BOOT_SEED = 20261229     # fixed seed => reproducible CIs
SEED_PREFIX = "SEED-"
TOP_K = 15

DEFAULT_DB = "data/savehumanity.db"
DEFAULT_OUT_MD = "reports/ROI_RANKING__shc9be2d49.md"
DEFAULT_OUT_JSON = "data/roi_ranking__shc9be2d49.json"


# ---------------------------------------------------------------- math helpers
def fee_per_contract(price: float, fee_rate: float = FEE_RATE) -> float:
    return fee_rate * price * (1.0 - price)


def contract_outcome(side: str, price: float, result: str) -> dict:
    """1 contract bought on `side` at `price`; `result` is the Kalshi yes/no."""
    win = (side == "yes" and result == "yes") or (side == "no" and result == "no")
    gross = (1.0 - price) if win else -price
    fee = fee_per_contract(price)
    net = gross - fee
    cost = price + fee  # cash at risk per contract
    return {"win": win, "gross": gross, "fee": fee, "net": net, "cost": cost}


def wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def max_drawdown(ordered: list[float]) -> float:
    peak = cum = worst = 0.0
    for x in ordered:
        cum += x
        peak = max(peak, cum)
        worst = min(worst, cum - peak)
    return -worst  # positive number = size of worst peak-to-trough loss


def bootstrap_roi(recs: list[dict], iters: int = BOOT_ITERS, seed: int = BOOT_SEED):
    """95% CI of ROI (sum net / sum cost) and one-sided p(mean net <= 0)."""
    n = len(recs)
    if n == 0:
        return (0.0, 0.0, 1.0)
    rng = random.Random(seed)
    nets = [r["net"] for r in recs]
    costs = [r["cost"] for r in recs]
    obs_mean = sum(nets) / n
    centred = [x - obs_mean for x in nets]  # H0: mean net = 0
    rois, ge = [], 0
    for _ in range(iters):
        idx = [rng.randrange(n) for _ in range(n)]
        sn = sum(nets[i] for i in idx)
        sc = sum(costs[i] for i in idx)
        rois.append(sn / sc if sc > 0 else 0.0)
        bm = sum(centred[i] for i in idx) / n
        if bm >= obs_mean:
            ge += 1
    rois.sort()
    lo = rois[int(0.025 * (iters - 1))]
    hi = rois[int(0.975 * (iters - 1))]
    return (lo, hi, (ge + 1) / (iters + 1))


def summarize(recs: list[dict]) -> dict:
    """recs: chronological settled records for one group (one per ticker or all)."""
    n = len(recs)
    if n == 0:
        return {"n": 0}
    wins = sum(1 for r in recs if r["win"])
    net = sum(r["net"] for r in recs)
    gross = sum(r["gross"] for r in recs)
    cost = sum(r["cost"] for r in recs)
    lo_w, hi_w = wilson_ci(wins, n)
    roi_lo, roi_hi, p_val = bootstrap_roi(recs)
    brier_m = sum((r["model_prob"] - (1.0 if r["win"] else 0.0)) ** 2 for r in recs) / n
    brier_k = sum((r["market_prob"] - (1.0 if r["win"] else 0.0)) ** 2 for r in recs) / n
    return {
        "n": n,
        "tickers": len({r["ticker"] for r in recs}),
        "wins": wins,
        "win_rate": wins / n,
        "win_rate_ci95": [lo_w, hi_w],
        "mean_price": sum(r["price"] for r in recs) / n,
        "total_net_usd": net,
        "total_gross_usd": gross,
        "total_fee_usd": sum(r["fee"] for r in recs),
        "total_cost_usd": cost,
        "roi_net": net / cost if cost > 0 else 0.0,
        "roi_gross": gross / sum(r["price"] for r in recs),
        "roi_ci95": [roi_lo, roi_hi],
        "p_mean_net_le_0": p_val,
        "max_drawdown_usd": max_drawdown([r["net"] for r in recs]),
        "brier_model": brier_m,
        "brier_market": brier_k,
        "mean_ev_claimed": (sum(r["ev"] for r in recs if r["ev"] is not None)
                            / max(1, sum(1 for r in recs if r["ev"] is not None))),
    }


# ---------------------------------------------------------------- data loading
QUERY = """
SELECT s.id, s.ts, s.game_id, s.ticker, s.strategy_id, s.side, s.model_prob,
       s.market_prob, s.price_usd, s.ev_per_contract, s.decision,
       r.result, m.league, m.category
FROM signals s
LEFT JOIN market_resolutions r ON r.ticker = s.ticker
LEFT JOIN markets m ON m.ticker = s.ticker
ORDER BY s.ts, s.id
"""


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_records(db_path: str | Path) -> tuple[list[dict], dict]:
    """Return (settled records chronological, coverage counts)."""
    uri = f"file:{Path(db_path).as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(QUERY).fetchall()
        counts = {
            "signals_total": len(rows),
            "excluded_synthetic_seed": 0,
            "unsettled_no_resolution": 0,
            "excluded_bad_side_or_price": 0,
            "settled": 0,
        }
        settled = []
        by_strategy = defaultdict(lambda: {"signals": 0, "settled": 0, "pending": 0})
        for r in rows:
            if (r["game_id"] or "").startswith(SEED_PREFIX):
                counts["excluded_synthetic_seed"] += 1
                continue
            by_strategy[r["strategy_id"]]["signals"] += 1
            if r["result"] not in ("yes", "no"):
                counts["unsettled_no_resolution"] += 1
                by_strategy[r["strategy_id"]]["pending"] += 1
                continue
            by_strategy[r["strategy_id"]]["settled"] += 1
            price = r["price_usd"]
            side = (r["side"] or "").lower()
            if side not in ("yes", "no") or price is None or not (0.0 < price < 1.0):
                counts["excluded_bad_side_or_price"] += 1
                continue
            o = contract_outcome(side, float(price), r["result"])
            league = r["league"] or r["category"] or "unknown"
            settled.append({
                "signal_id": r["id"], "ts": r["ts"], "ticker": r["ticker"],
                "strategy": r["strategy_id"], "decision": r["decision"],
                "league": league, "side": side, "price": float(price),
                "model_prob": float(r["model_prob"]), "market_prob": float(r["market_prob"]),
                "ev": r["ev_per_contract"], "result": r["result"], **o,
                "roi_net": o["net"] / o["cost"],
            })
        counts["settled"] = len(settled)
        counts["by_strategy"] = {k: dict(v) for k, v in sorted(by_strategy.items())}
        meta = {
            "db_sha256": _sha256_file(Path(db_path)),
            "row_counts": {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                           for t in ("signals", "markets", "market_resolutions", "trades")},
            "signal_ts_range": [rows[0]["ts"], rows[-1]["ts"]] if rows else None,
        }
        return settled, {"coverage": counts, **meta}
    finally:
        conn.close()


def first_per_ticker(recs: list[dict]) -> list[dict]:
    """PRIMARY sample: earliest signal per (strategy, ticker).

    Keyed by strategy as well as ticker so that every strategy keeps its own
    independent sample; strategies are then compared on the same markets.
    """
    seen, out = set(), []
    for r in recs:  # already chronological
        k = (r["strategy"], r["ticker"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


# ---------------------------------------------------------------- grouping
def group_by(recs: list[dict], keyfn) -> dict:
    g = defaultdict(list)
    for r in recs:
        g[keyfn(r)].append(r)
    return dict(g)


def rank_groups(groups: dict, min_n: int = MIN_N) -> list[dict]:
    """Summarize each group on the PRIMARY (first-per-ticker) view and rank by ROI."""
    rows = []
    for key, recs in groups.items():
        s = summarize(recs)
        rows.append({"key": key, **s, "rankable": s["tickers"] >= min_n})
    rows.sort(key=lambda x: (not x["rankable"], -x.get("roi_net", 0.0), str(x["key"])))
    for i, row in enumerate(r for r in rows if r["rankable"]):
        row["rank"] = i + 1
    return rows


# ---------------------------------------------------------------- report
def _pct(x: float) -> str:
    return f"{x * 100:+.1f}%"


def _usd(x: float) -> str:
    return f"{'+' if x >= 0 else '-'}${abs(x):.2f}"


def build_payload(db_path: str | Path) -> dict:
    settled, meta = load_records(db_path)
    primary = first_per_ticker(settled)

    gate_view = {}
    for name, subset in (("ALL", settled), ("BET", [r for r in settled if r["decision"] == "BET"]),
                         ("REJECT", [r for r in settled if r["decision"] == "REJECT"])):
        gate_view[name] = {"all_signals": summarize(subset),
                           "first_per_ticker": summarize(first_per_ticker(subset))}

    strat_dec = rank_groups(group_by(primary, lambda r: (r["strategy"], r["decision"], r["league"])))
    by_league = rank_groups(group_by(primary, lambda r: r["league"]))
    by_strategy = rank_groups(group_by(primary, lambda r: r["strategy"]))
    by_decision = rank_groups(group_by(primary, lambda r: r["decision"]))

    # Individual ranking uses the PRIMARY view (earliest signal per ticker) so one
    # market cannot occupy several top slots.
    signal_rows = []
    for r in sorted(primary, key=lambda x: (-x["roi_net"], x["ts"], x["signal_id"])):
        signal_rows.append({"signal_id": r["signal_id"], "ts": r["ts"], "ticker": r["ticker"],
                            "strategy": r["strategy"], "decision": r["decision"],
                            "price": r["price"], "model_prob": r["model_prob"],
                            "result": r["result"], "win": r["win"], "net_usd": r["net"],
                            "roi_net": r["roi_net"]})

    return {
        "fingerprint": {
            "db_path": str(db_path), "db_sha256": meta["db_sha256"],
            "row_counts": meta["row_counts"], "signal_ts_range": meta["signal_ts_range"],
            "code_sha256": _sha256_file(Path(__file__)),
            "params": {"fee_rate": FEE_RATE, "min_n_tickers": MIN_N,
                       "bootstrap_iters": BOOT_ITERS, "bootstrap_seed": BOOT_SEED},
        },
        "coverage": meta["coverage"],
        "gate_view": gate_view,
        "ranking_strategy_decision_league": strat_dec,
        "ranking_by_league": by_league,
        "ranking_by_strategy": by_strategy,
        "ranking_by_decision": by_decision,
        "signals_ranked": signal_rows,
    }


def _table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join("---:" if i else "---" for i in range(len(headers))) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out)


def _rank_rows(rows: list[dict], label_fn) -> list[list[str]]:
    out = []
    for r in rows:
        if r["n"] == 0:
            continue
        rank = str(r["rank"]) if r.get("rank") else "—"
        out.append([rank, label_fn(r["key"]), str(r["tickers"]), str(r["n"]),
                    f"{r['win_rate'] * 100:.0f}%", _pct(r["roi_net"]),
                    f"[{_pct(r['roi_ci95'][0])}, {_pct(r['roi_ci95'][1])}]",
                    _usd(r["total_net_usd"]), f"{r['p_mean_net_le_0']:.2f}",
                    f"${r['max_drawdown_usd']:.2f}",
                    "ranked" if r["rankable"] else f"not ranked (<{MIN_N} markets)"])
    return out


RANK_HEADERS = ["Rank", "Group", "Markets", "Signals", "Win%", "ROI (net)",
                "ROI 95% CI", "Net $ (1 ct each)", "p(mean≤0)", "Max DD", "Status"]


def render_markdown(p: dict) -> str:
    fp, cov = p["fingerprint"], p["coverage"]
    L = []
    L.append("# ROI Ranking — signal leaderboard (reproducible)\n")
    L.append("Auto-generated by `python -m savehumanity.roi_ranking__shc9be2d49`. "
             "Do not edit by hand; rerun to regenerate.\n")
    L.append("## Read this first\n")
    L.append("- **ROI** = net profit ÷ cash at risk, buying 1 YES contract per stored signal at "
             "its recorded price, settled at Kalshi's resolution. Net deducts an *assumed* fee "
             f"({FEE_RATE} × p × (1−p)).")
    L.append("- **Primary view = first signal per (strategy, market)**. The same market is "
             "re-emitted many times, so repeats would inflate n. Each strategy keeps its own "
             "sample, so strategies are compared on identical markets. The all-signals view "
             "is shown too, for transparency.")
    L.append("- **p(mean≤0)** = bootstrap probability that the average net per contract is ≤ 0 "
             "under a null of no edge. Lower means stronger evidence. Many groups are compared, "
             "so p-values are not corrected and must not be read as proof.")
    L.append(f"- A group is only **ranked** with ≥{MIN_N} distinct markets. Smaller groups are "
             "listed for context but are noise, not a leaderboard position.")
    L.append("- Demo-only research. Nothing here is real-money advice.\n")

    L.append("## Reproduce\n")
    L.append("```bash\npython -m venv .venv && .venv/bin/pip install -r requirements.txt\n"
             ".venv/bin/python -m savehumanity.roi_ranking__shc9be2d49\n```\n")
    L.append("Same DB bytes → same report (checked by `tests/test_roi_ranking__shc9be2d49.py`).\n")
    L.append(f"- DB: `{fp['db_path']}`, sha256 `{fp['db_sha256']}`")
    L.append(f"- Row counts: {', '.join(f'{k}={v}' for k, v in fp['row_counts'].items())}")
    L.append(f"- Signal timestamp range (unix): {fp['signal_ts_range']}")
    L.append(f"- Code sha256: `{fp['code_sha256']}`\n")

    L.append("## Coverage\n")
    L.append(_table(["Class", "Count"], [
        ["Signals stored", str(cov["signals_total"])],
        ["Excluded: synthetic SEED rows", str(cov["excluded_synthetic_seed"])],
        ["Unsettled (no Kalshi resolution yet)", str(cov["unsettled_no_resolution"])],
        ["Excluded: bad side/price", str(cov["excluded_bad_side_or_price"])],
        ["**Settled and scored**", f"**{cov['settled']}**"],
    ]))
    L.append("\n**By strategy** (non-seed signals; *pending* = market not yet resolved):\n")
    L.append(_table(["Strategy", "Signals", "Settled", "Pending"],
                    [[k, str(v["signals"]), str(v["settled"]), str(v["pending"])]
                     for k, v in cov["by_strategy"].items()]))
    L.append("")

    gv = p["gate_view"]
    L.append("## Does the validation gate help? (BET vs REJECT)\n")
    rows = []
    for name in ("ALL", "BET", "REJECT"):
        a, b = gv[name]["all_signals"], gv[name]["first_per_ticker"]
        if a["n"] == 0:
            rows.append([name, "0", "0", "—", "—", "—", "—"])
            continue
        rows.append([name, str(a["n"]), str(b["n"]), f"{a['win_rate'] * 100:.0f}%",
                     _pct(a["roi_net"]), _pct(b["roi_net"]), f"{b['mean_price']:.2f}"])
    L.append(_table(["Gate outcome", "Signals (all)", "Samples (primary)", "Win% (all)",
                     "ROI net (all)", "ROI net (primary)", "Mean entry price (primary)"], rows))
    L.append("\nReading: a gate is only useful if BET ROI beats REJECT ROI *on the primary view* "
             "with enough tickers. Check the counts before trusting any difference.\n")

    L.append("## Ranking — strategy × gate decision × league (primary view)\n")
    L.append(_table(RANK_HEADERS, _rank_rows(p["ranking_strategy_decision_league"],
                                             lambda k: f"{k[0]} · {k[1]} · {k[2]}")) or "_no settled groups_")
    L.append("")
    L.append("## Ranking — by strategy (primary view)\n")
    L.append(_table(RANK_HEADERS, _rank_rows(p["ranking_by_strategy"], lambda k: k)) or "_none_")
    L.append("")
    L.append("## Ranking — by league (primary view)\n")
    L.append(_table(RANK_HEADERS, _rank_rows(p["ranking_by_league"], lambda k: k)) or "_none_")
    L.append("")

    sigs = p["signals_ranked"]
    L.append(f"## Individual signals ranked by ROI (primary view: one per strategy × market)\n")
    if not sigs:
        L.append("_No settled signals yet. Nothing to rank; the pipeline must collect resolutions first._\n")
    else:
        def row(s):
            return [s["strategy"].replace("SH-STRAT-", ""), s["decision"], s["ticker"],
                    f"{s['price']:.2f}", f"{s['model_prob']:.2f}",
                    "WIN" if s["win"] else "LOSS", _usd(s["net_usd"]), _pct(s["roi_net"])]
        hdr = ["Strategy", "Gate", "Ticker", "Entry", "Model p", "Result", "Net $", "ROI"]
        if len(sigs) <= 2 * TOP_K:
            L.append(_table(hdr, [row(s) for s in sigs]))
        else:
            L.append("**Top**\n")
            L.append(_table(hdr, [row(s) for s in sigs[:TOP_K]]))
            L.append("\n**Bottom**\n")
            L.append(_table(hdr, [row(s) for s in sigs[-TOP_K:]]))
        L.append("")

    L.append("## Limits\n")
    L.append("- Sample sizes are small (see Coverage). A high ROI on a handful of tickers is "
             "not evidence of an edge; the ranking exists so you can see the evidence per group.")
    L.append("- Only Kalshi-resolved markets are scored. Signals on markets that never resolve "
             "(or have no stored resolution) are not counted.")
    L.append("- Entry is the recorded signal price, not a fill. Slippage and queue position are "
             "not modelled. Fees are an assumption.")
    L.append("- Multiple groups are compared without correction; treat the top row as a "
             "hypothesis to test out-of-sample.")
    L.append("")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Reproducible ROI ranking of stored signals.")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--out-md", default=DEFAULT_OUT_MD)
    ap.add_argument("--out-json", default=DEFAULT_OUT_JSON)
    args = ap.parse_args(argv)

    payload = build_payload(args.db)
    md = render_markdown(payload)
    js = json.dumps(payload, indent=2, sort_keys=True, default=float)
    for path, text in ((args.out_md, md), (args.out_json, js + "\n")):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(text, encoding="utf-8", newline="\n")
    cov = payload["coverage"]
    print(f"settled={cov['settled']} of {cov['signals_total']} signals -> {args.out_md}, {args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
