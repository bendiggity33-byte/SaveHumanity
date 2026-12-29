"""ROI ranking: one reproducible path from the demo DB to "best signals by ROI".

Two deterministic steps. Only step 1 needs the database.

  1. export  -> data/roi_dataset/signals_snapshot.csv  (+ manifest.json)
                Every stored signal, its validation-gate count, its settlement
                status (S1 Kalshi resolution > S3 main-DB final > S2 ESPN final,
                via the frozen settlement_replay rules) and its win/loss.
  2. rank    -> reports/ROI_RANKING.md, data/roi_dataset/ranking.csv,
                data/roi_dataset/ranking.json, data/roi_dataset/ranking_manifest.json
                Reads ONLY the snapshot CSV. Same CSV in -> byte-identical out.

Method (one line each, details in the report):
  * Counterfactual flat stake: every settled, non-seed signal is treated as one
    contract bought on its stored side at its stored price. Fee = Config.fee_rate
    * p * (1 - p) per contract (ASSUMED, labelled in outputs).
  * ROI of a group = sum(net PnL) / sum(cost). Net return per signal r = net / price.
  * Significance: one-sample t-test on r; Bonferroni over the family of groups
    with n >= MIN_N; Wilson 95% CI on win rate.
  * Walk-forward check: groups are ranked on the chronologically EARLIER half of
    settled signals, and the top group is then reported on the LATER half.

CLI:
    python -m savehumanity.roi_rank export --db data/savehumanity.db
    python -m savehumanity.roi_rank rank            # uses data/roi_dataset snapshot
    python -m savehumanity.roi_rank rank --check    # fail if outputs drift from manifest
    python -m savehumanity.roi_rank all --db data/savehumanity.db
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sqlite3
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from .config import Config
from .gate_tournament import load_signals
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    max_drawdown,
    resolve_signal,
    t_two_sided_p,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = ROOT / "data" / "roi_dataset"
DEFAULT_FINALS_DB = ROOT / "data" / "savehumanity.sqlite3"
DEFAULT_REPORT = ROOT / "reports" / "ROI_RANKING.md"
SNAPSHOT_NAME = "signals_snapshot.csv"
SPEC_ID = "ROI_RANK_v1"
MIN_N = 10          # minimum settled signals before a group is ranked
ALPHA = 0.05

SNAPSHOT_COLUMNS = [
    "signal_id", "ts_epoch", "ts_utc", "game_id", "ticker", "strategy_id",
    "decision", "side", "league", "category", "market_kind",
    "model_prob", "market_prob", "price_usd", "ev_per_contract", "disagreement",
    "gates_passed", "gates_total", "settle_status", "settle_source", "win",
    "settlement_ts_utc",
]


# --------------------------------------------------------------------------
# small pure helpers
# --------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _iso(epoch) -> str:
    if epoch is None or epoch == "":
        return ""
    return datetime.fromtimestamp(float(epoch), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _f(v) -> float | None:
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float | None, float | None]:
    if n <= 0:
        return None, None
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def price_band(p: float) -> str:
    if p < 0.25:
        return "a) <0.25"
    if p < 0.40:
        return "b) 0.25-0.40"
    if p < 0.60:
        return "c) 0.40-0.60"
    if p < 0.75:
        return "d) 0.60-0.75"
    return "e) >=0.75"


def edge_band(e: float | None) -> str:
    if e is None:
        return "unknown"
    if e < 0:
        return "a) <0"
    if e < 0.05:
        return "b) 0-0.05"
    if e < 0.10:
        return "c) 0.05-0.10"
    return "d) >=0.10"


def ev_band(ev: float | None) -> str:
    if ev is None:
        return "unknown"
    if ev < 0:
        return "a) <0"
    if ev < 0.03:
        return "b) 0-0.03"
    if ev < 0.05:
        return "c) 0.03-0.05"
    return "d) >=0.05"


def disagreement_band(d: float | None) -> str:
    if d is None:
        return "unknown"
    if d <= 0.03:
        return "a) <=0.03 (High)"
    if d <= 0.08:
        return "b) <=0.08 (Medium)"
    if d <= 0.15:
        return "c) <=0.15"
    return "d) >0.15"


# --------------------------------------------------------------------------
# step 1: export the settled-signal snapshot from the DB (read-only)
# --------------------------------------------------------------------------

def build_snapshot_rows(db_path: str | Path, finals_db_path: str | Path | None = None) -> list[dict]:
    db_path = Path(db_path)
    finals = Path(finals_db_path) if finals_db_path else DEFAULT_FINALS_DB
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        signals = load_signals(conn)
        ctx = build_settlement_index(conn, finals, want_finals=True)
        markets = {r["ticker"]: dict(r) for r in conn.execute(
            "SELECT ticker, league, category, market_kind FROM markets")}
    finally:
        conn.close()

    rows = []
    for s in signals:
        status, detail = resolve_signal(s, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        price = _f(s.get("price_usd"))
        if status == "settled" and not (price is not None and 0.0 < price < 1.0):
            status, detail = "bad_price", {}
        m = markets.get(s.get("ticker"), {})
        gates = s.get("gates") or {}
        gp = sum(1 for v in gates.values() if v)
        gt = len(gates)
        win = ""
        if status == "settled":
            win = 1 if detail.get("win") else 0
        settle_ts = detail.get("evidence_ts") if status == "settled" else None
        rows.append({
            "signal_id": s["id"],
            "ts_epoch": f"{float(s['ts']):.3f}" if s.get("ts") is not None else "",
            "ts_utc": _iso(s.get("ts")),
            "game_id": s.get("game_id") or "",
            "ticker": s.get("ticker") or "",
            "strategy_id": s.get("strategy_id") or "",
            "decision": s.get("decision") or "",
            "side": (s.get("side") or "yes").lower(),
            "league": m.get("league") or "",
            "category": m.get("category") or "",
            "market_kind": m.get("market_kind") or "",
            "model_prob": _fmt(s.get("model_prob")),
            "market_prob": _fmt(s.get("market_prob")),
            "price_usd": _fmt(price),
            "ev_per_contract": _fmt(s.get("ev_per_contract")),
            "disagreement": _fmt(s.get("disagreement")),
            "gates_passed": gp,
            "gates_total": gt,
            "settle_status": status,
            "settle_source": detail.get("source", "") if status == "settled" else "",
            "win": win,
            "settlement_ts_utc": _iso(settle_ts),
        })
    return rows


def _fmt(v) -> str:
    f = _f(v)
    return "" if f is None else f"{f:.6f}"


def export_snapshot(db_path: str | Path, out_dir: str | Path = DEFAULT_DATASET_DIR,
                    finals_db_path: str | Path | None = None) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = build_snapshot_rows(db_path, finals_db_path)
    snap = out_dir / SNAPSHOT_NAME
    with open(snap, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=SNAPSHOT_COLUMNS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["settle_status"]] = counts.get(r["settle_status"], 0) + 1
    finals = Path(finals_db_path) if finals_db_path else DEFAULT_FINALS_DB
    manifest = {
        "spec": SPEC_ID,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_head": _git_head(),
        "db_path": str(db_path),
        "db_sha256": _sha256_file(Path(db_path)),
        "finals_db_sha256": _sha256_file(finals) if finals.exists() else None,
        "snapshot_file": SNAPSHOT_NAME,
        "snapshot_sha256": _sha256_file(snap),
        "snapshot_rows": len(rows),
        "settle_status_counts": dict(sorted(counts.items())),
        "fee_rate_assumed": Config().fee_rate,
        "settlement_rules": "settlement_replay spec v2 (S1 resolutions > S3 main-DB final > S2 ESPN finals; seed excluded)",
    }
    (out_dir / "snapshot_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def _git_head() -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                             text=True, timeout=10)
        return out.stdout.strip() or None
    except Exception:
        return None


# --------------------------------------------------------------------------
# step 2: rank from the snapshot only
# --------------------------------------------------------------------------

def load_snapshot(path: str | Path) -> list[dict]:
    """Settled, non-seed rows with derived PnL fields. Pure function of the CSV."""
    fee_rate = Config().fee_rate
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["settle_status"] != "settled" or r["win"] in ("", None):
                continue
            price = _f(r["price_usd"])
            if price is None or not 0.0 < price < 1.0:
                continue
            win = int(r["win"])
            model_p = _f(r["model_prob"])
            market_p = _f(r["market_prob"])
            ev = _f(r["ev_per_contract"])
            dis = _f(r["disagreement"])
            fee = fee_per_contract(price, fee_rate)
            net = win - price - fee
            row = {
                "signal_id": int(r["signal_id"]),
                "ts": _f(r["ts_epoch"]) or 0.0,
                "ticker": r["ticker"],
                "strategy_id": r["strategy_id"],
                "decision": r["decision"] or "UNKNOWN",
                "side": r["side"],
                "league": r["league"] or r["category"] or "unknown",
                "market_kind": r["market_kind"] or "unknown",
                "price": price,
                "win": win,
                "net": net,
                "cost": price,
                "ret": net / price,
                "fee": fee,
                "model_net": (model_p - price - fee) if model_p is not None else None,
                "model_p": model_p,
                "market_p": market_p,
                "ev": ev,
                "dis": dis,
                "gates_passed": int(r["gates_passed"] or 0),
                "gates_total": int(r["gates_total"] or 0),
            }
            out.append(row)
    out.sort(key=lambda x: (x["ts"], x["signal_id"]))
    return out


def summarize(rows: list[dict], family_size: int = 1, halves_split: float | None = None) -> dict:
    n = len(rows)
    wins = sum(r["win"] for r in rows)
    cost = sum(r["cost"] for r in rows)
    net = sum(r["net"] for r in rows)
    rets = [r["ret"] for r in rows]
    t_stat = p_val = None
    if n >= 2:
        sd = statistics.stdev(rets)
        mean = statistics.fmean(rets)
        if sd > 0:
            t_stat = mean / (sd / math.sqrt(n))
            p_val = t_two_sided_p(t_stat, n - 1)
        else:
            t_stat, p_val = (math.inf if mean > 0 else 0.0), (0.0 if mean > 0 else 1.0)
    lo, hi = wilson_ci(wins, n)
    # ticker-dedup sensitivity: first settled signal per ticker only
    seen, dedup = set(), []
    for r in rows:
        if r["ticker"] not in seen:
            seen.add(r["ticker"])
            dedup.append(r)
    dn = sum(r["net"] for r in dedup)
    dc = sum(r["cost"] for r in dedup)
    model_rows = [r for r in rows if r["model_net"] is not None]
    model_roi = (sum(r["model_net"] for r in model_rows) / sum(r["cost"] for r in model_rows)
                 if model_rows and sum(r["cost"] for r in model_rows) > 0 else None)
    brier_m = (statistics.fmean((r["model_p"] - r["win"]) ** 2 for r in model_rows)
               if model_rows else None)
    mk = [r for r in rows if r["market_p"] is not None]
    brier_k = statistics.fmean((r["market_p"] - r["win"]) ** 2 for r in mk) if mk else None
    h = {}
    if halves_split is not None:
        early = [r for r in rows if r["ts"] <= halves_split]
        late = [r for r in rows if r["ts"] > halves_split]
        h = {"early_roi": _roi(early), "late_roi": _roi(late),
             "early_n": len(early), "late_n": len(late)}
    return {
        "n": n, "wins": wins,
        "win_rate": wins / n if n else None,
        "wilson_lo": lo, "wilson_hi": hi,
        "cost": cost, "net": net,
        "roi": net / cost if cost > 0 else None,
        "model_implied_roi": model_roi,
        "roi_minus_model_gap": (net / cost - model_roi)
        if (cost > 0 and model_roi is not None) else None,
        "mean_ret": statistics.fmean(rets) if rets else None,
        "t": t_stat, "p": p_val,
        "p_bonf": min(1.0, p_val * family_size) if p_val is not None else None,
        "dedup_n": len(dedup),
        "dedup_roi": dn / dc if dc > 0 else None,
        "max_dd": max_drawdown([r["net"] for r in rows]),
        "brier_model": brier_m, "brier_market": brier_k,
        "early": h.get("early_roi"), "late": h.get("late_roi"),
        "early_roi": h.get("early_roi"), "late_roi": h.get("late_roi"),
        "early_n": h.get("early_n"), "late_n": h.get("late_n"),
    }


def welch_t(a: list[float], b: list[float]) -> tuple[float | None, float | None]:
    if len(a) < 2 or len(b) < 2:
        return None, None
    va, vb = statistics.variance(a), statistics.variance(b)
    se2 = va / len(a) + vb / len(b)
    if se2 <= 0:
        return None, None
    t = (statistics.fmean(a) - statistics.fmean(b)) / math.sqrt(se2)
    df = se2 ** 2 / ((va / len(a)) ** 2 / (len(a) - 1) + (vb / len(b)) ** 2 / (len(b) - 1))
    return t, t_two_sided_p(t, max(1, int(round(df))))


def _welch_by_decision(rows: list[dict]):
    bet = [r for r in rows if r["decision"] == "BET"]
    rej = [r for r in rows if r["decision"] != "BET"]
    if len(bet) < 2 or len(rej) < 2:
        return None, None
    t, p = welch_t([r["ret"] for r in bet], [r["ret"] for r in rej])
    b = {"n": len(bet), "roi": _roi(bet), "welch_t": t, "welch_p": p}
    j = {"n": len(rej), "roi": _roi(rej)}
    return b, j


def _roi(rows):
    c = sum(r["cost"] for r in rows)
    return sum(r["net"] for r in rows) / c if c > 0 else None


def _dimension_keys(r: dict) -> list[tuple[str, str]]:
    league = r["league"]
    gp = f"{r['gates_passed']}/{r['gates_total']}"
    return [
        ("strategy", r["strategy_id"] or "unknown"),
        ("decision", r["decision"]),
        ("side", r["side"]),
        ("league", league),
        ("market_kind", r["market_kind"]),
        ("gates_passed", gp),
        ("price_band", price_band(r["price"])),
        ("edge_vs_market", edge_band(None if r["model_p"] is None or r["market_p"] is None
                                     else r["model_p"] - r["market_p"])),
        ("ev_per_contract", ev_band(r["ev"])),
        ("disagreement", disagreement_band(r["dis"])),
        ("strategy_x_league", f"{r['strategy_id'] or 'unknown'} | {league}"),
    ]


def _rule_families(rows: list[dict]) -> list[tuple[str, str, list[dict]]]:
    """Threshold rules. Nested by construction, so they are NOT independent tests."""
    out = []
    for k in range(1, 11):
        out.append(("gate_count_rule", f"gates_passed>={k}",
                    [r for r in rows if r["gates_passed"] >= k]))
    for t in (0.0, 0.03, 0.05, 0.10):
        out.append(("ev_rule", f"ev_per_contract>={t:.2f}",
                    [r for r in rows if r["ev"] is not None and r["ev"] >= t]))
    for e in (0.0, 0.05, 0.10):
        out.append(("edge_rule", f"model_minus_market>={e:.2f}",
                    [r for r in rows if r["model_p"] is not None and r["market_p"] is not None
                     and r["model_p"] - r["market_p"] >= e]))
    for k in (6, 8, 9):
        for t in (0.0, 0.03, 0.05):
            out.append(("combo_rule", f"gates_passed>={k} & ev>={t:.2f}",
                        [r for r in rows if r["gates_passed"] >= k and r["ev"] is not None
                         and r["ev"] >= t]))
    return out


def build_groups(rows: list[dict]) -> list[tuple[str, str, list[dict]]]:
    buckets: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        for dim, key in _dimension_keys(r):
            buckets.setdefault((dim, key), []).append(r)
    groups = [(dim, key, rs) for (dim, key), rs in sorted(buckets.items())]
    groups += _rule_families(rows)
    return groups


def dedupe_groups(groups):
    """Identical signal sets are ONE statistical test. Every label is kept in the
    table; later duplicates point at their first (primary) label via dup_of."""
    primary: dict[tuple, str] = {}
    out = []
    for dim, key, rs in groups:
        sig = tuple(sorted(r["signal_id"] for r in rs))
        label = f"{dim}: {key}"
        dup_of = primary.get(sig)
        if dup_of is None:
            primary[sig] = label
        out.append([dim, key, rs, dup_of])
    return out


_SORT_PREFIX = re.compile(r"^[a-e]\) ")


def _display(key: str) -> str:
    """Band labels carry an internal sort prefix ('d) >=0.05'); show the bare band."""
    return _SORT_PREFIX.sub("", key, count=1)


def rank_groups(rows: list[dict]) -> dict:
    groups = dedupe_groups(build_groups(rows))
    family = sum(1 for g in groups if len(g[2]) >= MIN_N and g[3] is None)
    family = max(family, 1)
    ts_sorted = [r["ts"] for r in rows]
    split = statistics.median(ts_sorted) if ts_sorted else None
    table = []
    for dim, key, rs, dup_of in groups:
        s = summarize(rs, family_size=family, halves_split=split)
        ranked = len(rs) >= MIN_N and dup_of is None
        s.update({"dimension": dim, "group": _display(key), "ranked": ranked,
                  "aliases": f"duplicate of [{dup_of}]" if dup_of else ""})
        s["flags"] = _flags(s)
        table.append(s)
    # ranking: ranked groups by ROI desc, then n desc, then name for stable order
    table.sort(key=lambda g: (not g["ranked"], -(g["roi"] if g["roi"] is not None else -9e9),
                              -g["n"], g["dimension"], g["group"]))
    for i, g in enumerate(x for x in table if x["ranked"]):
        g["rank"] = i + 1
    for g in table:
        g.setdefault("rank", None)
    # walk-forward: pick best ranked group on EARLY half, report its LATE-half ROI
    wf = None
    if split is not None:
        early_rows = [r for r in rows if r["ts"] <= split]
        cands = []
        for dim, key, rs, dup_of in groups:
            if dup_of is not None:
                continue
            er = [r for r in rs if r["ts"] <= split]
            if len(er) >= max(MIN_N // 2, 3):
                cands.append((_roi(er), len(er), dim, key, rs))
        if cands:
            cands.sort(key=lambda c: (-(c[0] if c[0] is not None else -9e9), -c[1], c[2], c[3]))
            best = cands[0]
            late = [r for r in best[4] if r["ts"] > split]
            wf = {"selected_dimension": best[2], "selected_group": _display(best[3]),
                  "early_roi": best[0], "early_n": best[1],
                  "late_roi": _roi(late), "late_n": len(late),
                  "early_rows_total": len(early_rows),
                  "verdict": ("inconclusive (late half n<5)" if len(late) < 5 else
                              ("held out: late ROI > 0" if (_roi(late) or 0) > 0
                               else "failed out of sample: late ROI <= 0"))}
    return {"table": table, "family_size": family, "split_ts": split,
            "walk_forward": wf, "n_rows": len(rows)}


def _flags(s: dict) -> str:
    f = []
    if s["aliases"].startswith("duplicate"):
        return "duplicate"
    if not s["ranked"] and s["n"] >= MIN_N:
        return "duplicate"
    if not s["ranked"]:
        f.append("insufficient_n")
    if s["ranked"] and s["p_bonf"] is not None and s["p_bonf"] < ALPHA:
        f.append("bonferroni_sig")
    if s["ranked"] and s["roi"] is not None and s["roi"] > 0 and s["early"] is not None \
            and s["late"] is not None and s["early"] > 0 and s["late"] > 0:
        f.append("both_halves_positive")
    if s["ranked"] and s["roi"] is not None and s["roi"] > 0 and s["dedup_roi"] is not None \
            and s["dedup_roi"] <= 0:
        f.append("dedup_flips_negative")
    if s["ranked"] and s["roi"] is not None and s["roi"] > 0 and s["n"] < 2 * MIN_N:
        f.append("small_n")
    return ",".join(f) if f else "-"


# --------------------------------------------------------------------------
# outputs
# --------------------------------------------------------------------------

RANK_CSV_COLUMNS = [
    "rank", "dimension", "group", "ranked", "n", "wins", "win_rate", "wilson_lo", "wilson_hi",
    "cost", "net", "roi", "model_implied_roi", "roi_minus_model_gap", "mean_ret", "t", "p",
    "p_bonf", "dedup_n", "dedup_roi", "max_dd", "brier_model", "brier_market", "early_roi",
    "early_n", "late_roi", "late_n", "flags", "aliases",
]


def _r(v, nd=6):
    if v is None:
        return ""
    if isinstance(v, float):
        if math.isinf(v):
            return "inf"
        return f"{v:.{nd}f}"
    return str(v)


def write_ranking(result: dict, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "ranking.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RANK_CSV_COLUMNS, lineterminator="\n")
        w.writeheader()
        for g in result["table"]:
            w.writerow({c: _r(g.get(c)) if c not in ("rank", "dimension", "group", "flags", "aliases")
                        else ("" if g.get(c) is None else g.get(c))
                        for c in RANK_CSV_COLUMNS} | {"ranked": "yes" if g["ranked"] else "no"})
    json_path = out_dir / "ranking.json"
    json_path.write_text(json.dumps(_jsonable(result), indent=2, sort_keys=True) + "\n")
    return {"ranking_csv_sha256": _sha256_file(csv_path),
            "ranking_json_sha256": _sha256_file(json_path)}


def _jsonable(o):
    if isinstance(o, float):
        if math.isinf(o) or math.isnan(o):
            return str(o)
        return round(o, 8)
    if isinstance(o, dict):
        return {k: _jsonable(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_jsonable(v) for v in o]
    return o


def _pct(v):
    return "–" if v is None else f"{100 * v:+.1f}%"


def _pct0(v):
    return "–" if v is None else f"{100 * v:.1f}%"


def _md_table(headers, rows_):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows_]
    return out


def coverage_table(all_rows: list[dict]) -> list[str]:
    """Strategy x decision x settlement status over EVERY stored signal (incl. unsettled)."""
    agg: dict[tuple, int] = {}
    for r in all_rows:
        k = (r["strategy_id"] or "unknown", r["decision"] or "UNKNOWN", r["settle_status"])
        agg[k] = agg.get(k, 0) + 1
    return _md_table(["strategy", "decision", "settle status", "signals"],
                     [[k[0], k[1], k[2], v] for k, v in sorted(agg.items())])


def render_report(result: dict, manifest: dict, snapshot_sha: str, rows: list[dict],
                  out_hashes: dict, all_rows: list[dict] | None = None) -> str:
    table = result["table"]
    ranked = [g for g in table if g["ranked"]]
    settled_n = len(rows)
    total_cost = sum(r["cost"] for r in rows)
    total_net = sum(r["net"] for r in rows)
    overall_roi = total_net / total_cost if total_cost else None
    bonf = [g for g in ranked if "bonferroni_sig" in g["flags"]]
    both = [g for g in ranked if "both_halves_positive" in g["flags"]]
    L = []
    L.append("# ROI Ranking — best signals by realized counterfactual ROI")
    L.append("")
    L.append("_Generated by `python -m savehumanity.roi_rank rank` from a frozen snapshot. "
             "Do not edit by hand; re-run the commands below._")
    L.append("")
    L.append("## Bottom line")
    L.append("")
    L.append(f"- Settled, non-seed signals in the snapshot: **{settled_n}** "
             f"(of {manifest['snapshot_rows']} stored signals). Overall flat-stake ROI "
             f"**{_pct(overall_roi)}** on ${total_cost:.2f} of cost (net of assumed fees).")
    distinct = [g for g in table if not g["aliases"].startswith("duplicate")]
    L.append(f"- Groups ranked (n >= {MIN_N}): **{len(ranked)}** of {len(distinct)} distinct candidate groups. "
             f"Bonferroni family size: {result['family_size']}.")
    L.append(f"- Groups with Bonferroni-significant ROI: **{len(bonf)}**. "
             f"Groups positive in both chronological halves: **{len(both)}**.")
    if not bonf:
        L.append("- **No group is statistically distinguishable from zero after multiple-testing "
                 "correction.** Treat the top rows as hypotheses to test out-of-sample, "
                 "not as proven edges.")
    wf = result.get("walk_forward")
    if wf:
        L.append(f"- Walk-forward check: the best group on the EARLIER half "
                 f"(`{wf['selected_dimension']}: {wf['selected_group']}`, n={wf['early_n']}, "
                 f"ROI {_pct(wf['early_roi'])}) returned **{_pct(wf['late_roi'])}** on the "
                 f"LATER half (n={wf['late_n']}) — **{wf['verdict']}**.")
    bet, rej = _welch_by_decision(rows)
    if bet and rej:
        L.append(f"- Gate decision vs counterfactual: BET group ROI **{_pct(bet['roi'])}** (n={bet['n']}) "
                 f"vs REJECT **{_pct(rej['roi'])}** (n={rej['n']}); Welch t={bet['welch_t']:.2f}, "
                 f"p={bet['welch_p']:.3f}. Small n — a difference to test, not a proven edge.")
    L.append("")
    if all_rows:
        L.append("## Coverage: what is and is not measurable yet")
        L.append("")
        L.append("Only `settled` rows enter any ROI number. `seed_excluded` rows come from "
                 "synthetic fixtures and are never scored. `unresolved_no_evidence` means no "
                 "Kalshi resolution or verified final exists yet.")
        L.append("")
        L += coverage_table(all_rows)
        L.append("")
    L.append("## Reproduce in two commands")
    L.append("")
    L.append("```bash")
    L.append("pip install -r requirements.txt")
    L.append("python -m savehumanity.roi_rank rank --check   # re-derive ranking from the committed snapshot")
    L.append("# optional: refresh the snapshot from a DB (writes data/roi_dataset/, never the DB)")
    L.append("python -m savehumanity.roi_rank export --db data/savehumanity.db")
    L.append("```")
    L.append("")
    L.append("`rank --check` exits non-zero if the regenerated `ranking.csv`/`ranking.json` hash "
             "differs from `ranking_manifest.json`, so a reviewer can verify the table without "
             "trusting the author.")
    L.append("")
    L.append("## Provenance")
    L.append("")
    L.append(f"- Snapshot: `data/roi_dataset/{SNAPSHOT_NAME}` sha256 `{snapshot_sha}`")
    L.append(f"- Exported from DB sha256 `{manifest['db_sha256']}` at `{manifest['generated_at_utc']}` "
             f"(git `{manifest.get('git_head') or 'unknown'}`)")
    L.append(f"- Settlement status counts (all stored signals): "
             + ", ".join(f"{k} {v}" for k, v in manifest["settle_status_counts"].items()))
    L.append(f"- Fee: {manifest['fee_rate_assumed']} x price x (1 - price) per contract — "
             "**ASSUMED**, not read from Kalshi fee schedule. Gross ROI is in `ranking.csv`.")
    L.append(f"- Settlement rules: {manifest['settlement_rules']}.")
    L.append("- Method: every settled signal = 1 contract on its stored side at its stored price; "
             "ROI = sum(net)/sum(cost). Walk-forward split = median signal timestamp.")
    L.append("")
    L.append("## Top 15 ranked groups by ROI")
    L.append("")
    L.append("Columns: n = settled signals; ROI = net/cost; CI = Wilson 95% on win rate; "
             "p_bonf = Bonferroni-adjusted t-test p; dedup = first signal per ticker only.")
    L.append("")
    head = ["#", "dimension", "group", "n", "win%", "CI", "ROI", "model-implied", "p_bonf",
            "dedup ROI", "early→late ROI", "flags"]
    L.append("_Groups that select exactly the same signals are one test: they count once in the "
             "Bonferroni family and are marked `duplicate of [...]` in `ranking.csv`._")
    L.append("")
    rws = []
    for g in ranked[:15]:
        rws.append([g["rank"], g["dimension"], g["group"], g["n"], _pct0(g["win_rate"]),
                    f"{_pct0(g['wilson_lo'])}–{_pct0(g['wilson_hi'])}", _pct(g["roi"]),
                    _pct(g["model_implied_roi"]),
                    "–" if g["p_bonf"] is None else f"{g['p_bonf']:.3f}",
                    _pct(g["dedup_roi"]), f"{_pct(g['early'])} → {_pct(g['late'])}", g["flags"]])
    L += _md_table(head, rws)
    L.append("")
    L.append("## Bottom 5 ranked groups (candidates to eliminate)")
    L.append("")
    rws = []
    for g in ranked[-5:][::-1]:
        rws.append([g["rank"], g["dimension"], g["group"], g["n"], _pct0(g["win_rate"]),
                    _pct(g["roi"]), g["flags"]])
    L += _md_table(["#", "dimension", "group", "n", "win%", "ROI", "flags"], rws)
    L.append("")
    L.append("## Strategy leaderboard")
    L.append("")
    strat = [g for g in table if g["dimension"] == "strategy"]
    strat.sort(key=lambda g: -(g["n"]))
    L += _md_table(["strategy", "n", "win%", "ROI", "model-implied ROI", "Brier model", "Brier market",
                    "p", "note"],
                   [[g["group"], g["n"], _pct0(g["win_rate"]), _pct(g["roi"]),
                     _pct(g["model_implied_roi"]),
                     "–" if g["brier_model"] is None else f"{g['brier_model']:.4f}",
                     "–" if g["brier_market"] is None else f"{g['brier_market']:.4f}",
                     "–" if g["p"] is None else f"{g['p']:.3f}",
                     (g["aliases"] or g["flags"])] for g in strat])
    L.append("")
    L.append("Strategies with n < 10 appear in `ranking.csv` but are not ranked.")
    L.append("")
    L.append("## Validation-gate count: performance by gates passed")
    L.append("")
    L.append("Cumulative threshold rules (`gates_passed >= k`) are nested, so they are "
             "descriptive, not independent tests.")
    L.append("")
    gate_rows = [g for g in table if g["dimension"] == "gate_count_rule"]
    L += _md_table(["rule", "n", "win%", "ROI", "p", "flags"],
                   [[g["group"], g["n"], _pct0(g["win_rate"]), _pct(g["roi"]),
                     "–" if g["p"] is None else f"{g['p']:.3f}", g["flags"]] for g in gate_rows])
    L.append("")
    exact = [g for g in table if g["dimension"] == "gates_passed"]
    exact.sort(key=lambda g: g["group"])
    L.append("Exact gates-passed counts:")
    L.append("")
    L += _md_table(["gates passed", "n", "win%", "ROI"],
                   [[g["group"], g["n"], _pct0(g["win_rate"]), _pct(g["roi"])] for g in exact])
    L.append("")
    L.append("## Combination rules (gate count x EV)")
    L.append("")
    combo = [g for g in table if g["dimension"] == "combo_rule"]
    L += _md_table(["rule", "n", "win%", "ROI", "p_bonf", "flags"],
                   [[g["group"], g["n"], _pct0(g["win_rate"]), _pct(g["roi"]),
                     "–" if g["p_bonf"] is None else f"{g['p_bonf']:.3f}", g["flags"]]
                    for g in combo])
    L.append("")
    L.append("## Performance by market, price, edge, EV and confidence")
    L.append("")
    for dim in ("league", "market_kind", "side", "decision", "price_band", "edge_vs_market",
                "ev_per_contract", "disagreement"):
        sub = [g for g in table if g["dimension"] == dim]
        sub.sort(key=lambda g: g["group"])
        L.append(f"### {dim}")
        L.append("")
        L += _md_table(["group", "n", "win%", "ROI", "flags"],
                       [[g["group"], g["n"], _pct0(g["win_rate"]), _pct(g["roi"]), g["flags"]]
                        for g in sub])
        L.append("")
    L.append("## Caveats (read before acting)")
    L.append("")
    L.append(f"- Small sample: {settled_n} settled signals is roughly the games-times-legs of a "
             "few dozen games. One game can move a group's ROI by tens of percent.")
    L.append("- Signals repeat across cycles and both legs of one event; the `dedup` column keeps "
             "one signal per ticker as a sensitivity check.")
    L.append("- Counterfactual: groups are scored as if every settled signal was bought flat at "
             "its stored price. Ladder-staked realized PnL is in `reports/SETTLEMENT_REPLAY__sh5b82e809.md`.")
    L.append("- Group search is in-sample. A top group is a hypothesis until it wins on fresh, "
             "frozen out-of-sample signals.")
    L.append("- Synthetic/seed rows (`SEED_SYNTHETIC`, `-SEED-` tickers) are excluded by the "
             "settlement rules and never enter the ranking.")
    L.append("- Fee model is an assumption (see Provenance).")
    L.append("")
    L.append("## Output hashes")
    L.append("")
    for k, v in out_hashes.items():
        L.append(f"- `{k}`: `{v}`")
    L.append("")
    return "\n".join(L)


def run_rank(dataset_dir: Path, report_path: Path, check: bool = False) -> int:
    snap = dataset_dir / SNAPSHOT_NAME
    manifest_path = dataset_dir / "snapshot_manifest.json"
    if not snap.exists() or not manifest_path.exists():
        print(f"missing snapshot in {dataset_dir}; run `export --db ...` first", file=sys.stderr)
        return 2
    manifest = json.loads(manifest_path.read_text())
    snap_sha = _sha256_file(snap)
    if snap_sha != manifest["snapshot_sha256"]:
        print(f"snapshot hash mismatch: file {snap_sha} != manifest {manifest['snapshot_sha256']}",
              file=sys.stderr)
        return 3
    rows = load_snapshot(snap)
    result = rank_groups(rows)
    # --check must write nothing into the repo: regenerate into a temp dir.
    tmp = Path(tempfile.mkdtemp(prefix="roi_check_")) if check else dataset_dir
    hashes = write_ranking(result, tmp)
    rank_manifest = {"spec": SPEC_ID, "snapshot_sha256": snap_sha, "min_n": MIN_N,
                     "family_size": result["family_size"], **hashes}
    rm_path = dataset_dir / "ranking_manifest.json"
    if check:
        if not rm_path.exists():
            print("no ranking_manifest.json to check against", file=sys.stderr)
            return 4
        recorded = json.loads(rm_path.read_text())
        drift = [k for k in ("ranking_csv_sha256", "ranking_json_sha256", "snapshot_sha256")
                 if recorded.get(k) != rank_manifest.get(k)]
        if check and rank_manifest.get("family_size") != recorded.get("family_size"):
            drift.append("family_size")
        if drift:
            print(f"ranking drift vs manifest: {drift}", file=sys.stderr)
            return 5
        print("check OK: regenerated ranking matches ranking_manifest.json")
        return 0
    rm_path.write_text(json.dumps(rank_manifest, indent=2, sort_keys=True) + "\n")
    with open(snap, newline="", encoding="utf-8") as fh:
        all_rows = list(csv.DictReader(fh))
    report = render_report(result, manifest, snap_sha, rows, {**hashes,
                           "snapshot_sha256": snap_sha}, all_rows=all_rows)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report)
    print(f"ranked {len(rows)} settled signals -> {report_path}")
    return 0


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m savehumanity.roi_rank",
                                 description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export", help="DB -> settled-signal snapshot (read-only on DB)")
    e.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    e.add_argument("--finals-db", default=str(DEFAULT_FINALS_DB))
    e.add_argument("--out-dir", default=str(DEFAULT_DATASET_DIR))
    r = sub.add_parser("rank", help="snapshot -> ranking + report")
    r.add_argument("--dataset-dir", default=str(DEFAULT_DATASET_DIR))
    r.add_argument("--out-md", default=str(DEFAULT_REPORT))
    r.add_argument("--check", action="store_true",
                   help="verify regenerated ranking against ranking_manifest.json; writes nothing")
    a = sub.add_parser("all", help="export then rank")
    a.add_argument("--db", default=str(ROOT / "data" / "savehumanity.db"))
    a.add_argument("--finals-db", default=str(DEFAULT_FINALS_DB))
    a.add_argument("--out-dir", default=str(DEFAULT_DATASET_DIR))
    a.add_argument("--out-md", default=str(DEFAULT_REPORT))
    args = ap.parse_args(argv)
    if args.cmd == "export":
        m = export_snapshot(args.db, args.out_dir, args.finals_db)
        print(json.dumps({k: m[k] for k in ("snapshot_rows", "settle_status_counts",
                                              "snapshot_sha256")}, indent=2))
        return 0
    if args.cmd == "rank":
        return run_rank(Path(args.dataset_dir), Path(args.out_md), check=args.check)
    if args.cmd == "all":
        export_snapshot(args.db, args.out_dir, args.finals_db)
        return run_rank(Path(args.out_dir), Path(args.out_md))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
