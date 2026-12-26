"""Lossless, read-only-first price-tick archival for SaveHumanity.

No network, credentials, canonical imports or writes to the source database.
The archive is deterministic gzip JSONL; each filename contains the full SHA-256
of its compressed bytes. The manifest records source and row hashes, UTC day
boundaries and provenance. Pruning only operates on a new SQLite copy.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import re
import sqlite3
import tempfile
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator

SESSION = "arena/00c4a6f4-savehumanity"
FORMAT = "savehumanity-price-ticks/1"
SECONDS_PER_DAY = 86_400
GIT_WARNING_BYTES = 50_000_000
GIT_LIMIT_BYTES = 100_000_000
REQUIRED_COLUMNS = ("id", "ticker", "ts", "seconds_to_close", "yes_bid", "yes_ask",
                    "yes_mid", "last_price", "source")
PRICE_COLUMNS = ("yes_bid", "yes_ask", "yes_mid", "last_price")
DEFAULT_SCHEMA = (
    ("id", "INTEGER", 0, None, 1), ("ticker", "TEXT", 1, None, 0),
    ("ts", "REAL", 1, None, 0), ("seconds_to_close", "REAL", 0, None, 0),
    ("yes_bid", "REAL", 0, None, 0), ("yes_ask", "REAL", 0, None, 0),
    ("yes_mid", "REAL", 0, None, 0), ("last_price", "REAL", 0, None, 0),
    ("source", "TEXT", 0, None, 0),
)


class ArchiveError(Exception):
    """A safety or integrity condition prevented completion."""


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_date(value: str) -> date:
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ArchiveError(f"invalid UTC date: {value!r}; expected YYYY-MM-DD") from exc
    if parsed.isoformat() != value:
        raise ArchiveError(f"invalid UTC date: {value!r}; expected YYYY-MM-DD")
    return parsed


def day_bounds(day: date) -> tuple[float, float]:
    start = datetime.combine(day, datetime.min.time(), timezone.utc)
    return start.timestamp(), (start + timedelta(days=1)).timestamp()


def epoch_day(ts: Any) -> date | None:
    if isinstance(ts, bool) or not isinstance(ts, (int, float)) or not math.isfinite(ts):
        return None
    try:
        return date(1970, 1, 1) + timedelta(days=math.floor(ts / SECONDS_PER_DAY))
    except (OverflowError, ValueError):
        return None


def display_source_path(path: Path) -> str:
    path = Path(path).resolve()
    root = Path(__file__).resolve().parents[2]
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def canonical_bytes(value: Any) -> bytes:
    def encode_extra(item):
        if isinstance(item, (bytes, bytearray, memoryview)):
            import base64
            return {"__sqlite_blob_base64__": base64.b64encode(bytes(item)).decode("ascii")}
        raise TypeError(f"not JSON serializable: {type(item).__name__}")
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":"), default=encode_extra).encode("utf-8")


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, value: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False,
                          allow_nan=False) + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(encoded)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def readonly(path: Path) -> sqlite3.Connection:
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ArchiveError(f"not a file: {path}")
    conn = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def schema(conn: sqlite3.Connection) -> list[dict]:
    info = conn.execute("PRAGMA table_info(price_ticks)").fetchall()
    if not info:
        raise ArchiveError("source database has no price_ticks table")
    result = [{"name": r["name"], "type": r["type"], "notnull": bool(r["notnull"]),
               "default": r["dflt_value"], "pk": bool(r["pk"])} for r in info]
    missing = set(REQUIRED_COLUMNS) - {r["name"] for r in result}
    if missing:
        raise ArchiveError(f"price_ticks is missing columns: {sorted(missing)}")
    if not any(r["name"] == "id" and r["pk"] and r["type"].upper() == "INTEGER" for r in result):
        raise ArchiveError("price_ticks.id must be an INTEGER PRIMARY KEY")
    return result


def quote_identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
        raise ArchiveError(f"unsafe SQLite identifier: {value!r}")
    return '"' + value.replace('"', '""') + '"'


def column_list(columns: list[str]) -> str:
    return ",".join(quote_identifier(c) for c in columns)


def ordered_rows(conn: sqlite3.Connection, columns: list[str], start: float | None = None,
                 end: float | None = None) -> Iterator[dict]:
    sql = "SELECT " + column_list(columns) + " FROM price_ticks"
    params: tuple = ()
    if start is not None or end is not None:
        clauses = []
        if start is not None:
            clauses.append("ts >= ?")
            params += (start,)
        if end is not None:
            clauses.append("ts < ?")
            params += (end,)
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY id"
    for row in conn.execute(sql, params):
        yield dict(row)


def row_line(row: dict) -> bytes:
    return canonical_bytes(row) + b"\n"


def row_digest(rows: Iterator[dict]) -> dict:
    h = hashlib.sha256()
    count = 0
    first_id = last_id = first_ts = last_ts = None
    sources: dict[str, int] = {}
    tickers: set[str] = set()
    for row in rows:
        h.update(row_line(row))
        if count == 0:
            first_id = row["id"]
        last_id = row["id"]
        if isinstance(row["ts"], (int, float)) and not isinstance(row["ts"], bool):
            if not math.isfinite(row["ts"]):
                raise ArchiveError(f"non-finite timestamp at price_ticks.id={row['id']}")
            if first_ts is None or row["ts"] < first_ts:
                first_ts = row["ts"]
            if last_ts is None or row["ts"] > last_ts:
                last_ts = row["ts"]
        else:
            raise ArchiveError(f"invalid timestamp at price_ticks.id={row['id']}")
        source = row.get("source") if row.get("source") is not None else "<null>"
        sources[str(source)] = sources.get(str(source), 0) + 1
        if row.get("ticker") is not None:
            tickers.add(str(row["ticker"]))
        count += 1
    return {"rows": count, "rows_sha256": h.hexdigest(), "first_id": first_id,
            "last_id": last_id, "first_ts": first_ts, "last_ts": last_ts,
            "sources": dict(sorted(sources.items())), "tickers": len(tickers)}


def price_valid(value: Any) -> bool:
    return value is None or (isinstance(value, (int, float)) and not isinstance(value, bool)
                             and math.isfinite(value) and 0 <= value <= 1)


def audit_database(path: Path, *, as_of: date | None = None, retain_days: int = 7) -> dict:
    if retain_days < 1:
        raise ArchiveError("retain-days must be >= 1")
    path = Path(path).resolve(strict=True)
    as_of = as_of or utc_now().date()
    initial_hash = file_sha256(path)
    with closing(readonly(path)) as conn:
        conn.execute("BEGIN")
        integrity = [r[0] for r in conn.execute("PRAGMA quick_check")]
        if integrity != ["ok"]:
            raise ArchiveError(f"SQLite quick_check failed: {integrity}")
        columns = schema(conn)
        total = 0
        source_counts: dict[str, int] = {}
        source_latest: dict[str, float] = {}
        ticker_counts: dict[str, int] = {}
        days: dict[str, dict] = {}
        quality = {"invalid_timestamp": 0, "blank_ticker": 0, "missing_source": 0,
                   "no_price": 0, "invalid_price": 0, "crossed_book": 0}
        min_ts = max_ts = None
        for row in ordered_rows(conn, list(REQUIRED_COLUMNS)):
            total += 1
            ticker = row["ticker"]
            source = row["source"] if row["source"] is not None else "<null>"
            source_counts[source] = source_counts.get(source, 0) + 1
            if ticker:
                ticker_counts[str(ticker)] = ticker_counts.get(str(ticker), 0) + 1
            else:
                quality["blank_ticker"] += 1
            if row["source"] is None or not str(row["source"]).strip():
                quality["missing_source"] += 1
            ts = row["ts"]
            day = epoch_day(ts)
            if day is None:
                quality["invalid_timestamp"] += 1
            else:
                key = day.isoformat()
                d = days.setdefault(key, {"date": key, "rows": 0, "first_ts": ts, "last_ts": ts})
                d["rows"] += 1
                d["first_ts"] = min(d["first_ts"], ts)
                d["last_ts"] = max(d["last_ts"], ts)
                min_ts = ts if min_ts is None else min(min_ts, ts)
                max_ts = ts if max_ts is None else max(max_ts, ts)
                source_latest[source] = max(source_latest.get(source, ts), ts)
            if row["last_price"] is None and row["yes_mid"] is None:
                quality["no_price"] += 1
            if any(not price_valid(row[c]) for c in PRICE_COLUMNS):
                quality["invalid_price"] += 1
            bid, ask = row["yes_bid"], row["yes_ask"]
            if (isinstance(bid, (int, float)) and isinstance(ask, (int, float))
                    and math.isfinite(bid) and math.isfinite(ask) and bid > ask):
                quality["crossed_book"] += 1
        duplicate = conn.execute("SELECT COALESCE(SUM(n-1),0) FROM "
                                 "(SELECT COUNT(*) n FROM price_ticks WHERE ticker IS NOT NULL "
                                 "GROUP BY ticker,ts HAVING COUNT(*)>1)").fetchone()[0]
        quality["duplicate_ticker_timestamp"] = int(duplicate or 0)
        table_names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        context: dict[str, Any] = {}
        if "trades" in table_names:
            context["trade_rows"] = conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
            context["trade_statuses"] = {str(r[0]): r[1] for r in conn.execute(
                "SELECT COALESCE(status,'<null>'),COUNT(*) FROM trades GROUP BY status ORDER BY status")}
        if "ledger" in table_names:
            context["ledger_rows"] = conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]
        if "markets" in table_names:
            context["market_rows"] = conn.execute("SELECT COUNT(*) FROM markets").fetchone()[0]
        if "market_resolutions" in table_names:
            context["market_resolution_rows"] = conn.execute(
                "SELECT COUNT(*) FROM market_resolutions").fetchone()[0]
        if "portfolio_snapshots" in table_names:
            context["portfolio_snapshot_rows"] = conn.execute(
                "SELECT COUNT(*) FROM portfolio_snapshots").fetchone()[0]
        conn.rollback()
    cutoff = as_of - timedelta(days=retain_days)
    for item in days.values():
        item["state"] = "open" if item["date"] >= as_of.isoformat() else "closed"
        item["prune_eligible"] = item["date"] < cutoff.isoformat()
    size = path.stat().st_size
    if file_sha256(path) != initial_hash:
        raise ArchiveError("source database changed during audit; retry against a stable checkout")
    git_status = ("BLOCKED" if size >= GIT_LIMIT_BYTES else
                  "WARNING" if size >= GIT_WARNING_BYTES else "OK")
    return {"format": "savehumanity-price-archive-audit/1", "session": SESSION,
            "generated_at": utc_now().isoformat(timespec="seconds"),
            "as_of_date": as_of.isoformat(), "retain_days": retain_days,
            "cutoff_date_exclusive": cutoff.isoformat(), "source": {"path": display_source_path(path),
            "sha256": initial_hash, "bytes": size, "git_status": git_status,
            "git_warning_bytes": GIT_WARNING_BYTES, "git_limit_bytes": GIT_LIMIT_BYTES,
            "sqlite_quick_check": "ok", "columns": columns}, "rows": total,
            "distinct_tickers": len(ticker_counts), "first_ts": min_ts, "last_ts": max_ts,
            "sources": dict(sorted(source_counts.items())),
            "source_latest": dict(sorted(source_latest.items())),
            "days": [days[k] for k in sorted(days)], "quality": quality,
            "top_tickers": [{"ticker": k, "rows": v} for k, v in
                            sorted(ticker_counts.items(), key=lambda x: (-x[1], x[0]))[:12]],
            "prune_eligible_rows": sum(d["rows"] for d in days.values() if d["prune_eligible"]),
            "context": context}


def archive_database(path: Path, output: Path, *, as_of: date | None = None,
                     retain_days: int = 7, include_today: bool = False) -> dict:
    path, output = Path(path).resolve(strict=True), Path(output).resolve()
    if output == path or path in output.parents or output in path.parents:
        # Allow output beside the database but never inside a file or directly overwrite it.
        if output == path or path in output.parents:
            raise ArchiveError("archive output must not be the source database or inside it")
    if output.exists() and not output.is_dir():
        raise ArchiveError(f"archive output is not a directory: {output}")
    if retain_days < 1:
        raise ArchiveError("retain-days must be >= 1")
    as_of = as_of or utc_now().date()
    output.mkdir(parents=True, exist_ok=True)
    audit = audit_database(path, as_of=as_of, retain_days=retain_days)
    if audit["quality"]["invalid_timestamp"]:
        raise ArchiveError("cannot archive: invalid timestamp(s) would not belong to a UTC day")
    manifest: dict[str, Any] = {"format": FORMAT, "session": SESSION,
        "generated_at": utc_now().isoformat(timespec="seconds"), "as_of_date": as_of.isoformat(),
        "include_today": include_today, "retain_days": retain_days,
        "source": {"path": display_source_path(path), "sha256": audit["source"]["sha256"],
                   "bytes": audit["source"]["bytes"]}, "columns": audit["source"]["columns"],
        "partitions": []}
    columns = [c["name"] for c in manifest["columns"]]
    with closing(readonly(path)) as conn:
        conn.execute("BEGIN")
        for day_info in audit["days"]:
            day = parse_date(day_info["date"])
            if day > as_of or (day == as_of and not include_today):
                continue
            start, end = day_bounds(day)
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(dir=output, delete=False) as raw:
                    temporary = Path(raw.name)
                raw_hash = hashlib.sha256()
                rows_hash = hashlib.sha256()
                count = 0
                first_id = last_id = first_ts = last_ts = None
                sources: dict[str, int] = {}
                tickers: set[str] = set()
                raw_bytes = 0
                with temporary.open("wb") as raw_file:
                    with gzip.GzipFile(filename="", mode="wb", fileobj=raw_file,
                                       compresslevel=6, mtime=0) as gz:
                        for row in ordered_rows(conn, columns, start, end):
                            line = row_line(row)
                            raw_hash.update(line)
                            rows_hash.update(line)
                            raw_bytes += len(line)
                            gz.write(line)
                            if count == 0:
                                first_id = row["id"]
                            last_id = row["id"]
                            ts = row["ts"]
                            if not isinstance(ts, (int, float)) or not math.isfinite(ts):
                                raise ArchiveError(f"invalid timestamp at price_ticks.id={row['id']}")
                            first_ts = ts if first_ts is None else min(first_ts, ts)
                            last_ts = ts if last_ts is None else max(last_ts, ts)
                            source = str(row.get("source") if row.get("source") is not None else "<null>")
                            sources[source] = sources.get(source, 0) + 1
                            if row.get("ticker") is not None:
                                tickers.add(str(row["ticker"]))
                            count += 1
                digest = file_sha256(temporary)
                name = f"price_ticks_{day.isoformat()}__sh00c4a6f4__{digest}.jsonl.gz"
                target = output / name
                if target.exists():
                    if file_sha256(target) != digest:
                        raise ArchiveError(f"archive filename collision or corruption: {target}")
                    temporary.unlink(missing_ok=True)
                else:
                    os.replace(temporary, target)
                temporary = None
                manifest["partitions"].append({"date": day.isoformat(),
                    "state": "open" if day >= as_of else "closed", "file": name,
                    "sha256": digest, "uncompressed_sha256": raw_hash.hexdigest(),
                    "rows_sha256": rows_hash.hexdigest(), "rows": count,
                    "first_id": first_id, "last_id": last_id, "first_ts": first_ts,
                    "last_ts": last_ts, "sources": dict(sorted(sources.items())),
                    "tickers": len(tickers), "bytes": target.stat().st_size,
                    "uncompressed_bytes": raw_bytes})
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
        conn.rollback()
    if file_sha256(path) != audit["source"]["sha256"]:
        raise ArchiveError("source database changed during archival; retry against a stable checkout")
    manifest["partition_count"] = len(manifest["partitions"])
    manifest["rows"] = sum(p["rows"] for p in manifest["partitions"])
    manifest["bytes"] = sum(p["bytes"] for p in manifest["partitions"])
    manifest_path = output / "manifest__sh00c4a6f4.json"
    write_json(manifest_path, manifest)
    return manifest


def load_manifest(path: Path) -> dict:
    path = Path(path)
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ArchiveError(f"cannot read archive manifest: {exc}") from exc
    if manifest.get("format") != FORMAT:
        raise ArchiveError("unsupported archive format")
    if not isinstance(manifest.get("as_of_date"), str):
        raise ArchiveError("manifest as_of_date is required")
    parse_date(manifest["as_of_date"])
    if not isinstance(manifest.get("partitions"), list):
        raise ArchiveError("manifest partitions must be a list")
    columns = manifest.get("columns", [])
    if not isinstance(columns, list) or not set(REQUIRED_COLUMNS) <= {c.get("name") for c in columns if isinstance(c, dict)}:
        raise ArchiveError("manifest schema is missing required columns")
    if len({c.get("name") for c in columns if isinstance(c, dict)}) != len(columns):
        raise ArchiveError("manifest schema contains duplicate columns")
    source_hash = (manifest.get("source") or {}).get("sha256", "")
    if not isinstance(source_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", source_hash):
        raise ArchiveError("manifest source SHA-256 is invalid")
    return manifest


def partition_path(manifest_path: Path, item: dict, archive_dir: Path | None = None) -> Path:
    name = item.get("file", "")
    if (not isinstance(name, str) or not re.fullmatch(
            r"price_ticks_\d{4}-\d{2}-\d{2}__sh00c4a6f4__[0-9a-f]{64}\.jsonl\.gz", name)):
        raise ArchiveError(f"unsafe archive filename: {name!r}")
    base = Path(archive_dir).resolve() if archive_dir is not None else Path(manifest_path).resolve().parent
    return base / name


def iter_partition(manifest_path: Path, item: dict, archive_dir: Path | None = None) -> Iterator[dict]:
    path = partition_path(manifest_path, item, archive_dir)
    if not path.is_file():
        raise ArchiveError(f"archive partition missing: {path}")
    if file_sha256(path) != item.get("sha256"):
        raise ArchiveError(f"archive compressed SHA-256 mismatch: {path.name}")
    if path.stat().st_size != item.get("bytes"):
        raise ArchiveError(f"archive size mismatch: {path.name}")
    raw_hash = hashlib.sha256()
    rows_hash = hashlib.sha256()
    count = raw_bytes = 0
    previous_id = None
    day = parse_date(item["date"])
    start, end = day_bounds(day)
    with gzip.open(path, "rb") as handle:
        for raw in handle:
            raw_hash.update(raw)
            raw_bytes += len(raw)
            try:
                row = json.loads(raw)
            except (ValueError, UnicodeDecodeError) as exc:
                raise ArchiveError(f"invalid JSONL in {path.name}: {exc}") from exc
            if not isinstance(row, dict):
                raise ArchiveError(f"archive row is not an object: {path.name}")
            if raw != row_line(row):
                raise ArchiveError(f"noncanonical JSONL in {path.name}")
            rows_hash.update(raw)
            if not isinstance(row.get("id"), int) or isinstance(row.get("id"), bool):
                raise ArchiveError(f"invalid row id in {path.name}")
            if previous_id is not None and row["id"] <= previous_id:
                raise ArchiveError(f"row ids not strictly increasing in {path.name}")
            previous_id = row["id"]
            ts = row.get("ts")
            if not isinstance(ts, (int, float)) or not math.isfinite(ts) or not start <= ts < end:
                raise ArchiveError(f"row timestamp outside partition {day}: {path.name}")
            count += 1
            yield row
    if count != item.get("rows") or raw_bytes != item.get("uncompressed_bytes"):
        raise ArchiveError(f"row count/size mismatch: {path.name}")
    if raw_hash.hexdigest() != item.get("uncompressed_sha256") or rows_hash.hexdigest() != item.get("rows_sha256"):
        raise ArchiveError(f"row/uncompressed SHA-256 mismatch: {path.name}")


def verify_manifest(path: Path, source: Path | None = None, archive_dir: Path | None = None) -> dict:
    path = Path(path)
    manifest = load_manifest(path)
    if manifest.get("partition_count") != len(manifest["partitions"]):
        raise ArchiveError("manifest partition count mismatch")
    if manifest.get("rows") != sum(p["rows"] for p in manifest["partitions"]):
        raise ArchiveError("manifest total row count mismatch")
    if manifest.get("bytes") != sum(p["bytes"] for p in manifest["partitions"]):
        raise ArchiveError("manifest total byte count mismatch")
    days: set[str] = set()
    verified = []
    source_conn = readonly(source) if source else None
    try:
        if source_conn:
            source_conn.execute("BEGIN")
            source_columns = [c["name"] for c in schema(source_conn)]
            manifest_columns = [c["name"] for c in manifest.get("columns", [])]
            if source_columns != manifest_columns:
                raise ArchiveError("source schema differs from archive manifest")
        for item in manifest["partitions"]:
            day = parse_date(item["date"])
            if day.isoformat() in days:
                raise ArchiveError(f"duplicate partition day: {day}")
            days.add(day.isoformat())
            partition_path(path, item, archive_dir)
            if not item.get("file", "").startswith(f"price_ticks_{day.isoformat()}__"):
                raise ArchiveError(f"archive filename does not match partition date: {day}")
            if not isinstance(item.get("sha256"), str) or not item["file"].endswith(f"__{item['sha256']}.jsonl.gz"):
                raise ArchiveError(f"archive filename does not contain its SHA-256: {day}")
            if item.get("state") not in ("open", "closed"):
                raise ArchiveError(f"invalid partition state: {day}")
            as_of = parse_date(manifest["as_of_date"])
            if (item["state"] == "open") != (day >= as_of):
                raise ArchiveError(f"partition state disagrees with as-of date: {day}")
            rows = iter_partition(path, item, archive_dir)
            digest = row_digest(rows)
            for key in ("rows", "rows_sha256", "first_id", "last_id", "first_ts", "last_ts", "sources", "tickers"):
                if digest[key] != item.get(key):
                    raise ArchiveError(f"partition {day} {key} mismatch")
            if source_conn:
                start, end = day_bounds(day)
                live = row_digest(ordered_rows(source_conn, source_columns, start, end))
                if live != digest:
                    raise ArchiveError(f"source differs from archived partition {day}; re-archive before pruning")
            verified.append({"date": day.isoformat(), "rows": digest["rows"], "sha256": item["sha256"]})
        if source_conn:
            source_conn.rollback()
    finally:
        if source_conn:
            source_conn.close()
    return {"ok": True, "partitions": len(verified), "rows": sum(p["rows"] for p in verified),
            "verified": verified, "source_compared": bool(source)}


def table_digest(conn: sqlite3.Connection, table: str) -> str:
    if table.startswith("sqlite_"):
        raise ArchiveError("SQLite internal tables are not part of non-price integrity")
    q = quote_identifier(table)
    info = conn.execute(f"PRAGMA table_info({q})").fetchall()
    if not info:
        raise ArchiveError(f"table disappeared: {table}")
    columns = [r["name"] for r in info]
    # Stable logical row order, independent of implicit rowids changed by VACUUM.
    order = column_list(columns)
    h = hashlib.sha256()
    for row in conn.execute(f"SELECT {column_list(columns)} FROM {q} ORDER BY {order}"):
        h.update(row_line(dict(row)))
    return h.hexdigest()


def nonprice_digests(conn: sqlite3.Connection) -> dict[str, str]:
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' "
                                         "AND name NOT LIKE 'sqlite_%' AND name != 'price_ticks' ORDER BY name")]
    return {table: table_digest(conn, table) for table in tables}


def backup(source: Path, output: Path) -> None:
    source, output = Path(source).resolve(strict=True), Path(output).resolve()
    if output.exists():
        raise ArchiveError(f"output already exists; refusing to overwrite: {output}")
    if output == source or output in source.parents or source in output.parents:
        raise ArchiveError("output must not overlap the source database")
    output.parent.mkdir(parents=True, exist_ok=True)
    with closing(readonly(source)) as src:
        with closing(sqlite3.connect(output)) as dst:
            src.backup(dst)


def copy_prune(source: Path, manifest_path: Path, output: Path, *, as_of: date | None = None,
               retain_days: int = 7, archive_dir: Path | None = None) -> dict:
    if retain_days < 1:
        raise ArchiveError("retain-days must be >= 1")
    source, output = Path(source).resolve(strict=True), Path(output).resolve()
    if output.exists():
        raise ArchiveError(f"output already exists; refusing to overwrite: {output}")
    as_of = as_of or utc_now().date()
    cutoff = as_of - timedelta(days=retain_days)
    manifest = load_manifest(manifest_path)
    verified = verify_manifest(manifest_path, archive_dir=archive_dir)
    by_day = {p["date"]: p for p in manifest["partitions"]}
    audit = audit_database(source, as_of=as_of, retain_days=retain_days)
    if audit["quality"]["invalid_timestamp"]:
        raise ArchiveError("cannot prune: invalid timestamps cannot be safely assigned to a partition")
    eligible = [d for d in audit["days"] if d["prune_eligible"]]
    with closing(readonly(source)) as source_conn:
        source_columns = [c["name"] for c in schema(source_conn)]
        if source_columns != [c["name"] for c in manifest.get("columns", [])]:
            raise ArchiveError("source schema differs from archive manifest")
        for day in eligible:
            item = by_day.get(day["date"])
            if not item or item.get("state") != "closed":
                raise ArchiveError(f"eligible day {day['date']} is missing a closed archive; re-archive")
            if item["rows"] != day["rows"]:
                raise ArchiveError(f"eligible day {day['date']} changed; re-archive")
            start, end = day_bounds(parse_date(day["date"]))
            live = row_digest(ordered_rows(source_conn, source_columns, start, end))
            if live["rows_sha256"] != item["rows_sha256"]:
                raise ArchiveError(f"eligible day {day['date']} changed; re-archive")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        temporary.unlink()
        backup(source, temporary)
        with closing(readonly(source)) as src, closing(sqlite3.connect(temporary)) as dst:
            src.row_factory = dst.row_factory = sqlite3.Row
            src.execute("BEGIN")
            before_nonprice = nonprice_digests(src)
            columns = [c["name"] for c in schema(src)]
            retained_before = row_digest(ordered_rows(src, columns, day_bounds(cutoff)[0], None))
            dst.execute("PRAGMA secure_delete=ON")
            dst.execute("DELETE FROM price_ticks WHERE ts < ?", (day_bounds(cutoff)[0],))
            dst.commit()
            dst.execute("VACUUM")
            after_nonprice = nonprice_digests(dst)
            if after_nonprice != before_nonprice:
                raise ArchiveError("non-price tables changed during pruning")
            retained_after = row_digest(ordered_rows(dst, columns, day_bounds(cutoff)[0], None))
            if retained_after != retained_before:
                raise ArchiveError("retained price rows changed during pruning")
            remaining = dst.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0]
            if remaining != retained_before["rows"]:
                raise ArchiveError("unexpected rows remain after pruning")
            integrity = [r[0] for r in dst.execute("PRAGMA integrity_check")]
            if integrity != ["ok"]:
                raise ArchiveError(f"pruned copy integrity_check failed: {integrity}")
            src.rollback()
        if file_sha256(source) != audit["source"]["sha256"]:
            raise ArchiveError("source database changed during copy/prune; retry against a stable checkout")
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    return {"ok": True, "source": display_source_path(source), "output": str(output),
            "source_sha256": audit["source"]["sha256"], "output_sha256": file_sha256(output),
            "source_bytes": audit["source"]["bytes"], "output_bytes": output.stat().st_size,
            "archived_rows": sum(d["rows"] for d in eligible), "retained_rows": remaining,
            "eligible_days": [d["date"] for d in eligible], "retention_days": retain_days,
            "cutoff_date_exclusive": cutoff.isoformat(), "archive_verified": verified,
            "nonprice_tables_verified": len(before_nonprice), "sqlite_integrity": "ok"}


def create_price_table(conn: sqlite3.Connection, columns: list[dict]) -> None:
    fields = []
    for col in columns:
        name = quote_identifier(col["name"])
        typ = col.get("type") or ""
        if not re.fullmatch(r"[A-Za-z0-9_(), ]*", typ):
            raise ArchiveError(f"unsafe SQLite type: {typ!r}")
        field = name + (" " + typ if typ else "")
        if col.get("pk"):
            field += " PRIMARY KEY"
        if col.get("notnull") and not col.get("pk"):
            field += " NOT NULL"
        if col.get("default") is not None:
            default = str(col["default"])
            if not re.fullmatch(r"(?:NULL|CURRENT_TIMESTAMP|[+-]?[0-9]+(?:\.[0-9]+)?|'[^']*')", default, re.I):
                raise ArchiveError(f"unsafe SQLite default: {default!r}")
            field += " DEFAULT " + default
        fields.append(field)
    conn.execute("CREATE TABLE price_ticks (" + ",".join(fields) + ")")


def restore_archive(manifest_path: Path, output: Path, *, base: Path | None = None,
                    archive_dir: Path | None = None) -> dict:
    manifest_path, output = Path(manifest_path), Path(output).resolve()
    if output.exists():
        raise ArchiveError(f"output already exists; refusing to overwrite: {output}")
    manifest = load_manifest(manifest_path)
    verified = verify_manifest(manifest_path, archive_dir=archive_dir)
    columns = manifest.get("columns") or []
    if not columns or not set(REQUIRED_COLUMNS) <= {c["name"] for c in columns}:
        raise ArchiveError("manifest schema is missing required columns")
    names = [c["name"] for c in columns]
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        temporary.unlink()
        if base:
            backup(base, temporary)
        with closing(sqlite3.connect(temporary)) as conn:
            conn.row_factory = sqlite3.Row
            existing = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='price_ticks'").fetchone()
            if not existing:
                create_price_table(conn, columns)
            current = [c["name"] for c in schema(conn)]
            if current != names:
                raise ArchiveError("base database price_ticks schema differs from archive")
            inserted = skipped = 0
            for item in manifest["partitions"]:
                for row in iter_partition(manifest_path, item, archive_dir):
                    if set(row) != set(names):
                        raise ArchiveError("archive row columns differ from manifest")
                    values = []
                    for col in columns:
                        value = row[col["name"]]
                        if (str(col.get("type", "")).upper() == "BLOB" and isinstance(value, dict)
                                and set(value) == {"__sqlite_blob_base64__"}):
                            import base64
                            value = base64.b64decode(value["__sqlite_blob_base64__"], validate=True)
                        values.append(value)
                    values = tuple(values)
                    cur = conn.execute("INSERT INTO price_ticks (" + column_list(names) + ") VALUES (" +
                                       ",".join("?" for _ in names) + ") ON CONFLICT(id) DO NOTHING", values)
                    if cur.rowcount == 1:
                        inserted += 1
                    else:
                        existing_row = conn.execute("SELECT " + column_list(names) +
                                                    " FROM price_ticks WHERE id=?", (row["id"],)).fetchone()
                        if not existing_row or canonical_bytes(dict(existing_row)) != canonical_bytes(row):
                            raise ArchiveError(f"id conflict with different data: {row['id']}")
                        skipped += 1
            conn.commit()
            integrity = [r[0] for r in conn.execute("PRAGMA integrity_check")]
            if integrity != ["ok"]:
                raise ArchiveError(f"restored integrity_check failed: {integrity}")
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    return {"ok": True, "output": str(output), "inserted": inserted, "identical_existing": skipped,
            "archive_verified": verified, "sqlite_integrity": "ok"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    audit_p = sub.add_parser("audit", help="read-only operational audit")
    audit_p.add_argument("--db", type=Path, required=True)
    audit_p.add_argument("--output", type=Path)
    audit_p.add_argument("--as-of", type=parse_date)
    audit_p.add_argument("--retain-days", type=int, default=7)
    archive_p = sub.add_parser("archive", help="write immutable daily gzip JSONL archives")
    archive_p.add_argument("--db", type=Path, required=True)
    archive_p.add_argument("--output", type=Path, required=True)
    archive_p.add_argument("--as-of", type=parse_date)
    archive_p.add_argument("--retain-days", type=int, default=7)
    archive_p.add_argument("--include-today", action="store_true")
    verify_p = sub.add_parser("verify", help="verify hashes and optional live-source equality")
    verify_p.add_argument("--manifest", type=Path, required=True)
    verify_p.add_argument("--db", type=Path)
    verify_p.add_argument("--archive-dir", type=Path)
    prune_p = sub.add_parser("prune-copy", help="archive-verified prune to a NEW database copy only")
    prune_p.add_argument("--db", type=Path, required=True)
    prune_p.add_argument("--manifest", type=Path, required=True)
    prune_p.add_argument("--output", type=Path, required=True)
    prune_p.add_argument("--as-of", type=parse_date)
    prune_p.add_argument("--retain-days", type=int, default=7)
    prune_p.add_argument("--archive-dir", type=Path)
    restore_p = sub.add_parser("restore", help="restore archives into a NEW database")
    restore_p.add_argument("--manifest", type=Path, required=True)
    restore_p.add_argument("--output", type=Path, required=True)
    restore_p.add_argument("--base", type=Path)
    restore_p.add_argument("--archive-dir", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "audit":
            result = audit_database(args.db, as_of=args.as_of, retain_days=args.retain_days)
            if args.output:
                write_json(args.output, result)
        elif args.command == "archive":
            result = archive_database(args.db, args.output, as_of=args.as_of,
                                      retain_days=args.retain_days, include_today=args.include_today)
        elif args.command == "verify":
            result = verify_manifest(args.manifest, args.db, args.archive_dir)
        elif args.command == "prune-copy":
            result = copy_prune(args.db, args.manifest, args.output, as_of=args.as_of,
                                retain_days=args.retain_days, archive_dir=args.archive_dir)
        else:
            result = restore_archive(args.manifest, args.output, base=args.base, archive_dir=args.archive_dir)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
        return 0
    except (ArchiveError, OSError, sqlite3.Error, ValueError) as exc:
        print(f"archive error: {exc}", file=__import__("sys").stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
