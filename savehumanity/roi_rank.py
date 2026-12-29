"""ROI ranking — one reproducible command from frozen inputs to a ranked leaderboard.

Spec: ``strategies_prereg/SH-ROI-RANK-v1.json`` (frozen before any table was made).

Why this exists
    The realized-ROI replay (``settlement_replay__sh5b82e809``) pins the hash of the
    live, tracked ``data/savehumanity.db``. That file changes every Actions cycle, so
    the frozen analysis could no longer be re-run. This module:

    1. ``snapshot``  copies exactly the rows the settlement + staking logic reads
                     (signals, validation_gates, simulations, games, markets and
                     market_resolutions filtered to signal tickers, finals) into
                     ``data/roi_snapshot/roi_inputs.sqlite`` and writes a MANIFEST
                     with a canonical CONTENT sha256 (row-level, portable across
                     SQLite builds).
    2. ``verify``    recomputes that content hash and refuses on any mismatch.
    3. ``rank``      replays settlement (the replay's own resolver), per-contract
                     ROI and the stored-BET 1-unit ladder, then ranks signal
                     families, gate counts, price bands, decisions, sources,
                     confidence tiers and strategies by ROI with a bootstrap CI,
                     a t-test, drawdown and a plain verdict.

Nothing here writes to the live DB and nothing here calls the network.

CLI (paths are relative to the repository root):
    python -m savehumanity.roi_rank snapshot --db data/savehumanity.db \\
        --finals data/savehumanity.sqlite3 --out-dir data/roi_snapshot
    python -m savehumanity.roi_rank verify --snapshot-dir data/roi_snapshot
    python -m savehumanity.roi_rank rank --snapshot-dir data/roi_snapshot
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sqlite3
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

from .config import Config
from .gate_tournament import load_signals
from .settlement_replay__sh5b82e809 import (
    build_settlement_index,
    fee_per_contract,
    max_drawdown,
    resolve_signal,
    stake_bet,
    summarize_bets,
    t_two_sided_p,
)
from .staking import confidence_tier_units, ev_per_contract

SPEC_ID = "SH-ROI-RANK-v1"
ROOT = Path(__file__).resolve().parents[1]
SPEC_REL = "strategies_prereg/SH-ROI-RANK-v1.json"
SNAPSHOT_DIR_REL = "data/roi_snapshot"
SNAPSHOT_DB = "roi_inputs.sqlite"
MANIFEST = "MANIFEST.json"
FULL_TABLES = ("signals", "validation_gates", "simulations", "games")
TICKER_TABLES = ("markets", "market_resolutions")  # filtered to signal tickers
FINALS_TABLE = "finals"
SHORT_VERDICT = {
    "INSUFFICIENT_N": "n too small: no claim",
    "POSITIVE_CI": "positive (CI above 0)",
    "NEGATIVE_CI": "negative (CI below 0)",
    "NOT_SIGNIFICANT": "not significant (CI spans 0)",
}
VERDICT_TEXT = {
    "INSUFFICIENT_N": "too few signals (n below min) — listed, no ranking claim",
    "POSITIVE_CI": "positive, 95% CI above 0 — still needs out-of-sample confirmation",
    "NEGATIVE_CI": "negative, 95% CI below 0",
    "NOT_SIGNIFICANT": "not significant — CI spans 0, could be luck",
}


class SnapshotIntegrityError(RuntimeError):
    pass


# --------------------------------------------------------------------------
# paths / hashing / sqlite helpers
# --------------------------------------------------------------------------

def _abs(p) -> Path:
    p = Path(p)
    return p if p.is_absolute() else ROOT / p


def _rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def content_sha256(db_path: Path) -> str:
    """Portable integrity anchor: sha256 over every user table's rows, in rowid order,
    serialised as canonical JSON. Stable across SQLite versions, unlike the file hash."""
    h = hashlib.sha256()
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        names = sorted(r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"))
        for name in names:
            cur = conn.execute(f"SELECT * FROM [{name}] ORDER BY rowid")
            cols = [d[0] for d in cur.description]
            h.update(f"#table {name} {json.dumps(cols)}\n".encode())
            for row in cur:
                h.update((json.dumps(list(row), separators=(",", ":"), default=repr)
                          + "\n").encode())
    finally:
        conn.close()
    return h.hexdigest()


def _ro(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _copy_table(src: sqlite3.Connection, dst: sqlite3.Connection, name: str,
                ticker_filter: set | None, counts: dict) -> None:
    row = src.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
                      (name,)).fetchone()
    if row is None:
        raise ValueError(f"source table missing: {name}")
    dst.execute(row[0])
    cur = src.execute(f"SELECT * FROM [{name}] ORDER BY rowid")
    ncols = len(cur.description)
    ph = ",".join("?" * ncols)
    n = 0
    for r in cur:
        if ticker_filter is not None and r["ticker"] not in ticker_filter:
            continue
        dst.execute(f"INSERT INTO [{name}] VALUES ({ph})", tuple(r))
        n += 1
    counts[name] = n


# --------------------------------------------------------------------------
# snapshot
# --------------------------------------------------------------------------

def build_snapshot(db_path, finals_path, out_dir) -> dict:
    db_path, finals_path, out_dir = _abs(db_path), _abs(finals_path), _abs(out_dir)
    if not db_path.exists():
        raise FileNotFoundError(db_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_db = out_dir / SNAPSHOT_DB
    if out_db.exists():
        out_db.unlink()
    src = _ro(db_path)
    try:
        tickers = {r[0] for r in src.execute(
            "SELECT DISTINCT ticker FROM signals WHERE ticker IS NOT NULL")}
        dst = sqlite3.connect(out_db)
        counts: dict[str, int] = {}
        try:
            for name in FULL_TABLES:
                _copy_table(src, dst, name, None, counts)
            for name in TICKER_TABLES:
                _copy_table(src, dst, name, tickers, counts)
            if finals_path.exists():
                fsrc = _ro(finals_path)
                try:
                    _copy_table(fsrc, dst, FINALS_TABLE, None, counts)
                finally:
                    fsrc.close()
            else:
                counts[FINALS_TABLE] = 0
            dst.commit()
        finally:
            dst.close()
    finally:
        src.close()
    manifest = {
        "spec_id": SPEC_ID,
        "snapshot_file": f"{SNAPSHOT_DIR_REL}/{SNAPSHOT_DB}",
        "exported_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "row_counts": counts,
        "content_sha256": content_sha256(out_db),
        "file_sha256": sha256_file(out_db),
        "source_db": {"path": _rel(db_path), "file_sha256": sha256_file(db_path)},
        "source_finals": ({"path": _rel(finals_path), "file_sha256": sha256_file(finals_path)}
                          if finals_path.exists() else None),
        "selection": {
            "full_tables": list(FULL_TABLES),
            "ticker_filtered_tables": {t: "rows whose ticker is a signals.ticker"
                                       for t in TICKER_TABLES},
            "finals": "all rows (table is tiny; resolver filters status/source itself)",
        },
        "integrity_note": ("content_sha256 is the integrity anchor (row-level, portable). "
                           "file_sha256 is informational and can differ across SQLite builds."),
    }
    (out_dir / MANIFEST).write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def verify_snapshot(snapshot_dir) -> dict:
    snapshot_dir = _abs(snapshot_dir)
    manifest = json.loads((snapshot_dir / MANIFEST).read_text())
    db = snapshot_dir / SNAPSHOT_DB
    got = content_sha256(db)
    if got != manifest["content_sha256"]:
        raise SnapshotIntegrityError(
            f"snapshot content sha256 {got} != MANIFEST {manifest['content_sha256']}")
    return manifest


# --------------------------------------------------------------------------
# classification (pure, unit-tested)
# --------------------------------------------------------------------------

def classify_series(ticker: str | None) -> tuple[str, str]:
    """Map a Kalshi ticker's series prefix to (league, market_type)."""
    prefix = (ticker or "").split("-")[0].upper()
    if prefix.startswith("KXNBA"):
        league = "NBA"
    elif prefix.startswith("KXNFL"):
        league = "NFL"
    elif prefix.startswith("KXNCAAW"):
        league = "NCAAW"
    elif prefix.startswith("KXNCAAM"):
        league = "NCAAM"
    elif prefix.startswith("KXNCAAF"):
        league = "NCAAF"
    elif prefix.startswith("KXNRA"):
        league = "SEED_NRA"  # synthetic fixture series; excluded from population
    elif prefix.startswith(("KXHIGH", "KXLOW")):
        league = "WEATHER"
    elif prefix.startswith("KXUSD"):
        league = "FX"
    else:
        league = "OTHER"
    if prefix.endswith("GAME"):
        mtype = "moneyline"
    elif "SPREAD" in prefix:
        mtype = "spread"
    elif "TOTAL" in prefix:
        mtype = "total"
    elif "BTTS" in prefix:
        mtype = "btts"
    elif any(k in prefix for k in ("PTS", "REB", "AST", "PROP")):
        mtype = "player_prop"
    elif league == "WEATHER":
        mtype = "temperature_bracket"
    else:
        mtype = "other"
    return league, mtype


