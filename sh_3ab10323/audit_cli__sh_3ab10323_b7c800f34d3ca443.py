"""Read-only, offline audit and report generator for the isolated pack.

Usage:
    python -m sh_3ab10323.audit_cli__sh_3ab10323_b7c800f34d3ca443 \
        --db data/savehumanity.db --output-dir research/arena-3ab10323

The SQLite connection is opened with mode=ro and query_only=ON.  This module
has no order, cancellation, settlement, or database-write entry point.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence
from .provenance__sh_3ab10323_0b60f2715b7a55e5 import (
    OFFICIAL_HOSTS, SHA256_RE, ProvenanceError, validate_source_url,
)
from .research_engine__sh_3ab10323_3e98617b33e49c53 import (
    correlation, correlation_summary, jump_events, time_to_seconds,
)

SESSION_ID = "arena/3ab10323-savehumanity"
CLAIM_ISSUE = 258
GENESIS = "0" * 64
SYNTHETIC_RE = re.compile(r"(?:^|[^A-Z0-9])(?:SEED|SYN|SYNTHETIC)(?:[^A-Z0-9]|$)", re.I)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def open_readonly(db_path: str | Path) -> sqlite3.Connection:
    """Open an existing database without creating or modifying it."""
    path = Path(db_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"database does not exist: {path}")
    # Path.as_uri quotes spaces and other special characters correctly.
    uri = path.as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn


def _rows(conn: sqlite3.Connection, sql: str, params: Sequence[Any] = ()) -> list[dict]:
    return [dict(row) for row in conn.execute(sql, params).fetchall()]


def _count(conn: sqlite3.Connection, table: str) -> int:
    # Table names are internal constants, never user-supplied SQL identifiers.
    return int(conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0])


def _tables(conn: sqlite3.Connection) -> set[str]:
    return {row[0] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )}


def _finite(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _text(value: Any) -> str:
    return "" if value is None else str(value)


def is_synthetic(record: Mapping[str, Any]) -> bool:
    """Conservatively identify explicit seed/synthetic fixture records.

    A demo ticker alone is not called synthetic.  Related game/market/signal
    fields are passed by the audit when available so synthetic evidence is not
    silently mixed into performance rankings.
    """
    fields = ("source", "ticker", "game_id", "team", "player", "name", "notes",
              "reason", "entry_reason", "exit_reason", "decision_reason")
    text = " ".join(_text(record.get(key)) for key in fields).upper()
    return bool(SYNTHETIC_RE.search(text)) or "SEED_SYNTHETIC" in text


def official_final_evidence(game: Mapping[str, Any]) -> bool:
    """Independently check the stored final's provenance and score arithmetic.

    The legacy ``games`` table has no source URL, payload hash, or payload
    verification marker, so a stored ``verified=1`` flag by itself is
    deliberately insufficient.  New ingestion should add all three; until then
    the audit reports no verified final rather than laundering an unverified
    flag into a settlement claim.
    """
    if game.get("status") != "final" or game.get("verified") != 1:
        return False
    source_url = game.get("source_url")
    if not source_url and _text(game.get("source")).startswith("https://"):
        source_url = game.get("source")
    if not source_url or not game.get("payload_sha256"):
        return False
    if game.get("payload_verified") not in (True, 1):
        return False
    if not SHA256_RE.fullmatch(str(game["payload_sha256"])):
        return False
    try:
        validate_source_url(_text(source_url), allowed_hosts=OFFICIAL_HOSTS)
    except ProvenanceError:
        return False
    try:
        home_score = float(game["home_score"])
        away_score = float(game["away_score"])
        home_quarters = [float(game[f"q{i}_home"]) for i in range(1, 5)]
        away_quarters = [float(game[f"q{i}_away"]) for i in range(1, 5)]
    except (KeyError, TypeError, ValueError):
        return False
    if not all(math.isfinite(v) for v in [home_score, away_score] + home_quarters + away_quarters):
        return False
    # Optional overtime fields are included when present; absent OT is valid
    # for four-period basketball games.
    home_ot = [game.get("ot_home")] if game.get("ot_home") is not None else []
    away_ot = [game.get("ot_away")] if game.get("ot_away") is not None else []
    try:
        home_ot = [float(v) for v in home_ot]
        away_ot = [float(v) for v in away_ot]
    except (TypeError, ValueError):
        return False
    if not all(math.isfinite(v) for v in home_ot + away_ot):
        return False
    return (sum(home_quarters + home_ot) == home_score
            and sum(away_quarters + away_ot) == away_score)


def official_observation_evidence(row: Mapping[str, Any]) -> bool:
    """Require official host + payload hash for a weather observation."""
    source_url = row.get("source_url")
    if not source_url and _text(row.get("source")).startswith("https://"):
        source_url = row.get("source")
    if not source_url or not row.get("payload_sha256"):
        return False
    if row.get("payload_verified") not in (True, 1):
        return False
    if not SHA256_RE.fullmatch(str(row["payload_sha256"])):
        return False
    try:
        validate_source_url(_text(source_url), allowed_hosts=OFFICIAL_HOSTS)
    except ProvenanceError:
        return False
    return True


def _json_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]
    text = str(value).strip()
    if not text:
        return []
    if text.startswith("["):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(v) for v in parsed]
        except json.JSONDecodeError:
            pass
    return [part for part in re.split(r"[\s,]+", text) if part]


def _links(value: Any) -> list[str]:
    return sorted({item for item in _json_list(value) if item.startswith("https://")})


def _escape(value: Any) -> str:
    return _text(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _md_table(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    lines.extend("| " + " | ".join(_escape(value) for value in row) + " |" for row in rows)
    return "\n".join(lines)


def _ledger_entry_hash(prev_hash: str, ts: float, kind: str, payload: str) -> str:
    material = f"{prev_hash}|{float(ts):.6f}|{kind}|{payload}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def verify_ledger(conn: sqlite3.Connection) -> dict:
    """Recompute the canonical hash chain without changing any rows."""
    if "ledger" not in _tables(conn):
        return {"ok": False, "entries": 0, "first_bad_seq": None,
                "reason": "ledger table is absent"}
    previous = GENESIS
    count = 0
    for row in conn.execute("SELECT seq, ts, kind, payload, prev_hash, entry_hash FROM ledger ORDER BY seq"):
        count += 1
        if row["prev_hash"] != previous:
            return {"ok": False, "entries": count, "first_bad_seq": row["seq"],
                    "reason": f"prev_hash mismatch at seq {row['seq']}"}
        expected = _ledger_entry_hash(row["prev_hash"], row["ts"], row["kind"], row["payload"])
        if expected != row["entry_hash"]:
            return {"ok": False, "entries": count, "first_bad_seq": row["seq"],
                    "reason": f"entry_hash mismatch at seq {row['seq']}"}
        previous = row["entry_hash"]
    return {"ok": True, "entries": count, "first_bad_seq": None,
            "reason": "", "head_hash": previous}


def verify_preregistrations(conn: sqlite3.Connection) -> list[dict]:
    if "preregistrations" not in _tables(conn):
        return []
    result = []
    for row in _rows(conn, "SELECT strategy_id, payload, payload_sha256, frozen_at FROM preregistrations ORDER BY strategy_id"):
        payload = _text(row.get("payload"))
        actual = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        try:
            parsed = json.loads(payload)
        except json.JSONDecodeError:
            parsed = None
        account_demo = bool(parsed and "demo" in _text(parsed.get("account")).lower())
        staking_policy = _text(parsed.get("staking")) if parsed else ""
        legacy_ladder = any(token in staking_policy.lower() for token in ("ladder", "clamp", "kelly", "floor("))
        result.append({
            "strategy_id": row["strategy_id"], "frozen_at": row["frozen_at"],
            "payload_sha256_matches": actual == row.get("payload_sha256"),
            "computed_sha256": actual, "stored_sha256": row.get("payload_sha256"),
            "valid_json": parsed is not None, "account_declares_demo": account_demo,
            "legacy_fractional_staking_policy": legacy_ladder,
            "standardized_one_unit_policy": not legacy_ladder,
            "review_required": (actual != row.get("payload_sha256") or not account_demo
                                or legacy_ladder),
            # The payload is strategy policy, not a credential.  Keep it in the
            # machine-readable audit so frozen thresholds can be inspected.
            "payload": parsed if parsed is not None else payload,
        })
    return result


def _source_inventory(conn: sqlite3.Connection) -> list[dict]:
    tables = _tables(conn)
    inventory = []
    for table in ("games", "players", "team_stats", "markets", "price_ticks", "weather_revisions", "weather_actuals", "injuries"):
        if table not in tables:
            continue
        columns = {row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')}
        if "source" not in columns:
            continue
        for row in conn.execute(f'SELECT source, COUNT(*) AS n FROM "{table}" GROUP BY source ORDER BY source'):
            source = _text(row["source"]) or "(missing)"
            item = {"table": table, "source": source, "rows": row["n"]}
            if table == "games":
                games_for_source = _rows(conn, "SELECT * FROM games WHERE source IS ?", (row["source"],))
                item["stored_verified_final_rows"] = sum(
                    g.get("status") == "final" and g.get("verified") == 1 for g in games_for_source
                )
                item["verified_final_rows"] = sum(official_final_evidence(g) for g in games_for_source)
            inventory.append(item)
    return inventory


def _signal_reports(conn: sqlite3.Connection) -> list[dict]:
    if "signals" not in _tables(conn):
        return []
    gate_sql = ""
    if "validation_gates" in _tables(conn):
        gate_sql = """
        LEFT JOIN validation_gates v ON v.signal_id=s.id
        """
    if "validation_gates" in _tables(conn):
        query = f"""
            SELECT s.*, COUNT(v.id) AS gate_rows,
                   COALESCE(SUM(CASE WHEN v.passed=1 THEN 1 ELSE 0 END),0) AS gate_passes,
                   COALESCE(SUM(CASE WHEN v.passed=0 THEN 1 ELSE 0 END),0) AS gate_failures,
                   GROUP_CONCAT(CASE WHEN v.passed=0 THEN v.gate_name END) AS failed_gate_names
            FROM signals s {gate_sql} GROUP BY s.id ORDER BY s.id
        """
    else:
        query = """SELECT s.*, 0 AS gate_rows, 0 AS gate_passes, 0 AS gate_failures,
                          NULL AS failed_gate_names FROM signals s ORDER BY s.id"""
    reports = []
    for row in _rows(conn, query):
        gates = _rows(conn, "SELECT gate_name, passed, value, detail FROM validation_gates WHERE signal_id=? ORDER BY gate_name", (row["id"],)) if "validation_gates" in _tables(conn) else []
        failed = [g["gate_name"] for g in gates if not g["passed"]]
        hard_names = {"PROVENANCE", "RISK_LIMITS", "STATUS", "LINE", "SOURCE_OFFICIAL", "STATUS_NOT_UNKNOWN", "LINE_NOT_CROSSED"}
        hard_failed = [name for name in failed if name.upper() in hard_names]
        pass_rate = row["gate_passes"] / row["gate_rows"] if row["gate_rows"] else None
        related = {key: row.get(key) for key in ("game_id", "ticker", "strategy_id")}
        synthetic = is_synthetic(related)
        reports.append({
            "id": row["id"], "ts": row.get("ts"), "game_id": row.get("game_id"),
            "ticker": row.get("ticker"), "strategy_id": row.get("strategy_id"),
            "side": row.get("side"), "model_prob": row.get("model_prob"),
            "market_prob": row.get("market_prob"), "price_usd": row.get("price_usd"),
            "ev_per_contract": row.get("ev_per_contract"), "units": row.get("units"),
            "decision": row.get("decision"), "decision_reason": row.get("decision_reason"),
            "gate_rows": row["gate_rows"], "gate_passes": row["gate_passes"],
            "gate_failures": row["gate_failures"], "gate_pass_rate": pass_rate,
            "failed_gates": failed, "hard_gate_failures": hard_failed,
            "synthetic_evidence": synthetic,
            "audit_assessment": (
                "REJECTION_RECORDED" if str(row.get("decision", "")).upper() in {"REJECT", "NO_TRADE"}
                else "DEMO_CANDIDATE_UNVERIFIED"
            ),
            "review_required": bool(hard_failed or synthetic),
            "gates": gates,
        })
    return reports


def _game_lookup(conn: sqlite3.Connection) -> dict[str, dict]:
    if "games" not in _tables(conn):
        return {}
    return {row["game_id"]: row for row in _rows(conn, "SELECT * FROM games")}


def _trade_reports(conn: sqlite3.Connection, signals: list[dict]) -> tuple[list[dict], dict]:
    if "trades" not in _tables(conn):
        return [], {"duplicate_client_order_ids": [], "exact_duplicate_rows": 0}
    signal_by_id = {s["id"]: s for s in signals}
    games = _game_lookup(conn)
    markets = {}
    if "markets" in _tables(conn):
        markets = {r["ticker"]: r for r in _rows(conn, "SELECT ticker, game_id, market_kind, side_team, line, source FROM markets")}
    settlements = {}
    if "settlements" in _tables(conn):
        settlements = {r["trade_id"]: r for r in _rows(conn, "SELECT * FROM settlements")}
    trades = _rows(conn, "SELECT * FROM trades ORDER BY id")
    client_ids = Counter(_text(t.get("client_order_id")) for t in trades if t.get("client_order_id"))
    duplicate_client_ids = sorted(key for key, n in client_ids.items() if n > 1)
    exact_keys = Counter(
        (t.get("ticker"), t.get("side"), t.get("contracts"), t.get("price_usd"), t.get("placed_at"))
        for t in trades
    )
    exact_duplicates = sum(n - 1 for n in exact_keys.values() if n > 1)
    reports = []
    for trade in trades:
        signal = signal_by_id.get(trade.get("signal_id"), {})
        market = markets.get(trade.get("ticker"), {})
        game_id = market.get("game_id") or signal.get("game_id")
        game = games.get(game_id, {})
        verified_final = official_final_evidence(game) if game else False
        settlement = settlements.get(trade.get("id"))
        # A closed/local PnL field is not a verified settlement.  Only an
        # outcome plus an official final (and preferably a settlement row) is
        # eligible for verified performance aggregates.
        outcome = _text(trade.get("outcome")).lower()
        settlement_matches = bool(
            settlement and settlement.get("game_id") == game_id
            and _text(settlement.get("outcome")).lower() in {"win", "loss", "won", "lost"}
        )
        verified_outcome = outcome in {"win", "loss", "won", "lost"} and verified_final and settlement_matches
        verified_pnl = _finite(trade.get("pnl_usd")) if verified_outcome else None
        stored_pnl = _finite(trade.get("pnl_usd"))
        related = {"source": trade.get("source"), "ticker": trade.get("ticker"),
                   "game_id": game_id, "entry_reason": trade.get("entry_reason"),
                   "exit_reason": trade.get("exit_reason")}
        synthetic = is_synthetic(related) or is_synthetic(signal) or is_synthetic(market)
        flags = []
        if not verified_final:
            flags.append("NO_OFFICIAL_VERIFIED_FINAL")
        if not verified_outcome:
            flags.append("PNL_NOT_VERIFIED_SETTLEMENT")
        if synthetic:
            flags.append("SYNTHETIC_OR_SEED_EVIDENCE")
        if trade.get("source") == "kalshi_demo" and not trade.get("kalshi_order_id"):
            flags.append("DEMO_ORDER_ID_MISSING")
        if trade.get("client_order_id") in duplicate_client_ids:
            flags.append("DUPLICATE_CLIENT_ORDER_ID")
        if settlement and not verified_final:
            flags.append("SETTLEMENT_WITHOUT_OFFICIAL_FINAL")
        if settlement and not settlement_matches:
            flags.append("SETTLEMENT_GAME_OR_OUTCOME_MISMATCH")
        reports.append({
            "id": trade.get("id"), "signal_id": trade.get("signal_id"),
            "client_order_id": trade.get("client_order_id"), "ticker": trade.get("ticker"),
            "strategy_id": trade.get("strategy_id"), "category": trade.get("category"),
            "league": trade.get("league"), "side": trade.get("side"),
            "contracts": trade.get("contracts"), "price_usd": trade.get("price_usd"),
            "units": trade.get("units"), "status": trade.get("status"),
            "source": trade.get("source"), "kalshi_order_id_present": bool(trade.get("kalshi_order_id")),
            "placed_at": trade.get("placed_at"), "settled_at": trade.get("settled_at"),
            "entry_reason": trade.get("entry_reason"), "exit_reason": trade.get("exit_reason"),
            "signal_decision": signal.get("decision"), "signal_reason": signal.get("decision_reason"),
            "gate_passes": signal.get("gate_passes"), "gate_rows": signal.get("gate_rows"),
            "failed_gates": signal.get("failed_gates", []),
            "game_id": game_id, "game_status": game.get("status"),
            "game_verified": game.get("verified"), "verified_final": verified_final,
            "outcome": trade.get("outcome"), "stored_pnl_usd": stored_pnl,
            "verified_outcome": verified_outcome, "verified_pnl_usd": verified_pnl,
            "settlement_record_present": bool(settlement),
            "synthetic_evidence": synthetic, "review_flags": flags,
            "review_required": bool(flags),
        })
    duplicate_info = {"duplicate_client_order_ids": duplicate_client_ids,
                      "exact_duplicate_rows": exact_duplicates}
    return reports, duplicate_info


def _rankings(trades: list[dict]) -> dict:
    """Separate stored PnL exploration from verified-settlement performance."""
    by_strategy: dict[str, list[dict]] = defaultdict(list)
    by_event: dict[str, list[dict]] = defaultdict(list)
    for trade in trades:
        by_strategy[_text(trade.get("strategy_id")) or "UNASSIGNED"].append(trade)
        by_event[_text(trade.get("category")) or _text(trade.get("league")) or "UNKNOWN"].append(trade)

    def finalize(groups: Mapping[str, list[dict]]) -> list[dict]:
        output = []
        for name, items in groups.items():
            verified = [t for t in items if t.get("verified_outcome") and t.get("verified_pnl_usd") is not None]
            stored = [t for t in items if t.get("stored_pnl_usd") is not None]
            def pnl_stats(rows: list[dict], field: str) -> dict:
                pnl = sum(float(t[field]) for t in rows)
                stake = sum(abs(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0)) for t in rows)
                return {"n": len(rows), "pnl_usd": pnl, "stake_usd": stake,
                        "roi": pnl / stake if stake else None,
                        "wins": sum(float(t[field]) > 0 for t in rows)}
            output.append({
                "name": name, "trades": len(items),
                "stored_pnl": pnl_stats(stored, "stored_pnl_usd"),
                "verified_settled": pnl_stats(verified, "verified_pnl_usd"),
                "open_or_unverified": len(items) - len(verified),
                "review_required": any(t.get("review_required") for t in items),
            })
        return sorted(output, key=lambda r: (-r["trades"], r["name"]))

    ranked_trades = sorted(
        [t for t in trades if t.get("verified_pnl_usd") is not None],
        key=lambda t: float(t["verified_pnl_usd"]), reverse=True,
    )
    return {"by_strategy": finalize(by_strategy), "by_event_type": finalize(by_event),
            "ranked_verified_trades": ranked_trades,
            "note": "Stored closed PnL is exploratory only; verified ROI requires an official final and outcome."}


def _price_analysis(conn: sqlite3.Connection) -> dict:
    if "price_ticks" not in _tables(conn):
        return {"tickers": [], "jumps": [], "moves": [], "limitations": ["price_ticks table absent"]}
    moves = _rows(conn, "SELECT ticker, ts, from_price, to_price, move_usd, news_urls, news_status, notes FROM price_moves ORDER BY ticker, ts") if "price_moves" in _tables(conn) else []
    moves_by_ticker: dict[str, list[dict]] = defaultdict(list)
    for move in moves:
        moves_by_ticker[_text(move.get("ticker"))].append(move)
    ticks_by_ticker: dict[str, list[dict]] = defaultdict(list)
    for row in conn.execute("SELECT ticker, ts, yes_bid, yes_ask, yes_mid, last_price, source FROM price_ticks ORDER BY ticker, ts, id"):
        ticks_by_ticker[_text(row["ticker"])].append(dict(row))
    summaries = []
    all_jumps = []
    for ticker, ticks in sorted(ticks_by_ticker.items()):
        ticker_moves = moves_by_ticker.get(ticker, [])
        move_times = [time_to_seconds(m.get("ts")) or 0.0 for m in ticker_moves]
        samples = []
        for tick in ticks:
            t = time_to_seconds(tick.get("ts"))
            price = _finite(tick.get("last_price"))
            if price is None:
                price = _finite(tick.get("yes_mid"))
            if t is None or price is None:
                continue
            links: list[str] = []
            if ticker_moves:
                index = bisect.bisect_left(move_times, t)
                candidates = [move_times[index - 1] if index else None, move_times[index] if index < len(move_times) else None]
                candidates = [v for v in candidates if v is not None]
                if candidates:
                    nearest_time = min(candidates, key=lambda v: abs(v - t))
                    if abs(nearest_time - t) <= 5.0:
                        nearest = min(ticker_moves, key=lambda m: abs((time_to_seconds(m.get("ts")) or 0.0) - t))
                        links = _links(nearest.get("news_urls"))
            samples.append({"time_seconds": t, "price": price, "news_urls": links,
                            "source": tick.get("source")})
        jumps = jump_events(samples, minimum_jump=0.10)
        for jump in jumps:
            jump["ticker"] = ticker
            all_jumps.append(jump)
        times = [s["time_seconds"] for s in samples]
        prices = [s["price"] for s in samples]
        summaries.append({
            "ticker": ticker, "samples": len(samples),
            "first_time_seconds": min(times) if times else None,
            "last_time_seconds": max(times) if times else None,
            "min_price_usd": min(prices) if prices else None,
            "max_price_usd": max(prices) if prices else None,
            "last_price_usd": prices[-1] if prices else None,
            "price_time_pearson_r": correlation(times, prices),
            "jumps_at_least_0_10": len(jumps),
            "max_absolute_jump_usd": max((abs(j["jump_usd"]) for j in jumps), default=None),
            "source": ticks[-1].get("source") if ticks else None,
            "synthetic_evidence": is_synthetic({"ticker": ticker, "source": ticks[-1].get("source") if ticks else ""}),
        })
    all_jumps.sort(key=lambda j: (j["end_time_seconds"], j["ticker"]))
    move_news = Counter(_text(m.get("news_status")) or "MISSING" for m in moves)
    actionable_summaries = [s for s in summaries if s["samples"] >= 2 or s["jumps_at_least_0_10"]]
    return {
        # Most stored tickers have only one observation.  Keep the full jump
        # list but avoid turning a huge one-row-per-ticker dump into a report.
        "tickers": actionable_summaries,
        "all_ticker_count": len(summaries),
        "multi_sample_ticker_count": sum(s["samples"] >= 2 for s in summaries),
        "single_sample_ticker_count": sum(s["samples"] == 1 for s in summaries),
        "jumps": all_jumps, "move_count": len(moves),
        "moves_with_news": [m for m in moves if _links(m.get("news_urls"))],
        "move_news_status_counts": dict(move_news),
        "limitations": [
            "News URLs are copied from stored rows and are not fetched or independently verified.",
            "Price/time correlation is descriptive, not evidence of causation or forecast skill.",
        ],
    }


def _weather_analysis(conn: sqlite3.Connection) -> dict:
    revisions = _rows(conn, "SELECT * FROM weather_revisions ORDER BY ticker, ts") if "weather_revisions" in _tables(conn) else []
    actuals = _rows(conn, "SELECT * FROM weather_actuals ORDER BY ticker, ts") if "weather_actuals" in _tables(conn) else []
    events = _rows(conn, "SELECT * FROM weather_events ORDER BY ticker, event_date") if "weather_events" in _tables(conn) else []
    actual_by_ticker: dict[str, list[dict]] = defaultdict(list)
    for actual in actuals:
        actual_by_ticker[_text(actual.get("ticker"))].append(actual)
    revisions_out = []
    for revision in revisions:
        ticker = _text(revision.get("ticker"))
        candidates = actual_by_ticker.get(ticker, [])
        nearest = None
        if candidates:
            t = time_to_seconds(revision.get("ts"))
            nearest = min(candidates, key=lambda a: abs((time_to_seconds(a.get("ts")) or 0) - (t or 0)))
        error = None
        if nearest is not None:
            f, a = _finite(revision.get("forecast_value")), _finite(nearest.get("actual_value"))
            if f is not None and a is not None:
                error = f - a
        revisions_out.append({
            "ticker": ticker, "ts": revision.get("ts"), "forecast_value": revision.get("forecast_value"),
            "source": revision.get("source"), "payload_sha256": revision.get("payload_sha256"),
            "synthetic_evidence": is_synthetic(revision),
            "nearest_actual_ts": nearest.get("ts") if nearest else None,
            "forecast_minus_actual": error,
            "verified_comparison": bool(
                nearest is not None and error is not None
                and not is_synthetic(revision) and official_observation_evidence(nearest)
            ),
        })
    return {"revisions": revisions_out, "actuals": actuals, "events": events,
            "actual_count": len(actuals),
            "limitations": ["No weather actuals means forecast revisions cannot be scored." if not actuals else "Actuals still require official-source verification."]}


def _parlay_analysis(conn: sqlite3.Connection, signals: list[dict]) -> dict:
    candidates = [s for s in signals if "parlay" in _text(s.get("strategy_id")).lower()
                  or "parlay" in _text(s.get("ticker")).lower()]
    registered = _rows(conn, "SELECT strategy_id FROM preregistrations WHERE strategy_id LIKE '%parlay%' ORDER BY strategy_id") if "preregistrations" in _tables(conn) else []
    # The isolated engine supports leg-level pricing, but the legacy snapshot
    # has no leg payload.  Never invent a naive/rho-adjusted quote for a ticker.
    return {"candidates": candidates, "candidate_count": len(candidates),
            "registered_strategy_ids": [row["strategy_id"] for row in registered],
            "registered_strategy_count": len(registered),
            "pricing_status": "UNAVAILABLE_NO_LEG_LEVEL_PAYLOAD" if candidates or registered else "NO_PARLAY_STRATEGY",
            "limitations": ["A parlay price requires all leg means, lines, standard deviations, directions, and a pre-registered rho."]
            }


def _market_conditions(conn: sqlite3.Connection) -> dict:
    if "markets" not in _tables(conn):
        return {}
    categories = _rows(conn, """SELECT category, league, COUNT(*) AS markets,
        SUM(CASE WHEN yes_bid>0 AND yes_ask>0 THEN 1 ELSE 0 END) AS two_sided,
        AVG(yes_mid) AS avg_yes_mid, AVG(volume) AS avg_volume,
        AVG(open_interest) AS avg_open_interest
        FROM markets GROUP BY category, league ORDER BY category, league""")
    return {"by_category": categories,
            "total": _count(conn, "markets"),
            "note": "Prices are stored demo snapshot values, not a live Kalshi account or executable quote."}


def _correlation_analysis(signals: list[dict], trades: list[dict]) -> dict:
    signal_fields = ("model_prob", "market_prob", "ev_per_contract", "gate_pass_rate", "units")
    trade_fields = ("price_usd", "contracts", "units", "gate_passes", "stored_pnl_usd", "verified_pnl_usd")
    signal_rows = [{key: row.get(key) for key in signal_fields} for row in signals]
    trade_rows = [{key: row.get(key) for key in trade_fields} for row in trades]
    gate_pairs = [
        (row.get("gate_pass_rate"), 1.0 if float(row.get("verified_pnl_usd") or 0) > 0 else 0.0)
        for row in trades if row.get("verified_outcome") and row.get("gate_pass_rate") is not None
    ]
    gate_correlation = correlation([x for x, _ in gate_pairs], [y for _, y in gate_pairs]) if gate_pairs else None
    return {
        "signal_pairwise": correlation_summary(signal_rows),
        "trade_pairwise": correlation_summary(trade_rows),
        "gate_pass_rate_vs_verified_win": gate_correlation,
        "gate_pair_samples": len(gate_pairs),
        "interpretation": "Exploratory pairwise correlations only; no causal or out-of-sample claim.",
    }


def _signal_strength(signals: list[dict]) -> dict:
    def mean(field: str) -> float | None:
        values = [_finite(row.get(field)) for row in signals]
        values = [value for value in values if value is not None]
        return sum(values) / len(values) if values else None
    return {
        "signals": len(signals),
        "mean_model_probability": mean("model_prob"),
        "mean_market_probability": mean("market_prob"),
        "mean_ev_per_contract": mean("ev_per_contract"),
        "mean_gate_pass_rate": mean("gate_pass_rate"),
        "accepted_or_bet": sum(str(row.get("decision", "")).upper() in {"BET", "TRADE"} for row in signals),
        "rejected": sum(str(row.get("decision", "")).upper() in {"REJECT", "NO_TRADE"} for row in signals),
        "note": "Signal strength is descriptive; accepted/bet labels remain stored demo records, not new orders.",
    }


def _limitations(conn: sqlite3.Connection, report: dict) -> list[dict]:
    limitations = [
        {"area": "official-data", "issue": "No live official-league payload was fetched by this isolated offline run.",
         "impact": "Current-season/career statistics, schedules, injuries, and finals are not independently verified here.",
         "workaround": "Use payload-verified provenance from exact official HTTPS hosts before any settlement.",
         "status": "open"},
        {"area": "demo-auth", "issue": "No Kalshi credentials were accessed and no live account read was performed.",
         "impact": "Stored demo orders/prices cannot be authenticated as account state.",
         "workaround": "Run the separate read-only DEMO auth check in Actions secrets; never place an order from this pack.",
         "status": "open"},
        {"area": "performance", "issue": "Stored closed PnL is not necessarily a verified settlement.",
         "impact": "ROI and rankings are exploratory and may be noise or local marks.",
         "workaround": "Require verified official final plus outcome before using verified performance aggregates.",
         "status": "open"},
    ]
    if report.get("weather", {}).get("actual_count", 0) == 0:
        limitations.append({"area": "weather", "issue": "weather_actuals is empty",
                            "impact": "Forecast revisions cannot be compared with realized weather.",
                            "workaround": "Ingest timestamped official observations with payload-verified provenance.", "status": "open"})
    if report.get("parlay", {}).get("candidate_count", 0) == 0:
        registered = report.get("parlay", {}).get("registered_strategy_count", 0)
        limitations.append({"area": "parlays", "issue": (f"{registered} parlay registrations exist but no leg-level parlay signals were found" if registered else "No registered leg-level parlay signals were found"),
                            "impact": "Naive versus rho-adjusted pricing cannot be computed for stored candidates.",
                            "workaround": "Freeze leg payloads and rho before pricing; do not infer legs from ticker names.", "status": "open"})
    if not report.get("ledger", {}).get("ok", False):
        limitations.append({"area": "tamper-evidence", "issue": "Ledger chain verification failed or ledger is absent",
                            "impact": "Audit trail cannot be trusted until manually investigated.",
                            "workaround": "Preserve the snapshot and review first_bad_seq; do not rewrite history.", "status": "open"})
    legacy_registrations = [p for p in report.get("preregistrations", []) if p.get("legacy_fractional_staking_policy")]
    if legacy_registrations:
        limitations.append({"area": "staking-policy", "issue": f"{len(legacy_registrations)} frozen registrations contain legacy fractional/ladder staking language",
                            "impact": "Those legacy policies conflict with this pack's standardized one-unit research sizing and must not be silently applied.",
                            "workaround": "Keep frozen history unchanged; integration should version any replacement strategy and pre-register it separately.", "status": "open"})
    existing = _rows(conn, "SELECT area, issue, impact, workaround, status FROM limitations_log ORDER BY id") if "limitations_log" in _tables(conn) else []
    for row in existing:
        limitations.append({"area": "existing:" + _text(row.get("area")), "issue": row.get("issue"),
                            "impact": row.get("impact"), "workaround": row.get("workaround"),
                            "status": row.get("status") or "open", "source": "limitations_log"})
    return limitations


def _open_questions(report: dict) -> list[str]:
    questions = [
        "Does the 75% gate threshold outperform stricter thresholds out-of-sample after official provenance is available?",
        "Which gates predict realized outcomes, and which are noise in the current demo snapshot?",
        "Does rho-adjusted same-game parlay pricing improve calibration when complete leg-level data exists?",
        "Do price jumps of at least $0.10 with verified news have different subsequent returns from news-less jumps?",
        "Do weather forecast revisions precede price changes and realized weather errors?",
        "What minimum settled sample size makes strategy ROI rankings statistically meaningful?",
    ]
    if report.get("ledger", {}).get("ok"):
        questions.append("Can the verified ledger chain be preserved through integration without rewriting prior entries?")
    return questions


def _suggestions(report: dict) -> list[dict]:
    suggestions = [
        {"id": "SUG-001", "title": "Collect official Tier-A evidence before settlement",
         "evidence": "The offline audit does not establish current official finals or statistics.",
         "proposed_action": "Add exact official-host ingestion with payload-verified provenance; keep Tier-B fallbacks labelled and ineligible for settlement.",
         "auto_applied": False, "status": "PROPOSED"},
        {"id": "SUG-002", "title": "Separate demo marks from verified PnL",
         "evidence": "The audit distinguishes stored closed PnL from official-final-backed settlements.",
         "proposed_action": "Require an official final and settlement record before publishing ROI or scaling any strategy.",
         "auto_applied": False, "status": "PROPOSED"},
        {"id": "SUG-003", "title": "Complete weather and parlay evidence",
         "evidence": "Weather actuals or leg-level parlay payloads may be missing.",
         "proposed_action": "Ingest timestamped official actuals and freeze complete parlay legs/rho before computing comparisons.",
         "auto_applied": False, "status": "PROPOSED"},
    ]
    if not report.get("ledger", {}).get("ok", False):
        suggestions.append({"id": "SUG-004", "title": "Investigate ledger integrity",
                            "evidence": "The read-only hash-chain check did not pass.",
                            "proposed_action": "Flag first_bad_seq for manual review; never rewrite the chain to make it pass.",
                            "auto_applied": False, "status": "PROPOSED"})
    return suggestions


def build_report(conn: sqlite3.Connection, *, db_path: str | Path, generated_at: str | None = None) -> dict:
    """Build a sanitized report using only read queries on ``conn``."""
    generated_at = generated_at or utc_now()
    tables = _tables(conn)
    signals = _signal_reports(conn)
    trades, duplicate_info = _trade_reports(conn, signals)
    games = _rows(conn, "SELECT * FROM games ORDER BY game_id") if "games" in tables else []
    price = _price_analysis(conn)
    weather = _weather_analysis(conn)
    parlay = _parlay_analysis(conn, signals)
    report = {
        "schema_version": 1, "session_id": SESSION_ID, "claim_issue": CLAIM_ISSUE,
        "generated_at": generated_at, "mode": "READ_ONLY_OFFLINE_AUDIT",
        "database": {"path": str(db_path), "sha256": file_sha256(db_path),
                     "tables": sorted(tables), "read_only": True},
        "counts": {table: _count(conn, table) for table in sorted(tables) if table != "sqlite_sequence"},
        "source_inventory": _source_inventory(conn),
        "market_conditions": _market_conditions(conn),
        "signals": signals, "trades": trades, "game_coverage": games,
        "rankings": _rankings(trades), "duplicate_order_check": duplicate_info,
        "correlations": _correlation_analysis(signals, trades),
        "signal_strength": _signal_strength(signals),
        "price_time": price, "weather": weather, "parlay": parlay,
        "ledger": verify_ledger(conn), "preregistrations": verify_preregistrations(conn),
        "portfolio": _rows(conn, "SELECT * FROM portfolio_snapshots ORDER BY ts") if "portfolio_snapshots" in tables else [],
        "verification_summary": {
            "official_verified_finals": sum(official_final_evidence(g) for g in games),
            "stored_verified_final_flags": sum(1 for g in games if g.get("status") == "final" and g.get("verified") == 1),
            "signals": len(signals), "trades": len(trades),
            "verified_settled_trades": sum(1 for t in trades if t.get("verified_outcome")),
            "flagged_trades": sum(1 for t in trades if t.get("review_required")),
            "synthetic_signals": sum(1 for s in signals if s.get("synthetic_evidence")),
            "price_jumps": len(price.get("jumps", [])),
        },
        "limitations": [], "open_questions": [], "suggestions": [],
        "safety": {
            "kalshi_mode": "DEMO_ONLY", "orders_placed_by_this_run": 0,
            "database_writes_by_this_run": 0, "live_credentials_accessed": False,
            "settlement_performed": False, "strategy_changes_applied": False,
        },
    }
    report["limitations"] = _limitations(conn, report)
    report["open_questions"] = _open_questions(report)
    report["suggestions"] = _suggestions(report)
    return report


def render_markdown(report: Mapping[str, Any]) -> str:
    """Render a detailed human-readable report, including every decision reason."""
    summary = report["verification_summary"]
    lines = [
        "# SaveHumanity isolated research audit",
        "",
        f"**Session:** `{report['session_id']}`  ",
        f"**Claim:** #{report['claim_issue']}  ",
        f"**Generated:** `{report['generated_at']}`  ",
        "**Mode:** READ-ONLY OFFLINE AUDIT — Kalshi DEMO only; no orders, settlement, credentials, or strategy changes.",
        "",
        "> **Review required:** This is not a live trading signal or a claim of official current data. Stored demo records and seed/synthetic fixtures are labelled and excluded from verified performance.",
        "",
        "## Executive summary",
        "",
        _md_table(["Metric", "Value"], [
            ("Database SHA-256", report["database"]["sha256"]),
            ("Signals", summary["signals"]),
            ("Trades", summary["trades"]),
            ("Official verified finals (independent checks)", summary["official_verified_finals"]),
            ("Stored verified-final flags (not independently sufficient)", summary.get("stored_verified_final_flags", 0)),
            ("Verified settled trades", summary["verified_settled_trades"]),
            ("Flagged trades", summary["flagged_trades"]),
            ("Synthetic signals", summary["synthetic_signals"]),
            ("Price jumps >= $0.10", summary["price_jumps"]),
            ("Ledger chain valid", report["ledger"].get("ok")),
        ]),
        "",
        "## Source and market coverage",
        "",
        _md_table(["Table", "Source", "Rows", "Stored flags", "Independently verified finals"], [
            (x.get("table"), x.get("source"), x.get("rows"), x.get("stored_verified_final_rows", ""), x.get("verified_final_rows", ""))
            for x in report.get("source_inventory", [])
        ] or [("No source inventory", "", "", "", "")]),
        "",
        _md_table(["Category", "League", "Markets", "Two-sided", "Avg mid", "Avg volume"],
                  [(x.get("category"), x.get("league"), x.get("markets"), x.get("two_sided"),
                    x.get("avg_yes_mid"), x.get("avg_volume")) for x in report.get("market_conditions", {}).get("by_category", [])]),
        "",
        "## Trade entry, exit, acceptance, and rejection reasoning",
        "",
        "Stored PnL is shown for audit only. `verified_pnl_usd` is populated only with an official final and outcome.",
        "",
        _md_table(["ID", "Ticker", "Strategy", "Status", "Entry reason", "Exit reason", "Stored PnL", "Verified PnL", "Flags"],
                  [(t.get("id"), t.get("ticker"), t.get("strategy_id"), t.get("status"),
                    t.get("entry_reason"), t.get("exit_reason"), t.get("stored_pnl_usd"),
                    t.get("verified_pnl_usd"), ", ".join(t.get("review_flags", []))) for t in report["trades"]]),
        "",
        "## Every signal decision and gate result",
        "",
        _md_table(["ID", "Decision", "Strategy", "Gates", "Failed gates", "Reason"],
                  [(s.get("id"), s.get("decision"), s.get("strategy_id"),
                    f"{s.get('gate_passes')}/{s.get('gate_rows')}", ", ".join(s.get("failed_gates", [])),
                    s.get("decision_reason")) for s in report["signals"]]),
        "",
        "## Strategy and event rankings",
        "",
        "Verified ROI is null when no official settled outcomes exist. Stored PnL is exploratory and is not used as verified ROI.",
        "",
        _md_table(["Strategy", "Trades", "Stored n/PnL/ROI", "Verified n/PnL/ROI", "Open/unverified"],
                  [(r["name"], r["trades"], f"{r['stored_pnl']['n']}/{r['stored_pnl']['pnl_usd']:.4f}/{r['stored_pnl']['roi']}",
                    f"{r['verified_settled']['n']}/{r['verified_settled']['pnl_usd']:.4f}/{r['verified_settled']['roi']}", r["open_or_unverified"])
                   for r in report["rankings"]["by_strategy"]]),
        "",
        _md_table(["Event type", "Trades", "Stored n/PnL/ROI", "Verified n/PnL/ROI", "Open/unverified"],
                  [(r["name"], r["trades"], f"{r['stored_pnl']['n']}/{r['stored_pnl']['pnl_usd']:.4f}/{r['stored_pnl']['roi']}",
                    f"{r['verified_settled']['n']}/{r['verified_settled']['pnl_usd']:.4f}/{r['verified_settled']['roi']}", r["open_or_unverified"])
                   for r in report["rankings"]["by_event_type"]]),
        "",
        "## USD price versus time and >= $0.10 jumps",
        "",
        _md_table(["Ticker", "Samples", "First/last seconds", "Price range", "Time/price r", "Jumps"],
                  [(x.get("ticker"), x.get("samples"), f"{x.get('first_time_seconds')} / {x.get('last_time_seconds')}",
                    f"{x.get('min_price_usd')}–{x.get('max_price_usd')}", x.get("price_time_pearson_r"), x.get("jumps_at_least_0_10"))
                   for x in report["price_time"].get("tickers", [])]),
        "",
        "News links below are stored references only; they have not been fetched or verified.",
        "",
        _md_table(["Ticker", "Start/end seconds", "Prices", "Jump", "News links", "Review"],
                  [(j.get("ticker"), f"{j.get('start_time_seconds')} / {j.get('end_time_seconds')}",
                    f"{j.get('start_price_usd')} → {j.get('end_price_usd')}", j.get("jump_usd"),
                    ", ".join(j.get("news_links", [])), j.get("review_required")) for j in report["price_time"].get("jumps", [])]),
        "",
        "## Weather forecasts, revisions, and actuals",
        "",
        f"Stored weather actual rows: **{report['weather'].get('actual_count', 0)}**.",
        "",
        _md_table(["Ticker", "Revision time", "Forecast", "Source", "Nearest actual", "Forecast−actual", "Synthetic"],
                  [(r.get("ticker"), r.get("ts"), r.get("forecast_value"), r.get("source"),
                    r.get("nearest_actual_ts"), r.get("forecast_minus_actual"), r.get("synthetic_evidence"))
                   for r in report["weather"].get("revisions", [])]),
        "",
        "## Parlay pricing",
        "",
        f"Candidates: **{report['parlay'].get('candidate_count', 0)}**; status: **{report['parlay'].get('pricing_status')}**.",
        "No naive/rho-adjusted price is invented without complete leg-level inputs and a frozen rho.",
        "",
        "## Tamper evidence and frozen registrations",
        "",
        _md_table(["Check", "Result"], [
            ("Ledger", report["ledger"]),
            ("Pre-registrations", [(p.get("strategy_id"), p.get("payload_sha256_matches"), p.get("account_declares_demo"), p.get("review_required")) for p in report["preregistrations"]]),
            ("Duplicate client order IDs", report["duplicate_order_check"].get("duplicate_client_order_ids")),
            ("Exact duplicate trade rows", report["duplicate_order_check"].get("exact_duplicate_rows")),
        ]),
        "",
        "## Correlations and signal strength",
        "",
        _md_table(["Analysis", "Series A", "Series B", "Samples", "Pearson r"],
                  [("signal", x.get("series_a"), x.get("series_b"), x.get("samples"), x.get("pearson_r"))
                   for x in report.get("correlations", {}).get("signal_pairwise", [])]
                  + [("trade", x.get("series_a"), x.get("series_b"), x.get("samples"), x.get("pearson_r"))
                     for x in report.get("correlations", {}).get("trade_pairwise", [])]),
        "",
        f"Gate pass-rate vs verified win correlation: **{report.get('correlations', {}).get('gate_pass_rate_vs_verified_win')}** (n={report.get('correlations', {}).get('gate_pair_samples', 0)}). No correlation is interpreted as causation. Signal strength fields are model probability, market probability, EV/contract, gate pass rate, and units; all are preserved per signal above.",
        "",
        "## Open questions",
        "",
    ]
    lines.extend(f"- {q}" for q in report.get("open_questions", []))
    lines.extend(["", "## Limitations and flagged review", ""])
    for item in report.get("limitations", []):
        lines.append(f"- **{item.get('area')} — {item.get('status')}: {item.get('issue')}**  ")
        lines.append(f"  Impact: {item.get('impact')}  ")
        lines.append(f"  Workaround: {item.get('workaround')}")
    lines.extend(["", "## Suggestions (proposed only; none auto-applied)", ""])
    for item in report.get("suggestions", []):
        lines.append(f"- **{item['id']} — {item['title']}:** {item['evidence']} {item['proposed_action']}")
    lines.extend(["", "## Safety attestation", "",
                  "This run placed **0** orders, performed **0** settlements, accessed **0** live credentials, wrote **0** database rows, and applied **0** strategy changes. Kalshi use remains DEMO-only.", ""])
    return "\n".join(lines)


def write_artifacts(report: Mapping[str, Any], output_dir: str | Path) -> dict:
    """Write content-addressed, Windows-safe JSON/Markdown artifacts."""
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    json_bytes = canonical_json(report) + b"\n"
    digest = hashlib.sha256(json_bytes).hexdigest()[:16]
    stem = f"offline_audit__sh_3ab10323_{digest}"
    json_path = directory / f"{stem}.json"
    markdown = render_markdown(report)
    markdown_bytes = markdown.encode("utf-8")
    markdown_digest = hashlib.sha256(markdown_bytes).hexdigest()[:16]
    markdown_path = directory / f"{stem}_{markdown_digest}.md"
    json_path.write_bytes(json_bytes)
    markdown_path.write_bytes(markdown_bytes)
    index = directory / "index.md"
    index.write_text(
        "# arena/3ab10323-savehumanity artifacts\n\n"
        "Session-scoped, read-only offline audit outputs. Shared registry, master links,\n"
        "dashboard, and workflow integration are intentionally left to the integration owner.\n\n"
        f"- [Latest JSON]({json_path.name})\n- [Latest Markdown]({markdown_path.name})\n",
        encoding="utf-8",
    )
    return {"json": str(json_path), "markdown": str(markdown_path), "index": str(index),
            "json_sha256": hashlib.sha256(json_bytes).hexdigest(),
            "markdown_sha256": hashlib.sha256(markdown_bytes).hexdigest()}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="data/savehumanity.db")
    parser.add_argument("--output-dir", default="research/arena-3ab10323")
    parser.add_argument("--generated-at", default=None, help="Optional ISO timestamp for reproducible tests")
    args = parser.parse_args(argv)
    conn = open_readonly(args.db)
    try:
        report = build_report(conn, db_path=args.db, generated_at=args.generated_at)
    finally:
        conn.close()
    artifacts = write_artifacts(report, args.output_dir)
    print(json.dumps({"status": "ok", "artifacts": artifacts,
                      "verification": report["verification_summary"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
