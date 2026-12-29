"""Simple, reproducible realized-ROI ranking for SaveHumanity.

This is a presentation layer over the frozen settlement replay.  It intentionally
never ranks model-implied ROI beside realized ROI.  Every number comes from a
resolved historical signal, executable entry price, the frozen one-unit sizing
ladder, and the project's explicitly labelled fee assumption.

Run:
    python -m savehumanity.roi_analysis

Outputs JSON (audit/reuse), CSV (spreadsheet), Markdown (human explanation), and
HTML (zero-build dashboard).  The input databases are opened read-only by the
underlying replay.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import math
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .settlement_replay__sh5b82e809 import run_replay

MIN_VALIDATED_TICKERS = 30
BOOTSTRAP_SAMPLES = 2000
BOOTSTRAP_SEED = 20261229


def _sha(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _roi(bets: Iterable[dict]) -> float | None:
    rows = list(bets)
    cost = sum(float(x["cost_usd"]) for x in rows)
    return 100.0 * sum(float(x["net_pnl_usd"]) for x in rows) / cost if cost else None


def _quantile(xs: list[float], q: float) -> float | None:
    if not xs:
        return None
    xs = sorted(xs)
    pos = (len(xs) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    if lo == hi:
        return xs[lo]
    return xs[lo] * (hi - pos) + xs[hi] * (pos - lo)


def cluster_bootstrap_roi(bets: list[dict], samples: int = BOOTSTRAP_SAMPLES,
                          seed: int = BOOTSTRAP_SEED) -> tuple[float | None, float | None]:
    """95% ROI interval resampling independent market tickers, not repeated rows."""
    groups: dict[str, list[dict]] = defaultdict(list)
    for b in bets:
        groups[str(b["ticker"])].append(b)
    keys = sorted(groups)
    if not keys:
        return None, None
    rng = random.Random(seed)
    values = []
    for _ in range(samples):
        draw = [rng.choice(keys) for _ in keys]
        sample = [b for k in draw for b in groups[k]]
        v = _roi(sample)
        if v is not None:
            values.append(v)
    return _quantile(values, 0.025), _quantile(values, 0.975)


def summarize(name: str, bets: list[dict], *, kind: str, stable: bool | None = None,
              significant: bool | None = None, description: str = "") -> dict:
    cost = sum(float(x["cost_usd"]) for x in bets)
    pnl = sum(float(x["net_pnl_usd"]) for x in bets)
    tickers = len({x["ticker"] for x in bets})
    lo, hi = cluster_bootstrap_roi(bets)
    validated = bool(tickers >= MIN_VALIDATED_TICKERS and stable and significant and lo is not None and lo > 0)
    if validated:
        status = "VALIDATED"
    elif tickers < MIN_VALIDATED_TICKERS:
        status = "TOO_SMALL"
    elif not stable:
        status = "UNSTABLE"
    elif not significant:
        status = "NOT_SIGNIFICANT"
    else:
        status = "EXPLORATORY"
    return {
        "name": name, "kind": kind, "description": description,
        "status": status, "validated": validated,
        "n_signals": len(bets), "n_independent_tickers": tickers,
        "wins": sum(bool(x["win"]) for x in bets),
        "win_rate_pct": round(100 * sum(bool(x["win"]) for x in bets) / len(bets), 2) if bets else None,
        "cost_usd": round(cost, 4), "net_pnl_usd": round(pnl, 4),
        "roi_pct": round(100 * pnl / cost, 2) if cost else None,
        "roi_ci95_cluster_pct": [round(lo, 2), round(hi, 2)] if lo is not None else [None, None],
        "stable_halves": stable, "bonferroni_significant": significant,
    }


def _price_bucket(price: float) -> str:
    floor = min(int(price * 10) * 10, 90)
    return f"price_{floor:02d}_{floor + 10:02d}c"


def _gate_bucket(signal_id: int, gates: dict[int, tuple[int, int]]) -> str:
    passed, total = gates.get(signal_id, (0, 0))
    return f"gates_{passed}_of_{total or 10}"


def _load_signal_metadata(db: Path) -> tuple[dict[int, tuple[int, int]], dict[int, dict]]:
    import sqlite3
    c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    try:
        gates = {int(r[0]): (int(r[1]), int(r[2])) for r in c.execute(
            "SELECT signal_id, SUM(passed), COUNT(*) FROM validation_gates GROUP BY signal_id")}
        meta = {int(r["id"]): dict(r) for r in c.execute(
            "SELECT s.id, s.ev_per_contract, COALESCE(m.category, 'Unknown') category, "
            "COALESCE(m.league, 'Unknown') league FROM signals s "
            "LEFT JOIN markets m ON m.ticker=s.ticker")}
        return gates, meta
    finally:
        c.close()


def collapse_configurations(configs: list[dict]) -> list[dict]:
    """Collapse grid rows producing the same bets; avoids pretending aliases are evidence."""
    groups: dict[tuple[int, ...], list[dict]] = defaultdict(list)
    for c in configs:
        fingerprint = tuple(sorted(int(b["signal_id"]) for b in c.get("bets", [])))
        groups[fingerprint].append(c)
    rows = []
    for fingerprint, aliases in groups.items():
        representative = aliases[0]
        name = representative["config"]
        row = summarize(name, representative["bets"], kind="gate_configuration",
                        stable=bool(representative.get("stable")),
                        significant=bool(representative.get("significant_bonferroni")),
                        description=representative.get("description", ""))
        row["equivalent_config_count"] = len(aliases)
        row["equivalent_configs"] = [a["config"] for a in aliases]
        row["signal_set_sha256"] = hashlib.sha256(
            json.dumps(fingerprint).encode()).hexdigest()
        rows.append(row)
    return rows


def _rank(rows: list[dict]) -> list[dict]:
    status_order = {"VALIDATED": 0, "EXPLORATORY": 1, "NOT_SIGNIFICANT": 2,
                    "UNSTABLE": 3, "TOO_SMALL": 4}
    # Evidence status always dominates observed ROI. Within status, more independent
    # markets dominate, then lower confidence bound, then raw ROI.
    def key(r):
        lo = r["roi_ci95_cluster_pct"][0]
        return (status_order.get(r["status"], 9), -r["n_independent_tickers"],
                -(lo if lo is not None else -math.inf),
                -(r["roi_pct"] if r["roi_pct"] is not None else -math.inf), r["name"])
    out = sorted(rows, key=key)
    for i, row in enumerate(out, 1):
        row["rank"] = i
    return out


def build_analysis(replay: dict, db: Path) -> dict:
    configs = collapse_configurations(replay["configs_ranked"])
    all_bets_by_id: dict[int, dict] = {}
    for c in replay["configs_ranked"]:
        for b in c.get("bets", []):
            all_bets_by_id[int(b["signal_id"])] = b
    bets = sorted(all_bets_by_id.values(), key=lambda b: (b["ts"], b["signal_id"]))
    gate_counts, metadata = _load_signal_metadata(db)

    patterns: list[dict] = []
    dimensions = {
        "entry_price": lambda b: _price_bucket(float(b["price"])),
        "gate_count": lambda b: _gate_bucket(int(b["signal_id"]), gate_counts),
        "confidence": lambda b: f"confidence_{b.get('tier', 'unknown').lower()}",
        "category": lambda b: f"category_{metadata.get(int(b['signal_id']), {}).get('category', 'Unknown')}",
        "league": lambda b: f"league_{metadata.get(int(b['signal_id']), {}).get('league', 'Unknown')}",
        "strategy": lambda b: str(b.get("strategy_id") or "unknown"),
    }
    for dimension, fn in dimensions.items():
        groups: dict[str, list[dict]] = defaultdict(list)
        for b in bets:
            groups[fn(b)].append(b)
        for name, members in sorted(groups.items()):
            patterns.append(summarize(name, members, kind=f"signal_pattern:{dimension}",
                                      description=f"Realized hold-to-settlement results grouped by {dimension}."))

    individual = []
    # One row per ticker+side: earliest signal only, preventing repeated-cycle duplication.
    seen = set()
    for b in bets:
        k = (b["ticker"], b["side"])
        if k in seen:
            continue
        seen.add(k)
        roi = _roi([b])
        individual.append({
            "signal_id": b["signal_id"], "ticker": b["ticker"], "side": b["side"],
            "strategy_id": b["strategy_id"], "won": bool(b["win"]),
            "entry_price": b["price"], "contracts": b["contracts"], "units": b["units"],
            "cost_usd": b["cost_usd"], "net_pnl_usd": b["net_pnl_usd"],
            "roi_pct": round(roi, 2) if roi is not None else None,
            "gate_count": _gate_bucket(int(b["signal_id"]), gate_counts),
            "warning": "single outcome; descriptive only, never evidence of a repeatable edge",
        })
    individual.sort(key=lambda x: (-(x["roi_pct"] or -math.inf), x["ticker"], x["side"]))
    for i, row in enumerate(individual, 1):
        row["rank"] = i

    stored = summarize("stored_BET_decisions", replay["stored_bet"].get("bets", []),
                       kind="emitted_strategy", stable=replay["stored_bet"].get("stable"),
                       significant=False,
                       description="Signals the frozen production rules actually emitted as BET.")
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "definition": "ROI = 100 * (settlement payout - executable entry cost - assumed fee) / executable entry cost",
        "fee_assumption": f"{replay['fee_rate_assumed']} * price * (1-price) per contract",
        "evidence_policy": {
            "minimum_independent_tickers": MIN_VALIDATED_TICKERS,
            "validated_requires": "n>=30 independent tickers, positive chronological halves, Bonferroni significance, and positive cluster-bootstrap 95% lower bound",
            "ranking_rule": "evidence status, independent ticker count, cluster-bootstrap lower bound, then raw ROI",
            "deduplication": "individual signals use earliest row per ticker+side; confidence intervals resample ticker clusters",
        },
        "inputs": {"db": str(db), "db_sha256": _sha(db),
                   "replay_spec_id": replay["spec_id"], "replay_spec_sha256": replay["spec_sha256"],
                   "settlement_sources": replay["sources_used"]},
        "coverage": {**replay["counts"], "distinct_settled_tickers": replay["distinct_settled_tickers"],
                     "distinct_settled_games": replay["distinct_settled_games"]},
        "headline": stored,
        "configuration_ranking": _rank(configs),
        "signal_pattern_ranking": _rank(patterns),
        "individual_signal_ranking": individual,
        "conclusion": ("No signal is validated yet; rankings are exploratory." if not any(
            x["validated"] for x in configs + patterns) else "At least one signal passed every validation requirement."),
        "deviations": replay.get("deviations", []),
    }


def _pct(v) -> str:
    return "—" if v is None else f"{v:+.2f}%"


def render_markdown(p: dict) -> str:
    h = p["headline"]
    lines = ["# ROI SIGNAL LEADERBOARD — simple realized results", "",
             f"_Generated {p['generated_at']} · DB `{p['inputs']['db_sha256'][:16]}…` · frozen spec `{p['inputs']['replay_spec_id']}`._",
             "", f"> **Bottom line: {p['conclusion']}**", "",
             "## The 30-second explanation", "",
             "1. Buy a binary contract at its executable entry price.",
             "2. Resolve it against Kalshi's verified YES/NO settlement (official finals are fallback evidence).",
             "3. Subtract the explicitly assumed fee.",
             "4. **ROI = net profit / entry cost.** Open trades and model predictions do not count.",
             "5. Rank evidence quality before ROI, so a lucky one-market result cannot win the leaderboard.", "",
             "## What the current production signal did", "",
             "| Status | Signals | Independent markets | Wins | Cost | Net P&L | ROI | Cluster 95% interval |",
             "|---|---:|---:|---:|---:|---:|---:|---:|",
             f"| {h['status']} | {h['n_signals']} | {h['n_independent_tickers']} | {h['wins']} | ${h['cost_usd']:.2f} | ${h['net_pnl_usd']:+.2f} | {_pct(h['roi_pct'])} | {_pct(h['roi_ci95_cluster_pct'][0])} to {_pct(h['roi_ci95_cluster_pct'][1])} |",
             "", "The interval resamples whole market tickers, not repeated pipeline rows. `TOO_SMALL` means fewer than 30 independent settled markets.", "",
             "## Best gate configurations (equivalent signal sets collapsed)", "",
             "| Rank | Status | Configuration | Markets | Net P&L | ROI | ROI 95% CI | Stable halves | Significant | Aliases |",
             "|---:|---|---|---:|---:|---:|---:|:---:|:---:|---:|"]
    for r in p["configuration_ranking"][:20]:
        lines.append(f"| {r['rank']} | {r['status']} | `{r['name']}` | {r['n_independent_tickers']} | ${r['net_pnl_usd']:+.2f} | {_pct(r['roi_pct'])} | {_pct(r['roi_ci95_cluster_pct'][0])} to {_pct(r['roi_ci95_cluster_pct'][1])} | {'yes' if r['stable_halves'] else 'no'} | {'yes' if r['bonferroni_significant'] else 'no'} | {r['equivalent_config_count']} |")
    lines += ["", "## Best signal patterns", "",
              "Patterns are descriptive slices, not newly frozen strategies. They become candidates for a future preregistration only after enough independent outcomes.", "",
              "| Rank | Status | Pattern | Dimension | Markets | Wins | Net P&L | ROI | ROI 95% CI |",
              "|---:|---|---|---|---:|---:|---:|---:|---:|"]
    for r in p["signal_pattern_ranking"]:
        lines.append(f"| {r['rank']} | {r['status']} | `{r['name']}` | {r['kind'].split(':')[-1]} | {r['n_independent_tickers']} | {r['wins']} | ${r['net_pnl_usd']:+.2f} | {_pct(r['roi_pct'])} | {_pct(r['roi_ci95_cluster_pct'][0])} to {_pct(r['roi_ci95_cluster_pct'][1])} |")
    lines += ["", "## Individual settled signals (descriptive only)", "",
              "| Rank | Ticker | Side | Result | Entry | Gates | Net P&L | ROI |",
              "|---:|---|:---:|:---:|---:|---|---:|---:|"]
    for r in p["individual_signal_ranking"]:
        lines.append(f"| {r['rank']} | `{r['ticker']}` | {r['side'].upper()} | {'WIN' if r['won'] else 'LOSS'} | ${r['entry_price']:.2f} | {r['gate_count'].replace('_', ' ')} | ${r['net_pnl_usd']:+.2f} | {_pct(r['roi_pct'])} |")
    lines += ["", "## SUGGESTIONS & IMPROVEMENTS", "",
              "| Priority | Evidence | Improvement | Promotion test |",
              "|---|---|---|---|",
              "| P0 | Only 10 independent emitted markets; interval spans large losses and gains. | Keep collecting verified settlements; do not change production thresholds from this sample. | Re-run after ≥30 independent tickers and require every validation condition. |",
              "| P0 | 144 grid rows collapse to only 5 distinct signal sets. | Continue collapsing equivalent configurations before ranking to avoid fake multiplicity. | Unit test fingerprints and report alias counts on every run. |",
              "| P1 | All currently settled tradable signals are NBA. | Accumulate independently preregistered weather, culture, elections/politics, mentions, and other category outcomes before cross-category comparison. | Report category only after executable entry plus verified settlement exists; never fill missing categories with synthetic ROI. |",
              "| P1 | Fee is a frozen project assumption, not verified fill-level fee data. | Reconcile actual demo fills/fees when the API supplies them and show assumed versus observed ROI side by side. | Preserve this fee series as a frozen baseline; preregister the observed-fee amendment. |",
              "| P2 | Price buckets are post-hoc descriptive slices. | Freeze any promising pattern before gathering its next outcomes. | Evaluate only future/OOS tickers; no retrospective promotion. |",
              "", "## Reproduce exactly", "", "```bash", "python -m savehumanity.roi_analysis", "```", "",
              "Outputs: `reports/ROI_SIGNAL_LEADERBOARD.md`, `data/roi_signal_leaderboard.json`, `data/roi_signal_leaderboard.csv`, and `docs/roi.html`.", "",
              "### Audit rules", "", f"- Formula: `{p['definition']}`", f"- Fee: `{p['fee_assumption']}`",
              f"- Validation: {p['evidence_policy']['validated_requires']}.",
              f"- Deduplication: {p['evidence_policy']['deduplication']}.",
              "- Model-implied ROI is excluded. No real-money orders are made. The command is read-only except for report outputs.", ""]
    if p["deviations"]:
        lines += ["## Recorded deviations", ""] + [f"- {x}" for x in p["deviations"]] + [""]
    return "\n".join(lines)


def render_csv(p: dict) -> str:
    out = io.StringIO(newline="")
    fields = ["rank", "status", "name", "kind", "n_signals", "n_independent_tickers",
              "wins", "win_rate_pct", "cost_usd", "net_pnl_usd", "roi_pct",
              "roi_ci95_cluster_low_pct", "roi_ci95_cluster_high_pct", "stable_halves",
              "bonferroni_significant", "validated"]
    w = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in p["configuration_ranking"] + p["signal_pattern_ranking"]:
        row = {k: r.get(k) for k in fields}
        row["roi_ci95_cluster_low_pct"], row["roi_ci95_cluster_high_pct"] = r["roi_ci95_cluster_pct"]
        w.writerow(row)
    return out.getvalue()


def render_html(p: dict) -> str:
    md = render_markdown(p)
    # Deliberately dependency-free: semantic text with key tables rendered from payload.
    cards = []
    for r in p["configuration_ranking"][:10]:
        cards.append(f"<tr><td>{r['rank']}</td><td><code>{html.escape(r['name'])}</code></td><td><span class='tag'>{r['status']}</span></td><td>{r['n_independent_tickers']}</td><td>{_pct(r['roi_pct'])}</td><td>{_pct(r['roi_ci95_cluster_pct'][0])} – {_pct(r['roi_ci95_cluster_pct'][1])}</td></tr>")
    h = p["headline"]
    return f"""<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>ROI Signal Leaderboard</title><style>