def price_band(price: float) -> str:
    if price < 0.25:
        return "a) <0.25"
    if price < 0.40:
        return "b) 0.25-0.40"
    if price < 0.60:
        return "c) 0.40-0.60"
    if price < 0.75:
        return "d) 0.60-0.75"
    return "e) >=0.75"


# --------------------------------------------------------------------------
# settlement population
# --------------------------------------------------------------------------

def settled_population(conn, snapshot_db: Path, base: Config | None = None) -> dict:
    """Settle every snapshot signal with the replay's own resolver (S1>S3>S2)."""
    base = base or Config()
    signals = load_signals(conn)
    ctx = build_settlement_index(conn, snapshot_db, want_finals=True)
    status_counts: dict[str, int] = {"signals_total": len(signals)}
    rows: list[dict] = []
    dead_market_prob = 0
    for sig in signals:
        status, detail = resolve_signal(sig, ctx, sources=("resolutions", "finals"),
                                        seed_exclude=True)
        if status == "settled":
            px = sig.get("price_usd")
            if px is None or not (0.0 < float(px) < 1.0):
                status = "bad_price"
        status_counts[status] = status_counts.get(status, 0) + 1
        if status != "settled":
            continue
        league, mtype = classify_series(sig.get("ticker"))
        p = float(sig["model_prob"])
        px = float(sig["price_usd"])
        win = bool(detail["win"])
        gross = (1.0 if win else 0.0) - px
        fee = fee_per_contract(px, base.fee_rate)
        dis = float(sig.get("disagreement") or 0.5)
        tier = confidence_tier_units(
            p_final=p, price_usd=px, disagreement=dis,
            ev_usd=ev_per_contract(p, px, base.fee_rate), cfg=base)["tier"]
        gates = sig.get("gates") or {}
        mp_raw = sig.get("market_prob")
        mp = float(mp_raw) if mp_raw is not None else None
        if mp is not None and not (0.0 < mp < 1.0):
            # Dead-book artefact (stored 0.0/1.0 mid, see price_tracker.usable_yes_price).
            # Not a probability: excluded from the market Brier score, logged as a deviation.
            dead_market_prob += 1
            mp = None
        rows.append({
            "signal_id": sig["id"], "ts": float(sig["ts"]), "game_id": sig.get("game_id"),
            "ticker": sig.get("ticker"), "strategy_id": sig.get("strategy_id"),
            "league": league, "market_type": mtype,
            "side": sig.get("side"), "decision": sig.get("decision"),
            "model_prob": p, "market_prob": mp,
            "price": px, "win": win,
            "gross_pc": round(gross, 6), "fee_pc": round(fee, 6),
            "net_pc": round(gross - fee, 6),
            "gates_passed": sum(1 for v in gates.values() if v),
            "gates_evaluated": len(gates),
            "disagreement": dis, "tier": tier,
            "source": detail.get("source"),
            "evidence_ts": detail.get("evidence_ts"),
            "_sig": sig,  # kept for the ladder replay; stripped before output
        })
    ts_all = sorted(r["ts"] for r in rows)
    deviations = []
    if dead_market_prob:
        deviations.append(
            f"{dead_market_prob} settled signal(s) carried a dead-book market_prob "
            "(<=0 or >=1). Treated as missing for the market Brier score only; "
            "model_prob, price and ROI are unaffected. Consequence: market Brier here is "
            "computed on n-1 signals; the frozen v2 replay (SETTLEMENT_REPLAY__sh5b82e809) "
            "still reports 0.2138 on n=51 including this row.")
    return {
        "deviations": deviations,
        "dead_market_prob_excluded": dead_market_prob,
        "rows": rows,
        "status_counts": status_counts,
        "median_ts": statistics.median(ts_all) if ts_all else None,
        "settle_ts_by_id": {r["signal_id"]: float(r["evidence_ts"]) for r in rows
                            if r["evidence_ts"] is not None},
    }


