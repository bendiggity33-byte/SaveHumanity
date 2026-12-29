"""Category ROI — market-price baselines on every settled Kalshi market with price history.

Why this exists: the model's signals only cover NBA games, so they cannot say how
other categories behaved. This module asks a narrower question that needs no model:
"if you had bought the same simple side at the market price one hour before close,
what would a flat contract have returned after the settled outcome?" It is a
calibration / favourite-longshot baseline, NOT the trading strategy.

Two deterministic steps. Only step 1 needs the database.

  1. export -> data/roi_dataset/category_baseline_snapshot.csv (+ manifest)
               one row per settled market (market_resolutions.result in yes/no)
               with a kalshi_demo price tick at or before close - 1 h.
               The entry tick is the LATEST tick with ts <= close - 3600, so no
               information from after the entry time is used.
  2. rank   -> reports/CATEGORY_ROI_BASELINE.md, data/roi/category_baseline_ranking.{csv,json}
               reads ONLY the snapshot. Same CSV in -> byte-identical output out.

Strategies (each market contributes at most one contract per strategy):
  * FAVORITE  buy the side the market priced above 0.50 at its ask (yes_ask or 1-yes_bid)
  * LONGSHOT  buy the side priced below 0.50
  * YES_ALL   buy YES at yes_ask, always
  * NO_ALL    buy NO at 1 - yes_bid, always

Money rule (identical to roi_rank): 1 contract at the entry price, held to the
settled outcome. Win returns (1 - p); loss returns -p; fee = FEE_RATE * p * (1 - p)
per contract, FEE_RATE ASSUMED 0.07 (labelled in every output).

CLI:
    python -m savehumanity.category_roi export --db data/savehumanity.db
    python -m savehumanity.category_roi rank
    python -m savehumanity.category_roi rank --check
    python -m savehumanity.category_roi all --db data/savehumanity.db
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sqlite3
import statistics
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .settlement_replay__sh5b82e809 import t_two_sided_p

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DATASET_DIR = ROOT / "data" / "roi_dataset"
SNAPSHOT_NAME = "category_baseline_snapshot.csv"
RANK_DIR = ROOT / "data" / "roi"
REPORT = ROOT / "reports" / "CATEGORY_ROI_BASELINE.md"
SPEC_ID = "CATEGORY_ROI_v1"
FEE_RATE = 0.07            # ASSUMED, same convention as roi_rank / settlement_replay
ENTRY_LEAD_S = 3600        # entry tick must be at least 1 hour before close
MIN_N = 10                 # minimum settled markets before a group is ranked
HEADLINE_N = 30            # minimum n for the bottom-line "best" sentence
Z = 1.96
STRATEGIES = ("FAVORITE", "LONGSHOT", "YES_ALL", "NO_ALL")

SNAPSHOT_COLUMNS = [
    "ticker", "category", "close_ts_utc", "entry_ts_utc", "seconds_before_close",
    "yes_bid", "yes_ask", "last_price", "result", "result_yes",
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def _iso_to_epoch(s: str | None) -> float | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _epoch_to_iso(e: float | None) -> str:
    if e is None:
        return ""
    return datetime.fromtimestamp(e, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fmt(v) -> str:
    return "" if v is None else f"{float(v):.4f}"


# --------------------------------------------------------------------------
# step 1: export (read-only on the DB)
# --------------------------------------------------------------------------

def build_snapshot_rows(db_path: str | Path) -> tuple[list[dict], dict]:
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    stats = {"resolutions": 0, "non_binary": 0, "no_price_history": 0,
             "no_tick_before_entry_cutoff": 0, "no_usable_quote": 0, "kept": 0}
    rows: list[dict] = []
    try:
        resolutions = [dict(r) for r in conn.execute(
            "SELECT ticker, category, result, close_time FROM market_resolutions "
            "ORDER BY close_time, ticker")]
        for r in resolutions:
            stats["resolutions"] += 1
            res = (r["result"] or "").strip().lower()
            if res not in ("yes", "no"):
                stats["non_binary"] += 1
                continue
            close = _iso_to_epoch(r["close_time"])
            ticks = list(conn.execute(
                "SELECT ts, yes_bid, yes_ask, last_price FROM price_ticks "
                "WHERE ticker = ? AND source = 'kalshi_demo' AND ts IS NOT NULL "
                "ORDER BY ts", (r["ticker"],)))
            if not ticks:
                stats["no_price_history"] += 1
                continue
            if close is None:
                stats["no_tick_before_entry_cutoff"] += 1
                continue
            cutoff = close - ENTRY_LEAD_S
            pre = [t for t in ticks if t["ts"] <= cutoff]
            if not pre:
                stats["no_tick_before_entry_cutoff"] += 1
                continue
            # latest pre-cutoff tick with a usable two-sided quote
            entry = None
            for t in reversed(pre):
                bid, ask = t["yes_bid"], t["yes_ask"]
                if bid is not None and ask is not None and 0 < bid <= ask < 1:
                    entry = t
                    break
            if entry is None:
                stats["no_usable_quote"] += 1
                continue
            stats["kept"] += 1
            rows.append({
                "ticker": r["ticker"],
                "category": r["category"] or "unknown",
                "close_ts_utc": _epoch_to_iso(close),
                "entry_ts_utc": _epoch_to_iso(entry["ts"]),
                "seconds_before_close": f"{close - entry['ts']:.0f}",
                "yes_bid": _fmt(entry["yes_bid"]),
                "yes_ask": _fmt(entry["yes_ask"]),
                "last_price": _fmt(entry["last_price"]),
                "result": res,
                "result_yes": 1 if res == "yes" else 0,
            })
    finally:
        conn.close()
    return rows, stats


def export_snapshot(db_path: str | Path, out_dir: str | Path = DATASET_DIR) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows, stats = build_snapshot_rows(db_path)
    snap = out_dir / SNAPSHOT_NAME
    with open(snap, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=SNAPSHOT_COLUMNS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    manifest = {
        "spec": SPEC_ID,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db_path": str(db_path),
        "db_sha256": _sha256(Path(db_path)),
        "entry_rule": f"latest kalshi_demo tick with ts <= close - {ENTRY_LEAD_S}s and a two-sided quote",
        "snapshot_file": SNAPSHOT_NAME,
        "snapshot_sha256": _sha256(snap),
        "snapshot_rows": len(rows),
        "export_funnel": stats,
        "fee_rate_assumed": FEE_RATE,
    }
    (out_dir / "category_baseline_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


# --------------------------------------------------------------------------
# step 2: rank (reads the snapshot only)
# --------------------------------------------------------------------------

def load_snapshot(path: Path) -> list[dict]:
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out.append({
                "ticker": r["ticker"], "category": r["category"],
                "yes_bid": float(r["yes_bid"]), "yes_ask": float(r["yes_ask"]),
                "result_yes": int(r["result_yes"]), "close": r["close_ts_utc"],
                "entry": r["entry_ts_utc"],
            })
    out.sort(key=lambda x: (x["close"], x["ticker"]))
    return out


def fee(p: float) -> float:
    return FEE_RATE * p * (1.0 - p)


def position(strategy: str, m: dict) -> tuple[str, float] | None:
    """Return (side, price) for the strategy, or None when it has no bet."""
    mid = (m["yes_bid"] + m["yes_ask"]) / 2.0
    if strategy == "YES_ALL":
        return ("yes", m["yes_ask"])
    if strategy == "NO_ALL":
        return ("no", 1.0 - m["yes_bid"])
    if strategy == "FAVORITE":
        return ("yes", m["yes_ask"]) if mid >= 0.5 else ("no", 1.0 - m["yes_bid"])
    if strategy == "LONGSHOT":
        return ("yes", m["yes_ask"]) if mid < 0.5 else ("no", 1.0 - m["yes_bid"])
    raise ValueError(strategy)


def settle_bet(side: str, price: float, result_yes: int) -> dict:
    won = (side == "yes") == bool(result_yes)
    f = fee(price)
    gross = (1.0 - price) if won else -price
    net = gross - f
    return {"won": won, "price": price, "fee": f, "gross": gross, "net": net,
            "ret": net / price}          # per-dollar return, as in roi_rank


def wilson(k: int, n: int) -> tuple[float | None, float | None]:
    if n == 0:
        return None, None
    p = k / n
    denom = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def summarize(bets: list[dict]) -> dict:
    n = len(bets)
    cost = sum(b["price"] for b in bets)
    net = sum(b["net"] for b in bets)
    wins = sum(1 for b in bets if b["won"])
    rets = [b["ret"] for b in bets]
    p = None
    if n >= 2:
        sd = statistics.stdev(rets)
        if sd > 0:
            t = statistics.mean(rets) / (sd / math.sqrt(n))
            p = t_two_sided_p(t, n - 1)
    lo, hi = wilson(wins, n)
    return {
        "n": n, "wins": wins,
        "win_rate": (wins / n) if n else None,
        "ci_lo": lo, "ci_hi": hi,
        "avg_price": (cost / n) if n else None,
        "cost": cost, "net": net,
        "roi": (net / cost) if cost > 0 else None,
        "p": p,
    }


def verdict(s: dict) -> str:
    """Verdict uses the Bonferroni-adjusted p: a group is only 'significant' if it
    survives correction over the whole family of ranked groups."""
    if s["n"] < MIN_N or s["roi"] is None:
        return "NO EVIDENCE"
    pb = s.get("p_bonf")
    if pb is not None and pb < 0.05:
        return ("RANKED (significant gain, Bonferroni)" if s["roi"] > 0
                else "RANKED (significant loss, Bonferroni)")
    if s["p"] is not None and s["p"] < 0.05:
        return ("RANKED (gain, raw p<0.05 only)" if s["roi"] > 0
                else "RANKED (loss, raw p<0.05 only)")
    return "RANKED (not significant)"


def rank(rows: list[dict]) -> dict:
    groups: list[dict] = []
    categories = sorted({m["category"] for m in rows})
    family_size = 0
    for strat in STRATEGIES:
        scopes = [("ALL", rows)] + [(c, [m for m in rows if m["category"] == c])
                                    for c in categories]
        for scope, ms in scopes:
            bets = []
            for m in ms:
                pos = position(strat, m)
                if pos is None:
                    continue
                bets.append(settle_bet(pos[0], pos[1], m["result_yes"]))
            s = summarize(bets)
            s.update({"strategy": strat, "category": scope})
            groups.append(s)
            if s["n"] >= MIN_N:
                family_size += 1
    family_size = max(family_size, 1)
    for g in groups:
        if g["p"] is not None and g["n"] >= MIN_N:
            g["p_bonf"] = min(1.0, g["p"] * family_size)
        else:
            g["p_bonf"] = None
        g["verdict"] = verdict(g)
    # walk-forward: chronological halves split at the median close time (same idea as roi_rank)
    closes = sorted(m["close"] for m in rows)
    split = closes[len(closes) // 2] if closes else None
    for g in groups:
        scope_ms = [m for m in rows if g["category"] == "ALL" or m["category"] == g["category"]]
        early, late = [], []
        for m in scope_ms:
            pos = position(g["strategy"], m)
            if pos is None:
                continue
            b = settle_bet(pos[0], pos[1], m["result_yes"])
            (early if m["close"] <= split else late).append(b)
        e, l = summarize(early), summarize(late)
        g["early_n"], g["early_roi"] = e["n"], e["roi"]
        g["late_n"], g["late_roi"] = l["n"], l["roi"]
    ranked = [g for g in groups if g["n"] >= MIN_N and g["roi"] is not None]
    rest = [g for g in groups if not (g["n"] >= MIN_N and g["roi"] is not None)]
    ranked.sort(key=lambda g: (-g["roi"], -g["n"], g["strategy"], g["category"]))
    rest.sort(key=lambda g: (-(g["n"] or 0), g["strategy"], g["category"]))
    for i, g in enumerate(ranked):
        g["rank"] = i + 1
    for g in rest:
        g["rank"] = None
    return {"groups": ranked + rest, "family_size": family_size,
            "n_markets": len(rows), "categories": categories}


GROUP_COLUMNS = ["rank", "strategy", "category", "n", "wins", "win_rate", "ci_lo", "ci_hi",
                 "avg_price", "cost", "net", "roi", "p", "p_bonf", "early_n", "early_roi",
                 "late_n", "late_roi", "verdict"]


def _csv_text(result: dict) -> str:
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=GROUP_COLUMNS, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for g in result["groups"]:
        w.writerow({k: ("" if g.get(k) is None else (round(g[k], 6) if isinstance(g.get(k), float) else g.get(k)))
                    for k in GROUP_COLUMNS})
    return buf.getvalue()


def _pct(v) -> str:
    return "—" if v is None else f"{v * 100:+.1f}%"


def _pct0(v) -> str:
    return "—" if v is None else f"{v * 100:.1f}%"


def _p(v) -> str:
    return "—" if v is None else f"{v:.3f}"


def render_report(result: dict, manifest: dict, snap_sha: str) -> str:
    g_all = [g for g in result["groups"] if g["category"] == "ALL"]
    ranked = [g for g in result["groups"] if g["rank"] is not None]
    # headline only uses groups large enough to mean something (n >= HEADLINE_N)
    big = [g for g in ranked if g["n"] >= HEADLINE_N]
    best = big[0] if big else None
    lines = [
        "# Category ROI baseline — market-price strategies by event category",
        "",
        "_Generated by `python -m savehumanity.category_roi rank` from a frozen snapshot. "
        "Do not edit by hand; re-run the commands below._",
        "",
        "## Bottom line",
        "",
    ]
    if best:
        lines.append(
            f"- Highest-ROI group with n ≥ {HEADLINE_N}: **{best['strategy']} · {best['category']}** — "
            f"ROI **{_pct(best['roi'])}** on n={best['n']} (p={_p(best['p'])}, "
            f"Bonferroni p={_p(best['p_bonf'])}). Verdict: {best['verdict']}.")
    else:
        lines.append(f"- No (strategy, category) group reaches n ≥ {HEADLINE_N} yet, so no headline.")
    sig = [g for g in ranked if g["p_bonf"] is not None and g["p_bonf"] < 0.05 and g["roi"] > 0]
    neg = [g for g in ranked if g["p_bonf"] is not None and g["p_bonf"] < 0.05 and g["roi"] <= 0]
    lines.append(f"- Groups ranked (n ≥ {MIN_N}): **{len(ranked)}** of "
                 f"{len(result['groups'])}; Bonferroni family size **{result['family_size']}**; "
                 f"significant gains after Bonferroni: **{len(sig)}**; significant losses: **{len(neg)}**.")
    lines.append("- Every number here is a *baseline*: it asks what a simple price-side "
                 "bet would have returned, not what the trading model would have returned.")
    lines.append("")
    lines.append("## Coverage (what the data can and cannot say)")
    lines.append("")
    f = manifest["export_funnel"]
    lines += [
        "| Settled markets in DB | With price history | Usable entry ≥1 h before close | Kept in snapshot |",
        "|---|---|---|---|",
        f"| {f['resolutions']} | {f['resolutions'] - f['no_price_history'] - f['non_binary']} | "
        f"{f['kept']} | {f['kept']} |",
        "",
        "Categories with **no** price history in the DB cannot be scored yet "
        "(weather, politics, mentions, culture, tech/science, crypto, esports, NHL, perps). "
        "They are listed as gaps in `LIMITATIONS_AND_FLAGGED_REVIEW.md`, not as zero ROI.",
        "",
    ]
    lines += ["## Strategy ranking — all categories combined", "",
              "| Rank | Strategy | n | Win % | 95% CI | Avg entry | ROI | Net $ | early → late ROI | p | p (Bonf.) | Verdict |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g in sorted(g_all, key=lambda x: (x["rank"] is None, x["rank"] or 0, -(x["n"] or 0))):
        lines.append(
            f"| {g['rank'] or '—'} | `{g['strategy']}` | {g['n']} | {_pct0(g['win_rate'])} | "
            f"{_pct0(g['ci_lo'])}–{_pct0(g['ci_hi'])} | {_pct0(g['avg_price'])} | {_pct(g['roi'])} | "
            f"${g['net']:+.2f} | {_pct(g['early_roi'])} → {_pct(g['late_roi'])} | {_p(g['p'])} | "
            f"{_p(g['p_bonf'])} | {g['verdict']} |")
    lines.append("")
    lines += ["## Ranking by ROI — every (strategy × category) group", "",
              f"_Ranked groups (n ≥ {MIN_N}) first, by ROI. Smaller groups are listed for "
              "completeness and carry no ranking._", "",
              "| Rank | Strategy | Category | n | Win % | Avg entry | ROI | Net $ | early → late ROI | p | p (Bonf.) | Verdict |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g in result["groups"]:
        if g["category"] == "ALL":
            continue
        lines.append(
            f"| {g['rank'] or '—'} | `{g['strategy']}` | {g['category']} | {g['n']} | "
            f"{_pct0(g['win_rate'])} | {_pct0(g['avg_price'])} | {_pct(g['roi'])} | "
            f"${g['net']:+.2f} | {_pct(g['early_roi'])} → {_pct(g['late_roi'])} | {_p(g['p'])} | "
            f"{_p(g['p_bonf'])} | {g['verdict']} |")
    lines.append("")
    lines += [
        "## Provenance and rules",
        "",
        f"- Snapshot: `data/roi_dataset/{SNAPSHOT_NAME}` sha256 `{snap_sha}`",
        f"- Exported from DB sha256 `{manifest['db_sha256']}` at `{manifest['generated_at_utc']}`",
        f"- Entry rule: {manifest['entry_rule']}",
        f"- Money rule: 1 contract at entry price; win = 1 − p, loss = −p; fee = "
        f"{FEE_RATE} × p × (1 − p) per contract (**ASSUMED**, not read from the Kalshi fee schedule).",
        "- ROI = net ÷ cost. p = two-sided one-sample t-test on per-dollar returns "
        "(same test as `roi_rank`). Bonferroni over the groups with n ≥ "
        f"{MIN_N}.",
        "- Outcomes come from `market_resolutions` (kalshi_demo, settled yes/no only).",
        "",
        "## Caveats that limit every p-value on this page",
        "",
        "- **Selection.** Only markets the collector happened to record with price history are in "
        "the sample (206 of 4,777 settled). It is not a random draw of Kalshi markets.",
        "- **One quote per market.** Entry uses one bid/ask tick at least one hour before close; "
        "thin books can make the displayed ask unfillable at size. No slippage is modelled.",
        "- **Not independent.** Markets on the same game or slate share an outcome, so the t-test "
        "over-counts evidence. Treat p-values as optimistic.",
        "- **Fee is assumed.** 0.07 × p × (1 − p) is not read from the Kalshi fee schedule.",
        "- **Baseline, not strategy.** These rules are simple price-side bets. They are the "
        "benchmark a validation-gate model has to beat, not a model result.",
        "",
        "## Reproduce",
        "",
        "```bash",
        "python -m savehumanity.category_roi rank --check   # re-derive; fails on drift",
        "python -m savehumanity.category_roi export --db data/savehumanity.db   # optional refresh",
        "```",
        "",
    ]
    return "\n".join(lines)


def run_rank(dataset_dir: Path, rank_dir: Path, report_path: Path, check: bool = False) -> int:
    snap = dataset_dir / SNAPSHOT_NAME
    man_path = dataset_dir / "category_baseline_manifest.json"
    if not snap.exists() or not man_path.exists():
        print(f"missing snapshot in {dataset_dir}; run `export --db ...` first", file=sys.stderr)
        return 2
    manifest = json.loads(man_path.read_text())
    snap_sha = _sha256(snap)
    if snap_sha != manifest["snapshot_sha256"]:
        print(f"snapshot hash mismatch: file {snap_sha} != manifest {manifest['snapshot_sha256']}",
              file=sys.stderr)
        return 3
    rows = load_snapshot(snap)
    result = rank(rows)
    out_dir = Path(tempfile.mkdtemp(prefix="catroi_check_")) if check else rank_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_text = _csv_text(result)
    json_text = json.dumps({"spec": SPEC_ID, "snapshot_sha256": snap_sha, "min_n": MIN_N,
                            "family_size": result["family_size"], "groups": result["groups"]},
                           indent=2, sort_keys=True, default=lambda o: None) + "\n"
    csv_path = out_dir / "category_baseline_ranking.csv"
    json_path = out_dir / "category_baseline_ranking.json"
    csv_path.write_text(csv_text, encoding="utf-8")
    json_path.write_text(json_text, encoding="utf-8")
    if check:
        rec = json.loads((rank_dir / "category_baseline_ranking.json").read_text()) \
            if (rank_dir / "category_baseline_ranking.json").exists() else None
        if rec is None:
            print("no committed ranking to check against", file=sys.stderr)
            return 4
        drift = []
        if rec.get("snapshot_sha256") != snap_sha:
            drift.append("snapshot_sha256")
        if _sha256(csv_path) != _sha256(rank_dir / "category_baseline_ranking.csv"):
            drift.append("ranking_csv")
        if _sha256(json_path) != _sha256(rank_dir / "category_baseline_ranking.json"):
            drift.append("ranking_json")
        if drift:
            print(f"ranking drift vs committed: {drift}", file=sys.stderr)
            return 5
        print("check OK: category baseline ranking matches the committed outputs")
        return 0
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(result, manifest, snap_sha), encoding="utf-8")
    print(f"ranked {len(rows)} settled markets -> {report_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m savehumanity.category_roi",
                                 description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export", help="DB -> settled-market snapshot (read-only on DB)")
    e.add_argument("--db", default=str(DEFAULT_DB))
    e.add_argument("--out-dir", default=str(DATASET_DIR))
    r = sub.add_parser("rank", help="snapshot -> ranking + report")
    r.add_argument("--dataset-dir", default=str(DATASET_DIR))
    r.add_argument("--rank-dir", default=str(RANK_DIR))
    r.add_argument("--out-md", default=str(REPORT))
    r.add_argument("--check", action="store_true")
    a = sub.add_parser("all", help="export then rank")
    a.add_argument("--db", default=str(DEFAULT_DB))
    a.add_argument("--out-dir", default=str(DATASET_DIR))
    a.add_argument("--rank-dir", default=str(RANK_DIR))
    a.add_argument("--out-md", default=str(REPORT))
    args = ap.parse_args(argv)
    if args.cmd == "export":
        m = export_snapshot(args.db, args.out_dir)
        print(json.dumps({k: m[k] for k in ("snapshot_rows", "export_funnel", "snapshot_sha256")},
                         indent=2))
        return 0
    if args.cmd == "rank":
        return run_rank(Path(args.dataset_dir), Path(args.rank_dir), Path(args.out_md), args.check)
    if args.cmd == "all":
        export_snapshot(args.db, args.out_dir)
        return run_rank(Path(args.out_dir), Path(args.rank_dir), Path(args.out_md))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
