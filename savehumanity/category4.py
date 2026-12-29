"""Read-only Kalshi DEMO category provenance and settlement expansion.

This module deliberately uses only unsigned ``GET /markets/{ticker}`` calls
through :class:`savehumanity.kalshi_client.KalshiClient`.  It does not read
API credentials, does not call portfolio/order endpoints, and cannot place an
order.  Public DEMO market payloads are evidence, not permission to trade.

The collector upgrades archived resolution observations only when the official
DEMO payload agrees with the archived YES/NO result and contains a finalized
status, settlement timestamp, settlement value, and primary settlement rules.
Every input row is retained in an audit artifact, including network failures,
conflicts, and incomplete evidence.  A finalized DEMO settlement is verified as
an exchange outcome; no independent weather/index measurement is claimed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable
from urllib.parse import quote

from .config import Config, categorize_series
from .ids import unique_filename
from .kalshi_client import KalshiClient, KalshiError
from .strategy_lab.data import file_sha256, load_quotes, parse_timestamp


DEMO_PUBLIC_BASE = "https://demo-api.kalshi.co/trade-api/v2"
DEFAULT_INPUT = Path("data/sh8b3f2a9c_74c494d2_resolutions.jsonl")
DEFAULT_PRIOR = Path("data/strategy_lab/verified_resolutions.jsonl")
DEFAULT_ARCHIVE = Path("data/sh8b3f2a9c_8753329b_time_price__full_archive__50f58bf3d28d.jsonl.gz")
DEFAULT_OUT = Path("data/category4")
TICKER_RE = re.compile(r"^[A-Z0-9][A-Z0-9._-]*$")
VERIFIED_STATUSES = {"verified", "verified_exchange"}
FINAL_STATUSES = {"finalized", "determined"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            value = json.loads(line)
            if isinstance(value, dict):
                rows.append(value)
    return rows


def write_jsonl(path: str | Path, rows: Iterable[dict[str, Any]]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                      for row in rows).encode("utf-8")
    path.write_bytes(payload)
    return path


def write_json(path: str | Path, value: Any) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return path


def artifact_path(directory: str | Path, logical_name: str, payload: bytes, ext: str) -> Path:
    """Content-addressed, Windows-safe artifact name."""
    return Path(directory) / unique_filename(logical_name, payload, ext)


def _number(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def _source_url(ticker: str) -> str:
    return f"{DEMO_PUBLIC_BASE}/markets/{quote(ticker, safe='')}"


def category_for_ticker(ticker: str) -> str:
    return categorize_series(ticker, Config())


def _verified_exchange_row(row: dict[str, Any]) -> bool:
    """Recognize evidence already present without making another request.

    Independently reviewed sports rows use ``verification.verified_at`` rather
    than a separate settlement field, so both evidence shapes are accepted.
    """
    verification = row.get("verification") or {}
    verified_at = verification.get("verified_at") or row.get("settlement_ts")
    source_url = verification.get("source_url") or row.get("source_url")
    return bool(
        str(row.get("verification_status") or "").lower() in VERIFIED_STATUSES
        and str(row.get("status") or "").lower() in FINAL_STATUSES
        and str(row.get("result") or row.get("resolved_yes_no") or "").lower() in {"yes", "no"}
        and parse_timestamp(verified_at)
        and str(source_url or "").startswith("https://")
    )


def verify_market_payload(original: dict[str, Any], market: dict[str, Any], *,
                          source_url: str | None = None, retrieved_at: str | None = None) -> tuple[dict[str, Any], str]:
    """Return an audited row and a fail-closed verification reason.

    The function never mutates the archived input.  In particular, a price is
    never converted into a YES/NO result.  The official result and its
    settlement value must agree with one another and with the archived result.
    """
    row = dict(original)
    ticker = str(row.get("ticker") or "")
    market = market if isinstance(market, dict) else {}
    official = market.get("market") if isinstance(market.get("market"), dict) else market
    source_url = source_url or _source_url(ticker)
    retrieved_at = retrieved_at or utc_now()
    row["source_url"] = source_url
    row["retrieved_at"] = retrieved_at
    row["verification_status"] = "unverified"
    row["verification"] = {}
    row["collection_error"] = None

    if not ticker or official.get("ticker") != ticker:
        return row, "official_ticker_mismatch"
    if not source_url.startswith(DEMO_PUBLIC_BASE + "/markets/"):
        return row, "non_demo_source_url"
    archived_result = str(row.get("result") or row.get("resolved_yes_no") or "").lower()
    official_result = str(official.get("result") or "").lower()
    status = str(official.get("status") or "").lower()
    if archived_result not in {"yes", "no"} or official_result not in {"yes", "no"}:
        return row, "invalid_yes_no_result"
    if archived_result != official_result:
        return row, "archived_official_result_conflict"
    if status not in FINAL_STATUSES:
        return row, "official_status_not_final"
    settlement_ts = official.get("settlement_ts")
    if not settlement_ts or parse_timestamp(settlement_ts) is None:
        return row, "missing_settlement_timestamp"
    settlement_value = _number(official.get("settlement_value_dollars"))
    expected_value = 1.0 if official_result == "yes" else 0.0
    if settlement_value is None or settlement_value != expected_value:
        return row, "settlement_value_result_mismatch"
    rules = str(official.get("rules_primary") or "").strip()
    if not rules:
        return row, "missing_primary_settlement_rules"

    # Preserve the original observation cutoff for point-in-time replay.  The
    # official settlement timestamp is separate and is never used to create a
    # later entry opportunity.
    row.update({
        "status": status,
        "result": official_result,
        "resolved_yes_no": official_result,
        "title": str(official.get("title") or row.get("title") or ""),
        "settlement_ts": settlement_ts,
        "settlement_value_dollars": official.get("settlement_value_dollars"),
        "expiration_value": official.get("expiration_value"),
        "floor_strike": official.get("floor_strike"),
        "cap_strike": official.get("cap_strike"),
        "strike_type": official.get("strike_type"),
        "rules_primary": rules,
        "rules_secondary": official.get("rules_secondary"),
        "source": "kalshi_demo_public_get",
        "verification_status": "verified_exchange",
        "verification_reason": "verified_demo_exchange_payload",
    })
    payload_for_hash = json.dumps(official, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    row["verification"] = {
        "method": "demo_exchange_finalized_payload_with_settlement_timestamp",
        "source_kind": "kalshi_demo_public_market_get",
        "source_url": source_url,
        "verified_at": settlement_ts,
        "retrieved_at": retrieved_at,
        "payload_sha256": hashlib.sha256(payload_for_hash).hexdigest(),
        "settlement_value_dollars": official.get("settlement_value_dollars"),
        "rules_primary": rules,
        "strike_type": official.get("strike_type"),
        "floor_strike": official.get("floor_strike"),
        "cap_strike": official.get("cap_strike"),
        "expiration_value": official.get("expiration_value"),
        "independent_crosschecked": False,
        "note": "Official finalized DEMO exchange outcome; no independent physical/index cross-check claimed.",
    }
    return row, "verified"


def _failed_row(original: dict[str, Any], reason: str, error: str | None = None,
                retrieved_at: str | None = None) -> dict[str, Any]:
    row = dict(original)
    row["verification_status"] = "unverified"
    row["verification"] = {}
    row["verification_reason"] = reason
    row["collection_error"] = error
    if retrieved_at:
        row["retrieved_at"] = retrieved_at
    return row


def collect_resolutions(rows: Iterable[dict[str, Any]], client: KalshiClient, *,
                        prior_verified: Iterable[dict[str, Any]] = (),
                        now: Callable[[None], str] = utc_now,
                        delay_s: float = 0.0,
                        limit: int | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch only missing DEMO settlements and preserve all audit outcomes.

    ``client`` is injected so tests can use ``MockKalshiTransport``.  The
    wrapper below exposes only ``get_market``; no order-capable method is
    called by this module.
    """
    prior = {str(row.get("ticker")): row for row in prior_verified if row.get("ticker")}
    raw_rows = list(rows)
    if limit is not None:
        raw_rows = raw_rows[:max(0, int(limit))]
    audited: list[dict[str, Any]] = []
    requests = 0
    for original in raw_rows:
        ticker = str(original.get("ticker") or "")
        if not ticker:
            audited.append(_failed_row(original, "missing_ticker"))
            continue
        if ((ticker in prior and _verified_exchange_row(prior[ticker]))
                or _verified_exchange_row(original)):
            # Keep the independently reviewed sports evidence unchanged.  An
            # already verified exchange row is also safe to reuse.
            audited.append(dict(prior.get(ticker) or original))
            continue
        if not TICKER_RE.fullmatch(ticker):
            audited.append(_failed_row(original, "invalid_ticker"))
            continue
        retrieved_at = now()
        try:
            # Count every market request, including a failed/404 request; the
            # client may additionally retry transient GETs internally.
            requests += 1
            # KalshiClient.get_market is unsigned and constrained to the exact
            # DEMO base URL.  The ticker allowlist above prevents path injection.
            payload = client.get_market(ticker)
            row, reason = verify_market_payload(original, payload, retrieved_at=retrieved_at)
            audited.append(row if reason == "verified" else _failed_row(original, reason, retrieved_at=retrieved_at))
        except KalshiError as exc:
            status = exc.status
            reason = f"http_{status}" if status is not None else "kalshi_client_error"
            audited.append(_failed_row(original, reason, str(exc)[:500], retrieved_at))
        except Exception as exc:  # fail soft per ticker; never hide the failure
            audited.append(_failed_row(original, "collection_exception", f"{type(exc).__name__}: {exc}"[:500], retrieved_at))
        if delay_s > 0:
            time.sleep(delay_s)

    # Include reviewed rows that were not present in the raw input, without
    # duplicating a ticker.  This keeps the 58-row sports evidence intact.
    seen = {str(row.get("ticker")) for row in audited}
    for ticker, row in prior.items():
        if ticker not in seen and _verified_exchange_row(row):
            audited.append(dict(row))
    verified = [row for row in audited if str(row.get("verification_status") or "").lower() in VERIFIED_STATUSES]
    counts = Counter(str(row.get("verification_status") or "unverified") for row in audited)
    reasons = Counter(str(row.get("verification_reason") or "") for row in audited if row not in verified)
    categories = Counter(category_for_ticker(str(row.get("ticker") or "")) for row in verified)
    settlement_times = [parse_timestamp(row.get("settlement_ts")) for row in verified]
    settlement_times = [value for value in settlement_times if value is not None]
    summary = {
        "schema": "category4.collection.v1",
        "generated_at": now(),
        "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS_UNSIGNED_DEMO_GET",
        "input_rows": len(raw_rows),
        "requests_made": requests,
        "audit_rows": len(audited),
        "verified_rows": len(verified),
        "verification_counts": dict(sorted(counts.items())),
        "unverified_reasons": dict(sorted(reasons.items())),
        "verified_by_category": dict(sorted(categories.items())),
        "settlement_first_ts": min(settlement_times) if settlement_times else None,
        "settlement_last_ts": max(settlement_times) if settlement_times else None,
        "source_base_url": DEMO_PUBLIC_BASE,
        "credentials_used": False,
        "orders_placed": 0,
        "freshness_note": "retrieved_at is collection time; settlement_ts is the exchange settlement time; detected_at remains the replay cutoff",
    }
    return audited, summary