# --------------------------------------------------------------------------
# metrics
# --------------------------------------------------------------------------

def metrics(rows: list[dict], *, min_n: int, resamples: int, seed: int,
            bonf_alpha: float | None = None) -> dict:
    n = len(rows)
    if n == 0:
        return {"n": 0}
    prices = [r["price"] for r in rows]
    nets = [r["net_pc"] for r in rows]
    gross = [r["gross_pc"] for r in rows]
    cost = sum(prices)
    net = sum(nets)
    wins = sum(1 for r in rows if r["win"])
    win_rate = wins / n
    mean_entry = statistics.fmean(prices)
    roi = 100.0 * net / cost

    ordered = sorted(rows, key=lambda r: (r["evidence_ts"] or 0.0, r["signal_id"]))
    dd = max_drawdown([r["net_pc"] for r in ordered])

    rets = [r["net_pc"] / r["price"] for r in rows]
    t_stat = p_val = None
    if n >= 2:
        sd = statistics.stdev(rets)
        if sd > 0:
            t_stat = statistics.fmean(rets) / (sd / math.sqrt(n))
            p_val = t_two_sided_p(t_stat, n - 1)

    rng = random.Random(seed)  # per-group seed => order-independent, reproducible
    samples = []
    for _ in range(resamples):
        idx = [rng.randrange(n) for _ in range(n)]
        c = sum(prices[i] for i in idx)
        if c > 0:
            samples.append(100.0 * sum(nets[i] for i in idx) / c)
    samples.sort()
    lo = samples[int(0.025 * len(samples))] if samples else None
    hi = samples[min(len(samples) - 1, int(0.975 * len(samples)))] if samples else None

    if n < min_n:
        verdict = "INSUFFICIENT_N"
    elif lo is not None and lo > 0:
        verdict = "POSITIVE_CI"
    elif hi is not None and hi < 0:
        verdict = "NEGATIVE_CI"
    else:
        verdict = "NOT_SIGNIFICANT"

    mk = [r for r in rows if r["market_prob"] is not None]
    brier_model = statistics.fmean((r["model_prob"] - (1.0 if r["win"] else 0.0)) ** 2
                                   for r in rows)
    brier_market = (statistics.fmean((r["market_prob"] - (1.0 if r["win"] else 0.0)) ** 2
                                     for r in mk) if mk else None)
    return {
        "n": n, "wins": wins,
        "win_rate_pct": round(100 * win_rate, 2),
        "mean_entry_price": round(mean_entry, 4),
        "edge_pp": round(100 * (win_rate - mean_entry), 2),
        "gross_pnl_usd_1c": round(sum(gross), 2),
        "fee_usd_1c": round(sum(r["fee_pc"] for r in rows), 2),
        "net_pnl_usd_1c": round(net, 2),
        "cost_usd_1c": round(cost, 2),
        "roi_pct": round(roi, 2),
        "roi_ci95_lo": round(lo, 2) if lo is not None else None,
        "roi_ci95_hi": round(hi, 2) if hi is not None else None,
        "max_drawdown_usd_1c": dd,
        "t_stat": round(t_stat, 4) if t_stat is not None else None,
        "p_value": round(p_val, 6) if p_val is not None else None,
        "bonferroni_significant": (bool(p_val is not None and bonf_alpha is not None
                                        and p_val < bonf_alpha)),
        "brier_model": round(brier_model, 4),
        "brier_market": round(brier_market, 4) if brier_market is not None else None,
        "verdict": verdict,
    }


