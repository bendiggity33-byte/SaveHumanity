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
import sqlite3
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
DEFAULT_REPLAY_OUT = Path("data/category4/replay")
DEFAULT_REPLAY_REPORT = Path("reports/category4")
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
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_number}: invalid JSONL") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number}: JSONL row must be an object")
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
    path = Path(directory) / unique_filename(logical_name, payload, ext)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_bytes() != payload:
        raise ValueError(f"content-addressed artifact collision: {path}")
    return path


def _number(value: Any) -> float | None:
    if value is None or value == "" or isinstance(value, bool):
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
    """Recognize reusable evidence without weakening the fail-closed boundary.

    Independently reviewed sports rows use ``verification.verified_at`` rather
    than a separate settlement field, so both evidence shapes are accepted.
    A row merely labelled ``verified_exchange`` is not enough: exchange rows
    must contain the complete settlement/rules/timeline evidence and a payload
    hash before they can suppress a new unsigned GET.
    """
    verification = row.get("verification") or {}
    if not isinstance(verification, dict):
        return False
    verification_status = str(row.get("verification_status") or "").lower()
    result_values = {str(row.get(key) or "").strip().lower()
                     for key in ("result", "resolved_yes_no") if row.get(key) not in (None, "")}
    if len(result_values) != 1 or not result_values <= {"yes", "no"}:
        return False
    result = next(iter(result_values))
    verified_at = verification.get("verified_at") or row.get("settlement_ts")
    source_url = verification.get("source_url") or row.get("source_url")
    if not (
        verification_status in VERIFIED_STATUSES
        and str(row.get("status") or "").lower() in FINAL_STATUSES
        and result in {"yes", "no"}
        and parse_timestamp(verified_at)
        and str(source_url or "").startswith("https://")
    ):
        return False
    if verification_status != "verified_exchange":
        # Prior independent public-final evidence is explicitly a different
        # evidence class and is never re-labelled as a DEMO exchange check.
        return True

    ticker = str(row.get("ticker") or "")
    if not ticker or source_url != _source_url(ticker):
        return False
    payload_hash = verification.get("payload_sha256")
    if not isinstance(payload_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", payload_hash):
        return False
    settlement_value_raw = row.get("settlement_value_dollars")
    if settlement_value_raw is None:
        settlement_value_raw = verification.get("settlement_value_dollars")
    settlement_value = _number(settlement_value_raw)
    if settlement_value != (1.0 if result == "yes" else 0.0):
        return False
    rules = row.get("rules_primary") or verification.get("rules_primary")
    if not isinstance(rules, str) or not rules.strip():
        return False
    retrieved_at = row.get("retrieved_at") or verification.get("retrieved_at")
    observation_raw = row.get("detected_at") or row.get("retrieved_at") or row.get("ts")
    observation_ts = parse_timestamp(observation_raw)
    retrieved_ts = parse_timestamp(retrieved_at)
    settlement_ts = parse_timestamp(row.get("settlement_ts") or verified_at)
    return bool(
        observation_ts is not None and retrieved_ts is not None and settlement_ts is not None
        and observation_ts <= retrieved_ts + 1e-6
        and settlement_ts <= retrieved_ts + 1e-6
    )


def verify_market_payload(original: dict[str, Any], market: dict[str, Any], *,
                          source_url: str | None = None, retrieved_at: str | None = None) -> tuple[dict[str, Any], str]:
    """Return an audited row and a fail-closed verification reason.

    The function never mutates the archived input.  In particular, a price is
    never converted into a YES/NO result.  The official result and its
    settlement value must agree with one another and with the archived result.
    The exact public DEMO URL and a coherent observation/retrieval/settlement
    timeline are required; missing or contradictory evidence is never upgraded.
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

    payload_hash = None
    try:
        payload_for_hash = json.dumps(official, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
        payload_hash = hashlib.sha256(payload_for_hash).hexdigest()
    except (TypeError, ValueError):
        # The rejection below is auditable even when the payload cannot be
        # canonicalized; a non-JSON payload must never become verified evidence.
        pass

    def reject(reason: str) -> tuple[dict[str, Any], str]:
        row["verification_status"] = "unverified"
        row["verification_reason"] = reason
        row["collection_error"] = reason
        row["verification"] = {
            "source_url": source_url,
            "retrieved_at": retrieved_at,
            "payload_sha256": payload_hash,
            "independent_crosschecked": False,
            "note": "Payload rejected; see verification_reason. No settlement claim is made.",
        }
        return row, reason

    if payload_hash is None:
        return reject("invalid_official_payload")
    if not ticker or official.get("ticker") != ticker:
        return reject("official_ticker_mismatch")
    # Do not accept a lookalike path or a different ticker in the source URL.
    if source_url != _source_url(ticker):
        return reject("non_demo_source_url")

    def result_values(source: dict[str, Any]) -> set[str]:
        return {str(source.get(key) or "").strip().lower()
                for key in ("result", "resolved_yes_no") if source.get(key) not in (None, "")}

    archived_values = result_values(row)
    official_values = result_values(official)
    if len(archived_values) != 1 or not archived_values <= {"yes", "no"}:
        return reject("invalid_yes_no_result")
    if len(official_values) != 1 or not official_values <= {"yes", "no"}:
        return reject("invalid_yes_no_result")
    archived_result = next(iter(archived_values))
    official_result = next(iter(official_values))
    if archived_result != official_result:
        return reject("archived_official_result_conflict")
    status = str(official.get("status") or "").lower()
    if status not in FINAL_STATUSES:
        return reject("official_status_not_final")

    observation_raw = row.get("detected_at") or row.get("retrieved_at") or row.get("ts")
    observation_ts = parse_timestamp(observation_raw)
    retrieved_ts = parse_timestamp(retrieved_at)
    if observation_ts is None:
        return reject("missing_observation_timestamp")
    if retrieved_ts is None:
        return reject("invalid_retrieval_timestamp")
    if observation_ts > retrieved_ts + 1e-6:
        return reject("observation_after_retrieval")
    settlement_ts = official.get("settlement_ts")
    settlement_ts_value = parse_timestamp(settlement_ts)
    if settlement_ts_value is None:
        return reject("missing_settlement_timestamp")
    if settlement_ts_value > retrieved_ts + 1e-6:
        return reject("settlement_after_retrieval")
    settlement_value = _number(official.get("settlement_value_dollars"))
    expected_value = 1.0 if official_result == "yes" else 0.0
    if settlement_value is None or settlement_value != expected_value:
        return reject("settlement_value_result_mismatch")
    rules_value = official.get("rules_primary")
    rules = rules_value.strip() if isinstance(rules_value, str) else ""
    if not rules:
        return reject("missing_primary_settlement_rules")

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
    row["verification"] = {
        "method": "demo_exchange_finalized_payload_with_settlement_timestamp",
        "source_kind": "kalshi_demo_public_market_get",
        "source_url": source_url,
        "verified_at": settlement_ts,
        "retrieved_at": retrieved_at,
        "observation_cutoff": observation_raw,
        "payload_sha256": payload_hash,
        "settlement_value_dollars": official.get("settlement_value_dollars"),
        "rules_primary": rules,
        "strike_type": official.get("strike_type"),
        "floor_strike": official.get("floor_strike"),
        "cap_strike": official.get("cap_strike"),
        "expiration_value": official.get("expiration_value"),
        "independent_crosschecked": False,
        "freshness": {
            "observation_not_after_retrieval": True,
            "settlement_not_after_retrieval": True,
        },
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

    ``client`` is injected so tests can use ``MockKalshiTransport``.  This
    module calls only ``get_market``; no order-capable or portfolio method is
    called by this module.
    """
    prior = {str(row.get("ticker")): row for row in prior_verified if row.get("ticker")}
    raw_rows = list(rows)
    if limit is not None:
        raw_rows = raw_rows[:max(0, int(limit))]
    audited: list[dict[str, Any]] = []
    requests = 0
    ticker_counts = Counter(str(row.get("ticker") or "") for row in raw_rows if row.get("ticker"))
    for original in raw_rows:
        ticker = str(original.get("ticker") or "")
        if not ticker:
            audited.append(_failed_row(original, "missing_ticker"))
            continue
        if ticker_counts[ticker] > 1:
            # Do not let one duplicate row become a verified replay input while
            # another contradictory row is retained only in the audit.
            audited.append(_failed_row(original, "duplicate_ticker"))
            continue
        if not TICKER_RE.fullmatch(ticker):
            audited.append(_failed_row(original, "invalid_ticker"))
            continue
        prior_row = prior.get(ticker)
        prior_is_verified = _verified_exchange_row(prior_row) if prior_row else False
        original_is_verified = _verified_exchange_row(original)
        if prior_is_verified:
            # Keep reviewed sports evidence unchanged, but never hide a
            # missing, invalid, or contradictory archived result behind it.
            archived_result = str(original.get("result") or original.get("resolved_yes_no") or "").lower()
            prior_result = str(prior_row.get("result") or prior_row.get("resolved_yes_no") or "").lower()
            if archived_result not in {"yes", "no"}:
                audited.append(_failed_row(original, "invalid_yes_no_result"))
                continue
            if archived_result != prior_result:
                audited.append(_failed_row(original, "prior_archived_result_conflict"))
                continue
            audited.append(dict(prior_row))
            continue
        if original_is_verified:
            audited.append(dict(original))
            continue
        retrieved_at = now()
        try:
            # Count every market request, including a failed/404 request; the
            # client may additionally retry transient GETs internally.
            requests += 1
            # KalshiClient.get_market is unsigned and constrained to the exact
            # DEMO base URL.  The ticker allowlist above prevents path injection.
            payload = client.get_market(ticker)
            row, _reason = verify_market_payload(original, payload, retrieved_at=retrieved_at)
            # Keep the verifier's rejection metadata and payload hash in the
            # audit, rather than replacing a failed response with a bare row.
            audited.append(row)
        except KalshiError as exc:
            status = exc.status
            reason = f"http_{status}" if status is not None else "kalshi_client_error"
            audited.append(_failed_row(original, reason, str(exc)[:500], retrieved_at))
        except Exception as exc:  # fail soft per ticker; never hide the failure
            audited.append(_failed_row(original, "collection_exception", f"{type(exc).__name__}: {exc}"[:500], retrieved_at))
        if requests and requests % 25 == 0:
            print(f"category4: inspected {requests} unsigned DEMO markets; "
                  f"audit_rows={len(audited)}; verified_rows={sum(1 for row in audited if row.get('verification_status') in VERIFIED_STATUSES)}",
                  flush=True)
        if delay_s > 0:
            time.sleep(delay_s)

    # Include reviewed rows that were not present in the raw input, without
    # duplicating a ticker.  This keeps the 58-row sports evidence intact.
    seen = {str(row.get("ticker")) for row in audited}
    for ticker, row in prior.items():
        if ticker in seen:
            continue
        if not TICKER_RE.fullmatch(ticker):
            audited.append(_failed_row(row, "invalid_ticker"))
        elif _verified_exchange_row(row):
            audited.append(dict(row))
        else:
            audited.append(_failed_row(row, "prior_verification_invalid"))
    verified = [row for row in audited if str(row.get("verification_status") or "").lower() in VERIFIED_STATUSES]
    counts = Counter(str(row.get("verification_status") or "unverified") for row in audited)
    reasons = Counter(str(row.get("verification_reason") or "unverified")
                      for row in audited
                      if str(row.get("verification_status") or "").lower() not in VERIFIED_STATUSES)
    categories = Counter(category_for_ticker(str(row.get("ticker") or "")) for row in verified)
    settlement_times = [parse_timestamp(row.get("settlement_ts") or (row.get("verification") or {}).get("verified_at"))
                        for row in verified]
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
    input_path = Path(args.input)
    if not input_path.is_file():
        raise FileNotFoundError(f"collection input does not exist: {input_path}")
    rows = read_jsonl(input_path)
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
    checkpoint_bytes = (json.dumps(checkpoint, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    checkpoint_path = artifact_path(out, "category4_checkpoint", checkpoint_bytes, "json")
    checkpoint_path.write_bytes(checkpoint_bytes)
    # The stable name is a convenience pointer for existing tooling; the
    # content-addressed copy preserves every collection checkpoint.
    (out / "checkpoint.json").write_bytes(checkpoint_bytes)
    print(json.dumps({"summary": summary_path.as_posix(), "verified": verified_path.as_posix(),
                      "checkpoint": checkpoint_path.as_posix(),
                      "verified_rows": summary["verified_rows"], "audit_rows": summary["audit_rows"],
                      "requests_made": summary["requests_made"], "orders_placed": 0}, indent=2, sort_keys=True))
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
    if not Path(args.resolutions).is_file():
        raise FileNotFoundError(f"move-audit resolutions file does not exist: {args.resolutions}")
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
    summary_bytes = (json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    summary_path = artifact_path(out, "category4_price_moves_summary", summary_bytes, "json")
    summary_path.write_bytes(summary_bytes)
    # Retain the stable summary for existing consumers without losing the
    # content-addressed snapshot of each move audit.
    (out / "price_moves_summary.json").write_bytes(summary_bytes)
    print(json.dumps({"output": path.as_posix(), "summary": summary_path.as_posix(),
                      "moves": len(moves), "counters": counters}, indent=2, sort_keys=True))
    return 0


REQUESTED_COVERAGE = (
    "sports", "nba", "nfl", "ncaa_football", "ncaa_men_basketball",
    "ncaa_women_basketball", "weather", "culture", "elections", "politics",
    "mentions", "crypto", "economics", "finance", "commodities", "companies",
    "technology_science", "other",
)
_SPORT_FAMILY = {"sports", "nba", "nfl", "ncaa_football",
                 "ncaa_men_basketball", "ncaa_women_basketball"}


def _coverage_label(category: str) -> str:
    value = (category or "Other").strip().lower()
    return {
        "sports": "sports", "baseball": "sports", "cricket": "sports",
        "esports": "sports", "intl basketball": "sports", "intl hockey": "sports",
        "nhl": "sports", "soccer": "sports", "nba": "nba", "nfl": "nfl",
        "ncaa football": "ncaa_football", "ncaa men's basketball": "ncaa_men_basketball",
        "ncaa women's basketball": "ncaa_women_basketball",
        "weather": "weather", "climate and weather": "weather",
        "culture": "culture", "elections": "elections", "elections/politics": "elections",
        "politics": "politics", "mentions": "mentions", "crypto": "crypto",
        "economics": "economics", "financials": "finance", "finance": "finance",
        "commodities": "commodities", "companies": "companies",
        "science and technology": "technology_science", "science & technology": "technology_science",
        "tech and science": "technology_science", "tech/science": "technology_science",
        "tech": "technology_science",
    }.get(value, "other")


def _coverage_bucket(label: str) -> dict[str, Any]:
    return {"label": label, "probe_categories": [], "open_markets": 0,
            "two_sided_markets": 0, "archived_markets": 0, "archived_price_ticks": 0,
            "_verified": {}}


def coverage_snapshot(verified_rows: Iterable[dict[str, Any]], *,
                      probe: dict[str, Any] | None = None,
                      db_path: str | Path | None = None) -> dict[str, Any]:
    """Combine open inventory, archived rows, and verified resolutions by universe.

    This is deliberately a coverage statement, not a performance claim.  Only
    rows with recognized verified evidence contribute settlement counts.  Open
    inventory and price ticks never stand in for a finalized outcome.
    """
    probe = probe if isinstance(probe, dict) else {}
    per_label = {label: _coverage_bucket(label) for label in REQUESTED_COVERAGE}

    def bucket(label: str) -> dict[str, Any]:
        return per_label.setdefault(label, _coverage_bucket(label))

    for category in probe.get("categories", []):
        if not isinstance(category, dict):
            continue
        # The probe's universe_label is authoritative.  In particular,
        # Entertainment is labelled ``other`` there and must not be silently
        # reclassified as Culture.
        raw_label = category.get("universe_label")
        label = _coverage_label(str(raw_label if raw_label is not None else category.get("category") or "other"))
        target = bucket(label)
        target["probe_categories"].append(str(category.get("category") or "(blank)"))
        target["open_markets"] += int(category.get("open_markets") or 0)
        target["two_sided_markets"] += int(category.get("two_sided_markets") or 0)

    for row in verified_rows:
        if not isinstance(row, dict) or not _verified_exchange_row(row):
            continue
        ticker = str(row.get("ticker") or "")
        if not ticker or not TICKER_RE.fullmatch(ticker):
            continue
        label = _coverage_label(category_for_ticker(ticker))
        bucket(label)["_verified"][ticker] = row

    # Broad Sports is an overlapping rollup of the sport-specific labels.  It
    # is not a second independent sample; the note below makes that explicit.
    sports_verified: dict[str, dict[str, Any]] = {}
    for label in _SPORT_FAMILY:
        sports_verified.update(per_label[label]["_verified"])
    per_label["sports"]["_verified"].update(sports_verified)

    database_status = "not_provided"
    database_error = None
    database_complete = False
    db_markets: Counter[str] = Counter()
    db_ticks: Counter[str] = Counter()
    if db_path is not None:
        db_file = Path(db_path)
        if not db_file.is_file():
            database_status = "missing"
        else:
            database_status = "read_only"
            connection = None
            try:
                connection = sqlite3.connect(f"file:{db_file.resolve()}?mode=ro", uri=True)
                tables = {row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")}
                if not {"markets", "price_ticks"} <= tables:
                    raise sqlite3.OperationalError("markets/price_ticks schema is incomplete")
                db_markets.update({category: int(count) for category, count in connection.execute(
                    "SELECT category, COUNT(*) FROM markets GROUP BY category")})
                db_ticks.update({category: int(count) for category, count in connection.execute(
                    "SELECT m.category, COUNT(*) FROM price_ticks p JOIN markets m ON m.ticker=p.ticker "
                    "GROUP BY m.category")})
                database_complete = True
            except sqlite3.Error as exc:
                database_status = "error"
                database_error = f"{type(exc).__name__}: {exc}"[:500]
                db_markets.clear()
                db_ticks.clear()
            finally:
                if connection is not None:
                    connection.close()
    for category, count in db_markets.items():
        bucket(_coverage_label(category))["archived_markets"] += count
    for category, count in db_ticks.items():
        bucket(_coverage_label(category))["archived_price_ticks"] += count

    rows = []
    all_verified_tickers: set[str] = set()
    for label in REQUESTED_COVERAGE:
        target = bucket(label)
        verified = target.pop("_verified")
        all_verified_tickers.update(verified)
        target["probe_categories"] = sorted(set(target["probe_categories"]))
        target["verified_resolutions"] = len(verified)
        target["verified_tickers"] = sorted(verified)
        settlement_times = [parse_timestamp(row.get("settlement_ts") or (row.get("verification") or {}).get("verified_at"))
                            for row in verified.values()]
        settlement_times = [value for value in settlement_times if value is not None]
        target["settlement_first_ts"] = min(settlement_times) if settlement_times else None
        target["settlement_last_ts"] = max(settlement_times) if settlement_times else None
        retrieved_times = [parse_timestamp((row.get("verification") or {}).get("retrieved_at") or row.get("retrieved_at"))
                           for row in verified.values()]
        retrieved_times = [value for value in retrieved_times if value is not None]
        target["latest_retrieved_at"] = (datetime.fromtimestamp(max(retrieved_times), timezone.utc).isoformat().replace("+00:00", "Z")
                                         if retrieved_times else None)
        has_inventory = bool(target["open_markets"] or target["archived_markets"] or target["archived_price_ticks"])
        if verified:
            target["coverage_status"] = "verified_historical_settlements"
            target["freshness_status"] = "historical_exchange_or_prior_verified_evidence"
        elif has_inventory:
            target["coverage_status"] = "inventory_or_prices_only_no_verified_settlements"
            target["freshness_status"] = "no_verified_settlements"
        elif database_status in {"missing", "error"}:
            target["coverage_status"] = "unknown_database_unavailable"
            target["freshness_status"] = "unknown"
        else:
            target["coverage_status"] = "no_observed_data"
            target["freshness_status"] = "no_verified_settlements"
        rows.append(target)
    return {
        "schema": "category4.coverage.v1",
        "generated_at": utc_now(),
        "probe_present": bool(probe),
        "probe_ts_utc": probe.get("ts_utc"),
        "database": str(db_path) if db_path else None,
        "database_status": database_status,
        "database_complete": database_complete,
        "database_error": database_error,
        "database_read_only": True,
        "verified_ticker_count": len(all_verified_tickers),
        "categories": rows,
        "note": "Open inventory, archived rows, and verified settlements are separate evidence classes. Sports is an overlapping rollup of sport-specific labels; no category is inferred to have ROI without settled positions.",
    }


def coverage_command(args: argparse.Namespace) -> int:
    if not Path(args.verified).is_file():
        raise FileNotFoundError(f"coverage verified-resolutions file does not exist: {args.verified}")
    verified = read_jsonl(args.verified)
    probe_path = Path(args.probe)
    probe = json.loads(probe_path.read_text()) if probe_path.is_file() else {}
    snapshot = coverage_snapshot(verified, probe=probe, db_path=args.db)
    payload = (json.dumps(snapshot, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    path = artifact_path(args.out_dir, "category4_coverage", payload, "json")
    path.write_bytes(payload)
    summary = {"output": path.as_posix(), "generated_at": snapshot["generated_at"],
               "verified_ticker_count": snapshot["verified_ticker_count"],
               "categories": {row["label"]: row["coverage_status"] for row in snapshot["categories"]}}
    summary_bytes = (json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    summary_path = artifact_path(args.out_dir, "category4_coverage_summary", summary_bytes, "json")
    summary_path.write_bytes(summary_bytes)
    (Path(args.out_dir) / "coverage_summary.json").write_bytes(summary_bytes)
    print(json.dumps({"output": path.as_posix(), "summary": summary_path.as_posix(),
                      "categories": len(snapshot["categories"])}, indent=2))
    return 0


def position_audit_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Compact, serializable entry/exit evidence from an opt-in replay.

    Settlement payout is derived only from a consistent side/resolution/outcome
    triple.  Contradictory or incomplete rows remain visible with a null payout
    and an explicit audit error instead of being treated as a loss.
    """
    output = []
    for row in payload.get("position_rows", []):
        entry = _number(row.get("entry_price"))
        side = str(row.get("side") or "").lower()
        resolution = str(row.get("resolution_result") or "").lower()
        outcome = str(row.get("outcome") or "").lower()
        status = str(row.get("status") or "").lower()
        expected_outcome = None
        if side in {"yes", "no"} and resolution in {"yes", "no"}:
            won = (side == "yes" and resolution == "yes") or (side == "no" and resolution == "no")
            expected_outcome = "win" if won else "loss"
        audit_error = None
        payout = None
        payout_basis = "unavailable"
        if status == "settled":
            if outcome not in {"win", "loss"}:
                audit_error = "missing_or_invalid_settlement_outcome"
            elif expected_outcome is None:
                audit_error = "missing_side_or_resolution"
            elif outcome != expected_outcome:
                audit_error = "settlement_outcome_conflict"
            else:
                payout = 1.0 if outcome == "win" else 0.0
                payout_basis = "side_resolution_outcome_consistent"
        gates = row.get("gates") or []
        if not isinstance(gates, list):
            gates = []
        output.append({
            "scope": row.get("scope"), "strategy_id": row.get("strategy_id"),
            "position_id": row.get("position_id"),
            "spec_sha256": row.get("spec_sha256"), "signal_hash": row.get("signal_hash"),
            "ticker": row.get("ticker"), "category": row.get("category"),
            "side": row.get("side"), "entry_time_utc": row.get("entry_time_utc"),
            "entry_ts": row.get("entry_ts"), "entry_price": row.get("entry_price"),
            "entry_bid": row.get("yes_bid"), "entry_ask": row.get("yes_ask"),
            "contracts": row.get("contracts"), "units": row.get("units"),
            "cost_basis_usd": row.get("cost_basis_usd"),
            "status": row.get("status"), "settled_at": row.get("settled_at"),
            "settled_time_utc": row.get("settled_time_utc"),
            "resolution_result": row.get("resolution_result"), "outcome": row.get("outcome"),
            "settlement_payout": payout, "settlement_payout_basis": payout_basis,
            "gross_price_move_usd": round(payout - entry, 12) if payout is not None and entry is not None else None,
            "gross_pnl_usd": row.get("gross_pnl_usd"), "fee_usd": row.get("fee_usd"),
            "pnl_usd": row.get("pnl_usd"), "roi": row.get("roi"),
            "exit_reason": row.get("exit_reason"), "entry_reason": row.get("entry_reason"),
            "complement_assumed": row.get("complement_assumed"),
            "gates_passed": sum(1 for gate in gates if isinstance(gate, dict) and gate.get("passed")),
            "gates_evaluated": len(gates),
            "failed_gates": [gate.get("gate_name") for gate in gates
                             if isinstance(gate, dict) and not gate.get("passed")],
            "short_delta": row.get("short_delta"), "long_delta": row.get("long_delta"),
            "audit_error": audit_error,
        })
    return output


def _metric_row(payload: dict[str, Any], scope: str, spec_id: str,
                result: dict[str, Any], category: str | None = None,
                category_metrics: dict[str, Any] | None = None) -> dict[str, Any]:
    spec = next((item for item in payload.get("specs", []) if item.get("strategy_id") == spec_id), {})
    metrics = category_metrics or result.get("metrics", {})
    return {
        "scope": scope, "strategy_id": spec_id, "model": spec.get("model"),
        "category": category or "ALL", "gate_count": len(spec.get("gate_names") or []),
        "gate_names": spec.get("gate_names") or [], "min_gate_fraction": spec.get("min_gate_fraction"),
        "positions": metrics.get("positions"), "settled": metrics.get("settled"),
        "open": metrics.get("open"), "pnl_usd": metrics.get("pnl_usd"),
        "cumulative_pnl_usd": metrics.get("cumulative_pnl_usd"),
        "cost_basis_usd": metrics.get("cost_basis_usd"),
        "roi_on_settled_cost": metrics.get("roi_on_settled_cost"),
        "win_rate": metrics.get("win_rate"), "win_rate_wilson95": metrics.get("win_rate_wilson95"),
        "mean_model_ev_per_contract": metrics.get("mean_model_ev_per_contract"),
        "mean_pnl_per_contract": metrics.get("mean_pnl_per_contract"),
        "mean_pnl_per_contract_ci95_normal": metrics.get("mean_pnl_per_contract_ci95_normal"),
        "max_drawdown_usd": metrics.get("max_drawdown_usd"),
        "max_drawdown_pct": metrics.get("max_drawdown_pct"),
        "risk_reward_mean_win_over_mean_loss": metrics.get("risk_reward_mean_win_over_mean_loss"),
        "complement_assumed_positions": metrics.get("complement_assumed_positions"),
        "yes_only_settled": metrics.get("yes_only_settled"),
        "paper_entries": result.get("paper_entries"), "near_miss_count": result.get("near_miss_count"),
        "failed_gate_counts": result.get("failed_gate_counts"),
        "ledger_verify": result.get("ledger_verify"),
    }


def leaderboard_rows(payload: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for scope in ("full", "development", "holdout"):
        for spec_id, result in payload.get("runs", {}).get(scope, {}).items():
            rows.append(_metric_row(payload, scope, spec_id, result))
            for category in result.get("metrics", {}).get("by_category", []):
                rows.append(_metric_row(payload, scope, spec_id, result,
                                        category.get("category"), category))
    return rows


def _fmt(value: Any, digits: int = 4) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _short_hash(value: Any) -> str:
    return str(value or "n/a")[:16]


def render_category_report(payload: dict[str, Any], audit_rows: list[dict[str, Any]] | None,
                           collection_summary: dict[str, Any] | None = None) -> str:
    """Render a permanent, explicitly paper-only category leaderboard."""
    rows = leaderboard_rows(payload)
    holdout = [row for row in rows if row["scope"] == "holdout"]
    positions = position_audit_rows(payload)
    complement_count = sum(1 for row in positions if row.get("complement_assumed"))
    policy = payload.get("execution_policy") or "PAPER_RESEARCH_ONLY_NO_ORDERS"
    if isinstance(policy, dict):
        policy = policy.get("policy") or "PAPER_RESEARCH_ONLY_NO_ORDERS"
    lines = [
        "# Category 4.0 read-only provenance, settlement & paper leaderboard",
        "",
        f"- Generated: `{payload.get('generated_at')}`",
        f"- Run: `{payload.get('run_id')}` · schema `{payload.get('analysis_schema_version', '1.0')}`",
        f"- Execution: **{policy}**",
        f"- Inputs: archive `{_short_hash(payload.get('inputs', {}).get('archive', {}).get('sha256'))}`; resolutions `{_short_hash(payload.get('inputs', {}).get('resolutions', {}).get('sha256'))}`",
        "- No orders, live execution, or real-money trades were performed.",
        "",
        f"> **FLAGGED FOR REVIEW:** finalized DEMO exchange settlements are verified as exchange outcomes, not independently cross-checked physical/index measurements. NO-side entries use the explicitly labelled implied-NO complement assumption; this replay contains **{complement_count}** such paper positions. Rows overlap across scopes/models and must not be summed. Zero-entry categories have no measurable ROI.",
        "",
        "## Collection and verification",
        "",
    ]
    if collection_summary:
        lines += [
            f"- Archived rows inspected: **{collection_summary.get('input_rows')}**; unsigned DEMO market GETs: **{collection_summary.get('requests_made')}**; verified rows after collection: **{collection_summary.get('verified_rows')}**",
            f"- Verification counts: `{json.dumps(collection_summary.get('verification_counts', {}), sort_keys=True)}`",
            f"- Verified categories: `{json.dumps(collection_summary.get('verified_by_category', {}), sort_keys=True)}`",
            f"- Unverified reasons preserved: `{json.dumps(collection_summary.get('unverified_reasons', {}), sort_keys=True)}`",
        ]
    else:
        lines.append(f"- Verified resolution rows in this replay: **{payload.get('split', {}).get('resolved_markets', 0)}**.")
    lines += [
        f"- Replay split: development **{payload.get('split', {}).get('development_markets', 0)}**, chronological holdout **{payload.get('split', {}).get('holdout_markets', 0)}**.",
        (f"- Audit rows retained (including failures): **{len(audit_rows)}**."
         if audit_rows is not None else "- Collection audit rows: **not supplied**; no failure count is inferred."),
        "",
        "## Holdout leaderboard (category rows; ALL is the overlapping total)",
        "",
        "| Strategy | Model | Gates | Category | Settled | P&L $ | ROI | Win rate | Mean EV/contract | Max DD $ | Risk/reward |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    # Show all category rows with activity and the ALL rows, but bound the
    # Markdown to the most decision-relevant holdout entries.  Full rows are
    # retained in the content-addressed JSON artifact.
    display = [row for row in holdout if row["category"] == "ALL" or (row.get("settled") or 0) > 0]
    display.sort(key=lambda row: (row["category"] != "ALL", row["roi_on_settled_cost"] is None,
                                  -(row["roi_on_settled_cost"] or 0.0), row["strategy_id"], row["category"]))
    for row in display[:80]:
        lines.append(
            f"| {row['strategy_id']} | {row['model']} | {row['gate_count']} | {row['category']} | "
            f"{row['settled'] or 0} | {_fmt(row['pnl_usd'], 4)} | {_fmt(row['roi_on_settled_cost'])} | "
            f"{_fmt(row['win_rate'])} | {_fmt(row['mean_model_ev_per_contract'], 5)} | "
            f"{_fmt(row['max_drawdown_usd'], 4)} | {_fmt(row['risk_reward_mean_win_over_mean_loss'])} |"
        )
    if not display:
        lines.append("| n/a | n/a | n/a | n/a | 0 | 0 | n/a | n/a | n/a | 0 | n/a |")
    lines += [
        "",
        "## Entry/exit and ≥$0.10 movement audit",
        "",
        f"- Paper positions exported: **{len(positions)}** (open and settled rows are labelled).",
    ]
    sharp = [row for row in positions if row.get("gross_price_move_usd") is not None
             and abs(float(row["gross_price_move_usd"])) >= 0.10]
    lines.append(f"- Per-contract settlement payout moves ≥$0.10: **{len(sharp)}**; these are paper payout moves, not claimed news events or total P&L.")
    lines += [
        "",
        "| Strategy | Category | Ticker | Side | Entry UTC | Entry price | Exit/settlement UTC | Payout | Gross move $/contract | P&L $ | Gates |",
        "|---|---|---|---|---|---:|---|---:|---:|---:|---:|",
    ]
    for row in sorted(positions, key=lambda item: (item.get("entry_time_utc") or "", item.get("ticker") or ""))[-40:]:
        lines.append(
            f"| {row['strategy_id']} | {row['category']} | {row['ticker']} | {row['side']} | "
            f"{row['entry_time_utc']} | {_fmt(row['entry_price'], 4)} | {row['settled_time_utc'] or 'open'} | "
            f"{_fmt(row['settlement_payout'], 2)} | {_fmt(row['gross_price_move_usd'], 4)} | "
            f"{_fmt(row['pnl_usd'], 4)} | {row['gates_passed']}/{row['gates_evaluated']} |"
        )
    if not positions:
        lines.append("| n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |")
    lines += [
        "",
        "## Review limitations",
        "",
        "- This is an archived, point-in-time paper replay. It does not establish live-demo fill quality or future ROI.",
        "- Categories without verified settlements or valid two-sided historical quotes remain at zero/n/a rather than receiving invented results.",
        "- The archived price archive may contain listing/warm-up artifacts; the separate move audit uses only established two-sided quotes and labels news as not collected.",
        "- Full specifications, collection failures, position evidence, near-miss counts/digests, and reproduction hashes are retained in companion artifacts; the full near-miss ledger is opt-in because it can be large.",
        "- `settled_time_utc` is the replay's conservative resolution-observation cutoff, not a claim that the exchange settlement occurred at that instant; exchange settlement timestamps remain in the verified resolution evidence.",
        "",
    ]
    return "\n".join(lines)


def _jsonl_bytes(rows: Iterable[dict[str, Any]]) -> bytes:
    return "".join(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
                   for row in rows).encode("utf-8")


def _jsonl_sha256(rows: Iterable[dict[str, Any]]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def _validate_replay_resolutions(path: str | Path) -> dict[str, int]:
    """Refuse incomplete or ambiguous replay inputs instead of dropping rows."""
    from .strategy_lab.data import load_resolutions

    path = Path(path)
    if not path.is_file():
        raise ValueError(f"replay resolutions file does not exist: {path}")
    rows: list[dict[str, Any]] = []
    bad_json = 0
    invalid = 0
    duplicates = 0
    seen: set[str] = set()
    errors: list[str] = []
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                bad_json += 1
                errors.append(f"line {line_number}: bad_json")
                continue
            if not isinstance(row, dict):
                invalid += 1
                errors.append(f"line {line_number}: non_object")
                continue
            rows.append(row)
            ticker = str(row.get("ticker") or "")
            if ticker in seen:
                duplicates += 1
                errors.append(f"line {line_number}: duplicate_ticker")
            if ticker:
                seen.add(ticker)
            results = {str(row.get(key) or "").strip().lower()
                       for key in ("result", "resolved_yes_no") if row.get(key) not in (None, "")}
            detected = parse_timestamp(row.get("detected_at") or row.get("retrieved_at") or row.get("ts"))
            verification_status = str(row.get("verification_status") or "").lower()
            valid = bool(
                ticker and len(results) == 1 and results <= {"yes", "no"}
                and str(row.get("status") or "").lower() in FINAL_STATUSES
                and detected is not None and str(row.get("source") or "").startswith("kalshi_demo")
                and verification_status in VERIFIED_STATUSES
                and _verified_exchange_row(row)
            )
            if not valid:
                invalid += 1
                errors.append(f"line {line_number}: unverified_or_invalid")
    if bad_json or invalid or duplicates or not rows:
        raise ValueError(
            f"refusing replay with unverified, invalid, duplicate, or empty resolutions: "
            f"bad_json={bad_json}, invalid={invalid}, duplicates={duplicates}, rows={len(rows)}; "
            f"{errors[:5]}"
        )
    resolutions, counters = load_resolutions(path)
    rejected = {key: counters.get(key, 0) for key in ("bad_json", "invalid", "unverified", "duplicates")
                if counters.get(key, 0)}
    if not resolutions or rejected:
        raise ValueError(f"refusing replay after resolution loader validation: {rejected}")
    return counters


def _near_miss_summary(rows: list[dict[str, Any]], *, ledger_retained: bool) -> dict[str, Any]:
    failed_gates: Counter[str] = Counter()
    for row in rows:
        for gate in row.get("failed_gates") or []:
            if isinstance(gate, str):
                failed_gates[gate] += 1
    return {
        "schema": "category4.near_misses.v1",
        "rows": len(rows),
        "rows_sha256": _jsonl_sha256(rows),
        "ledger_retained": ledger_retained,
        "by_scope": dict(sorted(Counter(str(row.get("scope") or "unknown") for row in rows).items())),
        "by_strategy": dict(sorted(Counter(str(row.get("strategy_id") or "unknown") for row in rows).items())),
        "by_decision": dict(sorted(Counter(str(row.get("decision") or "unknown") for row in rows).items())),
        "failed_gates": dict(sorted(failed_gates.items())),
        "note": "The digest covers every near-miss row. Set include_near_miss_ledger to retain the full JSONL; compact mode stores this summary instead.",
    }


def replay_command(args: argparse.Namespace) -> int:
    from .strategy_lab.runner import run_experiment

    resolutions_path = Path(args.resolutions).resolve()
    resolution_counters = _validate_replay_resolutions(resolutions_path)
    payload = run_experiment(root=Path(args.root).resolve(), archive=Path(args.archive).resolve(),
                             resolutions_path=resolutions_path, write=False,
                             bootstrap_iterations=args.bootstrap_iterations, spec_set="v2",
                             include_ledgers=True)
    positions = position_audit_rows(payload)
    near_misses = payload.get("near_miss_rows", [])
    include_near_ledger = bool(getattr(args, "include_near_miss_ledger", False))
    # Keep ledgers out of the compact run payload; they are separate artifacts.
    compact = {key: value for key, value in payload.items()
               if key not in {"position_rows", "near_miss_rows"}}
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    def dump_bytes(value: Any, *, indent: int | None = None) -> bytes:
        return (json.dumps(value, indent=indent, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")

    run_bytes = dump_bytes(compact, indent=2)
    position_bytes = _jsonl_bytes(positions)
    run_path = artifact_path(out, "category4_replay", run_bytes, "json")
    position_path = artifact_path(out, "category4_position_audit", position_bytes, "jsonl")
    run_path.write_bytes(run_bytes)
    position_path.write_bytes(position_bytes)

    near_path = None
    if include_near_ledger:
        near_bytes = _jsonl_bytes(near_misses)
        near_path = artifact_path(out, "category4_near_misses", near_bytes, "jsonl")
        near_path.write_bytes(near_bytes)
    near_summary = _near_miss_summary(near_misses, ledger_retained=include_near_ledger)
    near_summary["ledger"] = near_path.as_posix() if near_path else None
    near_summary_bytes = dump_bytes(near_summary, indent=2)
    near_summary_path = artifact_path(out, "category4_near_miss_summary", near_summary_bytes, "json")
    near_summary_path.write_bytes(near_summary_bytes)
    near_output = near_path or near_summary_path

    collection_summary = None
    if args.collection_summary:
        collection_summary = json.loads(Path(args.collection_summary).read_text())
    audit_rows = read_jsonl(args.audit) if args.audit else None
    # Pass the full payload to the renderer so entry/exit rows are present;
    # the compact payload is reserved for the smaller run artifact.
    report = render_category_report(payload, audit_rows, collection_summary)
    report_bytes = report.encode("utf-8")
    report_dir = Path(args.report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = artifact_path(report_dir, "CATEGORY4_RESEARCH", report_bytes, "md")
    report_path.write_bytes(report_bytes)
    stable_report = report_dir / "CATEGORY4_RESEARCH.md"
    stable_report.write_bytes(report_bytes)
    replay_checkpoint_stable = out / "replay_checkpoint.json"
    summary = {
        "schema": "category4.replay.v1", "run_id": payload.get("run_id"),
        "generated_at": payload.get("generated_at"), "execution_policy": payload.get("execution_policy"),
        "inputs": payload.get("inputs"), "split": payload.get("split"),
        "resolution_counters": resolution_counters,
        "outputs": {"run": run_path.as_posix(), "positions": position_path.as_posix(),
                    "near_misses": near_output.as_posix(), "near_miss_summary": near_summary_path.as_posix(),
                    "near_miss_ledger": near_path.as_posix() if near_path else None,
                    "report": report_path.as_posix(), "stable_report": stable_report.as_posix(),
                    "checkpoint": replay_checkpoint_stable.as_posix()},
        "hashes": {"run_sha256": hashlib.sha256(run_bytes).hexdigest(),
                   "positions_sha256": hashlib.sha256(position_bytes).hexdigest(),
                   "near_misses_rows_sha256": _jsonl_sha256(near_misses),
                   "near_miss_summary_sha256": hashlib.sha256(near_summary_bytes).hexdigest(),
                   "report_sha256": hashlib.sha256(report_bytes).hexdigest()},
        "position_rows": len(positions), "near_miss_rows": len(near_misses),
        "near_miss_ledger_retained": include_near_ledger, "orders_placed": 0,
    }
    summary_bytes = dump_bytes(summary, indent=2)
    summary_path = artifact_path(out, "category4_replay_summary", summary_bytes, "json")
    summary_path.write_bytes(summary_bytes)
    checkpoint = {"schema": "category4.replay_checkpoint.v1", "generated_at": summary["generated_at"],
                  "replay": summary, "execution_policy": "PAPER_RESEARCH_ONLY_NO_ORDERS"}
    checkpoint_bytes = dump_bytes(checkpoint, indent=2)
    checkpoint_path = artifact_path(out, "category4_replay_checkpoint", checkpoint_bytes, "json")
    checkpoint_path.write_bytes(checkpoint_bytes)
    replay_checkpoint_stable.write_bytes(checkpoint_bytes)
    print(json.dumps({"run": run_path.as_posix(), "report": report_path.as_posix(),
                      "near_miss_summary": near_summary_path.as_posix(),
                      "checkpoint": checkpoint_path.as_posix(),
                      "positions": len(positions), "near_misses": len(near_misses),
                      "near_miss_ledger_retained": include_near_ledger, "orders_placed": 0}, indent=2, sort_keys=True))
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
    replay = sub.add_parser("replay", help="offline frozen-v2 category replay and leaderboard")
    replay.add_argument("--root", default=".")
    replay.add_argument("--archive", default=str(DEFAULT_ARCHIVE))
    replay.add_argument("--resolutions", required=True,
                        help="verified resolution JSONL produced by collect")
    replay.add_argument("--audit", default="", help="optional collection audit JSONL")
    replay.add_argument("--collection-summary", default="",
                        help="optional collection summary JSON")
    replay.add_argument("--out-dir", default=str(DEFAULT_REPLAY_OUT),
                        help="isolated replay output namespace (default: data/category4/replay)")
    replay.add_argument("--report-dir", default=str(DEFAULT_REPLAY_REPORT),
                        help="isolated report namespace (default: reports/category4)")
    replay.add_argument("--bootstrap-iterations", type=int, default=1000)
    replay.add_argument("--include-near-miss-ledger", action="store_true",
                        help="retain the full near-miss JSONL (potentially large; compact summary is the default)")
    replay.set_defaults(func=replay_command)
    coverage = sub.add_parser("coverage", help="offline category coverage and freshness snapshot")
    coverage.add_argument("--verified", required=True)
    coverage.add_argument("--probe", default="data/category_probe/category_probe__sh41d75d7f.json")
    coverage.add_argument("--db", default="data/savehumanity.db")
    coverage.add_argument("--out-dir", default=str(DEFAULT_OUT))
    coverage.set_defaults(func=coverage_command)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