def _client(transport=None) -> KalshiClient:
    # No key arguments are supplied.  signed=False is explicit at every call.
    return KalshiClient(base_url=DEMO_PUBLIC_BASE, transport=transport)


def collect_command(args: argparse.Namespace) -> int:
    rows = read_jsonl(args.input)
    prior = read_jsonl(args.prior) if Path(args.prior).exists() else []
    client = _client()
    audited, summary = collect_resolutions(rows, client, prior_verified=prior,
                                           delay_s=args.delay, limit=args.limit)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    audit_bytes = "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                          for row in audited).encode("utf-8")
    verified = [row for row in audited if str(row.get("verification_status") or "").lower() in VERIFIED_STATUSES]
    verified_bytes = "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                             for row in verified).encode("utf-8")
    audit_path = artifact_path(out, "category4_audit", audit_bytes, "jsonl")
    verified_path = artifact_path(out, "category4_verified_resolutions", verified_bytes, "jsonl")
    audit_path.write_bytes(audit_bytes)
    verified_path.write_bytes(verified_bytes)
    summary.update({
        "input": {"path": str(args.input), "sha256": file_sha256(args.input) if Path(args.input).exists() else None},
        "prior_verified": {"path": str(args.prior), "rows": len(prior)},
        "outputs": {"audit": audit_path.as_posix(), "verified": verified_path.as_posix()},
        "verified_sha256": hashlib.sha256(verified_bytes).hexdigest(),
    })
    summary_bytes = (json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    summary_path = artifact_path(out, "category4_collection_summary", summary_bytes, "json")
    summary_path.write_bytes(summary_bytes)
    checkpoint = {
        "schema": "category4.checkpoint.v1",
        "generated_at": summary["generated_at"],
        "input_sha256": summary["input"]["sha256"],
        "verified_sha256": summary["verified_sha256"],
        "verified_rows": summary["verified_rows"],
        "audit_rows": summary["audit_rows"],
        "outputs": summary["outputs"],
        "summary": summary_path.as_posix(),
        "execution_policy": summary["execution_policy"],
    }
    write_json(out / "checkpoint.json", checkpoint)
    print(json.dumps({"summary": summary_path.as_posix(), "verified": verified_path.as_posix(),
                      "verified_rows": summary["verified_rows"], "audit_rows": summary["audit_rows"],
                      "requests_made": requests, "orders_placed": 0}, indent=2, sort_keys=True))
    return 0 if summary["verified_rows"] > 0 else 1


def audit_price_moves(archive: str | Path, tickers: Iterable[str], *,
                      threshold_usd: float = 0.10, min_history_seconds: float = 600.0) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Find established ≥$0.10 two-sided-quote moves in the archived DEMO data.

    Empty books, same-timestamp conflicts, first-quote baselines, and warm-up
    observations are excluded.  News is explicitly left unclaimed unless a
    separate sourced news artifact is attached by a caller.
    """
    wanted = set(tickers)
    quotes, counters = load_quotes(archive, wanted)
    moves: list[dict[str, Any]] = []
    for ticker in sorted(wanted):
        series = quotes.get(ticker, [])
        for index in range(1, len(series)):
            previous, current = series[index - 1], series[index]
            if current.ts - series[0].ts < min_history_seconds:
                continue
            delta = current.mid - previous.mid
            if abs(delta) + 1e-12 < threshold_usd:
                continue
            moves.append({
                "ticker": ticker, "category": category_for_ticker(ticker),
                "from_ts": previous.ts, "to_ts": current.ts,
                "from_price": round(previous.mid, 12), "to_price": round(current.mid, 12),
                "move_usd": round(delta, 12), "threshold_usd": threshold_usd,
                "baseline_age_seconds": current.ts - series[0].ts,
                "quote_source": current.source, "move_class": "ESTABLISHED_TWO_SIDED_QUOTE",
                "news_status": "NOT_COLLECTED", "news_urls": [],
                "news_note": "No news catalyst is asserted; attach a sourced article before attribution.",
            })
    counters["moves_ge_threshold"] = len(moves)
    return moves, counters


def moves_command(args: argparse.Namespace) -> int:
    rows = read_jsonl(args.resolutions)
    tickers = {str(row.get("ticker")) for row in rows if row.get("ticker")}
    moves, counters = audit_price_moves(args.archive, tickers,
                                        threshold_usd=args.threshold,
                                        min_history_seconds=args.min_history_seconds)
    out = Path(args.out_dir)
    payload = "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                      for row in moves).encode("utf-8")
    path = artifact_path(out, "category4_price_moves", payload, "jsonl")
    path.write_bytes(payload)
    summary = {"schema": "category4.price_moves.v1", "generated_at": utc_now(),
               "archive": str(args.archive), "archive_sha256": file_sha256(args.archive),
               "selected_tickers": len(tickers), "counters": counters,
               "output": path.as_posix(), "news_claim": "not_collected"}
    write_json(out / "price_moves_summary.json", summary)
    print(json.dumps({"output": path.as_posix(), "moves": len(moves), "counters": counters}, indent=2, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    collect = sub.add_parser("collect", help="unsigned DEMO market settlement collection")
    collect.add_argument("--input", default=str(DEFAULT_INPUT))
    collect.add_argument("--prior", default=str(DEFAULT_PRIOR))
    collect.add_argument("--out-dir", default=str(DEFAULT_OUT))
    collect.add_argument("--delay", type=float, default=0.05)
    collect.add_argument("--limit", type=int, default=None)
    collect.set_defaults(func=collect_command)
    moves = sub.add_parser("moves", help="offline archived ≥$0.10 quote-move audit")
    moves.add_argument("--archive", default=str(DEFAULT_ARCHIVE))
    moves.add_argument("--resolutions", default=str(DEFAULT_INPUT))
    moves.add_argument("--out-dir", default=str(DEFAULT_OUT))
    moves.add_argument("--threshold", type=float, default=0.10)
    moves.add_argument("--min-history-seconds", type=float, default=600.0)
    moves.set_defaults(func=moves_command)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