# Each grouping: (name, key function). Keys must be stable strings.
TIER_LABEL = {None: "none (not staked)", "None": "none (not staked)",
              "Low": "Low (0.25u)", "Medium": "Medium (0.5u)", "High": "High (1.0u)"}

GROUPINGS = [
    ("signal_family", lambda r: f"{r['strategy_id']} / {r['league']} {r['market_type']}"),
    ("strategy", lambda r: str(r["strategy_id"])),
    ("validation_gates_passed", lambda r: f"{r['gates_passed']:02d} gates passed"),
    ("entry_price_band", lambda r: price_band(r["price"])),
    ("decision", lambda r: str(r["decision"])),
    ("settlement_source", lambda r: str(r["source"])),
    ("confidence_tier", lambda r: TIER_LABEL.get(r["tier"], str(r["tier"]))),
]


def _rank_sort_key(row: dict):
    roi = row.get("roi_pct")
    return (0 if roi is not None else 1, -(roi or 0.0), -(row.get("n") or 0), row["group"])


def grouped_table(rows: list[dict], key_fn, *, min_n, resamples, seed) -> list[dict]:
    buckets: dict[str, list[dict]] = {}
    for r in rows:
        buckets.setdefault(key_fn(r), []).append(r)
    alpha = 0.05 / max(1, len(buckets))
    table = []
    for label, rs in buckets.items():
        m = metrics(rs, min_n=min_n, resamples=resamples, seed=seed, bonf_alpha=alpha)
        table.append({"group": label, **m})
    table.sort(key=_rank_sort_key)
    for i, row in enumerate(table, 1):
        row["rank"] = i
    return table


