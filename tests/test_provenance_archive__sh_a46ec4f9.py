"""Tests for the durable sh_a46ec4f9 provenance archive."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from savehumanity.db import connect
from savehumanity.provenance_archive__sh_a46ec4f9 import (
    export_archive,
    sha256_file,
    verify_archive,
)

ROOT = Path(__file__).resolve().parents[1]
TS = 1_800_000_000.0


def _fixture_db(path: Path) -> None:
    conn = connect(path)
    conn.execute(
        "INSERT INTO ingestions(source,source_url,retrieved_at,payload_sha256,kind,record_count) "
        "VALUES('kalshi_demo','https://external-api.demo.kalshi.co/trade-api/v2/markets',?,?, 'kalshi_demo_markets',1)",
        (TS, "a" * 64),
    )
    conn.execute(
        "INSERT INTO games(game_id,league,date,away_team,home_team,source,retrieved_at) "
        "VALUES('G','NBA','2026-12-28','A','H','SEED_SYNTHETIC',?)",
        (TS,),
    )
    conn.execute(
        "INSERT INTO markets(ticker,game_id,source,retrieved_at) VALUES('T','G','kalshi_demo',?)",
        (TS,),
    )
    conn.execute(
        "INSERT INTO signals(game_id,ticker,decision) VALUES('G','T','REJECT')"
    )
    conn.execute(
        "INSERT INTO price_ticks(ticker,ts,source) VALUES('T',?,'kalshi_demo')",
        (TS,),
    )
    conn.commit()
    conn.close()


def test_archive_roundtrip_verifies_and_preserves_source_db(tmp_path):
    db = tmp_path / "source.db"
    archive = tmp_path / "archive.jsonl"
    manifest_path = tmp_path / "manifest.json"
    _fixture_db(db)
    before = sha256_file(db)
    manifest = export_archive(db, archive, manifest_path)
    assert manifest["record_count"] >= 4
    assert manifest["table_counts"]["price_ticks"] == 1
    assert sha256_file(db) == before
    result = verify_archive(archive, manifest_path)
    assert result["ok"] is True, result
    assert result["bad_row_lines"] == []


def test_archive_detects_row_tampering_even_with_updated_manifest_hash(tmp_path):
    db = tmp_path / "source.db"
    archive = tmp_path / "archive.jsonl"
    manifest_path = tmp_path / "manifest.json"
    _fixture_db(db)
    export_archive(db, archive, manifest_path)
    lines = [json.loads(line) for line in archive.read_text().splitlines() if line.strip()]
    lines[0]["row"]["tampered"] = True
    archive.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in lines))
    manifest = json.loads(manifest_path.read_text())
    manifest["archive_sha256"] = sha256_file(archive)
    manifest_path.write_text(json.dumps(manifest))
    result = verify_archive(archive, manifest_path)
    assert result["ok"] is False
    assert result["bad_row_lines"]


@pytest.mark.skipif(not (ROOT / "data" / "provenance_input_archive_manifest__sh_a46ec4f9.json").exists(), reason="run archive exporter first")
def test_committed_archive_manifest_verifies():
    result = verify_archive()
    assert result["ok"] is True, result
    assert result["record_count"] > 0
