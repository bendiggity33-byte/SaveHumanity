"""Offline regression tests for isolated price archive/retention (stdlib only)."""
from __future__ import annotations

import gzip
import hashlib
import json
import re
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from research.arena_00c4a6f4.archive__sh00c4a6f4 import (
    ArchiveError, DEFAULT_SCHEMA, archive_database, audit_database, copy_prune,
    create_price_table, day_bounds, epoch_day, file_sha256, load_manifest,
    readonly, restore_archive, verify_manifest,
)
from research.arena_00c4a6f4.dashboard__sh00c4a6f4 import render


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "source.db"
        self.archives = self.root / "archives"
        with sqlite3.connect(self.db) as conn:
            create_price_table(conn, [{"name": n, "type": t, "notnull": bool(nn),
                                       "default": d, "pk": bool(pk)} for n, t, nn, d, pk in DEFAULT_SCHEMA])
            conn.execute("CREATE TABLE ledger(seq INTEGER PRIMARY KEY, payload BLOB)")
            conn.execute("INSERT INTO ledger VALUES(1,?)", (b"\x00\xffledger",))
            conn.execute("CREATE TABLE trades(id INTEGER PRIMARY KEY, status TEXT)")
            conn.execute("INSERT INTO trades VALUES(1,'resting')")
            conn.commit()
        self.old = day_bounds(date(2026, 12, 18))[0] + 3600
        self.recent = day_bounds(date(2026, 12, 25))[0] + 3600
        self.today = day_bounds(date(2026, 12, 26))[0] + 3600
        self.insert(1, "OLD-A", self.old, source="kalshi_demo")
        self.insert(2, "OLD-B", self.old + 10, source="SEED_SYNTHETIC")
        self.insert(3, "RECENT", self.recent, source="kalshi_demo")
        self.insert(4, "TODAY", self.today, source="kalshi_demo")

    def tearDown(self):
        self.tmp.cleanup()

    def insert(self, ident, ticker, ts, *, source="kalshi_demo", bid=.4, ask=.6, mid=.5, last=.5):
        with sqlite3.connect(self.db) as conn:
            conn.execute("INSERT INTO price_ticks VALUES(?,?,?,?,?,?,?,?,?)",
                         (ident, ticker, ts, 900, bid, ask, mid, last, source))

    def manifest(self, **kwargs):
        archive_database(self.db, self.archives, as_of=date(2026, 12, 26), **kwargs)
        return self.archives / "manifest__sh00c4a6f4.json"

    def test_utc_boundaries_are_exact(self):
        start, end = day_bounds(date(2026, 12, 26))
        self.assertEqual(epoch_day(start - 0.001), date(2026, 12, 25))
        self.assertEqual(epoch_day(start), date(2026, 12, 26))
        self.assertEqual(epoch_day(end - 0.001), date(2026, 12, 26))
        self.assertEqual(epoch_day(end), date(2026, 12, 27))
        self.assertIsNone(epoch_day(float("nan")))
        self.assertIsNone(epoch_day("not-a-timestamp"))

    def test_audit_is_readonly_and_labels_synthetic(self):
        before = file_sha256(self.db)
        report = audit_database(self.db, as_of=date(2026, 12, 26), retain_days=7)
        self.assertEqual(file_sha256(self.db), before)
        self.assertEqual(report["rows"], 4)
        self.assertEqual(report["distinct_tickers"], 4)
        self.assertEqual(report["sources"], {"SEED_SYNTHETIC": 1, "kalshi_demo": 3})
        self.assertEqual(report["prune_eligible_rows"], 2)
        self.assertEqual(report["context"]["trade_statuses"], {"resting": 1})
        self.assertEqual(report["quality"]["invalid_price"], 0)
        self.assertEqual(report["source"]["sha256"], before)

    def test_quality_detects_duplicate_crossed_missing_and_invalid(self):
        self.insert(5, "RECENT", self.recent, source=None, bid=.8, ask=.2, mid=None, last=None)
        self.insert(6, "BAD", self.recent + 10, source="kalshi_demo", bid=1.2, ask=.2, mid=.2, last=.2)
        report = audit_database(self.db, as_of=date(2026, 12, 26))
        q = report["quality"]
        self.assertEqual(q["duplicate_ticker_timestamp"], 1)
        self.assertEqual(q["crossed_book"], 2)
        self.assertEqual(q["missing_source"], 1)
        self.assertEqual(q["no_price"], 1)
        self.assertEqual(q["invalid_price"], 1)

    def test_archive_is_deterministic_and_open_day_is_explicit(self):
        p = self.manifest()
        first = load_manifest(p)
        self.assertEqual([x["date"] for x in first["partitions"]], ["2026-12-18", "2026-12-25"])
        self.assertEqual(first["rows"], 3)
        names = [x["file"] for x in first["partitions"]]
        self.assertTrue(all(re.fullmatch(r"price_ticks_\d{4}-\d{2}-\d{2}__sh00c4a6f4__[0-9a-f]{64}\.jsonl\.gz", n) for n in names))
        self.assertTrue(all(len(n) < 255 and not set('<>:"/\\|?*') & set(n) for n in names))
        self.assertEqual(verify_manifest(p, self.db)["rows"], 3)
        second = archive_database(self.db, self.archives, as_of=date(2026, 12, 26))
        self.assertEqual([x["sha256"] for x in second["partitions"]], [x["sha256"] for x in first["partitions"]])
        self.assertEqual(len(list(self.archives.glob("*.gz"))), 2)
        open_manifest = self.manifest(include_today=True)
        open_data = load_manifest(open_manifest)
        self.assertEqual(open_data["partitions"][-1]["state"], "open")
        self.assertEqual(open_data["rows"], 4)
        self.assertEqual(verify_manifest(open_manifest, self.db)["rows"], 4)

    def test_archive_immutable_on_backfill(self):
        p = self.manifest()
        old = load_manifest(p)["partitions"][0]
        self.insert(5, "LATE", self.old + 20)
        p = self.manifest()
        new = load_manifest(p)["partitions"][0]
        self.assertNotEqual(old["file"], new["file"])
        self.assertTrue((self.archives / old["file"]).exists())
        self.assertTrue((self.archives / new["file"]).exists())
        self.assertEqual(new["rows"], 3)
        self.assertEqual(verify_manifest(p, self.db)["rows"], 4)

    def test_corruption_and_source_mismatch_are_rejected(self):
        p = self.manifest()
        data = load_manifest(p)
        partition = self.archives / data["partitions"][0]["file"]
        original = partition.read_bytes()
        partition.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
        with self.assertRaisesRegex(ArchiveError, "compressed SHA-256 mismatch"):
            verify_manifest(p)
        partition.write_bytes(original)
        self.insert(5, "LATE", self.old + 20)
        with self.assertRaisesRegex(ArchiveError, "source differs"):
            verify_manifest(p, self.db)
        with self.assertRaisesRegex(ArchiveError, "changed"):
            copy_prune(self.db, p, self.root / "pruned.db", as_of=date(2026, 12, 26), retain_days=7)
        self.assertFalse((self.root / "pruned.db").exists())

    def test_prune_copy_preserves_source_nonprice_and_retained_ticks(self):
        p = self.manifest(include_today=True)
        source_hash = file_sha256(self.db)
        out = self.root / "pruned.db"
        result = copy_prune(self.db, p, out, as_of=date(2026, 12, 26), retain_days=7)
        self.assertTrue(result["ok"])
        self.assertEqual(result["archived_rows"], 2)
        self.assertEqual(result["retained_rows"], 2)
        self.assertEqual(result["nonprice_tables_verified"], 2)
        self.assertEqual(file_sha256(self.db), source_hash)
        with readonly(out) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0], 2)
            self.assertEqual(conn.execute("SELECT id FROM price_ticks ORDER BY id").fetchall()[0][0], 3)
            self.assertEqual(conn.execute("SELECT payload FROM ledger").fetchone()[0], b"\x00\xffledger")
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        with self.assertRaisesRegex(ArchiveError, "already exists"):
            copy_prune(self.db, p, out, as_of=date(2026, 12, 26), retain_days=7)

    def test_open_day_changes_do_not_block_pruning_closed_days(self):
        p = self.manifest(include_today=True)
        self.insert(5, "LATE-TODAY", self.today + 10)
        result = copy_prune(self.db, p, self.root / "pruned.db", as_of=date(2026, 12, 26), retain_days=7)
        self.assertEqual(result["archived_rows"], 2)
        self.assertEqual(result["retained_rows"], 3)

    def test_restore_fresh_and_into_pruned_copy(self):
        p = self.manifest(include_today=True)
        fresh = self.root / "fresh.db"
        result = restore_archive(p, fresh)
        self.assertEqual(result["inserted"], 4)
        self.assertEqual(result["identical_existing"], 0)
        with readonly(fresh) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0], 4)
        pruned = self.root / "pruned.db"
        copy_prune(self.db, p, pruned, as_of=date(2026, 12, 26), retain_days=7)
        restored = self.root / "restored.db"
        result = restore_archive(p, restored, base=pruned)
        self.assertEqual(result["inserted"], 2)
        self.assertEqual(result["identical_existing"], 2)
        with readonly(restored) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM price_ticks").fetchone()[0], 4)
            self.assertEqual(conn.execute("SELECT payload FROM ledger").fetchone()[0], b"\x00\xffledger")

    def test_restore_conflicting_id_fails_without_output(self):
        p = self.manifest()
        base = self.root / "base.db"
        with sqlite3.connect(base) as conn:
            create_price_table(conn, [{"name": n, "type": t, "notnull": bool(nn),
                                       "default": d, "pk": bool(pk)} for n, t, nn, d, pk in DEFAULT_SCHEMA])
            conn.execute("INSERT INTO price_ticks VALUES(1,'CONFLICT',?,900,.4,.6,.5,.5,'kalshi_demo')", (self.old,))
        output = self.root / "conflict.db"
        with self.assertRaisesRegex(ArchiveError, "id conflict"):
            restore_archive(p, output, base=base)
        self.assertFalse(output.exists())

    def test_invalid_timestamp_blocks_archive(self):
        self.insert(5, "BAD-TIME", "not-a-time")
        report = audit_database(self.db, as_of=date(2026, 12, 26))
        self.assertEqual(report["quality"]["invalid_timestamp"], 1)
        with self.assertRaisesRegex(ArchiveError, "invalid timestamp"):
            archive_database(self.db, self.archives, as_of=date(2026, 12, 26))
        self.assertFalse((self.archives / "manifest__sh00c4a6f4.json").exists())

    def test_manifest_rejects_path_traversal_and_wrong_filename_hash(self):
        p = self.manifest()
        manifest = load_manifest(p)
        original = manifest["partitions"][0]["file"]
        manifest["partitions"][0]["file"] = "../escape.jsonl.gz"
        p.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ArchiveError, "unsafe archive filename"):
            verify_manifest(p)
        manifest["partitions"][0]["file"] = original.replace(manifest["partitions"][0]["sha256"], "0" * 64)
        p.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ArchiveError, "filename does not contain"):
            verify_manifest(p)

    def test_manifest_can_reference_a_separate_archive_directory(self):
        p = self.manifest()
        elsewhere = self.root / "manifest-copy.json"
        elsewhere.write_bytes(p.read_bytes())
        self.assertEqual(verify_manifest(elsewhere, self.db, self.archives)["rows"], 3)
        restored = self.root / "restored-external.db"
        self.assertEqual(restore_archive(elsewhere, restored, archive_dir=self.archives)["inserted"], 3)

    def test_empty_archive_is_valid_when_no_closed_days_exist(self):
        archive_database(self.db, self.archives, as_of=date(2026, 12, 17))
        p = self.archives / "manifest__sh00c4a6f4.json"
        self.assertEqual(load_manifest(p)["rows"], 0)
        self.assertEqual(verify_manifest(p, self.db)["partitions"], 0)

    def test_prune_refuses_missing_archive_and_leaves_source_unchanged(self):
        p = self.manifest()
        manifest = load_manifest(p)
        (self.archives / manifest["partitions"][0]["file"]).unlink()
        before = file_sha256(self.db)
        with self.assertRaisesRegex(ArchiveError, "missing"):
            copy_prune(self.db, p, self.root / "pruned.db", as_of=date(2026, 12, 26), retain_days=7)
        self.assertEqual(file_sha256(self.db), before)
        self.assertFalse((self.root / "pruned.db").exists())

    def test_dashboard_escapes_and_keeps_surfaces_separate(self):
        report = audit_database(self.db, as_of=date(2026, 12, 26))
        report["top_tickers"] = [{"ticker": "<script>alert(1)</script>", "rows": 2}]
        page = render(report, archive_manifest={"rows": 4, "bytes": 1234,
                                                "partitions": [{"sha256": "a" * 64}]})
        self.assertIn("Archive evidence", page)
        self.assertIn("a" * 64, page)
        self.assertIn('id="source-hash"', page)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("not a live browser feed", page)
        self.assertIn("Canonical trade analysis", page)
        self.assertIn("does not calculate ROI", page)
        self.assertIn("Flagged for review", page)
        self.assertIn('id="ticker-search"', page)
        self.assertIn('id="snapshot"', page)


if __name__ == "__main__":
    unittest.main()