def ladder_view(settled: dict, base: Config, *, resamples: int) -> dict:
    """Stored-BET view: the stake the system actually emitted, via the replay's ladder."""
    bet_rows = [r for r in settled["rows"] if r["decision"] == "BET"]
    bets, skipped = [], 0
    for r in bet_rows:
        b = stake_bet(r["_sig"], r["win"], base)
        if b is None:
            skipped += 1
        else:
            bets.append(b)
    overall = summarize_bets(bets, settled["median_ts"], settled["settle_ts_by_id"])
    per_strategy = {}
    for sid in sorted({r["strategy_id"] for r in bet_rows}):
        sub = [b for b in bets if b["strategy_id"] == sid]
        per_strategy[sid] = summarize_bets(sub, settled["median_ts"],
                                           settled["settle_ts_by_id"])
    return {"population": "settled signals with decision=BET", "skipped_no_contracts": skipped,
            "overall": overall, "per_strategy": per_strategy}


# --------------------------------------------------------------------------
# rank
# --------------------------------------------------------------------------

def run_rank(snapshot_dir, spec_path=None, base: Config | None = None) -> dict:
    base = base or Config()
    snapshot_dir = _abs(snapshot_dir)
    spec_path = _abs(spec_path or SPEC_REL)
    spec_raw = spec_path.read_bytes()
    spec = json.loads(spec_raw)
    if spec.get("spec_id") != SPEC_ID:
        raise ValueError(f"spec_id {spec.get('spec_id')!r} != {SPEC_ID}")
    spec_sha = hashlib.sha256(spec_raw).hexdigest()
    sidecar = spec_path.with_suffix(spec_path.suffix + ".sha256")
    if sidecar.exists() and sidecar.read_text().split()[0] != spec_sha:
        raise ValueError("spec hash does not match its .sha256 sidecar")
    min_n = int(spec["ranking_rules"]["min_n_for_ranking_claim"])
    resamples = int(spec["bootstrap"]["resamples"])
    seed = int(spec["bootstrap"]["seed"])

    manifest = verify_snapshot(snapshot_dir)
    db = snapshot_dir / SNAPSHOT_DB
    conn = _ro(db)
    try:
        settled = settled_population(conn, db, base)
    finally:
        conn.close()

    rows = settled["rows"]
    tables = {}
    for name, fn in GROUPINGS:
        tables[name] = grouped_table(rows, fn, min_n=min_n, resamples=resamples, seed=seed)
    overall = metrics(rows, min_n=min_n, resamples=resamples, seed=seed)
    ladder = ladder_view(settled, base, resamples=resamples)
    games = sorted({r["game_id"] for r in rows if r["game_id"]})
    tickers = sorted({r["ticker"] for r in rows if r["ticker"]})
    return {
        "spec_id": SPEC_ID,
        "spec_sha256": spec_sha,
        "snapshot_content_sha256": manifest["content_sha256"],
        "snapshot_row_counts": manifest["row_counts"],
        "fee_assumption": f"{base.fee_rate} * price * (1 - price) per contract (ASSUMED)",
        "status_counts": settled["status_counts"],
        "deviations": settled["deviations"],
        "settled_n": len(rows),
        "settled_distinct_games": len(games),
        "settled_distinct_tickers": len(tickers),
        "overall": overall,
        "groupings": tables,
        "ladder": ladder,
        "_rows": rows,  # internal: stripped before JSON
    }


