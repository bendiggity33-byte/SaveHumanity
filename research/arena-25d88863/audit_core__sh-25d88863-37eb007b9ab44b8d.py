#!/usr/bin/env python3
"""Read-only SaveHumanity trade, gate, market and price-time audit.

This is an isolated research artifact for session arena/25d88863.  It never
writes to the source SQLite database and never places an order.  Local database
records and API capture records are deliberately separate evidence classes.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import html
import json
import math
import re
import sqlite3
import statistics
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SESSION_ID = "arena/25d88863-savehumanity"
PREFIX = "sh-25d88863"
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = ROOT / "data" / "savehumanity.db"
DEFAULT_OUT = Path(__file__).resolve().parent
GENESIS = "0" * 64
HARD_GATES = ("PROVENANCE", "RISK_LIMITS")
OPEN_STATUSES = {"resting", "open", "placed_local", "filled", "partially_filled"}
CLOSED_STATUSES = {"closed", "settled", "canceled", "cancelled", "expired", "rejected"}
SPORT_LEAGUES = {"NBA", "NFL", "NCAA Football", "NCAA Men's Basketball", "NCAA Women's Basketball"}
GAME_SERIES = {
    "KXNBAGAME": "NBA",
    "KXNFLGAME": "NFL",
    "KXNCAAMBGAME": "NCAA Men's Basketball",
    "KXNCAAWBGAME": "NCAA Women's Basketball",
    "KXNCAAFGAME": "NCAA Football",
    # Older rows used these aliases; they are labels from the stored ticker,
    # not a claim that the ticker is a currently valid series.
    "KXNCAAGAME": "NCAA Men's Basketball",
    "KXNCAAWGAME": "NCAA Women's Basketball",
}


def iso(ts: float | int | None) -> str | None:
    if ts is None:
        return None
    try:
        return datetime.fromtimestamp(float(ts), timezone.utc).isoformat().replace("+00:00", "Z")
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def parse_time(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except (ValueError, OverflowError):
        return None


def seconds_to_close(close_time: Any, now: float) -> float | None:
    close = parse_time(close_time)
    return close - now if close is not None else None


def finite(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def pct(value: float | None, digits: int = 1) -> str:
    return "—" if value is None else f"{value * 100:.{digits}f}%"


def money(value: float | None, digits: int = 2) -> str:
    return "—" if value is None else f"${value:.{digits}f}"


def md(value: Any, limit: int | None = None) -> str:
    text = "" if value is None else str(value)
    text = text.replace("|", "\\|").replace("\n", " ").replace("\r", " ")
    if limit and len(text) > limit:
        text = text[: max(0, limit - 1)] + "…"
    return text


def unique_name(logical: str, extension: str, content: bytes | None = None) -> str:
    """Windows-safe, session-scoped content/logical identifier.

    Generated reports use a content hash; stable entry points use a hash of
    their logical name.  Thus parallel projects cannot accidentally collide,
    while repeated runs remain traceable.
    """
    if content is None:
        material = f"SaveHumanity:arena/25d88863:{logical}:v1".encode("utf-8")
    else:
        material = f"SaveHumanity:arena/25d88863:{logical}:v1:".encode("utf-8") + content
    digest = hashlib.sha256(material).hexdigest()[:16]
    extension = extension.lstrip(".")
    logical_stem = logical[:-len(extension) - 1] if logical.endswith("." + extension) else logical
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", logical_stem).strip("._") or "artifact"
    return f"{stem}__{PREFIX}-{digest}.{extension}"


def connect_ro(path: str | Path) -> sqlite3.Connection:
    path = Path(path).resolve()
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def rows(conn: sqlite3.Connection, sql: str, params: Iterable[Any] = ()) -> list[dict]:
    try:
        return [dict(r) for r in conn.execute(sql, tuple(params)).fetchall()]
    except sqlite3.OperationalError:
        return []


def table_names(conn: sqlite3.Connection) -> set[str]:
    return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def as_list(value: Any, key: str | None = None) -> list[dict]:
    if value is None:
        return []
    if isinstance(value, list):
        return [x for x in value if isinstance(x, dict)]
    if isinstance(value, dict):
        if key and isinstance(value.get(key), list):
            return [x for x in value[key] if isinstance(x, dict)]
        for candidate in ("data", "orders", "markets", "event_positions", "positions"):
            if isinstance(value.get(candidate), list):
                return [x for x in value[candidate] if isinstance(x, dict)]
        if any(k in value for k in ("ticker", "order_id", "client_order_id", "event_ticker")):
            return [value]
    return []


def pearson(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    xx = sum((x - mx) ** 2 for x in xs)
    yy = sum((y - my) ** 2 for y in ys)
    if xx <= 0 or yy <= 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(xx * yy)


def verify_ledger(conn: sqlite3.Connection) -> dict:
    entries = rows(conn, "SELECT * FROM ledger ORDER BY seq ASC")
    previous = GENESIS
    first_bad = None
    reason = ""
    previous_seq = 0
    gaps = []
    for entry in entries:
        seq = int(entry.get("seq") or 0)
        if previous_seq and seq != previous_seq + 1:
            gaps.append({"after": previous_seq, "before": seq})
        expected_previous = previous
        material = f"{entry.get('prev_hash')}|{float(entry.get('ts')):.6f}|{entry.get('kind')}|{entry.get('payload')}".encode()
        expected = hashlib.sha256(material).hexdigest()
        if entry.get("prev_hash") != expected_previous or entry.get("entry_hash") != expected:
            first_bad = seq
            reason = f"hash/prev_hash mismatch at seq {seq}"
            break
        previous = entry.get("entry_hash")
        previous_seq = seq
    return {
        "ok": first_bad is None,
        "entries": len(entries),
        "first_bad_seq": first_bad,
        "reason": reason,
        "sequence_gaps": gaps[:20],
        "sequence_gap_count": len(gaps),
    }


def gate_summary(gate_rows: list[dict]) -> dict:
    by_name = {g.get("gate_name"): g for g in gate_rows}
    passed = sum(1 for g in gate_rows if int(g.get("passed") or 0) == 1)
    total = len({g.get("gate_name") for g in gate_rows})
    fraction = passed / total if total else 0.0
    hard = {name: bool(by_name.get(name) and int(by_name[name].get("passed") or 0) == 1) for name in HARD_GATES}
    complete = total == 10 and len(gate_rows) == 10
    eligible = complete and fraction >= 0.75 and all(hard.values())
    return {
        "gates_passed": passed,
        "gates_total": total,
        "gate_rows": len(gate_rows),
        "gate_pass_fraction": fraction,
        "complete_ten_gate_set": complete,
        "hard_gates": hard,
        "hard_gates_ok": all(hard.values()) and complete,
        "gate_eligible": eligible,
        "failed_gates": [g.get("gate_name") for g in gate_rows if int(g.get("passed") or 0) != 1],
        "gate_evidence": gate_rows,
    }


def _api_order_maps(snapshot: dict) -> tuple[dict, dict]:
    by_client, by_id = {}, {}
    for order in as_list(snapshot.get("orders"), "orders"):
        if order.get("client_order_id"):
            by_client[str(order["client_order_id"])] = order
        if order.get("order_id"):
            by_id[str(order["order_id"])] = order
    return by_client, by_id


def _api_market_map(snapshot: dict) -> dict:
    result = {}
    for market in as_list(snapshot.get("markets"), "markets"):
        if market.get("ticker"):
            result[str(market["ticker"])] = market
    return result


def _number_field(mapping: dict, *keys: str) -> float | None:
    for key in keys:
        value = finite(mapping.get(key))
        if value is not None:
            return value
    return None


def _api_order_view(order: dict | None) -> dict | None:
    if not order:
        return None
    keys = (
        "order_id", "client_order_id", "ticker", "status", "outcome_side", "book_side",
        "side", "action", "yes_price_dollars", "no_price_dollars", "fill_count_fp",
        "remaining_count_fp", "initial_count_fp", "taker_fill_cost_dollars",
        "maker_fill_cost_dollars", "taker_fees_dollars", "maker_fees_dollars",
        "created_time", "last_update_time", "expiration_time", "exchange_index",
    )
    return {k: order.get(k) for k in keys if k in order}


def _api_market_view(market: dict | None) -> dict | None:
    if not market:
        return None
    keys = (
        "ticker", "event_ticker", "series_ticker", "title", "status", "result",
        "yes_bid_dollars", "yes_ask_dollars", "last_price_dollars", "close_time",
        "expected_expiration_time", "latest_expiration_time", "settlement_ts",
        "settlement_value_dollars", "open_interest_fp", "volume_fp", "exchange_index",
    )
    return {k: market.get(k) for k in keys if k in market}


def _local_resolution(trade: dict, market: dict, game: dict, api_market: dict | None, now: float) -> dict:
    api_status = (api_market or {}).get("status")
    api_result = (api_market or {}).get("result")
    close = parse_time((api_market or {}).get("close_time") or market.get("close_time"))
    if api_status == "finalized" and api_result in ("yes", "no", "scalar"):
        state = "api_finalized"
    elif api_status in ("determined", "disputed", "amended", "closed"):
        state = f"api_{api_status}_result_{api_result or 'unknown'}"
    elif game and int(game.get("verified") or 0) == 1 and game.get("status") == "final":
        state = "official_final_available_but_market_resolution_not_verified"
    elif close is not None and close <= now:
        state = "close_passed_resolution_unverified"
    else:
        state = "open_or_not_observed"
    return {
        "state": state,
        "api_status": api_status,
        "api_result": api_result,
        "close_time": (api_market or {}).get("close_time") or market.get("close_time"),
        "settlement_ts": (api_market or {}).get("settlement_ts"),
        "official_final_available": bool(game and int(game.get("verified") or 0) == 1 and game.get("status") == "final"),
    }


def _portfolio(trades: list[dict], signals: list[dict], snapshot: dict | None) -> dict:
    open_trades = [t for t in trades if t.get("status") in OPEN_STATUSES]
    known = [t for t in trades if t.get("pnl_usd") is not None]
    closed_cost = sum(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0) for t in known)
    pnl = sum(float(t.get("pnl_usd") or 0) for t in known)
    wins = sum(1 for t in known if float(t.get("pnl_usd") or 0) > 0)
    api_orders = as_list((snapshot or {}).get("orders"), "orders") if snapshot else []
    raw_positions = (snapshot or {}).get("positions") if snapshot else None
    api_positions = as_list(raw_positions, "positions") if snapshot else []
    event_positions = as_list(raw_positions, "event_positions") if snapshot and isinstance(raw_positions, dict) else []
    position_realized = [_number_field(p, "realized_pnl_dollars") for p in api_positions]
    position_realized = [x for x in position_realized if x is not None]
    event_realized = [_number_field(p, "realized_pnl_dollars") for p in event_positions]
    event_realized = [x for x in event_realized if x is not None]
    api_realized_sum = sum(position_realized) if position_realized else (sum(event_realized) if event_realized else None)
    return {
        "evidence_mode": "local_db_plus_api_capture" if snapshot else "local_db_only",
        "signals": len(signals),
        "local_trades": len(trades),
        "local_open_trades": len(open_trades),
        "local_closed_trades": len([t for t in trades if t.get("status") in CLOSED_STATUSES]),
        "local_known_pnl_trades": len(known),
        "local_open_cost_basis_usd": sum(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0) for t in open_trades),
        "local_realized_pnl_usd": pnl if known else None,
        "local_roi_on_known_closed_cost": pnl / closed_cost if closed_cost > 0 else None,
        "local_win_rate_known_pnl": wins / len(known) if known else None,
        "local_gate_eligible_bets": sum(1 for s in signals if s.get("gate_eligible")),
        "local_bet_decisions": sum(1 for s in signals if s.get("decision") == "BET"),
        "api_authenticated": bool((snapshot or {}).get("authenticated")) if snapshot else None,
        "api_orders_observed": len(api_orders) if snapshot else None,
        "api_orders_with_fill_evidence": sum(1 for o in api_orders if (_number_field(o, "fill_count_fp") or 0) > 0) if snapshot else None,
        "api_positions_observed": len(api_positions) if snapshot else None,
        "api_position_realized_pnl_sum_usd": sum(position_realized) if position_realized else None,
        "api_event_positions_observed": len(event_positions) if snapshot else None,
        "api_event_realized_pnl_sum_usd": sum(event_realized) if event_realized else None,
        "api_realized_pnl_sum_usd": api_realized_sum,
        "api_pnl_caveat": "API position/event-level realized PnL is not allocated to individual local trades.",
    }


def _rank(trades: list[dict], key: str) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for trade in trades:
        groups[str(trade.get(key) or "Uncategorized")].append(trade)
    result = []
    for name, group in groups.items():
        known = [t for t in group if t.get("pnl_usd") is not None]
        cost = sum(float(t.get("contracts") or 0) * float(t.get("price_usd") or 0) for t in known)
        pnl = sum(float(t.get("pnl_usd") or 0) for t in known)
        gate_values = [float(t.get("gate_pass_fraction") or 0) for t in group]
        result.append({
            "name": name,
            "trades": len(group),
            "open": sum(1 for t in group if t.get("status") in OPEN_STATUSES),
            "known_pnl_trades": len(known),
            "cost_basis_known_usd": cost,
            "realized_pnl_usd": pnl if known else None,
            "roi": pnl / cost if cost > 0 else None,
            "win_rate": sum(1 for t in known if float(t.get("pnl_usd") or 0) > 0) / len(known) if known else None,
            "avg_gate_pass_fraction": statistics.fmean(gate_values) if gate_values else None,
        })
    return sorted(result, key=lambda r: (
        r["roi"] is not None,
        r["roi"] if r["roi"] is not None else float("-inf"),
        r["realized_pnl_usd"] if r["realized_pnl_usd"] is not None else float("-inf"),
    ), reverse=True)


def _market_inventory(conn: sqlite3.Connection, now: float) -> dict:
    markets = rows(conn, "SELECT * FROM markets")
    by_league: dict[str, dict] = defaultdict(lambda: {"markets": 0, "two_sided": 0, "unpriced": 0, "props": 0})
    upcoming = []
    props = []
    league_aliases = {
        "NCAA-FB": "NCAA Football", "NCAA-MB": "NCAA Men's Basketball",
        "NCAA-WB": "NCAA Women's Basketball", "NCAAF": "NCAA Football",
        "NCAAMB": "NCAA Men's Basketball", "NCAAWB": "NCAA Women's Basketball",
    }
    for market in markets:
        series = str(market.get("series_ticker") or "").upper()
        event_series = str(market.get("event_ticker") or "").split("-")[0].upper()
        raw_league = market.get("league") or GAME_SERIES.get(series) or "Uncategorized"
        league = league_aliases.get(str(raw_league).upper(), raw_league)
        fullgame = series in GAME_SERIES or event_series in GAME_SERIES
        sports = league in SPORT_LEAGUES or fullgame
        bid, ask = finite(market.get("yes_bid")), finite(market.get("yes_ask"))
        two_sided = bid is not None and ask is not None and 0 < bid <= ask <= 1
        # Most stored rows have no market_kind.  Use explicit player-prop
        # tokens in the series, not a broad league label, for prop candidates.
        prop_token = bool(re.search(r"(?:PTS|PRA|AST|REB|BLK|STL|TO|REC|RECYD|RECYDS|PASSYD|PASSYDS|RUSHYD|RUSHYDS)(?:PROT|PRECISE)?$", series))
        is_prop = sports and not fullgame and (market.get("market_kind") == "player_prop" or prop_token)
        bucket = by_league[league]
        bucket["markets"] += 1
        bucket["two_sided" if two_sided else "unpriced"] += 1
        bucket["props"] += int(is_prop)
        item = {
            "ticker": market.get("ticker"), "title": market.get("title"),
            "category": market.get("category"), "league": league,
            "series_ticker": market.get("series_ticker"), "market_kind": market.get("market_kind"),
            "yes_bid_usd": bid, "yes_ask_usd": ask, "yes_mid_usd": finite(market.get("yes_mid")),
            "last_price_usd": finite(market.get("last_price")), "open_interest": market.get("open_interest"),
            "close_time": market.get("close_time"), "seconds_to_close": seconds_to_close(market.get("close_time"), now),
            "source": market.get("source"), "retrieved_at": market.get("retrieved_at"),
            "two_sided": two_sided, "is_prop": is_prop, "fullgame_series": fullgame,
        }
        if fullgame:
            upcoming.append(item)
        if is_prop:
            props.append(item)
    upcoming.sort(key=lambda x: (x["seconds_to_close"] is None, x["seconds_to_close"] if x["seconds_to_close"] is not None else float("inf"), x["ticker"] or ""))
    props.sort(key=lambda x: (x["seconds_to_close"] is None, x["seconds_to_close"] if x["seconds_to_close"] is not None else float("inf"), x["ticker"] or ""))
    return {
        "total_markets": len(markets),
        "by_league": dict(sorted(by_league.items())),
        "upcoming_sports": upcoming,
        "player_props": props,
        "upcoming_sports_total": len(upcoming),
        "player_props_total": len(props),
        "caveat": "Inventory is from local stored rows. Full-game means a recognized GAME series/event prefix; player props require an explicit market_kind or prop-series token. API lifecycle/result is reconciled only where a capture contains it.",
    }


def _price_time_analysis(conn: sqlite3.Connection, now: float, max_jumps: int = 250) -> dict:
    # A valid observation requires a real two-sided book.  Invalid/one-sided
    # observations break the jump chain, preventing 0.00 -> 0.50 book-opening
    # artifacts from being presented as market-moving news events.
    existing_news = {}
    for move in rows(conn, "SELECT ticker,ts,news_urls,news_status FROM price_moves ORDER BY ts DESC"):
        existing_news.setdefault(move.get("ticker"), []).append(move)
    series: dict[str, dict] = {}
    previous: dict[str, dict] = {}
    jumps = []
    cursor = conn.execute("SELECT ticker,ts,seconds_to_close,yes_bid,yes_ask,yes_mid,last_price,source FROM price_ticks ORDER BY ticker,ts,id")
    for row in cursor:
        ticker = row["ticker"]
        bid, ask = finite(row["yes_bid"]), finite(row["yes_ask"])
        mid, last = finite(row["yes_mid"]), finite(row["last_price"])
        valid = bid is not None and ask is not None and 0 < bid <= ask <= 1 and mid is not None and 0 < mid <= 1
        if not valid:
            previous.pop(ticker, None)
            continue
        price = mid if mid is not None and mid > 0 else last
        ts = float(row["ts"])
        st = series.setdefault(ticker, {
            "ticker": ticker, "n": 0, "mean_x": 0.0, "mean_y": 0.0,
            "m2_x": 0.0, "m2_y": 0.0, "covariance": 0.0,
            "start_ts": ts, "end_ts": ts, "start_price": price, "end_price": price,
            "max_abs_move": 0.0, "sources": set(),
        })
        # Stable online covariance avoids catastrophic cancellation from
        # summing Unix timestamps squared (about 1e18 in this data set).
        st["n"] += 1
        dx = ts - st["mean_x"]
        dy = price - st["mean_y"]
        st["mean_x"] += dx / st["n"]
        st["mean_y"] += dy / st["n"]
        st["m2_x"] += dx * (ts - st["mean_x"])
        st["m2_y"] += dy * (price - st["mean_y"])
        st["covariance"] += dx * (price - st["mean_y"])
        st["end_ts"] = ts
        st["end_price"] = price
        st["sources"].add(row["source"] or "unknown")
        prev = previous.get(ticker)
        if prev is not None and ts - prev["ts"] <= 3600:
            delta = price - prev["price"]
            st["max_abs_move"] = max(st["max_abs_move"], abs(delta))
            if abs(delta) >= 0.10:
                candidates = existing_news.get(ticker, [])
                near = next((n for n in candidates if abs(float(n.get("ts") or 0) - ts) <= 120), None)
                jumps.append({
                    "ticker": ticker, "ts": ts, "timestamp_utc": iso(ts),
                    "from_price_usd": prev["price"], "to_price_usd": price,
                    "move_usd": delta, "seconds_to_close": finite(row["seconds_to_close"]),
                    "source": row["source"], "news_urls": (near or {}).get("news_urls") or "",
                    "news_status": (near or {}).get("news_status") or "NOT_LOOKED_UP",
                })
        previous[ticker] = {"ts": ts, "price": price}
    series_rows = []
    for st in series.values():
        n = st["n"]
        if n < 3:
            continue
        corr = (st["covariance"] / math.sqrt(st["m2_x"] * st["m2_y"])
                if st["m2_x"] > 0 and st["m2_y"] > 0 else None)
        series_rows.append({
            "ticker": st["ticker"], "valid_ticks": n,
            "start_utc": iso(st["start_ts"]), "end_utc": iso(st["end_ts"]),
            "duration_s": st["end_ts"] - st["start_ts"],
            "start_price_usd": st["start_price"], "end_price_usd": st["end_price"],
            "total_move_usd": st["end_price"] - st["start_price"],
            "max_abs_consecutive_move_usd": st["max_abs_move"],
            "time_price_correlation": corr, "sources": sorted(st["sources"]),
        })
    # Longer series are more useful for exploratory tracking than a handful
    # of three-tick correlations that can look perfectly linear by chance.
    series_rows.sort(key=lambda x: (x["valid_ticks"], abs(x["time_price_correlation"] or 0)), reverse=True)
    correlation_leaders = sorted(
        (s for s in series_rows if s["valid_ticks"] >= 20 and s["time_price_correlation"] is not None),
        key=lambda x: (abs(x["time_price_correlation"]), x["valid_ticks"]), reverse=True,
    )[:50]
    jumps.sort(key=lambda x: abs(x["move_usd"]), reverse=True)
    existing_moves = rows(conn, "SELECT * FROM price_moves ORDER BY ts DESC")
    suspicious = [m for m in existing_moves if finite(m.get("from_price")) == 0 or finite(m.get("to_price")) == 0]
    without_news = [m for m in existing_moves if not m.get("news_urls")]
    return {
        "series": series_rows[:150],
        "correlation_leaders_min_20_ticks": correlation_leaders,
        "series_evaluated": len(series_rows),
        "jumps": jumps[:max_jumps],
        "valid_jumps_found": len(jumps),
        "existing_move_rows": len(existing_moves),
        "existing_moves_from_zero": len(suspicious),
        "existing_moves_with_news": sum(1 for m in existing_moves if m.get("news_urls")),
        "existing_moves_without_news": len(without_news),
        "existing_moves_zero_and_without_news": sum(1 for m in without_news if finite(m.get("from_price")) == 0 or finite(m.get("to_price")) == 0),
        "existing_moves_sample": existing_moves[:50],
        "method": "Pearson correlation of Unix timestamp vs valid two-sided YES mid; descriptive only, not a predictive or causal estimate. Jump chains reset on invalid/one-sided books and gaps >3600s.",
    }


def _weather_analysis(conn: sqlite3.Connection, window_s: float = 900.0, lookback_s: float = 300.0) -> dict:
    revisions = rows(conn, "SELECT * FROM weather_revisions ORDER BY ticker,ts,id")
    actuals = rows(conn, "SELECT * FROM weather_actuals ORDER BY ticker,ts,id")
    by_ticker: dict[str, list[dict]] = defaultdict(list)
    for revision in revisions:
        by_ticker[revision.get("ticker")].append(revision)
    events = []
    for ticker, revs in by_ticker.items():
        ticks = rows(conn, "SELECT ts,yes_bid,yes_ask,yes_mid,last_price,source FROM price_ticks WHERE ticker=? ORDER BY ts,id", (ticker,))
        valid_ticks = []
        for tick in ticks:
            bid, ask, mid, last = (finite(tick.get(k)) for k in ("yes_bid", "yes_ask", "yes_mid", "last_price"))
            if bid is not None and ask is not None and 0 < bid <= ask <= 1 and mid is not None and 0 < mid <= 1:
                valid_ticks.append({"ts": float(tick["ts"]), "price": mid})
        times = [t["ts"] for t in valid_ticks]
        previous_forecast = None
        for revision in revs:
            ts = float(revision["ts"])
            forecast = finite(revision.get("forecast_value"))
            if previous_forecast is not None and forecast is not None:
                # Use a real pre-revision lookback, not ts-1.  Seed feeds can
                # timestamp a price just before the revision row; ts-1 would
                # incorrectly compare the new price with itself.
                pre_idx = bisect.bisect_right(times, ts - lookback_s) - 1
                post_idx = bisect.bisect_left(times, ts)
                if pre_idx >= 0 and post_idx < len(times) and times[post_idx] <= ts + window_s:
                    pre, post = valid_ticks[pre_idx], valid_ticks[post_idx]
                    events.append({
                        "ticker": ticker, "revision_ts": ts, "revision_utc": iso(ts),
                        "forecast_before": previous_forecast, "forecast_after": forecast,
                        "d_forecast": forecast - previous_forecast,
                        "price_before_usd": pre["price"], "price_after_usd": post["price"],
                        "d_price_usd": post["price"] - pre["price"],
                        "pre_observation_utc": iso(pre["ts"]), "post_observation_utc": iso(post["ts"]),
                        "response_seconds": times[post_idx] - ts,
                        "source": revision.get("source"),
                    })
            previous_forecast = forecast
    xs = [e["d_forecast"] for e in events if e["d_forecast"] is not None]
    ys = [e["d_price_usd"] for e in events if e["d_price_usd"] is not None]
    beta = corr = None
    if len(xs) == len(ys) and len(xs) >= 3 and statistics.pstdev(xs) > 0 and statistics.pstdev(ys) > 0:
        mx, my = statistics.fmean(xs), statistics.fmean(ys)
        beta = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        corr = pearson(xs, ys)
    sources = Counter(str(r.get("source") or "unknown") for r in revisions)
    return {
        "revisions": len(revisions), "actuals": len(actuals), "sources": dict(sources),
        "events": events[:200], "event_count": len(events),
        "beta_price_per_forecast_unit": beta, "correlation": corr,
        "window_s": window_s, "lookback_s": lookback_s,
        "caveat": "Synthetic SEED revisions are labeled and never presented as live weather evidence. The regression is exploratory; no actual weather outcome is inferred when actuals are absent.",
    }


def _findings(audit: dict) -> list[dict]:
    findings = []
    def add(severity: str, code: str, count: int, detail: str, ids: list[Any] | None = None):
        if count:
            findings.append({"severity": severity, "code": code, "count": count, "detail": detail, "ids": (ids or [])[:100]})
    signals = audit["signals"]
    trades = audit["trades"]
    add("critical", "gate_decision_mismatch", sum(1 for s in signals if s.get("decision_mismatch")), "Stored BET/REJECT differs from recomputed ten-gate eligibility.", [s.get("id") for s in signals if s.get("decision_mismatch")])
    incomplete_gates = [s for s in signals if not s.get("complete_ten_gate_set")]
    add("high", "incomplete_gate_sets", len(incomplete_gates), "A signal does not have exactly ten distinct gate rows; NA gates cannot be dropped to improve the ratio.", [s.get("id") for s in incomplete_gates])
    bet_no_trade = [s for s in signals if s.get("decision") == "BET" and not s.get("trade_ids")]
    add("high", "bet_signal_without_local_trade", len(bet_no_trade), "A BET decision has no local trade row; inspect order errors and execution reconciliation.", [s.get("id") for s in bet_no_trade])
    add("high", "open_position_close_passed_unresolved", sum(1 for t in trades if t.get("status") in OPEN_STATUSES and t.get("resolution", {}).get("state") == "close_passed_resolution_unverified"), "Open local positions have passed close without API-finalized resolution.", [t.get("id") for t in trades if t.get("status") in OPEN_STATUSES and t.get("resolution", {}).get("state") == "close_passed_resolution_unverified"])
    unresolved_closed = [t for t in trades if t.get("status") == "closed" and t.get("resolution", {}).get("state") != "api_finalized"]
    add("high", "local_closed_without_api_finalized_resolution", len(unresolved_closed), "A local closed trade lacks API-finalized yes/no/scalar resolution; local PnL is not verified settlement.", [t.get("id") for t in unresolved_closed])
    invalid_books = []
    for trade in trades:
        market = trade.get("local_market") or {}
        bid, ask = finite(market.get("yes_bid")), finite(market.get("yes_ask"))
        if market and not (bid is not None and ask is not None and 0 < bid <= ask <= 1):
            invalid_books.append(trade)
    add("review", "invalid_local_trade_book", len(invalid_books), "A local trade market row has a missing or invalid two-sided book; do not use it for executable-price claims.", [t.get("id") for t in invalid_books])
    if not audit.get("live_snapshot"):
        add("review", "api_capture_missing", 1, "No sanitized API capture was supplied; all API status/fill/settlement fields remain unverified.")
    add("high", "api_order_not_observed", sum(1 for t in trades if audit.get("live_snapshot") and not t.get("api_order")), "Local order was not present in the sanitized API order capture; historical cutoff or a different subaccount/shard is possible.", [t.get("id") for t in trades if audit.get("live_snapshot") and not t.get("api_order")])
    add("high", "api_status_mismatch", sum(1 for t in trades if t.get("api_status_mismatch")), "Local and API order status/ticker/count evidence differs.", [t.get("id") for t in trades if t.get("api_status_mismatch")])
    duplicate_coids = [k for k, v in Counter(t.get("client_order_id") for t in trades if t.get("client_order_id")).items() if v > 1]
    add("critical", "duplicate_client_order_id", len(duplicate_coids), "Duplicate local client_order_id values.", duplicate_coids)
    api_orders = (audit.get("live_snapshot") or {}).get("orders") or []
    api_identities = [str(o.get("order_id") or o.get("client_order_id") or "") for o in api_orders if o.get("order_id") or o.get("client_order_id")]
    duplicate_api_ids = [k for k, v in Counter(api_identities).items() if v > 1]
    add("critical", "duplicate_api_order_id", len(duplicate_api_ids), "Duplicate order identifiers in the API capture; reconcile before any action.", duplicate_api_ids)
    missing_prereg = sorted({s.get("strategy_id") for s in signals if s.get("strategy_id") and s.get("strategy_id") not in audit["preregistrations_by_id"]})
    add("high", "missing_preregistration", len(missing_prereg), "Signal strategy has no frozen pre-registration record.", missing_prereg)
    if not audit["ledger"]["ok"]:
        add("critical", "ledger_hash_chain_broken", 1, audit["ledger"]["reason"], [audit["ledger"].get("first_bad_seq")])
    if audit["ledger"].get("sequence_gap_count"):
        add("review", "ledger_sequence_gaps", audit["ledger"]["sequence_gap_count"], "Ledger sequence numbers have gaps; hash chain is still checked independently.")
    synthetic_trades = [t for t in trades if str(t.get("game_source") or "").upper().find("SEED") >= 0]
    add("high", "real_trade_linked_to_synthetic_game", len(synthetic_trades), "A demo-labeled trade is linked to a synthetic game; provenance must be reviewed.", [t.get("id") for t in synthetic_trades])
    if audit["market_schema_missing_resolution"]:
        add("high", "market_resolution_schema_missing", 1, "The local markets table has no status/result/settlement fields; use API lifecycle reconciliation.")
    truncated = [i for i in audit["ingestions"] if "truncated=True" in str(i.get("notes") or "")]
    add("review", "market_ingest_truncated", len(truncated), "Kalshi market listing was capped/truncated; universe is incomplete.", [i.get("id") for i in truncated])
    price = audit["price_time"]
    no_news_sample = [m for m in price.get("existing_moves_sample", []) if not m.get("news_urls")]
    add("review", "price_jump_without_news_link", price.get("existing_moves_without_news", 0), "Stored sharp moves lack a news URL; no causal attribution is made. Counts include invalid zero-book artifacts.", [m.get("id") for m in no_news_sample])
    add("review", "price_move_zero_book_artifact", price.get("existing_moves_from_zero", 0), "Stored move rows start or end at zero; exclude these from valid-book jump research.", [m.get("id") for m in price.get("existing_moves_sample", []) if finite(m.get("from_price")) == 0 or finite(m.get("to_price")) == 0])
    if audit["weather"]["actuals"] == 0:
        add("review", "weather_actuals_missing", 1, "No weather actuals are stored; forecast/price event study cannot be validated against outcomes.")
    return findings


def audit_database(db_path: str | Path = DEFAULT_DB, *, live_snapshot: dict | None = None,
                   now: float | None = None, include_price_ticks: bool = True) -> dict:
    now = time.time() if now is None else float(now)
    live_snapshot = sanitize_evidence(live_snapshot) if live_snapshot is not None else None
    conn = connect_ro(db_path)
    try:
        tables = table_names(conn)
        signals_raw = rows(conn, "SELECT * FROM signals ORDER BY id")
        gates_by_signal: dict[int, list[dict]] = defaultdict(list)
        for gate in rows(conn, "SELECT * FROM validation_gates ORDER BY signal_id,gate_name"):
            gates_by_signal[int(gate["signal_id"])].append(gate)
        trades_raw = rows(conn, "SELECT * FROM trades ORDER BY id")
        markets = {m.get("ticker"): m for m in rows(conn, "SELECT * FROM markets")}
        games = {g.get("game_id"): g for g in rows(conn, "SELECT * FROM games")}
        api_orders_by_client, api_orders_by_id = _api_order_maps(live_snapshot or {})
        api_markets = _api_market_map(live_snapshot or {})
        prereg_rows = rows(conn, "SELECT * FROM preregistrations")
        prereg_by_id = {}
        prereg_invalid = []
        for prereg in prereg_rows:
            prereg_by_id[prereg.get("strategy_id")] = prereg
            expected = hashlib.sha256(str(prereg.get("payload") or "").encode()).hexdigest()
            if expected != prereg.get("payload_sha256"):
                prereg_invalid.append(prereg.get("strategy_id"))
        signals = []
        trades_by_signal: dict[int, list[dict]] = defaultdict(list)
        for trade in trades_raw:
            trades_by_signal[int(trade.get("signal_id") or 0)].append(trade)
        for signal in signals_raw:
            sid = int(signal["id"])
            gate = gate_summary(gates_by_signal.get(sid, []))
            linked_trades = trades_by_signal.get(sid, [])
            record = dict(signal)
            record.update(gate)
            record["trade_ids"] = [t.get("id") for t in linked_trades]
            record["decision_mismatch"] = (signal.get("decision") == "BET") != bool(gate["gate_eligible"])
            signals.append(record)
        signal_by_id = {int(s["id"]): s for s in signals}
        trades = []
        for raw in trades_raw:
            trade = dict(raw)
            signal = signal_by_id.get(int(raw.get("signal_id") or 0), {})
            market = markets.get(raw.get("ticker"), {})
            game = games.get(signal.get("game_id"), {})
            api_order = api_orders_by_client.get(str(raw.get("client_order_id") or "")) or api_orders_by_id.get(str(raw.get("kalshi_order_id") or ""))
            api_market = api_markets.get(raw.get("ticker"))
            mismatch = []
            if api_order:
                if api_order.get("ticker") and api_order.get("ticker") != raw.get("ticker"):
                    mismatch.append("ticker")
                api_status = str(api_order.get("status") or "").lower()
                local_status = str(raw.get("status") or "").lower()
                if local_status in OPEN_STATUSES and api_status in ("canceled", "cancelled", "executed"):
                    mismatch.append(f"local_{local_status}_api_{api_status}")
                if local_status in CLOSED_STATUSES and api_status == "resting":
                    mismatch.append("local_closed_api_resting")
                fill = _number_field(api_order, "fill_count_fp")
                initial = _number_field(api_order, "initial_count_fp")
                if fill is not None and initial is not None and abs(fill - float(raw.get("contracts") or 0)) > 0.001 and api_status == "executed":
                    mismatch.append("executed_fill_count_vs_local_contracts")
            trade.update({
                "signal": signal,
                "gate_pass_fraction": signal.get("gate_pass_fraction"),
                "gates_passed": signal.get("gates_passed"),
                "gates_total": signal.get("gates_total"),
                "failed_gates": signal.get("failed_gates", []),
                "game_source": game.get("source"),
                "game_verified": game.get("verified"),
                "local_market": market,
                "api_order": _api_order_view(api_order),
                "api_market": _api_market_view(api_market),
                "api_status": (api_order or {}).get("status"),
                "api_fill_verified": bool((_number_field(api_order or {}, "fill_count_fp") or 0) > 0),
                "api_status_mismatch": mismatch,
                "resolution": _local_resolution(raw, market, game, api_market, now),
            })
            cost = float(raw.get("contracts") or 0) * float(raw.get("price_usd") or 0)
            pnl = finite(raw.get("pnl_usd"))
            trade["cost_basis_usd"] = cost
            trade["roi"] = pnl / cost if pnl is not None and cost > 0 else None
            trades.append(trade)
        portfolio = _portfolio(trades, signals, live_snapshot)
        inventory = _market_inventory(conn, now)
        price_time = _price_time_analysis(conn, now) if include_price_ticks else {"series": [], "jumps": [], "method": "disabled by caller"}
        weather = _weather_analysis(conn)
        ledger = verify_ledger(conn)
        ingestions = rows(conn, "SELECT * FROM ingestions ORDER BY id DESC")
        limitations = rows(conn, "SELECT * FROM limitations_log ORDER BY id DESC")
        market_columns = {r[1] for r in conn.execute("PRAGMA table_info(markets)")} if "markets" in tables else set()
        audit = {
            "schema_version": "1.0",
            "session_id": SESSION_ID,
            "generated_at": iso(now),
            "generated_ts": now,
            "database": str(Path(db_path).resolve()),
            "database_read_only": True,
            "live_snapshot": live_snapshot,
            "portfolio": portfolio,
            "signals": signals,
            "trades": trades,
            "rankings": {
                "by_category": _rank(trades, "category"),
                "by_league": _rank(trades, "league"),
                "by_strategy": _rank(trades, "strategy_id"),
                "best_trades": sorted(trades, key=lambda t: (t.get("roi") is not None, t.get("roi") or float("-inf"), t.get("pnl_usd") or float("-inf")), reverse=True),
            },
            "market_inventory": inventory,
            "price_time": price_time,
            "weather": weather,
            "ledger": ledger,
            "preregistrations": prereg_rows,
            "preregistrations_by_id": prereg_by_id,
            "preregistration_hash_failures": prereg_invalid,
            "ingestions": ingestions,
            "limitations": limitations,
            "market_schema_missing_resolution": not {"status", "result", "settlement_ts"}.issubset(market_columns),
            "market_columns": sorted(market_columns),
            "team_stats_denominator_review": rows(conn, "SELECT league,team,games_played,points_for,points_against,source,retrieved_at,payload_sha256 FROM team_stats WHERE games_played>=80 ORDER BY retrieved_at DESC LIMIT 100"),
        }
        audit["findings"] = _findings(audit)
        audit["open_questions"] = _open_questions(audit)
        return audit
    finally:
        conn.close()


def _open_questions(audit: dict) -> list[str]:
    questions = [
        "Which local order IDs are confirmed by a fresh signed GET /portfolio/orders response, and which are outside the API historical cutoff or on another shard/subaccount?",
        "Why do BET signals without local trade rows have no order record: exchange rejection, duplicate suppression, or a pipeline exception?",
        "Which positions are actually finalized yes/no in Kalshi, and when did settlement_ts occur? Do not infer a result from a price or an unverified game row.",
        "Can a league-official schedule/statistics feed supply venue and completed-games denominators for every sports universe without weakening the provenance hard gate?",
        "Do valid two-sided price series show repeatable time/price or forecast-revision effects out of sample, after excluding book-opening and one-sided-book artifacts?",
        "What is the measured out-of-sample log-loss of each estimator and the market anchor before changing the blend weights or gate thresholds?",
        "Are the current-season team-stat games_played values completed games or schedule length, and how does that denominator bias per-game ratings?",
        "Can weather forecasts, revisions, actual observations, and Kalshi resolutions be joined by station/ticker/timestamp with provenance hashes before weather beta is used operationally?",
    ]
    for finding in audit.get("findings", []):
        if finding["code"] == "bet_signal_without_local_trade":
            questions.append("What happened to each BET-without-trade signal listed in the integrity findings, and was the failure logged with a sanitized API error code?")
        if finding["code"] == "open_position_close_passed_unresolved":
            questions.append("Which close-passed positions still need API lifecycle reconciliation rather than a guessed settlement?")
    return list(dict.fromkeys(questions))


def _table(headers: list[str], rows_: list[list[Any]]) -> str:
    if not rows_:
        return "_No rows._\n"
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    out += ["| " + " | ".join(md(x) for x in row) + " |" for row in rows_]
    return "\n".join(out) + "\n"


def build_markdown(audit: dict) -> str:
    p = audit["portfolio"]
    lines = [
        "# TRADE ANALYSIS & STRATEGY RESEARCH",
        "",
        f"_Session `{SESSION_ID}` · generated {audit['generated_at']} · source database read-only_",
        "",
        "> **Evidence boundary:** local SQLite rows are not API-verified fills. API fields appear only when a sanitized Kalshi DEMO capture is supplied. Synthetic SEED rows are labeled and are never bettable. No real-money trade is authorized or placed by this audit.",
        "",
        "## Executive summary",
        "",
        _table(["Metric", "Value"], [
            ["Evidence mode", p["evidence_mode"]],
            ["Signals / local trades", f"{p['signals']} / {p['local_trades']}"],
            ["Local open / closed trades", f"{p['local_open_trades']} / {p['local_closed_trades']}"],
            ["Local open cost basis", money(p["local_open_cost_basis_usd"])],
            ["Local realized PnL (known rows only)", money(p["local_realized_pnl_usd"])],
            ["Local ROI on known closed cost", pct(p["local_roi_on_known_closed_cost"])],
            ["Local win rate (known PnL rows)", pct(p["local_win_rate_known_pnl"])],
            ["Gate-eligible BET decisions", p["local_gate_eligible_bets"]],
            ["API authenticated / orders observed", f"{p['api_authenticated'] if p['api_authenticated'] is not None else 'not captured'} / {p['api_orders_observed'] if p['api_orders_observed'] is not None else 'not captured'}"],
            ["API position/event-level realized PnL sum", money(p.get("api_realized_pnl_sum_usd"))],
        ]),
        "",
        "**ROI warning:** local PnL is reported only where a numeric PnL was already stored. It is not recomputed from guessed outcomes. API position/event-level realized PnL is not allocated to individual trades. Small samples are descriptive, not proof of an edge.",
        "",
        "## Integrity findings requiring review",
        "",
    ]
    if audit["findings"]:
        finding_rows = []
        for finding in audit["findings"]:
            detail = finding["detail"]
            if finding["ids"]:
                detail += " IDs: " + ", ".join(map(str, finding["ids"]))
            finding_rows.append([finding["severity"], finding["code"], finding["count"], detail])
        lines += [_table(["Severity", "Finding", "Count", "Evidence / required action"], finding_rows), ""]
    else:
        lines += ["_No rule-based findings; this is not a substitute for API reconciliation._", ""]
    lines += [
        "## Ledger and pre-registration verification",
        "",
        _table(["Check", "Result"], [
            ["Ledger hash chain", f"{'PASS' if audit['ledger']['ok'] else 'FAIL'} · {audit['ledger']['entries']} entries · {audit['ledger']['reason']}"],
            ["Ledger sequence gaps", audit["ledger"]["sequence_gap_count"]],
            ["Pre-registration hash failures", ", ".join(audit["preregistration_hash_failures"]) or "none"],
            ["Frozen strategies", len(audit["preregistrations"])],
        ]),
        "",
        "## Every local trade — entry, exit, market conditions and reconciliation",
        "",
    ]
    trade_rows = []
    for t in audit["trades"]:
        trade_rows.append([
            t.get("id"), t.get("ticker"), t.get("side"), t.get("contracts"), money(t.get("price_usd")),
            t.get("units"), t.get("status"), t.get("api_status") or "not observed",
            f"{t.get('gates_passed')}/{t.get('gates_total')}", money(t.get("pnl_usd")), pct(t.get("roi")),
            t.get("resolution", {}).get("state"),
        ])
    lines += [_table(["#", "Ticker", "Side", "Contracts", "Entry $", "Units", "Local status", "API status", "Gates", "Local PnL", "ROI", "Resolution"], trade_rows), ""]
    for t in audit["trades"]:
        lines += [
            f"### Trade {t.get('id')} · {t.get('ticker')}",
            "",
            f"- **Strategy:** `{t.get('strategy_id')}` · **category/league:** {t.get('category')} / {t.get('league')} · **client_order_id:** `{t.get('client_order_id')}`",
            f"- **Entry reasoning:** {t.get('entry_reason') or 'not recorded'}",
            f"- **Exit reasoning:** {t.get('exit_reason') or 'no exit recorded'}",
            f"- **Gate evidence:** {t.get('gates_passed')}/{t.get('gates_total')} passed ({pct(t.get('gate_pass_fraction'))}); failed: {', '.join(t.get('failed_gates') or []) or 'none'}",
            f"- **Local outcome/PnL:** {t.get('outcome') or '—'} / {money(t.get('pnl_usd'))}; cost basis {money(t.get('cost_basis_usd'))}; ROI {pct(t.get('roi'))}",
            f"- **API reconciliation:** order `{t.get('api_status') or 'not observed'}`; fill evidence `{t.get('api_fill_verified')}`; mismatches `{', '.join(t.get('api_status_mismatch') or []) or 'none'}`",
            f"- **Market/resolution:** local close `{t.get('resolution', {}).get('close_time')}`; API status/result `{t.get('resolution', {}).get('api_status') or '—'}/{t.get('resolution', {}).get('api_result') or '—'}`; state `{t.get('resolution', {}).get('state')}`; settlement `{t.get('resolution', {}).get('settlement_ts') or '—'}`",
            f"- **Market conditions:** local bid/ask `{t.get('local_market', {}).get('yes_bid')}/{t.get('local_market', {}).get('yes_ask')}`; API market `{json.dumps(t.get('api_market'), sort_keys=True) if t.get('api_market') else 'not observed'}`",
            "",
        ]
    lines += [
        "## Accepted and rejected opportunities",
        "",
        "Every stored signal is listed. `BET` is the stored gate decision, not proof of an executed order. Full machine-readable reasons and gate evidence are in the JSON artifact.",
        "",
    ]
    signal_rows = []
    for s in audit["signals"]:
        signal_rows.append([
            s.get("id"), s.get("ticker"), s.get("decision"), s.get("model_prob"), s.get("market_prob"),
            money(s.get("price_usd")), money(s.get("ev_per_contract"), 3), s.get("units"),
            f"{s.get('gates_passed')}/{s.get('gates_total')}", ", ".join(s.get("failed_gates") or []) or "none",
            ",".join(map(str, s.get("trade_ids") or [])) or "—", "yes" if s.get("decision_mismatch") else "no",
        ])
    lines += [_table(["Signal", "Ticker", "Decision", "Model p", "Market p", "Price $", "EV $/ctr", "Units", "Gates", "Failed gates", "Trade", "Mismatch"], signal_rows), ""]
    lines += [
        "## Rankings — trades, event types and strategies",
        "",
        "ROI is calculated only for rows with stored numeric PnL. Rankings with fewer than three known-PnL trades are explicitly low-sample.",
        "",
        "### Best trades by ROI",
        "",
        _table(["Trade", "Ticker", "Category", "PnL $", "ROI", "API status", "Gates"], [[t.get("id"), t.get("ticker"), t.get("category"), money(t.get("pnl_usd")), pct(t.get("roi")), t.get("api_status") or "not observed", f"{t.get('gates_passed')}/{t.get('gates_total')}"] for t in audit["rankings"]["best_trades"]]),
        "",
        "### Event type / league ranking",
        "",
        _table(["League", "Trades", "Known PnL", "PnL $", "ROI", "Win rate", "Avg gates", "Open"], [[r["name"], r["trades"], r["known_pnl_trades"], money(r["realized_pnl_usd"]), pct(r["roi"]), pct(r["win_rate"]), pct(r["avg_gate_pass_fraction"]), r["open"]] for r in audit["rankings"]["by_league"]]),
        "",
        "### Strategy ranking",
        "",
        _table(["Strategy", "Trades", "Known PnL", "PnL $", "ROI", "Win rate", "Avg gates"], [[r["name"], r["trades"], r["known_pnl_trades"], money(r["realized_pnl_usd"]), pct(r["roi"]), pct(r["win_rate"]), pct(r["avg_gate_pass_fraction"])] for r in audit["rankings"]["by_strategy"]]),
        "",
        "## Validation-gate evidence and 75% rule",
        "",
        "An executable BET requires exactly ten distinct gates, at least 8/10 passes (75% rounds up), and both hard gates `PROVENANCE` and `RISK_LIMITS`. Incomplete gate sets never improve the ratio by dropping NA gates.",
        "",
    ]
    gate_counts = Counter()
    gate_passes = Counter()
    for s in audit["signals"]:
        for g in s.get("gate_evidence", []):
            gate_counts[g.get("gate_name")] += 1
            gate_passes[g.get("gate_name")] += int(g.get("passed") or 0)
    lines += [_table(["Gate", "Evaluations", "Passes", "Pass rate"], [[name, gate_counts[name], gate_passes[name], pct(gate_passes[name] / gate_counts[name])] for name in sorted(gate_counts)]), ""]
    lines += [
        "## Standardized 1-unit confidence staking audit",
        "",
        "The frozen v2 policy is High 1.0u / Medium 0.5u / Low 0.25u / zero for non-positive EV, with one unit defined as 1% of the configured demo bankroll. This audit reports stored units; it does not retroactively rewrite frozen strategies.",
        "",
        _table(["Stored units", "Signals", "Local trades"], [[u, sum(1 for s in audit["signals"] if s.get("units") == u), sum(1 for t in audit["trades"] if t.get("units") == u)] for u in sorted({s.get("units") for s in audit["signals"]}, key=lambda x: float(x or 0))]),
        "",
        "## Time ↔ price research",
        "",
        audit["price_time"]["method"] + " Correlation leaders below require at least 20 valid ticks; longer-series counts are in the JSON artifact.",
        "",
        _table(["Ticker", "Valid ticks", "Duration s", "Start $ → end $", "Total move $", "Max move $", "Time/price r"], [[s["ticker"], s["valid_ticks"], round(s["duration_s"], 1), f"{s['start_price_usd']:.3f} → {s['end_price_usd']:.3f}", f"{s['total_move_usd']:+.3f}", f"{s['max_abs_consecutive_move_usd']:.3f}", f"{s['time_price_correlation']:.4f}" if s["time_price_correlation"] is not None else "—"] for s in (audit["price_time"].get("correlation_leaders_min_20_ticks") or audit["price_time"]["series"][:40])]),
        "",
        f"Valid two-sided jumps found: **{audit['price_time'].get('valid_jumps_found', 0)}**; stored move rows: **{audit['price_time'].get('existing_move_rows', 0)}**; stored moves from zero: **{audit['price_time'].get('existing_moves_from_zero', 0)}**; stored moves without news URLs: **{audit['price_time'].get('existing_moves_without_news', 0)}**; stored moves with news URLs: **{audit['price_time'].get('existing_moves_with_news', 0)}**.",
        "",
        _table(["Ticker", "Time UTC", "From $", "To $", "Move $", "Seconds to close", "News"], [[j["ticker"], j["timestamp_utc"], f"{j['from_price_usd']:.3f}", f"{j['to_price_usd']:.3f}", f"{j['move_usd']:+.3f}", round(j["seconds_to_close"] or 0), j["news_urls"] or j["news_status"]] for j in audit["price_time"]["jumps"][:30]]),
        "",
        "## Weather-market event study",
        "",
        f"Stored revisions: **{audit['weather']['revisions']}**; actuals: **{audit['weather']['actuals']}**; usable revision/price events: **{audit['weather']['event_count']}**. Sources: `{json.dumps(audit['weather']['sources'], sort_keys=True)}`. Each event uses a {audit['weather'].get('lookback_s', 300)}s pre-revision lookback and at most a {audit['weather'].get('window_s', 900)}s post-revision window.",
        "",
        _table(["Ticker", "Revision UTC", "Δforecast", "Δprice $", "Response s", "Source"], [[e["ticker"], e["revision_utc"], e["d_forecast"], f"{e['d_price_usd']:+.4f}", round(e["response_seconds"], 1), e["source"]] for e in audit["weather"]["events"][:30]]),
        "",
        f"Exploratory beta (price USD per forecast unit): **{audit['weather']['beta_price_per_forecast_unit']}**; correlation: **{audit['weather']['correlation']}**. {audit['weather']['caveat']}",
        "",
        "## Daily sports markets and player props (USD · seconds)",
        "",
        "Inventory is from stored rows and is not represented as a complete live universe when ingestion was truncated.",
        "",
        _table(["League", "Markets", "Two-sided", "Unpriced", "Props"], [[name, b["markets"], b["two_sided"], b["unpriced"], b["props"]] for name, b in audit["market_inventory"]["by_league"].items()]),
        "",
        "### Upcoming full-game / sports markets",
        "",
        _table(["Ticker", "League", "Bid $", "Ask $", "Mid $", "OI", "Close UTC", "Seconds"], [[m["ticker"], m["league"], m["yes_bid_usd"], m["yes_ask_usd"], m["yes_mid_usd"], m["open_interest"], m["close_time"], round(m["seconds_to_close"] or 0)] for m in audit["market_inventory"]["upcoming_sports"][:50]]),
        "",
        "### Player-prop candidates",
        "",
        _table(["Ticker", "League", "Bid $", "Ask $", "Mid $", "OI", "Close UTC", "Seconds"], [[m["ticker"], m["league"], m["yes_bid_usd"], m["yes_ask_usd"], m["yes_mid_usd"], m["open_interest"], m["close_time"], round(m["seconds_to_close"] or 0)] for m in audit["market_inventory"]["player_props"][:50]]),
        "",
        "## Correlations and statistical limits",
        "",
    ]
    known = [t for t in audit["trades"] if t.get("pnl_usd") is not None]
    gate_pnl_corr = pearson([float(t.get("gate_pass_fraction") or 0) for t in known], [float(t.get("pnl_usd") or 0) for t in known]) if len(known) >= 3 else None
    ev_pnl_corr = pearson([float(t.get("signal", {}).get("ev_per_contract") or 0) for t in known], [float(t.get("pnl_usd") or 0) for t in known]) if len(known) >= 3 else None
    lines += [
        f"- Known-PnL trades: **{len(known)}**. Gate-fraction vs PnL Pearson r: **{gate_pnl_corr}**. Stored EV vs PnL Pearson r: **{ev_pnl_corr}**.",
        "- Category correlations are not estimated when there are fewer than three independent event categories or insufficient settled observations.",
        "- Time/price correlations are descriptive and may be driven by mean reversion, market opening, or stale books; they are not causal news attribution.",
        "",
        "## Limitations / connected tools for manual review",
        "",
        "- Sandbox egress may block Kalshi and official sports hosts; only a GitHub Actions result can establish live API authentication.",
        "- The local schema lacks Kalshi market `status`, `result`, and `settlement_ts`; lifecycle reconciliation is required before settlement claims.",
        "- Market listing ingestion may be truncated at 20 pages; inventory counts are not complete-universe claims.",
        "- ESPN/Tier-B and synthetic inputs must remain distinguishable from league-official inputs. No provenance gate is relaxed by this audit.",
        "- Price jumps without news URLs are flagged, not assigned a cause. Weather actuals are absent in the current stored data.",
        "- Recent connector limitations from the source database are preserved below for review; duplicates are historical log rows, not new findings.",
        "",
        _table(["ID", "Area", "Issue", "Impact", "Workaround", "Status"], [[x.get("id"), x.get("area"), x.get("issue"), x.get("impact"), x.get("workaround"), x.get("status")] for x in audit["limitations"][:30]]),
        "",
        "## Questions to answer to materially improve performance",
        "",
    ]
    lines += [f"{i}. {q}" for i, q in enumerate(audit["open_questions"], 1)]
    lines += [
        "",
        "## Integration handoff",
        "",
        "This session intentionally did not edit shared `savehumanity/`, `data/`, `reports/`, `docs/`, root master links, or other agents’ claimed files. The integration agent should review the JSON findings, reconcile the API snapshot, and make any canonical schema/workflow changes through the designated owner.",
        "",
        "Official API references used for the read-only capture design: [Kalshi Get Orders](https://docs.kalshi.com/api-reference/orders/get-orders), [Get Markets](https://docs.kalshi.com/api-reference/market/get-markets), and [Market Lifecycle](https://docs.kalshi.com/getting_started/market_lifecycle).",
        "",
    ]
    return "\n".join(lines)


def build_dashboard(audit: dict) -> str:
    """Self-contained HTML with strictly separated projection and bet surfaces."""
    def esc(x: Any) -> str:
        return html.escape("" if x is None else str(x))
    def table(headers: list[str], data: list[list[Any]]) -> str:
        if not data:
            return "<p>No rows.</p>"
        return "<table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in row) + "</tr>" for row in data) + "</tbody></table>"
    p = audit["portfolio"]
    finding_rows = [[f["severity"], f["code"], f["count"], f["detail"]] for f in audit["findings"]]
    trade_rows = [[t.get("id"), t.get("ticker"), t.get("status"), t.get("api_status") or "not observed", money(t.get("pnl_usd")), t.get("resolution", {}).get("state")] for t in audit["trades"]]
    projection = [s for s in audit["signals"] if not s.get("trade_ids")]
    projection_rows = [[s.get("id"), s.get("ticker"), s.get("decision"), f"{s.get('gates_passed')}/{s.get('gates_total')}", ", ".join(s.get("failed_gates") or []) or "none"] for s in projection[:100]]
    bet_rows = [[t.get("id"), t.get("ticker"), t.get("units"), t.get("status"), t.get("api_status") or "not observed", t.get("entry_reason")] for t in audit["trades"]]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SaveHumanity · Trade Analysis {esc(audit['generated_at'])}</title>
<style>
body{{font:15px/1.45 system-ui,sans-serif;margin:0;background:#101827;color:#e5edf7}}main{{max-width:1500px;margin:auto;padding:24px}}h1,h2{{color:#8ed8ff}}section{{background:#172337;padding:18px;margin:16px 0;border-radius:10px}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{border:1px solid #385069;padding:7px;text-align:left;vertical-align:top}}th{{background:#213751;color:#bfe8ff}}.warn{{background:#3b2b18;border-left:5px solid #ffb454;padding:12px}}.ok{{color:#8ce99a}}.muted{{color:#a9b8ca}}code{{word-break:break-all}}</style></head>
<body><main><h1>SaveHumanity · Trade Analysis & Strategy Research</h1>
<p class="muted">Session {esc(SESSION_ID)} · generated {esc(audit['generated_at'])} · read-only audit</p>
<div class="warn"><strong>Evidence boundary:</strong> local database records are not API-verified fills. Projection and bet surfaces are separate. No real-money trading is authorized.</div>
<section><h2>Portfolio / evidence summary</h2>{table(['Metric','Value'],[['Evidence mode',p['evidence_mode']],['Signals / local trades',f"{p['signals']} / {p['local_trades']}"],['Open cost basis',money(p['local_open_cost_basis_usd'])],['Local realized PnL',money(p['local_realized_pnl_usd'])],['Local ROI',pct(p['local_roi_on_known_closed_cost'])],['API authenticated / orders',f"{p['api_authenticated']} / {p['api_orders_observed']}"]])}</section>
<section><h2>Integrity findings</h2>{table(['Severity','Finding','Count','Detail'],finding_rows)}</section>
<section><h2>Bet surface · local demo records only</h2><p>API status is shown separately. A local BET or resting row is not proof of a fill.</p>{table(['#','Ticker','Units','Local status','API status','Entry reasoning'],bet_rows)}</section>
<section><h2>Trade ledger detail</h2>{table(['#','Ticker','Local status','API status','Local PnL','Resolution'],trade_rows)}</section>
<section><h2>Projection surface · not bettable</h2><p>These are research signals/rejections without a local trade. They are not recommendations.</p>{table(['Signal','Ticker','Decision','Gates','Failed gates'],projection_rows)}</section>
<section><h2>Rankings</h2><h3>Event types</h3>{table(['League','Trades','Known PnL','PnL','ROI','Win rate'],[[r['name'],r['trades'],r['known_pnl_trades'],money(r['realized_pnl_usd']),pct(r['roi']),pct(r['win_rate'])] for r in audit['rankings']['by_league']])}<h3>Strategies</h3>{table(['Strategy','Trades','Known PnL','PnL','ROI'],[[r['name'],r['trades'],r['known_pnl_trades'],money(r['realized_pnl_usd']),pct(r['roi'])] for r in audit['rankings']['by_strategy']])}</section>
<section><h2>Questions / limitations</h2><ol>{''.join('<li>'+esc(q)+'</li>' for q in audit['open_questions'])}</ol><p class="muted">Full gate evidence, every signal reason, time-price series, weather events and source limitations are in the accompanying Markdown and JSON artifacts.</p></section>
</main></body></html>"""


