#!/usr/bin/env python3
"""Read-only canonical market-book and full-game leg identity census.

Session arena/24f09b77.  This does not modify the claimed canonical modules or
DB.  ``close_time_passed`` is not represented as a verified exchange status:
the canonical markets table has no status column.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/savehumanity.db"
OUT = ROOT / "data/market_book_audit__sh24f09b77.json"
FULL_GAME_SERIES = ("KXNBAGAME", "KXNFLGAME", "KXNCAAFGAME",
                    "KXNCAAMBGAME", "KXNCAAWBGAME")
MONTHS = {m: i + 1 for i, m in enumerate(
    ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"))}


def sha256() -> str:
    return hashlib.sha256(DB.read_bytes()).hexdigest()


def number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def close_epoch(value):
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        result = float(value)
        return result / 1000.0 if result > 1e12 else result
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.timestamp()


def book_shape(row) -> str:
    bid, ask = number(row["yes_bid"]), number(row["yes_ask"])
    if bid is None and ask is None:
        return "both_missing_or_nonnumeric"
    if bid is None or ask is None:
        return "one_sided_or_nonnumeric"
    if not (0.0 <= bid <= 1.0 and 0.0 <= ask <= 1.0):
        return "out_of_range"
    if bid > ask:
        return "crossed"
    if ask <= 0.0:
        return "no_positive_ask"
    if ask >= 1.0:
        return "ask_at_or_above_one"
    return "valid_two_sided_shape"


def event_date_valid(series: str, event_ticker: str) -> bool:
    prefix = (series or "") + "-"
    if not event_ticker.startswith(prefix):
        return False
    raw = event_ticker[len(prefix):]
    if len(raw) < 8:
        return False
    yy, mon, dd = raw[:2], raw[2:5], raw[5:7]
    if not (yy.isdigit() and dd.isdigit() and mon in MONTHS and raw[7:]):
        return False
    try:
        datetime(2000 + int(yy), MONTHS[mon], int(dd), tzinfo=timezone.utc)
    except ValueError:
        return False
    return True


def main() -> int:
    before = sha256()
    uri = f"file:{DB.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    rows = [dict(r) for r in conn.execute(
        "SELECT ticker,event_ticker,series_ticker,title,yes_bid,yes_ask,close_time,"
        "retrieved_at,game_id,side_team,market_kind FROM markets")]
    retrieved = [number(r["retrieved_at"]) for r in rows]
    retrieved = [v for v in retrieved if v is not None]
    latest_retrieval = max(retrieved) if retrieved else None
    audit_time = datetime.now(timezone.utc).timestamp()

    shapes = Counter(book_shape(r) for r in rows)
    shape_examples = defaultdict(list)
    simple_pass = 0
    identity = Counter()
    identity_examples = defaultdict(list)
    full_rows = []
    for row in rows:
        shape = book_shape(row)
        if len(shape_examples[shape]) < 5:
            shape_examples[shape].append(row["ticker"])
        bid, ask = number(row["yes_bid"]), number(row["yes_ask"])
        if bid is not None and ask is not None and bid > 0 and ask < 1 and bid <= ask:
            simple_pass += 1
        ticker = str(row["ticker"] or "")
        event = str(row["event_ticker"] or "")
        series = str(row["series_ticker"] or "")
        if not ticker:
            identity["missing_ticker"] += 1
        if not event:
            identity["missing_event_ticker"] += 1
        if not series:
            identity["missing_series_ticker"] += 1
        synthetic = ("SEED" in ticker.upper() or "SEED" in event.upper()
                     or "synthetic" in str(row["title"] or "").lower())
        if synthetic:
            identity["explicit_synthetic_seed_rows"] += 1
        if event and not ticker.startswith(event + "-"):
            key = ("ticker_event_prefix_mismatch_synthetic" if synthetic
                   else "ticker_event_prefix_mismatch_non_synthetic")
            identity[key] += 1
            if len(identity_examples[key]) < 5:
                identity_examples[key].append({"ticker": ticker, "event_ticker": event})
        if series and not ticker.startswith(series + "-"):
            identity["ticker_series_prefix_mismatch"] += 1
        if series in FULL_GAME_SERIES:
            full_rows.append(row)
            if not event_date_valid(series, event):
                identity["full_game_invalid_event_date_or_shape"] += 1
            if event and not ticker.startswith(event + "-"):
                identity["full_game_ticker_event_prefix_mismatch"] += 1

    def at_time(label, epoch):
        close_counts = Counter()
        valid_unexpired = 0
        valid_passed = 0
        valid_unknown_close = 0
        for row in rows:
            close = close_epoch(row["close_time"])
            if close is None:
                status = "missing_or_invalid_close_time"
            elif close <= epoch:
                status = "close_time_passed"
            else:
                status = "close_time_future"
            close_counts[status] += 1
            if book_shape(row) == "valid_two_sided_shape":
                if status == "close_time_future":
                    valid_unexpired += 1
                elif status == "close_time_passed":
                    valid_passed += 1
                else:
                    valid_unknown_close += 1
        return {
            "as_of": datetime.fromtimestamp(epoch, timezone.utc).isoformat(),
            "close_time_counts": dict(sorted(close_counts.items())),
            "valid_book_shape_and_close_future": valid_unexpired,
            "valid_book_shape_but_close_passed": valid_passed,
            "valid_book_shape_with_unknown_close": valid_unknown_close,
            "warning": "Not a tradability verdict: exchange status and verified event linkage are separate.",
        }

    leg_groups = defaultdict(list)
    for row in full_rows:
        if row["event_ticker"]:
            leg_groups[row["event_ticker"]].append(row)
    leg_summary = Counter()
    leg_examples = defaultdict(list)
    for event, legs in leg_groups.items():
        tickers = {str(r["ticker"] or "") for r in legs}
        suffixes = {t.rsplit("-", 1)[-1] for t in tickers if "-" in t}
        if len(tickers) == 1:
            kind = "one_listed_leg"
        elif len(tickers) == 2 and len(suffixes) == 2:
            kind = "two_distinct_leg_candidates"
            if all(re.search(r"\bwin(?:s)?\b", str(r["title"] or ""), re.I) for r in legs):
                kind = "two_win_title_leg_candidates"
        else:
            kind = "ambiguous_leg_group"
        leg_summary[kind] += 1
        if len(leg_examples[kind]) < 5:
            leg_examples[kind].append({"event_ticker": event, "tickers": sorted(tickers)})

    full_identity = {
        "rows": len(full_rows),
        "by_series": dict(sorted(Counter(r["series_ticker"] for r in full_rows).items())),
        "rows_with_game_id": sum(bool(r["game_id"]) for r in full_rows),
        "rows_with_side_team": sum(bool(r["side_team"]) for r in full_rows),
        "rows_with_moneyline_kind": sum(r["market_kind"] == "moneyline" for r in full_rows),
        "rows_without_game_id": sum(not bool(r["game_id"]) for r in full_rows),
        "linked_rows_by_series": dict(sorted(Counter(
            r["series_ticker"] for r in full_rows if r["game_id"]).items())),
        "event_group_count": len(leg_groups),
        "leg_group_classification": dict(sorted(leg_summary.items())),
        "leg_group_examples": dict(leg_examples),
        "warning": "Leg candidates are not home/away verified without a sourced club-code map and exact event identity.",
    }
    latest_iso = (datetime.fromtimestamp(latest_retrieval, timezone.utc).isoformat()
                  if latest_retrieval is not None else None)
    temporal = {
        "at_latest_retrieval": at_time("latest_retrieval", latest_retrieval or audit_time),
        "at_audit_time": at_time("audit", audit_time),
    }
    assert sum(shapes.values()) == len(rows)
    assert simple_pass <= shapes["valid_two_sided_shape"]
    for snapshot in temporal.values():
        assert (snapshot["valid_book_shape_and_close_future"]
                + snapshot["valid_book_shape_but_close_passed"]
                + snapshot["valid_book_shape_with_unknown_close"]
                == shapes["valid_two_sided_shape"])
    grouped_full_rows = sum(len(legs) for legs in leg_groups.values())
    assert (grouped_full_rows + sum(not bool(r["event_ticker"]) for r in full_rows)
            == len(full_rows))

    result = {
        "audit_schema": "sh24f09b77-market-book-v1",
        "generated_at": datetime.fromtimestamp(audit_time, timezone.utc).isoformat(),
        "source_db": "data/savehumanity.db",
        "source_db_sha256_before": before,
        "mode": "SQLite mode=ro + PRAGMA query_only; no network or orders",
        "row_count": len(rows),
        "latest_retrieved_at": latest_iso,
        "latest_retrieval_age_hours_at_audit": ((audit_time - latest_retrieval) / 3600
                                                  if latest_retrieval is not None else None),
        "book_shape_counts": dict(sorted(shapes.items())),
        "book_shape_examples": dict(shape_examples),
        "legacy_simple_screen_pass_count": simple_pass,
        "valid_two_sided_shape_count": shapes["valid_two_sided_shape"],
        "identity_counts": dict(sorted(identity.items())),
        "identity_examples": dict(identity_examples),
        "full_game_identity": full_identity,
        **temporal,
        "internal_consistency_checks": "passed",
        "limitations": [
            "markets has no exchange status column; close_time_passed is not a verified closed status.",
            "A valid numeric book shape is not sufficient for order eligibility.",
            "Full-game leg groups do not prove complementary YES/NO economics or home/away identity.",
            "Stored quotes are stale unless latest_retrieval_age_hours_at_audit is acceptably small.",
        ],
    }
    conn.close()
    after = sha256()
    if after != before:
        raise RuntimeError("source DB hash changed during read-only audit")
    result["source_db_sha256_after"] = after
    result["source_db_unchanged"] = True
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