# --------------------------------------------------------------------------
# outputs
# --------------------------------------------------------------------------

_CSV_FIELDS = ["grouping", "rank", "group", "n", "wins", "win_rate_pct", "mean_entry_price",
               "edge_pp", "net_pnl_usd_1c", "roi_pct", "roi_ci95_lo", "roi_ci95_hi",
               "max_drawdown_usd_1c", "p_value", "bonferroni_significant", "brier_model",
               "brier_market", "verdict"]


def write_outputs(payload: dict, out_md, out_json, out_csv, out_ledger) -> None:
    out_md, out_json, out_csv, out_ledger = map(_abs, (out_md, out_json, out_csv, out_ledger))
    for p in (out_md, out_json, out_csv, out_ledger):
        p.parent.mkdir(parents=True, exist_ok=True)

    rows = payload.pop("_rows")
    public = dict(payload)
    out_json.write_text(json.dumps(public, indent=2, sort_keys=True) + "\n")

    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=_CSV_FIELDS, lineterminator="\n")
        w.writeheader()
        for name, table in payload["groupings"].items():
            for r in table:
                w.writerow({"grouping": name, **{k: r.get(k) for k in _CSV_FIELDS
                                                 if k not in ("grouping",)}, "group": r["group"]})

    ledger_fields = ["signal_id", "signal_time_utc", "evidence_time_utc", "ticker", "game_id",
                     "strategy_id", "league", "market_type", "side", "decision", "price",
                     "model_prob", "market_prob", "gates_passed", "gates_evaluated", "tier",
                     "source", "win", "gross_pc", "fee_pc", "net_pc"]

    def _iso(ts):
        return (datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                if ts is not None else "")

    with open(out_ledger, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=ledger_fields, lineterminator="\n")
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["signal_id"]):
            w.writerow({"signal_time_utc": _iso(r["ts"]),
                        "evidence_time_utc": _iso(r["evidence_ts"]),
                        **{k: r[k] for k in ledger_fields
                           if k not in ("signal_time_utc", "evidence_time_utc")}})

    out_md.write_text(render_markdown(payload))


def _pct(v, digits=2):
    return "—" if v is None else f"{v:+.{digits}f}%"


def _usd(v):
    return "—" if v is None else f"${v:+.2f}"


def _md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def _ranking_rows(table):
    out = []
    for r in table:
        ci = (f"[{r['roi_ci95_lo']:+.1f}%, {r['roi_ci95_hi']:+.1f}%]"
              if r.get("roi_ci95_lo") is not None else "—")
        out.append([r["rank"], r["group"], r["n"], f"{r['win_rate_pct']:.1f}%",
                    f"{r['mean_entry_price']:.2f}", f"{r['edge_pp']:+.1f}",
                    _usd(r["net_pnl_usd_1c"]), _pct(r["roi_pct"]), ci,
                    f"{r['max_drawdown_usd_1c']:.2f}",
                    "—" if r["p_value"] is None else f"{r['p_value']:.3f}",
                    SHORT_VERDICT[r["verdict"]]])
    return out