def build_limitations(audit: dict) -> str:
    lines = [
        "# LIMITATIONS & FLAGGED FOR REVIEW",
        "",
        f"Session `{SESSION_ID}` · generated {audit['generated_at']}",
        "",
        "> **Flagged for Review:** unverified items are labeled for manual review. They do not authorize a trade, settlement, or causal claim.",
        "",
        "## Rule-based findings",
        "",
        _table(["Severity", "Code", "Count", "Detail", "IDs"], [[f["severity"], f["code"], f["count"], f["detail"], ", ".join(map(str, f["ids"]))] for f in audit["findings"]]),
        "",
        "## Connected-tool limitations",
        "",
        _table(["ID", "Area", "Issue", "Impact", "Workaround", "Status"], [[x.get("id"), x.get("area"), x.get("issue"), x.get("impact"), x.get("workaround"), x.get("status")] for x in audit["limitations"]]),
        "",
        "## Questions",
        "",
    ]
    lines += [f"{i}. {q}" for i, q in enumerate(audit["open_questions"], 1)]
    lines += ["", "## Integration request", "", "Canonical changes belong to the designated integration owner. This isolated session did not modify shared outputs.", ""]
    return "\n".join(lines)


def build_daily_report(audit: dict) -> str:
    inv = audit["market_inventory"]
    upcoming = inv["upcoming_sports"][:200]
    props = inv["player_props"][:200]
    lines = [
        "# DAILY PROPS & FULL-GAME MARKETS — PRICE USD / TIME IN SECONDS",
        "",
        f"Generated {audit['generated_at']} · local stored inventory; API lifecycle fields are reconciled only in the JSON audit.",
        "",
        _table(["League", "Markets", "Two-sided", "Unpriced", "Props"], [[n, b["markets"], b["two_sided"], b["unpriced"], b["props"]] for n, b in inv["by_league"].items()]),
        "",
        "## Full-game / sports markets",
        "",
        _table(["Ticker", "League", "Bid $", "Ask $", "Mid $", "OI", "Close UTC", "Seconds to close"], [[m["ticker"], m["league"], m["yes_bid_usd"], m["yes_ask_usd"], m["yes_mid_usd"], m["open_interest"], m["close_time"], round(m["seconds_to_close"] or 0)] for m in upcoming]),
        "",
        f"Showing {len(upcoming)} of {inv.get('upcoming_sports_total', len(inv['upcoming_sports']))} recognized full-game rows; the JSON artifact retains the complete classified inventory.",
        "",
        "## Player props",
        "",
        _table(["Ticker", "League", "Bid $", "Ask $", "Mid $", "OI", "Close UTC", "Seconds to close"], [[m["ticker"], m["league"], m["yes_bid_usd"], m["yes_ask_usd"], m["yes_mid_usd"], m["open_interest"], m["close_time"], round(m["seconds_to_close"] or 0)] for m in props]),
        "",
        f"Showing {len(props)} of {inv.get('player_props_total', len(inv['player_props']))} classified player-prop rows; unclassified rows are not guessed into this table.",
        "",
        inv["caveat"],
        "",
    ]
    return "\n".join(lines)


