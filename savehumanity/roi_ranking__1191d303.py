"""Reproducible, read-only ROI ranking for the Kalshi 4.0 research pack.

This is an analysis increment for session ``arena/1191d303-savehumanity``.  It
answers one question: *which signals have the best realized ROI on identical,
deduplicated settled legs?*  It does not emit signals, change gates, place
orders, or write the canonical database.

Two books are deliberately kept separate:

* **Signal replay:** one contract per deduplicated signal at its stored price,
  held to a finalized Kalshi result.  Fees are the published taker-fee estimate,
  not a fill receipt.  ``REJECT`` rows are counterfactual had-they-been-bet
  observations, never claims that a trade was placed.
* **Recorded demo exits:** rows in ``trades`` with a recorded PnL.  These use
  their actual contracts and recorded PnL and are never added to the replay.

The resolver uses finalized Kalshi resolutions from the durable JSONL archive
and the canonical DB.  Official ESPN finals are a cross-check, not a replacement
for the frozen Kalshi result.  Conflicting resolutions are excluded.  Seed and
synthetic rows are excluded.  The first signal per (ticker, side, strategy),
ordered by timestamp then id, is retained; later re-emissions are reported.

Reproduce from the repository root::

    python -m savehumanity.roi_ranking__1191d303
    python -m savehumanity.roi_ranking__1191d303 --verify

Outputs are deterministic for the same input bytes.  The JSON payload hash
excludes only the wall-clock generation timestamp.  ``--verify`` recomputes the
payload and renders both other artifacts in memory; it writes nothing.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
import re
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SESSION = "arena/1191d303-savehumanity"
METHOD_VERSION = "roi-ranking-1191d303-v1"
DEDUP_RULE = (
    "roi-dedup-1191d303-v1:first-per-(ticker,side,strategy_id)-"
    "earliest-ts-lowest-id"
)
DEFAULT_DB = Path("data/savehumanity.db")
DEFAULT_RESOLUTIONS = Path("data/sh8b3f2a9c_74c494d2_resolutions.jsonl")
DEFAULT_FINALS = Path("data/finals/official_finals_feed.csv")
DEFAULT_CAPTURE = Path("data/kalshi40_1191d303")
DEFAULT_OUT_MD = Path("reports/ROI_RANKING__1191D303.md")
DEFAULT_OUT_JSON = Path("reports/roi_ranking__1191d303.json")
DEFAULT_OUT_CSV = Path("reports/roi_signals__1191d303.csv")
DEFAULT_HISTORY = Path("data/roi_ranking_history__1191d303.jsonl")
MIN_RANKED_N = 30
MIN_RANKED_GAMES = 15
FINAL_STATUSES = {"finalized", "settled", "closed", "resolved", "determined"}
SYN_TOKEN = re.compile(r"(?<![A-Z0-9])SYN(?![A-Z0-9])", re.IGNORECASE)
CONFIDENCE_ORDER = {"RANKED": 0, "PROVISIONAL": 1, "MICRO": 2, "NO_EVIDENCE": 3}
PRICE_BUCKET_ORDER = ["<$0.10", "$0.10-0.30", "$0.30-0.50", "$0.50-0.70", ">$0.70"]


# ---------------------------------------------------------------------------
# Small, dependency-free utilities
# ---------------------------------------------------------------------------

def sha256_file(path: str | Path | None) -> str | None:
    if path is None or not Path(path).is_file():
        return None
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_hash(value: Any) -> str:
    blob = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()
    return hashlib.sha256(blob).hexdigest()


def payload_hash(payload: dict) -> str:
    """Hash the analysis payload, excluding its own stored hash field."""
    return canonical_hash({k: v for k, v in payload.items() if k != "payload_sha256"})


def iso_time(value: Any) -> str:
    if value is None or value == "":
        return ""
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(float(value), tz=timezone.utc).isoformat()
        except (ValueError, OverflowError, OSError):
            return ""
    return str(value)


def epoch(value: Any) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    try:
        return float(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except (ValueError, TypeError):
        return None


def _float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _round(value: float | None, digits: int = 6) -> float | None:
    return round(value, digits) if value is not None else None


def _synthetic(row: dict) -> bool:
    ticker = str(row.get("ticker") or "").upper()
    sources = " ".join(str(row.get(key) or "") for key in ("market_source", "game_source", "source")).lower()
    decision_reason = str(row.get("decision_reason") or "").lower()
    return bool(
        row.get("synthetic")
        or SYN_TOKEN.search(ticker)
        or "seed" in sources
        or "synthetic" in sources
        or "seed_synthetic" in decision_reason
    )


def _demo_source(row: dict) -> bool:
    """Only the demo Kalshi event/market sources are eligible for replay."""
    sources = [str(row.get(key) or "").lower() for key in ("market_source", "game_source", "source")]
    return any("kalshi_demo" in source for source in sources)


def _side(row: dict) -> str:
    return str(row.get("side") or "").strip().lower()


def _price(row: dict) -> float | None:
    price = _float(row.get("price_usd"))
    return price if price is not None and 0.0 < price < 1.0 else None


def _key(row: dict) -> tuple[str, str, str]:
    return (str(row.get("ticker") or ""), _side(row), str(row.get("strategy_id") or "UNKNOWN"))


def _time_key(row: dict) -> tuple[float, int]:
    ts = epoch(row.get("ts"))
    if ts is None:
        ts = epoch(row.get("created_at"))
    return (ts if ts is not None else float("inf"), int(row.get("id") or 0))


def _dedup(rows: Iterable[dict]) -> tuple[list[dict], list[dict]]:
    """Return earliest row per leg and an audit list of later duplicates."""
    rows = list(rows)
    best: dict[tuple[str, str, str], dict] = {}
    for row in rows:
        key = _key(row)
        if not key[0] or key[1] not in {"yes", "no"}:
            continue
        current = best.get(key)
        if current is None or _time_key(row) < _time_key(current):
            best[key] = row
    kept = sorted(best.values(), key=_time_key)
    kept_ids = {id(row) for row in kept}
    duplicates = [row for row in rows if id(row) not in kept_ids]
    return kept, duplicates


def _attach_raw_ids(rows: list[dict]) -> None:
    """Attach all raw ids represented by each deduplicated row."""
    groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for row in rows:
        groups[_key(row)].append(row)
    for row in rows:
        raw = sorted(groups[_key(row)], key=_time_key)
        row["raw_signal_ids"] = [int(x.get("id") or 0) for x in raw]
        row["raw_count"] = len(raw)
        row["duplicate_signal_ids"] = [int(x.get("id") or 0) for x in raw[1:]]


def _duplicate_audit_rows(rows: Iterable[dict], kept: Iterable[dict], status: str) -> list[dict]:
    """Copy dropped rows into the audit without changing ranking inputs."""
    kept_by_key = {_key(row): row for row in kept}
    output = []
    for row in rows:
        original = kept_by_key.get(_key(row))
        if original is None:
            continue
        audit = dict(row)
        own_id = int(row.get("id") or 0)
        original_id = int(original.get("id") or 0)
        raw_ids = set(row.get("raw_signal_ids") or [])
        raw_ids.update(row.get("duplicate_signal_ids") or [])
        raw_ids.update({own_id, original_id})
        raw_ids.discard(own_id)
        audit["inclusion_status"] = status
        audit["duplicate_of_signal_id"] = original_id
        audit["duplicate_signal_ids"] = sorted(raw_ids)
        audit["raw_count"] = len(raw_ids) + 1
        audit["roi_rank_by_roi"] = None
        output.append(audit)
    return output


def _excluded_audit_row(row: dict, status: str) -> dict:
    out = dict(row)
    out.update({
        "resolution": None, "resolution_result": None, "settlement_source": None,
        "settlement_ts": "", "official_crosscheck": "unavailable",
        "inclusion_status": status, "roi_rank_by_roi": None,
        "raw_count": 1, "raw_signal_ids": [int(row.get("id") or 0)],
        "duplicate_signal_ids": [], "duplicate_of_signal_id": None,
    })
    out["price_bucket"] = price_bucket(_price(row)) if _price(row) is not None else "unknown"
    out["edge_bucket"] = edge_bucket(None)
    out["model_bucket"] = model_bucket(_float(row.get("model_prob")))
    out["evidence_ts"] = iso_time(row.get("ts"))
    return out


# ---------------------------------------------------------------------------
# Resolution and official-final loaders
# ---------------------------------------------------------------------------

def _resolution_row(row: dict, origin: str) -> dict | None:
    result = str(row.get("result") or row.get("resolved_yes_no") or "").lower()
    if result not in {"yes", "no"}:
        return None
    status = str(row.get("status") or "").lower()
    if status not in FINAL_STATUSES:
        return None
    ticker = str(row.get("ticker") or "").strip()
    if not ticker:
        return None
    detected = row.get("detected_at") or row.get("settlement_ts") or row.get("retrieved_at")
    return {
        "ticker": ticker,
        "result": result,
        "status": status,
        "source": str(row.get("source") or origin),
        "origin": origin,
        "detected_at": iso_time(detected),
        "close_time": str(row.get("close_time") or ""),
        "title": str(row.get("title") or ""),
        "category": row.get("category"),
        "price_usd": _float(row.get("price_usd")),
    }


def load_resolutions(path: str | Path | None, conn: sqlite3.Connection | None = None) -> tuple[dict, list[dict], dict]:
    """Load finalized resolutions without silently resolving conflicts.

    Returns ``(by_ticker, conflicts, source_counts)``.  A ticker with different
    YES/NO results from any source is removed and reported; it is not eligible
    for ROI until a human/source reconciliation resolves the conflict.
    """
    by_ticker: dict[str, dict] = {}
    conflicts: list[dict] = []
    conflicted: set[str] = set()
    source_counts: Counter = Counter()

    def add(row: dict, origin: str) -> None:
        parsed = _resolution_row(row, origin)
        if parsed is None:
            return
        ticker = parsed["ticker"]
        source_counts[origin] += 1
        if ticker in conflicted:
            return
        previous = by_ticker.get(ticker)
        if previous is not None and previous["result"] != parsed["result"]:
            conflicted.add(ticker)
            conflicts.append({
                "ticker": ticker,
                "results": [previous["result"], parsed["result"]],
                "sources": [previous["source"], parsed["source"]],
            })
            by_ticker.pop(ticker, None)
            return
        if previous is None or (parsed["detected_at"], parsed["source"]) >= (previous["detected_at"], previous["source"]):
            by_ticker[ticker] = parsed

    if path is not None and Path(path).is_file():
        with Path(path).open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    add(json.loads(line), "durable_jsonl")
                except (json.JSONDecodeError, TypeError):
                    continue
    if conn is not None:
        try:
            columns = {r[1] for r in conn.execute("PRAGMA table_info(market_resolutions)")}
            if {"ticker", "result"} <= columns:
                selected = "ticker,result,close_time,settlement_ts,source,retrieved_at,title,category"
                for values in conn.execute(f"SELECT {selected} FROM market_resolutions"):
                    row = dict(zip(("ticker", "result", "close_time", "settlement_ts", "source", "retrieved_at", "title", "category"), values))
                    # The canonical table is a finalized-resolution table; its
                    # rows do not carry a separate status column.
                    row["status"] = "finalized"
                    add(row, "canonical_db")
        except sqlite3.Error:
            pass
    # Make conflict output deterministic even when input files are reordered.
    conflicts.sort(key=lambda x: (x["ticker"], x["results"], x["sources"]))
    return by_ticker, conflicts, dict(source_counts)


def load_official_finals(path: str | Path | None) -> list[dict]:
    """Read only rows explicitly marked as verified official finals."""
    if path is None or not Path(path).is_file():
        return []
    out: list[dict] = []
    with Path(path).open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if str(row.get("verified_official_final") or "").lower() != "true":
                continue
            try:
                home_score, away_score = int(row["home_score"]), int(row["away_score"])
            except (KeyError, TypeError, ValueError):
                continue
            if home_score == away_score:
                continue
            out.append({
                "league": row.get("league"),
                "date": row.get("date"),
                "home_abbr": row.get("home_abbr"),
                "away_abbr": row.get("away_abbr"),
                "home_score": home_score,
                "away_score": away_score,
                "winner_abbr": row.get("home_abbr") if home_score > away_score else row.get("away_abbr"),
                "source": row.get("source"),
                "game_id": row.get("game_id"),
            })
    return out


def official_crosscheck(ticker: str, resolution: str, finals: list[dict]) -> str:
    """Cross-check a Kalshi result using the existing frozen NBA matcher.

    ``agree``/``conflict`` are evidence labels only.  No ESPN result is used to
    replace a Kalshi resolution here.
    """
    if not finals:
        return "unavailable"
    try:
        from .kalshi4_726d6842 import espn_winner_for_ticker
        other, _row = espn_winner_for_ticker(ticker, finals)
    except (ImportError, AttributeError, KeyError, TypeError, ValueError):
        return "unavailable"
    if other not in {"yes", "no"}:
        return "unavailable"
    return "agree" if other == resolution else "conflict"


# ---------------------------------------------------------------------------
# Capture-pack inventory (data collection context, not settlement evidence)
# ---------------------------------------------------------------------------

def _quote_usable(row: dict) -> bool:
    try:
        bid, ask = float(row.get("yes_bid") or 0), float(row.get("yes_ask") or 0)
        return 0.0 < bid <= ask < 1.0
    except (TypeError, ValueError):
        return False


def load_capture(capture_dir: str | Path | None) -> tuple[dict, dict]:
    """Return public capture inventory and a ticker->category lookup."""
    if capture_dir is None or not Path(capture_dir).is_dir():
        return {"available": False}, {}
    root = Path(capture_dir)
    manifest_path = root / "latest_manifest.json"
    if not manifest_path.is_file():
        return {"available": False}, {}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    markets_rel = (manifest.get("artifacts") or {}).get("markets")
    ticker_map: dict[str, dict] = {}
    categories: dict[str, dict] = defaultdict(lambda: {
        "markets": 0, "usable_quotes": 0, "settled": 0, "resolved_yes": 0, "resolved_no": 0,
    })
    if markets_rel:
        markets_path = root / str(markets_rel)
        if markets_path.is_file():
            opener = gzip.open if markets_path.suffix == ".gz" else open
            with opener(markets_path, "rt", encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    ticker = str(row.get("ticker") or "")
                    if not ticker:
                        continue
                    category = str(row.get("category_group") or row.get("category") or "UNKNOWN")
                    bucket = categories[category]
                    bucket["markets"] += 1
                    bucket["usable_quotes"] += int(_quote_usable(row))
                    result = str(row.get("result") or "").lower()
                    if result in {"yes", "no"}:
                        bucket["settled"] += 1
                        bucket["resolved_yes" if result == "yes" else "resolved_no"] += 1
                    ticker_map[ticker] = {
                        "category": category,
                        "league": row.get("league"),
                        "market_kind": row.get("market_kind"),
                        "status": row.get("status"),
                        "result": result or None,
                        "close_time": row.get("close_time"),
                        "provenance_tier": row.get("provenance_tier"),
                    }
    inventory = {
        "available": True,
        "run_id": manifest.get("run_id"),
        "generated_at": manifest.get("generated_at"),
        "kalshi_complete": manifest.get("kalshi_complete"),
        "counts": manifest.get("counts") or {},
        "categories": [dict(category=name, **values) for name, values in sorted(categories.items())],
        "manifest_sha256": sha256_file(manifest_path),
        "markets_sha256": sha256_file(root / str(markets_rel)) if markets_rel else None,
        "indexed_runs": len((json.loads((root / "index.json").read_text()).get("runs") or []))
        if (root / "index.json").is_file() else 0,
    }
    return inventory, ticker_map


def load_capture_matches(capture_dir: str | Path | None, wanted_tickers: set[str]) -> tuple[dict, dict]:
    """Match signal tickers across every durable capture run, newest first.

    The latest manifest is useful for category inventory, but a bounded latest
    capture need not contain older signal legs.  This secondary scan retains
    only requested tickers, keeping memory bounded while using all six runs.
    """
    if capture_dir is None or not wanted_tickers:
        return {}, {"matched_run_ids": [], "markets_sha256_by_run": {}}
    root = Path(capture_dir)
    index_path = root / "index.json"
    if not index_path.is_file():
        return {}, {"matched_run_ids": [], "markets_sha256_by_run": {}}
    try:
        runs = json.loads(index_path.read_text(encoding="utf-8")).get("runs") or []
    except (json.JSONDecodeError, OSError):
        return {}, {"matched_run_ids": [], "markets_sha256_by_run": {}}
    runs = sorted(runs, key=lambda r: (str(r.get("generated_at") or ""), str(r.get("run_id") or "")))
    matches: dict[str, dict] = {}
    hashes: dict[str, str | None] = {}
    matched_runs: set[str] = set()
    for run in runs:
        run_id = str(run.get("run_id") or "")
        relative = (run.get("artifacts") or {}).get("markets")
        if not run_id or not relative:
            continue
        path = root / str(relative)
        hashes[run_id] = sha256_file(path)
        if not path.is_file():
            continue
        opener = gzip.open if path.suffix == ".gz" else open
        found = False
        with opener(path, "rt", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ticker = str(row.get("ticker") or "")
                if ticker not in wanted_tickers:
                    continue
                found = True
                matches[ticker] = {
                    "category": str(row.get("category_group") or row.get("category") or "UNKNOWN"),
                    "league": row.get("league"), "market_kind": row.get("market_kind"),
                    "status": row.get("status"), "result": str(row.get("result") or "").lower() or None,
                    "close_time": row.get("close_time"), "provenance_tier": row.get("provenance_tier"),
                    "capture_run_id": run_id,
                }
        if found:
            matched_runs.add(run_id)
    return matches, {"matched_run_ids": sorted(matched_runs), "markets_sha256_by_run": hashes}


# ---------------------------------------------------------------------------
# Economics and statistics
# ---------------------------------------------------------------------------

def fee_for_price(price: float, mode: str = "taker-estimate") -> float:
    """Estimated fee for one contract; never represented as a fill receipt."""
    if mode == "none":
        return 0.0
    if mode != "taker-estimate":
        raise ValueError(f"unknown fee mode: {mode}")
    from .kalshi_fees__sh22b68fa5 import taker_fee_usd
    return float(taker_fee_usd(str(price), 1))


def signal_economics(row: dict, fee_mode: str = "taker-estimate") -> dict:
    price = _price(row)
    if price is None:
        raise ValueError("a valid price in (0,1) is required")
    side = _side(row)
    result = str(row.get("resolution_result") or "").lower()
    if side not in {"yes", "no"} or result not in {"yes", "no"}:
        raise ValueError("side and finalized resolution must be yes/no")
    win = side == result
    fee = fee_for_price(price, fee_mode)
    gross = (1.0 if win else 0.0) - price
    net = gross - fee
    model = _float(row.get("model_prob"))
    model_side = model if side == "yes" else (1.0 - model if model is not None else None)
    claimed_ev = model_side - price - fee if model_side is not None else None
    return {
        "cost_usd": round(price, 6),
        "gross_pc": round(gross, 6),
        "fee_pc": round(fee, 6),
        "net_pc": round(net, 6),
        "roi_gross_pct": round(100 * gross / price, 4),
        "roi_net_pct": round(100 * net / price, 4),
        "win": win,
        "outcome_yes": result == "yes",
        "model_side_prob": _round(model_side),
        "claimed_ev_pc": _round(claimed_ev),
        "edge_prob": _round(model_side - price if model_side is not None else None),
        "breakeven_prob": _round(min(1.0, price + fee)),
    }


def wilson_ci(wins: int, n: int, z: float = 1.959963984540054) -> list[float | None]:
    if n <= 0:
        return [None, None]
    p = wins / n
    denominator = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [round(max(0.0, centre - half), 5), round(min(1.0, centre + half), 5)]


def _normal_p_two_sided(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def _poisson_binomial_pvalues(probabilities: list[float], wins: int) -> dict:
    """Exact null distribution for independent per-contract breakeven odds.

    This is a diagnostic null, not a claim that trades are independent in
    reality.  Both legs of a game are still shown as a distinct-game warning.
    """
    n = len(probabilities)
    if not n:
        return {"p_ge": None, "p_le": None}
    if n > 250:
        mean = sum(probabilities)
        variance = sum(p * (1 - p) for p in probabilities)
        sd = math.sqrt(variance)
        z = (wins - mean) / sd if sd else 0.0
        return {"p_ge": round(0.5 * math.erfc(z / math.sqrt(2)), 6),
                "p_le": round(0.5 * math.erfc(-z / math.sqrt(2)), 6)}
    distribution = [1.0] + [0.0] * n
    for i, p in enumerate(probabilities, 1):
        p = min(1.0, max(0.0, p))
        for k in range(i, 0, -1):
            distribution[k] = distribution[k] * (1 - p) + distribution[k - 1] * p
        distribution[0] *= 1 - p
    p_ge = sum(distribution[wins:]) if wins <= n else 0.0
    p_le = sum(distribution[:wins + 1])
    return {"p_ge": round(p_ge, 6), "p_le": round(p_le, 6)}


def _drawdown(rows: list[dict]) -> float:
    peak = cumulative = worst = 0.0
    for row in sorted(rows, key=lambda r: (epoch(r.get("evidence_ts")) or epoch(r.get("ts")) or 0.0, r.get("id") or 0)):
        cumulative += float(row["net_pc"])
        peak = max(peak, cumulative)
        worst = max(worst, peak - cumulative)
    return round(worst, 6)


def _evidence_tier(n: int, games: int) -> str:
    if n <= 0:
        return "NO_EVIDENCE"
    if n >= MIN_RANKED_N and games >= MIN_RANKED_GAMES:
        return "RANKED"
    if n >= 10:
        return "PROVISIONAL"
    return "MICRO"


def summarize_group(name: str, rows: list[dict], *, raw_count: int | None = None) -> dict:
    n = len(rows)
    games = len({r.get("game_id") for r in rows if r.get("game_id")})
    wins = sum(bool(r["win"]) for r in rows)
    cost = sum(float(r["cost_usd"]) for r in rows)
    gross = sum(float(r["gross_pc"]) for r in rows)
    fees = sum(float(r["fee_pc"]) for r in rows)
    net = sum(float(r["net_pc"]) for r in rows)
    rois = [float(r["roi_net_pct"]) / 100 for r in rows]
    mean_roi = statistics.fmean(rois) if rois else None
    if n >= 2 and statistics.stdev(rois) > 0:
        t_stat = mean_roi / (statistics.stdev(rois) / math.sqrt(n))
        p_value = _normal_p_two_sided(t_stat)
    else:
        t_stat = p_value = None
    probabilities = [float(r["breakeven_prob"]) for r in rows]
    pvalues = _poisson_binomial_pvalues(probabilities, wins)
    ordered = sorted(rows, key=lambda r: (_float(r.get("ts")) or 0.0, r.get("id") or 0))
    halves = []
    if n >= 2:
        midpoint = len(ordered) // 2
        for label, part in (("H1", ordered[:midpoint]), ("H2", ordered[midpoint:])):
            part_cost = sum(float(r["cost_usd"]) for r in part)
            part_net = sum(float(r["net_pc"]) for r in part)
            halves.append({
                "half": label, "n": len(part),
                "net_usd": round(part_net, 6),
                "roi_net_pct": round(100 * part_net / part_cost, 4) if part_cost else None,
            })
    stable = bool(halves) and all(h["n"] >= 2 and h["net_usd"] > 0 for h in halves)
    positive = sum(float(r["net_pc"]) for r in rows if float(r["net_pc"]) > 0)
    negative = -sum(float(r["net_pc"]) for r in rows if float(r["net_pc"]) < 0)
    max_dd = _drawdown(rows) if n else None
    return {
        "group": name,
        "confidence": _evidence_tier(n, games),
        "n_signals_raw": raw_count if raw_count is not None else sum(int(r.get("raw_count") or 1) for r in rows),
        "n_settled_deduped": n,
        "n_games": games,
        "wins": wins,
        "losses": n - wins,
        "win_rate": round(wins / n, 5) if n else None,
        "win_rate_ci95": wilson_ci(wins, n),
        "cost_usd_1contract_each": round(cost, 6) if n else None,
        "gross_usd_1contract_each": round(gross, 6) if n else None,
        "fees_usd_estimate": round(fees, 6) if n else None,
        "net_usd_1contract_each": round(net, 6) if n else None,
        "roi_gross_pct": round(100 * gross / cost, 4) if cost else None,
        "roi_net_pct": round(100 * net / cost, 4) if cost else None,
        "ev_realized_net_per_contract": round(net / n, 6) if n else None,
        "mean_roi_per_signal_pct": round(100 * mean_roi, 4) if mean_roi is not None else None,
        "mean_claimed_ev_pc": round(statistics.fmean(float(r["claimed_ev_pc"]) for r in rows if r.get("claimed_ev_pc") is not None), 6)
        if any(r.get("claimed_ev_pc") is not None for r in rows) else None,
        "t_stat_normal_approx": _round(t_stat, 5),
        "p_value_normal_approx": _round(p_value, 6),
        "poisson_binomial_null": pvalues,
        "max_drawdown_usd_1c": max_dd,
        "max_drawdown_pct_of_stake": round(100 * max_dd / cost, 4) if max_dd is not None and cost else None,
        "profit_factor_net": round(positive / negative, 5) if negative > 0 else (None if positive == 0 else "inf"),
        "halves": halves,
        "stable_both_halves": stable,
    }


def _pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2 or len(xs) != len(ys):
        return None
    mean_x, mean_y = statistics.fmean(xs), statistics.fmean(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = math.sqrt(sum((x - mean_x) ** 2 for x in xs) * sum((y - mean_y) ** 2 for y in ys))
    return round(numerator / denominator, 5) if denominator else None


def dependence_diagnostics(rows: list[dict]) -> dict:
    """Describe same-game leg dependence without pretending legs are independent."""
    by_game: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        if row.get("game_id"):
            by_game[str(row["game_id"])].append(row)
    game_rows = []
    pair_xs: list[float] = []
    pair_ys: list[float] = []
    total_pairs = same_pairs = opposite_pairs = 0
    for game_id in sorted(by_game):
        values = sorted(by_game[game_id], key=lambda r: (str(r.get("ticker") or ""), int(r.get("id") or 0)))
        game_pairs = len(values) * (len(values) - 1) // 2
        game_same = game_opposite = 0
        for i, left in enumerate(values):
            for right in values[i + 1:]:
                if bool(left["win"]) == bool(right["win"]):
                    game_same += 1
                else:
                    game_opposite += 1
        total_pairs += game_pairs
        same_pairs += game_same
        opposite_pairs += game_opposite
        if len(values) == 2:
            # A canonical ticker ordering makes the correlation reproducible;
            # it is descriptive and is not an independence correction.
            pair_xs.append(float(bool(values[0]["win"])))
            pair_ys.append(float(bool(values[1]["win"])))
        game_rows.append({
            "game_id": game_id, "n_legs": len(values), "wins": sum(bool(r["win"]) for r in values),
            "net_usd_1contract_each": round(sum(float(r["net_pc"]) for r in values), 6),
            "total_pairs": game_pairs, "same_outcome_pairs": game_same,
            "opposite_outcome_pairs": game_opposite,
            "tickers": [r.get("ticker") for r in values],
        })
    return {
        "games_with_settled_legs": len(by_game),
        "multi_leg_games": sum(len(values) > 1 for values in by_game.values()),
        "two_leg_games": sum(len(values) == 2 for values in by_game.values()),
        "paired_leg_combinations": total_pairs,
        "same_outcome_pairs": same_pairs,
        "opposite_outcome_pairs": opposite_pairs,
        "opposite_outcome_pair_rate": round(opposite_pairs / total_pairs, 5) if total_pairs else None,
        "canonical_ticker_pair_win_correlation": _pearson(pair_xs, pair_ys),
        "games": game_rows,
        "note": "Descriptive dependence only; paired legs are not independent observations and no independence adjustment is applied.",
    }


def rank_groups(groups: dict[str, list[dict]]) -> list[dict]:
    rows = [summarize_group(name, values) for name, values in groups.items()]
    def sort_key(row: dict) -> tuple:
        roi = row["roi_net_pct"] if row["roi_net_pct"] is not None else float("-inf")
        net = row["net_usd_1contract_each"] if row["net_usd_1contract_each"] is not None else float("-inf")
        return (CONFIDENCE_ORDER[row["confidence"]], -roi, -net, -row["n_settled_deduped"], row["group"])
    rows.sort(key=sort_key)
    for index, row in enumerate(rows, 1):
        row["roi_rank"] = index
    return rows


def price_bucket(price: float) -> str:
    if price < 0.10: return "<$0.10"
    if price < 0.30: return "$0.10-0.30"
    if price < 0.50: return "$0.30-0.50"
    if price < 0.70: return "$0.50-0.70"
    return ">$0.70"


def edge_bucket(edge: float | None) -> str:
    if edge is None: return "unknown"
    if edge < 0: return "edge<0"
    if edge < 0.03: return "edge 0-0.03"
    if edge < 0.10: return "edge 0.03-0.10"
    return "edge>0.10"


def model_bucket(probability: float | None) -> str:
    if probability is None: return "unknown"
    if probability < 0.30: return "model<0.30"
    if probability < 0.40: return "model 0.30-0.40"
    if probability < 0.50: return "model 0.40-0.50"
    if probability < 0.60: return "model 0.50-0.60"
    return "model>0.60"


# ---------------------------------------------------------------------------
# Database and tick loading
# ---------------------------------------------------------------------------

def _read_only_connection(path: Path) -> sqlite3.Connection:
    # URI mode=ro is intentional: analysis must never create/migrate the DB.
    return sqlite3.connect(f"file:{path.resolve()}?mode=ro", uri=True)


def _load_ticks(conn: sqlite3.Connection) -> dict[str, list[dict]]:
    ticks: dict[str, list[dict]] = defaultdict(list)
    try:
        rows = conn.execute("SELECT ticker,ts,yes_bid,yes_ask,yes_mid,last_price FROM price_ticks ORDER BY ticker,ts,id")
        for ticker, ts, bid, ask, mid, last in rows:
            ticks[str(ticker)].append({"ts": _float(ts), "yes_bid": _float(bid), "yes_ask": _float(ask),
                                       "yes_mid": _float(mid), "last_price": _float(last)})
    except sqlite3.Error:
        pass
    return dict(ticks)


def _valid_mid(tick: dict) -> float | None:
    bid, ask, mid = tick.get("yes_bid"), tick.get("yes_ask"), tick.get("yes_mid")
    if bid is None or ask is None or mid is None:
        return None
    return mid if 0 < bid <= ask < 1 and 0 < mid < 1 else None


def _tick_fields(row: dict, ticks: list[dict], resolution: dict | None) -> dict:
    """Add entry/exit timing and valid-quote movement fields to a signal."""
    signal_ts = _float(row.get("ts")) or _float(row.get("created_at"))
    resolution_ts = epoch(resolution.get("detected_at")) if resolution else None
    series = sorted((t for t in ticks if t.get("ts") is not None), key=lambda t: t["ts"])
    before = [t for t in series if signal_ts is None or t["ts"] <= signal_ts]
    entry = before[-1] if before else (series[0] if series else None)
    after_entry = [t for t in series if signal_ts is None or t["ts"] >= signal_ts]
    if resolution_ts is not None:
        after_entry = [t for t in after_entry if t["ts"] <= resolution_ts]
    exit_tick = after_entry[-1] if after_entry else entry
    quotes = [(t["ts"], _valid_mid(t)) for t in after_entry]
    quotes = [(ts, price) for ts, price in quotes if price is not None]
    deltas = [abs(b[1] - a[1]) for a, b in zip(quotes, quotes[1:])]
    holding = (resolution_ts - signal_ts) / 3600 if resolution_ts is not None and signal_ts is not None else None
    return {
        "entry_tick_ts": iso_time(entry.get("ts")) if entry else "",
        "exit_tick_ts": iso_time(exit_tick.get("ts")) if exit_tick else "",
        "last_quote_price": quotes[-1][1] if quotes else None,
        "holding_hours": _round(holding, 5),
        "valid_quote_count": len(quotes),
        "large_move_10c_count": sum(delta >= 0.10 - 1e-9 for delta in deltas),
        "max_abs_move_10c": _round(max(deltas, default=0.0), 6),
    }


def load_inputs(db_path: Path, resolutions_path: Path | None, finals_path: Path | None,
                capture_dir: Path | None) -> dict:
    """Load all analysis inputs without writing to any of them."""
    conn = _read_only_connection(db_path)
    conn.row_factory = sqlite3.Row
    try:
        signals = [dict(r) for r in conn.execute(
            "SELECT s.*,m.category,m.league AS market_league,m.market_kind,m.source AS market_source,"
            "g.source AS game_source FROM signals s LEFT JOIN markets m ON m.ticker=s.ticker "
            "LEFT JOIN games g ON g.game_id=s.game_id ORDER BY s.id"
        )]
        gates: dict[int, dict[str, bool]] = defaultdict(dict)
        try:
            for signal_id, name, passed in conn.execute("SELECT signal_id,gate_name,passed FROM validation_gates"):
                gates[int(signal_id)][str(name).lower()] = bool(passed)
        except sqlite3.Error:
            pass
        for signal in signals:
            signal_gates = gates.get(int(signal.get("id") or 0), {})
            signal["gates"] = signal_gates
            signal["gates_passed"] = sum(signal_gates.values())
            signal["gates_total"] = len(signal_gates)
        trades = [dict(r) for r in conn.execute("SELECT * FROM trades ORDER BY id")]
        resolutions, conflicts, resolution_counts = load_resolutions(resolutions_path, conn)
        ticks = _load_ticks(conn)
    finally:
        conn.close()
    finals = load_official_finals(finals_path)
    capture, ticker_map = load_capture(capture_dir)
    wanted_tickers = {str(s.get("ticker") or "") for s in signals if s.get("ticker")}
    capture_matches, capture_match_meta = load_capture_matches(capture_dir, wanted_tickers)
    ticker_map.update(capture_matches)
    capture["matched_signal_tickers"] = len(capture_matches)
    capture["matched_run_ids"] = capture_match_meta["matched_run_ids"]
    capture["markets_sha256_by_run"] = capture_match_meta["markets_sha256_by_run"]
    for signal in signals:
        captured = ticker_map.get(str(signal.get("ticker") or ""))
        if captured:
            signal["capture_matched"] = True
            signal["category"] = captured.get("category") or signal.get("category") or "UNKNOWN"
            signal["league"] = captured.get("league") or signal.get("market_league") or "UNKNOWN"
            signal["market_kind"] = captured.get("market_kind") or signal.get("market_kind")
            signal["capture_status"] = captured.get("status")
        else:
            signal["capture_matched"] = False
            signal["category"] = signal.get("category") or "UNKNOWN"
            signal["league"] = signal.get("market_league") or "UNKNOWN"
    input_hashes = {
        "db_sha256": sha256_file(db_path),
        "resolutions_sha256": sha256_file(resolutions_path),
        "official_finals_sha256": sha256_file(finals_path),
        "capture_manifest_sha256": capture.get("manifest_sha256"),
        "capture_markets_sha256": capture.get("markets_sha256"),
        "capture_markets_sha256_by_run": capture.get("markets_sha256_by_run"),
        "method_version": METHOD_VERSION,
        "dedup_rule": DEDUP_RULE,
    }
    return {"signals": signals, "trades": trades, "resolutions": resolutions,
            "resolution_conflicts": conflicts, "resolution_source_counts": resolution_counts,
            "ticks": ticks, "official_finals": finals, "capture": capture,
            "input_hashes": input_hashes}


# ---------------------------------------------------------------------------
# Payload construction
# ---------------------------------------------------------------------------

def _enrich(row: dict, resolutions: dict, finals: list[dict], ticks: list[dict], fee_mode: str) -> dict:
    out = dict(row)
    resolution = resolutions.get(str(out.get("ticker") or ""))
    out["resolution"] = resolution
    out["resolution_result"] = resolution["result"] if resolution else None
    out["settlement_source"] = resolution["source"] if resolution else None
    out["settlement_ts"] = resolution["detected_at"] if resolution else ""
    out["official_crosscheck"] = official_crosscheck(str(out.get("ticker") or ""), resolution["result"], finals) if resolution else "unavailable"
    out.update(_tick_fields(out, ticks, resolution))
    invalid_leg = (
        not str(out.get("ticker") or "").strip()
        or _price(out) is None or _side(out) not in {"yes", "no"}
    )
    if resolution and out["official_crosscheck"] == "conflict":
        out["inclusion_status"] = "EXCLUDED_OFFICIAL_CONFLICT"
    elif invalid_leg:
        out["inclusion_status"] = "EXCLUDED_INVALID_PRICE_OR_SIDE"
    elif resolution:
        out.update(signal_economics(out, fee_mode))
        out["inclusion_status"] = "SETTLED"
    else:
        out["inclusion_status"] = "UNRESOLVED"
    out["price_bucket"] = price_bucket(_price(out)) if _price(out) is not None else "unknown"
    out["edge_bucket"] = edge_bucket(out.get("edge_prob"))
    out["model_bucket"] = model_bucket(_float(out.get("model_prob")))
    out["evidence_ts"] = out.get("settlement_ts") or iso_time(out.get("ts"))
    return out


def _demo_book(trades: list[dict]) -> dict:
    demo_trades = [t for t in trades if str(t.get("source") or "kalshi_demo").lower() == "kalshi_demo"]
    status_counts = Counter(str(t.get("status") or "UNKNOWN") for t in demo_trades)
    realized = [t for t in demo_trades if str(t.get("status") or "").lower() in {"closed", "settled"}
                and _float(t.get("pnl_usd")) is not None]
    rows = []
    for trade in realized:
        contracts = _float(trade.get("contracts")) or 0.0
        price = _float(trade.get("price_usd")) or 0.0
        cost = contracts * price
        pnl = float(trade["pnl_usd"])
        rows.append({**trade, "cost_usd": round(cost, 6), "recorded_roi_pct": round(100 * pnl / cost, 4) if cost else None,
                     "win": pnl > 0, "net_pc": pnl / contracts if contracts else None})
    def summary(name: str, values: list[dict]) -> dict:
        cost = sum(float(r["cost_usd"]) for r in values)
        pnl = sum(float(r["pnl_usd"]) for r in values)
        ordered = sorted(values, key=lambda r: (_float(r.get("settled_at")) or _float(r.get("placed_at")) or 0.0, r.get("id") or 0))
        cumulative = peak = drawdown = 0.0
        for row in ordered:
            cumulative += float(row["pnl_usd"])
            peak = max(peak, cumulative)
            drawdown = max(drawdown, peak - cumulative)
        return {"group": name, "n_recorded_exits": len(values), "cost_usd": round(cost, 6),
                "recorded_pnl_usd": round(pnl, 6), "recorded_roi_pct": round(100 * pnl / cost, 4) if cost else None,
                "max_drawdown_usd": round(drawdown, 6), "rows": values}
    by_strategy: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_strategy[str(row.get("strategy_id") or "UNKNOWN")].append(row)
    return {"overall": summary("Recorded demo exits", rows) if rows else {"n_recorded_exits": 0},
            "by_strategy": [summary(name, values) for name, values in sorted(by_strategy.items())],
            "status_counts": dict(sorted(status_counts.items())),
            "note": "Recorded demo exits only; resting/executed rows are exposure, not realized ROI. Never added to signal replay."}


def build_payload(loaded: dict, *, fee_mode: str = "taker-estimate") -> dict:
    signals = loaded["signals"]
    resolutions = loaded["resolutions"]
    finals = loaded["official_finals"]
    ticks = loaded["ticks"]
    non_synthetic = [r for r in signals if not _synthetic(r)]
    synthetic_count = len(signals) - len(non_synthetic)
    demo_signals = [r for r in non_synthetic if _demo_source(r)]
    non_demo_signals = [r for r in non_synthetic if not _demo_source(r)]
    enriched = [_enrich(r, resolutions, finals, ticks.get(str(r.get("ticker") or ""), []), fee_mode) for r in demo_signals]
    resolution_conflict_tickers = {str(c.get("ticker") or "") for c in loaded["resolution_conflicts"]}
    for row in enriched:
        if str(row.get("ticker") or "") in resolution_conflict_tickers:
            row["inclusion_status"] = "EXCLUDED_RESOLUTION_CONFLICT"
    settled_raw = [r for r in enriched if r["inclusion_status"] == "SETTLED"]
    settled, settled_duplicates = _dedup(settled_raw)
    # Attach metadata to the raw rows first; the kept rows are the same dict
    # objects, so their raw/duplicate id lists survive deduplication.
    _attach_raw_ids(settled_raw)
    settled_keys = {_key(r) for r in settled}
    # An unresolved re-emission of a settled leg is still retained in the
    # lossless audit, but cannot be counted as an additional settled leg.
    cross_status_duplicates = [
        r for r in enriched
        if r["inclusion_status"] == "UNRESOLVED" and _key(r) in settled_keys
    ]
    unresolved_candidates = [
        r for r in enriched
        if r["inclusion_status"] == "UNRESOLVED" and _key(r) not in settled_keys
    ]
    unresolved, unresolved_duplicates = _dedup(unresolved_candidates)
    _attach_raw_ids(unresolved_candidates)
    settled_duplicate_audit = _duplicate_audit_rows(
        settled_duplicates + cross_status_duplicates, settled, "DUPLICATE_SETTLED"
    )
    unresolved_duplicate_audit = _duplicate_audit_rows(
        unresolved_duplicates, unresolved, "DUPLICATE_UNRESOLVED"
    )
    synthetic_audit = [_excluded_audit_row(r, "EXCLUDED_SYNTHETIC") for r in signals if _synthetic(r)]
    non_demo_audit = [_excluded_audit_row(r, "EXCLUDED_NON_DEMO") for r in non_demo_signals]
    # Enrichment adds economics only to settled rows.  Duplicate and excluded
    # rows remain visible in the CSV, but never enter a ranking aggregate.
    settled.sort(key=lambda r: (-float(r["roi_net_pct"]), int(r.get("id") or 0)))
    unresolved.sort(key=_time_key)
    excluded = [r for r in enriched if str(r["inclusion_status"]).startswith("EXCLUDED_")]
    excluded.sort(key=_time_key)
    settled_duplicate_audit.sort(key=_time_key)
    unresolved_duplicate_audit.sort(key=_time_key)
    synthetic_audit.sort(key=_time_key)
    non_demo_audit.sort(key=_time_key)
    all_signals = (settled + unresolved + settled_duplicate_audit + unresolved_duplicate_audit
                   + excluded + synthetic_audit + non_demo_audit)
    for index, row in enumerate(settled, 1):
        row["roi_rank_by_roi"] = index
    for row in (unresolved + settled_duplicate_audit + unresolved_duplicate_audit + excluded
                + synthetic_audit + non_demo_audit):
        row["roi_rank_by_roi"] = None
    audit_ids = [int(row.get("id") or 0) for row in all_signals]
    if len(audit_ids) != len(signals) or len(set(audit_ids)) != len(audit_ids):
        raise ValueError("internal ROI audit is not lossless: every input signal must appear exactly once")

    groups: dict[str, dict[str, list[dict]]] = {
        "by_strategy": defaultdict(list), "by_decision": defaultdict(list),
        "by_category": defaultdict(list), "by_league": defaultdict(list),
        "by_gates_passed": defaultdict(list), "by_price_bucket": defaultdict(list),
        "by_edge_bucket": defaultdict(list), "by_model_bucket": defaultdict(list),
    }
    for row in settled:
        groups["by_strategy"][str(row.get("strategy_id") or "UNKNOWN")].append(row)
        groups["by_decision"][str(row.get("decision") or "UNKNOWN")].append(row)
        groups["by_category"][str(row.get("category") or "UNKNOWN")].append(row)
        groups["by_league"][str(row.get("league") or "UNKNOWN")].append(row)
        groups["by_gates_passed"][f"{row['gates_passed']} of {row['gates_total'] or 10}"].append(row)
        groups["by_price_bucket"][row["price_bucket"]].append(row)
        groups["by_edge_bucket"][row["edge_bucket"]].append(row)
        groups["by_model_bucket"][row["model_bucket"]].append(row)
    rankings = {name: rank_groups(values) for name, values in groups.items()}
    # Natural bucket order for readability; each row retains its ROI rank.
    for dimension, order in (("by_price_bucket", PRICE_BUCKET_ORDER),):
        by_name = {r["group"]: r for r in rankings[dimension]}
        rankings[dimension] = [by_name[name] for name in order if name in by_name]
    rankings["by_gates_passed"].sort(key=lambda r: int(r["group"].split(" ")[0]))

    baselines = {
        "ALL_deduped": summarize_group("ALL deduplicated settled signals (1 contract each)", settled),
        "STORED_BET_deduped": summarize_group("Stored BET signals (as emitted)", [r for r in settled if r.get("decision") == "BET"]),
        "STORED_REJECT_as_bets": summarize_group("Stored REJECT signals, counterfactual had-they-been-bet", [r for r in settled if r.get("decision") != "BET"]),
    }
    # A descriptive gate-count sweep; no gate is changed or emitted.
    gate_sweep = []
    for k in range(11):
        subset = [r for r in settled if int(r["gates_passed"]) >= k]
        item = summarize_group(f">={k} gates passed", subset)
        item["required_passes_research_only"] = k
        item["hard_gates_changed"] = False
        gate_sweep.append(item)

    coverage = {
        "signals_total": len(signals),
        "synthetic_excluded": synthetic_count,
        "non_synthetic_signals": len(non_synthetic),
        "demo_signal_rows": len(demo_signals),
        "non_demo_excluded": len(non_demo_signals),
        "resolved_raw_signals": len(settled_raw),
        "settled_deduped_signals": len(settled),
        "duplicate_settled_signals_removed": len(settled_raw) - len(settled),
        "unresolved_raw_signals": sum(r["inclusion_status"] == "UNRESOLVED" for r in enriched),
        "unresolved_deduped_signals": len(unresolved),
        "unresolved_duplicates_removed": len(unresolved_duplicates),
        "cross_status_duplicates_retained_for_audit": len(cross_status_duplicates),
        "audit_rows": len(all_signals),
        "audit_unique_signal_ids": len(set(audit_ids)),
        "audit_complete": len(all_signals) == len(signals) and len(set(audit_ids)) == len(signals),
        "excluded_official_conflicts": sum(r["inclusion_status"] == "EXCLUDED_OFFICIAL_CONFLICT" for r in enriched),
        "excluded_resolution_conflicts": sum(r["inclusion_status"] == "EXCLUDED_RESOLUTION_CONFLICT" for r in enriched),
        "excluded_invalid_price_or_side": sum(r["inclusion_status"] == "EXCLUDED_INVALID_PRICE_OR_SIDE" for r in enriched),
        "distinct_games_settled_deduped": len({r.get("game_id") for r in settled if r.get("game_id")}),
        "distinct_tickers_settled_deduped": len({r.get("ticker") for r in settled if r.get("ticker")}),
        "capture_matched_signals": sum(bool(r.get("capture_matched")) for r in demo_signals),
    }
    coverage["settled_share_of_non_synthetic_raw"] = round(len(settled_raw) / len(non_synthetic), 5) if non_synthetic else None
    coverage["settled_share_of_demo_raw"] = round(len(settled_raw) / len(demo_signals), 5) if demo_signals else None
    warnings = [
        "ROI is for the settled subset only; unresolved signals are not assumed to be losses or wins.",
        "One-contract replay measures signal quality, not the canonical stake ladder or actual order fills.",
        "Taker fees are estimates from the published formula, not fill-receipt accounting; gross ROI is also shown.",
        "Both legs of a game can be correlated; distinct-game counts are shown beside every group.",
        "REJECT-as-bets is counterfactual research, not a claim that a rejected order was placed.",
    ]
    if coverage["duplicate_settled_signals_removed"]:
        warnings.append(f"Removed {coverage['duplicate_settled_signals_removed']} duplicate settled re-emissions using {DEDUP_RULE}.")
    if baselines["ALL_deduped"]["confidence"] != "RANKED":
        warnings.append("Overall evidence is below the RANKED threshold; no strategy is promoted by this report.")
    if any(r.get("official_crosscheck") == "conflict" for r in enriched):
        warnings.append("Official-final/Kalshi conflicts were excluded rather than silently settled.")
    if resolution_conflict_tickers:
        warnings.append(f"Excluded {len(resolution_conflict_tickers)} ticker(s) with conflicting finalized resolutions.")
    if non_demo_signals:
        warnings.append(f"Excluded {len(non_demo_signals)} non-demo signal row(s); demo-only replay is enforced.")

    dependence = dependence_diagnostics(settled)
    if dependence["multi_leg_games"]:
        warnings.append(
            f"Same-game dependence: {dependence['multi_leg_games']} multi-leg game(s); "
            f"{dependence['opposite_outcome_pairs']}/{dependence['paired_leg_combinations']} leg pairs have opposite outcomes. "
            "Do not treat legs as independent samples."
        )
    warnings.append("Model-implied EV, mark-to-market/paper research rows, and synthetic outcomes are not settled replay ROI.")

    input_hashes = dict(loaded["input_hashes"])
    input_hashes["fee_mode"] = fee_mode
    payload = {
        "schema_version": 1,
        "session": SESSION,
        "method": {
            "version": METHOD_VERSION,
            "dedup_rule": DEDUP_RULE,
            "economics": "one contract per deduplicated settled signal at stored price, held to finalized Kalshi result",
            "fee_mode": fee_mode,
            "fee_source": ("savehumanity.kalshi_fees__sh22b68fa5.taker_fee_usd; published taker schedule estimate"
                           if fee_mode == "taker-estimate" else "disabled by --fee-mode none; gross and net are identical"),
            "settlement": "finalized Kalshi JSONL/DB resolution; official ESPN finals are cross-check only; conflicts excluded",
            "separation": "model-implied EV, mark-to-market/paper research rows, and synthetic outcomes are not settled replay ROI; recorded demo exits are separate",
            "minimum_ranked": {"deduped_signals": MIN_RANKED_N, "distinct_games": MIN_RANKED_GAMES},
            "gate_sweep": "descriptive thresholds only; no strategy or hard-gate rule changed",
        },
        "inputs": input_hashes,
        "coverage": coverage,
        "baselines": baselines,
        "rankings": rankings,
        "gate_sweep_research_only": gate_sweep,
        "dependence_diagnostics": dependence,
        "actual_demo_book": _demo_book(loaded["trades"]),
        "capture_inventory": loaded["capture"],
        "resolution_source_counts": loaded["resolution_source_counts"],
        "resolution_conflicts": loaded["resolution_conflicts"],
        "duplicates": [
            {"kept_signal_id": r.get("id"), "ticker": r.get("ticker"), "side": _side(r),
             "strategy_id": r.get("strategy_id"), "duplicate_signal_ids": r.get("duplicate_signal_ids", []),
             "duplicate_status": "SETTLED" if r in settled else "UNRESOLVED"}
            for r in settled + unresolved if r.get("duplicate_signal_ids")
        ],
        "signals": all_signals,
        "warnings": warnings,
    }
    payload["inputs"]["inputs_sha256"] = canonical_hash(input_hashes)
    payload["payload_sha256"] = payload_hash(payload)
    return payload


# ---------------------------------------------------------------------------
# Deterministic renderers and verification
# ---------------------------------------------------------------------------

def _pct(value: Any, digits: int = 2) -> str:
    return "—" if value is None else f"{float(value):+.{digits}f}%"


def _money(value: Any) -> str:
    return "—" if value is None else f"${float(value):+.2f}"


def _num(value: Any, digits: int = 3) -> str:
    return "—" if value is None else f"{float(value):.{digits}f}"


def _group_table(rows: list[dict], label: str) -> list[str]:
    lines = [f"| {label} | Evidence | Settled raw/dedup | Games | Win rate [95% CI] | Net $ (1c) | ROI net | Max DD $ | p (normal) |",
             "|---|---|---:|---:|---|---:|---:|---:|---:|"]
    for row in rows[:20]:
        ci = row["win_rate_ci95"]
        ci_text = f"{_num(row['win_rate'] * 100, 1)}% [{100 * (ci[0] or 0):.1f}, {100 * (ci[1] or 0):.1f}]" if row["win_rate"] is not None else "—"
        lines.append(f"| {row['group']} | {row['confidence']} | {row['n_signals_raw']}/{row['n_settled_deduped']} | {row['n_games']} | {ci_text} | {_money(row['net_usd_1contract_each'])} | {_pct(row['roi_net_pct'])} | {_num(row['max_drawdown_usd_1c'], 2)} | {_num(row['p_value_normal_approx'], 4)} |")
    if not rows:
        lines.append("| — | NO_EVIDENCE | 0/0 | 0 | — | — | — | — | — |")
    return lines


def render_markdown(payload: dict) -> str:
    all_row = payload["baselines"]["ALL_deduped"]
    demo = payload["actual_demo_book"]["overall"]
    dependence = payload["dependence_diagnostics"]
    if payload["method"]["fee_mode"] == "taker-estimate":
        fee_rule = ("net PnL subtracts the estimated taker fee `ceil_to_0.0001(0.07 × price × (1 - price))`. "
                    "There is no settlement fee.")
    else:
        fee_rule = "fees are disabled by --fee-mode none, so gross and net PnL are identical."
    lines = [
        "# ROI RANKING — Kalshi 4.0 (1191d303)",
        "",
        "> **Reproduce:** `python -m savehumanity.roi_ranking__1191d303`",
        "> **Verify committed outputs:** `python -m savehumanity.roi_ranking__1191d303 --verify`",
        "> Settled-outcome replay ROI is shown only for deduplicated signals with finalized Kalshi outcomes. Model EV, unresolved signals, and recorded demo exits are separate views; none is silently blended.",
        "",
        "## Headline",
        "",
        f"- Deduplicated settled signals: **{all_row['n_settled_deduped']}** from **{all_row['n_signals_raw']}** raw rows and **{all_row['n_games']}** distinct games.",
        f"- Overall one-contract net ROI: **{_pct(all_row['roi_net_pct'])}** on **{_money(all_row['cost_usd_1contract_each'])}** staked; gross ROI **{_pct(all_row['roi_gross_pct'])}**.",
        f"- Evidence tier: **{all_row['confidence']}**; no strategy is promoted by this report.",
        f"- Recorded demo exits (separate book): **{demo.get('n_recorded_exits', 0)}**, recorded PnL **{_money(demo.get('recorded_pnl_usd'))}**, ROI **{_pct(demo.get('recorded_roi_pct'))}**.",
        f"- Payload SHA-256: `{payload['payload_sha256']}`.",
        "",
        "## Method and reading rules",
        "",
        "- **Dedup:** earliest timestamp, then lowest id, per `(ticker, side, strategy_id)`; re-emissions are listed in JSON.",
        f"- **Economics:** one contract at the stored held-side price. Gross PnL is payoff minus cost; {fee_rule} ROI is PnL divided by money staked.",
        "- **Outcomes:** finalized Kalshi JSONL/DB resolutions. Official ESPN finals only cross-check; conflicts are excluded. Seed/synthetic rows are excluded.",
        "- **Separation:** model-implied EV and mark-to-market/paper research rows are not settled replay ROI. Recorded demo exits are shown separately below.",
        "- **Evidence tiers:** RANKED requires at least 30 deduplicated signals across 15 distinct games; PROVISIONAL/MICRO groups sort below RANKED groups. Small-sample ROI is not an edge.",
        "- **Statistics:** Wilson 95% win-rate intervals, normal-approximation t/p, and a Poisson-binomial breakeven diagnostic are included in JSON. Drawdown is peak-to-trough cumulative net PnL.",
        "- **Gate sweep:** descriptive thresholds only. No frozen strategy, validation gate, settlement rule, or order path is changed.",
        "",
        "## Strategy leaderboard — settled-outcome one-contract replay",
        "",
        *_group_table(payload["rankings"]["by_strategy"], "Strategy"),
        "",
        "### Per-signal audit ranking (exploratory; not independent evidence of edge)",
        "",
        "The complete ranking is in the CSV. Individual binary-contract ROI is mostly win/loss luck; use the group tiers above for decisions.",
        "",
        "| Rank | Signal | Ticker | Side / decision | Price | Result | Net ROI | Gates |",
        "|---:|---:|---|---|---:|---|---:|---:|",
    ]
    per_signal = sorted(
        (row for row in payload["signals"] if row.get("inclusion_status") == "SETTLED"),
        key=lambda row: int(row["roi_rank_by_roi"]),
    )
    for row in per_signal[:10]:
        lines.append(
            f"| {row['roi_rank_by_roi']} | {row.get('id')} | `{row.get('ticker')}` | "
            f"{row.get('side')} / {row.get('decision')} | {_num(row.get('price_usd'), 2)} | "
            f"{row.get('resolution_result')} | {_pct(row.get('roi_net_pct'))} | "
            f"{row.get('gates_passed')}/{row.get('gates_total')} |"
        )
    lines += [
        "",
        "### Stored decision (counterfactual for REJECT)",
        "",
        *_group_table(payload["rankings"]["by_decision"], "Decision"),
        "",
        "## Category, league, gate count, and price bands",
        "",
        "### Category",
        "", *_group_table(payload["rankings"]["by_category"], "Category"),
        "", "### League", "", *_group_table(payload["rankings"]["by_league"], "League"),
        "", "### Gates passed (natural order)", "", *_group_table(payload["rankings"]["by_gates_passed"], "Gates"),
        "", "### Entry price", "", *_group_table(payload["rankings"]["by_price_bucket"], "Price"),
        "", "### Research-only gate threshold sweep",
        "", "These rows filter the same deduplicated settled evidence by stored pass count. They do not emit or promote a configuration.",
        "", "| Threshold | Evidence | Raw/dedup | Games | Net $ | ROI net | Both halves positive |", "|---|---|---:|---:|---:|---:|---|",
    ]
    for row in payload["gate_sweep_research_only"]:
        lines.append(f"| {row['required_passes_research_only']} | {row['confidence']} | {row['n_signals_raw']}/{row['n_settled_deduped']} | {row['n_games']} | {_money(row['net_usd_1contract_each'])} | {_pct(row['roi_net_pct'])} | {row['stable_both_halves']} |")
    lines += [
        "",
        "## Same-game dependence audit",
        "",
        f"- **{dependence['multi_leg_games']}** multi-leg game(s); **{dependence['two_leg_games']}** have exactly two settled legs.",
        f"- **{dependence['opposite_outcome_pairs']}/{dependence['paired_leg_combinations']}** leg pairs have opposite outcomes; canonical ticker-pair win correlation: **{dependence['canonical_ticker_pair_win_correlation']}**.",
        "- These are dependent observations, not independent bets. The diagnostic does not change the replay or apply an independence correction.",
        "",
        "| Game | Legs | Wins | Net $ (1c) | Opposite pairs |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in dependence["games"]:
        lines.append(f"| `{row['game_id']}` | {row['n_legs']} | {row['wins']} | {_money(row['net_usd_1contract_each'])} | {row['opposite_outcome_pairs']}/{row['total_pairs']} |")
    if not dependence["games"]:
        lines.append("| — | 0 | 0 | — | — |")
    lines += [
        "",
        "## Recorded demo exits — never added to replay",
        "",
        "| Strategy | Recorded exits | Cost $ | Recorded PnL $ | Recorded ROI | Max DD $ |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in payload["actual_demo_book"]["by_strategy"]:
        lines.append(f"| {row['group']} | {row['n_recorded_exits']} | {_num(row['cost_usd'], 2)} | {_money(row['recorded_pnl_usd'])} | {_pct(row['recorded_roi_pct'])} | {_num(row['max_drawdown_usd'], 2)} |")
    if not payload["actual_demo_book"]["by_strategy"]:
        lines.append("| — | 0 | — | — | — | — |")
    lines += [
        "",
        "Status counts (including open exposure): `" + json.dumps(payload["actual_demo_book"]["status_counts"], sort_keys=True) + "`.",
        "",
        "## Capture-pack category inventory",
        "",
        "This is data coverage, not proof of profitability. ESPN events remain Tier B and are not used as official settlement substitutes.",
        "",
    ]
    capture = payload["capture_inventory"]
    if capture.get("available"):
        lines.append(f"Run `{capture.get('run_id')}`; `kalshi_complete={str(capture.get('kalshi_complete')).lower()}`; indexed runs `{capture.get('indexed_runs')}`; matched signal tickers `{capture.get('matched_signal_tickers', 0)}`.")
        lines.append("")
    else:
        lines.append("No capture manifest is available at the configured capture directory.")
        lines.append("")
    lines += ["| Category | Markets | Usable quotes | Settled | YES | NO |", "|---|---:|---:|---:|---:|---:|"]
    if capture.get("available"):
        for row in capture.get("categories", []):
            lines.append(f"| {row['category']} | {row['markets']} | {row['usable_quotes']} | {row['settled']} | {row['resolved_yes']} | {row['resolved_no']} |")
    lines += [
        "",
        "## Reproducibility and limitations",
        "",
        "```bash",
        "python -m savehumanity.roi_ranking__1191d303",
        "python -m savehumanity.roi_ranking__1191d303 --verify",
        "```",
        "",
        "- Research trail: [capture trade analysis](KALSHI40_1191D303_TRADE_ANALYSIS.md), "
        "[session suggestions](../SUGGESTIONS_AND_CHANGES__1191d303.md), "
        "[limitations](../LIMITATIONS_AND_FLAGGED_REVIEW__1191d303.md), and "
        "[master links](../SUPREME_MASTER_RESEARCH_LINKS__1191d303.md).",
        "- CSV inclusion statuses distinguish kept settled legs, marked duplicates, unresolved rows, and exclusions; every input signal is retained exactly once.",
        f"- Input SHA-256 bundle: `{payload['inputs']['inputs_sha256']}`.",
        f"- DB SHA-256: `{payload['inputs'].get('db_sha256')}`.",
        f"- Resolution archive SHA-256: `{payload['inputs'].get('resolutions_sha256')}`.",
        f"- Official-finals SHA-256: `{payload['inputs'].get('official_finals_sha256')}`.",
        "- Per-signal audit rows, including unresolved opportunities, entry/exit tick timing, valid-quote movements, and raw/dedup counts: `reports/roi_signals__1191d303.csv`.",
        "- Machine-readable payload and input hashes: `reports/roi_ranking__1191d303.json`.",
        "- Optional permanent history: `data/roi_ranking_history__1191d303.jsonl` (one row per distinct payload hash).",
        "",
        "### Warnings",
        "",
    ]
    lines += [f"- {warning}" for warning in payload["warnings"]]
    lines.append("")
    return "\n".join(lines)


CSV_FIELDS = [
    "roi_rank_by_roi", "inclusion_status", "signal_id", "ts", "ticker", "side", "strategy_id",
    "decision", "game_id", "category", "league", "gates_passed", "gates_total", "price_usd",
    "model_prob", "market_prob", "claimed_ev_pc", "resolution_result", "win", "cost_usd",
    "gross_pc", "fee_pc", "net_pc", "roi_gross_pct", "roi_net_pct", "settlement_source",
    "settlement_ts", "official_crosscheck", "entry_tick_ts", "exit_tick_ts", "holding_hours",
    "last_quote_price", "large_move_10c_count", "max_abs_move_10c", "raw_count", "duplicate_of_signal_id",
    "duplicate_signal_ids",
]


def render_csv(payload: dict) -> str:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=CSV_FIELDS, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    for row in payload["signals"]:
        record = {key: row.get(key) for key in CSV_FIELDS}
        record["signal_id"] = row.get("id")
        record["ts"] = iso_time(row.get("ts"))
        record["duplicate_signal_ids"] = json.dumps(row.get("duplicate_signal_ids") or [], separators=(",", ":"))
        writer.writerow(record)
    return output.getvalue()


def write_outputs(payload: dict, out_md: Path, out_json: Path, out_csv: Path, *, generated_at: str | None = None) -> dict:
    markdown = render_markdown(payload)
    csv_text = render_csv(payload)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(markdown, encoding="utf-8")
    out_csv.write_text(csv_text, encoding="utf-8")
    document = {
        "generated_at": generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "payload_sha256": payload["payload_sha256"],
        "artifacts": {"markdown_sha256": hashlib.sha256(markdown.encode()).hexdigest(),
                      "csv_sha256": hashlib.sha256(csv_text.encode()).hexdigest()},
        "payload": payload,
    }
    out_json.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return document


def verify_outputs(payload: dict, out_md: Path, out_json: Path, out_csv: Path) -> list[str]:
    errors: list[str] = []
    if not out_json.is_file():
        return [f"missing committed JSON: {out_json}"]
    try:
        committed = json.loads(out_json.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        return [f"cannot parse committed JSON: {exc}"]
    if committed.get("payload") != payload:
        errors.append("payload differs from current read-only inputs")
    if committed.get("payload_sha256") != payload["payload_sha256"]:
        errors.append("payload_sha256 differs from recomputed hash")
    if payload_hash(committed.get("payload") or {}) != payload["payload_sha256"]:
        errors.append("committed payload content does not match its stored hash")
    markdown = render_markdown(payload)
    csv_text = render_csv(payload)
    if not out_md.is_file() or out_md.read_text(encoding="utf-8") != markdown:
        errors.append("Markdown differs from deterministic rendering")
    if not out_csv.is_file() or out_csv.read_text(encoding="utf-8") != csv_text:
        errors.append("CSV differs from deterministic rendering")
    artifacts = committed.get("artifacts") or {}
    if artifacts.get("markdown_sha256") != hashlib.sha256(markdown.encode()).hexdigest():
        errors.append("Markdown artifact hash mismatch")
    if artifacts.get("csv_sha256") != hashlib.sha256(csv_text.encode()).hexdigest():
        errors.append("CSV artifact hash mismatch")
    return errors


def record_history(payload: dict, path: Path, generated_at: str) -> bool:
    """Append one immutable snapshot per distinct payload hash; return if added."""
    overall = payload["baselines"]["ALL_deduped"]
    entry = {
        "history_schema_version": 2,
        "generated_at": generated_at,
        "payload_sha256": payload["payload_sha256"],
        "payload": payload,
        "inputs_sha256": payload["inputs"]["inputs_sha256"],
        "settled_deduped": overall["n_settled_deduped"],
        "distinct_games": overall["n_games"],
        "roi_net_pct": overall["roi_net_pct"],
        "net_usd_1contract_each": overall["net_usd_1contract_each"],
        "confidence": overall["confidence"],
        "top_strategies": [
            {"group": row["group"], "roi_net_pct": row["roi_net_pct"], "confidence": row["confidence"]}
            for row in payload["rankings"]["by_strategy"][:5]
        ],
    }
    existing_hashes = set()
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                existing_hashes.add(json.loads(line).get("payload_sha256"))
            except json.JSONDecodeError:
                continue
    if entry["payload_sha256"] in existing_hashes:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")
    return True


def _summary_line(payload: dict) -> str:
    row = payload["baselines"]["ALL_deduped"]
    return (f"ROI ranking: {row['n_settled_deduped']} deduped settled signals "
            f"({row['n_games']} games), net ROI {_pct(row['roi_net_pct'])}, "
            f"tier {row['confidence']}, payload_sha256={payload['payload_sha256'][:16]}…")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--resolutions", default=str(DEFAULT_RESOLUTIONS))
    parser.add_argument("--finals", default=str(DEFAULT_FINALS))
    parser.add_argument("--capture-dir", default=str(DEFAULT_CAPTURE))
    parser.add_argument("--fee-mode", choices=("taker-estimate", "none"), default="taker-estimate")
    parser.add_argument("--out-md", default=str(DEFAULT_OUT_MD))
    parser.add_argument("--out-json", default=str(DEFAULT_OUT_JSON))
    parser.add_argument("--out-csv", default=str(DEFAULT_OUT_CSV))
    parser.add_argument("--history", default=str(DEFAULT_HISTORY))
    parser.add_argument("--record-history", action="store_true")
    parser.add_argument("--verify", action="store_true", help="recompute and compare; write nothing")
    args = parser.parse_args(argv)
    db_path = Path(args.db)
    if not db_path.is_file():
        print(f"ERROR: DB not found: {db_path}", file=sys.stderr)
        return 2
    resolutions_path = Path(args.resolutions) if args.resolutions.lower() != "none" else None
    finals_path = Path(args.finals) if args.finals.lower() != "none" else None
    capture_dir = Path(args.capture_dir) if args.capture_dir.lower() != "none" else None
    loaded = load_inputs(db_path, resolutions_path, finals_path, capture_dir)
    payload = build_payload(loaded, fee_mode=args.fee_mode)
    out_md, out_json, out_csv = Path(args.out_md), Path(args.out_json), Path(args.out_csv)
    if args.verify:
        errors = verify_outputs(payload, out_md, out_json, out_csv)
        if errors:
            for error in errors:
                print(f"VERIFY FAIL: {error}", file=sys.stderr)
            return 1
        print(f"VERIFY OK: {_summary_line(payload)}")
        return 0
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_outputs(payload, out_md, out_json, out_csv, generated_at=generated_at)
    if args.record_history:
        record_history(payload, Path(args.history), generated_at)
    print(_summary_line(payload))
    print(f"Wrote {out_md}, {out_json}, {out_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