:root{{--ink:#10212b;--muted:#5e6c73;--paper:#f5f3ed;--card:#fff;--accent:#087f5b;--warn:#b45309}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:40px 22px}}h1{{font-size:clamp(2rem,5vw,4rem);line-height:1;margin:.2em 0}}.eyebrow{{text-transform:uppercase;letter-spacing:.14em;color:var(--accent);font-weight:800}}.callout{{background:#fff7ed;border-left:5px solid var(--warn);padding:18px;margin:24px 0}}.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}.metric,section{{background:var(--card);padding:20px;border-radius:12px;box-shadow:0 2px 12px #10212b12}}.metric b{{display:block;font-size:1.6rem}}section{{margin-top:20px;overflow:auto}}table{{border-collapse:collapse;width:100%;min-width:680px}}th,td{{text-align:left;padding:11px;border-bottom:1px solid #dce2df}}th{{color:var(--muted)}}.tag{{font-size:.75rem;font-weight:800;background:#fff0db;color:#8a4b00;padding:4px 7px;border-radius:99px}}code{{font-size:.82em}}footer{{color:var(--muted);margin:24px 0}}a{{color:var(--accent)}}</style></head><body><main><div class='eyebrow'>Kalshi demo · realized outcomes only</div><h1>ROI Signal Leaderboard</h1><p>Simple, auditable rankings that put evidence quality before headline ROI.</p><div class='callout'><b>{html.escape(p['conclusion'])}</b><br>Observed ROI can be positive while the result remains too small and statistically inconclusive.</div><div class='metrics'><div class='metric'><small>Production ROI</small><b>{_pct(h['roi_pct'])}</b></div><div class='metric'><small>Net P&amp;L</small><b>${h['net_pnl_usd']:+.2f}</b></div><div class='metric'><small>Independent markets</small><b>{h['n_independent_tickers']}</b></div><div class='metric'><small>Evidence status</small><b>{h['status']}</b></div></div><section><h2>Best gate configurations</h2><table><thead><tr><th>#</th><th>Configuration</th><th>Status</th><th>Markets</th><th>ROI</th><th>Cluster 95% interval</th></tr></thead><tbody>{''.join(cards)}</tbody></table></section><section><h2>How it works</h2><ol><li>Use executable entry cost, never a convenient midpoint.</li><li>Use verified settled outcomes; exclude open positions.</li><li>Subtract the labelled fee assumption.</li><li>Resample independent market tickers for uncertainty.</li><li>Require 30 markets, stable halves, corrected significance, and a positive lower bound before VALIDATED.</li></ol><p><a href='../reports/ROI_SIGNAL_LEADERBOARD.md'>Full tables and reproduction instructions</a></p></section><footer>Generated {html.escape(p['generated_at'])} · DB hash {p['inputs']['db_sha256'][:16]}… · DEMO only</footer></main></body></html>"""


def run(db: Path, finals_db: Path, report: Path, json_out: Path, csv_out: Path,
        html_out: Path, spec: Path = Path("strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json")) -> dict:
    # Pin v2 explicitly. The lower-level replay preserves v1 as its historical
    # default, but v2 is the frozen amendment that adds official-finals fallback.
    replay = run_replay(db, spec_path=spec, allow_different_db=True,
                        finals_db_path=finals_db)
    payload = build_analysis(replay, db)
    for path in (report, json_out, csv_out, html_out):
        path.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(render_markdown(payload), encoding="utf-8")
    json_out.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    csv_out.write_text(render_csv(payload), encoding="utf-8", newline="")
    html_out.write_text(render_html(payload), encoding="utf-8")
    return {"report": str(report), "json": str(json_out), "csv": str(csv_out),
            "html": str(html_out), "headline": payload["headline"],
            "conclusion": payload["conclusion"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Reproduce and rank realized ROI signals (DEMO only).")
    ap.add_argument("--db", type=Path, default=Path("data/savehumanity.db"))
    ap.add_argument("--finals-db", type=Path, default=Path("data/savehumanity.sqlite3"))
    ap.add_argument("--spec", type=Path, default=Path("strategies_prereg/SH-5B82E809-SETTLEMENT-REPLAY-v2.json"))
    ap.add_argument("--report", type=Path, default=Path("reports/ROI_SIGNAL_LEADERBOARD.md"))
    ap.add_argument("--json", type=Path, default=Path("data/roi_signal_leaderboard.json"))
    ap.add_argument("--csv", type=Path, default=Path("data/roi_signal_leaderboard.csv"))
    ap.add_argument("--html", type=Path, default=Path("docs/roi.html"))
    args = ap.parse_args(argv)
    print(json.dumps(run(args.db, args.finals_db, args.report, args.json, args.csv, args.html,
                         args.spec), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