def sanitize_evidence(value: Any) -> Any:
    """Remove credential-like fields before embedding an external snapshot."""
    sensitive = ("private_key", "key_id", "api_key", "access_key", "signature",
                 "token", "secret", "password", "authorization", "headers", "cookie",
                 "credential")
    if isinstance(value, dict):
        clean = {}
        for key, item in value.items():
            lowered = str(key).lower()
            if any(token in lowered for token in sensitive):
                continue
            clean[str(key)] = sanitize_evidence(item)
        return clean
    if isinstance(value, (list, tuple)):
        return [sanitize_evidence(item) for item in value]
    if isinstance(value, str) and ("-----BEGIN" in value or "KALSHI-ACCESS-" in value):
        return "[redacted]"
    return value


def json_safe(value: Any) -> Any:
    """Convert database/API values to strict JSON without hiding non-finite evidence."""
    if isinstance(value, float):
        return value if math.isfinite(value) else str(value)
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(json_safe(value), indent=2, sort_keys=True, default=str, allow_nan=False) + "\n").encode("utf-8")


def write_outputs(audit: dict, out_dir: str | Path = DEFAULT_OUT, source_files: list[str | Path] | None = None) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    artifacts = {}
    specs = [
        ("TRADE_ANALYSIS_STRATEGY_RESEARCH.md", build_markdown(audit).encode()),
        ("RESEARCH_AUDIT.json", _json_bytes(audit)),
        ("DASHBOARD.html", build_dashboard(audit).encode()),
        ("LIMITATIONS_AND_FLAGGED_FOR_REVIEW.md", build_limitations(audit).encode()),
        ("DAILY_PROPS_AND_FULLGAME_MARKETS.md", build_daily_report(audit).encode()),
    ]
    for logical, content in specs:
        name = unique_name(logical, logical.rsplit(".", 1)[-1], content)
        path = out / name
        path.write_bytes(content)
        artifacts[logical] = {"path": str(path), "name": name, "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}
    # Stable logical names let the manifest and master index link to the current
    # entry points while report versions remain content-addressed.
    master_name = unique_name("SUPREME_MASTER_RESEARCH_LINKS.md", "md")
    manifest_name = unique_name("research_manifest.json", "json")
    if source_files is None:
        source_files = [
            Path(__file__),
            Path(__file__).with_name("readonly_capture__sh-25d88863-3d00f41bcf46cb12.py"),
            Path(__file__).with_name("test_audit_core__sh-25d88863-c198809f04bf3d09.py"),
            Path(__file__).with_name("README__sh-25d88863-e0341b99f3f24a09.md"),
            ROOT / ".github" / "workflows" / "arena-25d88863-read-only__sh-507ea24ad7bba85d.yml",
        ]
    source_records = []
    for source in source_files or []:
        path = Path(source)
        if path.exists():
            content = path.read_bytes()
            source_records.append({"path": str(path), "name": path.name, "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)})
    # Bind the report to the exact read-only input database, if available.
    db_path = Path(audit.get("database") or "")
    if db_path.is_file() and all(str(db_path) != record["path"] for record in source_records):
        digest = hashlib.sha256()
        with db_path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        source_records.append({"path": str(db_path), "name": db_path.name, "sha256": digest.hexdigest(), "bytes": db_path.stat().st_size})
    # Include every current artifact, including prior content-addressed versions,
    # so other agents can retrieve earlier research rather than only the latest.
    all_artifacts = []
    for path in sorted(out.iterdir()):
        if not path.is_file() or path.name in {manifest_name, master_name}:
            continue
        content = path.read_bytes()
        all_artifacts.append({"path": str(path), "name": path.name, "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)})
    branch = "arena/25d88863-savehumanity"
    repo = "https://github.com/bendiggity33-byte/SaveHumanity"
    def gh_link(path: str) -> str:
        return f"{repo}/blob/{branch}/{path}"
    def repo_relative(path: str | Path) -> str:
        candidate = Path(path)
        if not candidate.is_absolute():
            candidate = ROOT / candidate
        try:
            return candidate.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            return str(path)
    def artifact_gh_link(record: dict) -> str:
        relative = repo_relative(record["path"])
        return gh_link(relative) if not relative.startswith(("/", "..")) else record["name"]
    master_lines = [
        "# SUPREME MASTER RESEARCH LINKS",
        "",
        f"Session `{SESSION_ID}` · generated {audit['generated_at']} · isolated research supplement",
        "",
        "> This index covers resources created by this session. It does not claim to replace the repository-wide integration index. All paths are Windows-safe and session-unique. Kalshi DEMO only; no real-money orders.",
        "",
        "## Current deliverables",
        "",
    ]
    for logical, rec in artifacts.items():
        master_lines.append(f"- [{logical}]({rec['name']}) · `{rec['name']}` · sha256 `{rec['sha256']}` · [GitHub]({artifact_gh_link(rec)})")
    master_lines += [
        f"- [Research manifest]({manifest_name}) · `{manifest_name}`",
    ]
    snapshot_name = unique_name("read_only_demo_snapshot.json", "json")
    if (out / snapshot_name).exists():
        master_lines.append(f"- [Read-only capture snapshot]({snapshot_name}) · `{snapshot_name}`")
    else:
        master_lines.append("- Read-only capture snapshot: not captured in this offline run; use the dispatch-only read-only workflow.")
    master_lines += [
        "",
        "## Source entry points",
        "",
    ]
    for source in source_records:
        master_lines.append(f"- `{repo_relative(source['path'])}` · sha256 `{source['sha256']}`")
    master_lines += [
        "",
        "## Verification and integration boundary",
        "",
        "- Local artifact existence and SHA-256 values are checked by the manifest generator.",
        "- Live API authentication/fills require the dispatch-only Actions capture; local rows are not represented as verified fills.",
        "- Shared dashboard, database, reports, root master links and other agents’ scopes were not modified. Integration handoff: GitHub Issue #102.",
        "",
    ]
    master_content = "\n".join(master_lines).encode()
    (out / master_name).write_bytes(master_content)
    manifest = {
        "schema_version": "1.0", "session_id": SESSION_ID, "generated_at": audit["generated_at"],
        "branch": branch, "repository": repo, "artifacts": all_artifacts + [{"path": str(out / master_name), "name": master_name, "sha256": hashlib.sha256(master_content).hexdigest(), "bytes": len(master_content)}],
        "sources": source_records, "current": {k: v["name"] for k, v in artifacts.items()},
        "manifest_name": manifest_name,
        "verification": {"local_files_present": True, "hash_algorithm": "sha256", "api_verification": "requires Actions capture; not asserted offline"},
    }
    manifest_content = _json_bytes(manifest)
    (out / manifest_name).write_bytes(manifest_content)
    return {"artifacts": artifacts, "master": str(out / master_name), "manifest": str(out / manifest_name), "manifest_name": manifest_name, "master_name": master_name}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--live-snapshot", default=None, help="Sanitized read-only capture JSON; never a credentials file")
    parser.add_argument("--now", type=float, default=None, help="Optional fixed Unix time for reproducible tests")
    parser.add_argument("--no-price-ticks", action="store_true")
    parser.add_argument("--source", action="append", default=[], help="Additional source file to hash into the manifest")
    args = parser.parse_args(argv)
    snapshot = None
    if args.live_snapshot:
        snapshot = json.loads(Path(args.live_snapshot).read_text())
    audit = audit_database(args.db, live_snapshot=snapshot, now=args.now, include_price_ticks=not args.no_price_ticks)
    outputs = write_outputs(audit, args.out, source_files=args.source or None)
    print(json.dumps({"portfolio": audit["portfolio"], "findings": audit["findings"], "outputs": outputs}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
