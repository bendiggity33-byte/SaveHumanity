"""Offline regressions for the isolated NFL/NCAA feed evidence pack."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import urllib.request
from pathlib import Path

import pytest


MODULE_PATH = Path(__file__).resolve().parents[1] / "official_feed_research__sh-10ac657f3b790da0.py"
SPEC = importlib.util.spec_from_file_location("arena_9d216590_official_feeds", MODULE_PATH)
research = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(research)


def test_get_only_transport_and_exact_url_allowlist(monkeypatch):
    calls = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit):
            return b"{}"

    def fake_urlopen(request, timeout):
        calls.append((request, timeout))
        return Response()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    url = research.source_url("NFL", "20261225")
    assert research.fetch_get(url, retries=1) == b"{}"
    assert calls[0][0].get_method() == "GET"
    assert calls[0][0].data is None
    for bad in (
        "http://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=20261225",
        "https://site.api.espn.com.evil.example/apis/site/v2/sports/football/nfl/scoreboard?dates=20261225",
        "https://site.api.espn.com/apis/site/v2/sports/football/nfl/other?dates=20261225",
        "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates=20261225&cursor=secret",
        "https://site.api.espn.com:bad/apis/site/v2/sports/football/nfl/scoreboard?dates=20261225",
    ):
        with pytest.raises(research.FeedError):
            research.fetch_get(bad, retries=1)
    assert len(calls) == 1


def test_invalid_requested_date_is_not_silently_replaced():
    with pytest.raises(ValueError, match="YYYYMMDD"):
        research.collect_feeds(mode="mock", date_yyyymmdd="not-a-date")


def test_tier_b_final_is_consistent_but_not_verified():
    captured_at = 1798243200.0
    payload = research._mock_payload("NFL", "20261225")
    rows = research.parse_espn_scoreboard(
        payload,
        league="NFL",
        source_url_value=research.source_url("NFL", "20261225"),
        retrieved_at=captured_at,
        payload_sha256="abc123",
        source_tier="B",
    )
    final = rows[0]
    assert final["final_candidate"] is True
    assert final["periods_consistent"] is True
    assert final["verified_final"] is False
    assert "Tier-B" in final["verification_reason"]
    assert final["away_periods"] == [7, 7, 7, 3]
    assert final["home_score"] == 20
    assert rows[1]["final_candidate"] is False
    assert rows[1]["away_score"] is None
    assert rows[1]["home_score"] is None


def test_inconsistent_periods_cannot_be_verified():
    payload = json.loads(json.dumps(research._mock_payload("NCAAMB", "20261225")))
    payload["events"][0]["competitions"][0]["competitors"][1]["linescores"][0]["value"] = 99
    rows = research.parse_espn_scoreboard(
        payload,
        league="NCAAMB",
        source_url_value="https://example.invalid/official",
        retrieved_at=1798243200.0,
        payload_sha256="abc123",
        source_tier="A",
    )
    assert rows[0]["final_candidate"] is True
    assert rows[0]["periods_consistent"] is False
    assert rows[0]["verified_final"] is False
    assert "do not sum" in rows[0]["verification_reason"]


def test_official_verification_requires_valid_provenance_metadata():
    payload = research._mock_payload("NFL", "20261225")
    common = dict(
        league="NFL",
        source_url_value="https://www.nfl.com/schedule/",
        retrieved_at=1798243200.0,
        source_tier="A",
    )
    verified = research.parse_espn_scoreboard(payload, payload_sha256="a" * 64, **common)
    assert verified[0]["verified_final"] is True
    invalid = research.parse_espn_scoreboard(payload, payload_sha256="not-a-sha256", **common)
    assert invalid[0]["verified_final"] is False
    assert "SHA-256" in invalid[0]["verification_reason"]


def test_freshness_requires_explicit_server_timestamp():
    captured_at = 1798243200.0
    payload = research._mock_payload("NFL", "20261225")
    common = dict(
        league="NFL",
        source_url_value=research.source_url("NFL", "20261225"),
        retrieved_at=captured_at,
        payload_sha256="abc123",
        source_tier="B",
    )
    assert research.parse_espn_scoreboard(payload, **common)[0]["freshness_gate_passed"] is False
    payload["lastUpdated"] = research.utc_iso(captured_at)
    assert research.parse_espn_scoreboard(payload, **common)[0]["freshness_gate_passed"] is True


def test_live_collection_continues_after_individual_source_failures():
    def fake_fetch(url, **kwargs):
        if "/nfl/" in url:
            return json.dumps(research._mock_payload("NFL", "20261225")).encode()
        raise research.FeedError("network unavailable")

    evidence = research.collect_feeds(
        mode="live",
        date_yyyymmdd="20261225",
        fetcher=fake_fetch,
        captured_at=1798243200.0,
    )
    assert len(evidence["sources"]) == 4
    assert len(evidence["games"]) == 2
    assert len(evidence["errors"]) == 3
    assert evidence["data_class"] == "TIER_B_FEED_LIVE_PARTIAL"
    assert evidence["orders_placed"] == 0
    assert evidence["write_methods_attempted"] == []
    assert all(row["verified_final"] is False for row in evidence["games"])


def test_error_sanitizer_removes_credential_assignments():
    record = research.error_record("NFL", "https://example.invalid", "token=DO-NOT-PUBLISH private-key=ALSO-SECRET")
    encoded = json.dumps(record)
    assert "DO-NOT-PUBLISH" not in encoded
    assert "ALSO-SECRET" not in encoded
    assert "REDACTED" in encoded


def test_mock_artifacts_are_windows_safe_hash_checked_and_non_live(tmp_path):
    evidence = research.collect_feeds(mode="mock", date_yyyymmdd="20261225", captured_at=1798243200.0)
    paths = research.write_artifacts(evidence, tmp_path)
    for path in paths.values():
        name = Path(path).name
        assert research.re.fullmatch(r"[A-Za-z0-9._-]+", name)
        assert Path(path).exists()
    snapshot = json.loads(Path(paths["snapshot"]).read_text())
    assert snapshot["data_class"] == "SYNTHETIC_MOCK"
    assert snapshot["orders_placed"] == 0
    assert len(snapshot["games"]) == 8
    assert all(row["source_tier"] == "SYNTHETIC" for row in snapshot["games"])
    assert all(row["verified_final"] is False for row in snapshot["games"])
    manifest = json.loads(Path(paths["manifest"]).read_text())
    for name, expected in manifest["sha256"].items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == expected
    report = Path(paths["report"]).read_text()
    assert "SYNTHETIC_MOCK" in report
    assert "Tier-B" in report
    assert "0 orders placed" in report