_RANK_HEADERS = ["#", "Group", "n", "Win %", "Avg price paid", "Edge (pp)", "Net $ (1 contract each)",
                 "ROI", "ROI 95% CI", "Max DD $", "p", "Verdict"]


def render_markdown(p: dict) -> str:
    o = p["overall"]
    lad = p["ladder"]["overall"]
    sc = p["status_counts"]
    g = p["groupings"]
    fam = g["signal_family"]
    lines = [
        "# ROI Ranking — realized settlement ROI, ranked by signal (SH-ROI-RANK-v1)",
        "",
        "> Generated by `python -m savehumanity.roi_rank rank` from a content-hashed snapshot. "
        "Same snapshot + same spec ⇒ byte-identical outputs. Regenerate with `scripts/reproduce_roi.sh`.",
        "",
        f"- Spec: `{SPEC_REL}` sha256 `{p['spec_sha256']}`",
        f"- Input snapshot content sha256: `{p['snapshot_content_sha256']}` (verified before use)",
        f"- Fee: {p['fee_assumption']}",
        "",
        "## How to read this (plain English)",
        "",
        "- **Net $ (1 contract each)**: every settled signal is treated as if we bought one contract at the price the system recorded. Net = payout − price − fee.",
        "- **ROI** = total net profit ÷ total money paid for contracts. `+10%` means $10 profit per $100 paid.",
        "- **Edge (pp)** = win rate − average price paid. Positive means the signal won more often than the price implied.",
        "- **ROI 95% CI** = range of ROI from resampling the signals. If it spans 0, the result could be luck.",
        "- **n** = number of settled signals. Below the minimum (10), a group is listed but makes **no ranking claim**.",
        "- Groups are sorted best-to-worst by ROI. Ranking is not evidence of edge until it survives out-of-sample demo trading.",
        "",
        "## Deviations from the frozen spec (logged, not silent)",
        "",
        *([f"- {d}" for d in p.get("deviations") or []] or ["- None."]),
        "",
        "## Headline",
        "",
        f"- Signals in snapshot: **{sc.get('signals_total', 0)}**; settled (non-seed, resolved by Kalshi or ESPN finals): **{p['settled_n']}** across **{p['settled_distinct_games']}** games and **{p['settled_distinct_tickers']}** tickers.",
        f"- Settlement exclusions: " + ", ".join(f"{k}={v}" for k, v in sorted(sc.items())
                                               if k not in ("signals_total", "settled")) + ".",
        f"- All settled signals (1 contract each): win rate **{o.get('win_rate_pct')}%**, avg price **{o.get('mean_entry_price')}**, net **{_usd(o.get('net_pnl_usd_1c'))}**, ROI **{_pct(o.get('roi_pct'))}** (95% CI {_pct(o.get('roi_ci95_lo'))} to {_pct(o.get('roi_ci95_hi'))}, p={o.get('p_value')}), max drawdown ${o.get('max_drawdown_usd_1c')}.",
        f"- Overall verdict: **{VERDICT_TEXT.get(o.get('verdict'), o.get('verdict'))}**.",
        f"- Stored-BET ladder (what the system actually staked, {lad.get('n_bets')} bets): net **{_usd(lad.get('total_net_pnl_usd'))}** on ${lad.get('total_cost_usd')} cost, ROI on cost **{_pct(lad.get('roi_on_cost_net_pct'))}**, p={lad.get('p_value')}.",
        "",
        "## Ranked leaderboard — signal families (strategy × league-market)",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(fam)),
        "",
        "## Ranked by validation-gate count (how many of the gates passed)",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(g["validation_gates_passed"])),
        "",
        "## Ranked by entry price band",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(g["entry_price_band"])),
        "",
        "## Does the gate system add value? BET vs REJECT decisions",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(g["decision"])),
        "",
        "## Ranked by strategy",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(g["strategy"])),
        "",
        "## Ranked by settlement source",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(g["settlement_source"])),
        "",
        "## Ranked by confidence tier (1-unit ladder tier)",
        "",
        _md_table(_RANK_HEADERS, _ranking_rows(g["confidence_tier"])),
        "",
        "## Stored-BET ladder by strategy (real stakes, replayed)",
        "",
    ]
    lad_rows = []
    for sid, s in p["ladder"]["per_strategy"].items():
        wr = None if s.get("win_rate") is None else f"{100 * s['win_rate']:.1f}%"
        lad_rows.append([sid, s.get("n_bets"), wr,
                         _usd(s.get("total_net_pnl_usd")), f"${s.get('total_cost_usd')}",
                         _pct(s.get("roi_on_cost_net_pct")), s.get("p_value")])
    lines += [_md_table(["Strategy", "bets", "win rate", "net $", "cost $", "ROI on cost", "p"],
                        lad_rows) if lad_rows else "_No BET-decided settled signals._",
              "",
              "## Reproduce",
              "",
              "```bash",
              "pip install -r requirements.txt",
              "python -m savehumanity.roi_rank verify --snapshot-dir data/roi_snapshot",
              "python -m savehumanity.roi_rank rank --snapshot-dir data/roi_snapshot",
              "# or the one-liner:  bash scripts/reproduce_roi.sh",
              "```",
              "",
              "Outputs: `reports/ROI_RANKING.md`, `data/roi_ranking.json`, `data/roi_ranking.csv`, "
              "`data/roi_settled_signals.csv`.",
              "",
              "## Limitations (read before trusting any row)",
              "",
              "- **Tiny sample.** Settled signals come from a handful of games in one league (NBA moneyline). Every group here is a hypothesis, not a finding.",
              "- **Multiple comparisons.** Many groups are shown; the Bonferroni flag is reported per table but almost nothing survives it.",
              "- **Signals repeat.** The same game/ticker appears in several cycles and both legs of one event, so rows are not independent. The bootstrap treats them as independent, which overstates precision.",
              "- **Fee is assumed** (7% × p × (1−p)), not read from fills.",
              "- **Hold-to-settlement**, 1 contract each. Real exits (stops, take-profits) are not modelled in this view.",
              "- **Not out-of-sample.** Groups were chosen after seeing the data; only forward demo trading can test them.",
              "- **Snapshot scope.** The snapshot pins signals, gates, sims, games, markets and resolutions as they existed at export. New data needs a new snapshot and a new manifest.",
              "",
              ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot", help="export the frozen ROI input snapshot")
    s.add_argument("--db", default="data/savehumanity.db")
    s.add_argument("--finals", default="data/savehumanity.sqlite3")
    s.add_argument("--out-dir", default=SNAPSHOT_DIR_REL)
    v = sub.add_parser("verify", help="recompute and check the snapshot content hash")
    v.add_argument("--snapshot-dir", default=SNAPSHOT_DIR_REL)
    r = sub.add_parser("rank", help="verify, settle, and rank signals by ROI")
    r.add_argument("--snapshot-dir", default=SNAPSHOT_DIR_REL)
    r.add_argument("--spec", default=SPEC_REL)
    r.add_argument("--out-md", default="reports/ROI_RANKING.md")
    r.add_argument("--out-json", default="data/roi_ranking.json")
    r.add_argument("--out-csv", default="data/roi_ranking.csv")
    r.add_argument("--out-ledger", default="data/roi_settled_signals.csv")
    args = ap.parse_args(argv)

    if args.cmd == "snapshot":
        m = build_snapshot(args.db, args.finals, args.out_dir)
        print(json.dumps({"content_sha256": m["content_sha256"],
                          "row_counts": m["row_counts"]}, indent=2))
        return 0
    if args.cmd == "verify":
        m = verify_snapshot(args.snapshot_dir)
        print(f"OK content_sha256={m['content_sha256']} rows={m['row_counts']}")
        return 0
    payload = run_rank(args.snapshot_dir, args.spec)
    write_outputs(payload, args.out_md, args.out_json, args.out_csv, args.out_ledger)
    o = payload["overall"]
    print(f"settled={payload['settled_n']} net=${o.get('net_pnl_usd_1c')} "
          f"roi={o.get('roi_pct')}% verdict={o.get('verdict')}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SnapshotIntegrityError as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        sys.exit(2)
